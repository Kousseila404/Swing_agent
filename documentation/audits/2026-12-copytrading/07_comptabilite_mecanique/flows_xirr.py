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

# ---- scénarios pour les copies à répartition reconstituée ------------------
def scen_eval(u, init_date, init_amt, init_key, deps, sl_key):
    """deps = liste (date_str, montant). Renvoie l'évaluation + diagnostics de cohérence."""
    fl = [(D(init_date), init_amt)] + [(D(k), a) for k, a in deps if a > 0.005]
    e = evaluate(u, fl, V_END[u])
    flows_k = [(init_key, init_amt)] + [(k, a) for k, a in deps if a > 0.005]
    Vtr = trader_same_flows(u, flows_k)
    e["trader_same_flows_usd"] = round(Vtr, 2)
    e["tracking_total"] = round(V_END[u] / Vtr - 1, 4)
    # valeur modélisée (suivi parfait) juste après le dernier versement vs base du stop (H1)
    sl_base = RAW[u]["stopLossAmount"] / (RAW[u]["stopLossPercentage"] / 100)
    v_post = sum(a * growth_between(u, k, sl_key) for k, a in flows_k if k <= sl_key) 
    e["model_value_after_last_deposit"] = round(v_post, 2)
    e["sl_base"] = round(sl_base, 2)
    e["sl_base_dev"] = round(sl_base / v_post - 1, 4)
    e["deposits"] = deps
    return e


# FundManagerZech : 250 $ le 2023-12-05 (exact) ; 1 250 $ (total exact) les 2025-06-05 et 2025-08-20
u = "FundManagerZech"
Z = {}
Z["central_ratio_lot"] = scen_eval(u, "2023-12-05", 250.0, "2023-12-06", [("2025-06-05", 249.3), ("2025-08-20", 1000.7)], "2025-08-20")
Z["H1_exact_solve"] = scen_eval(u, "2023-12-05", 250.0, "2023-12-06", [("2025-06-05", 99.5), ("2025-08-20", 1150.5)], "2025-08-20")
Z["tout_2025-06-05"] = scen_eval(u, "2023-12-05", 250.0, "2023-12-06", [("2025-06-05", 1250.0)], "2025-06-05")
Z["tout_2025-08-20"] = scen_eval(u, "2023-12-05", 250.0, "2023-12-06", [("2025-08-20", 1250.0)], "2025-08-20")
out["FundManagerZech_scenarios"] = Z
out["FundManagerZech"] = Z["central_ratio_lot"] | {"flows_status": "250 $ EXACT ; 1 250 $ total EXACT ; répartition 06-05/08-20 reconstituée (ratio d'unités du lot 08-20 = 1,53 + croissance du trader)"}

# leandrool : 300 $ le 2023-12-01 (exact) ; 1 255 $ (total exact) ; dates = lots 2025-06-05, 07-01, 09-08 (+ 2024 en borne)
u = "leandrool"
L = {}
L["central_ratio_lots"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2025-06-05", 347.0), ("2025-07-01", 380.0), ("2025-09-08", 528.0)], "2025-09-08")
L["tout_2025-06-05"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2025-06-05", 1255.0)], "2025-09-08")
L["tout_2025-09-08"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2025-09-08", 1255.0)], "2025-09-08")
L["tiers_egaux_2025"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2025-06-05", 418.33), ("2025-07-01", 418.33), ("2025-09-08", 418.34)], "2025-09-08")
L["borne_2024_moitie_2024-05-28"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2024-05-28", 627.5), ("2025-09-08", 627.5)], "2025-09-08")
L["borne_2024_tout_2024-05-28"] = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2024-05-28", 1255.0)], "2025-09-08")
grid = []
for a in range(0, 1256, 5):
    for b in range(0, 1256 - a, 5):
        c = 1255 - a - b
        e = scen_eval(u, "2023-12-01", 300.0, "2023-12-02", [("2025-06-05", float(a)), ("2025-07-01", float(b)), ("2025-09-08", float(c))], "2025-09-08")
        grid.append(e)
def rng(ps, key):
    v = [p[key] for p in ps]
    return [min(v), max(v)] if v else None
keys = ["gap_vs_urth_usd", "gap_vs_vwce_eur", "xirr_usd", "xirr_eur", "xirr_urth_usd", "xirr_vwce_eur", "tracking_total"]
ok = [g for g in grid if abs(g["sl_base_dev"]) <= 0.025]
L["_grid_2025_all"] = {k: rng(grid, k) for k in keys} | {"n": len(grid)}
L["_grid_2025_sl_consistent_2.5pct"] = {k: rng(ok, k) for k in keys} | {"n": len(ok)}
out["leandrool_scenarios"] = L
out["leandrool"] = L["central_ratio_lots"] | {"flows_status": "300 $ EXACT ; 1 255 $ total EXACT ; répartition entre les lots 2025-06-05 / 07-01 / 09-08 reconstituée"}

# ---- total des 4 copies --------------------------------------------------
tot = {}
for k in ["gain_usd", "urth_same_flows_end_usd", "vwce_same_flows_end_usd", "vwce_same_flows_end_eur", "gap_vs_urth_usd", "gap_vs_vwce_usd", "gap_vs_vwce_eur", "funding_usd", "value_end_usd"]:
    tot[k] = round(sum(out[c][k] for c in ["leandrool", "FundManagerZech", "robchamow", "petelu"]), 2)
allfl = []
for c, (fl) in {
    "leandrool": [("2023-12-01", 300.0), ("2025-06-05", 347.0), ("2025-07-01", 380.0), ("2025-09-08", 528.0)],
    "FundManagerZech": [("2023-12-05", 250.0), ("2025-06-05", 249.3), ("2025-08-20", 1000.7)],
    "robchamow": [("2024-07-04", 1000.0)],
    "petelu": [("2025-07-07", 333.33), ("2025-09-08", 710.0)],
}.items():
    allfl += [(D(d), a) for d, a in fl]
allfl.sort()
fx_end = px("EURUSD=X", END)
tot["xirr_usd"] = round(xirr([(d, -a) for d, a in allfl] + [(END, tot["value_end_usd"])]), 4)
tot["xirr_eur"] = round(xirr([(d, -a / px("EURUSD=X", d)) for d, a in allfl] + [(END, tot["value_end_usd"] / fx_end)]), 4)
tot["xirr_urth_usd"] = round(xirr([(d, -a) for d, a in allfl] + [(END, tot["urth_same_flows_end_usd"])]), 4)
tot["xirr_vwce_eur"] = round(xirr([(d, -a / px("EURUSD=X", d)) for d, a in allfl] + [(END, tot["vwce_same_flows_end_eur"])]), 4)
lo = sum(out[c]["gap_vs_urth_usd"] for c in ["FundManagerZech", "robchamow", "petelu"])
tot["gap_vs_urth_usd_range_leandrool_grid"] = [round(lo + L["_grid_2025_all"]["gap_vs_urth_usd"][0], 2), round(lo + L["_grid_2025_all"]["gap_vs_urth_usd"][1], 2)]
zg = [Z[s]["gap_vs_urth_usd"] for s in Z]
tot["gap_vs_urth_usd_range_all"] = [round(out["robchamow"]["gap_vs_urth_usd"] + out["petelu"]["gap_vs_urth_usd"] + min(zg) + L["_grid_2025_all"]["gap_vs_urth_usd"][0], 2),
                                    round(out["robchamow"]["gap_vs_urth_usd"] + out["petelu"]["gap_vs_urth_usd"] + max(zg) + L["_grid_2025_all"]["gap_vs_urth_usd"][1], 2)]
zge = [Z[s]["gap_vs_vwce_eur"] for s in Z]
tot["gap_vs_vwce_eur_range_all"] = [round(out["robchamow"]["gap_vs_vwce_eur"] + out["petelu"]["gap_vs_vwce_eur"] + min(zge) + L["_grid_2025_all"]["gap_vs_vwce_eur"][0], 2),
                                    round(out["robchamow"]["gap_vs_vwce_eur"] + out["petelu"]["gap_vs_vwce_eur"] + max(zge) + L["_grid_2025_all"]["gap_vs_vwce_eur"][1], 2)]
out["TOTAL"] = tot

json.dump(out, open(HERE / "results_flows_xirr.json", "w"), indent=1, default=str)
for k in ["robchamow", "petelu", "FundManagerZech", "leandrool", "TOTAL"]:
    print(k, json.dumps(out[k], default=str))
print("Zscen", {s: (v["deposits"], v["gap_vs_urth_usd"], v["xirr_usd"], v["sl_base_dev"], v["tracking_total"]) for s, v in out["FundManagerZech_scenarios"].items()})
print("Lscen", {s: ((v.get("deposits"), v["gap_vs_urth_usd"], v["xirr_usd"], v["sl_base_dev"], v["tracking_total"]) if "deposits" in v else v) for s, v in out["leandrool_scenarios"].items()})
