"""Cas de base (addendum §1 bis + décisions utilisateur §1 quater/quinquies) :
poche mariage à 2 ans (XEON) + poche long terme (actions/XEON), horizon 10 ans.

Sortie : results_pockets.csv, results_wedding_pocket.csv (dans ce dossier).
Usage : OPENBLAS_NUM_THREADS=1 nice -n 19 python run_pockets.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
C0 = 4980.0          # 3 760 € (4 100 $) + 1 220 € cash EUR
USD_PART = 3760.0
EUR_CASH = C0 - USD_PART
MONTHLY = 140.0
T = 120
TW = 24              # mariage fin 2028
N = 10000
SEED = 20261203
FRACS = [0.25, 0.50, 0.75]
PROJ = C0 + TW * MONTHLY             # capital projeté à rendement nul = 8 340 €
E_LT = [0.4, 0.6, 0.8, 1.0]
SAFE = "MON"         # décision utilisateur 2026-12-03 : XEON (LIVA = comparaison)
DOT_RATE = 0.015     # XEON ≈ 2,4 % brut − PFU ≈ 1,7 % net, avec marge
VARIANTS = {
    "M1": dict(method="M1", L=12, eq="eq_us"),
    "M1-dev": dict(method="M1", L=12, eq="eq_dev"),   # proxy VWCE (monde développé 1990+)
    "M1-edm": dict(method="M1", L=12, eq="eq_us", eq_premium=0.04),
    "M3": dict(method="M3", L=12, eq="eq_us"),
    "M4": dict(method="M4", eq="eq_us"),
    "M1-USD": dict(method="M1", L=12, eq="eq_us", cost="USD"),
    "M1-pfu314": dict(method="M1", L=12, eq="eq_us", tax=L.PFU_2026),
}


def dotation(W, rate):
    """Dotation initiale x0 de la poche mariage et apport mensuel m_w (pris sur les 140 €)."""
    g2 = (1 + rate) ** 2
    x0 = W / g2
    if x0 > EUR_CASH:                     # la part prise sur le capital USD subit la conversion
        x0 = EUR_CASH + (x0 - EUR_CASH) / (1 - L.CONV)
    if x0 <= C0:
        return x0, 0.0
    x0 = C0
    fv0 = (C0 - USD_PART * L.CONV) * g2
    rm = (1 + rate) ** (1 / 12) - 1
    ann = sum((1 + rm) ** (TW - k) for k in range(TW))
    return x0, (W - fv0) / ann


def wb(T_, parts):
    w = np.zeros(L.A)
    for k, v in parts.items():
        if k == "MIX":
            w[L.IX["MON"]] += v / 2
            w[L.IX["OMT"]] += v / 2
        else:
            w[L.IX[k]] += v
    return np.tile(w, (T_, 1))


def cvar_low(x, q=0.05):
    s = np.sort(x)
    k = max(1, int(q * len(s)))
    return float(s[:k].mean())


def setup(vp, T_=T):
    df = L.load_hist(vp["eq"])
    Rh = L.hist_matrix(df, vp["method"], eq_premium=vp.get("eq_premium"))
    idx = L.rolling_idx(len(Rh), T_) if vp["method"] == "M4" else \
        L.stationary_bootstrap_idx(len(Rh), N, T_, vp["L"], SEED)
    return Rh, idx


def main():
    full = ("M1", "M1-dev", "M3", "M4")
    rows, wrows = [], []
    for vname, vp in VARIANTS.items():
        Rh, idx = setup(vp)
        idx24 = idx[:, :TW]
        cost = vp.get("cost", "EUR")
        tax = vp.get("tax", L.PFU)
        kw = dict(cost=cost, tax_rate=tax)
        for f in FRACS:
            W = f * PROJ
            x0, mw = dotation(W, DOT_RATE)
            usd_w = max(0.0, x0 - EUR_CASH)
            contrib_w = np.full(TW, mw)
            inv_w = x0 + contrib_w.sum()
            wed, wrec = {}, {}
            for e in ([0.0, 0.2, 0.4, "LIVA"] if vname in full else [0.0]):
                parts = {"LIVA": 1.0} if e == "LIVA" else {"EQ": e, SAFE: 1 - e}
                r = L.simulate(Rh, idx24, wb(TW, parts), contrib_w, x0, usd_part=usd_w,
                               cost="EUR", tax_rate=tax, record=True)
                wed[e], wrec[e] = r["final"], r["rec"]
                wrows.append({"variant": vname, "f": f, "W": W, "e_mariage": e, "x0": x0, "m_w": mw,
                              "P_manque": float((r["final"] < W - 0.5).mean()),
                              "P_perte_vs_verse": float((r["final"] < inv_w).mean()),
                              "CVaR5_%": cvar_low(r["final"] / inv_w - 1) * 100,
                              "median_€": float(np.median(r["final"])),
                              "manque_CVaR5_€": float(-cvar_low(np.minimum(r["final"] - W, 0))),
                              "MDD_p5_%": float(np.percentile(r["mdd"], 5) * 100),
                              "P_MDD<-25": float((r["mdd"] <= -0.25).mean())})
            for e_lt in E_LT:
                contrib_lt = np.full(T, MONTHLY)
                contrib_lt[:TW] -= mw
                r_lt = L.simulate(Rh, idx, wb(T, {"EQ": e_lt, SAFE: 1 - e_lt}), contrib_lt, C0 - x0,
                                  usd_part=USD_PART - usd_w, checkpoints=(TW, 60, T), record=True, **kw)
                inv60 = (C0 - x0) + contrib_lt[:60].sum()
                inv120 = (C0 - x0) + contrib_lt.sum()
                m = r_lt["mdd"]
                lt = {"LT_P_perte_5a": float((r_lt["cps"][60] < inv60).mean()),
                      "LT_P_perte_10a": float((r_lt["final"] < inv120).mean()),
                      "LT_med_5a_%": float(np.median(r_lt["cps"][60] / inv60 - 1) * 100),
                      "LT_med_10a_%": float(np.median(r_lt["final"] / inv120 - 1) * 100),
                      "LT_CVaR5_5a_%": cvar_low(r_lt["cps"][60] / inv60 - 1) * 100,
                      "LT_CVaR5_10a_%": cvar_low(r_lt["final"] / inv120 - 1) * 100,
                      "LT_TRI_med_10a_%": float(np.median(L.irr_annual(C0 - x0, contrib_lt, r_lt["final"])) * 100),
                      "LT_MDD_med_%": float(np.median(m) * 100),
                      "LT_MDD_p5_%": float(np.percentile(m, 5) * 100),
                      "LT_P_MDD25": float((m <= -0.25).mean()),
                      "LT_P_MDD40": float((m <= -0.40).mean()),
                      "LT_P_MDD50": float((m <= -0.50).mean()),
                      "LT_P_MDD25_5a": float((r_lt["cps"]["mdd60"] <= -0.25).mean())}
                for sname, key in [("S1", 0.0), ("S1-eq", 0.2), ("S1-LIVA", "LIVA")]:
                    if key not in wed:
                        continue
                    pocket = wed[key]
                    surplus = pocket - W
                    tot60 = r_lt["cps"][60] + surplus * (1 + L.LIVA) ** 3
                    tot120 = r_lt["final"] + surplus * (1 + L.LIVA) ** 8
                    mtot = L.mdd_combined([wrec[key], r_lt["rec"]], TW)
                    rows.append(dict(variant=vname, f=f, W=W, e_LT=e_lt, strat=sname,
                                     P_manque=float((pocket < W - 0.5).mean()),
                                     manque_CVaR5=float(-cvar_low(np.minimum(surplus, 0))),
                                     tot60_med=float(np.median(tot60)), tot60_CVaR5=cvar_low(tot60),
                                     tot120_med=float(np.median(tot120)), tot120_CVaR5=cvar_low(tot120),
                                     TOT_MDD24_p5=float(np.percentile(mtot, 5) * 100),
                                     TOT_P_MDD25_24=float((mtot <= -0.25).mean()),
                                     TOT_P_MDD20_24=float((mtot <= -0.20).mean()),
                                     impots_med=float(np.median(r_lt["taxes"])), **lt))
                w_post = wb(1, {"EQ": e_lt, SAFE: 1 - e_lt})[0]
                w_pre = {"S2": wb(1, {"EQ": e_lt * (C0 - x0) / C0, SAFE: 1 - e_lt * (C0 - x0) / C0})[0],
                         "S3": wb(1, {"EQ": e_lt * (1 - f), SAFE: 1 - e_lt * (1 - f)})[0]}
                for sname, wpre in w_pre.items():
                    w = np.tile(w_post, (T, 1))
                    w[:TW] = wpre
                    r = L.simulate(Rh, idx, w, np.full(T, MONTHLY), C0, withdrawal=(TW, W),
                                   usd_part=USD_PART, checkpoints=(60, T), record=True, **kw)
                    wd = r["wd_net"]
                    mtot = L.mdd_combined([r["rec"]], TW)
                    rows.append(dict(variant=vname, f=f, W=W, e_LT=e_lt, strat=sname,
                                     P_manque=float((wd < W - 0.5).mean()),
                                     manque_CVaR5=float(-cvar_low(np.minimum(wd - W, 0))),
                                     tot60_med=float(np.median(r["cps"][60])), tot60_CVaR5=cvar_low(r["cps"][60]),
                                     tot120_med=float(np.median(r["final"])), tot120_CVaR5=cvar_low(r["final"]),
                                     TOT_MDD24_p5=float(np.percentile(mtot, 5) * 100),
                                     TOT_P_MDD25_24=float((mtot <= -0.25).mean()),
                                     TOT_P_MDD20_24=float((mtot <= -0.20).mean()),
                                     impots_med=float(np.median(r["taxes"]))))
            print(vname, f, "ok", flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "results_pockets.csv"), index=False, float_format="%.4f")
    pd.DataFrame(wrows).to_csv(os.path.join(HERE, "results_wedding_pocket.csv"), index=False,
                               float_format="%.4f")
    print("lignes :", len(rows), len(wrows))


if __name__ == "__main__":
    main()
