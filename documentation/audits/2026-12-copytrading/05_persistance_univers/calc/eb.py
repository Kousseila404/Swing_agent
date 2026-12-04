"""Agent 05 — shrinkage bayésien (empirical Bayes) et prévision hors échantillon de l'alpha
des 4 traders copiés, à partir de l'univers des Popular Investors.

A. Prior « in-sample » : alphas CAPM (vs MSCI World USD) de tous les PI avec >= 36 mois,
   modèle a_i ~ N(mu, tau^2 + se_i^2), (mu, tau) par maximum de vraisemblance.
B. Prior « hors échantillon » : alphas réalisés sur les 24 mois SUIVANT chaque date de formation
   (cohortes annuelles), dispersion vraie = var(alpha_futur) - moyenne(se_futur^2).
C. Régression prédictive (Fama-MacBeth) : alpha_24m_futur = a + b * alpha_passé (tout l'historique
   disponible à T, >= 36 mois). b = coefficient de persistance ; E[alpha futur | passé] = a + b*alpha.
D. P(battre MSCI World sur 2 ans) : simulation (alpha, beta, tracking error, prime de marché).

Usage : python3 eb.py > ../out/eb.txt
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import optimize, stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import H as CALC, capm, load_bench, load_panel, nw_mean  # noqa: E402

OUT = os.path.join(CALC, "..", "out")
R, META, NAMES = load_panel("gain", ("rankings_pi_LastTwoYears.json",))
B = load_bench()
R = R.loc[R.index >= B.index[1]].clip(lower=-1.0)
B = B.reindex(R.index)
W, RF = B["world"], B["rf"]
months = R.index
COPIED = {n: c for c, n in NAMES.items() if n in ("leandrool", "FundManagerZech", "robchamow", "petelu")}
MIN = 36
out = {}
lines = []
P = lines.append


def hist_alpha(T, min_months=MIN):
    """alpha CAPM sur tout l'historique disponible jusqu'à T (mois non manquants), >= min_months, actif 2/3."""
    sub = R.loc[:T]
    res = {}
    for c in sub.columns:
        y = sub[c].dropna()
        if len(y) < min_months or (y != 0).sum() < 2 * len(y) / 3:
            continue
        # exige une série contiguë jusqu'à T
        if y.index[-1] != T:
            continue
        r = capm(y, W.reindex(y.index), RF.reindex(y.index))
        res[c] = r
    return pd.DataFrame(res).T.astype(float)


def ml_prior(a, se):
    def nll(p):
        mu, lt = p
        v = np.exp(2 * lt) + se ** 2
        return 0.5 * np.sum(np.log(v) + (a - mu) ** 2 / v)
    r = optimize.minimize(nll, [np.median(a), np.log(np.std(a) / 2)], method="Nelder-Mead")
    mu, tau = r.x[0], np.exp(r.x[1])
    # erreur-type de mu (tau fixé) : 1 / sqrt(somme des précisions)
    mu_se = 1 / np.sqrt(np.sum(1 / (tau ** 2 + se ** 2)))
    return mu, tau, mu_se


def posterior(a, se, mu, tau):
    w = tau ** 2 / (tau ** 2 + se ** 2)
    m = mu + w * (a - mu)
    s = np.sqrt(1 / (1 / tau ** 2 + 1 / se ** 2))
    return m, s, w


RNG = np.random.default_rng(5)


def hb_draws(a, se, pa, pse, fix_mu=None, n=200000):
    """Bayes hiérarchique sur grille : alpha_j ~ N(mu, tau^2), a_j | alpha_j ~ N(alpha_j, se_j^2) ;
    priors plats sur (mu, tau) ; renvoie des tirages a posteriori de l'alpha vrai du trader (a, se)."""
    pa, pse = np.asarray(pa, float), np.asarray(pse, float)
    mus = np.array([fix_mu]) if fix_mu is not None else np.linspace(np.median(pa) - 0.15, np.median(pa) + 0.15, 121)
    taus = np.linspace(0.0, 0.40, 161)
    ll = np.empty((len(mus), len(taus)))
    for j, t_ in enumerate(taus):
        V = t_ ** 2 + pse ** 2
        ll[:, j] = -0.5 * (np.log(V).sum() + (((pa[None, :] - mus[:, None]) ** 2) / V[None, :]).sum(axis=1))
    p = np.exp(ll - ll.max()).ravel()
    p /= p.sum()
    idx = RNG.choice(p.size, n, p=p)
    mu_s = mus[idx // len(taus)]
    tau_s = taus[idx % len(taus)]
    prior_prec = 1 / np.maximum(tau_s, 1e-6) ** 2
    prec = prior_prec + 1 / se ** 2
    m = (mu_s * prior_prec + a / se ** 2) / prec
    return RNG.normal(m, 1 / np.sqrt(prec))


def tau_profile(pa, pse):
    """tau ML et borne haute 95 % (vraisemblance profilée, mu optimisé)."""
    taus = np.linspace(0, 0.4, 401)
    prof = []
    for t_ in taus:
        V = t_ ** 2 + pse ** 2
        w = 1 / V
        mu_ = (w * pa).sum() / w.sum()
        prof.append(-0.5 * (np.log(V).sum() + (((pa - mu_) ** 2) * w).sum()))
    prof = np.array(prof)
    k = prof.argmax()
    ok = taus[(prof >= prof.max() - 1.92)]
    return taus[k], ok.max()


# ---------------------------------------------------------------- A. prior in-sample
last = months[-1]
A = hist_alpha(last)
A = A[np.isfinite(A["a"]) & (A["se"] > 0)]
vol = pd.Series({c: R[c].dropna().std() * np.sqrt(12) for c in A.index})
A["vol"] = vol
mu, tau, mu_se = ml_prior(A["a"].values, A["se"].values)
P(f"A. Prior in-sample : {len(A)} PI avec >= {MIN} mois (fin {last}). alpha médian {A['a'].median():+.1%}, "
  f"moyenne {A['a'].mean():+.1%}, écart-type brut {A['a'].std():.1%}, se médiane {A['se'].median():.1%}")
P(f"   ML : mu = {mu:+.2%} (se {mu_se:.2%}), tau = {tau:.2%}  (part de la variance « vraie » = "
  f"{tau**2/(tau**2+np.median(A['se'])**2):.0%} pour une se médiane)")
t_ml, t_up = tau_profile(A["a"].values, A["se"].values)
P(f"   tau (vraisemblance profilée) : ML {t_ml:.1%}, borne haute 95 % {t_up:.1%}")
out_tau = (t_ml, t_up)
P(f"   Part des PI avec t > 2 : {(A['t'] > 2).mean():.1%} ; t > 3 : {(A['t'] > 3).mean():.1%} ; "
  f"attendu sous H0 (unilatéral) : 2.3 % / 0.1 %")
lowv = A[A["vol"] <= 0.33]
mu_l, tau_l, mu_l_se = ml_prior(lowv["a"].values, lowv["se"].values)
P(f"   Sous-univers vol <= 33 % (≈ risk score <= 5) : n={len(lowv)}, mu = {mu_l:+.2%}, tau = {tau_l:.2%}")
out["prior_insample"] = dict(tau_ml=out_tau[0], tau_up95=out_tau[1], n=len(A), mu=mu, mu_se=mu_se, tau=tau, median_alpha=float(A["a"].median()),
                             share_t2=float((A["t"] > 2).mean()), share_t3=float((A["t"] > 3).mean()),
                             lowvol=dict(n=len(lowv), mu=mu_l, tau=tau_l))

# ---------------------------------------------------------------- B & C. hors échantillon
rows = []
for T in [m for m in months if m.month == 12 and m.year >= 2014]:
    i = months.get_loc(T)
    fut = R.iloc[i + 1: i + 25]
    if len(fut) < 24:
        continue
    past = hist_alpha(T)
    if len(past) < 20:
        continue
    for c in past.index:
        y = fut[c]
        if y.notna().sum() < 22:
            continue
        f = capm(y, W.reindex(y.index), RF.reindex(y.index))
        wg = np.prod(1 + W.reindex(y.index).values) - 1
        tg = np.prod(1 + y.fillna(0).values) - 1
        rows.append(dict(T=str(T), cid=c, pa=past.loc[c, "a"], pse=past.loc[c, "se"], pt=past.loc[c, "t"],
                         pn=past.loc[c, "n"], pb=past.loc[c, "b"], fa=f["a"], fse=f["se"], fb=f["b"],
                         beat=tg > wg, rel=tg - wg))
D = pd.DataFrame(rows)
D.to_csv(os.path.join(OUT, "eb_oos_pairs.csv"), index=False)
P(f"\nB/C. Paires (passé >= {MIN} mois -> 24 mois futurs) : {len(D)} sur {D['T'].nunique()} cohortes annuelles "
  f"({', '.join(f'{t}:{n}' for t, n in D.groupby('T').size().items())})")

mu_f = D["fa"].mean()
tau_f2 = D["fa"].var() - (D["fse"] ** 2).mean()
P(f"   alpha futur réalisé : moyenne {mu_f:+.2%}, médiane {D['fa'].median():+.2%}, écart-type {D['fa'].std():.1%}, "
  f"se moyenne {np.sqrt((D['fse']**2).mean()):.1%} -> dispersion vraie tau_oos = {np.sqrt(max(tau_f2,0)):.1%}")
tf_ml, tf_up = tau_profile(D["fa"].values, D["fse"].values)
P(f"   tau_oos (vraisemblance profilée) : ML {tf_ml:.1%}, borne haute 95 % {tf_up:.1%}")
P(f"   part battant MSCI World (cumul 24 mois) : {D['beat'].mean():.1%} ; écart médian {D['rel'].median():+.1%}")

# Fama-MacBeth
fm = []
for T, g in D.groupby("T"):
    if len(g) < 15:
        continue
    X = np.column_stack([np.ones(len(g)), g["pa"].values])
    coef = np.linalg.lstsq(X, g["fa"].values, rcond=None)[0]
    res = g["fa"].values - X @ coef
    fm.append(dict(T=T, a=coef[0], b=coef[1], n=len(g), sd=res.std(ddof=2),
                   rho=stats.spearmanr(g["pa"], g["fa"]).correlation))
FM = pd.DataFrame(fm)
a_m, a_se, _ = nw_mean(FM["a"].values, 1)
b_m, b_se, nT = nw_mean(FM["b"].values, 1)
rho_m, rho_se, _ = nw_mean(FM["rho"].values, 1)
# régression groupée (poolée), erreurs-types groupées par trader
X = np.column_stack([np.ones(len(D)), D["pa"].values])
coef = np.linalg.lstsq(X, D["fa"].values, rcond=None)[0]
u = D["fa"].values - X @ coef
XtXi = np.linalg.inv(X.T @ X)
meat = np.zeros((2, 2))
for c, idx in D.groupby("cid").groups.items():
    xi = X[D.index.get_indexer(idx)]
    ui = u[D.index.get_indexer(idx)]
    s = xi.T @ ui
    meat += np.outer(s, s)
Vp = XtXi @ meat @ XtXi
resid_sd = u.std(ddof=2)
P("\n   Fama-MacBeth par cohorte : " + "; ".join(f"{r.T}: b={r.b:+.2f} rho={r.rho:+.2f} n={r.n}" for r in FM.itertuples()))
P(f"   b moyen = {b_m:+.3f} (se NW {b_se:.3f}, t {b_m/b_se:+.2f}, {nT} cohortes) ; a moyen = {a_m:+.2%} ; "
  f"rho de Spearman moyen {rho_m:+.3f} (t {rho_m/rho_se:+.2f})")
P(f"   Régression poolée : a = {coef[0]:+.2%} (se {np.sqrt(Vp[0,0]):.2%}), b = {coef[1]:+.3f} "
  f"(se groupée {np.sqrt(Vp[1,1]):.3f}) ; écart-type résiduel {resid_sd:.1%}")
# régression sur le t passé (signal de compétence plutôt qu'alpha brut)
Xt = np.column_stack([np.ones(len(D)), D["pt"].values])
ct = np.linalg.lstsq(Xt, D["fa"].values, rcond=None)[0]
P(f"   Sur le t passé : alpha futur = {ct[0]:+.2%} + {ct[1]:+.2%} x t_passé")
# déciles de t passé -> alpha futur
D["dec"] = pd.qcut(D["pt"].rank(method="first"), 10, labels=False) + 1
dt = D.groupby("dec").agg(t_med=("pt", "median"), pa=("pa", "mean"), fa=("fa", "mean"), beat=("beat", "mean"), n=("fa", "size"))
P("   Déciles de t passé -> alpha futur moyen / part battant World :\n" + dt.round(3).to_string())
out["oos"] = dict(tau_ml=tf_ml, tau_up95=tf_up, n_pairs=len(D), cohorts=int(D["T"].nunique()), mu_future=mu_f, tau_future=float(np.sqrt(max(tau_f2, 0))),
                  share_beat_world=float(D["beat"].mean()), fm_b=b_m, fm_b_se=b_se, fm_a=a_m, rho=rho_m, rho_se=rho_se,
                  pooled_a=coef[0], pooled_b=coef[1], pooled_b_se=float(np.sqrt(Vp[1, 1])), resid_sd=resid_sd,
                  by_t_decile=dt.round(4).reset_index().to_dict(orient="records"),
                  fm=FM.round(4).to_dict(orient="records"))

# ---------------------------------------------------------------- D. les 4 traders
P("\nD. Les 4 traders copiés (historique complet jusqu'à " + str(last) + ")")
rng = np.random.default_rng(11)
NS = 200000
# marché : excès annuel MSCI World ~ N(5 %, 16 %) (hypothèse de prime ; sensibilité 3 %/7 %)
tab = []
for name, c in COPIED.items():
    if c not in A.index:
        P(f"  {name} : absent du panel (cid {c})")
        continue
    a, se, b, te, n = (A.loc[c, k] for k in ("a", "se", "b", "te", "n"))
    pred = coef[0] + coef[1] * a                               # C : régression prédictive
    pred_se = np.sqrt(np.array([1, a]) @ Vp @ np.array([1, a]))
    dA = hb_draws(a, se, A["a"].values, A["se"].values)                       # A : prior in-sample (mu, tau intégrés)
    dA0 = hb_draws(a, se, A["a"].values - mu, A["se"].values, fix_mu=0.0)     # A0 : même dispersion (tau), centrée sur 0
    dB = hb_draws(a, se, D["fa"].values, D["fse"].values)                     # B : prior = alphas réalisés OOS
    # C : alpha VRAI futur ~ N(prédiction, se_pred^2 + tau_oos^2) ; le bruit idiosyncratique du trader (TE) est ajouté ensuite
    dC = rng.normal(pred, np.sqrt(pred_se ** 2 + tf_ml ** 2), NS)
    # C0 : même pente de persistance, mais univers recentré sur un alpha futur moyen nul (neutralise le biais du survivant)
    pred0 = coef[1] * (a - D["pa"].mean())
    dC0 = rng.normal(pred0, np.sqrt(pred_se ** 2 + tf_ml ** 2), NS)
    # Cm3 : univers à -3 %/an (ordre de grandeur des études sans survivants, Dorfleitner 2018 / BSW 2010 nets de frais)
    dCm = rng.normal(pred0 - 0.03, np.sqrt(pred_se ** 2 + tf_ml ** 2), NS)
    res = dict(name=name, n=int(n), alpha_hat=a, se=se, t=a / se, beta=b, te=te, pred_C=(pred, pred_se), pred_C0=pred0)
    for key, d in {"A": dA, "A0": dA0, "B": dB, "C": dC, "C0": dC0, "Cm3": dCm}.items():
        res[f"post_{key}"] = (float(d.mean()), float(np.percentile(d, 5)), float(np.percentile(d, 95)))
    # P(battre World sur 2 ans) — relatif cumulé ≈ 2*alpha + (beta-1)*Wex2 + bruit idiosyncratique
    for key, (dd, extra_noise) in {"A": (dA, True), "A0": (dA0, True), "B": (dB, True), "C": (dC, True),
                                        "C0": (dC0, True), "Cm3": (dCm, True)}.items():
        for prem in (0.03, 0.05, 0.07):
            wex = rng.normal(2 * prem, np.sqrt(2) * 0.16, NS)
            eps = rng.normal(0, te * np.sqrt(2), NS) if extra_noise else 0.0
            rel = 2 * dd + (b - 1) * wex + eps
            res[f"P_beat_{key}_prem{int(prem*100)}"] = float((rel > 0).mean())
            if prem == 0.05:
                res[f"P_beat_{key}_prem5_friction"] = float((rel - 2 * 0.005 > 0).mean())  # frictions ≈ 0,5 pt/an (04)
    # empirique : paires OOS dont le t passé est proche (±0,5)
    near = D[(D["pt"] - a / se).abs() <= 0.5]
    res["emp_beat_near_t"] = float(near["beat"].mean()) if len(near) else np.nan
    res["emp_fa_near_t"] = float(near["fa"].mean()) if len(near) else np.nan
    res["emp_n_near_t"] = int(len(near))
    tab.append(res)
    z = 1.645
    P(f"  {name}: n={int(n)} mois, alpha {a:+.1%} (se {se:.1%}, t {a/se:.2f}), beta {b:.2f}, TE {te:.1%}")
    for key, lab in (("A", "EB prior in-sample (survivants), alpha stable"), ("A0", "EB prior centré sur 0, alpha stable"),
                     ("B", "EB prior = alphas OOS, alpha stable"), ("C", "prédiction OOS (persistance mesurée)"),
                     ("C0", "prédiction OOS, univers recentré à 0"), ("Cm3", "prédiction OOS, univers à -3 %/an")):
        m_, lo_, hi_ = res[f"post_{key}"]
        P(f"     {key:3s} {lab:46s}: alpha {m_:+.1%} [IC90 {lo_:+.1%} ; {hi_:+.1%}]  "
          f"P(battre World 2 ans) {res[f'P_beat_{key}_prem5']:.0%} (prime 3/7 % : {res[f'P_beat_{key}_prem3']:.0%}/{res[f'P_beat_{key}_prem7']:.0%} ; "
          f"−0,5 pt/an frictions : {res[f'P_beat_{key}_prem5_friction']:.0%})")
    P(f"     empirique : paires OOS au t passé ±0,5 (n={len(near)}) : alpha futur moyen {res['emp_fa_near_t']:+.1%}, "
      f"battent World sur 24 mois {res['emp_beat_near_t']:.0%}")
out["traders"] = tab
with open(os.path.join(OUT, "eb.json"), "w") as f:
    json.dump(out, f, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer, np.bool_)) else str(o))
print("\n".join(lines))
