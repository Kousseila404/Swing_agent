"""Construit les séries mensuelles de rendements en EUR (point de vue investisseur français).

Entrée : fichiers bruts de fetch_data.py dans DATA.
Sortie : DATA/alloc_monthly_eur.csv (un rendement simple par mois et par actif, mois de fin).

Raccords documentés :
- EUR/USD : OCDE CCUSSP01DEM650N (USD par unité de monnaie allemande, exprimé en EUR
  synthétique = DEM × 1,95583), fin de période, jusqu'à 1998-12 ; puis FRED DEXUSEU
  (dernier cours quotidien du mois) à partir de 1999-01.
- Monétaire EUR : taux 3 mois interbancaire Allemagne (OCDE IR3TIB01DEM156N = FIBOR puis
  Euribor 3 mois depuis 1999) ; rendement du mois t = taux moyen du mois t-1 / 12.
- Obligations US 2 ans / 5 ans : rendement d'une obligation au pair de maturité constante
  (coupon = taux du mois t-1, réévaluée au taux du mois t avec maturité − 1 mois, coupons
  semestriels), taux FRED GS2/GS5 (moyennes mensuelles).
- Couverture en EUR : r_couvert = r_USD − tbill_{t-1}/12 + eur3m_{t-1}/12 (parité couverte
  approchée avec les taux 3 mois).
- Actions US : CRSP marché total (Fama-French Mkt-RF + RF), USD → EUR non couvert.
- Actions monde développé : Fama-French Developed (Mkt-RF + RF, USD, 1990-07+) → EUR.
- Or : datahub gold-prices mensuel (USD/once) → EUR.
"""
import os

import numpy as np
import pandas as pd

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"


def fred(sid):
    df = pd.read_csv(os.path.join(DATA, f"fred_{sid}.csv"))
    df.columns = ["date", sid]
    df["date"] = pd.to_datetime(df["date"])
    df[sid] = pd.to_numeric(df[sid], errors="coerce")
    return df.dropna()


def ff_monthly(name):
    rows = []
    started = False
    for line in open(os.path.join(DATA, f"ff_{name}.csv"), encoding="latin-1"):
        parts = [p.strip() for p in line.strip().split(",")]
        if len(parts) >= 5 and len(parts[0]) == 6 and parts[0].isdigit():
            started = True
            rows.append((parts[0], float(parts[1]), float(parts[-1])))
        elif started:
            break  # fin du bloc mensuel (le bloc annuel suit)
    df = pd.DataFrame(rows, columns=["ym", "mktrf", "rf"])
    df["period"] = pd.PeriodIndex(df["ym"].str[:4] + "-" + df["ym"].str[4:], freq="M")
    df["ret"] = (df["mktrf"] + df["rf"]) / 100.0
    return df.set_index("period")["ret"]


def to_period(df, col):
    s = df.set_index(df["date"].dt.to_period("M"))[col]
    return s[~s.index.duplicated(keep="last")]


def par_bond_return(y_prev, y_now, maturity):
    """Rendement mensuel d'une obligation au pair (coupon y_prev) réévaluée à y_now."""
    c = y_prev / 100.0
    y = y_now / 100.0
    n = 2 * (maturity - 1.0 / 12.0)  # nombre de semestres restants
    price = (c / y) * (1 - (1 + y / 2) ** (-n)) + (1 + y / 2) ** (-n)
    return price - 1 + c / 12.0


def main():
    # --- change USD par EUR, fin de mois
    oecd = to_period(fred("CCUSSP01DEM650N"), "CCUSSP01DEM650N")
    d = fred("DEXUSEU")
    daily = to_period(d.sort_values("date"), "DEXUSEU")  # keep=last -> dernier jour du mois
    fx = pd.concat([oecd[oecd.index < pd.Period("1999-01", "M")], daily[daily.index >= pd.Period("1999-01", "M")]])
    ov = pd.concat([oecd, daily], axis=1, join="inner").dropna()
    print("contrôle raccord FX 1999-2023 : écart relatif médian",
          float((ov.iloc[:, 0] / ov.iloc[:, 1] - 1).abs().median()))

    eur3m = to_period(fred("IR3TIB01DEM156N"), "IR3TIB01DEM156N")
    tb3 = to_period(fred("TB3MS"), "TB3MS")
    gs2 = to_period(fred("GS2"), "GS2")
    gs5 = to_period(fred("GS5"), "GS5")
    us = ff_monthly("F-F_Research_Data_Factors")
    dev = ff_monthly("Developed_3_Factors")
    g = pd.read_csv(os.path.join(DATA, "gold_monthly_datahub.csv"))
    gold = pd.Series(g["Price"].values, index=pd.PeriodIndex(g["Date"], freq="M"))

    idx = pd.period_range("1971-01", "2026-11", freq="M")
    fx = fx.reindex(idx)
    fx_ret = fx.shift(1) / fx  # facteur multiplicatif d'un actif USD converti en EUR
    out = pd.DataFrame(index=idx)
    out["cash_eur"] = eur3m.reindex(idx).shift(1) / 1200.0
    out["cash_usd"] = tb3.reindex(idx).shift(1) / 1200.0
    out["eq_us"] = (1 + us.reindex(idx)) * fx_ret - 1
    out["eq_dev"] = (1 + dev.reindex(idx)) * fx_ret - 1
    for name, ys, mat in [("oct", gs2, 2.0), ("omt", gs5, 5.0)]:
        y = ys.reindex(idx)
        r_usd = par_bond_return(y.shift(1), y, mat)
        out[name] = r_usd - out["cash_usd"] + out["cash_eur"]
    out["gold"] = (gold.reindex(idx) / gold.reindex(idx).shift(1)) * fx_ret - 1
    out["eurusd"] = fx
    out.index = out.index.astype(str)
    path = os.path.join(DATA, "alloc_monthly_eur.csv")
    out.to_csv(path)
    print("écrit", path)
    core = out[["cash_eur", "eq_us", "oct", "omt", "gold"]].dropna()
    print("échantillon commun (US, oblig, or) :", core.index[0], "→", core.index[-1], len(core), "mois")
    print("dev :", out["eq_dev"].dropna().index[0], "→", out["eq_dev"].dropna().index[-1])
    ann = (1 + core).prod() ** (12 / len(core)) - 1
    vol = core.std() * np.sqrt(12)
    print(pd.DataFrame({"rdt_annuel_geo": ann, "vol_annuelle": vol}).round(4))
    print("corrélations :\n", core.corr().round(2))


if __name__ == "__main__":
    main()
