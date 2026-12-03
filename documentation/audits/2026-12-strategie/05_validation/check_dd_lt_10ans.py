import numpy as np, pandas as pd
S = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
df = pd.read_csv(f"{S}/alloc_monthly_eur.csv", index_col=0)
cm = 1.025 ** (1 / 12) - 1
def boot(Th, N=10000, T=120, L=12, seed=2):
    rng = np.random.default_rng(seed); idx = np.empty((N, T), int); idx[:, 0] = rng.integers(Th, size=N)
    for t in range(1, T):
        j = rng.random(N) < 1 / L; idx[:, t] = np.where(j, rng.integers(Th, size=N), (idx[:, t - 1] + 1) % Th)
    return idx
for eqcol, start, extra in [("eq_us", "1976-07", ["oct"]), ("eq_us", "1971-02", []), ("eq_dev", "1990-07", [])]:
    d = df[[eqcol, "cash_eur"] + extra].dropna().loc[start:]
    eq, cash = d[eqcol].values, d.cash_eur.values
    eqx = np.expm1(np.log1p(eq) - np.log1p(cash) + np.log1p(cm))
    idx = boot(len(eq))
    for e in (0.8, 1.0):
        # monthly-rebalanced constant mix TWR (approximation of R-ann)
        r = e * eqx[idx] + (1 - e) * cm
        twr = np.cumprod(1 + r, 1); peak = np.maximum.accumulate(np.maximum(twr, 1), 1)
        mdd = (twr / peak - 1).min(1)
        print(f"{eqcol} {start} e={e}: P(DD<=-40)={np.mean(mdd<=-.4):.3f} P(DD<=-50)={np.mean(mdd<=-.5):.3f} P(DD<=-35)={np.mean(mdd<=-.35):.3f} medDD={np.median(mdd)*100:.0f} p5={np.percentile(mdd,5)*100:.0f}")
