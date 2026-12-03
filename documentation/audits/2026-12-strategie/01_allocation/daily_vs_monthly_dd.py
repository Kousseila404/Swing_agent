"""Calibration : drawdown quotidien vs drawdown en fins de mois (S&P 500 en EUR, 1999+).
Le moteur mesure le drawdown sur des fins de mois ; eToro affiche du quotidien."""
import os
import numpy as np
import pandas as pd
import yfinance as yf

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
p = os.path.join(DATA, "yf_GSPC_daily.csv")
if not os.path.exists(p):
    yf.download("^GSPC", start="1998-12-01", progress=False, auto_adjust=True)["Close"].to_csv(p)
px = pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
fx = pd.read_csv(os.path.join(DATA, "fred_DEXUSEU.csv"), index_col=0, parse_dates=True).iloc[:, 0]
fx = pd.to_numeric(fx, errors="coerce").reindex(px.index).ffill()
eur = (px / fx).dropna()
me = eur.resample("ME").last()
res = []
for H in (24, 60, 120):
    out = []
    for i in range(len(me) - H):
        a, b = me.index[i], me.index[i + H]
        d = eur[(eur.index > a) & (eur.index <= b)]
        d = pd.concat([pd.Series([me.iloc[i]], index=[a]), d])
        m = me.iloc[i:i + H + 1]
        dd_d = (d / d.cummax() - 1).min()
        dd_m = (m / m.cummax() - 1).min()
        out.append((dd_d, dd_m))
    o = np.array(out)
    res.append({"H_mois": H, "fenetres": len(o), "MDD_quot_p5": np.percentile(o[:, 0], 5),
                "MDD_mens_p5": np.percentile(o[:, 1], 5),
                "ecart_median_pts": np.median(o[:, 0] - o[:, 1]) * 100,
                "ecart_p5_pts": np.percentile(o[:, 0] - o[:, 1], 5) * 100,
                "P_quot<-25": (o[:, 0] <= -0.25).mean(), "P_mens<-25": (o[:, 1] <= -0.25).mean()})
print(pd.DataFrame(res).round(3).to_string(index=False))
