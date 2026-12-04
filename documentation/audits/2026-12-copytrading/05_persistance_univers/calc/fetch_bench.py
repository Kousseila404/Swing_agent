"""Indices mensuels (rendement total, yfinance auto_adjust) : URTH (MSCI World USD, 2012+),
ACWI (MSCI ACWI USD, 2008+), SPY, EURUSD, ^IRX (T-bill 3 mois). Seuls des tickers publics sont envoyés."""
import yfinance as yf, pandas as pd, os
H = os.path.dirname(os.path.abspath(__file__))
t = ["URTH", "ACWI", "SPY", "EURUSD=X", "^IRX"]
d = yf.download(t, start="2008-01-01", end="2026-12-05", interval="1mo", auto_adjust=True, progress=False)["Close"]
d.to_csv(os.path.join(H, "bench_monthly_px.csv"))
print(d.tail(3)); print(d.head(3)); print(d.notna().sum())
