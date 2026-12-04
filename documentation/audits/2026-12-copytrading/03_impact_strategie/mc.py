"""Monte Carlo 24 mois (déc. 2026 -> fin 2028), en EUR, compte TOTAL (Trading + Cash EUR) + 140 €/mois en XEON.
Monde : bootstrap stationnaire (bloc moyen 12 mois) des rendements mensuels en EUR (cache de 01_allocation),
en excès du monétaire EUR + monétaire prospectif 2,5 %/an (même convention que 01, variante M1-dev).
Copies : r_c = cash + beta (r_w - cash) + eps - cout/12, eps ~ N(0, TE/sqrt 12) ou Student t4 (variante).
Alpha des traders = 0 (hypothèse neutre). Cash USD : 3 %/an + variation EUR/USD tirée dans le même mois.
Drawdown = TWR du compte total, fins de mois (≈ 4-5 pts de moins qu'en quotidien, cf. 05_validation)."""
import sys, numpy as np, pandas as pd
S = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
df = pd.read_csv(f"{S}/alloc_monthly_eur.csv", index_col=0)
EQ = sys.argv[1] if len(sys.argv) > 1 else "eq_dev"
START = sys.argv[2] if len(sys.argv) > 2 else None
d = df[[EQ, "cash_eur", "eurusd"]].copy()
d["fxr"] = d["eurusd"].shift(1) / d["eurusd"] - 1          # rendement EUR d'un dollar détenu
d = d.dropna()
if START: d = d.loc[START:]
Th = len(d); T = 24; N = 20000
cm = 1.025 ** (1 / 12) - 1
w = np.expm1(np.log1p(d[EQ].values) - np.log1p(d["cash_eur"].values) + np.log1p(cm))   # monde
fx = d["fxr"].values
rng = np.random.default_rng(7)
idx = np.empty((N, T), int); idx[:, 0] = rng.integers(Th, size=N)
for t in range(1, T):
    j = rng.random(N) < 1 / 12
    idx[:, t] = np.where(j, rng.integers(Th, size=N), (idx[:, t - 1] + 1) % Th)
RW = w[idx]; FX = fx[idx]
R_vwce = RW - 0.002 / 12
R_usd = (1 + 0.03 / 12) * (1 + FX) - 1
R_xeon = np.full_like(RW, cm - 0.001 / 12)
Z = rng.standard_normal((N, T)); Zt = rng.standard_t(4, (N, T)) / np.sqrt(2.0)   # t4 réduite à variance 1
def copy_ret(beta, te, cost, tdist=False, z=None):
    e = (Zt if tdist else Z) if z is None else z
    return cm + beta * (RW - cm) + e * te / np.sqrt(12) - cost / 12
FXR = 1.07998
C_EUR = 5884.80 / FXR; VW = 3033.85 / FXR; USD = 1086.42 / FXR; EURC = 1360.0
TOT = C_EUR + VW + USD + EURC
def sim(pockets, glide=None):
    """pockets : liste (valeur0, matrice rendements). glide : (i_from, i_to, mois) transfert linéaire."""
    V = [np.full(N, v0, float) for v0, _ in pockets]
    xeon_i = [k for k, (_, R) in enumerate(pockets) if R is R_xeon]
    twr = np.ones(N); peak = np.ones(N); mdd = np.zeros(N); paid = sum(v for v, _ in pockets)
    for t in range(T):
        if glide and t < glide[2]:
            i, j, n = glide; amt = V[i] / (n - t); V[i] = V[i] - amt; V[j] = V[j] + amt * (1 - 0.0015)
        before = sum(V)
        for k, (_, R) in enumerate(pockets): V[k] = V[k] * (1 + R[:, t])
        after = sum(V); twr *= after / before; peak = np.maximum(peak, twr); mdd = np.minimum(mdd, twr / peak - 1)
        if xeon_i: V[xeon_i[0]] = V[xeon_i[0]] + 140.0
        else: V.append(np.full(N, 140.0)); pockets = pockets + [(0, R_xeon)]; xeon_i = [len(V) - 1]
        paid += 140
    fin = sum(V)
    return mdd, fin, paid
def report(name, mdd, fin, paid, ref_fin=None):
    q = lambda a, p: np.percentile(a, p)
    r = dict(scenario=name, P_DD25=np.mean(mdd <= -.25), P_DD215=np.mean(mdd <= -.215), P_DD15=np.mean(mdd <= -.15),
             DD_med=q(mdd, 50), DD_p5=q(mdd, 5), fin_med=q(fin, 50), fin_p5=q(fin, 5), P_sous_verse=np.mean(fin < paid))
    if ref_fin is not None:
        dlt = fin - ref_fin; r.update(ecart_vs_B_p5=q(dlt, 5), ecart_vs_B_med=q(dlt, 50), ecart_vs_B_p95=q(dlt, 95))
    return r
B_cost = 0.0006 + 0.0015   # vente copies (spread) + conversion USD->VWCE.DE
def scenarios(beta=1.10, te=0.085, cost=0.005, tdist=False):
    Rc = copy_ret(beta, te, cost, tdist)
    out = {}
    tot_net = TOT - C_EUR * B_cost
    out["B  arrêt total, 80/20 au niveau du compte"] = [(0.8 * tot_net - 0, R_vwce), (USD, R_usd), (tot_net - 0.8 * tot_net - USD, R_xeon)]
    out["A1 tout garder, 1 360 € en VWCE"] = [(C_EUR, Rc), (VW + EURC, R_vwce), (USD, R_usd), (0, R_xeon)]
    out["A2 tout garder, 1 360 € en XEON"] = [(C_EUR, Rc), (VW, R_vwce), (USD, R_usd), (EURC, R_xeon)]
    # C : une copie conservée (≈ 15 % du compte), le reste ramené à 80 % actions au total
    for lab, v, b, t_ in (("C1 garder 1 copie ≈ 15 % (β 0,95, TE 12,5 %)", 1695.72 / FXR, 0.95, 0.125),
                          ("C2 garder 1 copie ≈ 11 % (β 1,45, TE 14 %)", 1240.58 / FXR, 1.45, 0.14)):
        Rc1 = copy_ret(b, t_, cost, tdist, z=rng.standard_normal((N, T)))
        tn = TOT - (C_EUR - v) * B_cost
        out[lab] = [(v, Rc1), (0.8 * tn - v, R_vwce), (USD, R_usd), (tn - 0.8 * tn - USD, R_xeon)]
    res = {}
    for k, p in out.items(): res[k] = sim(p)
    # D : réduction linéaire sur 12 mois vers B (copies -> VWCE), 1 360 € en XEON
    res["D  réduction progressive sur 12 mois"] = sim([(C_EUR, Rc), (VW, R_vwce), (USD, R_usd), (EURC, R_xeon)], glide=(0, 1, 12))
    refB = res["B  arrêt total, 80/20 au niveau du compte"][1]
    rows = [report(k, *v, ref_fin=refB) for k, v in res.items()]
    return pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(f"Série actions {EQ} {d.index[0]}->{d.index[-1]} ({Th} mois) ; total départ {TOT:.0f} € ; apports 24×140 €")
base = scenarios()
print("\n== Base : β 1,10, TE 8,5 %, coût copies 0,5 %/an, normal ==")
print(base.round(3).to_string(index=False)); base.to_csv(f"out_mc_{EQ}{'_'+START if START else ''}.csv", index=False)
print("\n== Sensibilité (option A2 vs B) : P(DD≤-25 %) / P(DD≤-21,5 %) / DD 5 % pire / écart final A2-B (p5, p95) ==")
for beta in (1.0, 1.1, 1.3):
    for te in (0.06, 0.085, 0.12, 0.16):
        for td in (False, True):
            r = scenarios(beta, te, 0.005, td)
            a = r[r.scenario.str.startswith("A2")].iloc[0]; a1 = r[r.scenario.str.startswith("A1")].iloc[0]; b = r[r.scenario.str.startswith("B ")].iloc[0]
            print(f"β {beta:.2f} TE {te:.3f} {'t4' if td else 'N '} | A1 {a1.P_DD25:.3f}/{a1.P_DD215:.3f}/{a1.DD_p5:+.3f} | A2 {a.P_DD25:.3f}/{a.P_DD215:.3f}/{a.DD_p5:+.3f} | B {b.P_DD25:.3f}/{b.P_DD215:.3f}/{b.DD_p5:+.3f} | A2-B p5 {a.ecart_vs_B_p5:+.0f} € p95 {a.ecart_vs_B_p95:+.0f} €")
# Copy stop-loss robchamow : déclenchement si la copie perd ≈ 43 % depuis aujourd'hui
Rr = copy_ret(1.45, 0.14, 0.005, False, z=rng.standard_normal((N, T)))
nav = np.cumprod(1 + Rr, axis=1)
print(f"\nP(copie robchamow ≤ −43 % sur 24 mois, β 1,45 TE 14 %, fins de mois) = {np.mean(nav.min(axis=1) <= 0.57):.4f}")
Rr = copy_ret(1.45, 0.14, 0.005, True)
nav = np.cumprod(1 + Rr, axis=1); print(f"idem t4 = {np.mean(nav.min(axis=1) <= 0.57):.4f}")
