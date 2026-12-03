"""Moteur de simulation d'épargne programmée en CTO (France) — vectorisé sur les trajectoires.

Conventions :
- pas mensuel ; au début du mois m : (1) liquidation fiscale de l'année écoulée si m % 12 == 0,
  (2) retrait éventuel (vente au prorata, montant net d'impôt), (3) révision de cible /
  rebalancement aux mois de revue, (4) apport, puis (5) rendement du mois (net des frais
  courants TER).
- fiscalité : PMP (prix moyen pondéré) par actif, PFU sur plus-values nettes réalisées par
  année glissante de 12 mois, report des moins-values ; impôt payé « de l'extérieur » et
  retranché de la richesse finale (pas de capitalisation de l'impôt — approximation).
- drawdown : indice de performance TWR mensuel (fins de mois) → sous-estime le drawdown
  quotidien (voir RAPPORT §6).
"""
import numpy as np
import pandas as pd

DATA = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data"
ASSETS = ["EQ", "MON", "OCT", "OMT", "GOLD", "LIVA"]
A = len(ASSETS)
IX = {a: i for i, a in enumerate(ASSETS)}

# Hypothèses de coûts (voir RAPPORT §2)
TER = np.array([0.0020, 0.0010, 0.0020, 0.0020, 0.0015, 0.0])
SPREAD = np.array([0.0010, 0.0005, 0.0010, 0.0010, 0.0015, 0.0])
TAXABLE = np.array([1, 1, 1, 1, 1, 0], dtype=float)
ETORO = TAXABLE.copy()  # tout sauf le livret A est sur eToro
C_FWD = 0.025   # taux monétaire EUR prospectif (Euribor 3 m = 2,63 % en oct. 2026)
LIVA = 0.017    # livret A depuis le 2026-08-01, net (exonéré)
PFU = 0.30   # base pré-enregistrée ; variante 31,4 % (PFU 2026, CSG relevée) via tax_rate
PFU_2026 = 0.314
CONV = 0.006    # conversion EUR<->USD eToro (vérifié par l'agent implémentation, 2026-12-02)


def load_hist(equity="eq_us"):
    df = pd.read_csv(f"{DATA}/alloc_monthly_eur.csv", index_col=0)
    cols = [equity, "cash_eur", "oct", "omt", "gold"]
    df = df[cols].dropna()
    return df


def hist_matrix(df, method="M1", c_fwd=C_FWD, liva=LIVA, eq_premium=None, bond_premium=None):
    """Retourne (Th, A) rendements mensuels simples par actif selon la méthode.

    M1 : excès sur le monétaire EUR historique + taux monétaire prospectif.
    M3/M4 : rendements bruts historiques.
    eq_premium / bond_premium : recentrage (géométrique annuel) des excès (variantes -edm/-bdm).
    """
    eq = df.iloc[:, 0].values
    cash = df["cash_eur"].values
    raw = {"EQ": eq, "MON": cash, "OCT": df["oct"].values, "OMT": df["omt"].values,
           "GOLD": df["gold"].values}
    out = np.zeros((len(df), A))
    if method in ("M3", "M4"):
        for a, v in raw.items():
            out[:, IX[a]] = v
    else:
        cm = (1 + c_fwd) ** (1 / 12) - 1
        for a, v in raw.items():
            le = np.log1p(v) - np.log1p(cash)  # log-excès sur le monétaire EUR
            if a == "EQ" and eq_premium is not None:
                le = le - le.mean() + np.log1p(eq_premium) / 12
            if a in ("OCT", "OMT") and bond_premium is not None:
                le = le - le.mean() + np.log1p(bond_premium[a]) / 12
            out[:, IX[a]] = np.expm1(le + np.log1p(cm))
    out[:, IX["LIVA"]] = (1 + liva) ** (1 / 12) - 1
    out[:, IX["MON"]] -= 0.0  # TER appliqué dans le moteur
    return out


def stationary_bootstrap_idx(Th, N, T, L, seed):
    rng = np.random.default_rng(seed)
    idx = np.empty((N, T), dtype=np.int32)
    idx[:, 0] = rng.integers(Th, size=N)
    for t in range(1, T):
        jump = rng.random(N) < 1.0 / L
        idx[:, t] = np.where(jump, rng.integers(Th, size=N), (idx[:, t - 1] + 1) % Th)
    return idx


def rolling_idx(Th, T):
    starts = np.arange(Th - T + 1)
    return (starts[:, None] + np.arange(T)[None, :]).astype(np.int32)


def _alloc(amount, V, w, mode):
    """Répartit `amount` (N,) entre actifs : vers les poches sous-pondérées (mode 'ann') ou au
    poids cible (mode 'none')."""
    if mode == "none":
        return amount[:, None] * w[None, :]
    tot = V.sum(1) + amount
    deficit = np.maximum(w[None, :] * tot[:, None] - V, 0.0)
    dsum = deficit.sum(1)
    out = np.where((dsum >= amount)[:, None],
                   deficit * (amount / np.where(dsum > 0, dsum, 1.0))[:, None],
                   deficit + (amount - dsum)[:, None] * w[None, :])
    return out


def simulate(Rh, idx, weights, contrib, C0, mode="ann", band=0.05, withdrawal=None,
             checkpoints=(), cost="EUR", tax_rate=PFU, usd_part=None, record=False,
             contrib_w=None, rebal_at=(), ann_from=0):
    """Rh (Th, A) rendements ; idx (N, T) indices de mois ; weights (T, A) cibles par mois ;
    contrib (T,) apports au début de chaque mois (EUR) ; C0 capital initial (EUR, déjà en USD
    sur eToro au départ). withdrawal = (mois, montant net d'impôt).
    cost : 'EUR' (ETF UCITS en EUR : conversion unique du capital initial) ou 'USD'
    (actifs en USD : conversion sur chaque apport et au retrait)."""
    N, T = idx.shape
    spread = SPREAD.copy()
    conv_in = 0.0
    conv_out = 0.0
    if cost == "USD":
        conv_in, conv_out = CONV, CONV
        spread[IX["LIVA"]] = CONV  # transferts livret <-> eToro USD
    V = np.zeros((N, A))
    B = np.zeros((N, A))
    Y = np.zeros(N)       # plus-values nettes réalisées de l'année en cours
    carry = np.zeros(N)   # moins-values reportables (<= 0)
    prepaid = np.zeros(N)
    taxes = np.zeros(N)
    twr = np.ones(N)
    peak = np.ones(N)
    mdd = np.zeros(N)
    wd_net = np.full(N, np.nan)
    wd_eq_loss = np.zeros(N, dtype=bool)
    cps = {}
    w_prev = weights[0]
    if record:  # valeurs avant/après rendement de chaque mois (agrégation de poches)
        rec_b = np.zeros((N, T), dtype=np.float32)
        rec_a = np.zeros((N, T), dtype=np.float32)

    def buy(amounts, conv_cost):
        nonlocal V, B
        eff = amounts * (1 - spread[None, :]) * (1 - conv_cost * ETORO[None, :])
        V += eff
        B += amounts

    def sell(amounts):
        nonlocal V, B, Y
        frac = np.where(V > 0, amounts / np.where(V > 0, V, 1.0), 0.0)
        gain = (amounts * (1 - spread[None, :]) - B * frac) * TAXABLE[None, :]
        B *= (1 - frac)
        V -= amounts
        Y += gain.sum(1)
        return (amounts * (1 - spread[None, :])).sum(1)

    def liquidation_value():
        proceeds = V * (1 - spread[None, :])
        gain = ((proceeds - B) * TAXABLE[None, :]).sum(1)
        tax_final = tax_rate * np.maximum(Y + carry + gain, 0.0) - prepaid
        conv = conv_out * (proceeds * ETORO[None, :]).sum(1)
        return proceeds.sum(1) - conv - tax_final - taxes, tax_final + prepaid + taxes

    def sell_for_net(mk, need):
        """Vend au prorata, sur les actifs du masque, de quoi encaisser `need` net d'impôt."""
        Vm = V * mk[None, :]
        Vt = Vm.sum(1)
        Gt = ((Vm - B * mk[None, :]) * TAXABLE[None, :]).sum(1)
        net_per_s = Vt - (Vm * spread[None, :]).sum(1)
        base = Y + carry
        ok = net_per_s > 1e-9
        s_ = np.where(ok, need / np.where(ok, net_per_s, 1.0), 0.0)
        s_ = np.minimum(s_, 1.0)
        for _ in range(30):  # point fixe sur l'impôt incrémental
            ti = tax_rate * (np.maximum(base + s_ * Gt, 0) - np.maximum(base, 0))
            s_new = np.minimum(np.where(ok, (need + ti) / np.where(ok, net_per_s, 1.0), 0.0), 1.0)
            if np.allclose(s_new, s_, atol=1e-10):
                break
            s_ = s_new
        ti = tax_rate * (np.maximum(base + s_ * Gt, 0) - np.maximum(base, 0))
        gross = sell(Vm * s_[:, None])
        return gross - ti, ti

    # capital initial (déjà en USD) : conversion USD->EUR si ETF EUR ; livret toujours converti
    # usd_part = part de C0 détenue en USD sur eToro (le reste est déjà en EUR)
    fu = 1.0 if usd_part is None else (usd_part / C0 if C0 > 0 else 0.0)
    init_conv = CONV * (fu if cost == "EUR" else 1 - fu)
    a0 = C0 * weights[0]
    eff0 = a0 * (1 - SPREAD) * np.where(ETORO > 0, 1 - init_conv, 1 - CONV * fu)
    V += eff0[None, :]
    B += a0[None, :]

    for m in range(T):
        if m > 0 and m % 12 == 0:
            tot = Y + carry
            tax = tax_rate * np.maximum(tot, 0.0)
            taxes += tax - prepaid
            prepaid[:] = 0.0
            carry = np.minimum(tot, 0.0)
            Y[:] = 0.0
        if withdrawal is not None and m == withdrawal[0]:
            W = np.full(N, float(withdrawal[1]))
            safe_first = len(withdrawal) > 2 and withdrawal[2] == "safe_first"
            eq_under = V[:, IX["EQ"]] < B[:, IX["EQ"]]
            v_eq_before = V[:, IX["EQ"]].copy()
            if safe_first:
                masks = [np.eye(A)[IX["MON"]], 1 - np.eye(A)[IX["MON"]]]
            else:
                masks = [np.ones(A)]
            wd_net = np.zeros(N)
            for mk in masks:
                need = np.maximum(W - wd_net, 0.0)
                need = np.where(need > 0.01, need, 0.0)  # résidu numérique du point fixe
                net, tax_incr = sell_for_net(mk, need)
                wd_net += net
                prepaid += tax_incr
            eq_sold = V[:, IX["EQ"]] < v_eq_before - 0.5  # au moins 0,50 € d'actions vendues
            wd_eq_loss = eq_under & eq_sold
        w = weights[m]
        if (m > 0 and m % 12 == 0) or m in rebal_at:
            changed = (not np.allclose(w, w_prev)) or m in rebal_at
            if (mode == "ann" and m >= ann_from) or changed:
                Vt = V.sum(1)
                dev = np.abs(V / np.maximum(Vt, 1e-9)[:, None] - w[None, :]).max(1)
                do = (dev > band) | changed
                if do.any():
                    target = w[None, :] * Vt[:, None]
                    over = np.where(do[:, None], np.maximum(V - target, 0.0), 0.0)
                    cash = sell(over)
                    under = np.where(do[:, None], np.maximum(target - V, 0.0), 0.0)
                    us = under.sum(1)
                    alloc = under * np.where(us > 0, cash / np.where(us > 0, us, 1.0), 0.0)[:, None]
                    buy(alloc, 0.0)
            w_prev = w
        c = contrib[m]
        if c > 0:
            if contrib_w is not None and m < contrib_w[1]:
                buy(np.full(N, c)[:, None] * contrib_w[0][None, :], conv_in)
            else:
                buy(_alloc(np.full(N, c), V, w, mode), conv_in)
        Vb = V.sum(1)
        V *= (1 + Rh[idx[:, m]]) * (1 - TER / 12)[None, :]
        Va = V.sum(1)
        if record:
            rec_b[:, m] = Vb
            rec_a[:, m] = Va
        twr *= np.where(Vb > 0, Va / np.where(Vb > 0, Vb, 1.0), 1.0)
        peak = np.maximum(peak, twr)
        mdd = np.minimum(mdd, twr / peak - 1)
        if (m + 1) in checkpoints:
            cps[m + 1] = liquidation_value()[0]
            cps[f"mdd{m + 1}"] = mdd.copy()
    final, tax_total = liquidation_value()
    invested = C0 + contrib.sum()
    return {"final": final, "invested": invested, "taxes": tax_total, "mdd": mdd,
            "wd_net": wd_net, "wd_eq_loss": wd_eq_loss, "cps": cps,
            "rec": (rec_b, rec_a) if record else None}


def irr_annual(C0, contrib, final, withdrawal=None):
    """TRI annualisé (vectorisé, Newton) des flux de l'investisseur."""
    T = len(contrib)
    flows = np.zeros(T + 1)
    flows[0] = -(C0 + contrib[0])
    flows[1:T] -= contrib[1:]
    N = len(final)
    F = np.tile(flows, (N, 1))
    if withdrawal is not None:
        F[:, withdrawal[0]] += withdrawal[1]
    F[:, T] += final
    r = np.full(N, 0.003)
    t = np.arange(T + 1)
    for _ in range(50):
        d = (1 + r)[:, None] ** (-t[None, :])
        f = (F * d).sum(1)
        fp = (-t[None, :] * F * d / (1 + r)[:, None]).sum(1)
        r = np.clip(r - f / np.where(fp != 0, fp, 1e-12), -0.2, 0.2)
    return (1 + r) ** 12 - 1


def summarize(res, C0, contrib, withdrawal=None):
    fin = res["final"]
    ratio = fin / res["invested"] - 1
    q = np.sort(ratio)
    k = max(1, int(0.05 * len(q)))
    irr = irr_annual(C0, contrib, fin, withdrawal)
    mdd = res["mdd"]
    return {
        "P_perte": float((ratio < 0).mean()),
        "median_%": float(np.median(ratio) * 100),
        "p5_%": float(q[k - 1] * 100),
        "CVaR5_%": float(q[:k].mean() * 100),
        "TRI_med_%": float(np.median(irr) * 100),
        "TRI_p5_%": float(np.percentile(irr, 5) * 100),
        "MDD_med_%": float(np.median(mdd) * 100),
        "MDD_p5_%": float(np.percentile(mdd, 5) * 100),
        "P_MDD<-25": float((mdd <= -0.25).mean()),
        "P_MDD<-20": float((mdd <= -0.20).mean()),  # proxy d'un -25 % quotidien (cf. daily_vs_monthly_dd.py)
        "impots_med_€": float(np.median(res["taxes"])),
        "final_med_€": float(np.median(fin)),
    }


def const_weights(T, e, defensive, gold=0.0):
    """defensive : 'MON','OCT','OMT','LIVA' ou 'MIX' (50 MON / 50 OMT)."""
    w = np.zeros(A)
    w[IX["EQ"]] = e
    w[IX["GOLD"]] = gold
    rest = 1 - e - gold
    if defensive == "MIX":
        w[IX["MON"]] += rest / 2
        w[IX["OMT"]] += rest / 2
    else:
        w[IX[defensive]] += rest
    return np.tile(w, (T, 1))


def mdd_combined(recs, upto):
    """Drawdown TWR (fins de mois) d'un ensemble de poches sur les `upto` premiers mois."""
    vb = sum(r[0][:, :upto].astype(np.float64) for r in recs)
    va = sum(r[1][:, :upto].astype(np.float64) for r in recs)
    f = np.where(vb > 0, va / np.where(vb > 0, vb, 1.0), 1.0)
    twr = np.cumprod(f, axis=1)
    peak = np.maximum.accumulate(np.maximum(twr, 1.0), axis=1)
    return (twr / peak - 1).min(1)
