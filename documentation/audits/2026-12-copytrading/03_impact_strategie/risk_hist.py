"""Risque des copies AU PORTEFEUILLE ACTUEL (poids figés du 2026-12-04), rendements hebdomadaires en USD et EUR.
Mesure le risque de ce qui est détenu aujourd'hui, PAS la performance passée des traders (rotation non modélisée)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, ".")
from instruments import INSTR
S = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/copy03/"
px = pd.read_csv(S + "prices.csv", index_col=0, parse_dates=True).ffill()
mir = json.load(open("../data/mirror_positions_2026-12-04.json"))
acc = json.load(open("../data/account_and_traders_2026-12-04.json"))
tr = {c["mirrorId"]: c["username"] for c in acc["copiedTraders"]}
FXT = {"EUR": "EURUSD=X", "GBX": "GBPUSD=X", "NOK": "NOKUSD=X", "HKD": "HKDUSD=X", "JPY": "JPYUSD=X"}
LOCAL = {"000660.KS": "KRWUSD=X", "ABVX.PA": "EURUSD=X", "CIBR": None}
def usd_series(sym):
    y, cl, sec, ctry, cur = INSTR[sym][:5]
    s = px[y].copy()
    if y in LOCAL:
        f = LOCAL[y]; return s * px[f] if f else s
    if cur in FXT and y not in ("IB01.L",):
        s = s * px[FXT[cur]]
    return s
W = px.resample("W-FRI").last()
def wk(s): return s.resample("W-FRI").last().pct_change()
acwi = wk(px["ACWI"]); eurusd = W["EURUSD=X"]
vwce_usd = wk(px["VWCE.DE"] * px["EURUSD=X"])
rets = {}
for s in INSTR:
    r = wk(usd_series(s))
    rets[s] = r
R = pd.DataFrame(rets)
# sanity: max abs weekly returns
bad = R.abs().max().sort_values(ascending=False).head(6); print("max |r| hebdo :", bad.round(2).to_dict())
R = R.apply(lambda c: c.fillna(acwi))  # historique manquant (ETOR, TLN…) -> ACWI
def weights(filter_trader=None):
    w = {}
    for m in mir:
        u = tr[m["mirrorId"]]
        if filter_trader and u != filter_trader: continue
        for p in m["positions"]:
            s = p["market"]["symbol"]; v = p["invested"] + p["pnl"]
            if INSTR[s][1] == "FX": v = p["units"] * INSTR[s][6]
            w[s] = w.get(s, 0) + v
    tot = sum(c["value"] for c in acc["copiedTraders"] if (filter_trader is None or c["username"] == filter_trader))
    return pd.Series(w) / tot, tot   # reste = cash (rendement 0)
def stats(r, b, label):
    r = r.dropna(); b = b.reindex(r.index)
    vol = r.std() * np.sqrt(52); bv = b.std() * np.sqrt(52)
    beta0 = np.cov(r, b)[0, 1] / b.var(); corr = np.corrcoef(r, b)[0, 1]
    # bêta de Dimson (±1 semaine) : corrige la non-synchronicité des clôtures (Europe/Asie vs ACWI US)
    X = np.column_stack([b.shift(1), b, b.shift(-1)])[1:-1]; y = r.values[1:-1]
    X = np.column_stack([np.ones(len(y)), X]); coef = np.linalg.lstsq(X, y, rcond=None)[0]; beta = coef[1:].sum()
    te = (r - beta * b).std() * np.sqrt(52)
    nav = (1 + r).cumprod(); dd = (nav / nav.cummax() - 1).min()
    navb = (1 + b).cumprod(); ddb = (navb / navb.cummax() - 1).min()
    ann = nav.iloc[-1] ** (52 / len(r)) - 1; annb = navb.iloc[-1] ** (52 / len(r)) - 1
    return dict(label=label, n=len(r), vol=vol, vol_acwi=bv, beta_simple=beta0, beta=beta, corr=corr, te_resid=te, maxdd=dd, maxdd_acwi=ddb, ann=ann, ann_acwi=annb)
out = []
for per, start in (("2 ans", "2024-12-06"), ("5 ans", "2021-12-10")):
    for who in (None, "leandrool", "FundManagerZech", "robchamow", "petelu"):
        w, tot = weights(who)
        rp = (R[w.index] * w).sum(axis=1).loc[start:]
        for ccy in ("USD", "EUR"):
            if ccy == "EUR":
                fxr = eurusd.pct_change().loc[start:]
                r_ = (1 + rp) / (1 + fxr) - 1; b_ = ((1 + acwi.loc[start:]) / (1 + fxr) - 1)
            else:
                r_ = rp; b_ = acwi.loc[start:]
            out.append(dict(periode=per, devise=ccy, **stats(r_.iloc[1:], b_.iloc[1:], who or "4 copies")))
    # VWCE lui-même
    fxr = eurusd.pct_change().loc[start:]
    out.append(dict(periode=per, devise="EUR", **stats(wk(px["VWCE.DE"]).loc[start:].iloc[1:], ((1 + acwi.loc[start:]) / (1 + fxr) - 1).iloc[1:], "VWCE.DE")))
df = pd.DataFrame(out)
pd.set_option("display.width", 250)
print(df.round(3).to_string(index=False))
df.to_csv("out_risk_hist.csv", index=False)
# corrélation moyenne entre copies (2 ans, USD)
cr = {}
for who in ("leandrool", "FundManagerZech", "robchamow", "petelu"):
    w, _ = weights(who); cr[who] = (R[w.index] * w).sum(axis=1).loc["2024-12-06":]
print(pd.DataFrame(cr).corr().round(2))
# défense : RR, KOG, RHM depuis 2 ans
for s in ("RR.L", "KOG.OL", "RHM.DE", "NAS.OL", "BTC", "MSTR"):
    u = usd_series(s).loc["2024-12-04":]; print(s, f"x{u.iloc[-1]/u.iloc[0]:.2f} sur 2 ans (USD)", f"maxDD {((u/u.cummax())-1).min():.0%}")
