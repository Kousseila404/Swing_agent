"""Agent 05 — test de persistance walk-forward sur l'univers des Popular Investors eToro.

Calendar-time (Jegadeesh-Titman / Carhart) : à chaque fin de trimestre T, on classe les traders
éligibles sur L mois passés (gain composé, Sharpe, alpha CAPM vs MSCI World USD), on forme
quintiles + top-10, on détient H mois (équipondéré, rebalancé mensuellement) ; chaque mois t,
le portefeuille = moyenne des cohortes actives (T < t <= T+H). Erreurs-types Newey-West
(retards = H) et block bootstrap (blocs de 12 mois).

Usage : python3 persistence.py [--universe pi|all] > ../out/persistence_<u>.txt
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (H as CALC, block_boot_mean, capm, load_bench, load_panel, nw_capm, nw_mean)  # noqa: E402

OUT = os.path.join(CALC, "..", "out")
os.makedirs(OUT, exist_ok=True)
UNIV = "pi"
if "--universe" in sys.argv:
    UNIV = sys.argv[sys.argv.index("--universe") + 1]

if UNIV == "pi":
    R, META, NAMES = load_panel("gain", ("rankings_pi_LastTwoYears.json",))
else:
    R1, M1, N1 = load_panel("gain", ("rankings_pi_LastTwoYears.json",))
    R2, M2, N2 = load_panel("gain_nonpi", ("rankings_nonpi_copied_LastTwoYears.json",))
    R = R1.join(R2, how="outer")
    META = {**M1, **M2}
    NAMES = {**N1, **N2}
B = load_bench()
CUTOFF = None
if "--cutoff" in sys.argv:  # tronque formation ET détention (ex. 2024-11 : avant la fenêtre qui fait le statut PI actuel)
    CUTOFF = pd.Period(sys.argv[sys.argv.index("--cutoff") + 1], "M")
    R = R.loc[R.index <= CUTOFF]
    UNIV = f"{UNIV}_cut{CUTOFF}"
R = R.loc[R.index >= B.index[1]]
B = B.reindex(R.index)
W, RF = B["world"], B["rf"]
COPIED = {"leandrool": None, "FundManagerZech": None, "robchamow": None, "petelu": None}
for c, n in NAMES.items():
    if n in COPIED:
        COPIED[n] = c

# Contrôle qualité : mois extrêmes (rendement pondéré dans le temps d'eToro, pas de levier caché > 100 %)
EXTREME = (R.abs() > 1.0).sum().sum()
R = R.clip(lower=-1.0)  # aucun rendement mensuel < -100 %
if "--winsor" in sys.argv:  # robustesse : mois bornés à ±50 % (comptes minuscules / dépôts mal traités)
    R = R.clip(-0.5, 0.5)
    UNIV = f"{UNIV}_winsor"

months = R.index


def eligible(T, L):
    """traders avec L mois complets se terminant en T, au moins 2/3 de mois non nuls (actifs)."""
    i = months.get_loc(T)
    if i - L + 1 < 0:
        return None
    win = R.iloc[i - L + 1: i + 1]
    ok = win.notna().all() & ((win != 0).sum() >= 2 * L / 3)
    return win.loc[:, ok]


def metrics(win, T, L):
    i = months.get_loc(T)
    w = W.iloc[i - L + 1: i + 1].values
    rf = RF.iloc[i - L + 1: i + 1].values
    X = win.values
    gain = np.prod(1 + X, axis=0) - 1
    ex = X - rf[:, None]
    sd = X.std(axis=0, ddof=1)
    sharpe = np.where(sd > 0, ex.mean(axis=0) / np.where(sd > 0, sd, 1) * np.sqrt(12), np.nan)
    we = w - rf
    xm = we - we.mean()
    beta = (xm[:, None] * (ex - ex.mean(axis=0))).sum(axis=0) / (xm @ xm)
    alpha = (ex.mean(axis=0) - beta * we.mean()) * 12
    vol = sd * np.sqrt(12)
    return pd.DataFrame({"gain": gain, "sharpe": sharpe, "alpha": alpha, "beta": beta, "vol": vol},
                        index=win.columns)


def quint(s, q=5):
    return pd.qcut(s.rank(method="first"), q, labels=False) + 1  # 5 = meilleur


# ---------------------------------------------------------------------------------------------
# 1) Portefeuilles calendar-time
# ---------------------------------------------------------------------------------------------
FORM = [m for m in months if m.month in (3, 6, 9, 12) and m >= pd.Period("2012-12", "M") and m < months[-1]]


def build_cohorts(L, metric, H, extra_filter=None, topn=(10,)):
    """retourne dict portefeuille -> DataFrame (index mois, colonnes cohortes) des rendements EW."""
    ports = {}
    sizes = []
    for T in FORM:
        win = eligible(T, L)
        if win is None or win.shape[1] < 25:
            continue
        m = metrics(win, T, L)
        if extra_filter is not None:
            m = m[extra_filter(m)]
            if len(m) < 4:
                continue
        s = m[metric].dropna()
        if len(s) < 25 and extra_filter is None:
            continue
        i = months.get_loc(T)
        fut = R.iloc[i + 1: i + 1 + H]
        if fut.empty:
            continue
        groups = {}
        if extra_filter is None:
            qq = quint(s)
            for k in range(1, 6):
                groups[f"Q{k}"] = qq.index[qq == k]
            groups["ALL"] = s.index
        for n in topn:
            groups[f"TOP{n}"] = s.sort_values(ascending=False).index[:n]
        sizes.append((str(T), len(s)))
        for g, mem in groups.items():
            r = fut[mem].mean(axis=1)  # EW, membres manquants ignorés ce mois-là
            ports.setdefault(g, {})[str(T)] = r
    out = {g: pd.DataFrame(v) for g, v in ports.items()}
    return out, sizes


def calendar(ports):
    return {g: df.mean(axis=1) for g, df in ports.items()}  # moyenne des cohortes actives


def summarize(series, H, label):
    rows = []
    w = W.reindex(series["ALL"].index if "ALL" in series else list(series.values())[0].index)
    for g, r in series.items():
        r = r.dropna()
        ww = W.reindex(r.index).values
        rf = RF.reindex(r.index).values
        a, b, se, t, n = nw_capm(r.values - rf, ww - rf, H)
        ex_mu, ex_se, _ = nw_mean(r.values - ww, H)
        rows.append(dict(port=g, n=n, ann_ret=(1 + r).prod() ** (12 / n) - 1,
                         ex_world=ex_mu * 12, t_ex=ex_mu / ex_se, alpha=a * 12, t_alpha=t, beta=b,
                         start=str(r.index[0]), end=str(r.index[-1])))
    return pd.DataFrame(rows).set_index("port")


def spread(series, a="Q5", b="Q1", H=12):
    d = (series[a] - series[b]).dropna()
    mu, se, n = nw_mean(d.values, H)
    ci, bse = block_boot_mean(d.values, 12)
    return dict(spread_ann=mu * 12, t_nw=mu / se, boot_ci=(ci[0] * 12, ci[1] * 12), n=n)


RESULTS = {"universe": UNIV, "n_traders": int(R.shape[1]), "extreme_months_gt100pct": int(EXTREME)}
lines = []
P = lines.append
P(f"Univers {UNIV} : {R.shape[1]} traders, mois {months[0]}..{months[-1]} ; mois |r|>100 % : {EXTREME}")
cnt = R.notna().sum(axis=1)
P("Traders avec donnée par année (déc.) : " + ", ".join(f"{m.year}:{int(cnt[m])}" for m in months if m.month == 12))

CT = {}
for metric in ("gain", "sharpe", "alpha"):
    for L in (12, 24, 36):
        for Hh in (12, 24):
            ports, sizes = build_cohorts(L, metric, Hh)
            if not ports:
                continue
            ser = calendar(ports)
            tab = summarize(ser, Hh, f"{metric}-{L}-{Hh}")
            sp = spread(ser, "Q5", "Q1", Hh)
            sp10 = spread(ser, "TOP10", "ALL", Hh)
            key = f"{metric}|L{L}|H{Hh}"
            CT[key] = dict(table=tab.round(4).to_dict(orient="index"), spread_Q5_Q1=sp, spread_TOP10_ALL=sp10,
                           n_cohorts=len(sizes), median_eligible=int(np.median([s for _, s in sizes])),
                           first=sizes[0][0], last=sizes[-1][0])
            P(f"\n=== tri={metric} L={L} H={Hh} : {len(sizes)} cohortes trimestrielles {sizes[0][0]}..{sizes[-1][0]}, "
              f"éligibles médian {int(np.median([s for _, s in sizes]))}")
            P(tab[["ann_ret", "ex_world", "t_ex", "alpha", "t_alpha", "beta", "n"]].round(3).to_string())
            P(f"Q5-Q1 : {sp['spread_ann']*100:+.1f} %/an, t_NW {sp['t_nw']:.2f}, IC95 bootstrap "
              f"[{sp['boot_ci'][0]*100:+.1f} ; {sp['boot_ci'][1]*100:+.1f}]")
            P(f"TOP10-ALL : {sp10['spread_ann']*100:+.1f} %/an, t_NW {sp10['t_nw']:.2f}, IC95 "
              f"[{sp10['boot_ci'][0]*100:+.1f} ; {sp10['boot_ci'][1]*100:+.1f}]")
RESULTS["calendar_time"] = CT

# ---------------------------------------------------------------------------------------------
# 2) Cohortes annuelles (décembre) : IC de Spearman, transitions, part battant MSCI World
# ---------------------------------------------------------------------------------------------
P("\n\n##### Cohortes annuelles (formation fin décembre)")
ANN = [m for m in FORM if m.month == 12]


def future_stats(cols, T, Hh, need):
    i = months.get_loc(T)
    fut = R.iloc[i + 1: i + 1 + Hh][cols]
    if len(fut) < Hh:
        return None
    ok = fut.notna().sum() >= need
    fut = fut.loc[:, ok]
    g = (1 + fut.fillna(0)).prod() - 1
    w = W.iloc[i + 1: i + 1 + Hh].values
    rf = RF.iloc[i + 1: i + 1 + Hh].values
    wg = np.prod(1 + w) - 1
    al = {}
    for c in fut.columns:
        al[c] = capm(fut[c], pd.Series(w, index=fut.index), pd.Series(rf, index=fut.index))["a"]
    return pd.DataFrame({"fgain": g, "falpha": pd.Series(al)}), wg


IC = {}
TRANS = {}
HIT = []
for L in (12, 24, 36):
    for Hh in (12, 24):
        for metric in ("gain", "sharpe", "alpha"):
            ics, icsa = [], []
            tm = np.zeros((5, 5))
            for T in ANN:
                win = eligible(T, L)
                if win is None or win.shape[1] < 25:
                    continue
                m = metrics(win, T, L)
                fs = future_stats(list(m.index), T, Hh, need=Hh - 1)
                if fs is None:
                    continue
                f, wg = fs
                d = m.join(f, how="inner").dropna(subset=[metric, "fgain"])
                if len(d) < 25:
                    continue
                ics.append(stats.spearmanr(d[metric], d["fgain"]).correlation)
                icsa.append(stats.spearmanr(d[metric], d["falpha"]).correlation)
                qp, qf = quint(d[metric]), quint(d["fgain"])
                for a_, b_ in zip(qp, qf):
                    tm[a_ - 1, b_ - 1] += 1
                if metric == "gain" and L == 24:
                    top = d[qp == 5]
                    HIT.append(dict(T=str(T), H=Hh, n=len(d), n_top=len(top), world=wg,
                                    top_mean=top["fgain"].mean(), all_mean=d["fgain"].mean(),
                                    top_med=top["fgain"].median(), all_med=d["fgain"].median(),
                                    top_beat_world=(top["fgain"] > wg).mean(),
                                    all_beat_world=(d["fgain"] > wg).mean(),
                                    top10_mean=d.sort_values("gain").tail(10)["fgain"].mean()))
            if not ics:
                continue
            lag = 1 if Hh == 24 else 0
            mu, se, n = nw_mean(np.array(ics), lag)
            mua, sea, _ = nw_mean(np.array(icsa), lag)
            IC[f"{metric}|L{L}|H{Hh}"] = dict(ic_gain=mu, t=mu / se, ic_alpha=mua, t_alpha=mua / sea, n=n,
                                             ics=[round(float(x), 3) for x in ics])
            tmr = tm / tm.sum(axis=1, keepdims=True)
            TRANS[f"{metric}|L{L}|H{Hh}"] = dict(counts=tm.astype(int).tolist(), rows=tmr.round(3).tolist(),
                                                 stay_top=tmr[4, 4], top_to_bottom=tmr[4, 0])
P("IC de Spearman (critère passé -> gain futur / alpha futur), moyenne des cohortes annuelles :")
for k, v in IC.items():
    P(f"  {k:22s} IC_gain {v['ic_gain']:+.3f} (t {v['t']:+.2f})  IC_alpha {v['ic_alpha']:+.3f} "
      f"(t {v['t_alpha']:+.2f})  n={v['n']}  {v['ics']}")
P("\nTransitions quintile passé -> quintile futur (ligne = Q passé 1..5 ; col = Q futur 1..5) :")
for k in ("gain|L24|H24", "gain|L12|H12", "alpha|L36|H24", "sharpe|L24|H24"):
    if k in TRANS:
        P(f"  {k}: rester dans Q5 = {TRANS[k]['stay_top']:.1%}, Q5->Q1 = {TRANS[k]['top_to_bottom']:.1%}")
        for row in TRANS[k]["rows"]:
            P("     " + "  ".join(f"{x:5.1%}" for x in row))
RESULTS["ic"] = IC
RESULTS["transitions"] = {k: {kk: (vv if not isinstance(vv, np.floating) else float(vv)) for kk, vv in v.items()}
                          for k, v in TRANS.items()}
hit = pd.DataFrame(HIT)
if len(hit):
    P("\nTop quintile (gain 24 mois) vs univers et MSCI World, cohortes annuelles :")
    P(hit.round(3).to_string(index=False))
    RESULTS["hit"] = hit.round(4).to_dict(orient="records")

# ---------------------------------------------------------------------------------------------
# 3) Règle « comme l'utilisateur » : top gain 24 mois, risque <= 5 (proxy volatilité), levier faible
# ---------------------------------------------------------------------------------------------
P("\n\n##### Règle « comme l'utilisateur »")
# calibration du proxy : volatilité 24 mois (déc. 2024 - nov. 2026) vs RiskScore actuel
last = months[-1]
win = R.loc[last - 23: last]
okc = win.notna().all() & ((win != 0).sum() >= 16)
vol24 = win.loc[:, okc].std() * np.sqrt(12)
rs = pd.Series({c: META.get(c, {}).get("RiskScore") for c in vol24.index}).dropna()
mrs = pd.Series({c: META.get(c, {}).get("MaxMonthlyRiskScore") for c in vol24.index}).dropna()
v = vol24.reindex(rs.index)
best = None
for thr in np.arange(0.08, 0.45, 0.005):
    pred = v <= thr
    truth = rs <= 5
    ba = 0.5 * ((pred & truth).sum() / truth.sum() + (~pred & ~truth).sum() / (~truth).sum())
    if best is None or ba > best[1]:
        best = (thr, ba)
V5 = float(best[0])
P(f"Proxy risk score <= 5 : vol annualisée 24 mois <= {V5:.1%} (exactitude équilibrée {best[1]:.1%}) ; "
  "médiane vol par RiskScore : " + ", ".join(f"{k}:{v[rs == k].median():.0%}" for k in sorted(rs.unique()) if (rs == k).sum() >= 5))
RESULTS["risk_proxy"] = dict(vol_threshold=V5, balanced_accuracy=float(best[1]),
                             median_vol_by_rs={int(k): float(v[rs == k].median()) for k in sorted(rs.unique())})
lowlev = {c for c, mm in META.items() if (mm.get("LowLeveragePct") or 0) >= 90 and (mm.get("HighLeveragePct") or 0) == 0}

RULE = {}
for variant, filt in {
    "gain24_vol<=v5": lambda m: m["vol"] <= V5,
    "gain24_vol<=v5_levfaible(actuel)": lambda m: (m["vol"] <= V5) & m.index.isin(list(lowlev)),
    "gain24_sans_filtre": lambda m: m["vol"] < 99,
}.items():
    for Hh in (12, 24):
        ports, sizes = build_cohorts(24, "gain", Hh, extra_filter=filt, topn=(4, 10))
        ports_all, _ = build_cohorts(24, "gain", Hh)
        ser = calendar(ports)
        ser["ALL"] = calendar(ports_all)["ALL"]
        tab = summarize(ser, Hh, variant)
        sp4 = spread(ser, "TOP4", "ALL", Hh)
        sp10 = spread(ser, "TOP10", "ALL", Hh)
        RULE[f"{variant}|H{Hh}"] = dict(table=tab.round(4).to_dict(orient="index"), top4_vs_all=sp4,
                                         top10_vs_all=sp10, n_cohorts=len(sizes))
        P(f"\n-- {variant}, H={Hh} ({len(sizes)} cohortes)")
        P(tab[["ann_ret", "ex_world", "t_ex", "alpha", "t_alpha", "beta", "n"]].round(3).to_string())
        # cohortes annuelles : TOP10 vs World sur H mois
        rel = []
        for T in [c for c in ports["TOP10"].columns if c.endswith("-12")]:
            r = ports["TOP10"][T].dropna()
            if len(r) < Hh:
                continue
            w = W.reindex(r.index)
            rel.append(((1 + r).prod() - 1) - ((1 + w).prod() - 1))
        if rel:
            P(f"   TOP10 cohortes de décembre : écart cumulé vs World sur {Hh} mois, médiane {np.median(rel):+.1%}, "
              f"battu dans {np.mean(np.array(rel) > 0):.0%} des {len(rel)} cohortes : " + ", ".join(f"{x:+.0%}" for x in rel))
            RULE[f"{variant}|H{Hh}"]["dec_cohorts_rel_world"] = [float(x) for x in rel]
RESULTS["user_rule"] = RULE

# ---------------------------------------------------------------------------------------------
# 4) Biais du survivant : on réinjecte des « morts » simulées
# ---------------------------------------------------------------------------------------------
P("\n\n##### Borne du biais du survivant (morts simulées)")


def surv_sim(h_year, X, tilt, L=24, Hh=12, reps=10, seed=7, metric="gain"):
    """chaque membre d'une cohorte meurt au mois k ~ géométrique(h mensuel) ; rendement X ce mois-là,
    puis sort du portefeuille. tilt=True : hazard proportionnel au rang de volatilité (moyenne h)."""
    rng = np.random.default_rng(seed)
    acc = {"Q5": [], "Q1": [], "ALL": [], "TOP10": [], "RULE10": []}
    for rep in range(reps):
        ports = {}
        for T in FORM:
            win = eligible(T, L)
            if win is None or win.shape[1] < 25:
                continue
            m = metrics(win, T, L)
            i = months.get_loc(T)
            fut = R.iloc[i + 1: i + 1 + Hh][m.index].copy()
            if fut.empty:
                continue
            hy = np.full(len(m), h_year)
            if tilt:
                hy = np.clip(h_year * 2 * m["vol"].rank(pct=True).values, 0, 0.95)
            hm = 1 - (1 - hy) ** (1 / 12)
            k = rng.geometric(np.maximum(hm, 1e-9))  # mois de mort (1 = premier mois)
            arr = fut.values
            for j in range(arr.shape[1]):
                if k[j] <= arr.shape[0]:
                    arr[k[j] - 1, j] = X
                    arr[k[j]:, j] = np.nan
            fut = pd.DataFrame(arr, index=fut.index, columns=fut.columns)
            s = m[metric]
            qq = quint(s)
            rule = m[m["vol"] <= V5][metric].sort_values(ascending=False).index[:10]
            for g, mem in {"Q5": qq.index[qq == 5], "Q1": qq.index[qq == 1], "ALL": s.index,
                           "TOP10": s.sort_values(ascending=False).index[:10], "RULE10": rule}.items():
                ports.setdefault(g, {})[str(T)] = fut[mem].mean(axis=1)
        for g, v in ports.items():
            r = pd.DataFrame(v).mean(axis=1).dropna()
            acc[g].append((r - W.reindex(r.index)).mean() * 12)
    return {g: float(np.mean(v)) for g, v in acc.items()}


SURV = {}
for h_year, X, tilt in [(0.0, 0.0, False), (0.05, -0.5, False), (0.10, -0.5, False), (0.10, -1.0, False),
                        (0.10, -0.5, True), (0.20, -0.5, True), (0.20, -1.0, True), (0.30, -1.0, True)]:
    res = surv_sim(h_year, X, tilt, reps=1 if h_year == 0 else 10)
    SURV[f"h{h_year:.2f}|X{X}|tilt{tilt}"] = res
    P(f"  hazard {h_year:.0%}/an, perte à la mort {X:+.0%}, {'hazard ∝ volatilité' if tilt else 'hazard uniforme'} : "
      + ", ".join(f"{g} {v*100:+.1f} pts/an vs World" for g, v in res.items()))
P("  -- même simulation, tri sur l'alpha 36 mois, détention 24 mois (le seul signal de persistance du §2) :")
for h_year, X, tilt in [(0.0, 0.0, False), (0.10, -0.5, False), (0.10, -0.5, True), (0.20, -0.5, True), (0.20, -1.0, True)]:
    res = surv_sim(h_year, X, tilt, L=36, Hh=24, reps=1 if h_year == 0 else 10, metric="alpha")
    SURV[f"alpha36|h{h_year:.2f}|X{X}|tilt{tilt}"] = res
    P(f"  hazard {h_year:.0%}/an, perte {X:+.0%}, {'∝ vol' if tilt else 'uniforme'} : "
      + ", ".join(f"{g} {v*100:+.1f}" for g, v in res.items()) + f" ; Q5−Q1 {100*(res['Q5']-res['Q1']):+.1f} pts/an")
RESULTS["survivorship"] = SURV

# Décomposition du signal alpha (L36/H24) : alpha CAPM de l'écart Q5−Q1, et filtre vol <= V5 (traders copiables)
P("\n##### Signal alpha 36 mois -> 24 mois : décomposition")
for lab, filt in (("tous", None), ("vol<=V5", lambda m: m["vol"] <= V5)):
    if filt is None:
        ports, sizes = build_cohorts(36, "alpha", 24)
    else:
        # quintiles à l'intérieur du sous-univers peu volatil
        ports, sizes = {}, []
        for T in FORM:
            win = eligible(T, 36)
            if win is None or win.shape[1] < 25:
                continue
            m = metrics(win, T, 36)
            m = m[filt(m)]
            if len(m) < 25:
                continue
            i = months.get_loc(T)
            fut = R.iloc[i + 1: i + 25]
            if fut.empty:
                continue
            qq = quint(m["alpha"])
            sizes.append((str(T), len(m)))
            for g, mem in {"Q1": qq.index[qq == 1], "Q5": qq.index[qq == 5], "ALL": m.index,
                           "TOP10": m["alpha"].sort_values(ascending=False).index[:10]}.items():
                ports.setdefault(g, {})[str(T)] = fut[mem].mean(axis=1)
        ports = {g: pd.DataFrame(v) for g, v in ports.items()}
    ser = calendar(ports)
    d = (ser["Q5"] - ser["Q1"]).dropna()
    a_, b_, se_, t_, n_ = nw_capm(d.values, (W.reindex(d.index) - RF.reindex(d.index)).values, 24)
    tab = summarize(ser, 24, lab)
    P(f"  [{lab}] {len(sizes)} cohortes, éligibles médian {int(np.median([s for _, s in sizes]))} ; "
      f"Q5−Q1 alpha CAPM {a_*1200:+.1f} %/an (t NW {t_:+.2f}), beta de l'écart {b_:+.2f}")
    P(tab[["ann_ret", "ex_world", "t_ex", "alpha", "t_alpha", "beta", "n"]].round(3).to_string())
    RESULTS[f"alpha_signal_{lab}"] = dict(spread_alpha=a_ * 12, t=t_, beta=b_, table=tab.round(4).to_dict(orient="index"))

# Où étaient les 4 traders copiés à la date de sélection (fin 2023) ?
P("\nRang des 4 traders copiés au 2023-12 (L=24, gain) :")
T = pd.Period("2023-12", "M")
win = eligible(T, 24) if T in months else None
if win is None:
    T = months[-1]
    win = eligible(T, 24)
m = metrics(win, T, 24)
m["pct_gain"] = m["gain"].rank(pct=True)
m["pct_alpha"] = m["alpha"].rank(pct=True)
pos = {}
for n_, c in COPIED.items():
    if c in m.index:
        pos[n_] = dict(gain24=float(m.loc[c, "gain"]), pct_gain=float(m.loc[c, "pct_gain"]),
                       vol=float(m.loc[c, "vol"]), pct_alpha=float(m.loc[c, "pct_alpha"]))
        P(f"  {n_}: gain24 {m.loc[c,'gain']:+.0%}, percentile {m.loc[c,'pct_gain']:.0%}, vol {m.loc[c,'vol']:.0%}, "
          f"percentile alpha {m.loc[c,'pct_alpha']:.0%} (parmi {len(m)})")
    else:
        P(f"  {n_}: non éligible au 2023-12 (cid {c})")
RESULTS["copied_rank_2023_12"] = pos

with open(os.path.join(OUT, f"persistence_{UNIV}.json"), "w") as f:
    json.dump(RESULTS, f, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
print("\n".join(lines))
