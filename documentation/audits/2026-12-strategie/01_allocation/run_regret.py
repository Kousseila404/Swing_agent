"""Montant du mariage inconnu (0 à 75 % du capital projeté) : quelle répartition limite le regret ?

Stratégies (un seul compte eToro, retrait fin 2028 en vendant XEON d'abord, puis le reste au prorata) :
  A    « tout long terme » : e actions / (1-e) XEON dès aujourd'hui, rebalancement annuel
  B    « progressif » : capital initial en e/(1-e) ; les 140 €/mois vont à XEON jusqu'à fin 2028 ;
       fin 2028 : on paie le mariage, le reliquat XEON est réinvesti vers la cible
  C25  poche XEON dotée aujourd'hui pour 25 % (2 085 €), apports vers la poche LT
  C50  idem 50 % (4 170 €)
  D    tout en XEON jusqu'à fin 2028, puis e/(1-e)
Besoin réel fin 2028 : 0, 2 085, 4 170, 6 255 € (0/25/50/75 % de 8 340 €).
Sortie : results_regret.csv.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_lib as L  # noqa: E402
from run_pockets import (C0, USD_PART, MONTHLY, T, TW, PROJ, VARIANTS, DOT_RATE, dotation, wb,  # noqa: E402
                         cvar_low, setup)

HERE = os.path.dirname(os.path.abspath(__file__))
NEEDS = [0.0, 0.25, 0.50, 0.75]
E_LT = [0.8, 1.0]


def strategies(e):
    lt = wb(1, {"EQ": e, "MON": 1 - e})[0]
    mon = wb(1, {"MON": 1.0})[0]
    out = {}
    w = np.tile(lt, (T, 1))
    out["A"] = dict(weights=w, mode="ann", contrib_w=None, rebal_at=(), ann_from=0)
    out["B"] = dict(weights=w, mode="ann", contrib_w=(mon, TW), rebal_at=(TW,), ann_from=TW + 1)
    for f in (0.25, 0.50):
        x0, mw = dotation(f * PROJ, DOT_RATE)
        w0 = wb(1, {"MON": x0 / C0 + (1 - x0 / C0) * (1 - e), "EQ": (1 - x0 / C0) * e})[0]
        wc = np.tile(lt, (T, 1))
        wc[:TW] = w0
        cw = (wb(1, {"MON": mw / MONTHLY + (1 - mw / MONTHLY) * (1 - e), "EQ": (1 - mw / MONTHLY) * e})[0], TW)
        out[f"C{int(f*100)}"] = dict(weights=wc, mode="ann", contrib_w=cw, rebal_at=(TW,), ann_from=TW + 1)
    wd = np.tile(lt, (T, 1))
    wd[:TW] = mon
    out["D"] = dict(weights=wd, mode="ann", contrib_w=(mon, TW), rebal_at=(TW,), ann_from=TW + 1)
    return out


def main():
    rows = []
    for vname in ["M1", "M1-dev", "M1-edm", "M4"]:
        vp = VARIANTS[vname]
        Rh, idx = setup(vp)
        for e in E_LT:
            for sname, sp in strategies(e).items():
                for need in NEEDS:
                    W = need * PROJ
                    r = L.simulate(Rh, idx, sp["weights"], np.full(T, MONTHLY), C0, mode=sp["mode"],
                                   withdrawal=(TW, W, "safe_first"), usd_part=USD_PART,
                                   checkpoints=(60, T), record=True, contrib_w=sp["contrib_w"],
                                   rebal_at=sp["rebal_at"], ann_from=sp["ann_from"])
                    mtot24 = L.mdd_combined([r["rec"]], TW)
                    rows.append(dict(variant=vname, e_LT=e, strat=sname, besoin=need, W=W,
                                     P_manque=float((r["wd_net"] < W - 0.5).mean()) if W > 0 else 0.0,
                                     P_vente_actions_en_perte=float(r["wd_eq_loss"].mean()),
                                     TOT_P_MDD25_24=float((mtot24 <= -0.25).mean()),
                                     TOT_MDD24_p5=float(np.percentile(mtot24, 5) * 100),
                                     P_MDD25_10a=float((r["mdd"] <= -0.25).mean()),
                                     tot60_med=float(np.median(r["cps"][60])),
                                     tot120_med=float(np.median(r["final"])),
                                     tot120_CVaR5=cvar_low(r["final"]),
                                     impots_med=float(np.median(r["taxes"]))))
            print(vname, e, "ok", flush=True)
    df = pd.DataFrame(rows)
    g = df.groupby(["variant", "e_LT", "besoin"])
    df["regret_med"] = g["tot120_med"].transform("max") - df["tot120_med"]
    df["regret_cvar"] = g["tot120_CVaR5"].transform("max") - df["tot120_CVaR5"]
    df.to_csv(os.path.join(HERE, "results_regret.csv"), index=False, float_format="%.4f")
    print("lignes :", len(df))


if __name__ == "__main__":
    main()
