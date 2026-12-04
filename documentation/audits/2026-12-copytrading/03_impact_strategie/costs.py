"""Coûts de friction des copies vs VWCE. Spread relevé 2026-12-04 ~10:32 UTC (get-instruments-overview).
Les cotations US pré-ouverture/hors séance (spread gonflé) sont remplacées par 0,05 % (hypothèse séance)."""
import json, sys
sys.path.insert(0, ".")
from instruments import INSTR
S = "/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/copy03/"
ex = json.load(open(S + "exposure.json")); by = ex["by_symbol"]; V = ex["copy_val"]
tot_w = 0; sw = 0; nonusd = 0; rows = []
for s, v in by.items():
    y = INSTR[s]; bid, ask, asof = y[6], y[7], y[8]
    sp = (ask - bid) / ((ask + bid) / 2)
    if ("pré-ouv" in asof or "hors séance" in asof): sp_used = 0.0005
    else: sp_used = sp
    rows.append((s, sp, sp_used, v)); sw += sp_used * v; tot_w += v
    if y[4] != "USD": nonusd += v
rt = sw / tot_w
print(f"Spread aller-retour pondéré (proxy séance) : {100*rt:.3f} % ; part non-USD des positions : {100*nonusd/tot_w:.0f} %")
for s, sp, su, v in sorted(rows, key=lambda r: -r[2])[:8]: print(f"  {s:9s} spread relevé {100*sp:.2f} % utilisé {100*su:.2f} % poids {100*v/tot_w:.1f} %")
print("\nFriction annuelle (en % de la valeur des copies) selon rotation et conversion non-USD par sens :")
print("rotation/an | conv 0 % | conv 0,15 % | conv 0,5 %")
for turn in (0.5, 1.0, 2.0, 3.0):
    line = [f"{turn:4.1f}x"]
    for conv in (0.0, 0.0015, 0.005):
        c = turn * rt + turn * 2 * conv * nonusd / tot_w
        c += 158 * 0.065 / V   # CFD AUDUSD : frais de nuit ≈ 6,5 %/an du notionnel (hypothèse), 1,6 % du compte
        line.append(f"{100*c:.2f} %")
    print(" | ".join(line))
# Vente totale des 4 copies : coût unique
print(f"\nVente des 4 copies (Close) : spread demi-aller {100*rt/2:.3f} % ≈ {V*rt/2:.0f} $ ; conversion non-USD 0-0,15 % ≈ {nonusd*0:.0f}-{nonusd*0.0015:.0f} $ ; commission 0 (copie) ")
print(f"Piège « Detach/Keep » puis ventes manuelles : 1 018 positions × 1-2 $ ≈ {1018*1:.0f}-{(1018 + sum(1 for _ in [])):.0f} $ (HK/Tokyo 2 $) = {100*1018/V:.0f} % des copies")
print(f"Réinvestissement en VWCE.DE depuis USD : 0,15 % (frais observés, 02-strategie.md) × {V:.0f} $ ≈ {V*0.0015:.0f} $ ; spread VWCE {100*(169.70-169.66)/169.68:.3f} %")
# VWCE annuel
print("VWCE : TER 0,19-0,22 % (fiche Vanguard ; 0,14 % cité en 05) + spread ≈ 0,02 % ; ~0,2 %/an")
