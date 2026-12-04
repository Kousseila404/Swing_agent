"""Réconciliation : valeur par position = invested + pnl ? vs units × bid × FX."""
import json, collections, sys
sys.path.insert(0, ".")
from instruments import INSTR, FX_TO_USD
D = "../data/"
mir = json.load(open(D + "mirror_positions_2026-12-04.json"))
acc = json.load(open(D + "account_and_traders_2026-12-04.json"))
names = {c["mirrorId"]: c for c in acc["copiedTraders"]}
for m in mir:
    c = names[m["mirrorId"]]
    inv = sum(p["invested"] for p in m["positions"]); pnl = sum(p["pnl"] for p in m["positions"])
    mk = 0.0
    for p in m["positions"]:
        s = p["market"]["symbol"]; y = INSTR[s]
        mk += p["units"] * y[6] * FX_TO_USD[y[4]] if y[1] != "FX" else 0
    print(f"{c['username']:16s} n={len(m['positions'])} inv={inv:8.2f} pnl={pnl:8.2f} inv+pnl+cash={inv+pnl+c['availableCash']:8.2f} "
          f"units*bid+cash={mk+c['availableCash']:8.2f} | résumé value={c['value']} invested={c['invested']} openPnl={c['openPnl']} closedPnl={c['closedPnl']} inv+closed={c['invested']+c['closedPnl']:.2f}")
# AUDUSD detail
for m in mir:
    for p in m["positions"]:
        if p["market"]["symbol"] in ("AUDUSD",):
            print(p)
