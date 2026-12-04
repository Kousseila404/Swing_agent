"""Télécharge 5 ans de cours quotidiens (Yahoo) des instruments des copies + VWCE/ACWI/FX.
Cache : scratchpad/copy03/prices.csv (jamais dans le dépôt)."""
import sys, yfinance as yf, pandas as pd
sys.path.insert(0, ".")
from instruments import INSTR
OUT = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/copy03/prices.csv"
tick = sorted({v[0] for v in INSTR.values()} | {"VWCE.DE", "ACWI", "URTH", "EURUSD=X", "GBPUSD=X", "NOKUSD=X", "HKDUSD=X", "JPYUSD=X", "KRWUSD=X", "XEON.DE", "SPY", "ITA", "EUNL.DE"})
df = yf.download(tick, period="5y", interval="1d", auto_adjust=True, progress=False, threads=False)["Close"]
df.to_csv(OUT)
print(df.shape); print(df.notna().sum().sort_values().head(20)); print(df.index[-3:])
