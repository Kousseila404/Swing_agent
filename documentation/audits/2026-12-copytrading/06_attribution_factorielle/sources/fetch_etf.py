"""Agent 06 — téléchargement des séries ETF / actions publiques (yfinance, rendement total auto_adjust).

Sortie : ../data/etf_monthly_usd.csv (rendements mensuels en USD, fin de mois), ../data/etf_meta.json.
Aucune donnée personnelle envoyée : uniquement des tickers publics.
Usage : backend/venv/bin/python -I fetch_etf.py <dossier_06>
"""
import json
import sys

import pandas as pd
import yfinance as yf

D = sys.argv[1]
TICKERS = {
    # marché / styles
    "URTH": "MSCI World (USD)", "ACWI": "MSCI ACWI", "SPY": "S&P 500", "QQQ": "Nasdaq-100",
    "IWD": "Russell 1000 Value", "IWF": "Russell 1000 Growth", "IWN": "Russell 2000 Value",
    "IWO": "Russell 2000 Growth", "EFA": "MSCI EAFE", "SCZ": "MSCI EAFE Small Cap",
    "DLS": "WisdomTree Intl SmallCap Dividend (small value intl)", "EEM": "MSCI EM",
    "BIL": "T-bills 1-3 mois",
    # thèmes / secteurs
    "XLE": "Énergie US", "XLF": "Finance US", "MCHI": "MSCI China", "GDX": "Mines d'or",
    "BTC-USD": "Bitcoin", "ITA": "Défense/aéro US", "PPA": "Défense/aéro US (Invesco)",
    "DFNS.L": "VanEck Defense UCITS", "EUAD": "Select STOXX Europe Aerospace & Defense",
    "JETS": "Compagnies aériennes (US Global Jets)",
    "BDRY": "Breakwave Dry Bulk (fret vrac)",
    # paniers maison
    "DAC": "Danaos (porte-conteneurs)", "GSL": "Global Ship Lease", "ZIM": "ZIM Integrated",
    "RHM.DE": "Rheinmetall", "BA.L": "BAE Systems", "SAF.PA": "Safran", "LDO.MI": "Leonardo",
    "HO.PA": "Thales", "SAAB-B.ST": "Saab", "AIR.PA": "Airbus", "RR.L": "Rolls-Royce",
    "KOG.OL": "Kongsberg Gruppen",
    # change
    "EURUSD=X": "EURUSD", "GBPUSD=X": "GBPUSD", "USDSEK=X": "USDSEK", "USDNOK=X": "USDNOK",
}
FX_OF = {".DE": "EUR", ".PA": "EUR", ".MI": "EUR", ".L": "GBP", ".ST": "SEK", ".OL": "NOK"}

px = yf.download(list(TICKERS), start="2015-12-01", end="2026-12-04", auto_adjust=True,
                 progress=False, threads=True)["Close"]
px.to_csv(f"{D}/data/etf_daily_close_local.csv")
m = px.resample("ME").last()
fx = pd.DataFrame({
    "EUR": m["EURUSD=X"], "GBP": m["GBPUSD=X"],
    "SEK": 1 / m["USDSEK=X"], "NOK": 1 / m["USDNOK=X"], "USD": 1.0,
})
meta = {}
usd = {}
for t in TICKERS:
    if t.endswith("=X"):
        continue
    cur = "USD"
    for suf, c in FX_OF.items():
        if t.endswith(suf):
            cur = c
    if t == "DFNS.L":
        # devise vérifiée ci-dessous (ligne USD sur LSE)
        try:
            cur = yf.Ticker(t).fast_info["currency"] or "USD"
        except Exception:
            cur = "USD"
        cur = {"GBp": "GBP", "GBX": "GBP"}.get(cur, cur)
    usd[t] = m[t] * fx[cur]
    s = m[t].dropna()
    meta[t] = {"name": TICKERS[t], "currency": cur,
               "first": str(s.index[0].date()) if len(s) else None,
               "last": str(s.index[-1].date()) if len(s) else None}
U = pd.DataFrame(usd)
# dernier mois incomplet (décembre 2026) retiré
U = U[U.index <= "2026-11-30"]
R = U.pct_change(fill_method=None)
R.index = R.index.to_period("M")
R.to_csv(f"{D}/data/etf_monthly_usd.csv")
json.dump(meta, open(f"{D}/data/etf_meta.json", "w"), indent=1, ensure_ascii=False)
print(R.tail(3).T.to_string())
print(json.dumps(meta, indent=0)[:3000])
