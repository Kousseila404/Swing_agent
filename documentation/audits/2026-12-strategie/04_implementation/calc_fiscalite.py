"""Calculs fiscaux et de coûts — agent 04_implementation (2026-12-02).

Entrées (lecture seule, aucune écriture eToro) :
  - positions directes relevées le 2026-12-02 22:16 UTC via get-my-positions-and-orders (recopiées ci-dessous) ;
  - historique des clôtures 2026 : SCRATCH/impl/history_2026.json (execute-read /api/v1/trading/info/trade/history) ;
  - EUR/USD quotidien FRED : SCRATCH/strategie_data/fred_DEXUSEU.csv.
Lancer : nice -n 19 OPENBLAS_NUM_THREADS=1 backend/venv/bin/python <ce fichier>
Règle fiscale (CGI art. 150-0 A et D) : prix d'acquisition converti en EUR au cours du jour d'achat,
prix de cession converti au cours du jour de vente ; gains/pertes de l'année compensés, excédent de
moins-values reportable 10 ans ; PFU 2026 = 12,8 % IR + 18,6 % PS = 31,4 %.
"""
import json
import pandas as pd

SCRATCH = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/"
FX_NOW = 1.08371          # taux EUR/USD renvoyé par get-my-balances le 2026-12-02
PFU = 0.314
CLOSE_COMMISSION_USD = 1.0  # commission eToro actions 1 $ par clôture (France)

fx = pd.read_csv(SCRATCH + "strategie_data/fred_DEXUSEU.csv", parse_dates=["observation_date"])
fx = pd.to_numeric(fx.set_index("observation_date")["DEXUSEU"], errors="coerce").ffill()


def fx_at(t):
    t = pd.Timestamp(t)
    if t.tzinfo is not None:
        t = t.tz_localize(None)
    return fx[: t.normalize()].iloc[-1]


# ---------------------------------------------------------------- 1. latentes
# (symbole, date d'ouverture, investi USD, P&L latent USD) — relevé 2026-12-02 22:16 UTC
POS = [("BNP.PA", "2026-08-19", 300.0, -59.98), ("FMX", "2026-08-19", 280.0, 10.21),
       ("CF", "2026-04-27", 251.39, -0.54), ("EQT", "2026-04-27", 250.0, -32.03),
       ("INCY", "2026-04-27", 250.0, 52.55), ("CNC", "2026-08-19", 220.0, -8.25),
       ("DRH", "2026-08-19", 220.0, 35.16), ("NEM", "2026-06-29", 200.0, 28.23),
       ("HRTG", "2026-08-19", 180.0, -10.32), ("0992.HK", "2026-08-21", 139.91, -50.97),
       ("MU", "2026-08-19", 90.0, -20.78), ("PSX", "2026-09-15", 80.8, -3.71),
       ("PSX", "2026-08-19", 80.0, 0.77), ("NUTX", "2026-08-19", 80.0, -10.91),
       ("PSX", "2026-10-15", 78.48, -11.85), ("PSX", "2026-11-16", 77.04, -5.99),
       ("ERO", "2026-08-19", 60.0, -21.57), ("KMAR.OL", "2026-04-27", 0.0, 1.76)]
lat = pd.DataFrame(POS, columns=["sym", "open", "inv_usd", "pnl_usd"])
lat["cost_eur"] = lat.inv_usd / lat.open.map(fx_at)
lat["val_eur"] = (lat.inv_usd + lat.pnl_usd - CLOSE_COMMISSION_USD) / FX_NOW
# BNP.PA est coté en EUR : coût et valeur exacts en EUR (2,338323 titres, 110,64 -> 94,63 EUR)
b = lat.sym == "BNP.PA"
lat.loc[b, "cost_eur"] = 2.338323 * 110.64
lat.loc[b, "val_eur"] = 2.338323 * 94.63 - CLOSE_COMMISSION_USD / FX_NOW
lat["gain_eur"] = lat.val_eur - lat.cost_eur
agg = lat.groupby("sym", sort=False)[["inv_usd", "pnl_usd", "cost_eur", "val_eur", "gain_eur"]].sum()
agg = agg.sort_values("gain_eur")
print("=== Plus/moins-values latentes en EUR (nettes de la commission de clôture 1 $) ===")
print(agg.round(2).to_string())
G, L = agg.gain_eur[agg.gain_eur > 0].sum(), agg.gain_eur[agg.gain_eur < 0].sum()
print(f"valeur {agg.val_eur.sum():.2f} EUR | coût {agg.cost_eur.sum():.2f} EUR | "
      f"PV latentes {G:.2f} | MV latentes {L:.2f} | net {G + L:.2f} EUR | P&L USD {agg.pnl_usd.sum():.2f}")

# ---------------------------------------------------------------- 2. réalisé 2026
rows = json.loads(json.load(open(SCRATCH + "impl/history_2026.json"))["body"])
h = pd.DataFrame(rows)
h["copy"] = (h.parentPositionId != 0) | (h.socialTradeId != 0)
h["gain_eur"] = ((h.investment + h.netProfit) / pd.to_datetime(h.closeTimestamp, format="ISO8601").map(fx_at)
                 - h.investment / pd.to_datetime(h.openTimestamp, format="ISO8601").map(fx_at))
print("\n=== Réalisé 2026 (clôtures du", h.closeTimestamp.min()[:10], "au", h.closeTimestamp.max()[:10], ") ===")
print(h.groupby("copy").agg(n=("gain_eur", "size"), pnl_usd=("netProfit", "sum"),
                            gain_eur=("gain_eur", "sum")).round(2).to_string())
R = h.gain_eur.sum()
print(f"Résultat net réalisé 2026 (direct + copy) : {R:.2f} EUR")

# ---------------------------------------------------------------- 3. scénarios de bascule
print("\n=== Impôt de la bascule (PFU 31,4 %, hors dividendes, hors copy encore ouvert) ===")
for name, g in [("tout clôturer en 2026", R + G + L),
                ("pertes seules en 2026, gains en 2027", (R + L, G)),
                ("gains seuls en 2026, pertes en 2027", (R + G, L)),
                ("tout clôturer en janvier 2027", (R, G + L))]:
    if isinstance(g, tuple):
        y1, y2 = g
        tax = PFU * max(y1, 0) + PFU * max(y2 + min(y1, 0), 0)
    else:
        tax = PFU * max(g, 0)
    print(f"  {name:40s} impôt ≈ {tax:6.2f} EUR")
n_close = len(lat)
print(f"Commissions de clôture : {n_close} positions x 1 $ = {n_close} $ (≈ {n_close / FX_NOW:.0f} EUR)")

# ---------------------------------------------------------------- 4. capitalisant vs distribuant
print("\n=== Capitalisant vs distribuant (rendement total 7 %/an dont 1,8 % de dividende, PFU 31,4 %) ===")
for years in (2, 5, 10, 20):
    acc = 1.07 ** years
    acc_net = acc - PFU * (acc - 1)
    v, basis = 1.0, 1.0
    for _ in range(years):
        div = v * 0.018
        v = v * (1.07 - 0.018) + div * (1 - PFU)   # dividende net réinvesti
        basis += div * (1 - PFU)
    dist_net = v - PFU * (v - basis)
    print(f"  {years:2d} ans : capitalisant {acc_net:.4f} | distribuant {dist_net:.4f} | écart {100 * (acc_net / dist_net - 1):.2f} %")

# ---------------------------------------------------------------- 5. poche mariage fin 2028
print("\n=== Poche mariage : rendement net 2 ans (déc. 2026 -> déc. 2028), taux constants ===")
ESTR = 0.0244      # €STR au 2026-12-01 (BCE)
cands = {"XEON.DE (€STR - TER 0,10 %)": (ESTR - 0.0010, PFU),
         "Livret A / LDDS (1,7 %, exonéré)": (0.017, 0.0),
         "LEP (2,5 %, sous conditions de revenus)": (0.025, 0.0),
         "Cash USD eToro (3 %, imposé, risque de change)": (0.03, PFU),
         "Solde EUR eToro (0 %)": (0.0, 0.0)}
for k, (r, t) in cands.items():
    gross = (1 + r) ** 2 - 1
    print(f"  {k:48s} brut {100 * gross:5.2f} % | net d'impôt {100 * gross * (1 - t):5.2f} % sur 2 ans")

print("\n=== Retrait partiel fin 2028 d'une ligne actions (impôt = PFU x montant x part de PV) ===")
for gain_share in (0.0, 0.10, 0.20, 0.30):
    for amount in (2000, 3000):
        print(f"  PV latente {int(gain_share * 100):2d} % de la valeur, retrait {amount} EUR -> impôt {PFU * amount * gain_share:6.0f} EUR")
