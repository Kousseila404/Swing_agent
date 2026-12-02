"""Outils communs : lecture Ken French, change EUR, statistiques.

Données : cache partagé DATA (remplir avec fetch_factors.py). Rendements mensuels en
fraction. Conversion EUR : USD par EUR = DEXUSEU (fin de mois, 1999+) sinon
CCUSSP01DEM650N (DEM synthétique ×1,95583, OCDE 1960+). Avant 1960 : USD (pas de série).
"""
import math
import os

import numpy as np
import pandas as pd

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
HERE = os.path.dirname(os.path.abspath(__file__))


def ff_section(name, section_kw="Value Weight", which=0):
    """Première section mensuelle dont le titre contient section_kw (ou la 1re table)."""
    path = os.path.join(DATA, f"ff_{name}.csv")
    lines = open(path, encoding="latin-1").read().splitlines()
    starts = []
    for i, ln in enumerate(lines):
        s = ln.strip().strip(",").strip()
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if nxt.startswith(",") and (section_kw is None or section_kw.lower() in s.lower()) \
                and "annual" not in s.lower():
            starts.append(i + 1)
    if not starts:  # fichiers facteurs : en-tête « ,Mkt-RF,... » directement
        starts = [i for i, ln in enumerate(lines) if ln.strip().startswith(",")]
    h = starts[which]
    cols = [c.strip() for c in lines[h].split(",")[1:]]
    rows, idx = [], []
    for ln in lines[h + 1:]:
        parts = [p.strip() for p in ln.split(",")]
        if not parts[0].isdigit() or len(parts[0]) != 6:
            break
        idx.append(pd.Period(f"{parts[0][:4]}-{parts[0][4:]}", "M"))
        vals = [float(p) if p not in ("",) else np.nan for p in parts[1:1 + len(cols)]]
        rows.append(vals)
    df = pd.DataFrame(rows, index=pd.PeriodIndex(idx, freq="M"), columns=cols[:len(rows[0])])
    df = df.replace([-99.99, -999.0], np.nan) / 100.0
    return df


def usd_per_eur_monthly():
    d = pd.read_csv(os.path.join(DATA, "fred_DEXUSEU.csv"), parse_dates=[0], index_col=0)
    d = pd.to_numeric(d.iloc[:, 0], errors="coerce").dropna()
    m = d.groupby(d.index.to_period("M")).last()
    s = pd.read_csv(os.path.join(DATA, "fred_CCUSSP01DEM650N.csv"), parse_dates=[0], index_col=0)
    s = pd.to_numeric(s.iloc[:, 0], errors="coerce").dropna()
    s.index = s.index.to_period("M")
    out = pd.concat([s[s.index < m.index[0]], m]).sort_index()
    return out[~out.index.duplicated()]


def to_eur(r_usd):
    """r_usd : Series/DataFrame mensuels (PeriodIndex). Renvoie rendements en EUR."""
    fx = usd_per_eur_monthly()
    g = fx.shift(1) / fx  # (1+r_eur) = (1+r_usd) * fx_{t-1}/fx_t
    g = g.reindex(r_usd.index)
    if isinstance(r_usd, pd.DataFrame):
        return (1 + r_usd).mul(g, axis=0) - 1
    return (1 + r_usd) * g - 1


def nw_t(x, lags=6):
    """t-stat de la moyenne, Newey-West."""
    x = np.asarray(pd.Series(x).dropna(), float)
    n = len(x)
    if n < 12:
        return np.nan
    e = x - x.mean()
    v = e @ e / n
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1)
        v += 2 * w * (e[l:] @ e[:-l]) / n
    return x.mean() / math.sqrt(v / n)


def ann_geo(r):
    r = pd.Series(r).dropna()
    return (1 + r).prod() ** (12 / len(r)) - 1 if len(r) else np.nan


def max_dd(r):
    w = (1 + pd.Series(r).fillna(0)).cumprod()
    return (w / w.cummax() - 1).min()


def dd_window(r, start, end):
    """Drawdown max (pic→creux) à l'intérieur de [start, end], pic pris dans la fenêtre."""
    s = pd.Series(r).loc[pd.Period(start, "M"):pd.Period(end, "M")]
    return max_dd(s)


def cvar(r, q=0.05):
    r = pd.Series(r).dropna()
    k = max(1, int(len(r) * q))
    return np.sort(r.values)[:k].mean()


def roll_under(ra, rb, years):
    """Part des fenêtres glissantes (pas mensuel) où ra (géom.) < rb."""
    n = 12 * years
    wa = np.log1p(pd.Series(ra)).rolling(n).sum()
    wb = np.log1p(pd.Series(rb)).rolling(n).sum()
    d = (wa - wb).dropna()
    return (d < 0).mean() if len(d) else np.nan, len(d)


def holm(pvals):
    """Ajustement de Holm (contrôle FWER). pvals : dict nom->p. Renvoie dict nom->p_adj."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def p_two(t):
    return math.erfc(abs(t) / math.sqrt(2)) if t == t else np.nan
