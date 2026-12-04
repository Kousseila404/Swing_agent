"""Garde-fou pré-trade du compte eToro RÉEL (audit 2026-12-02, Phase 1, P0-1).

Appelé AVANT chaque ordre eToro (par Claude avant `prepare-trade`, ou par
l'UI via `POST /api/etoro/pretrade`). Ne passe jamais d'ordre lui-même.

Verdict :
  • BLOCK — une règle dure est violée : ne pas passer l'ordre tel quel ;
  • WARN  — passable, mais chaque avertissement doit être lu et accepté ;
  • GO    — aucune objection.

Les poids sont calculés sur la valeur TOTALE du compte Trading (copy-trading
et cash inclus), à partir du dernier snapshot eToro (`etoro_sync`).

Règles (constantes ci-dessous, volontairement simples et sans score) :
  1. snapshot présent et âgé de moins de SNAPSHOT_MAX_AGE_H (sinon BLOCK) ;
  2. pas de levier, pas de vente à découvert (investisseur long terme) ;
  3. achat : cash disponible suffisant (BLOCK) et réserve de cash après ordre ;
  4. poids d'une action individuelle après ordre (WARN puis BLOCK) ;
     un ETF indiciel large (ETF_BROAD) a son propre plafond ;
  5. poids du secteur (actions directes) après ordre (WARN puis BLOCK) ;
  6. résultats trimestriels dans moins de EARNINGS_WARN_DAYS jours (WARN) ;
  7. corrélation 1 an avec une ligne déjà détenue > CORR_WARN (WARN) ;
  8. thèse : renforcer une ligne dont un signal de vente est « déclenché »,
     ou acheter un titre sans thèse écrite (WARN) ;
  9. vente : la position doit exister et couvrir le montant (BLOCK).

Les contrôles qui dépendent du réseau (secteur yfinance, earnings,
corrélation) dégradent en WARN « non vérifié » plutôt que de bloquer.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from modules import etoro_sync
from modules.log import logger

GO, WARN, BLOCK = "GO", "WARN", "BLOCK"
_RANK = {GO: 0, WARN: 1, BLOCK: 2}

SNAPSHOT_MAX_AGE_H = 24.0
STOCK_WARN_PCT = 5.0        # une action > 5 % du compte → avertissement
STOCK_MAX_PCT = 8.0         # une action > 8 % du compte → bloqué
ETF_MAX_PCT = 70.0          # ETF indiciel large (cœur RSP de l'ADR-022)
SECTOR_WARN_PCT = 10.0      # actions directes d'un secteur > 10 % du compte
SECTOR_MAX_PCT = 15.0
CASH_RESERVE_PCT = 5.0      # cash restant après achat < 5 % du compte → avertissement
EARNINGS_WARN_DAYS = 5
CORR_WARN = 0.70
MIN_ORDER_USD = 10.0        # minimum eToro sur actions

# ETF indiciels larges : exemptés du plafond « action » et du plafond secteur.
ETF_BROAD = frozenset({
    "RSP", "SPY", "VOO", "IVV", "VTI", "ITOT", "SPLG", "QQQ", "VT", "ACWI",
    "URTH", "IWDA.L", "CSPX.L", "VUSA.L", "EUNL.DE", "SXR8.DE",
    # ADR-024 (2026-12-03) : supports UCITS réels du compte eToro.
    "VWCE.DE", "VWRA.L", "XDEW.DE", "XEON.DE",
})

# Secteurs des lignes hors `universe.json` (actions non US / small caps).
SECTOR_OVERRIDES: dict[str, str] = {
    "FMX": "Consumer Defensive",
    "DRH": "Real Estate",
    "BNP.PA": "Financial Services",
    "HRTG": "Financial Services",
    "0992.HK": "Technology",
    "NUTX": "Healthcare",
    "ERO": "Basic Materials",
    "KMAR.OL": "Industrials",
}
_SECTOR_CACHE = etoro_sync.ETORO_DIR / "sector_cache.json"
_RESIDUAL_USD = 5.0  # résidus (spin-off, CVR) ignorés dans secteur et corrélation


@dataclass
class Rule:
    name: str
    status: str
    detail: str


@dataclass
class PretradeResult:
    ticker: str
    side: str
    amount_usd: float
    verdict: str
    rules: list[Rule] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)

    def add(self, name: str, status: str, detail: str) -> None:
        self.rules.append(Rule(name, status, detail))
        if _RANK[status] > _RANK[self.verdict]:
            self.verdict = status

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ─── données ──────────────────────────────────────────────────────────

def _universe_sectors() -> dict[str, str]:
    path = Path(etoro_sync._PROJECT_ROOT) / "data" / "universe.json"
    try:
        tickers = json.loads(path.read_text(encoding="utf-8")).get("tickers") or {}
    except Exception:
        return {}
    if isinstance(tickers, dict):
        return {t: str(r["sector"]) for t, r in tickers.items() if isinstance(r, dict) and r.get("sector")}
    return {r["ticker"]: r["sector"] for r in tickers if isinstance(r, dict) and r.get("ticker") and r.get("sector")}


def _read_sector_cache() -> dict[str, str]:
    try:
        return json.loads(_SECTOR_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def sector_of(ticker: str, universe: dict[str, str] | None = None, *, allow_network: bool = True) -> str | None:
    t = ticker.upper()
    if t in ETF_BROAD:
        return "ETF indiciel"
    if t in SECTOR_OVERRIDES:
        return SECTOR_OVERRIDES[t]
    universe = universe if universe is not None else _universe_sectors()
    if universe.get(t):
        return universe[t]
    cache = _read_sector_cache()
    if cache.get(t):
        return cache[t]
    if not allow_network:
        return None
    try:
        import yfinance as yf
        info = yf.Ticker(t).info or {}
        sec = info.get("sector") or ("ETF" if info.get("quoteType") == "ETF" else None)
    except Exception as e:
        logger.warning(f"[pretrade] secteur {t} indisponible : {e}")
        return None
    if sec:
        cache[t] = sec
        try:
            etoro_sync._atomic_write(_SECTOR_CACHE, cache)
        except Exception:
            pass
    return sec


def _days_to_earnings(ticker: str) -> tuple[int | None, str]:
    from modules import my_portfolio_earnings as me
    snap = me.get_earnings_snapshot([ticker]).get(ticker.upper()) or {}
    if not snap.get("next_earnings_date") or snap.get("stale"):
        try:
            snap = me.refresh_earnings([ticker]).get(ticker.upper()) or snap
        except Exception as e:
            return None, f"date de résultats indisponible ({e})"
    d = snap.get("next_earnings_date")
    if not d:
        return None, "date de résultats inconnue"
    try:
        return (date.fromisoformat(str(d)[:10]) - date.today()).days, str(d)[:10]
    except ValueError:
        return None, f"date illisible ({d})"


def _max_correlation(ticker: str, holdings: list[str]) -> tuple[float | None, str | None, str]:
    others = [h for h in holdings if h.upper() != ticker.upper()]
    if not others:
        return None, None, "aucune autre ligne"
    try:
        import yfinance as yf
        df = yf.download([ticker, *others], period="1y", interval="1d", progress=False,
                         auto_adjust=True, threads=True)["Close"]
        rets = df.ffill().pct_change(fill_method=None).dropna(how="all")
        if ticker not in rets or rets[ticker].dropna().shape[0] < 120:
            return None, None, "historique insuffisant"
        corr = rets.corr(min_periods=120)[ticker].drop(labels=[ticker], errors="ignore").dropna()
    except Exception as e:
        return None, None, f"calcul impossible ({e})"
    if corr.empty:
        return None, None, "historique insuffisant"
    top = corr.idxmax()
    return round(float(corr[top]), 2), str(top), "ok"


# ─── contrôle ─────────────────────────────────────────────────────────

def check_order(
    ticker: str,
    side: str,
    amount_usd: float,
    *,
    leverage: int = 1,
    snapshot: dict[str, Any] | None = None,
    now: datetime | None = None,
    network: bool = True,
) -> PretradeResult:
    """Évalue un ordre eToro envisagé. `side` ∈ {BUY, SELL} ; `amount_usd` > 0."""
    ticker = ticker.strip().upper()
    side = side.strip().upper()
    res = PretradeResult(ticker=ticker, side=side, amount_usd=round(float(amount_usd), 2), verdict=GO)

    if side not in ("BUY", "SELL"):
        res.add("sens", BLOCK, f"sens {side!r} non supporté (BUY ou SELL ; pas de vente à découvert)")
        return res
    if amount_usd <= 0:
        res.add("montant", BLOCK, "montant ≤ 0")
        return res
    if leverage != 1:
        res.add("levier", BLOCK, f"levier ×{leverage} refusé : investissement long terme sans levier")

    snap = snapshot if snapshot is not None else etoro_sync.load_latest()
    if not snap:
        res.add("snapshot", BLOCK, "aucun snapshot eToro : rafraîchir le compte avant tout ordre")
        return res
    age = etoro_sync.snapshot_age_hours(snap, now or datetime.now(UTC))
    if age is None or age > SNAPSHOT_MAX_AGE_H:
        res.add("snapshot", BLOCK, f"snapshot eToro âgé de {age} h (> {SNAPSHOT_MAX_AGE_H:.0f} h) : le rafraîchir")
        return res
    res.add("snapshot", GO, f"snapshot eToro âgé de {age} h")

    total = float(snap["totals"]["total_value"] or 0)
    cash = float(snap["totals"]["cash"] or 0)
    if total <= 0:
        res.add("snapshot", BLOCK, "valeur du compte nulle dans le snapshot")
        return res
    direct = {str(r.get("symbol") or "").upper(): r for r in snap.get("direct", [])}
    current = float((direct.get(ticker) or {}).get("value") or 0)
    sign = 1.0 if side == "BUY" else -1.0
    after = current + sign * amount_usd
    pct_after = round(100 * after / total, 2)
    res.context = {
        "account_total_usd": round(total, 2), "cash_usd": round(cash, 2),
        "position_value_before": round(current, 2), "position_value_after": round(max(after, 0), 2),
        "position_pct_after": max(pct_after, 0.0), "snapshot_as_of": snap.get("as_of"),
    }

    if amount_usd < MIN_ORDER_USD:
        res.add("montant", BLOCK, f"{amount_usd:.2f} $ < minimum eToro {MIN_ORDER_USD:.0f} $")

    # ── vente ──
    if side == "SELL":
        if current <= 0:
            res.add("position", BLOCK, f"aucune position {ticker} détenue")
        elif amount_usd > current * 1.01:
            res.add("position", BLOCK, f"vente de {amount_usd:.2f} $ > valeur détenue {current:.2f} $")
        else:
            part = "totale" if amount_usd >= current * 0.99 else f"partielle ({100 * amount_usd / current:.0f} %)"
            res.add("position", GO, f"vente {part} de {ticker} ({current:.2f} $ détenus)")
        return res

    # ── achat : cash ──
    cash_after = cash - amount_usd
    if cash_after < 0:
        res.add("cash", BLOCK, f"cash disponible {cash:.2f} $ < {amount_usd:.2f} $")
    elif 100 * cash_after / total < CASH_RESERVE_PCT:
        res.add("cash", WARN, f"cash restant {cash_after:.2f} $ ({100 * cash_after / total:.1f} % du compte) "
                              f"< réserve {CASH_RESERVE_PCT:.0f} %")
    else:
        res.add("cash", GO, f"cash restant {cash_after:.2f} $ ({100 * cash_after / total:.1f} %)")

    # ── poids de la ligne ──
    universe = _universe_sectors()
    sector = sector_of(ticker, universe, allow_network=network)
    is_etf = ticker in ETF_BROAD
    if is_etf:
        st = BLOCK if pct_after > ETF_MAX_PCT else GO
        res.add("poids_ligne", st, f"{ticker} (ETF indiciel) à {pct_after} % du compte après ordre "
                                   f"(plafond {ETF_MAX_PCT:.0f} %)")
    elif pct_after > STOCK_MAX_PCT:
        res.add("poids_ligne", BLOCK, f"{ticker} à {pct_after} % du compte après ordre (> {STOCK_MAX_PCT:.0f} %)")
    elif pct_after > STOCK_WARN_PCT:
        res.add("poids_ligne", WARN, f"{ticker} à {pct_after} % du compte après ordre (> {STOCK_WARN_PCT:.0f} %)")
    else:
        res.add("poids_ligne", GO, f"{ticker} à {pct_after} % du compte après ordre")

    # ── secteur ──
    if not is_etf:
        if not sector:
            res.add("secteur", WARN, "secteur inconnu : concentration sectorielle non vérifiée")
        else:
            sec_value = sum(
                float(r.get("value") or 0) for s, r in direct.items()
                if float(r.get("value") or 0) >= _RESIDUAL_USD and s != ticker
                and sector_of(s, universe, allow_network=network) == sector
            ) + after
            sec_pct = round(100 * sec_value / total, 2)
            res.context["sector"] = sector
            res.context["sector_pct_after"] = sec_pct
            if sec_pct > SECTOR_MAX_PCT:
                res.add("secteur", BLOCK, f"{sector} à {sec_pct} % du compte après ordre (> {SECTOR_MAX_PCT:.0f} %)")
            elif sec_pct > SECTOR_WARN_PCT:
                res.add("secteur", WARN, f"{sector} à {sec_pct} % du compte après ordre (> {SECTOR_WARN_PCT:.0f} %)")
            else:
                res.add("secteur", GO, f"{sector} à {sec_pct} % du compte après ordre")

    # ── résultats ──
    if not is_etf:
        if network:
            days, info = _days_to_earnings(ticker)
        else:
            days, info = None, "non vérifié (hors réseau)"
        if days is None:
            res.add("resultats", WARN, f"résultats : {info}")
        elif 0 <= days <= EARNINGS_WARN_DAYS:
            res.add("resultats", WARN, f"résultats le {info} (dans {days} j) : risque de gap")
        else:
            res.add("resultats", GO, f"prochains résultats le {info}")

    # ── corrélation ──
    holdings = [s for s, r in direct.items() if float(r.get("value") or 0) >= _RESIDUAL_USD]
    if network and not is_etf:
        corr, other, info = _max_correlation(ticker, holdings)
        if corr is None:
            res.add("correlation", WARN if info != "aucune autre ligne" else GO, f"corrélation : {info}")
        elif corr > CORR_WARN:
            res.add("correlation", WARN, f"corrélation 1 an {corr} avec {other} (> {CORR_WARN})")
        else:
            res.add("correlation", GO, f"corrélation max 1 an {corr} (avec {other})")

    # ── thèse ──
    if not is_etf:
        from modules import my_portfolio_thesis as mpt
        th = mpt.get_thesis(ticker)
        fired = [s.get("libelle") for s in th.get("sell_signals", []) if s.get("statut") == "declenche"]
        has_thesis = bool(th.get("updated_at") or th.get("sell_signals"))
        if fired:
            res.add("these", WARN, "renfort d'une ligne avec signal de vente déclenché : " + " ; ".join(map(str, fired)))
        elif not has_thesis:
            res.add("these", WARN, "aucune thèse écrite (pourquoi j'achète, quand je vends)")
        else:
            res.add("these", GO, "thèse écrite, aucun signal de vente déclenché")

    return res


def format_text(res: PretradeResult) -> str:
    icon = {GO: "✅", WARN: "⚠️", BLOCK: "⛔"}
    lines = [f"{icon[res.verdict]} {res.verdict} — {res.side} {res.ticker} {res.amount_usd:.2f} $"]
    for r in res.rules:
        lines.append(f"  {icon[r.status]} {r.name:<12} {r.detail}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Garde-fou pré-trade eToro (aucun ordre passé)")
    ap.add_argument("ticker")
    ap.add_argument("side", choices=["BUY", "SELL", "buy", "sell"])
    ap.add_argument("amount", type=float, help="montant en USD")
    ap.add_argument("--leverage", type=int, default=1)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    res = check_order(args.ticker, args.side, args.amount, leverage=args.leverage)
    print(json.dumps(res.to_dict(), indent=2, ensure_ascii=False) if args.json else format_text(res))
    return {GO: 0, WARN: 1, BLOCK: 2}[res.verdict]


if __name__ == "__main__":
    sys.exit(main())
