"""Critères d'arrêt ADR-022 calculés chaque jour (audit 2026-12-02, P1-19).

La stratégie 70 % RSP + 30 % momentum 12-1 a des critères d'arrêt écrits
d'avance (documentation/11-decisions.md, ADR-022) ; jusqu'ici aucun code ne
les mesurait. Ce module rejoue la RÈGLE (pas un compte) depuis `START` avec
les paramètres figés de `core_satellite`, sur `price_panel` (clôtures
ajustées, dividendes réinvestis des deux côtés) :

  • rebalance à la 1ʳᵉ séance de chaque mois, régime SPY/MM200, 30 titres,
    4 max par secteur, zone tampon rang ≤ 60 ;
  • coûts COST_BPS par unité de rotation du satellite ;
  • régime baissier → satellite en RSP (son rendement = celui de RSP).

Critères (satellite net de coûts vs RSP) :
  1. drawdown relatif < −20 %                       → ARRÊT et revue ;
  2. excès cumulé < −8 pts à 12 mois                → 100 % RSP ;
  3. excès cumulé < 0 à 24 mois                     → 100 % RSP définitif ;
  4. rotation moyenne > 31 %/mois ou coûts > 60 bps/an → revue ;
  5. écart de poids compte réel vs cible > 10 pts   → gel (bug d'exécution),
     mesuré sur le snapshot eToro si `data/etoro/strategy_targets.json` existe.

Sortie : `data/adr022_monitor.json` ; alerte Telegram si un critère est atteint.
Biais connu : `price_panel` ne contient que l'univers ACTUEL (survivance) —
négligeable en suivi prospectif, à ne pas utiliser pour un backtest long.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from modules import core_satellite as cs
from modules.log import logger

_BACKEND = Path(__file__).resolve().parents[1]
OUT_PATH = _BACKEND / "data" / "adr022_monitor.json"
TARGETS_PATH = _BACKEND / "data" / "etoro" / "strategy_targets.json"

START = "2026-11-20"          # date de l'ADR-022
COST_BPS = 10.0               # par unité de rotation (aller ou retour)
REL_DD_STOP = -0.20
EXCESS_12M_STOP = -0.08
TURNOVER_MAX = 0.31
COSTS_MAX_BPS_YR = 60.0
WEIGHT_DRIFT_MAX_PTS = 10.0


def _truncate(series: dict[str, tuple[list[str], list[float]]], asof: str) -> dict[str, tuple[list[str], list[float]]]:
    out = {}
    for t, (d, v) in series.items():
        n = 0
        for i in range(len(d) - 1, -1, -1):
            if str(d[i])[:10] <= asof:
                n = i + 1
                break
        if n:
            out[t] = (d[:n], v[:n])
    return out


def _close_on(series: dict[str, tuple[list[str], list[float]]], t: str, day: str) -> float | None:
    s = series.get(t)
    if not s:
        return None
    d, v = s
    for i in range(len(d) - 1, -1, -1):
        if str(d[i])[:10] <= day:
            return float(v[i])
    return None


def rebalance_dates(trading_days: list[str], start: str) -> list[str]:
    """1ʳᵉ séance de chaque mois ≥ start (la séance de départ incluse)."""
    out: list[str] = []
    seen: set[str] = set()
    for d in trading_days:
        if d < start:
            continue
        if not out:
            out.append(d)
            seen.add(d[:7])
            continue
        if d[:7] not in seen:
            out.append(d)
            seen.add(d[:7])
    return out


def simulate(series: dict[str, tuple[list[str], list[float]]], sectors: dict[str, str],
             start: str = START) -> dict[str, Any]:
    """Rejoue la règle ; renvoie les séries cumulées satellite / RSP."""
    rsp = series.get(cs.CORE_TICKER)
    if not rsp:
        raise RuntimeError("RSP absent de price_panel")
    days = [str(d)[:10] for d in rsp[0]]
    rebals = set(rebalance_dates(days, start))
    universe = {t: s for t, s in series.items() if t in sectors}

    held: list[str] = []
    bull: bool | None = None
    sat_val = rsp_val = 1.0
    peak_rel = 1.0
    worst_rel_dd = 0.0
    turnovers: list[float] = []
    costs = 0.0
    curve: list[dict[str, Any]] = []
    prev_day: str | None = None
    for day in (d for d in days if d >= start):
        if prev_day is not None:
            r_rsp = (_close_on(series, cs.CORE_TICKER, day) or 0) / (_close_on(series, cs.CORE_TICKER, prev_day) or 1) - 1
            if bull and held:
                rets = []
                for t in held:
                    p0, p1 = _close_on(series, t, prev_day), _close_on(series, t, day)
                    if p0 and p1:
                        rets.append(p1 / p0 - 1)
                r_sat = sum(rets) / len(rets) if rets else r_rsp
            else:
                r_sat = r_rsp
            sat_val *= 1 + r_sat
            rsp_val *= 1 + r_rsp
            rel = sat_val / rsp_val
            peak_rel = max(peak_rel, rel)
            worst_rel_dd = min(worst_rel_dd, rel / peak_rel - 1)
        if day in rebals:
            trunc = _truncate(universe, day)
            mom = cs.momentum_12_1(trunc, day)
            ranks = cs.rank_with_cap(cs.sector_zscores(mom, sectors), sectors, cs.SAT_MAX_PER_SECTOR)
            spy = _truncate({cs.REGIME_TICKER: series[cs.REGIME_TICKER]}, day).get(cs.REGIME_TICKER) \
                if cs.REGIME_TICKER in series else None
            bull = cs.regime_is_bull(spy[1]) if spy else None
            new = cs.select_satellite(ranks, sectors, set(held)) if bull else []
            old_w = {t: 1 / len(held) for t in held} if held else {}
            new_w = {t: 1 / len(new) for t in new} if new else {}
            to = 0.5 * sum(abs(new_w.get(t, 0) - old_w.get(t, 0)) for t in set(old_w) | set(new_w))
            if held or new:
                cost = 2 * to * COST_BPS / 10_000
                sat_val *= 1 - cost
                # Le déploiement initial (vide → panier) et les bascules de
                # régime ne sont pas de la ROTATION : ils restent dans le
                # rendement mais pas dans les critères rotation / coûts.
                if held and new:
                    turnovers.append(to)
                    costs += cost
            held = new
        curve.append({"date": day, "satellite": round(sat_val, 5), "rsp": round(rsp_val, 5)})
        prev_day = day
    n_days = len(curve)
    years = max(n_days / 252, 21 / 252)  # au moins un mois : pas d'annualisation explosive
    return {
        "start": start, "last_date": curve[-1]["date"] if curve else None, "n_days": n_days,
        "satellite_cum": round(sat_val - 1, 4), "rsp_cum": round(rsp_val - 1, 4),
        "excess_cum": round(sat_val - rsp_val, 4), "worst_rel_drawdown": round(worst_rel_dd, 4),
        "avg_turnover_month": round(sum(turnovers) / len(turnovers), 3) if turnovers else None,
        "n_rebalances": len(turnovers), "costs_bps_per_year": round(costs * 10_000 / years, 1),
        "regime_bull": bull, "satellite": held, "curve_tail": curve[-30:],
    }


def weight_drift(snapshot: dict[str, Any] | None, targets: dict[str, Any] | None) -> dict[str, Any] | None:
    """Écart max (pts de %) entre poids réels eToro et cibles de la part gérée."""
    if not snapshot or not targets or not targets.get("weights"):
        return None
    w_t: dict[str, float] = {k.upper(): float(v) for k, v in targets["weights"].items()}
    direct = {str(r.get("symbol") or "").upper(): float(r.get("value") or 0) for r in snapshot.get("direct", [])}
    base = sum(direct.get(t, 0.0) for t in w_t) + float(snapshot["totals"].get("cash") or 0) * float(
        targets.get("cash_share", 1.0))
    if base <= 0:
        return None
    gaps = {t: round(100 * (direct.get(t, 0.0) / base - w), 2) for t, w in w_t.items()}
    worst = max(gaps, key=lambda t: abs(gaps[t]))
    return {"base_usd": round(base, 2), "max_gap_pts": abs(gaps[worst]), "worst": worst, "gaps": gaps}


def evaluate(result: dict[str, Any], drift: dict[str, Any] | None, today: date) -> list[dict[str, str]]:
    breaches: list[dict[str, str]] = []
    months = (today - date.fromisoformat(result["start"])).days / 30.44
    if result["worst_rel_drawdown"] < REL_DD_STOP:
        breaches.append({"critere": "drawdown_relatif", "action": "ARRÊT du satellite et revue",
                         "detail": f"{result['worst_rel_drawdown']:.1%} < {REL_DD_STOP:.0%}"})
    if months >= 12 and result["excess_cum"] < EXCESS_12M_STOP:
        breaches.append({"critere": "exces_12m", "action": "passer à 100 % RSP",
                         "detail": f"excès {result['excess_cum']:+.1%} < {EXCESS_12M_STOP:.0%} à 12 mois"})
    if months >= 24 and result["excess_cum"] < 0:
        breaches.append({"critere": "exces_24m", "action": "100 % RSP définitivement",
                         "detail": f"excès {result['excess_cum']:+.1%} < 0 à 24 mois"})
    if result["n_rebalances"] >= 3 and (
            (result["avg_turnover_month"] or 0) > TURNOVER_MAX or result["costs_bps_per_year"] > COSTS_MAX_BPS_YR):
        breaches.append({"critere": "rotation_couts", "action": "revue de l'implémentation",
                         "detail": f"rotation {result['avg_turnover_month']} / coûts {result['costs_bps_per_year']} bps/an"})
    if drift and drift["max_gap_pts"] > WEIGHT_DRIFT_MAX_PTS:
        breaches.append({"critere": "ecart_poids", "action": "GEL : vérifier l'exécution",
                         "detail": f"{drift['worst']} à {drift['max_gap_pts']} pts de sa cible"})
    return breaches


def run(alert: bool = True) -> dict[str, Any]:
    from modules import etoro_sync, price_panel

    result = simulate(price_panel._series(), cs._sectors())
    targets = None
    if TARGETS_PATH.exists():
        try:
            targets = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error(f"[adr022_monitor] cibles illisibles : {e}")
    drift = weight_drift(etoro_sync.load_latest(), targets)
    breaches = evaluate(result, drift, date.today())
    out = {**result, "weight_drift": drift, "breaches": breaches, "status": "breach" if breaches else "ok",
           "computed_at": date.today().isoformat()}
    etoro_sync._atomic_write(OUT_PATH, out)
    if breaches and alert:
        try:
            from modules.alerter import _send_telegram_message
            lines = ["🛑 *ADR-022 — critère d'arrêt atteint*"] + [
                f"• {b['critere']} : {b['detail']} → {b['action']}" for b in breaches]
            _send_telegram_message("\n".join(lines))
        except Exception as e:
            logger.error(f"[adr022_monitor] alerte Telegram échouée : {e}")
    return out


def main() -> int:
    out = run()
    print(f"[adr022_monitor] {out['status']} — satellite {out['satellite_cum']:+.2%} vs RSP {out['rsp_cum']:+.2%} "
          f"(excès {out['excess_cum']:+.2%}, DD relatif {out['worst_rel_drawdown']:.2%}, "
          f"{out['n_rebalances']} rebalance(s), coûts {out['costs_bps_per_year']} bps/an)")
    for b in out["breaches"]:
        print(f"  ⚠ {b['critere']}: {b['detail']} → {b['action']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
