"""A. Primes factorielles long-short (papier, brutes de coûts) : niveau, instabilité,
avant / après publication (dates pré-enregistrées dans RAPPORT.md §1), corrélations.

Usage : nice -n 19 python -I premia.py  → out_premia.csv, out_premia_decades.csv,
out_premia_corr.csv
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lib import HERE, ff_section, nw_t, max_dd, p_two  # noqa: E402

PUB = {"SMB": 1981, "HML": 1985, "Mom": 1993, "RMW": 2013, "CMA": 2004, "LowVar": 2006}


def load():
    f3 = ff_section("F-F_Research_Data_Factors", None)
    f5 = ff_section("F-F_Research_Data_5_Factors_2x3", None)
    mom = ff_section("F-F_Momentum_Factor", None)
    var = ff_section("Portfolios_Formed_on_VAR", "Value")
    us = {
        "US SMB": f3["SMB"], "US HML": f3["HML"], "US Mom": mom["Mom"],
        "US RMW": f5["RMW"], "US CMA": f5["CMA"],
        # low-vol long-short non couvert du beta : quintile faible variance − forte variance
        "US LowVar": var["Lo 20"] - var["Hi 20"],
    }
    intl = {}
    for reg, tag in [("Developed_ex_US", "DevExUS"), ("Europe", "Europe")]:
        f = ff_section(f"{reg}_5_Factors", None)
        m = ff_section(f"{reg}_Mom_Factor", None)
        for k in ["HML", "RMW", "CMA"]:
            intl[f"{tag} {k}"] = f[k]
        intl[f"{tag} Mom"] = m["WML"]
    return us, intl, f3


def stats(r):
    r = r.dropna()
    return dict(debut=str(r.index[0]), n=len(r), moy_an=r.mean() * 12, t_nw=nw_t(r),
                vol_an=r.std() * np.sqrt(12), pire_12m=(r.rolling(12).sum()).min(),
                dd_max=max_dd(r))


def main():
    us, intl, f3 = load()
    rows = []
    for name, r in {**us, **intl}.items():
        fac = name.split()[1]
        s = stats(r)
        s["serie"] = name
        y = PUB.get(fac)
        if y is not None:
            pre = r[r.index.year < y].dropna()
            post = r[r.index.year >= y].dropna()
            s["pub"] = y
            if len(pre) > 24:
                s["pre_moy_an"] = pre.mean() * 12
                s["pre_t"] = nw_t(pre)
            s["post_moy_an"] = post.mean() * 12
            s["post_t"] = nw_t(post)
            if len(pre) > 24:
                s["baisse_post_%"] = 100 * (1 - post.mean() / pre.mean())
        s["p_full"] = p_two(s["t_nw"])
        s["p_post"] = p_two(s.get("post_t", np.nan))
        rows.append(s)
    df = pd.DataFrame(rows).set_index("serie")
    df.round(4).to_csv(os.path.join(HERE, "out_premia.csv"))
    # décennies (US)
    dec = {}
    for name, r in us.items():
        g = r.dropna().groupby((r.dropna().index.year // 10) * 10)
        dec[name] = g.mean() * 12
    dec = pd.DataFrame(dec)
    dec.round(4).to_csv(os.path.join(HERE, "out_premia_decades.csv"))
    # corrélations 1963+ (US) et 1991+ (intl)
    c = pd.DataFrame(us).loc["1963-07":].corr()
    c.round(2).to_csv(os.path.join(HERE, "out_premia_corr.csv"))
    pd.set_option("display.width", 220)
    print(df[["debut", "moy_an", "t_nw", "pub", "pre_moy_an", "pre_t", "post_moy_an", "post_t",
              "baisse_post_%", "pire_12m", "dd_max"]].round(3))
    print((dec * 100).round(1))
    print(c.round(2))
    # 2009 momentum crash, value 2007-2020
    m = us["US Mom"]
    print("Mom 2009-03..05 cumul:", ((1 + m["2009-03":"2009-05"]).prod() - 1).round(3),
          " 1932-07..08:", ((1 + m["1932-07":"1932-08"]).prod() - 1).round(3))
    h = us["US HML"]
    print("HML 2007-01..2020-10 cumul:", ((1 + h["2007-01":"2020-10"]).prod() - 1).round(3))
    print("HML 2020-11..fin cumul:", ((1 + h["2020-11":]).prod() - 1).round(3))


if __name__ == "__main__":
    main()
