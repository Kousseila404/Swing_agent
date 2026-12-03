"""Re-implémentation indépendante (sans coûts ni impôt) du drawdown total avant mariage, stratégies A/B/C25."""
import sys, numpy as np, pandas as pd
S = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
df = pd.read_csv(f"{S}/alloc_monthly_eur.csv", index_col=0)
eqcol = sys.argv[1] if len(sys.argv) > 1 else "eq_us"
start = sys.argv[2] if len(sys.argv) > 2 else None
cols = [eqcol, "cash_eur"] + ([] if len(sys.argv) > 2 else ["oct", "omt", "gold"])  # argv[2]=1971-02 : inclut 1971-76
d = df[cols].dropna()
if start: d = d.loc[start:]
eq, cash = d[eqcol].values, d["cash_eur"].values
cm = 1.025 ** (1 / 12) - 1
eqx = np.expm1(np.log1p(eq) - np.log1p(cash) + np.log1p(cm))
mon = np.full_like(eq, cm)
Th = len(eq); T = 24; C0 = 4980.0; c = 140.0
def boot(N=10000, L=12, seed=1):
    rng = np.random.default_rng(seed); idx = np.empty((N, T), int); idx[:, 0] = rng.integers(Th, size=N)
    for t in range(1, T):
        j = rng.random(N) < 1 / L
        idx[:, t] = np.where(j, rng.integers(Th, size=N), (idx[:, t - 1] + 1) % Th)
    return idx
def run(idx, R_eq, R_mon, e0, contrib_eq_share):
    N = idx.shape[0]; Ve = np.full(N, C0 * e0); Vm = np.full(N, C0 * (1 - e0))
    twr = np.ones(N); peak = np.ones(N); mdd = np.zeros(N)
    for t in range(T):
        Ve += c * contrib_eq_share; Vm += c * (1 - contrib_eq_share)
        vb = Ve + Vm; Ve *= 1 + R_eq[idx[:, t]]; Vm *= 1 + R_mon[idx[:, t]]
        twr *= (Ve + Vm) / vb; peak = np.maximum(peak, twr); mdd = np.minimum(mdd, twr / peak - 1)
    return mdd
roll = np.arange(Th - T + 1)[:, None] + np.arange(T)[None, :]
# C25 : poche 2029 € XEON, reste 80/20 ; apports 80/20
x0 = 2029.0; eC = (C0 - x0) * 0.8 / C0
for name, idx, Re, Rm in [("M1", boot(), eqx, mon), ("M4", roll, eq, cash)]:
    for s, e0, ce in [("A", .8, .8), ("B", .8, 0.0), ("C25", eC, .8)]:
        m = run(idx, Re, Rm, e0, ce)
        print(f"{eqcol} {name} {s}: P(DD<=-25%)={np.mean(m<=-.25):.3f} P(DD<=-20%)={np.mean(m<=-.20):.3f} P(DD<=-21.5%)={np.mean(m<=-.215):.3f} p5={np.percentile(m,5)*100:.1f}")
