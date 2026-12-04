"""Agent 06 — attribution factorielle des 4 traders copiés + poche « 4 copies ».

Entrées (lecture seule) :
  ../../01_historique_traders/trader_gain_history_2026-12-04.json   (gains mensuels eToro, USD)
  ../sources/french_raw/*.csv                                        (Kenneth French Data Library)
  ../data/etf_monthly_usd.csv                                        (fetch_etf.py, yfinance)
Sortie : ../data/attribution_results.json + tableaux imprimés.

Conventions (identiques à l'agent 01) : 1er mois (partiel) et décembre 2026 (en cours) exclus ;
fin d'échantillon = 2026-10 (dernier mois des facteurs Developed ; US : 2026-09).
Erreurs-types Newey-West (3 retards ; 6 retards en sensibilité).

MODÈLES PRÉ-DÉCLARÉS (fixés AVANT de lancer les régressions, à partir du portefeuille
de copie ACTUEL au 2026-12-04 et des tags eToro ; voir RAPPORT §1) :
  leandrool  tags Investment Trusts / Technology Services ; META, GOOG, AMZN, MSFT, BTC+MSTR, IB01
             -> Mkt(Dev) + TECH (QQQ-URTH) + BTC
  robchamow  tags Internet Software / Technology Services ; UBER, META, AMZN, GOOG, NVDA, BTC
             -> Mkt(Dev) + TECH + BTC
  Zech       tags Finance / Marine Shipping ; BHF, GFC.PA, 0390.HK, ZIM, HK/Chine ~22 %, small/mid value
             -> Mkt(Dev) + SMB(Dev) + HML(Dev) + SHIP (EW DAC/GSL/ZIM - URTH) + CHINA (MCHI-URTH)
  petelu     tags Aerospace&Defense / Airlines ; RR.L 33 %, KOG.OL 25 %, NAS.OL 21 %, RHM.DE 19 %
             -> Mkt(Dev) + DEF_EU (EW 9 valeurs défense/aéro UE - URTH) + AIR (JETS-URTH)
  Poche      -> Mkt(Dev) + TECH + BTC + DEF_EU + CHINA
Jeu RBSA (Sharpe 1992, commun aux 4, pré-déclaré) : BIL, IWD, QQQ, IWN, EFA, DLS, EEM, MCHI, XLE,
  XLF, GDX, BTC-USD, ITA, DEF_EU (panier), SHIP (panier), JETS.
"""
import json
import sys
from math import erf, sqrt

import numpy as np
import pandas as pd
from scipy import optimize, stats

D = sys.argv[1]
END = pd.Period("2026-10", "M")

# ---------------------------------------------------------------- données traders
G = json.load(open(f"{D}/../01_historique_traders/trader_gain_history_2026-12-04.json"))["traders"]


def trader(u):
    s = pd.Series({pd.Period(m["month"], "M"): m["gain_pct"] / 100 for m in G[u]["monthly"]})
    s = s.iloc[1:]  # 1er mois partiel
    return s[s.index <= END]


TR = {u: trader(u) for u in G}
COPY_START = {"leandrool": "2023-12", "FundManagerZech": "2024-01", "robchamow": "2024-08", "petelu": "2025-08"}
FUNDING = {"leandrool": 1555.0, "FundManagerZech": 1500.0, "robchamow": 1000.0, "petelu": 1043.33}


# ---------------------------------------------------------------- facteurs French
def read_french(path):
    rows = {}
    started = False
    for line in open(path, encoding="latin-1"):
        parts = [p.strip() for p in line.strip().split(",")]
        if parts and parts[0] == "" and len(parts) > 1 and not started:
            cols = parts[1:]
            started = True
            continue
        if started:
            if len(parts) > 1 and parts[0].isdigit() and len(parts[0]) == 6:
                rows[pd.Period(f"{parts[0][:4]}-{parts[0][4:]}", "M")] = [float(x) for x in parts[1:]]
            elif rows:
                break
    df = pd.DataFrame.from_dict(rows, orient="index", columns=cols) / 100
    return df.replace(-0.9999, np.nan)


FR = f"{D}/sources/french_raw"
dev = read_french(f"{FR}/Developed_5_Factors.csv").join(read_french(f"{FR}/Developed_MOM_Factor.csv"))
us = read_french(f"{FR}/F-F_Research_Data_5_Factors_2x3.csv").join(read_french(f"{FR}/F-F_Momentum_Factor.csv"))
exus = read_french(f"{FR}/Developed_ex_US_5_Factors.csv").join(read_french(f"{FR}/Developed_ex_US_MOM_Factor.csv"))
us = us.rename(columns={"Mom": "WML"})
F6 = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "WML"]
RF = dev["RF"]

# ---------------------------------------------------------------- ETF / paniers
E = pd.read_csv(f"{D}/data/etf_monthly_usd.csv", index_col=0)
E.index = pd.PeriodIndex(E.index, freq="M")
DEF9 = ["RHM.DE", "BA.L", "SAF.PA", "LDO.MI", "HO.PA", "SAAB-B.ST", "AIR.PA", "RR.L", "KOG.OL"]
E["DEF_EU_RAW"] = E[DEF9].mean(axis=1, skipna=True)
E["SHIP_RAW"] = E[["DAC", "GSL", "ZIM"]].mean(axis=1, skipna=True)
TH = pd.DataFrame(index=E.index)
TH["TECH"] = E["QQQ"] - E["URTH"]
TH["DEF_EU"] = E["DEF_EU_RAW"] - E["URTH"]
TH["DEF_US"] = E["ITA"] - E["URTH"]
TH["DEF_DFNS"] = E["DFNS.L"] - E["URTH"]
TH["AIR"] = E["JETS"] - E["URTH"]
TH["SHIP"] = E["SHIP_RAW"] - E["URTH"]
TH["DRYBULK"] = E["BDRY"] - E["URTH"]
TH["ENERGY"] = E["XLE"] - E["URTH"]
TH["ISV"] = E["DLS"] - E["URTH"]
TH["CHINA"] = E["MCHI"] - E["URTH"]
TH["GOLD"] = E["GDX"] - E["URTH"]
TH["BTC"] = E["BTC-USD"] - RF.reindex(E.index)

FD = dev[F6].add_suffix("_DEV")
FU = us[F6].add_suffix("_US")
FX = exus[F6].add_suffix("_EXUS")
ALLF = pd.concat([FD, FU, FX, TH], axis=1)

PRE = {
    "leandrool": ["Mkt-RF_DEV", "TECH", "BTC"],
    "robchamow": ["Mkt-RF_DEV", "TECH", "BTC"],
    "FundManagerZech": ["Mkt-RF_DEV", "SMB_DEV", "HML_DEV", "SHIP", "CHINA"],
    "petelu": ["Mkt-RF_DEV", "DEF_EU", "AIR"],
    "POCHE_REELLE": ["Mkt-RF_DEV", "TECH", "BTC", "DEF_EU", "CHINA"],
    "MIX_01": ["Mkt-RF_DEV", "TECH", "BTC", "DEF_EU", "CHINA"],
}
MODELS = {
    "CAPM_DEV": lambda u: ["Mkt-RF_DEV"],
    "FF6_DEV": lambda u: list(FD.columns),
    "FF6_US": lambda u: list(FU.columns),
    "FF6_EXUS": lambda u: list(FX.columns),
    "PRE": lambda u: PRE[u],
    "PRE+FF6_DEV": lambda u: list(dict.fromkeys(list(FD.columns) + PRE[u])),
    # diagnostic seulement (non compté dans la famille de tests) : 6 + 10 régresseurs
    "TOUT_DIAG": lambda u: list(FD.columns) + ["TECH", "DEF_EU", "AIR", "SHIP", "ENERGY", "ISV", "CHINA", "GOLD", "BTC", "DEF_US"],
}
RBSA_SET = ["BIL", "IWD", "QQQ", "IWN", "EFA", "DLS", "EEM", "MCHI", "XLE", "XLF", "GDX", "BTC-USD", "ITA",
            "DEF_EU_RAW", "SHIP_RAW", "JETS"]


# ---------------------------------------------------------------- outils statistiques
def nw_cov(X, e, L):
    XtXi = np.linalg.inv(X.T @ X)
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        Gm = Xe[l:].T @ Xe[:-l]
        S += w * (Gm + Gm.T)
    return XtXi @ S @ XtXi


def ols(y, fac, rf, lags=3):
    df = pd.concat([y.rename("y"), fac, rf.rename("rf")], axis=1).dropna()
    if len(df) < len(fac.columns) + 6:
        return None
    Y = (df["y"] - df["rf"]).values
    X = np.column_stack([np.ones(len(df)), df[fac.columns].values])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    e = Y - X @ b
    n, k = X.shape
    cov = (e @ e / (n - k)) * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    se_nw = np.sqrt(np.diag(nw_cov(X, e, lags)))
    se_nw6 = np.sqrt(np.diag(nw_cov(X, e, 6)))
    tss = ((Y - Y.mean()) ** 2).sum()
    r2 = 1 - (e @ e) / tss
    r2a = 1 - (1 - r2) * (n - 1) / (n - k)
    t_nw = b[0] / se_nw[0]
    p_nw = 2 * stats.t.sf(abs(t_nw), n - k)
    mean_f = df[fac.columns].mean().values
    contrib = {c: float(b[i + 1] * mean_f[i] * 12) for i, c in enumerate(fac.columns)}
    return {
        "n": int(n), "start": str(df.index[0]), "end": str(df.index[-1]), "k": int(k - 1),
        "alpha_ann": float(b[0] * 12), "alpha_se_nw_ann": float(se_nw[0] * 12),
        "t_ols": float(b[0] / se[0]), "t_nw": float(t_nw), "t_nw6": float(b[0] / se_nw6[0]),
        "p_nw_2s": float(p_nw), "r2": float(r2), "r2_adj": float(r2a),
        "excess_ret_ann": float(Y.mean() * 12),
        "betas": {c: float(b[i + 1]) for i, c in enumerate(fac.columns)},
        "t_betas_nw": {c: float(b[i + 1] / se_nw[i + 1]) for i, c in enumerate(fac.columns)},
        "contrib_ann": contrib,
        "resid_vol_ann": float(e.std(ddof=k) * np.sqrt(12)),
        "_b": b.tolist(), "_cols": list(fac.columns),
    }


def rbsa(y, assets, lags=3):
    df = pd.concat([y.rename("y"), assets], axis=1).dropna()
    Y = df["y"].values
    A = df[assets.columns].values
    k = A.shape[1]

    def obj(w):
        r = Y - A @ w
        return (r ** 2).sum()  # Sharpe 1992 minimise la variance ; idem au signe près de la moyenne
    def obj_var(w):
        r = Y - A @ w
        return r.var()
    cons = ({"type": "eq", "fun": lambda w: w.sum() - 1},)
    res = optimize.minimize(obj_var, np.ones(k) / k, method="SLSQP", bounds=[(0, 1)] * k,
                            constraints=cons, options={"ftol": 1e-12, "maxiter": 2000})
    w = res.x
    w[w < 1e-4] = 0
    w = w / w.sum()
    r = Y - A @ w
    n = len(Y)
    X = np.ones((n, 1))
    m = r.mean()
    se_nw = np.sqrt(nw_cov(X, r - 0 * m, lags)[0, 0]) if False else None
    # NW sur la moyenne des résidus de style
    e = r - m
    S = (e @ e) / n
    for l in range(1, lags + 1):
        S += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l]) / n
    se = np.sqrt(S / n)
    t = m / se
    r2 = 1 - r.var() / Y.var()
    return {"n": int(n), "start": str(df.index[0]), "end": str(df.index[-1]),
            "weights": {c: float(x) for c, x in zip(assets.columns, w) if x > 0},
            "selection_ret_ann": float(m * 12), "t_nw": float(t),
            "p_nw_2s": float(2 * stats.t.sf(abs(t), n - 1)),
            "r2": float(r2), "resid_vol_ann": float(r.std(ddof=1) * np.sqrt(12)), "_w": w.tolist(),
            "_cols": list(assets.columns)}


def oos_clone(y, fac, rf, split):
    """Bêtas estimés AVANT `split`, appliqués APRÈS (sans alpha) -> rendement résiduel hors échantillon."""
    pre = ols(y[y.index < split], fac, rf)
    if pre is None:
        return None
    b = np.array(pre["_b"])
    df = pd.concat([y.rename("y"), fac, rf.rename("rf")], axis=1).dropna()
    df = df[df.index >= split]
    if len(df) < 6:
        return None
    Y = (df["y"] - df["rf"]).values
    Xf = df[fac.columns].values
    resid = Y - Xf @ b[1:]
    clone_cum = float(np.prod(1 + df["rf"].values + Xf @ b[1:]) - 1)
    tr_cum = float(np.prod(1 + df["y"].values) - 1)
    n = len(resid)
    m = resid.mean()
    e = resid - m
    S = (e @ e) / n
    for l in range(1, 4):
        S += 2 * (1 - l / 4) * (e[l:] @ e[:-l]) / n
    t = m / np.sqrt(S / n)
    return {"n": n, "start": str(df.index[0]), "end": str(df.index[-1]),
            "resid_ann": float(m * 12), "t_nw": float(t),
            "trader_cum": tr_cum, "clone_cum": clone_cum,
            "alpha_pre_split": pre["alpha_ann"], "t_pre_split": pre["t_nw"]}


def oos_rbsa(y, assets, split):
    pre = rbsa(y[y.index < split], assets)
    w = np.array(pre["_w"])
    df = pd.concat([y.rename("y"), assets], axis=1).dropna()
    df = df[df.index >= split]
    r = df["y"].values - df[assets.columns].values @ w
    n = len(r)
    m = r.mean()
    e = r - m
    S = (e @ e) / n
    for l in range(1, 4):
        S += 2 * (1 - l / 4) * (e[l:] @ e[:-l]) / n
    return {"n": n, "resid_ann": float(m * 12), "t_nw": float(m / np.sqrt(S / n)),
            "trader_cum": float(np.prod(1 + df["y"].values) - 1),
            "clone_cum": float(np.prod(1 + df[assets.columns].values @ w) - 1),
            "weights_pre": {c: round(float(x), 3) for c, x in zip(assets.columns, w) if x > 0}}


# ---------------------------------------------------------------- poches
mix_w = json.load(open(f"{D}/../01_historique_traders/copies_mix_portfolio_stats.json"))["weights"]
idx = sorted(set().union(*[s.index for s in TR.values()]))
P = pd.DataFrame(TR).reindex(idx)
mix = (P[list(mix_w)] * pd.Series(mix_w)).sum(axis=1, min_count=4).dropna()
mix = mix[mix.index >= pd.Period("2020-07", "M")]
# poche réelle approchée : copies actives, poids ∝ financement net (rebalancement mensuel implicite)
rows = {}
for p in P.index:
    if p < pd.Period("2023-12", "M"):
        continue
    act = {u: FUNDING[u] for u in TR if p >= pd.Period(COPY_START[u], "M") and not np.isnan(P.loc[p, u])}
    tot = sum(act.values())
    rows[p] = sum(P.loc[p, u] * w / tot for u, w in act.items())
poche = pd.Series(rows)
SERIES = dict(TR)
SERIES["MIX_01"] = mix
SERIES["POCHE_REELLE"] = poche

# ---------------------------------------------------------------- calculs
OUT = {"_meta": {
    "end": str(END), "nw_lags": 3, "rf": "Kenneth French RF (T-bill 1 mois US)",
    "french_files": ["Developed_5_Factors", "Developed_MOM_Factor", "F-F_Research_Data_5_Factors_2x3",
                     "F-F_Momentum_Factor", "Developed_ex_US_5_Factors", "Developed_ex_US_MOM_Factor"],
    "french_last_month": {"DEV": str(dev.index[-1]), "US": str(us.index[-1]), "EXUS": str(exus.index[-1])},
    "pre_declared": PRE, "rbsa_set": RBSA_SET, "copy_start": COPY_START,
    "def_eu_basket": DEF9, "ship_basket": ["DAC", "GSL", "ZIM (dès 2021-02)"],
}}
for u, y in SERIES.items():
    o = {}
    for mname, f in MODELS.items():
        if u in ("MIX_01", "POCHE_REELLE") and mname in ("FF6_US", "FF6_EXUS"):
            continue
        r = ols(y, ALLF[f(u)], RF)
        if r:
            o[mname] = r
    o["RBSA"] = rbsa(y, E[RBSA_SET])
    # sous-périodes
    sub = {}
    for lab, lo, hi in [("avant_2022", None, "2021-12"), ("depuis_2022", "2022-01", None),
                        ("depuis_copie", COPY_START.get(u, "2023-12"), None)]:
        ys = y.copy()
        if lo:
            ys = ys[ys.index >= pd.Period(lo, "M")]
        if hi:
            ys = ys[ys.index <= pd.Period(hi, "M")]
        if len(ys) < 12:
            continue
        sub[lab] = {}
        for mname in ("CAPM_DEV", "FF6_DEV", "PRE"):
            r = ols(ys, ALLF[MODELS[mname](u)], RF)
            if r:
                sub[lab][mname] = r
        sub[lab]["RBSA"] = rbsa(ys, E[RBSA_SET]) if len(ys) >= 24 else None
    o["sous_periodes"] = sub
    if u in COPY_START:
        sp = pd.Period(COPY_START[u], "M")
        o["oos_clone_PRE"] = oos_clone(y, ALLF[PRE[u]], RF, sp)
        o["oos_clone_FF6_DEV"] = oos_clone(y, ALLF[list(FD.columns)], RF, sp)
        o["oos_clone_RBSA"] = oos_rbsa(y, E[RBSA_SET], sp)
    # sensibilité : variantes de facteur défense / shipping
    if u == "petelu":
        for alt in (["Mkt-RF_DEV", "DEF_US", "AIR"], ["Mkt-RF_DEV", "DEF_EU"], ["Mkt-RF_DEV", "DEF_EU", "DEF_US", "AIR"]):
            o["VAR_" + "+".join(alt)] = ols(y, ALLF[alt], RF)
        y23 = y[y.index >= pd.Period("2023-04", "M")]
        o["VAR_DFNS_depuis_2023-04"] = ols(y23, ALLF[["Mkt-RF_DEV", "DEF_DFNS", "AIR"]], RF)
        o["VAR_DEF_EU_depuis_2023-04"] = ols(y23, ALLF[["Mkt-RF_DEV", "DEF_EU", "AIR"]], RF)
    if u == "FundManagerZech":
        for alt in (["Mkt-RF_DEV", "SMB_DEV", "HML_DEV", "SHIP", "CHINA", "ISV"],
                    ["Mkt-RF_DEV", "SMB_DEV", "HML_DEV", "SHIP", "DRYBULK", "CHINA"],
                    ["Mkt-RF_EXUS", "SMB_EXUS", "HML_EXUS", "WML_EXUS", "SHIP", "CHINA"],
                    ["Mkt-RF_DEV", "SMB_DEV", "HML_DEV", "CHINA"]):
            o["VAR_" + "+".join(alt)] = ols(y, ALLF[alt], RF)
        # 2020-2021 : qu'explique le shipping ?
        y2021 = y[(y.index >= pd.Period("2020-01", "M")) & (y.index <= pd.Period("2021-12", "M"))]
        o["VAR_2020-21_PRE"] = ols(y2021, ALLF[PRE[u]], RF)
        o["VAR_2020-21_CAPM"] = ols(y2021, ALLF[["Mkt-RF_DEV"]], RF)
    if u in ("leandrool", "robchamow"):
        o["VAR_+WML+HML"] = ols(y, ALLF[["Mkt-RF_DEV", "TECH", "BTC", "WML_DEV", "HML_DEV"]], RF)
    # ---- variantes POST HOC (décidées après lecture des premiers résultats ; non comptées dans la famille)
    if u == "robchamow":
        yz = y[y != 0]  # 11 mois exactement à 0,00 % (2021-07 -> 2022-05) : compte inactif
        for mname in ("CAPM_DEV", "FF6_DEV", "PRE", "PRE+FF6_DEV"):
            o["POSTHOC_sans_mois_inactifs_" + mname] = ols(yz, ALLF[MODELS[mname](u)], RF)
    if u == "FundManagerZech":
        o["POSTHOC_PRE+BTC"] = ols(y, ALLF[PRE[u] + ["BTC"]], RF)
        o["POSTHOC_PRE+BTC_depuis_2022"] = ols(y[y.index >= pd.Period("2022-01", "M")], ALLF[PRE[u] + ["BTC"]], RF)
        o["POSTHOC_2020-21_PRE+BTC"] = ols(y[(y.index >= pd.Period("2020-01", "M")) & (y.index <= pd.Period("2021-12", "M"))], ALLF[PRE[u] + ["BTC"]], RF)
        o["POSTHOC_PRE+BTC_avant_2022"] = ols(y[y.index <= pd.Period("2021-12", "M")], ALLF[PRE[u] + ["BTC"]], RF)
    OUT[u] = o

# ---------------------------------------------------------------- placebo : ETF passifs dans les mêmes modèles
# Si un ETF passif (sans aucune compétence) affiche le même « alpha » FF6, cet alpha est une exposition achetable.
PLACEBO = {}
for t in ("QQQ", "IWF", "SPY", "URTH", "BTC-USD", "DEF_EU_RAW", "MCHI", "DLS"):
    PLACEBO[t] = {}
    for lab, lo in (("2020-07..2026-10", "2020-07"), ("2016-05..2026-10", "2016-05")):
        y = E[t][(E.index >= pd.Period(lo, "M")) & (E.index <= END)]
        PLACEBO[t][lab] = {m: ols(y, ALLF[MODELS[m]("leandrool")], RF) for m in ("CAPM_DEV", "FF6_DEV", "FF6_US")}
# mélange passif « style leandrool/robchamow » : 85 % QQQ + 15 % BTC (pondérations fixes, rebalancement mensuel)
ymix = (0.85 * E["QQQ"] + 0.15 * E["BTC-USD"])
ymix = ymix[(ymix.index >= pd.Period("2020-07", "M")) & (ymix.index <= END)]
PLACEBO["85QQQ_15BTC"] = {"2020-07..2026-10": {m: ols(ymix, ALLF[MODELS[m]("leandrool")], RF)
                                              for m in ("CAPM_DEV", "FF6_DEV", "FF6_US", "FF6_EXUS")}}
# alpha DIFFÉRENTIEL : (trader − 85 % QQQ − 15 % BTC) régressé sur les facteurs (le placebo est soustrait mois par mois)
mixfull = 0.85 * E["QQQ"] + 0.15 * E["BTC-USD"]
for u in ("leandrool", "robchamow"):
    yd = (TR[u] - mixfull.reindex(TR[u].index) + RF.reindex(TR[u].index)).dropna()
    PLACEBO["DIFF_" + u + "_moins_85QQQ_15BTC"] = {"plein": {m: ols(yd, ALLF[MODELS[m](u)], RF)
                                                       for m in ("CAPM_DEV", "FF6_DEV", "FF6_US", "FF6_EXUS")}}
OUT["_placebo"] = PLACEBO
for t, dd in PLACEBO.items():
    for lab, mm in dd.items():
        print("PLACEBO", t, lab, " ".join(f"{m}: a={r['alpha_ann']*100:+.1f}% t={r['t_nw']:+.2f} R2={r['r2']:.2f}" for m, r in mm.items() if r))

# ---------------------------------------------------------------- correction multiple
fam = []
for u in TR:
    for m in ("CAPM_DEV", "FF6_DEV", "FF6_US", "FF6_EXUS", "PRE", "PRE+FF6_DEV", "RBSA"):
        r = OUT[u].get(m)
        if r:
            a = r.get("alpha_ann", r.get("selection_ret_ann"))
            fam.append((u, m, a, r["t_nw"], r["p_nw_2s"]))
fam.sort(key=lambda x: x[4])
M = len(fam)
holm = []
run = 0
for i, (u, m, a, t, p) in enumerate(fam):
    adj = min(1.0, max(run, (M - i) * p))
    run = adj
    holm.append({"trader": u, "model": m, "alpha_ann": a, "t_nw": t, "p_2s": p, "p_holm": adj,
                 "p_bonf": min(1.0, M * p)})
# BH-FDR
bh = [None] * M
prev = 1.0
for i in range(M - 1, -1, -1):
    prev = min(prev, fam[i][4] * M / (i + 1))
    bh[i] = prev
for i in range(M):
    holm[i]["q_bh"] = bh[i]
OUT["_multiple_testing"] = {"family_size": M, "tests": holm}
# famille sous-périodes (CAPM, FF6, PRE x 3 sous-périodes x 4 traders)
fam2 = []
for u in TR:
    for lab, d in OUT[u]["sous_periodes"].items():
        for m in ("CAPM_DEV", "FF6_DEV", "PRE"):
            if d.get(m):
                fam2.append((u, lab, m, d[m]["t_nw"], d[m]["p_nw_2s"]))
M2 = len(fam2)
OUT["_multiple_testing_sub"] = {"family_size": M2, "min_p": min(x[4] for x in fam2),
                                "min_p_bonf": min(1, M2 * min(x[4] for x in fam2)),
                                "best": max(fam2, key=lambda x: x[3])}


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not str(k).startswith("_") or k in ("_meta", "_multiple_testing", "_multiple_testing_sub", "_placebo")}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


json.dump(clean(OUT), open(f"{D}/data/attribution_results.json", "w"), indent=1, ensure_ascii=False, default=str)

# ---------------------------------------------------------------- impression
pd.set_option("display.width", 250)
for u in SERIES:
    print(f"\n######## {u}")
    for m, r in OUT[u].items():
        if m in ("sous_periodes",) or m.startswith("oos") or r is None:
            continue
        if m == "RBSA":
            print(f"  {m:40s} n={r['n']} sel={r['selection_ret_ann']*100:+.1f}% t={r['t_nw']:+.2f} R2={r['r2']:.2f} "
                  + " ".join(f"{k}:{v:.2f}" for k, v in sorted(r['weights'].items(), key=lambda x: -x[1])))
            continue
        print(f"  {m:40s} n={r['n']} {r['start']}..{r['end']} a={r['alpha_ann']*100:+.1f}% t={r['t_nw']:+.2f} "
              f"(ols {r['t_ols']:+.2f}, nw6 {r['t_nw6']:+.2f}) R2={r['r2']:.2f} adj={r['r2_adj']:.2f} | "
              + " ".join(f"{k}:{v:+.2f}({r['t_betas_nw'][k]:+.1f})" for k, v in r['betas'].items()))
    for lab, d in OUT[u]["sous_periodes"].items():
        for m, r in d.items():
            if r is None:
                continue
            if m == "RBSA":
                print(f"    [{lab}] RBSA n={r['n']} sel={r['selection_ret_ann']*100:+.1f}% t={r['t_nw']:+.2f} R2={r['r2']:.2f}")
            else:
                print(f"    [{lab}] {m:12s} n={r['n']} a={r['alpha_ann']*100:+.1f}% t={r['t_nw']:+.2f} R2={r['r2']:.2f} "
                      + " ".join(f"{k}:{v:+.2f}" for k, v in r['betas'].items()))
    for k in ("oos_clone_PRE", "oos_clone_FF6_DEV", "oos_clone_RBSA"):
        if OUT[u].get(k):
            print(f"    {k}: {json.dumps(OUT[u][k])}")
print("\nFAMILLE", M)
for h in holm:
    print(f"  {h['trader']:16s} {h['model']:12s} a={h['alpha_ann']*100:+5.1f}% t={h['t_nw']:+.2f} p={h['p_2s']:.3f} holm={h['p_holm']:.3f} bh={h['q_bh']:.3f}")
print("SUB", OUT["_multiple_testing_sub"])
