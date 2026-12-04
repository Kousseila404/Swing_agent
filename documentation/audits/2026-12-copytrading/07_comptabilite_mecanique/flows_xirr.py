"""Agent 07 — flux exacts des 4 copies, XIRR / TWR, contrefactuel VWCE/URTH à flux identiques.

Entrées (lecture seule) :
  - mirror_raw_fields_2026-12-04.json (route GET /api/v1/trading/info/real/pnl)
  - ../01_historique_traders/trader_gain_history_2026-12-04.json (gains mensuels des traders)
  - ../01_historique_traders/tracking_check_2w_2026-12-04.json (gains quotidiens 11-20 → 12-03)
  - ../01_historique_traders/sources/idx_daily.csv (URTH, VWCE.DE, EURUSD, yfinance)
  - trader_daily_windows.json (fenêtres quotidiennes /api/v2/portfolios/{u}/gain/daily, totalGain)
  - backend/data/etoro/history.json (valeur des copies 2026-12-02T21:24Z) — lu, jamais écrit.
Sortie : results_flows_xirr.json
"""
from __future__ import annotations

import csv
import itertools
import json
import math
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
A01 = HERE.parent / "01_historique_traders"
ROOT = HERE.parents[3]

gains = json.load(open(A01 / "trader_gain_history_2026-12-04.json"))["traders"]
MONTHLY = {u: {m["month"]: 1 + m["gain_pct"] / 100 for m in v["monthly"]} for u, v in gains.items()}
TRACK = json.load(open(A01 / "tracking_check_2w_2026-12-04.json"))["daily"]
WIN = json.load(open(HERE / "trader_daily_windows.json"))["windows"]
HIST = json.load(open(ROOT / "backend/data/etoro/history.json"))
END = date(2026, 12, 2)  # instantané history.json 2026-12-02T21:24Z (après clôture US)
V_END = {u: v for u, v in [r for r in HIST if r["date"] == "2026-12-02"][0]["copy_by_trader"].items()}
RAW = {m["parentUsername"]: m for m in json.load(open(HERE / "mirror_raw_fields_2026-12-04.json"))["mirrors"]}

# ---- indices -------------------------------------------------------------
IDX: dict[date, dict[str, float]] = {}
with open(A01 / "sources/idx_daily.csv") as f:
    for r in csv.DictReader(f):
        d = date.fromisoformat(r["Date"])
        IDX[d] = {k: float(v) for k, v in r.items() if k != "Date" and v not in ("", None)}


def px(sym: str, d: date) -> float:
    """Dernier cours de clôture disponible à la date d (incluse)."""
    for k in range(10):
        dd = d - timedelta(days=k)
        if dd in IDX and sym in IDX[dd]:
            return IDX[dd][sym]
    raise KeyError((sym, d))


# ---- croissance du trader ------------------------------------------------
def month_key(d: date) -> str:
    return f"{d.year:04d}-{d.month:02d}"


def next_month(d: date) -> date:
    return date(d.year + (d.month == 12), d.month % 12 + 1, 1)


def growth(u: str, start_key: str) -> float:
    """Croissance du trader depuis l'événement `start_key` (clé de WIN) jusqu'au 2026-12-02 inclus.

    WIN[u][start_key] = totalGain du jour de l'événement (ou du lendemain) jusqu'à la fin du mois ;
    puis mois complets ; puis 2026-12-01 et 2026-12-02 en quotidien (TRACK).
    """
    w = WIN[u][start_key]
    g = 1 + w["totalGain"]
    m = next_month(date.fromisoformat(w["maxDate"]))
    while m < date(2026, 12, 1):
        g *= MONTHLY[u][month_key(m)]
        m = next_month(m)
    g *= (1 + TRACK[u]["12-01"]) * (1 + TRACK[u]["12-02"])
    return g


def growth_between(u: str, k1: str, k2: str) -> float:
    return growth(u, k1) / growth(u, k2)


# ---- XIRR ------------------------------------------------------------------
def xirr(flows: list[tuple[date, float]]) -> float:
    t0 = flows[0][0]

    def npv(r):
        return sum(cf / (1 + r) ** ((d - t0).days / 365.25) for d, cf in flows)

    lo, hi = -0.9, 3.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo) * npv(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def bench(flows_in: list[tuple[date, float]], sym: str, ccy: str) -> float:
    """Valeur au 2026-12-02 d'un ETF acheté avec les mêmes versements (montants en USD).
    ccy='USD' : URTH acheté en USD. ccy='EUR' : versement converti en EUR au taux du jour, VWCE.DE."""
    units = 0.0
    for d, usd in flows_in:
        amt = usd if ccy == "USD" else usd / px("EURUSD=X", d)
        units += amt / px(sym, d)
    return units * px(sym, END)


def evaluate(u: str, flows_in: list[tuple[date, float]], v_end: float) -> dict:
    fx_end = px("EURUSD=X", END)
    usd = [(d, -a) for d, a in flows_in] + [(END, v_end)]
    eur = [(d, -a / px("EURUSD=X", d)) for d, a in flows_in] + [(END, v_end / fx_end)]
    urth = bench(flows_in, "URTH", "USD")
    vwce_eur = bench(flows_in, "VWCE.DE", "EUR")
    vwce_usd = vwce_eur * fx_end
    usd_u = [(d, -a) for d, a in flows_in] + [(END, urth)]
    eur_v = [(d, -a / px("EURUSD=X", d)) for d, a in flows_in] + [(END, vwce_eur)]
    # trader, mêmes flux (suivi parfait)
    return {
        "funding_usd": round(sum(a for _, a in flows_in), 2),
        "value_end_usd": v_end,
        "gain_usd": round(v_end - sum(a for _, a in flows_in), 2),
        "xirr_usd": round(xirr(usd), 4),
        "xirr_eur": round(xirr(eur), 4),
        "urth_same_flows_end_usd": round(urth, 2),
        "xirr_urth_usd": round(xirr(usd_u), 4),
        "vwce_same_flows_end_eur": round(vwce_eur, 2),
        "vwce_same_flows_end_usd": round(vwce_usd, 2),
        "xirr_vwce_eur": round(xirr(eur_v), 4),
        "gap_vs_urth_usd": round(v_end - urth, 2),
        "gap_vs_vwce_usd": round(v_end - vwce_usd, 2),
        "gap_vs_vwce_eur": round(v_end / fx_end - vwce_eur, 2),
    }


def trader_same_flows(u: str, flows_k: list[tuple[str, float]]) -> float:
    return sum(a * growth(u, k) for k, a in flows_k)


def D(s: str) -> date:
    return date.fromisoformat(s)


out: dict = {"end_date": str(END), "V_END_copy_usd": V_END}

# ---- robchamow : flux EXACT (initialInvestment 1000, depositSummary 0) ----
u = "robchamow"
fl = [(D("2024-07-04"), 1000.0)]
r = evaluate(u, fl, V_END[u])
G = growth(u, "2024-07-05")
r["trader_same_flows_usd"] = round(1000 * G, 2)
r["tracking_total"] = round(V_END[u] / (1000 * G) - 1, 4)
yrs = (END - D("2024-07-04")).days / 365.25
r["tracking_per_year"] = round((V_END[u] / (1000 * G)) ** (1 / yrs) - 1, 4)
r["twr_copy_usd"] = round(V_END[u] / 1000 - 1, 4)
r["flows_status"] = "EXACT (API)"
out[u] = r

# ---- petelu : 333,33 le 2025-07-07 (exact) + 710 (montant exact, date = lot 2025-09-06/08) ----
u = "petelu"
fl = [(D("2025-07-07"), 333.33), (D("2025-09-08"), 710.0)]
r = evaluate(u, fl, V_END[u])
Vtr = trader_same_flows(u, [("2025-07-08", 333.33), ("2025-09-06", 710.0)])
r["trader_same_flows_usd"] = round(Vtr, 2)
r["tracking_total"] = round(V_END[u] / Vtr - 1, 4)
sl_base = RAW[u]["stopLossAmount"] / (RAW[u]["stopLossPercentage"] / 100)
v_pre = sl_base - 710
r["sl_base_value_after_deposit"] = round(sl_base, 2)
r["copy_value_before_deposit_from_sl"] = round(v_pre, 2)
r["trader_value_before_deposit"] = round(333.33 * growth_between(u, "2025-07-08", "2025-09-06"), 2)
r["twr_copy_usd"] = round(v_pre / 333.33 * V_END[u] / sl_base - 1, 4)
r["twr_trader_same_window"] = round(growth(u, "2025-07-08") - 1, 4)
r["flows_status"] = "EXACT en montants ; date du versement de 710 $ = lot 2025-09-06 (sam.) / 09-08"
out[u] = r

# ---- FundManagerZech : 250 le 2023-12-05 (exact) + 1 250 en deux versements (06-05, 08-20) ----
u = "FundManagerZech"
sl_base = RAW[u]["stopLossAmount"] / (RAW[u]["stopLossPercentage"] / 100)  # valeur juste après le dernier versement
g0 = growth_between(u, "2023-12-06", "2025-06-05")  # 250 → avant versement 1
g1 = growth_between(u, "2025-06-05", "2025-08-20")
gT = growth(u, "2025-08-20")
# Système : V1pre=250 g0 e^{-d t0}; V2pre=(V1pre+D1) g1 e^{-d t1}; V2pre + D2 = sl_base ; D1+D2 = 1250 ; sl_base gT e^{-d tT} = V_END
t0 = (D("2025-06-05") - D("2023-12-05")).days / 365.25
t1 = (D("2025-08-20") - D("2025-06-05")).days / 365.25
tT = (END - D("2025-08-20")).days / 365.25
delta = -math.log(V_END[u] / (sl_base * gT)) / tT  # dérive annuelle copie vs trader (après le dernier versement)
sols = {}
for name, dd in [("derive_calibree", delta), ("suivi_parfait", 0.0)]:
    a0 = 250 * g0 * math.exp(-dd * t0)
    k1 = g1 * math.exp(-dd * t1)
    # sl_base - D2 = (a0 + D1) k1 with D2 = 1250 - D1  →  sl_base - 1250 + D1 = a0 k1 + D1 k1
    D1 = (a0 * k1 - (sl_base - 1250)) / (1 - k1)
    D2 = 1250 - D1
    sols[name] = {"D1_2025-06-05": round(D1, 2), "D2_2025-08-20": round(D2, 2), "V1pre": round(a0, 2),
                  "V2pre": round(sl_base - D2, 2), "ratio_D2_over_V2pre": round(D2 / (sl_base - D2), 3)}
out["FundManagerZech_solve"] = {"sl_base": round(sl_base, 2), "delta_per_year": round(delta, 4), "solutions": sols,
                                "ratio_unites_lot_2025-08-20_observe": 1.528}
s = sols["derive_calibree"]
fl = [(D("2023-12-05"), 250.0), (D("2025-06-05"), s["D1_2025-06-05"]), (D("2025-08-20"), s["D2_2025-08-20"])]
r = evaluate(u, fl, V_END[u])
Vtr = trader_same_flows(u, [("2023-12-06", 250.0), ("2025-06-05", s["D1_2025-06-05"]), ("2025-08-20", s["D2_2025-08-20"])])
r["trader_same_flows_usd"] = round(Vtr, 2)
r["tracking_total"] = round(V_END[u] / Vtr - 1, 4)
V1post = s["V1pre"] + s["D1_2025-06-05"]
r["twr_copy_usd"] = round(s["V1pre"] / 250 * s["V2pre"] / V1post * V_END[u] / sl_base - 1, 4)
r["twr_trader_same_window"] = round(growth(u, "2023-12-06") - 1, 4)
# sensibilité : suivi parfait
s2 = sols["suivi_parfait"]
fl2 = [(D("2023-12-05"), 250.0), (D("2025-06-05"), s2["D1_2025-06-05"]), (D("2025-08-20"), s2["D2_2025-08-20"])]
r["sensitivity_perfect_tracking"] = evaluate(u, fl2, V_END[u])
r["flows_status"] = "250 $ EXACT ; 1 250 $ total EXACT ; répartition 06-05/08-20 RECONSTITUÉE (2 contraintes exactes + 1 calibrage)"
out[u] = r

# ---- leandrool : 300 le 2023-12-01 (exact) + 1 255 total, dates candidates des lots ----
u = "leandrool"
sl_base = RAW[u]["stopLossAmount"] / (RAW[u]["stopLossPercentage"] / 100)
cands = ["2024-05-28", "2024-10-04", "2025-06-05", "2025-07-01", "2025-09-08"]
gT = growth(u, "2025-09-08")
tT = (END - D("2025-09-08")).days / 365.25
delta = -math.log(V_END[u] / (sl_base * gT)) / tT
out["leandrool_delta_after_last_deposit"] = round(delta, 4)


def lean_value_before_last(Ds: dict[str, float], dd: float) -> float:
    """Valeur juste avant le versement du 2025-09-08, avec croissance trader × e^{-dd t}."""
    v = 300.0
    last = "2023-12-02"
    for k in cands[:-1]:
        g = growth_between(u, last, k) * math.exp(-dd * (D(k) - D(last)).days / 365.25)
        v = v * g + Ds.get(k, 0.0)
        last = k
    g = growth_between(u, last, "2025-09-08") * math.exp(-dd * (D("2025-09-08") - D(last)).days / 365.25)
    return v * g


fam = []
step = 5.0
for dd in (delta, 0.0):
    # versements antérieurs au 2025-09-08 : grille (2024-05-28, 2024-10-04, 2025-06-05, 2025-07-01)
    for a in range(0, 1256, 25):
        for b in range(0, 1256 - a, 25):
            for c in range(0, 1256 - a - b, 25):
                # d (2025-07-01) déterminé par la contrainte sl_base : V_pre(09-08) + D5 = sl_base, D5 = 1255 - a-b-c-d
                # V_pre linéaire en d : chercher d par bissection
                lo, hi = 0.0, 1255.0 - a - b - c
                def f(dv):
                    Ds = {"2024-05-28": a, "2024-10-04": b, "2025-06-05": c, "2025-07-01": dv}
                    D5 = 1255 - a - b - c - dv
                    return lean_value_before_last(Ds, dd) + D5 - sl_base
                if f(lo) * f(hi) > 0:
                    continue
                for _ in range(60):
                    mid = (lo + hi) / 2
                    if f(lo) * f(mid) <= 0:
                        hi = mid
                    else:
                        lo = mid
                dv = (lo + hi) / 2
                D5 = 1255 - a - b - c - dv
                if D5 < 0:
                    continue
                fam.append({"dd": dd, "2024-05-28": a, "2024-10-04": b, "2025-06-05": c, "2025-07-01": round(dv, 2), "2025-09-08": round(D5, 2)})

res = []
for x in fam:
    fl = [(D("2023-12-01"), 300.0)] + [(D(k), x[k]) for k in cands if x[k] > 0.005]
    e = evaluate(u, fl, V_END[u])
    res.append((x, e))
cal = [p for p in res if p[0]["dd"] == delta]
only25 = [p for p in cal if p[0]["2024-05-28"] == 0 and p[0]["2024-10-04"] == 0]


def rng(ps, key):
    v = [p[1][key] for p in ps]
    return [min(v), max(v)] if v else None


out["leandrool_family"] = {
    "sl_base": round(sl_base, 2),
    "n_solutions_calibrated": len(cal),
    "n_solutions_2025_only": len(only25),
    "range_all_calibrated": {k: rng(cal, k) for k in ["gap_vs_urth_usd", "gap_vs_vwce_eur", "xirr_usd", "xirr_eur", "xirr_urth_usd", "xirr_vwce_eur"]},
    "range_2025_only": {k: rng(only25, k) for k in ["gap_vs_urth_usd", "gap_vs_vwce_eur", "xirr_usd", "xirr_eur", "xirr_urth_usd", "xirr_vwce_eur"]},
    "range_perfect_tracking": {k: rng([p for p in res if p[0]["dd"] == 0.0], k) for k in ["gap_vs_urth_usd", "xirr_usd"]},
    "examples_2025_only": [dict(p[0]) for p in only25],
}
# scénario central : versements de 2025 seulement, D(06-05) et D(07-01) au prorata des lots encore ouverts (48 $ / 86 $)
best = min(only25, key=lambda p: abs(p[0]["2025-06-05"] / max(p[0]["2025-07-01"], 1e-9) - 48 / 86)) if only25 else None
if best:
    x, e = best
    Vtr = trader_same_flows(u, [("2023-12-02", 300.0)] + [(k, x[k]) for k in ["2025-06-05", "2025-07-01", "2025-09-08"] if x[k] > 0])
    e["trader_same_flows_usd"] = round(Vtr, 2)
    e["tracking_total"] = round(V_END[u] / Vtr - 1, 4)
    e["central_flows"] = x
    e["flows_status"] = "300 $ EXACT ; 1 255 $ total EXACT ; dates/répartition RECONSTITUÉES (famille à 1 degré de liberté)"
    out[u] = e

json.dump(out, open(HERE / "results_flows_xirr.json", "w"), indent=1, default=str)
for k in ["robchamow", "petelu", "FundManagerZech", "leandrool"]:
    print(k, json.dumps({kk: vv for kk, vv in out[k].items() if kk != "sensitivity_perfect_tracking"}, default=str))
print("Zech solve", out["FundManagerZech_solve"])
print("lean", json.dumps({k: v for k, v in out["leandrool_family"].items() if k != "examples_2025_only"}))
