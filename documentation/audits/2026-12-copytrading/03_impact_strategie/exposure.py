"""Exposition réelle du compte total (copies + VWCE + cash) au 2026-12-04.
Valeur d'une position = invested + pnl (USD ; réconcilié à ±0,5 % avec le résumé eToro, cf. reconcile.py).
AUDUSD : exposition = notionnel (units × cours), pas la marge."""
import json, collections, sys
sys.path.insert(0, ".")
from instruments import INSTR, FX_TO_USD
D = "../data/"
mir = json.load(open(D + "mirror_positions_2026-12-04.json"))
acc = json.load(open(D + "account_and_traders_2026-12-04.json"))
tr = {c["mirrorId"]: c for c in acc["copiedTraders"]}
EURUSD = 1.07998
VWCE = 3033.85; CASH_USD = 1086.42; EUR_ACC = 1360 * EURUSD
COPY_CASH = sum(c["availableCash"] for c in acc["copiedTraders"])

# Poids approximatifs MSCI ACWI / FTSE All-World (ordre de grandeur fin 2025, ±1 pt) — référence
BENCH_SECT = {"Technologie": 26.5, "Finance": 17.0, "Industrie": 10.8, "Conso. discrétionnaire": 10.2,
              "Santé": 8.8, "Communication": 8.6, "Conso. de base": 5.3, "Énergie": 3.6, "Matériaux": 3.5,
              "Services aux collectivités": 2.6, "Immobilier": 1.9}
BENCH_CTRY = {"États-Unis": 63.5, "Japon": 4.9, "Royaume-Uni": 3.2, "Chine": 3.0, "Canada": 2.8, "France": 2.4,
              "Taïwan": 2.2, "Allemagne": 2.1, "Suisse": 2.1, "Inde": 1.7, "Australie": 1.6, "Corée": 1.2,
              "Pays-Bas": 1.1, "Italie": 0.7, "Norvège": 0.15, "Brésil": 0.5, "Israël": 0.2}
# Poids approximatifs dans FTSE All-World fin 2025 (%), pour le chevauchement — ordre de grandeur
BENCH_W = {"NVDA": 4.8, "MSFT": 3.9, "AMZN": 2.5, "GOOG": 2.6, "META": 1.7, "TSM": 1.1, "BRK.B": 0.8,
           "V": 0.6, "MA": 0.45, "COST": 0.4, "NFLX": 0.4, "ASML": 0.3, "0700.HK": 0.5, "9988.HK": 0.3, "BABA": 0.0,
           "MU": 0.2, "ADBE": 0.15, "PEP": 0.18, "AXP": 0.18, "UBER": 0.15, "BKNG": 0.15, "ACN": 0.15, "CI": 0.07,
           "CEG": 0.08, "MC.PA": 0.2, "RMS.PA": 0.1, "RR.L": 0.1, "SKHY": 0.15, "1810.HK": 0.12, "01211.HK": 0.06,
           "MSTR": 0.05, "RACE": 0.06, "RHM.DE": 0.06, "KOG.OL": 0.02, "O": 0.05, "TLN": 0.02, "RKLB": 0.02,
           "APTV": 0.01, "MONC.MI": 0.01, "EPAM": 0.01, "GFC.PA": 0.006, "TEP.PA": 0.004, "9503.T": 0.01,
           "0390.HK": 0.005, "1585.HK": 0.003, "SUZ": 0.01}

pos = []  # (trader, sym, value_usd, exposure_usd)
for m in mir:
    u = tr[m["mirrorId"]]["username"]
    for p in m["positions"]:
        s = p["market"]["symbol"]; v = p["invested"] + p["pnl"]
        e = p["units"] * INSTR[s][6] * FX_TO_USD[INSTR[s][4]] if INSTR[s][1] == "FX" else v
        pos.append((u, s, v, e, p["invested"]))

copy_val = sum(c["value"] for c in acc["copiedTraders"])
tot = copy_val + VWCE + CASH_USD
print(f"Copies {copy_val:.2f} (positions {sum(x[2] for x in pos):.2f} + cash copies {COPY_CASH:.2f}) ; VWCE {VWCE} ; cash USD {CASH_USD} ; total Trading {tot:.2f} ; + EUR {EUR_ACC:.2f} -> {tot+EUR_ACC:.2f}")

def agg(key):
    d = collections.defaultdict(float)
    for x in pos: d[key(x)] += x[3]
    return d

cls = agg(lambda x: INSTR[x[1]][1])
print("\n== Classes dans les copies (USD, % des copies) ==")
for k, v in sorted(cls.items(), key=lambda t: -t[1]): print(f"{k:8s} {v:8.2f} {100*v/copy_val:5.1f} %")
print(f"cash copies {COPY_CASH:.2f} {100*COPY_CASH/copy_val:.1f} %")

# Part d'actions du compte total
eq_cop = cls["EQ"] + cls["ETF_EQ"]; cr = cls["CRYPTO"]; mm = cls["MM"] + COPY_CASH; fx = cls["FX"]
print("\n== Part risquée du compte (USD) ==")
for lab, eur_in_vwce in (("1 360 € en VWCE", True), ("1 360 € en XEON", False)):
    T = tot + EUR_ACC
    eq = eq_cop + VWCE + (EUR_ACC if eur_in_vwce else 0)
    print(f"{lab}: total {T:.0f} ; actions {eq:.0f} = {100*eq/T:.1f} % ; crypto {cr:.0f} = {100*cr/T:.1f} % ; "
          f"actions+crypto {100*(eq+cr)/T:.1f} % ; défensif {T-eq-cr:.0f} = {100*(T-eq-cr)/T:.1f} % ; dont copies dans actions {100*eq_cop/eq:.0f} %")
    # sans copies (réallocation ADR-024 80/20 du total)
print(f"Trading seul (hors EUR) : actions {100*(eq_cop+VWCE)/tot:.1f} % ; crypto {100*cr/tot:.1f} %")

# Par titre
by = collections.defaultdict(float); nb = collections.Counter(); tr_of = collections.defaultdict(set)
for x in pos: by[x[1]] += x[3]; nb[x[1]] += 1; tr_of[x[1]].add(x[0])
print("\n== Top 15 titres (exposition, % des copies, % compte Trading) ==")
for s, v in sorted(by.items(), key=lambda t: -t[1])[:15]:
    print(f"{s:9s} {v:7.2f} {100*v/copy_val:5.1f} % {100*v/tot:5.1f} % n={nb[s]:3d} {INSTR[s][2]} / {INSTR[s][3]} / {','.join(sorted(tr_of[s]))}")
top10 = sum(sorted(by.values(), reverse=True)[:10])
print(f"Top 10 = {top10:.0f} $ = {100*top10/copy_val:.1f} % des copies ; {100*top10/tot:.1f} % du compte Trading ; {len(by)} instruments")
# HHI / nombre effectif
w = [v / sum(by.values()) for v in by.values()]
print(f"Nombre effectif de lignes (1/HHI) dans les copies : {1/sum(x*x for x in w):.1f}")

# Secteur (actions + ETF actions uniquement) vs benchmark
print("\n== Secteurs (poche actions des copies) vs ACWI approx ==")
def sect_root(s):
    sec = INSTR[s][2]
    return sec.split(" (")[0]
eqpos = [x for x in pos if INSTR[x[1]][1] in ("EQ", "ETF_EQ")]
E = sum(x[3] for x in eqpos)
sd = collections.defaultdict(float)
for x in eqpos: sd[sect_root(x[1])] += x[3]
for k in sorted(set(sd) | set(BENCH_SECT), key=lambda k: -sd.get(k, 0)):
    print(f"{k:28s} copies {100*sd.get(k,0)/E:5.1f} %  ACWI ≈ {BENCH_SECT.get(k,0):5.1f} %  écart {100*sd.get(k,0)/E-BENCH_SECT.get(k,0):+6.1f}")
sub = collections.defaultdict(float)
for x in eqpos: sub[INSTR[x[1]][2]] += x[3]
print("-- sous-thèmes --")
for k, v in sorted(sub.items(), key=lambda t: -t[1]): print(f"  {k:34s} {100*v/E:5.1f} %")

print("\n== Pays (poche actions des copies) vs ACWI approx ==")
cd = collections.defaultdict(float)
for x in eqpos: cd[INSTR[x[1]][3]] += x[3]
for k, v in sorted(cd.items(), key=lambda t: -t[1]):
    print(f"{k:16s} {100*v/E:5.1f} %  ACWI ≈ {BENCH_CTRY.get(k,0):5.1f} %")

print("\n== Devise de cotation (toutes positions copies, hors cash) ==")
cu = collections.defaultdict(float)
for x in pos: cu[INSTR[x[1]][4]] += x[3]
for k, v in sorted(cu.items(), key=lambda t: -t[1]): print(f"{k:5s} {100*v/sum(cu.values()):5.1f} %")

# Chevauchement avec VWCE
inf = sum(x[3] for x in eqpos if INSTR[x[1]][5]); 
print(f"\n== Chevauchement : {100*inf/E:.1f} % de la poche actions des copies est dans le FTSE All-World (estimation)")
ov = 0
for s, v in by.items():
    if INSTR[s][1] in ("EQ", "ETF_EQ"):
        ov += min(100 * v / E, BENCH_W.get(s, 0))
print(f"Recouvrement de poids (Σ min) poche actions copies vs FTSE AW ≈ {ov:.1f} % -> active share ≈ {100-ov:.0f} %")
# total account active share (equity sleeve) : VWCE + copies
for eurv in (True, False):
    Eq = E + VWCE + (EUR_ACC if eurv else 0)
    ovt = 0
    wv = (VWCE + (EUR_ACC if eurv else 0)) / Eq
    for s in set(BENCH_W) | set(by):
        wp = wv * BENCH_W.get(s, 0) + (100 * by.get(s, 0) / Eq if INSTR.get(s, ("",""))[1] in ("EQ", "ETF_EQ") else 0)
        ovt += min(wp, BENCH_W.get(s, 0))
    # names not in BENCH_W of VWCE part fully overlap
    ovt += wv * (100 - sum(BENCH_W.values()))
    print(f"Poche actions TOTALE (copies + VWCE{' + 1 360 €' if eurv else ''}) : part VWCE {100*wv:.0f} % ; recouvrement ≈ {ovt:.0f} % ; active share ≈ {100-ovt:.0f} %")

# Par trader
print("\n== Par copie ==")
for m in mir:
    u = tr[m["mirrorId"]]["username"]; px = [x for x in pos if x[0] == u]
    V = sum(x[2] for x in px) + tr[m["mirrorId"]]["availableCash"]
    c2 = collections.defaultdict(float)
    for x in px: c2[INSTR[x[1]][1]] += x[3]
    b2 = collections.defaultdict(float)
    for x in px: b2[x[1]] += x[3]
    top = sorted(b2.items(), key=lambda t: -t[1])[:5]
    sec2 = collections.defaultdict(float)
    for x in px:
        if INSTR[x[1]][1] in ("EQ","ETF_EQ"): sec2[INSTR[x[1]][2]] += x[3]
    print(f"{u}: valeur {V:.0f} ; positions {len(px)} ; instruments {len(b2)} ; taille médiane position {sorted(x[2] for x in px)[len(px)//2]:.2f} $ ; "
          f"classes {{{', '.join(f'{k}:{100*v/V:.0f}%' for k,v in c2.items())}}} ; top5 {[(s, round(100*v/V,1)) for s,v in top]} ; "
          f"top secteurs {[(k, round(100*v/V)) for k,v in sorted(sec2.items(), key=lambda t:-t[1])[:3]]}")
# distribution tailles
vals = sorted(x[2] for x in pos)
import statistics
print(f"\nTailles de position : médiane {statistics.median(vals):.2f} $ ; <1 $ : {sum(v<1 for v in vals)} ; <5 $ : {sum(v<5 for v in vals)} ; <10 $ : {sum(v<10 for v in vals)} ; max {vals[-1]:.2f}")
json.dump({"by_symbol": by, "copy_val": copy_val, "tot": tot}, open("/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/copy03/exposure.json", "w"))
