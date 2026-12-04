"""Tableau récapitulatif des tests calendar-time (base, coupure 2024-11, winsorisé ±50 %)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(H, "..", "out")
V = {"base": "persistence_pi.json", "cut2024-11": "persistence_pi_cut2024-11.json", "winsor": "persistence_pi_winsor.json"}
D = {k: json.load(open(os.path.join(O, f))) for k, f in V.items()}
print("| Tri | L | H | Q5−Q1 base (t) | TOP10−univers base (t) | Q5−Q1 coupure 2024-11 (t) | TOP10−univers coupure (t) | Q5−Q1 winsor (t) | TOP10−univers winsor (t) | Q5 vs World base (t) |")
print("|---|---|---|---|---|---|---|---|---|---|")
tmax = []
for key in D["base"]["calendar_time"]:
    m, L, Hh = key.split("|")
    row = [m, L[1:], Hh[1:]]
    for v in ("base", "cut2024-11", "winsor"):
        c = D[v]["calendar_time"].get(key)
        for sp in ("spread_Q5_Q1", "spread_TOP10_ALL"):
            s = c[sp]
            row.append(f"{s['spread_ann']*100:+.1f} ({s['t_nw']:+.1f})")
            tmax.append((abs(s["t_nw"]), v, key, sp))
    q5 = D["base"]["calendar_time"][key]["table"]["Q5"]
    row.append(f"{q5['ex_world']*100:+.1f} ({q5['t_ex']:+.1f})")
    print("| " + " | ".join(row) + " |")
tmax.sort(reverse=True)
print("\nPlus grands |t| :", tmax[:5])
print("Nombre de tests :", len(tmax), "; |t|>2 :", sum(1 for t in tmax if t[0] > 2))
