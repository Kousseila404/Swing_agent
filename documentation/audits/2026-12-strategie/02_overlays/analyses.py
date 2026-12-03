"""Analyses complémentaires (après run_lt.py) :
  A. frontière statique (part actions vs drawdown, EUR, net) — calibrage du budget de risque, pas d'optimisation du rendement
  B. trajectoires investisseur (apports 140 €/mois) sur fenêtres glissantes de 5 et 10 ans — poche long terme
  C. poche mariage : fenêtres glissantes de 24 mois, CPPI vs monétaire / statiques
  E. sensibilité aux coûts (0,5 %/côté, conversion 1 %) et part de l'écart due à l'impôt
Usage : nice -n 19 python analyses.py [A|B|C|E ...]"""
import os
import sys
import numpy as np
import pandas as pd
from data import build_monthly, DATA
from engine import simulate, stats, max_dd
import rules as R
from run_lt import DEF, SAFE, static_equal_vol, window, START, END

OUT = os.path.join(DATA, "overlays_results")
full = build_monthly()
S = R.signals(full)
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)


def pct(x, d=1):
    return round(100 * x, d)


def part_A():
    rows = []
    for safe in ("eurc", "bund", "tb", "ust"):
        p, _ = window(START)
        for w in np.arange(0, 1.01, 0.1):
            res = simulate(p, ["us", safe], R.static_rule(w, safe), rebal_months={1})
            st = stats(res)
            r = res["twr"]
            dd_by = {f"DD_{a}": pct(max_dd(r.loc[a:b].dropna())) for a, b in
                     [("1972", "1982"), ("2000", "2003"), ("2007", "2009"), ("2020", "2020"), ("2022", "2022")]}
            rows.append({"sûr": safe, "w_actions": round(w, 1), "CAGR_liq": pct(st["CAGR_liq"], 2),
                         "vol": pct(st["vol"]), "maxDD": pct(st["maxDD"]), "maxDD_mtm": pct(st["maxDD_mtm"]), "worst12m": pct(st["worst12m"]),
                         "CVaR5_m": pct(st["CVaR5_m"], 2), **dd_by})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "A_static_frontier.csv"), index=False)
    print(df.to_string())


def rolling_paths(builders, months, contrib, starts_from=START, step=1):
    p_all = full.loc[starts_from:END]
    idx = p_all.index
    out = {k: [] for k in builders}
    for i in range(0, len(idx) - months, step):
        p = p_all.iloc[i:i + months + 1]
        s = S.loc[p.index]
        for k, (names, fb, kw) in builders.items():
            if fb is None:
                continue
            res = simulate(p, names, fb(p, s), init=1.0, contrib=contrib, **kw)
            invested = 1.0 + contrib * (months - 1)
            out[k].append({"start": idx[i], "mult": res["final_net"] / invested,
                           "dd": max_dd(res["twr"].dropna()), "dd_mtm": max_dd(res["twr_mtm"].dropna()), "taxes": res["taxes"] / invested})
    return {k: pd.DataFrame(v) for k, v in out.items() if v}


def summarize(d, horizon_m):
    rows = []
    for k, df in d.items():
        m = df["mult"]
        rows.append({"stratégie": k, "n_fenêtres": len(df), "médiane": pct(m.median() - 1),
                     "moyenne": pct(m.mean() - 1), "p5": pct(m.quantile(0.05) - 1), "p1": pct(m.quantile(0.01) - 1),
                     "pire": pct(m.min() - 1), "P(perte)": pct((m < 1).mean()), "P(<-10%)": pct((m < 0.9).mean()),
                     "P(DD<-25%)": pct((df["dd"] < -0.25).mean()), "P(DDaff<-25%)": pct((df["dd_mtm"] < -0.25).mean()), "DD_médian": pct(df["dd"].median()),
                     "DD_pire": pct(df["dd"].min()), "DDaff_pire": pct(df["dd_mtm"].min()), "impôt/investi": pct(df["taxes"].mean(), 2)})
    return pd.DataFrame(rows)


LT_SET = {
    "B&H actions US": (["us"], lambda p, s: (lambda t, st: {"us": 1.0}), {}),
    "Statique 50/50 act./monétaire €": (["us", "eurc"], lambda p, s: R.static_rule(0.5, "eurc"), {"rebal_months": {1}}),
    "Statique 44/56 (vol V11)": (["us", "eurc"], lambda p, s: R.static_rule(0.44, "eurc"), {"rebal_months": {1}}),
    "V11 TIPP 80%/m3": (["us", "eurc"], lambda p, s: R.tipp_rule(), {"band": 0.05}),
    "V8 TSMOM -> monétaire €": (["us", "eurc"], lambda p, s: R.binary_rule(s["tsmom"].values, "eurc"), {}),
    "V6 Faber -> monétaire €": (["us", "eurc"], lambda p, s: R.binary_rule(s["faber"].values, "eurc"), {}),
    "V7 MM200 -> monétaire €": (["us", "eurc"], lambda p, s: R.binary_rule(s["ma200"].values, "eurc"), {}),
    "Statique 84/16 (vol V8)": (["us", "eurc"], lambda p, s: R.static_rule(0.84, "eurc"), {"rebal_months": {1}}),
}


def part_B():
    contrib = 140 / 3800
    for months in (60, 120):
        d = rolling_paths(LT_SET, months, contrib)
        sm = summarize(d, months)
        sm.to_csv(os.path.join(OUT, f"B_paths_{months}m.csv"), index=False)
        print(f"\n=== Poche long terme : fenêtres de {months} mois, départ chaque mois 1972-{END[:4]}, apports 140 €/mois "
              f"(rapport 140/3800), multiple net après liquidation / montant investi ===")
        print(sm.to_string())
        # GEM sur sa propre fenêtre (1976+)
        gem = {"V10 GEM": (["us", "intl", "ust"], lambda p, s: R.gem_rule(s), {}),
               "B&H (1976+)": (["us"], lambda p, s: (lambda t, st: {"us": 1.0}), {})}
        g = summarize(rolling_paths(gem, months, contrib, starts_from="1975-12-31"), months)
        print(g.to_string())


def part_C():
    H = 24
    wed = {
        "Monétaire € 100 %": (["eurc"], lambda p, s: (lambda t, st: {"eurc": 1.0}), {}),
        "W1 CPPI plancher 100 %, m=4": (["us", "eurc"], lambda p, s: R.cppi_rule(p, H, 1.00), {"band": 0.05}),
        "W2 CPPI plancher 90 %, m=4": (["us", "eurc"], lambda p, s: R.cppi_rule(p, H, 0.90), {"band": 0.05}),
        "W1-init (actualisation brute)": (["us", "eurc"], lambda p, s: R.cppi_rule(p, H, 1.00, tax_rate=0.0), {"band": 0.05}),
        "W2-init (actualisation brute)": (["us", "eurc"], lambda p, s: R.cppi_rule(p, H, 0.90, tax_rate=0.0), {"band": 0.05}),
        "Statique 20/80": (["us", "eurc"], lambda p, s: R.static_rule(0.2, "eurc"), {"rebal_months": {1}}),
        "Statique 10/90": (["us", "eurc"], lambda p, s: R.static_rule(0.1, "eurc"), {"rebal_months": {1}}),
        "Statique 40/60": (["us", "eurc"], lambda p, s: R.static_rule(0.4, "eurc"), {"rebal_months": {1}}),
        "Actions US 100 %": (["us"], lambda p, s: (lambda t, st: {"us": 1.0}), {}),
    }
    d = rolling_paths(wed, H, 0.0)
    sm = summarize(d, H)
    # exposition moyenne des CPPI (pour comparer à la statique de même exposition)
    p_all = full.loc[START:END]
    exps = {}
    for k in ("W1 CPPI plancher 100 %, m=4", "W2 CPPI plancher 90 %, m=4"):
        names, fb, kw = wed[k]
        e = []
        for i in range(0, len(p_all) - H, 6):
            p = p_all.iloc[i:i + H + 1]
            res = simulate(p, names, fb(p, S.loc[p.index]), **kw)
            e.append(res["weights"]["us"].mean())
        exps[k] = float(np.mean(e))
    sm.to_csv(os.path.join(OUT, "C_wedding_24m.csv"), index=False)
    print("\n=== Poche mariage : 24 mois, somme unique, net après liquidation (impôt + conversion) ===")
    print(sm.to_string())
    print("Exposition actions moyenne des CPPI :", {k: round(v, 3) for k, v in exps.items()})
    # par décennie de départ
    for k in d:
        d[k]["dec"] = (d[k]["start"].dt.year // 10) * 10
    tab = pd.DataFrame({k: d[k].groupby("dec")["mult"].apply(lambda m: pct(m.median() - 1)) for k in d})
    print("\nMédiane du gain 24 mois par décennie de départ (%) :")
    print(tab.to_string())
    tab2 = pd.DataFrame({k: d[k].groupby("dec")["mult"].min().map(lambda v: pct(v - 1)) for k in d})
    print("\nPire fenêtre 24 mois par décennie de départ (%) :")
    print(tab2.to_string())
    # sensibilité horizon 36/48 mois (W1, W2, cash)
    for H2 in (36, 48):
        wed2 = {"Monétaire € 100 %": wed["Monétaire € 100 %"],
                f"W1 CPPI 100 % ({H2}m)": (["us", "eurc"], lambda p, s, H2=H2: R.cppi_rule(p, H2, 1.00), {"band": 0.05}),
                f"W2 CPPI 90 % ({H2}m)": (["us", "eurc"], lambda p, s, H2=H2: R.cppi_rule(p, H2, 0.90), {"band": 0.05}),
                "Statique 20/80": wed["Statique 20/80"]}
        print(f"\n--- sensibilité horizon {H2} mois ---")
        print(summarize(rolling_paths(wed2, H2, 0.0, step=2), H2).to_string())


def part_E():
    rows = []
    for label, kw in [("base 0,15 %/0,5 %", {}), ("coûts x3 : 0,5 %/1 %", {"tc": 0.005, "fxc": 0.01}),
                      ("sans impôt", {"tax": False})]:
        for code in ("V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "V10", "V11"):
            name, start, names, builder, kw0 = DEF[code]
            p, s = window(start)
            res = simulate(p, names, builder(p, s), **kw0, **kw)
            st = stats(res)
            # statique à même vol, mêmes hypothèses de coûts/impôt
            lo, hi = 0.0, 1.0
            for _ in range(16):
                mid = (lo + hi) / 2
                ref = simulate(p, ["us", SAFE[code]], R.static_rule(mid, SAFE[code]), rebal_months={1}, **kw)
                v = ref["twr"].dropna().std() * np.sqrt(12)
                lo, hi = (mid, hi) if v < st["vol"] else (lo, mid)
            sr = stats(ref)
            bh = stats(simulate(p, ["us"], lambda t, st_: {"us": 1.0}, **kw))
            rows.append({"hyp": label, "code": code, "CAGR_liq": pct(st["CAGR_liq"], 2), "ref": pct(sr["CAGR_liq"], 2),
                         "écart": pct(st["CAGR_liq"] - sr["CAGR_liq"], 2), "BH": pct(bh["CAGR_liq"], 2),
                         "maxDD": pct(st["maxDD"]), "DD_ref": pct(sr["maxDD"]), "DDaff": pct(st["maxDD_mtm"]), "DDaff_ref": pct(sr["maxDD_mtm"])})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "E_costs_tax.csv"), index=False)
    print(df.pivot(index="code", columns="hyp", values="écart").to_string())
    print(df.to_string())


if __name__ == "__main__":
    parts = sys.argv[1:] or ["A", "B", "C", "E"]
    for x in parts:
        print(f"\n######## partie {x}", flush=True)
        globals()[f"part_{x}"]()
