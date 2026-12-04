"""Ajoute au cache raw/gain les séries mensuelles des 4 traders copiés déjà récupérées par l'agent 01
(même série eToro, route /api/v1/user-info/people/{u}/gain) — évite des requêtes supplémentaires."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(H, "..", "..", "01_historique_traders", "trader_gain_history_2026-12-04.json")))["traders"]
meta = {i["UserName"]: i for i in json.load(open(os.path.join(H, "..", "raw", "rankings_pi_LastTwoYears.json")))["items"]}
for u, v in src.items():
    cid = meta[u]["CustomerId"]
    p = os.path.join(H, "..", "raw", "gain", f"{cid}.json")
    if os.path.exists(p):
        print(u, "déjà en cache"); continue
    m = [{"start": (v["first_ts"] if k == 0 else x["month"] + "-01T00:00:00Z"), "gain": x["gain_pct"], "isSimulation": False}
         for k, x in enumerate(v["monthly"])]
    json.dump({"customerId": cid, "monthly": m, "_username": u, "_source": "agent 01 (copie)"}, open(p, "w"))
    print(u, cid, len(m), "mois importés")
