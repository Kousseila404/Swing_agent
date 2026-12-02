"""C. Historique RÉEL des ETF factoriels depuis leur lancement (vrai hors échantillon
produit : frais, rotation, dérive de l'indice inclus) vs leur indice capi de référence.

Paires fixées avant calcul. Clôtures ajustées yfinance (dividendes réinvestis ; les
ETF capitalisants UCITS n'en ont pas). Rendements mensuels fin de mois, convertis en EUR
pour les DD (les écarts relatifs sont quasi insensibles à la devise commune).

Usage : nice -n 19 python -I etf_live.py → out_etf_live.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lib import DATA, HERE, nw_t, ann_geo, max_dd, dd_window, to_eur, p_two  # noqa: E402

PAIRS = [  # (ETF, référence, devise de cotation, libellé)
    ("RSP", "SPY", "USD", "S&P 500 équipondéré (US)"),
    ("USMV", "SPY", "USD", "Min-vol US"),
    ("SPLV", "SPY", "USD", "Low-vol 100 US"),
    ("MTUM", "SPY", "USD", "Momentum US"),
    ("QUAL", "SPY", "USD", "Qualité US"),
    ("VLUE", "SPY", "USD", "Value US"),
    ("EFAV", "EFA", "USD", "Min-vol EAFE"),
    ("IMTM", "EFA", "USD", "Momentum EAFE"),
    ("IQLT", "EFA", "USD", "Qualité EAFE"),
    ("MVOL.L", "URTH", "USD", "Min-vol Monde (UCITS)"),
    ("IS3R.DE", "EUNL.DE", "EUR", "Momentum Monde (UCITS)"),
    ("IS3Q.DE", "EUNL.DE", "EUR", "Qualité Monde (UCITS)"),
    ("IS3S.DE", "EUNL.DE", "EUR", "Value Monde (UCITS)"),
    ("XDEW.DE", "SXR8.DE", "EUR", "S&P 500 équipondéré (UCITS)"),
]


def monthly(t):
    s = pd.read_csv(os.path.join(DATA, f"etf_{t}.csv"), parse_dates=[0], index_col=0).iloc[:, 0]
    s = s.dropna()
    m = s.groupby(s.index.to_period("M")).last()
    r = m.pct_change().dropna()
    return r.iloc[1:] if len(r) > 1 else r  # 1er mois incomplet


def main():
    rows = []
    for a, b, ccy, lab in PAIRS:
        ra, rb = monthly(a), monthly(b)
        df = pd.concat([ra.rename("a"), rb.rename("b")], axis=1).dropna()
        df = df[df.index < pd.Period("2026-12", "M")]  # mois en cours exclu
        jumps = int((df.abs() > 0.30).sum().sum())
        d = df["a"] - df["b"]
        ea = to_eur(df["a"]) if ccy == "USD" else df["a"]
        eb = to_eur(df["b"]) if ccy == "USD" else df["b"]
        row = dict(etf=a, ref=b, libelle=lab, debut=str(df.index[0]), mois=len(df),
                   geo_etf=ann_geo(df["a"]), geo_ref=ann_geo(df["b"]),
                   ecart_geo=ann_geo(df["a"]) - ann_geo(df["b"]),
                   exces_arith=d.mean() * 12, t=nw_t(d), p=p_two(nw_t(d)),
                   TE=d.std() * np.sqrt(12),
                   ddmax_eur_etf=max_dd(ea), ddmax_eur_ref=max_dd(eb),
                   dd2020_eur_etf=dd_window(ea, "2020-01", "2020-12"),
                   dd2020_eur_ref=dd_window(eb, "2020-01", "2020-12"),
                   dd2022_eur_etf=dd_window(ea, "2022-01", "2022-12"),
                   dd2022_eur_ref=dd_window(eb, "2022-01", "2022-12"),
                   sauts_30pct=jumps)
        if df.index[0] <= pd.Period("2007-06", "M"):
            row["dd2008_eur_etf"] = dd_window(ea, "2007-06", "2009-12")
            row["dd2008_eur_ref"] = dd_window(eb, "2007-06", "2009-12")
        rows.append(row)
    out = pd.DataFrame(rows).set_index("etf")
    out.round(4).to_csv(os.path.join(HERE, "out_etf_live.csv"))
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(out.drop(columns=["libelle"]).round(3))


if __name__ == "__main__":
    main()


def daily_dd():
    """DD journaliers en EUR (pic→creux dans la fenêtre), EURUSD=X yfinance (USD par EUR)."""
    fx = pd.read_csv(os.path.join(DATA, "etf_EURUSD=X.csv"), parse_dates=[0], index_col=0).iloc[:, 0]
    rows = []
    for t in sorted({p[0] for p in PAIRS} | {p[1] for p in PAIRS}):
        ccy = next(p[2] for p in PAIRS if t in p[:2])
        s = pd.read_csv(os.path.join(DATA, f"etf_{t}.csv"), parse_dates=[0], index_col=0).iloc[:, 0].dropna()
        if ccy == "USD":
            s = (s / fx.reindex(s.index).ffill()).dropna()
        row = {"ticker": t}
        for ep, (a, b) in {"2008": ("2007-06-01", "2009-12-31"), "2020": ("2020-01-01", "2020-12-31"),
                           "2022": ("2022-01-01", "2022-12-31")}.items():
            w = s.loc[a:b]
            if len(w) > 100 and s.index[0] <= pd.Timestamp(a):
                row[f"dd_jour_eur_{ep}"] = (w / w.cummax() - 1).min()
        rows.append(row)
    out = pd.DataFrame(rows).set_index("ticker")
    out.round(3).to_csv(os.path.join(HERE, "out_etf_daily_dd.csv"))
    print(out.round(3))


if __name__ == "__main__" and "--daily" in sys.argv:
    daily_dd()
