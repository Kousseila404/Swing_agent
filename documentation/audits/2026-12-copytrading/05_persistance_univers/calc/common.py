"""Chargement commun : panel mensuel des traders (USD, rendement pondéré dans le temps eToro)
et indices. Mois m = rendement du mois civil m (point eToro 'start' = 1er du mois)."""
import glob
import json
import os

import numpy as np
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(H, "..", "raw")
LAST_FULL = pd.Period("2026-11", "M")  # décembre 2026 partiel exclu


def load_panel(sub="gain", rank_files=("rankings_pi_LastTwoYears.json",)):
    meta = {}
    for rf in rank_files:
        p = os.path.join(RAW, rf)
        if os.path.exists(p):
            for it in json.load(open(p))["items"]:
                meta[it["CustomerId"]] = it
    cols = {}
    for f in glob.glob(os.path.join(RAW, sub, "*.json")):
        d = json.load(open(f))
        if not isinstance(d, dict) or "_error" in d or not d.get("monthly"):
            continue
        cid = d["customerId"]
        m = d["monthly"]
        s = {}
        for k, x in enumerate(m):
            if x.get("isSimulation"):
                continue
            if k == 0 and not x["start"][8:].startswith("01T00:00:00"):
                continue  # premier mois partiel
            per = pd.Period(x["start"][:7], "M")
            if per > LAST_FULL:
                continue
            s[per] = x["gain"] / 100.0
        if s:
            cols[cid] = pd.Series(s)
    R = pd.DataFrame(cols).sort_index()
    R.index = pd.PeriodIndex(R.index, freq="M")
    # mois manquants au milieu d'une série -> NaN (rare) ; on réindexe sur un calendrier continu
    full = pd.period_range(R.index.min(), LAST_FULL, freq="M")
    R = R.reindex(full)
    names = {c: meta.get(c, {}).get("UserName", str(c)) for c in R.columns}
    return R, meta, names


def load_bench():
    px = pd.read_csv(os.path.join(H, "bench_monthly_px.csv"), index_col=0, parse_dates=True)
    px.index = pd.PeriodIndex(px.index, freq="M")
    ret = px[["URTH", "ACWI", "SPY", "EURUSD=X"]].pct_change()
    world = ret["URTH"].copy()
    world[world.isna()] = ret["ACWI"][world.isna()]  # ACWI avant 2012 (URTH lancé en 01/2012)
    rf = (px["^IRX"] / 100.0 / 12.0).shift(1)  # taux connu en début de mois
    rf = rf.fillna(rf.iloc[1])
    b = pd.DataFrame({"world": world, "acwi": ret["ACWI"], "spy": ret["SPY"], "eurusd": ret["EURUSD=X"], "rf": rf})
    return b.loc[: LAST_FULL]


def capm(y, x, rf):
    """alpha annualisé, beta, t(alpha) OLS, se(alpha) annualisée, vol résiduelle annualisée."""
    ye, xe = y - rf, x - rf
    ok = ye.notna() & xe.notna()
    ye, xe = ye[ok].values, xe[ok].values
    n = len(ye)
    if n < 6:
        return dict(a=np.nan, b=np.nan, t=np.nan, se=np.nan, te=np.nan, n=n)
    X = np.column_stack([np.ones(n), xe])
    coef, *_ = np.linalg.lstsq(X, ye, rcond=None)
    res = ye - X @ coef
    s2 = res @ res / (n - 2)
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(cov[0, 0])
    return dict(a=coef[0] * 12, b=coef[1], t=coef[0] / se if se > 0 else np.nan, se=se * 12,
                te=np.sqrt(s2 * 12), n=n)


def nw_mean(x, lags):
    """moyenne et erreur-type Newey-West (Bartlett)."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    mu = x.mean()
    e = x - mu
    g0 = e @ e / n
    s = g0
    for L in range(1, min(lags, n - 1) + 1):
        w = 1 - L / (lags + 1)
        s += 2 * w * (e[L:] @ e[:-L]) / n
    return mu, np.sqrt(max(s, 1e-18) / n), n


def nw_capm(y, x, lags):
    """régression y = a + b x, erreurs-types NW. Renvoie a, b, se_a, t_a."""
    ok = ~(np.isnan(y) | np.isnan(x))
    y, x = y[ok], x[ok]
    n = len(y)
    X = np.column_stack([np.ones(n), x])
    XtXi = np.linalg.inv(X.T @ X)
    coef = XtXi @ X.T @ y
    u = y - X @ coef
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        G = Xu[L:].T @ Xu[:-L]
        S += w * (G + G.T)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.diag(V))
    return coef[0], coef[1], se[0], coef[0] / se[0], n


def block_boot_mean(x, block=12, B=5000, seed=1):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    for b in range(B):
        starts = rng.integers(0, n, nb)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n] % n
        out[b] = x[idx].mean()
    return np.percentile(out, [2.5, 97.5]), out.std()
