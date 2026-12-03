"""Grille pré-enregistrée §1 : portefeuille à objectif unique, horizons 2-5 ans.

Sortie : results_grid.csv (dans ce dossier, petit fichier).
Usage : OPENBLAS_NUM_THREADS=1 nice -n 19 python run_grid.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
C0 = 4980.0      # 4 100 $ (≈ 3 760 €) + 1 220 € de cash EUR
USD_PART = 3760.0
MONTHLY = 140.0
N = 10000
SEED = 20261202
HORIZONS = [2, 3, 4, 5]
SHARES = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
DEFS = ["MON", "OCT", "OMT", "MIX", "LIVA"]


def glide(T, H, kind):
    w = np.zeros((T, L.A))
    for m in range(T):
        rem = H - m // 12
        if kind == "GP-A":
            e = min(0.8, 0.2 * rem)
        elif kind == "GP-B":
            e = min(0.5, 0.1 * rem)
        else:  # GP-C
            e = 0.6 if rem > 1 else 0.0
        w[m] = L.const_weights(1, e, "MIX")[0]
    return w


def main():
    rows = []
    hists = {"eq_us": L.load_hist("eq_us"), "eq_dev": L.load_hist("eq_dev")}
    methods = {
        "M1": dict(method="M1", L=12, eq="eq_us"),
        "M2": dict(method="M1", L=24, eq="eq_us"),
        "M3": dict(method="M3", L=12, eq="eq_us"),
        "M4": dict(method="M4", L=None, eq="eq_us"),
        "M1-edm": dict(method="M1", L=12, eq="eq_us", eq_premium=0.04),
        "M1-bdm": dict(method="M1", L=12, eq="eq_us", bond_premium={"OCT": 0.002, "OMT": 0.005}),
        "M1-dev": dict(method="M1", L=12, eq="eq_dev"),
        "M1-pfu314": dict(method="M1", L=12, eq="eq_us", tax=L.PFU_2026),
    }
    for H in HORIZONS:
        T = 12 * H
        contrib = np.full(T, MONTHLY)
        for mname, mp in methods.items():
            df = hists[mp["eq"]]
            Rh = L.hist_matrix(df, mp["method"], eq_premium=mp.get("eq_premium"),
                               bond_premium=mp.get("bond_premium"))
            if mp["method"] == "M4":
                idx = L.rolling_idx(len(Rh), T)
            else:
                idx = L.stationary_bootstrap_idx(len(Rh), N, T, mp["L"], SEED + H)
            runs = []
            base = mname == "M1"
            defs = DEFS if base else ["MIX", "LIVA"]
            for d in defs:
                for e in SHARES:
                    if e == 1.0 and d != defs[0]:
                        continue
                    runs.append((f"{int(e*100)}/{d}", L.const_weights(T, e, d), "ann", "EUR"))
            if base:
                runs += [("60/30MIX/10or", L.const_weights(T, 0.6, "MIX", gold=0.1), "ann", "EUR"),
                         ("40/50MIX/10or", L.const_weights(T, 0.4, "MIX", gold=0.1), "ann", "EUR")]
                for gp in ["GP-A", "GP-B", "GP-C"]:
                    runs.append((gp, glide(T, H, gp), "ann", "EUR"))
                for d in ["MIX", "LIVA"]:
                    for e in SHARES:
                        if e == 1.0 and d != "MIX":
                            continue
                        runs.append((f"{int(e*100)}/{d}", L.const_weights(T, e, d), "none", "EUR"))
                        runs.append((f"{int(e*100)}/{d}", L.const_weights(T, e, d), "ann", "USD"))
            for name, w, mode, cost in runs:
                r = L.simulate(Rh, idx, w, contrib, C0, mode=mode, cost=cost, usd_part=USD_PART,
                               tax_rate=mp.get("tax", L.PFU))
                s = L.summarize(r, C0, contrib)
                s.update(H=H, method=mname, alloc=name, mode=mode, cost=cost,
                         e_moy=float(w[:, L.IX["EQ"]].mean()), n_paths=idx.shape[0])
                rows.append(s)
            print("H", H, mname, "ok", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "results_grid.csv"), index=False, float_format="%.4f")
    print("variantes simulées :", len(out))


if __name__ == "__main__":
    main()
