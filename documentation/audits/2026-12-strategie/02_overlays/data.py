"""Construction du panel mensuel (fin de mois) utilisé par l'étude des overlays.

Sources (cache partagé, voir BRIEF.md) :
  - Ken French : F-F_Research_Data_Factors(.csv, _daily) -> marché US VW total return + T-bill 1 mois
  - Ken French : Ind_all.Dat (F-F International Indices) -> actions hors US (VW, USD) depuis 1975
  - Ken French : 10_Portfolios_Prior_12_2 -> décile momentum haut (proxy satellite ADR-022)
  - FRED : GS10 (taux 10 ans US), IRLTLT01DEM156N (Bund 10 ans), IR3TIB01DEM156N (3 mois DE/€),
           CCUSSP01DEM650N (USD par DEM fin de mois, converti en EUR synthétique) jusqu'à 1998,
           DEXUSEU (quotidien, dernier cours du mois) à partir de 1999
  - Shiller ie_data.xls : rendement du dividende D/P (pour séparer revenu / plus-value, fiscalité)
Toutes les séries sont des rendements simples mensuels (décimaux).
"""
import os
import sys
import numpy as np
import pandas as pd

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
PYLIBS = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/pylibs"  # xlrd
CACHE = os.path.join(DATA, "overlays_panel_monthly.pkl")
CACHE_D = os.path.join(DATA, "overlays_panel_daily.pkl")
DEM_PER_EUR = 1.95583


def _kf_block(path, start_line_pred, ncols):
    """Lit un bloc AAAAMM de Ken French à partir de la première ligne de données."""
    rows = []
    with open(path) as f:
        lines = f.readlines()
    i = start_line_pred(lines)
    for ln in lines[i:]:
        s = ln.strip().replace(",", " ").split()
        if not s or not s[0].isdigit() or len(s[0]) != 6:
            if rows:
                break
            continue
        rows.append([int(s[0])] + [float(x) for x in s[1:1 + ncols]])
    df = pd.DataFrame(rows).set_index(0)
    df.index = pd.to_datetime(df.index.astype(str), format="%Y%m") + pd.offsets.MonthEnd(0)
    return df / 100.0


def _fred(name):
    df = pd.read_csv(os.path.join(DATA, f"fred_{name}.csv"), parse_dates=["observation_date"])
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = df["observation_date"]
    return s.dropna()


def _bond_tr(yield_pct_monthly):
    """Rendement total d'une obligation au pair 10 ans (coupon semestriel) refinancée chaque mois.
    Coupon = taux du mois précédent ; prix après 1 mois au taux du mois courant."""
    y = yield_pct_monthly / 100.0
    c = y.shift(1)
    n = 2 * (10 - 1 / 12)
    yy = y / 2
    price = (c / 2) * (1 - (1 + yy) ** -n) / yy + (1 + yy) ** -n
    tr = price - 1 + c / 12
    inc = c / 12
    return tr, inc


def build_monthly():
    if os.path.exists(CACHE):
        return pd.read_pickle(CACHE)
    kf = _kf_block(os.path.join(DATA, "kf/F-F_Research_Data_Factors.csv"),
                   lambda L: next(i for i, l in enumerate(L) if l.startswith(",Mkt-RF")) + 1, 4)
    us = kf[1] + kf[4]
    rf = kf[4]
    intl = _kf_block(os.path.join(DATA, "kf/Ind_all.Dat"), lambda L: 3, 1)[1]
    mom = _kf_block(os.path.join(DATA, "kf/10_Portfolios_Prior_12_2.csv"),
                    lambda L: next(i for i, l in enumerate(L) if "Value Weight Returns -- Monthly" in l) + 2, 10)[10]

    me = lambda s: s.resample("ME").last()
    gs10 = _fred("GS10"); gs10.index = gs10.index + pd.offsets.MonthEnd(0)
    bund = _fred("IRLTLT01DEM156N"); bund.index = bund.index + pd.offsets.MonthEnd(0)
    de3m = _fred("IR3TIB01DEM156N"); de3m.index = de3m.index + pd.offsets.MonthEnd(0)
    ust_tr, ust_inc = _bond_tr(gs10)
    bund_tr, bund_inc = _bond_tr(bund)
    eurc = de3m.shift(1) / 100 / 12

    # EUR/USD (USD pour 1 EUR) fin de mois
    usd_per_dem = _fred("CCUSSP01DEM650N"); usd_per_dem.index = usd_per_dem.index + pd.offsets.MonthEnd(0)
    eurusd_old = usd_per_dem  # série OECD déjà exprimée en équivalent EUR (DEM / 1.95583)
    d = _fred("DEXUSEU")
    eurusd_new = me(d)
    eurusd = pd.concat([eurusd_old[eurusd_old.index < "1999-01-01"], eurusd_new])
    eur_per_usd = 1.0 / eurusd

    # Dividend yield (Shiller) pour la part "revenu" des actions US
    sys.path.insert(0, PYLIBS)
    x = pd.read_excel(os.path.join(DATA, "shiller_ie_data.xls"), sheet_name="Data", header=None, skiprows=8)
    x = x[[0, 1, 2]].dropna(subset=[0, 1])
    x = x[pd.to_numeric(x[0], errors="coerce").notna()]
    dates = x[0].astype(float).map(lambda v: f"{int(v)}-{int(round((v - int(v)) * 100)):02d}")
    dp = pd.Series((pd.to_numeric(x[2], errors="coerce") / pd.to_numeric(x[1], errors="coerce")).values,
                   index=pd.to_datetime(dates.values) + pd.offsets.MonthEnd(0))
    dp = dp.dropna()

    p = pd.DataFrame({"us": us, "rf": rf, "intl": intl, "mom": mom, "ust": ust_tr, "ust_inc": ust_inc,
                      "bund": bund_tr, "bund_inc": bund_inc, "eurc": eurc, "eur_per_usd": eur_per_usd})
    p["dp"] = dp.reindex(p.index).ffill().fillna(0.014)
    p.loc[p.index > dp.index[-1], "dp"] = 0.014
    p["us_inc"] = p["dp"] / 12
    p["intl_inc"] = 0.03 / 12
    p["fx"] = p["eur_per_usd"] / p["eur_per_usd"].shift(1) - 1  # rendement de l'USD vu de l'EUR

    # signaux à partir du quotidien
    dd = build_daily()
    tri = (1 + dd["us"]).cumprod()
    ma200 = tri.rolling(200).mean()
    above200 = (tri > ma200).resample("ME").last()
    vol1m = dd["us"].resample("ME").std() * np.sqrt(252)
    p["above200"] = above200.reindex(p.index)
    p["vol1m"] = vol1m.reindex(p.index)
    p.to_pickle(CACHE)
    return p


def build_daily():
    if os.path.exists(CACHE_D):
        return pd.read_pickle(CACHE_D)
    rows = []
    with open(os.path.join(DATA, "kf/F-F_Research_Data_Factors_daily.csv")) as f:
        for ln in f:
            s = ln.strip().split(",")
            if len(s) >= 5 and s[0].strip().isdigit() and len(s[0].strip()) == 8:
                rows.append((s[0].strip(), float(s[1]), float(s[4])))
    df = pd.DataFrame(rows, columns=["d", "mrf", "rf"])
    df.index = pd.to_datetime(df["d"], format="%Y%m%d")
    out = pd.DataFrame({"us": (df["mrf"] + df["rf"]) / 100, "rf": df["rf"] / 100})
    fx = _fred("DEXUSEU")
    out["eur_per_usd"] = (1 / fx).reindex(out.index).ffill()
    out.to_pickle(CACHE_D)
    return out


if __name__ == "__main__":
    p = build_monthly()
    pd.set_option("display.width", 200)
    print(p.loc["1970":].describe().T[["count", "mean", "std", "min", "max"]])
    print(p.loc["2025-06":].round(4))
    an = (1 + p[["us", "rf", "intl", "ust", "bund", "eurc"]]).resample("YE").prod() - 1
    print(an.loc["2000":"2025"].round(3))
