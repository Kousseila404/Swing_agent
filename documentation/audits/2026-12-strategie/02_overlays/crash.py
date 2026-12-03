"""Krachs rapides à la résolution QUOTIDIENNE (avant impôt) : la règle mensuelle réagit-elle à temps ?
Poids = ceux décidés en fin de mois par run_lt.py (fichier lt_w_us.pkl), appliqués au mois suivant ;
variante « exécution J+1 » : le 1er jour de bourse du mois reste au poids précédent.
Actif risqué = marché US quotidien (Ken French) ; repli = monétaire EUR (rendement quotidien ≈ 0, négligé).
EUR via EUR/USD quotidien (FRED DEXUSEU) à partir de 1999 ; 1987 en USD (pas de change quotidien avant 1999)."""
import os
import numpy as np
import pandas as pd
from data import build_daily, DATA

OUT = os.path.join(DATA, "overlays_results")
W = pd.read_pickle(os.path.join(OUT, "lt_w_us.pkl"))
d = build_daily()
CODES = {"B&H": None, "V6 Faber→€": "V6", "V7 MM200→€": "V7", "V8 TSMOM→€": "V8", "V11 TIPP": "V11",
         "Statique 76/24": "V8-ref"}
WINDOWS = [("Krach 1987 (USD)", "1987-08-25", "1988-06-30", False), ("2000-2003", "2000-03-24", "2003-12-31", True),
           ("2008-2009", "2007-10-09", "2009-12-31", True), ("Covid 2020", "2020-02-19", "2020-12-31", True),
           ("2022", "2022-01-03", "2022-12-30", True)]


def daily_weights(code, idx, lag):
    if code is None:
        return pd.Series(1.0, index=idx)
    w = W[code].copy()
    w.index = w.index + pd.offsets.MonthEnd(1)  # poids décidé fin m-1 -> appliqué au mois m
    per_day = w.reindex(idx.to_period("M").to_timestamp("M")).values
    out = pd.Series(per_day, index=idx)
    if lag:
        first = ~idx.to_period("M").duplicated()
        prev = w.shift(1).reindex(idx.to_period("M").to_timestamp("M")).values
        out[first] = prev[first]
    return out


rows, switches = [], []
for name, a, b, eur in WINDOWS:
    sub = d.loc[a:b]
    r = sub["us"]
    if eur:
        fx = sub["eur_per_usd"]
        r = (1 + r) * (fx / fx.shift(1)).fillna(1.0) - 1
    for lab, code in CODES.items():
        for lag in (False, True):
            if code is None and lag:
                continue
            w = daily_weights(code, sub.index, lag)
            pr = w * r
            nav = (1 + pr).cumprod()
            dd = float((nav / nav.cummax() - 1).min())
            m = nav.resample("ME").last()
            mdd = float((m / m.cummax() - 1).min())
            rows.append({"fenêtre": name, "stratégie": lab + (" (J+1)" if lag else ""), "DD_quotidien": round(100 * dd, 1),
                         "DD_mensuel": round(100 * mdd, 1), "perf_fenêtre": round(100 * (nav.iloc[-1] - 1), 1),
                         "expo_moy": round(float(w.mean()), 2)})
        if code in ("V7", "V8", "V6"):
            ww = W[code].loc[pd.Timestamp(a) - pd.offsets.MonthEnd(2):b]
            ch = ww[ww.diff().fillna(0) != 0]
            switches.append(f"{name} {lab}: " + ", ".join(f"{i:%Y-%m}→{v:.0%}" for i, v in ch.items()))
df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, "D_crash_daily.csv"), index=False)
pd.set_option("display.width", 200)
print(df.to_string())
print("\nBascules (décision fin de mois → part actions du mois suivant) :")
print("\n".join(switches))
