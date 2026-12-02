"""B. Tilts long-only RÉALISABLES (grandes capitalisations) vs marché capi.

Proxies (Ken French, VW, sans biais de survivance) fixés AVANT calcul :
  US   : EW grandes capis (quintile Hi 20 de taille, équipondéré) ~ RSP ;
         BIG HiPRIOR (momentum 12-2), BIG HiOP (profitabilité), BIG HiBM (value),
         BIG LoVAR (faible variance), BIG LoBETA (faible beta), Lo 20 VAR (toutes tailles).
  DevExUS / Europe : BIG HiPRIOR, BIG HiOP, BIG HiBM.
Benchmark : marché capi de la région (Mkt-RF + RF).
Coûts pré-enregistrés (surcoût annuel vs ETF capi, TER + rotation) : momentum 0,60 %,
autres tilts 0,30 %, équipondéré 0,20 %.
Dates de publication : voir RAPPORT.md §1 (EW → 1981, Banz).

Usage : nice -n 19 python -I longonly.py → out_longonly.csv, out_lowvol_episodes.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lib import (HERE, ff_section, nw_t, max_dd, dd_window, cvar, roll_under, to_eur,  # noqa: E402
                 p_two, ann_geo)

COST = {"mom": 0.006, "tilt": 0.003, "ew": 0.002}
EPIS = {"2000-02": ("2000-01", "2003-03"), "2008-09": ("2007-06", "2009-12"),
        "2020": ("2020-01", "2020-12"), "2022": ("2022-01", "2022-12")}


def market(region):
    if region == "US":
        f = ff_section("F-F_Research_Data_Factors", None)
    else:
        f = ff_section(f"{region}_5_Factors", None)
    return f["Mkt-RF"] + f["RF"]


def series():
    s = {}
    me_ew = ff_section("Portfolios_Formed_on_ME", "Equal")
    s["US EW-grandes"] = (me_ew["Hi 20"], "US", "ew", 1981)
    p = ff_section("25_Portfolios_ME_Prior_12_2", "Value")
    s["US Momentum"] = (p["BIG HiPRIOR"], "US", "mom", 1993)
    p = ff_section("25_Portfolios_ME_OP_5x5", "Value")
    s["US Profitab."] = (p["BIG HiOP"], "US", "tilt", 2013)
    p = ff_section("25_Portfolios_5x5", "Value")
    s["US Value"] = (p["BIG HiBM"], "US", "tilt", 1985)
    p = ff_section("25_Portfolios_ME_VAR_5x5", "Value")
    s["US LowVar-grandes"] = (p["BIG LoVAR"], "US", "tilt", 2006)
    p = ff_section("25_Portfolios_ME_BETA_5x5", "Value")
    s["US LowBeta-grandes"] = (p["BIG LoBETA"], "US", "tilt", 2006)
    p = ff_section("Portfolios_Formed_on_VAR", "Value")
    s["US LowVar-quintile"] = (p["Lo 20"], "US", "tilt", 2006)
    for reg, tag in [("Developed_ex_US", "DevExUS"), ("Europe", "Europe")]:
        p = ff_section(f"{reg}_25_Portfolios_ME_Prior_12_2", "Value")
        s[f"{tag} Momentum"] = (p["BIG HiPRIOR"], reg, "mom", 1993)
        p = ff_section(f"{reg}_25_Portfolios_ME_OP", "Value")
        s[f"{tag} Profitab."] = (p["BIG HiOP"], reg, "tilt", 2013)
        p = ff_section(f"{reg}_25_Portfolios_ME_BE-ME", "Value")
        s[f"{tag} Value"] = (p["BIG HiBM"], reg, "tilt", 1985)
    return s


def main():
    rows, epi = [], []
    mk = {}
    for name, (r, reg, kind, pub) in series().items():
        if reg not in mk:
            mk[reg] = market(reg)
        m = mk[reg]
        df = pd.concat([r.rename("p"), m.rename("m")], axis=1).dropna()
        net = df["p"] - COST[kind] / 12
        ex = net - df["m"]
        post = ex[ex.index.year >= pub]
        pre = ex[ex.index.year < pub]
        beta = np.cov(df["p"], df["m"])[0, 1] / df["m"].var()
        pe = to_eur(net[net.index.year >= 1960])
        me = to_eur(df["m"][df.index.year >= 1960])
        row = dict(serie=name, debut=str(df.index[0]), pub=pub, beta=beta,
                   exces_an_net=ex.mean() * 12, t_full=nw_t(ex),
                   pre_exces=pre.mean() * 12 if len(pre) > 24 else np.nan,
                   pre_t=nw_t(pre) if len(pre) > 24 else np.nan,
                   post_exces=post.mean() * 12, post_t=nw_t(post), p_post=p_two(nw_t(post)),
                   post_geo_p=ann_geo(net[net.index.year >= pub]),
                   post_geo_m=ann_geo(df["m"][df.index.year >= pub]),
                   TE=ex.std() * np.sqrt(12))
        for y in (3, 5, 10):
            row[f"P_sous_{y}a_post"], row[f"n_{y}a"] = roll_under(net[net.index.year >= pub],
                                                                    df["m"][df.index.year >= pub], y)
        row["ddmax_eur_p"] = max_dd(pe)
        row["ddmax_eur_m"] = max_dd(me)
        row["cvar5_eur_p"] = cvar(pe)
        row["cvar5_eur_m"] = cvar(me)
        rows.append(row)
        for ep, (a, b) in EPIS.items():
            if pe.index[0] <= pd.Period(a, "M"):
                epi.append(dict(serie=name, episode=ep, dd_usd_p=dd_window(net, a, b),
                                dd_usd_m=dd_window(df["m"], a, b), dd_eur_p=dd_window(pe, a, b),
                                dd_eur_m=dd_window(me, a, b)))
    out = pd.DataFrame(rows).set_index("serie")
    out.round(4).to_csv(os.path.join(HERE, "out_longonly.csv"))
    e = pd.DataFrame(epi)
    e["reduction_eur_%"] = 100 * (1 - e["dd_eur_p"] / e["dd_eur_m"])
    e.round(3).to_csv(os.path.join(HERE, "out_lowvol_episodes.csv"), index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print(out[["debut", "beta", "exces_an_net", "t_full", "pre_exces", "pre_t", "post_exces",
               "post_t", "TE", "P_sous_5a_post", "P_sous_10a_post", "ddmax_eur_p",
               "ddmax_eur_m", "cvar5_eur_p", "cvar5_eur_m"]].round(3))
    print(e.round(3).to_string())


if __name__ == "__main__":
    main()
