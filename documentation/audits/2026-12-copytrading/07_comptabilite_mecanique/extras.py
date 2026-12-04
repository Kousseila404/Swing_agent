"""Compléments : intervalles plausibles, TWR, comparaison au 2026-12-04."""
import json
from datetime import date
import flows_xirr as F  # recalcule (idempotent) et donne accès aux fonctions

out = json.load(open(F.HERE / "results_flows_xirr.json"))
Z, L = out["FundManagerZech_scenarios"], out["leandrool_scenarios"]
zs = [Z["central_ratio_lot"], Z["H1_exact_solve"], Z["tout_2025-08-20"]]  # 'tout 06-05' exclu : suivi -10 %, base du stop +3,6 %
lg = L["_grid_2025_sl_consistent_2.5pct"]
rob, pet = out["robchamow"], out["petelu"]
plaus = {}
for key, lkey in [("gap_vs_urth_usd", "gap_vs_urth_usd"), ("gap_vs_vwce_eur", "gap_vs_vwce_eur")]:
    lo = rob[key] + pet[key] + min(z[key] for z in zs) + lg[lkey][0]
    hi = rob[key] + pet[key] + max(z[key] for z in zs) + lg[lkey][1]
    plaus[key] = [round(lo, 2), round(hi, 2)]
plaus["zech_range_usd"] = [min(z["gap_vs_urth_usd"] for z in zs), max(z["gap_vs_urth_usd"] for z in zs)]
plaus["zech_range_eur"] = [min(z["gap_vs_vwce_eur"] for z in zs), max(z["gap_vs_vwce_eur"] for z in zs)]

# TWR (pondéré dans le temps) : copie = trader x (1 + suivi) ; indices sur la même fenêtre
twr = {}
starts = {"leandrool": ("2023-12-01", "2023-12-02"), "FundManagerZech": ("2023-12-05", "2023-12-06"),
          "robchamow": ("2024-07-04", "2024-07-05"), "petelu": ("2025-07-07", "2025-07-08")}
for u, (d0, k0) in starts.items():
    g = F.growth(u, k0)
    d0 = F.D(d0)
    urth = F.px("URTH", F.END) / F.px("URTH", d0)
    vw = F.px("VWCE.DE", F.END) / F.px("VWCE.DE", d0)
    fx = F.px("EURUSD=X", F.END) / F.px("EURUSD=X", d0)
    tr = out[u]["tracking_total"]
    twr[u] = {"trader_twr_usd": round(g - 1, 4), "copy_twr_usd_approx": round(g * (1 + tr) - 1, 4),
              "copy_twr_eur_approx": round(g * (1 + tr) / fx - 1, 4),
              "urth_usd": round(urth - 1, 4), "vwce_eur": round(vw - 1, 4),
              "years": round((F.END - d0).days / 365.25, 2)}
twr["robchamow"]["copy_twr_usd_exact"] = rob["twr_copy_usd"]
twr["petelu"]["copy_twr_usd_from_sl_base"] = pet["twr_copy_usd"]
out["plausible_interval_total"] = plaus
out["TWR"] = twr
json.dump(out, open(F.HERE / "results_flows_xirr.json", "w"), indent=1, default=str)
print(json.dumps(plaus))
print(json.dumps(twr, indent=0))

# Suivi copie / trader EXACT depuis le dernier mouvement de fonds :
# la spec registerCopyTrading dit que chaque mouvement de fonds recalcule stopLossAmount
# = pourcentage x valeur de la copie (mouvement inclus) -> valeur exacte à cette date.
res = {}
for u, k, d in [("leandrool", "2025-09-08", "2025-09-08"), ("FundManagerZech", "2025-08-20", "2025-08-20"),
                ("petelu", "2025-09-06", "2025-09-08"), ("robchamow", "2024-07-05", "2024-07-04")]:
    base = F.RAW[u]["stopLossAmount"] / (F.RAW[u]["stopLossPercentage"] / 100)
    c = F.V_END[u] / base
    t = F.growth(u, k)
    y = (F.END - F.D(d)).days / 365.25
    res[u] = {"since": d, "years": round(y, 2), "value_after_last_funds_change": round(base, 2), "copy_growth": round(c, 4),
              "trader_growth": round(t, 4), "tracking_total": round(c / t - 1, 4), "tracking_per_year": round((c / t) ** (1 / y) - 1, 4)}
out["tracking_since_last_funds_change_exact"] = res
json.dump(out, open(F.HERE / "results_flows_xirr.json", "w"), indent=1, default=str)
print(json.dumps(res))
