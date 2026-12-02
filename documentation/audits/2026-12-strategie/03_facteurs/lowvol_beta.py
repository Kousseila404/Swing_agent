"""B2. Faible volatilité : bat-elle simplement « moins d'actions + cash » au même beta ?

Comparaison : proxy low-vol (net 0,30 %/an) vs mélange marché×β + T-bill×(1−β), β estimé
sur la période PRÉ-publication (avant 2006) pour ne pas regarder le résultat testé.
Mesures : rendement géométrique, drawdowns des 4 épisodes en EUR, post-2006.

Usage : nice -n 19 python -I lowvol_beta.py → out_lowvol_beta.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lib import HERE, ff_section, nw_t, ann_geo, dd_window, max_dd, to_eur  # noqa: E402
from longonly import EPIS  # noqa: E402

f = ff_section("F-F_Research_Data_Factors", None)
mkt, rf = f["Mkt-RF"] + f["RF"], f["RF"]
S = {
    "LowVar-grandes": ff_section("25_Portfolios_ME_VAR_5x5", "Value")["BIG LoVAR"],
    "LowBeta-grandes": ff_section("25_Portfolios_ME_BETA_5x5", "Value")["BIG LoBETA"],
    "LowVar-quintile": ff_section("Portfolios_Formed_on_VAR", "Value")["Lo 20"],
}
rows = []
for name, r in S.items():
    r = r.dropna() - 0.003 / 12
    m, f_ = mkt.reindex(r.index), rf.reindex(r.index)
    pre = r.index.year < 2006
    beta = np.cov(r[pre], m[pre])[0, 1] / m[pre].var()
    mix = beta * m + (1 - beta) * f_
    d = r - mix
    row = dict(serie=name, beta_pre2006=beta, geo_lowvol=ann_geo(r), geo_mix=ann_geo(mix),
               exces_vs_mix=d.mean() * 12, t=nw_t(d),
               exces_post2006=d[~pre].mean() * 12, t_post2006=nw_t(d[~pre]),
               ddmax_eur_lowvol=max_dd(to_eur(r[r.index.year >= 1960])),
               ddmax_eur_mix=max_dd(to_eur(mix[mix.index.year >= 1960])))
    for ep, (a, b) in EPIS.items():
        row[f"dd_eur_{ep}_lowvol"] = dd_window(to_eur(r), a, b)
        row[f"dd_eur_{ep}_mix"] = dd_window(to_eur(mix), a, b)
    rows.append(row)
out = pd.DataFrame(rows).set_index("serie")
out.round(4).to_csv(os.path.join(HERE, "out_lowvol_beta.csv"))
pd.set_option("display.width", 250)
print(out.round(3).T)
