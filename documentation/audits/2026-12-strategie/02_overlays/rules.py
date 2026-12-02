"""Définition des règles pré-enregistrées (voir RAPPORT.md §1). Aucun paramètre n'est optimisé."""
import numpy as np
import pandas as pd


def signals(p):
    s = pd.DataFrame(index=p.index)
    idx = (1 + p["us"]).cumprod()
    s["faber"] = idx > idx.rolling(10).mean()
    s["ma200"] = p["above200"].astype(bool)
    us12 = (1 + p["us"]).rolling(12).apply(np.prod, raw=True)
    rf12 = (1 + p["rf"]).rolling(12).apply(np.prod, raw=True)
    in12 = (1 + p["intl"]).rolling(12).apply(np.prod, raw=True)
    s["tsmom"] = us12 > rf12
    s["gem_us_over_intl"] = us12 >= in12
    s["gem_ok"] = in12.notna()
    s["vt_w"] = np.minimum(1.0, 0.12 / p["vol1m"])
    return s


def binary_rule(sig, off):
    def f(t, st):
        return {"us": 1.0} if sig[t] else {off: 1.0}
    return f


def voltarget_rule(w, off):
    def f(t, st):
        x = float(w[t])
        return {"us": x, off: 1 - x}
    return f


def gem_rule(s):
    ts, ui = s["tsmom"].values, s["gem_us_over_intl"].values

    def f(t, st):
        if not ts[t]:
            return {"ust": 1.0}
        return {"us": 1.0} if ui[t] else {"intl": 1.0}
    return f


def tipp_rule(floor=0.80, m=3.0, safe="eurc"):
    def f(t, st):
        V, H = st["V"], st["hwm"]
        x = 0.0 if V <= 0 else float(np.clip(m * (V - floor * H) / V, 0, 1))
        return {"us": x, safe: 1 - x}
    return f


def adr022_rule(s, regime=True):
    above = s["ma200"].values

    def f(t, st):
        if regime and not above[t]:
            return {"us": 1.0}
        return {"us": 0.7, "mom": 0.3}
    return f


def static_rule(w, safe):
    def f(t, st):
        return {"us": w, safe: 1 - w}
    return f


def cppi_rule(p, horizon, floor_frac, m=4.0, init=1.0, safe="eurc", tax_rate=0.314):
    """Plancher = floor_frac * capital initial à l'échéance, actualisé au taux 3 mois € courant NET d'impôt
    (le monétaire ne capitalise qu'à y*(1-31,4 %) en CTO). tax_rate=0 reproduit l'implémentation initiale
    (actualisation au taux brut), conservée pour transparence."""
    rate = (p["eurc"].shift(-1)).values  # taux du mois t+1 connu à la fin du mois t (taux 3m observé en t)

    def f(t, st):
        rem = horizon - t
        y = rate[t] if not np.isnan(rate[t]) else 0.0
        y = y * (1 - tax_rate) if y > 0 else y
        F = floor_frac * init / (1 + y) ** rem
        V = st["V"]
        x = 0.0 if V <= 0 else float(np.clip(m * (V - F) / V, 0, 1))
        return {"us": x, safe: 1 - x}
    return f
