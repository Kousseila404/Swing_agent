"""Simulateur mensuel en EUR, net de coûts, de conversion et d'impôt (PFU, compte-titres).

Conventions (fixées avant les tests) :
  - décision à la clôture du dernier jour du mois t, exécution au même niveau, appliquée au mois t+1
    (pas de look-ahead : le poids du mois t+1 n'utilise que des données <= fin du mois t) ;
  - coût de transaction : 0,15 % par côté (spread + commission eToro sur petits tickets) ;
  - conversion EUR<->USD : 0,50 % du montant net converti (dépôt, retrait, bascule USD<->EUR) ;
  - impôt : PFU 31,4 % (2026) sur les plus-values nettes réalisées de l'année civile (PMP, gains calculés
    en EUR, moins-values reportées sans limite — la loi limite à 10 ans), payé le 31/12 en vendant au prorata ;
    supports capitalisants (CSPX/VWCE/XEON) : pas d'impôt annuel sur les revenus, seulement la retenue à la
    source au niveau du fonds (15 % des dividendes US) et le TER ;
  - conversion facturée selon la devise de COTATION (CSPX en USD : oui ; ligne cotée en EUR : non) ;
  - liquidation finale : vente totale, impôt sur les plus-values latentes, conversion USD->EUR.
"""
import numpy as np
import pandas as pd

TC = 0.0015
FXC = 0.005
TAX_CG = 0.314  # PFU 2026 (12,8 % IR + 18,6 % PS), info vérifiée par l'agent implémentation

# Supports réellement disponibles (agent implémentation) : CSPX (S&P 500 USD, capitalisant), VWCE (monde EUR,
# capitalisant), XEON (monétaire EUR, capitalisant). Tous les supports sont modélisés CAPITALISANTS : aucun
# impôt annuel en France, seule la retenue à la source au niveau du fonds (15 % sur dividendes US) réduit la
# performance ; l'impôt (PFU) n'est dû qu'à la vente, sur la plus-value.
# actif -> (col rendement, col revenu, exposition devise, devise de cotation, retenue fonds sur revenu, TER/an)
ASSETS = {
    "us": ("us", "us_inc", "USD", "USD", 0.15, 0.0007),      # CSPX
    "us_eurlisted": ("us", "us_inc", "USD", "EUR", 0.15, 0.0007),  # même exposition, ligne cotée en EUR (SXR8)
    "mom": ("mom", "us_inc", "USD", "USD", 0.15, 0.0030),
    "intl": ("intl", "intl_inc", "USD", "USD", 0.10, 0.0020),
    "tb": ("rf", None, "USD", "USD", 0.0, 0.0007),           # T-bills USD capitalisant (type IB01)
    "ust": ("ust", "ust_inc", "USD", "USD", 0.0, 0.0007),
    "eurc": ("eurc", None, "EUR", "EUR", 0.0, 0.0010),       # XEON
    "bund": ("bund", "bund_inc", "EUR", "EUR", 0.0, 0.0009),
}


def asset_arrays(p, names):
    """Rendement EUR total et revenu EUR (fraction de la valeur de début de mois) par actif."""
    R, I = {}, {}
    for a in names:
        col, inc, cur, _l, _w, ter = ASSETS[a]
        r = p[col].values.astype(float)
        i = (p[inc].values.astype(float) if inc else r.copy())
        if cur == "USD":
            fx = p["fx"].values.astype(float)
            R[a] = (1 + r) * (1 + fx) - 1
            I[a] = i * (1 + fx)
        else:
            R[a] = r
            I[a] = i
        R[a] = R[a] - ter / 12
    return R, I


def simulate(p, names, weight_fn, init=1.0, contrib=0.0, band=0.0, rebal_months=None, liquidate=True,
             tc=TC, fxc=FXC, tax=True):
    """p : panel mensuel (index fin de mois). Le mois 0 est la date d'investissement initial
    (aucun rendement appliqué) ; les rendements des mois 1..n-1 sont appliqués.
    weight_fn(t, state) -> dict de poids cibles décidés à la fin du mois t (somme = 1).
    state : dict avec 'V' (valeur nette), 'hwm', 't', 'vals'.
    rebal_months : si fourni (ensemble de numéros de mois), on ne trade qu'à ces mois (sauf apports)."""
    n = len(p)
    R, I = asset_arrays(p, names)
    cur = {a: ASSETS[a][3] for a in names}   # devise de cotation -> frais de conversion
    tinc = {a: ASSETS[a][4] for a in names}  # retenue à la source au niveau du fonds
    vals = {a: 0.0 for a in names}
    basis = {a: 0.0 for a in names}
    year_gain = 0.0
    carry = 0.0
    taxes_paid = 0.0
    costs_paid = 0.0
    n_trades = 0
    sold_gain_events = 0
    V_series = np.empty(n)
    twr = np.full(n, np.nan)
    twr_mtm = np.full(n, np.nan)
    L_series = np.empty(n)
    hwm = init
    months = p.index.month.values
    years = p.index.year.values
    state = {"V": init, "hwm": hwm, "t": 0, "vals": vals}
    weights_hist = []

    def trade_to(target, cash_in):
        """Ramène le portefeuille aux poids cibles ; cash_in = EUR frais à investir (apport)."""
        nonlocal year_gain, costs_paid, n_trades, sold_gain_events
        V = sum(vals.values()) + cash_in
        tgt = {a: V * target.get(a, 0.0) for a in names}
        sells = {a: max(0.0, vals[a] - tgt[a]) for a in names}
        buys = {a: max(0.0, tgt[a] - vals[a]) for a in names}
        traded = sum(sells.values()) + sum(buys.values())
        if traded < 1e-12:
            return
        # réalisations
        for a in names:
            s = sells[a]
            if s > 1e-12 and vals[a] > 0:
                frac = s / vals[a]
                g = s - basis[a] * frac
                year_gain += g
                if g > 0:
                    sold_gain_events += 1
                basis[a] -= basis[a] * frac
                vals[a] -= s
        # conversion nette EUR->USD ou USD->EUR (l'apport arrive en EUR)
        usd_net = sum(buys[a] - sells[a] for a in names if cur[a] == "USD")
        cost = tc * traded + fxc * abs(usd_net)
        costs_paid += cost
        n_trades += 1
        # les coûts réduisent les achats au prorata
        tot_buy = sum(buys.values())
        scale = max(0.0, (tot_buy - cost) / tot_buy) if tot_buy > 0 else 1.0
        if tot_buy <= 0:  # pure vente : coût prélevé au prorata
            Vn = sum(vals.values())
            for a in names:
                if Vn > 0:
                    vals[a] -= cost * vals[a] / Vn
        for a in names:
            b = buys[a] * scale
            vals[a] += b
            basis[a] += b

    def liq_value():
        """Valeur si tout était vendu maintenant : impôt latent (PFU) + frais de vente + conversion USD->EUR."""
        V = sum(vals.values())
        g = sum(vals[a] - basis[a] for a in names) + year_gain - carry
        lt = TAX_CG * max(0.0, g) if tax else 0.0
        usd = sum(vals[a] for a in names if cur[a] == "USD")
        return V - lt - tc * V - fxc * usd

    def weights_now():
        V = sum(vals.values())
        return {a: (vals[a] / V if V > 0 else 0.0) for a in names}

    # investissement initial
    w0 = weight_fn(0, state)
    trade_to(w0, init)
    V_series[0] = sum(vals.values())
    L_series[0] = liq_value()
    hwm = V_series[0]
    weights_hist.append(w0)
    for t in range(1, n):
        Vprev = sum(vals.values())
        Lprev = L_series[t - 1]
        for a in names:
            v0 = vals[a]
            if v0 == 0:
                continue
            inc = v0 * I[a][t]
            v1 = v0 * (1 + R[a][t])
            tx = tinc[a] * inc if (tax and inc > 0) else 0.0
            taxes_paid += tx
            vals[a] = v1 - tx
            # fonds capitalisant : le revenu reste dans le prix, pas d'événement fiscal, PRU inchangé
        Vpost = sum(vals.values())
        # impôt annuel sur plus-values réalisées
        if tax and (months[t] == 12 or t == n - 1 and not liquidate):
            net = year_gain - carry
            if net > 0:
                tx = TAX_CG * net
                carry = 0.0
                taxes_paid += tx
                Vn = sum(vals.values())
                for a in names:
                    if Vn > 0:
                        frac = tx / Vn
                        basis[a] -= basis[a] * frac
                        vals[a] -= vals[a] * frac
            else:
                carry = -net
            year_gain = 0.0
        if t == n - 1:
            V_last = sum(vals.values())
            twr_mtm[t] = V_last / Vprev - 1 if Vprev > 0 else np.nan
            L_series[t] = liq_value()
            twr[t] = L_series[t] / Lprev - 1 if Lprev > 0 else np.nan
            break
        V = sum(vals.values())
        hwm = max(hwm + contrib, V + contrib)
        state.update(V=V + contrib, hwm=hwm, t=t)
        target = weight_fn(t, state)
        weights_hist.append(target)
        cw = weights_now()
        dev = max(abs(cw.get(a, 0) - target.get(a, 0)) for a in names)
        allowed = rebal_months is None or months[t] in rebal_months
        if contrib > 0:
            if (allowed and dev > band):
                trade_to(target, contrib)
            else:  # apport investi aux poids cibles sans toucher au reste
                Vtmp = sum(vals.values())
                pseudo = {a: (vals[a] + contrib * target.get(a, 0)) for a in names}
                ps = sum(pseudo.values())
                trade_to({a: pseudo[a] / ps for a in names}, contrib)
        elif allowed and dev > band:
            trade_to(target, 0.0)
        V_series[t] = sum(vals.values())
        # rendement pondéré dans le temps, NET d'impôt réalisé et de coûts du mois, hors apport
        twr_mtm[t] = (V_series[t] - contrib) / Vprev - 1 if Vprev > 0 else np.nan
        L_series[t] = liq_value()
        twr[t] = (L_series[t] - contrib) / Lprev - 1 if Lprev > 0 else np.nan
    V_series[n - 1] = sum(vals.values())
    final_gross = V_series[n - 1]
    final_net = final_gross
    if liquidate:
        tot_gain = sum(vals[a] - basis[a] for a in names) + year_gain - carry
        liq_tax = TAX_CG * max(0.0, tot_gain) if tax else 0.0
        usd_val = sum(vals[a] for a in names if cur[a] == "USD")
        liq_cost = tc * final_gross + fxc * usd_val
        final_net = final_gross - liq_tax - liq_cost
        taxes_paid += liq_tax
        costs_paid += liq_cost
    return {
        "V": pd.Series(V_series, index=p.index),
        # twr = rendement mensuel de la VALEUR LIQUIDATIVE APRÈS IMPÔT LATENT (mesure principale : ce que
        # l'investisseur toucherait s'il vendait) ; twr_mtm = valeur de marché brute de l'impôt latent
        "twr": pd.Series(twr, index=p.index),
        "twr_mtm": pd.Series(twr_mtm, index=p.index),
        "L": pd.Series(L_series, index=p.index),
        "final_net": final_net,
        "final_gross": final_gross,
        "taxes": taxes_paid,
        "costs": costs_paid,
        "n_trades": n_trades,
        "gain_sales": sold_gain_events,
        "weights": pd.DataFrame(weights_hist, index=p.index[:len(weights_hist)]).fillna(0.0),
    }


# ---------------------------------------------------------------- métriques
def max_dd(r):
    w = (1 + r.fillna(0)).cumprod()
    return float((w / w.cummax() - 1).min())


def stats(res, invested=1.0):
    r = res["twr"].dropna()
    yrs = len(r) / 12
    rm = res["twr_mtm"].dropna()
    cagr_gross = (1 + rm).prod() ** (1 / yrs) - 1
    cagr_net = (res["final_net"] / invested) ** (1 / yrs) - 1 if res["final_net"] > 0 else -1
    q = r.quantile(0.05)
    roll12 = (1 + r).rolling(12).apply(np.prod, raw=True) - 1
    return {
        "CAGR_liq": cagr_net,            # après liquidation finale (impôt + conversion)
        "CAGR_mtm": cagr_gross,          # valeur de marché, impôt latent non déduit
        "maxDD_mtm": max_dd(rm),
        "vol": r.std() * np.sqrt(12),  # vol / DD / CVaR sur la valeur liquidative après impôt latent
        "maxDD": max_dd(r),
        "CVaR5_m": r[r <= q].mean(),
        "worst12m": roll12.min(),
        "trades_an": res["n_trades"] / yrs,
        "tax_pct_an": res["taxes"] / yrs,  # en unités du capital initial (indicatif)
    }


def block_bootstrap_p(diff, block=12, reps=5000, seed=0):
    """p unilatéral H0 : moyenne(diff) <= 0, bootstrap par blocs circulaires."""
    d = np.asarray(diff, dtype=float)
    d = d[~np.isnan(d)]
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    dc = d - d.mean()
    ext = np.concatenate([dc, dc[:block]])
    means = np.empty(reps)
    for k in range(reps):
        starts = rng.integers(0, n, nb)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        means[k] = ext[idx].mean()
    return float((means >= d.mean()).mean()), float(d.mean() * 12)


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, pv) in enumerate(items):
        adj = min(1.0, (m - i) * pv)
        running = max(running, adj)
        out[k] = running
    return out
