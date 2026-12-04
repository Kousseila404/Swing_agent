"""Agent 05 — test de persistance « grand N » sur TOUT l'univers classé (≈ 5 600 PI, ≈ 4 800 non-PI copiés),
à partir des seuls champs des classements publics (aucune limite de débit) :

  FiveYearGain = gain composé depuis 2021-12-01 (vérifié à 99,7 % sur 315 séries mensuelles)
  TenYearGain  = gain composé depuis 2016-12-01 (100 % sur 146 séries)
  Gain(Period=LastYear) = depuis 2025-01-01 ; Gain(Period=CurrYear) = depuis 2026-01-01 (100 %)
  (toutes les fenêtres se terminent le 2026-12-04)

Sous-périodes calendaires reconstituées :
  P2 = déc. 2021 -> déc. 2024 (37 mois) = (1+Five)/(1+LastYear) - 1
  P3 = 2025 civile                     = (1+LastYear)/(1+CurrYear) - 1
  P4 = 2026-01-01 -> 2026-12-04         = CurrYear
  P34 = 2025-01-01 -> 2026-12-04 (23 mois) = LastYear
Tests : (b) classement sur P2 -> résultat P34 ; (c) classement sur P3 -> résultat P4.
Usage : python3 bign.py > ../out/bign.txt
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import H as CALC  # noqa: E402

RAW = os.path.join(CALC, "..", "raw")
OUT = os.path.join(CALC, "..", "out")
px = pd.read_csv(os.path.join(CALC, "bench_monthly_px.csv"), index_col=0, parse_dates=True)
U = px["URTH"]


def wret(start, end):
    """rendement URTH entre la clôture du mois précédant start et la clôture du mois end (dernier point = 2026-12-04)."""
    s = pd.Timestamp(start) - pd.offsets.MonthBegin(1)
    return U.loc[pd.Timestamp(end)] / U.loc[s] - 1


WORLD = {"P2": wret("2021-12-01", "2024-12-01"), "P3": wret("2025-01-01", "2025-12-01"),
         "P4": wret("2026-01-01", "2026-12-01"), "P34": wret("2025-01-01", "2026-12-01")}


def load(tag):
    lt = {i["CustomerId"]: i for i in json.load(open(os.path.join(RAW, f"rankings_{tag}_LastTwoYears.json")))["items"]}
    ly = {i["CustomerId"]: i for i in json.load(open(os.path.join(RAW, f"rankings_{tag}_LastYear.json")))["items"]}
    cy = {i["CustomerId"]: i for i in json.load(open(os.path.join(RAW, f"rankings_{tag}_CurrYear.json")))["items"]}
    rows = []
    for c in set(lt) | set(ly) | set(cy):
        base = lt.get(c) or ly.get(c) or cy.get(c)
        if base.get("IsFund"):
            continue
        rows.append(dict(cid=c, user=base["UserName"], five=base["FiveYearGain"] / 100, ten=base["TenYearGain"] / 100,
                         ly=ly[c]["Gain"] / 100 if c in ly else np.nan, cy=cy[c]["Gain"] / 100 if c in cy else np.nan,
                         ly_first=ly[c]["FirstActivity"][:10] if c in ly else None,
                         weeks=base["WeeksSinceRegistration"], risk=base["RiskScore"], maxrisk=base["MaxMonthlyRiskScore"],
                         lowlev=base["LowLeveragePct"], highlev=base["HighLeveragePct"], copiers=base["Copiers"],
                         pi=base["PopularInvestor"]))
    d = pd.DataFrame(rows).set_index("cid")
    d["P2"] = (1 + d["five"]) / (1 + d["ly"]) - 1
    d["P3"] = (1 + d["ly"]) / (1 + d["cy"]) - 1
    d["P4"] = d["cy"]
    d["P34"] = d["ly"]
    return d


def quint(s):
    return pd.qcut(s.rank(method="first"), 5, labels=False) + 1


def test(d, form, outc, label, lines):
    P = lines.append
    w = WORLD[outc]
    x = d.dropna(subset=[form, outc]).copy()
    q = quint(x[form])
    qo = quint(x[outc])
    ic = stats.spearmanr(x[form], x[outc]).correlation
    # bootstrap par trader (ne capture PAS l'incertitude du choc commun : une seule cohorte)
    rng = np.random.default_rng(3)
    bs = []
    xv, yv = x[form].values, x[outc].values
    for _ in range(500):
        i = rng.integers(0, len(x), len(x))
        bs.append(stats.spearmanr(xv[i], yv[i]).correlation)
    tm = pd.crosstab(q, qo, normalize="index")
    g = x.groupby(q)[outc]
    tab = pd.DataFrame({"n": g.size(), "form_med": x.groupby(q)[form].median(), "out_mean": g.mean(),
                        "out_med": g.median(), "beat_world": x.groupby(q).apply(lambda z: (z[outc] > w).mean())})
    top10 = x.sort_values(form).tail(10)
    rule = x[(x["risk"] <= 5) & (x["lowlev"] >= 90) & (x["highlev"] == 0)].sort_values(form)
    res = dict(label=label, n=len(x), world=w, ic=ic, ic_ci=(float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))),
               stay_top=float(tm.loc[5, 5]), top_to_bottom=float(tm.loc[5, 1]), table=tab.round(4).to_dict(orient="index"),
               trans=tm.round(3).values.tolist(), all_med=float(x[outc].median()), all_mean=float(x[outc].mean()),
               all_beat=float((x[outc] > w).mean()),
               top10=dict(mean=float(top10[outc].mean()), med=float(top10[outc].median()), beat=float((top10[outc] > w).mean()),
                          users=list(top10["user"])),
               rule_top10=dict(n_pool=len(rule), mean=float(rule.tail(10)[outc].mean()), med=float(rule.tail(10)[outc].median()),
                               beat=float((rule.tail(10)[outc] > w).mean())),
               rule_topq=dict(mean=float(rule[quint(rule[form]) == 5][outc].mean()) if len(rule) >= 25 else None,
                              med=float(rule[quint(rule[form]) == 5][outc].median()) if len(rule) >= 25 else None,
                              beat=float((rule[quint(rule[form]) == 5][outc] > w).mean()) if len(rule) >= 25 else None))
    # IC dans chaque niveau de risk score (le risque actuel comme proxy de style)
    strat = {}
    for r_, z in x.groupby("risk"):
        if len(z) >= 50:
            strat[int(r_)] = (round(float(stats.spearmanr(z[form], z[outc]).correlation), 3), len(z))
    res["ic_by_risk"] = strat
    P(f"\n=== {label} : n = {len(x)} ; MSCI World sur la période de résultat = {w:+.1%}")
    P(f"IC Spearman (critère -> résultat) = {ic:+.3f}  [IC95 bootstrap traders {res['ic_ci'][0]:+.3f} ; {res['ic_ci'][1]:+.3f}] "
      "(une seule cohorte : l'erreur-type ignore le choc commun)")
    P(f"IC par risk score actuel : {strat}")
    P(tab.round(3).to_string())
    P(f"Tous : moyenne {x[outc].mean():+.1%}, médiane {x[outc].median():+.1%}, battent World {res['all_beat']:.1%}")
    P(f"Top-10 par critère : moyenne {res['top10']['mean']:+.1%}, médiane {res['top10']['med']:+.1%}, "
      f"battent World {res['top10']['beat']:.0%}")
    P(f"Règle utilisateur (risk<=5 actuel, levier faible actuel, top-10 par critère ; pool {len(rule)}) : moyenne "
      f"{res['rule_top10']['mean']:+.1%}, médiane {res['rule_top10']['med']:+.1%}, battent World {res['rule_top10']['beat']:.0%}"
      + (f" ; top quintile de la règle : médiane {res['rule_topq']['med']:+.1%}, battent World {res['rule_topq']['beat']:.0%}"
         if res['rule_topq']['med'] is not None else ""))
    P(f"Transitions (ligne = quintile passé, col = quintile futur) : rester Q5 {res['stay_top']:.1%}, Q5->Q1 {res['top_to_bottom']:.1%}")
    for row in tm.values:
        P("   " + "  ".join(f"{v:5.1%}" for v in row))
    return res


lines = []
OUTD = {"world": WORLD}
for tag in ("pi", "nonpi_copied"):
    d = load(tag)
    lines.append(f"\n########## Univers {tag} : {len(d)} comptes (hors fonds/Smart Portfolios)")
    # (b) : historique complet depuis déc. 2021 -> exige activité avant déc. 2021 (Ten != Five) et inscription >= 262 sem.
    db = d[(d["weeks"] >= 262) & ((d["ten"] - d["five"]).abs() > 0.0001) & (d["P2"] != 0)]
    OUTD[f"{tag}|b"] = test(db, "P2", "P34", f"{tag} (b) classement déc.2021-déc.2024 (37 m) -> 2025-01..2026-12-04 (23 m)", lines)
    # (c) : actif dès janvier 2025
    dc = d[(d["ly_first"] == "2025-01-01") & (d["P3"] != 0)]
    OUTD[f"{tag}|c"] = test(dc, "P3", "P4", f"{tag} (c) classement 2025 (12 m) -> 2026 (11 m)", lines)
    # les 4 traders copiés
    if tag == "pi":
        for u in ("leandrool", "FundManagerZech", "robchamow", "petelu"):
            z = d[d["user"] == u]
            if len(z):
                c = z.index[0]
                pb = db["P2"].rank(pct=True).get(c, np.nan)
                pc = dc["P3"].rank(pct=True).get(c, np.nan)
                lines.append(f"  {u}: P2 {z['P2'].iloc[0]:+.0%} (percentile {pb:.0%}), P34 {z['P34'].iloc[0]:+.0%} ; "
                             f"P3 {z['P3'].iloc[0]:+.0%} (percentile {pc:.0%}), P4 {z['P4'].iloc[0]:+.0%}")
with open(os.path.join(OUT, "bign.json"), "w") as f:
    json.dump(OUTD, f, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
print("\n".join(lines))
