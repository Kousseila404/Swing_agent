"""Téléchargement des séries brutes (cache partagé, jamais dans le repo).

Usage : nice -n 19 python fetch_data.py
Sources publiques : FRED, Kenneth French Data Library, datahub (or LBMA).
"""
import io
import os
import sys
import urllib.request
import zipfile

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research script)"}

FRED = {
    # change
    "DEXUSEU": "USD par EUR, quotidien, 1999+",
    "CCUSSP01DEM650N": "USD par EUR synthétique (DEM×1,95583), fin de période, OCDE 1960+",
    # taux US (moyennes mensuelles, %)
    "TB3MS": "T-bill 3 mois US",
    "GS2": "Treasury 2 ans constant maturity (1976+)",
    "GS5": "Treasury 5 ans constant maturity",
    "GS10": "Treasury 10 ans constant maturity",
    # taux allemands / zone euro (OCDE, %)
    "IR3TIB01DEM156N": "Allemagne 3 mois interbancaire",
    "IR3TIB01EZM156N": "Zone euro 3 mois interbancaire",
    "IRLTLT01DEM156N": "Allemagne 10 ans",
    # inflation France
    "FRACPIALLMINMEI": "IPC France, indice",
}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    for sid in FRED:
        out = os.path.join(DATA, f"fred_{sid}.csv")
        if os.path.exists(out) and "--force" not in sys.argv:
            continue
        raw = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}")
        open(out, "wb").write(raw)
        print("ok", sid, len(raw))
    for name in ["F-F_Research_Data_Factors", "Developed_3_Factors"]:
        out = os.path.join(DATA, f"ff_{name}.csv")
        if os.path.exists(out) and "--force" not in sys.argv:
            continue
        raw = get(f"https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip")
        z = zipfile.ZipFile(io.BytesIO(raw))
        open(out, "wb").write(z.read(z.namelist()[0]))
        print("ok", name)
    out = os.path.join(DATA, "gold_monthly_datahub.csv")
    if not os.path.exists(out) or "--force" in sys.argv:
        raw = get("https://raw.githubusercontent.com/datasets/gold-prices/main/data/monthly.csv")
        open(out, "wb").write(raw)
        print("ok gold", len(raw))


if __name__ == "__main__":
    main()
