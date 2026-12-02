"""D. Coût réel du satellite ADR-022 (30 titres momentum 12-1, rebalance mensuel) sur
eToro pour CE capital, et traînée fiscale PFU en CTO. Hypothèses fixées avant calcul :

- Frais eToro actions (UE) : 1 $ à l'ouverture ET 1 $ à la clôture de chaque position
  (page officielle eToro « fees », consultée le 2026-12-02) ; ETF : 0 commission.
- Spread : 0,10 % par côté (grandes capis US ; prudence).
- Change EUR→USD : 0,75 % par conversion (identique pour un ETF US ; évité par un
  ETF UCITS coté en EUR) — compté à part.
- Rotation mensuelle (part des 30 lignes remplacées) : 10 %, 20 %, 30 % (plafond ADR-022 31 %).
  Les apports mensuels sont investis dans les achats de rotation (pas de ligne en plus) :
  hypothèse favorable au satellite.
- Poche long terme = 25 / 50 / 75 % (et 100 % = ADR-022 initial) des ≈ 4 100 $ ;
  satellite = 30 % de la poche ; apports = 140 € × part de la poche × 30 %.
- Impôt : PFU 30 % (sensibilité 31,4 %), plus-values nettes annuelles, moins-values
  reportables 10 ans, liquidation finale imposée ; modèle « vente au prorata » (borne
  haute : le momentum vend surtout des perdants relatifs).

Usage : nice -n 19 python -I satellite_cost.py → out_satellite_cost.csv, out_tax_drag.csv,
out_satellite_under.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lib import HERE, ff_section, to_eur, roll_under  # noqa: E402

CAPITAL_USD = 4100.0
EURUSD = 1.16           # ordre de grandeur fin 2026 (sensibilité négligeable)
APPORT_EUR = 140.0
N_LINES = 30
FEE_SIDE = 1.0
SPREAD = 0.0010
FX = 0.0075


def cost_table():
    rows = []
    for share in (0.25, 0.50, 0.75, 1.00):
        for T in (0.10, 0.20, 0.30):
            v = CAPITAL_USD * share * 0.30
            add = APPORT_EUR * EURUSD * share * 0.30
            fees_y, val_y = [], []
            fees_y.append(N_LINES * FEE_SIDE)  # constitution initiale
            for year in range(10):
                fees = 0.0
                vals = []
                for _ in range(12):
                    trades = 2 * T * N_LINES
                    fees += trades * FEE_SIDE + 2 * T * v * SPREAD
                    v = v * 1.006 + add  # ~7 %/an brut, ordre de grandeur
                    vals.append(v)
                fees_y.append(fees)
                val_y.append(np.mean(vals))
            fees_y[-1] += N_LINES * FEE_SIDE  # liquidation finale
            c1 = (fees_y[0] + fees_y[1]) / val_y[0]
            c10 = sum(fees_y) / sum(val_y)
            breakeven = 12 * 2 * T * N_LINES * FEE_SIDE / 0.005
            rows.append(dict(part_poche_LT=share, rotation_mens=T,
                             satellite_init_usd=CAPITAL_USD * share * 0.30,
                             par_ligne_usd=CAPITAL_USD * share * 0.30 / N_LINES,
                             cout_an1_pct=100 * c1, cout_moy_10a_pct=100 * c10,
                             taille_pour_cout_0_5pct_usd=breakeven))
    return pd.DataFrame(rows)


def tax_sim(rets, T, years, rate, rng, n_paths=4000, block=12):
    """Traînée fiscale annualisée (richesse nette T vs buy&hold), bootstrap par blocs."""
    r = rets.values
    n = 12 * years
    out = []
    for _ in range(n_paths):
        idx = np.concatenate([np.arange(s, s + block) for s in
                              rng.integers(0, len(r) - block, size=n // block + 1)])[:n]
        path = r[idx]
        res = []
        for turn in (T, 0.0):
            V, B, carry, gains_y = 1.0, 1.0, [], 0.0
            for k, x in enumerate(path):
                V *= 1 + x
                if turn > 0:
                    g = turn * (V - B)
                    B = B * (1 - turn) + turn * V
                    gains_y += g
                if (k + 1) % 12 == 0:
                    net = gains_y
                    if net > 0:
                        # imputer les moins-values reportées (FIFO, 10 ans)
                        while carry and net > 0:
                            use = min(carry[0][1], net)
                            net -= use
                            carry[0][1] -= use
                            if carry[0][1] <= 1e-12:
                                carry.pop(0)
                        tax = rate * net
                        V -= tax
                        B -= tax  # l'impôt est payé en vendant au prorata (approximation)
                    elif net < 0:
                        carry.append([k, -net])
                    carry = [c for c in carry if k - c[0] < 120]
                    gains_y = 0.0
            final_gain = V - B - sum(c[1] for c in carry)
            W = V - rate * max(0.0, final_gain)
            res.append(W)
        out.append((res[0] / res[1]) ** (1 / years) - 1)
    out = np.array(out)
    return np.median(out), np.percentile(out, 5), np.percentile(out, 95)


def main():
    ct = cost_table()
    ct.round(2).to_csv(os.path.join(HERE, "out_satellite_cost.csv"), index=False)
    pd.set_option("display.width", 220)
    print(ct.round(2).to_string(index=False))

    # traînée fiscale : rendements du proxy momentum grandes capis US post-1993, en EUR
    mom = ff_section("25_Portfolios_ME_Prior_12_2", "Value")["BIG HiPRIOR"]
    rets = to_eur(mom[mom.index.year >= 1993]).dropna()
    rng = np.random.default_rng(20261202)
    rows = []
    for rate in (0.30, 0.314):
        for T in (0.10, 0.20, 0.30):
            for years in (5, 10, 20):
                med, p5, p95 = tax_sim(rets, T, years, rate, rng)
                rows.append(dict(PFU=rate, rotation_mens=T, horizon=years,
                                 trainee_med_pct_an=100 * med, p5=100 * p5, p95=100 * p95))
    tx = pd.DataFrame(rows)
    tx.round(3).to_csv(os.path.join(HERE, "out_tax_drag.csv"), index=False)
    print(tx.round(3).to_string(index=False))

    # S3 : probabilité de sous-performer le marché, momentum grandes capis US post-1993,
    # net de coûts eToro réels (cout_moy_10a, rotation 20 %) + traînée fiscale médiane
    f = ff_section("F-F_Research_Data_Factors", None)
    mkt = (f["Mkt-RF"] + f["RF"])
    m = mom[mom.index.year >= 1993].dropna()
    mk = mkt.reindex(m.index)
    rows = []
    tax20 = tx[(tx.PFU == 0.30) & (tx.rotation_mens == 0.20) & (tx.horizon == 10)].trainee_med_pct_an.iloc[0]
    for share in (0.25, 0.50, 0.75, 1.00):
        c = ct[(ct.part_poche_LT == share) & (ct.rotation_mens == 0.20)].cout_moy_10a_pct.iloc[0]
        drag = (c - tax20) / 100 / 12  # tax20 est négatif (perte) → on l'ajoute au coût
        net = m - drag
        row = dict(part_poche_LT=share, cout_total_pct_an=c - tax20,
                   exces_net_an=(net - mk).mean() * 12)
        for y in (5, 10):
            row[f"P_sous_{y}a"], _ = roll_under(net, mk, y)
        rows.append(row)
    su = pd.DataFrame(rows)
    su.round(3).to_csv(os.path.join(HERE, "out_satellite_under.csv"), index=False)
    print(su.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
