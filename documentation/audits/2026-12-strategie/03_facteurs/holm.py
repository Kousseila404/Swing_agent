"""E. Correction multiple (Holm, FWER 5 %) sur TOUTES les p-values décisionnelles de
l'agent : primes long-short post-publication (14), tilts long-only post-publication nets
(13), low-vol vs mélange au même beta post-2006 (3), ETF réels depuis lancement (14).
Les 54 tests PIT de la recherche du 2026-11-20 s'ajoutent en pratique (seuil encore plus dur).

Usage : python -I holm.py (après premia.py, longonly.py, lowvol_beta.py, etf_live.py)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd  # noqa: E402
from lib import HERE, holm, p_two  # noqa: E402

p = {}
a = pd.read_csv(os.path.join(HERE, "out_premia.csv"), index_col=0)
for k, v in a["p_post"].items():
    p[f"LS post-pub {k}"] = v
b = pd.read_csv(os.path.join(HERE, "out_longonly.csv"), index_col=0)
for k, v in b["p_post"].items():
    p[f"LO post-pub {k}"] = v
c = pd.read_csv(os.path.join(HERE, "out_lowvol_beta.csv"), index_col=0)
for k, v in c["t_post2006"].items():
    p[f"LowVol vs mix post-2006 {k}"] = p_two(v)
d = pd.read_csv(os.path.join(HERE, "out_etf_live.csv"), index_col=0)
for k, v in d["p"].items():
    p[f"ETF {k} vs {d.loc[k, 'ref']}"] = v
adj = holm(p)
out = pd.DataFrame({"p_brut": p, "p_holm": adj}).sort_values("p_brut")
out["signif_5pct_holm"] = out["p_holm"] < 0.05
out.round(4).to_csv(os.path.join(HERE, "out_holm.csv"))
print(f"{len(p)} tests")
print(out.head(12).round(4).to_string())
