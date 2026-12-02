"""Poche long terme : règles V2-V12 vs buy & hold et statique de même volatilité.
Usage : nice -n 19 OPENBLAS_NUM_THREADS=1 python run_lt.py  (sortie : tableaux markdown + CSV en scratch)"""
import os
import numpy as np
import pandas as pd
from data import build_monthly, DATA
from engine import simulate, stats, block_bootstrap_p, holm, max_dd
import rules as R

OUT = os.path.join(DATA, "overlays_results")
os.makedirs(OUT, exist_ok=True)
START, START_GEM, END = "1971-12-31", "1975-12-31", "2025-12-31"
PERIODS = [("1972", "1979"), ("1980", "1989"), ("1990", "1999"), ("2000", "2009"), ("2010", "2019"), ("2020", "2025")]
POSTPUB = {"V2": "2007", "V3": "1993", "V4": "2012", "V5": "2017", "V6": "2007", "V7": "1993", "V8": "2012",
           "V9": "2017", "V10": "2013", "V11": "1989", "V12": None}

full = build_monthly()
S = R.signals(full)


def window(start):
    p = full.loc[start:END]
    s = S.loc[start:END]
    return p, s


def run(code, start, names, fn_builder, **kw):
    p, s = window(start)
    res = simulate(p, names, fn_builder(p, s), **kw)
    return res


def static_equal_vol(start, safe, target_vol):
    p, _ = window(start)
    lo, hi = 0.0, 1.0
    res = None
    for _ in range(18):
        mid = (lo + hi) / 2
        res = simulate(p, ["us", safe], R.static_rule(mid, safe), rebal_months={1})
        v = res["twr"].dropna().std() * np.sqrt(12)
        if v < target_vol:
            lo = mid
        else:
            hi = mid
    return mid, res


DEF = {
    "V2": ("Faber MM10 -> T-bills USD", START, ["us", "tb"], lambda p, s: R.binary_rule(s["faber"].values, "tb"), {}),
    "V3": ("MM200j -> T-bills USD", START, ["us", "tb"], lambda p, s: R.binary_rule(s["ma200"].values, "tb"), {}),
    "V4": ("TSMOM 12m -> T-bills USD", START, ["us", "tb"], lambda p, s: R.binary_rule(s["tsmom"].values, "tb"), {}),
    "V5": ("Vol target 12% -> T-bills USD", START, ["us", "tb"], lambda p, s: R.voltarget_rule(s["vt_w"].values, "tb"), {"band": 0.05}),
    "V6": ("Faber MM10 -> monétaire EUR", START, ["us", "eurc"], lambda p, s: R.binary_rule(s["faber"].values, "eurc"), {}),
    "V7": ("MM200j -> monétaire EUR", START, ["us", "eurc"], lambda p, s: R.binary_rule(s["ma200"].values, "eurc"), {}),
    "V8": ("TSMOM 12m -> monétaire EUR", START, ["us", "eurc"], lambda p, s: R.binary_rule(s["tsmom"].values, "eurc"), {}),
    "V9": ("Vol target 12% -> monétaire EUR", START, ["us", "eurc"], lambda p, s: R.voltarget_rule(s["vt_w"].values, "eurc"), {"band": 0.05}),
    "V10": ("Dual momentum GEM (US/hors-US/UST10)", START_GEM, ["us", "intl", "ust"], lambda p, s: R.gem_rule(s), {}),
    "V11": ("TIPP plancher 80% HWM, m=3 -> monétaire EUR", START, ["us", "eurc"], lambda p, s: R.tipp_rule(), {"band": 0.05}),
    "V12": ("ADR-022 : 70 cœur/30 momentum + régime MM200", START, ["us", "mom"], lambda p, s: R.adr022_rule(s, True), {}),
}
SAFE = {"V2": "tb", "V3": "tb", "V4": "tb", "V5": "tb", "V6": "eurc", "V7": "eurc", "V8": "eurc", "V9": "eurc",
        "V10": "ust", "V11": "eurc"}


def sub_cagr(r, a, b):
    x = r.loc[a:b].dropna()
    return (1 + x).prod() ** (12 / len(x)) - 1 if len(x) else np.nan


def main():
    rows, sub_rows, pv = [], [], {}
    results = {}
    # références
    for start in (START, START_GEM):
        p, s = window(start)
        bh = simulate(p, ["us"], lambda t, st: {"us": 1.0})
        results[("R0", start)] = bh
        rows.append({"code": "R0" if start == START else "R0-1976", "règle": "Buy & hold actions US (EUR)", **stats(bh)})
    for code, (label, start, names, builder, kw) in DEF.items():
        res = run(code, start, names, builder, **kw)
        results[code] = res
        st = stats(res)
        row = {"code": code, "règle": label, **st}
        r = res["twr"]
        if code == "V12":
            p, s = window(start)
            ref = simulate(p, ["us", "mom"], R.adr022_rule(s, False))
            ref_label = "70/30 sans régime"
            w_ref = np.nan
        else:
            w_ref, ref = static_equal_vol(start, SAFE[code], st["vol"])
            ref_label = f"statique {w_ref:.0%} actions / {SAFE[code]}"
        sref = stats(ref)
        rows.append({"code": code + "-ref", "règle": ref_label, **sref})
        row["dCAGR_liq"] = st["CAGR_liq"] - sref["CAGR_liq"]
        diff = (r - ref["twr"]).dropna()
        pval, ann = block_bootstrap_p(diff.values)
        pv[code] = pval
        row["p_boot"] = pval
        row["dd_ref"] = sref["maxDD"]
        wins = 0
        for a, b in PERIODS:
            c1, c2 = sub_cagr(r, a, b), sub_cagr(ref["twr"], a, b)
            cb = sub_cagr(results[("R0", start)]["twr"], a, b)
            d1 = max_dd(r.loc[a:b].dropna()) if len(r.loc[a:b].dropna()) else np.nan
            d2 = max_dd(ref["twr"].loc[a:b].dropna()) if len(r.loc[a:b].dropna()) else np.nan
            db = max_dd(results[("R0", start)]["twr"].loc[a:b].dropna()) if len(r.loc[a:b].dropna()) else np.nan
            if not np.isnan(c1):
                wins += c1 >= c2
            sub_rows.append({"code": code, "période": f"{a}-{b}", "CAGR": c1, "CAGR_ref": c2, "CAGR_BH": cb,
                             "DD": d1, "DD_ref": d2, "DD_BH": db})
        row["périodes_gagnées"] = wins
        pp = POSTPUB.get(code)
        row["post_pub_diff"] = (sub_cagr(r, pp, "2025") - sub_cagr(ref["twr"], pp, "2025")) if pp else np.nan
        row["post_pub_depuis"] = pp
        row["w_ref"] = w_ref
        rows.append(row)
        results[code + "-ref"] = ref
        print(code, "fait", flush=True)
    ph = holm(pv)
    for row in rows:
        if row["code"] in ph:
            row["p_holm"] = ph[row["code"]]
    df = pd.DataFrame(rows)
    sub = pd.DataFrame(sub_rows)
    df.to_csv(os.path.join(OUT, "lt_summary.csv"), index=False)
    sub.to_csv(os.path.join(OUT, "lt_subperiods.csv"), index=False)
    # séries pour analyses ultérieures
    pd.DataFrame({k if isinstance(k, str) else f"{k[0]}_{k[1][:4]}": v["twr"] for k, v in results.items()}).to_pickle(
        os.path.join(OUT, "lt_twr.pkl"))
    pd.DataFrame({k: v["weights"].get("us", 0) for k, v in results.items() if isinstance(k, str)}).to_pickle(
        os.path.join(OUT, "lt_w_us.pkl"))
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    fmt = df.copy()
    for c in ["CAGR_liq", "CAGR_mtm", "vol", "maxDD", "CVaR5_m", "worst12m", "dCAGR_liq", "dd_ref", "post_pub_diff"]:
        fmt[c] = (fmt[c] * 100).round(2)
    print(fmt.drop(columns=["tax_pct_an"]).to_string())
    s2 = sub.copy()
    for c in ["CAGR", "CAGR_ref", "CAGR_BH", "DD", "DD_ref", "DD_BH"]:
        s2[c] = (s2[c] * 100).round(1)
    print(s2.to_string())


if __name__ == "__main__":
    main()
