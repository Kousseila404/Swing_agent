"""Tables Markdown pour RAPPORT.md à partir de results_*.csv."""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
g = pd.read_csv(os.path.join(HERE, "results_grid.csv"))
g["alloc"] = g["alloc"].str.replace("100/MON", "100/—").str.replace("100/MIX", "100/—")
g["ok_a"] = g["P_MDD<-25"] <= 0.05
g["ok_b"] = g["CVaR5_%"] >= -10
g["ok"] = g["ok_a"] & g["ok_b"]
g["ok20"] = (g["P_MDD<-20"] <= 0.05) & g["ok_b"]


def md(df, cols, fmt=None):
    fmt = fmt or {}
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                v = fmt.get(c, "{:.1f}").format(v)
            vals.append(str(v))
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


def pct(df, cols):
    d = df.copy()
    for c in cols:
        d[c] = d[c] * 100
    return d


base = g[(g.method == "M1") & (g["mode"] == "ann") & (g.cost == "EUR")]
print("## T1 grille principale M1 (MIX et LIVA)")
for H in [2, 3, 4, 5]:
    d = base[(base.H == H) & (base.alloc.str.contains("MIX|LIVA|100/—"))]
    d = pct(d, ["P_perte", "P_MDD<-25", "P_MDD<-20"])
    d["compat"] = d["ok"].map({True: "oui", False: "non"})
    print(f"\n**H = {H} ans**\n")
    print(md(d, ["alloc", "P_perte", "median_%", "CVaR5_%", "TRI_med_%", "TRI_p5_%", "MDD_p5_%",
                 "P_MDD<-25", "P_MDD<-20", "impots_med_€", "compat"], {"impots_med_€": "{:.0f}"}))

print("\n## T2 part actions max compatible (a)+(b) [entre crochets : avec le proxy quotidien −20 %]")
rows = []
for m in ["M1", "M2", "M3", "M4", "M1-edm", "M1-bdm", "M1-dev", "M1-pfu314"]:
    for d in ["MIX", "LIVA"]:
        r = {"méthode": m, "défensif": d}
        for H in [2, 3, 4, 5]:
            s = g[(g.method == m) & (g["mode"] == "ann") & (g.cost == "EUR") & (g.H == H)
                  & (g.alloc.str.endswith("/" + d) | (g.alloc == "100/—"))].copy()
            s["e"] = s.alloc.str.split("/").str[0].astype(int)
            ok = s[s.ok].e.max() if s.ok.any() else 0
            ok20 = s[s.ok20].e.max() if s.ok20.any() else 0
            r[f"H{H}"] = f"{ok} % [{ok20} %]"
        rows.append(r)
print(md(pd.DataFrame(rows), ["méthode", "défensif", "H2", "H3", "H4", "H5"]))

print("\n## T3 défensifs (M1), TRI médian / CVaR5 / P_perte")
d = base[base.alloc.str.match(r"^(0|40|60)/")].copy()
d["cell"] = d.apply(lambda r: f"{r['TRI_med_%']:.2f} / {r['CVaR5_%']:.1f} / {100*r['P_perte']:.0f} %", axis=1)
pv = d.pivot_table(index=["H", "alloc"], values="cell", aggfunc="first").reset_index()
pv = pv[pv.H.isin([2, 5])]
print(md(pv, ["H", "alloc", "cell"]))

print("\n## T4 glide paths vs fixe (M1)")
d = base[base.alloc.str.startswith("GP") | base.alloc.isin(["20/MIX", "40/MIX", "60/MIX"])].copy()
d = pct(d, ["P_perte", "P_MDD<-25"])
d["e_moy"] = d["e_moy"] * 100
print(md(d.sort_values(["H", "alloc"]), ["H", "alloc", "e_moy", "median_%", "CVaR5_%", "TRI_med_%",
                                        "MDD_p5_%", "P_MDD<-25"]))

print("\n## T5 or (M1)")
d = base[base.alloc.str.contains("or") | base.alloc.isin(["40/MIX", "60/MIX"])]
d = pct(d, ["P_perte", "P_MDD<-25"])
print(md(d.sort_values(["H", "alloc"]), ["H", "alloc", "median_%", "CVaR5_%", "TRI_med_%", "MDD_p5_%",
                                        "P_MDD<-25"]))

print("\n## T6 rebalancement et coûts (M1, H=2 et 5)")
d = g[(g.method == "M1") & g.alloc.isin(["40/MIX", "60/MIX", "80/MIX", "40/LIVA", "60/LIVA"]) & g.H.isin([2, 5])]
d = d.assign(variante=d["mode"] + "/" + d["cost"])
print(md(d.sort_values(["H", "alloc", "variante"]), ["H", "alloc", "variante", "median_%", "CVaR5_%",
                                                    "TRI_med_%", "impots_med_€"], {"impots_med_€": "{:.0f}"}))

print("\n## T7 méthodes, 60/MIX et 100")
d = g[(g["mode"] == "ann") & (g.cost == "EUR") & g.alloc.isin(["60/MIX", "100/—", "40/LIVA"])]
d = pct(d, ["P_perte", "P_MDD<-25", "P_MDD<-20"])
print(md(d.sort_values(["alloc", "H", "method"]), ["alloc", "H", "method", "n_paths", "P_perte", "median_%",
                                                  "CVaR5_%", "MDD_p5_%", "P_MDD<-25", "P_MDD<-20"],
         {"n_paths": "{:.0f}"}))

p = os.path.join(HERE, "results_pockets.csv")
if os.path.exists(p):
    P = pd.read_csv(p)
    Wd = pd.read_csv(os.path.join(HERE, "results_wedding_pocket.csv"))
    print("\n## P1 poche mariage seule (2 ans)")
    d = Wd.copy()
    d["P_manque"] *= 100
    d["P_perte_vs_verse"] *= 100
    print(md(d, ["variant", "f", "W", "e_mariage", "x0", "m_w", "P_manque", "P_perte_vs_verse", "CVaR5_%",
                 "median_€", "manque_CVaR5_€", "MDD_p5_%"],
             {"f": "{:.2f}", "W": "{:.0f}", "e_mariage": "{:.1f}", "x0": "{:.0f}", "m_w": "{:.0f}",
              "median_€": "{:.0f}", "manque_CVaR5_€": "{:.0f}"}))
    print("\n## P2 séparé vs unique")
    for v in P.variant.unique():
        d = P[(P.variant == v) & P.e_LT.isin([0.6, 0.8, 1.0])].copy()
        for c in ["P_manque", "TOT_P_MDD25_24", "TOT_P_MDD20_24"]:
            d[c] *= 100
        print(f"\n**{v}**\n")
        print(md(d, ["f", "e_LT", "strat", "P_manque", "manque_CVaR5", "TOT_P_MDD25_24", "TOT_P_MDD20_24",
                     "TOT_MDD24_p5", "tot60_med", "tot120_med", "tot120_CVaR5", "impots_med"],
                 {"f": "{:.2f}", "e_LT": "{:.1f}", "manque_CVaR5": "{:.0f}", "tot60_med": "{:.0f}",
                  "tot120_med": "{:.0f}", "tot120_CVaR5": "{:.0f}", "impots_med": "{:.0f}"}))
    print("\n## P3 poche LT seule (S1, f=0.5), reste en XEON")
    d = P[(P.strat == "S1") & (P.f == 0.5)].copy()
    for c in ["LT_P_perte_5a", "LT_P_perte_10a", "LT_P_MDD25", "LT_P_MDD40", "LT_P_MDD50"]:
        d[c] *= 100
    print(md(d, ["variant", "e_LT", "LT_P_perte_5a", "LT_P_perte_10a", "LT_med_5a_%", "LT_med_10a_%",
                 "LT_CVaR5_5a_%", "LT_CVaR5_10a_%", "LT_TRI_med_10a_%", "LT_MDD_med_%", "LT_MDD_p5_%",
                 "LT_P_MDD25", "LT_P_MDD40", "LT_P_MDD50"], {"e_LT": "{:.1f}"}))

p = os.path.join(HERE, "results_regret.csv")
if os.path.exists(p):
    R = pd.read_csv(p)
    print("\n## R1 regret (montant du mariage inconnu)")
    for v in R.variant.unique():
        for e in R.e_LT.unique():
            d = R[(R.variant == v) & (R.e_LT == e)].copy()
            d["besoin"] = (d.besoin * 100).astype(int).astype(str) + " %"
            for c in ["P_manque", "P_vente_actions_en_perte", "TOT_P_MDD25_24", "P_MDD25_10a"]:
                d[c] *= 100
            print(f"\n**{v}, poche LT = {int(e*100)} % actions**\n")
            print(md(d, ["strat", "besoin", "P_manque", "P_vente_actions_en_perte", "TOT_P_MDD25_24",
                         "TOT_MDD24_p5", "tot60_med", "tot120_med", "tot120_CVaR5", "regret_med",
                         "regret_cvar", "impots_med"],
                     {c: "{:.0f}" for c in ["tot60_med", "tot120_med", "tot120_CVaR5", "regret_med",
                                            "regret_cvar", "impots_med"]}))
            s = d.groupby("strat")[["regret_med", "regret_cvar"]].max().reset_index()
            print("\nregret maximal sur les 4 besoins :\n")
            print(md(s, ["strat", "regret_med", "regret_cvar"], {"regret_med": "{:.0f}", "regret_cvar": "{:.0f}"}))
