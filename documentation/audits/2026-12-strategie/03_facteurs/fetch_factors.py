"""Téléchargement des séries factorielles (cache PARTAGÉ, jamais dans le repo).

Usage : nice -n 19 backend/venv/bin/python fetch_factors.py [--force]
Sources publiques : Kenneth French Data Library (CRSP, sans biais de survivance),
FRED (change), yfinance (ETF depuis leur lancement).
Nom de fichier : ff_<nom>.csv (CSV brut multi-sections de K. French), fred_<id>.csv,
etf_<ticker>.csv (clôtures ajustées journalières).
"""
import io
import os
import sys
import time
import urllib.request
import zipfile

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
FORCE = "--force" in sys.argv

FF = [
    # US (CRSP) — facteurs long-short
    "F-F_Research_Data_Factors", "F-F_Research_Data_5_Factors_2x3", "F-F_Momentum_Factor",
    # US — portefeuilles long-only
    "Portfolios_Formed_on_ME", "25_Portfolios_5x5", "25_Portfolios_ME_OP_5x5",
    "25_Portfolios_ME_Prior_12_2", "25_Portfolios_ME_VAR_5x5", "25_Portfolios_ME_BETA_5x5",
    "Portfolios_Formed_on_VAR", "Portfolios_Formed_on_BETA", "10_Portfolios_Prior_12_2",
    # International (1990+)
    "Developed_5_Factors", "Developed_Mom_Factor", "Developed_ex_US_5_Factors",
    "Developed_ex_US_Mom_Factor", "Europe_5_Factors", "Europe_Mom_Factor",
    "Developed_ex_US_25_Portfolios_ME_Prior_12_2", "Developed_ex_US_25_Portfolios_ME_OP",
    "Developed_ex_US_25_Portfolios_ME_BE-ME", "Europe_25_Portfolios_ME_Prior_12_2",
    "Europe_25_Portfolios_ME_OP", "Europe_25_Portfolios_ME_BE-ME",
]
FRED = ["DEXUSEU", "CCUSSP01DEM650N", "TB3MS"]
# ETF US (lancement) et UCITS (cotés en Europe). Le chercheur vérifie ceux qui existent.
ETF = ["SPY", "RSP", "USMV", "SPLV", "MTUM", "QUAL", "VLUE", "URTH", "ACWV", "IMTM",
       "IQLT", "EFAV", "EFA", "IWDA.AS", "EUNL.DE", "IS3R.DE", "IS3Q.DE", "IS3S.DE",
       "XDEW.DE", "SXR8.DE", "MVOL.L", "IWMO.L", "IWQU.L", "IWVL.L", "MINV.L", "EURUSD=X"]


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    for name in FF:
        out = os.path.join(DATA, f"ff_{name}.csv")
        if os.path.exists(out) and not FORCE:
            continue
        try:
            raw = get(f"https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip")
            z = zipfile.ZipFile(io.BytesIO(raw))
            open(out, "wb").write(z.read(z.namelist()[0]))
            print("ok ff", name)
        except Exception as e:  # noqa: BLE001
            print("ECHEC ff", name, e)
        time.sleep(0.5)
    for sid in FRED:
        out = os.path.join(DATA, f"fred_{sid}.csv")
        if os.path.exists(out) and not FORCE:
            continue
        try:
            open(out, "wb").write(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"))
            print("ok fred", sid)
        except Exception as e:  # noqa: BLE001
            print("ECHEC fred", sid, e)
    import yfinance as yf
    for t in ETF:
        out = os.path.join(DATA, f"etf_{t}.csv")
        if os.path.exists(out) and not FORCE:
            continue
        try:
            df = yf.download(t, period="max", auto_adjust=True, progress=False, threads=False)
            if df is None or df.empty:
                print("vide", t)
                continue
            s = df["Close"]
            if hasattr(s, "columns"):
                s = s.iloc[:, 0]
            s.rename("close").to_csv(out)
            print("ok etf", t, s.index[0].date(), len(s))
        except Exception as e:  # noqa: BLE001
            print("ECHEC etf", t, e)
        time.sleep(1)


if __name__ == "__main__":
    main()
