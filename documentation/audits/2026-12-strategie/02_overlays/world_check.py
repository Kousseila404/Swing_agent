"""Robustesse (non comptée comme nouveau test) : actif risqué = proxy « monde » type VWCE
(60 % US CRSP + 40 % hors-US Ken French, rebalancé mensuellement, ligne cotée en EUR => pas de frais de
conversion), 1976-2025. Mêmes règles et paramètres que V6 (Faber), V8 (TSMOM), V11 (TIPP) ; MM200 quotidienne
indisponible pour le hors-US -> non testée."""
import numpy as np
import pandas as pd
from data import build_monthly
import engine as E
from engine import simulate, stats

E.ASSETS["world"] = ("world", "us_inc", "USD", "EUR", 0.12, 0.0020)  # VWCE : TER ~0,2 %, cotée en EUR
p = build_monthly().loc["1975-01-31":"2025-12-31"].copy()
p["world"] = 0.6 * p["us"] + 0.4 * p["intl"]
idx = (1 + p["world"]).cumprod()
faber = (idx > idx.rolling(10).mean()).values
w12 = (1 + p["world"]).rolling(12).apply(np.prod, raw=True)
rf12 = (1 + p["rf"]).rolling(12).apply(np.prod, raw=True)
tsm = (w12 > rf12).values
p = p.loc["1975-12-31":]
faber, tsm = faber[-len(p):], tsm[-len(p):]


def binary(sig):
    return lambda t, st: {"world": 1.0} if sig[t] else {"eurc": 1.0}


def tipp(t, st):
    x = float(np.clip(3 * (st["V"] - 0.8 * st["hwm"]) / st["V"], 0, 1))
    return {"world": x, "eurc": 1 - x}


def static(w):
    return lambda t, st: {"world": w, "eurc": 1 - w}


def eqvol(vol):
    lo, hi = 0.0, 1.0
    for _ in range(16):
        mid = (lo + hi) / 2
        r = simulate(p, ["world", "eurc"], static(mid), rebal_months={1})
        v = r["twr"].dropna().std() * np.sqrt(12)
        lo, hi = (mid, hi) if v < vol else (lo, mid)
    return mid, r


rows = []
bh = simulate(p, ["world"], lambda t, st: {"world": 1.0})
rows.append({"règle": "B&H monde", **stats(bh)})
for lab, fn, kw in [("Faber MM10 -> €", binary(faber), {}), ("TSMOM 12m -> €", binary(tsm), {}),
                    ("TIPP 80 %/m3", tipp, {"band": 0.05})]:
    r = simulate(p, ["world", "eurc"], fn, **kw)
    st = stats(r)
    w, ref = eqvol(st["vol"])
    sr = stats(ref)
    rows.append({"règle": lab, **st, "ref": f"statique {w:.0%}", "CAGR_ref": sr["CAGR_liq"], "DD_ref": sr["maxDD"],
                 "DDaff_ref": sr["maxDD_mtm"], "écart": st["CAGR_liq"] - sr["CAGR_liq"]})
for w in (0.4, 0.5):
    rows.append({"règle": f"statique {int(w*100)}/{int(100-w*100)} monde/€", **stats(simulate(p, ["world", "eurc"], static(w), rebal_months={1}))})
df = pd.DataFrame(rows)
for c in ["CAGR_liq", "CAGR_mtm", "maxDD_mtm", "vol", "maxDD", "CVaR5_m", "worst12m", "CAGR_ref", "DD_ref", "DDaff_ref", "écart"]:
    df[c] = (df[c] * 100).round(2)
pd.set_option("display.width", 250)
print(df.drop(columns=["tax_pct_an"]).to_string())
