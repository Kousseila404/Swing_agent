"""Années nécessaires pour t>2 / t>3, et alpha « de chance » attendu chez les meilleurs d'un univers sans compétence.

Usage : python -I luck_simulation.py   (numpy requis). Seed fixe -> résultats reproductibles.
"""
import numpy as np

print("== années pour t=2 / t=3 : T = (t * TE / alpha)^2 ==")
for a in [0.02, 0.03, 0.05, 0.10]:
    for te in [0.10, 0.15, 0.20]:
        print(f"alpha {a:.0%} TE {te:.0%} IR {a/te:.2f}  t2: {(2*te/a)**2:6.1f} ans   t3: {(3*te/a)**2:6.1f} ans")

print("== t attendu après T années si alpha vrai 5 %, TE 17 % ==")
for T in [2, 5, 6.5, 10]:
    print(T, round(0.05 / 0.17 * np.sqrt(T), 2))

rng = np.random.default_rng(0)
print("== chance pure : N traders alpha=0, 77 mois, vol résiduelle 17 %/an ; top-4 par alpha ==")
for N in [100, 595, 3000]:
    tops_t, tops_a = [], []
    for _ in range(2000):
        e = rng.normal(0, 0.17 / np.sqrt(12), (N, 77))
        a = e.mean(1) * 12
        t = e.mean(1) / (e.std(1, ddof=1) / np.sqrt(77))
        o = np.argsort(-a)[:4]
        tops_t.append(np.sort(t[o])[::-1])
        tops_a.append(np.sort(a[o])[::-1])
    print(N, "top4 alpha (%/an)", np.round(np.mean(tops_a, 0) * 100, 1),
          "t", np.round(np.mean(tops_t, 0), 2),
          "P(max t>=2.4)", round(float(np.mean([x[0] >= 2.4 for x in tops_t])), 3))

print("== rétrécissement bayésien, a priori alpha ~ N(0, tau) ==")
obs = {"leandrool": (8.6, 80, 13.0), "FundManagerZech": (13.4, 127, 17.4),
       "robchamow": (8.2, 77, 14.4), "petelu": (17.0, 77, 21.6)}  # (alpha %/an, n mois, vol résid %/an) vs URTH
for tau in [2, 3, 5]:
    print("tau", tau, {u: round(a * tau**2 / (tau**2 + (rv / np.sqrt(n / 12))**2), 1) for u, (a, n, rv) in obs.items()})
