"""Agent 05 — récupère l'univers eToro (lecture seule, données publiques).

1. Rankings publics (Popular Investors, période LastTwoYears) :
   GET https://www.etoro.com/sapi/rankings/rankings/?Period=LastTwoYears&popularInvestor=true&page=N&pagesize=500
   -> raw/rankings_pi_LastTwoYears.json
2. Historique de gain mensuel de chaque trader :
   GET https://www.etoro.com/sapi/userstats/gain/cid/{cid}/history?IncludeSimulation=true
   -> raw/gain/{cid}.json (cache : un fichier existant n'est pas re-téléchargé)

Aucune authentification, aucune donnée de l'utilisateur envoyée (User-Agent générique).
Usage : python3 -I fetch_universe.py [rankings|gain] [period]
"""
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
UA = {"User-Agent": "Mozilla/5.0 (research script)", "Accept": "application/json"}


def get(url, tries=8):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (404, 403):
                return {"_error": e.code}
            if e.code == 429:  # limite de débit : on attend (Retry-After ou 60 s)
                ra = e.headers.get("Retry-After")
                time.sleep(int(ra) + 1 if ra and ra.isdigit() else 60)
                continue
            time.sleep(5 * (k + 1))
        except Exception:
            time.sleep(5 * (k + 1))
    return None  # échec : rien n'est mis en cache


def rankings_partitioned(period="LastTwoYears", base="popularInvestor=true", tag="pi"):
    """La pagination sapi plafonne à 1 500 lignes : on découpe par tranches de gain
    (gainmin/gainmax) jusqu'à ce que chaque tranche fasse <= 1 500 lignes."""
    allrows = {}
    def count(lo, hi):
        d = get(f"https://www.etoro.com/sapi/rankings/rankings/?Period={period}&{base}"
                f"&gainmin={lo}&gainmax={hi}&page=1&pagesize=1")
        return d.get("TotalRows", 0)
    stack = [(-100.0, 100000.0)]
    while stack:
        lo, hi = stack.pop()
        n = count(lo, hi)
        time.sleep(0.5)
        if n > 1400 and hi - lo > 0.02:
            mid = round((lo + hi) / 2 if hi < 1000 else min(hi, 200.0) if lo < 200 else (lo + hi) / 2, 2)
            if mid <= lo or mid >= hi:
                mid = round((lo + hi) / 2, 2)
            stack += [(lo, mid), (mid, hi)]
            continue
        rows = _pages(period, f"{base}&gainmin={lo}&gainmax={hi}")
        for r in rows:
            allrows[r["CustomerId"]] = r
        print(f"[{lo},{hi}] total={n} got={len(rows)} cum={len(allrows)}", flush=True)
    tot = get(f"https://www.etoro.com/sapi/rankings/rankings/?Period={period}&{base}&page=1&pagesize=1").get("TotalRows")
    path = os.path.join(RAW, f"rankings_{tag}_{period}.json")
    with open(path, "w") as f:
        json.dump({"fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "period": period, "filter": base, "totalRows": tot,
                   "items": list(allrows.values())}, f)
    print("saved", path, len(allrows), "of", tot)


def _pages(period, extra):
    out, page = [], 1
    while True:
        url = (f"https://www.etoro.com/sapi/rankings/rankings/?Period={period}"
               f"&{extra}&page={page}&pagesize=500")
        d = get(url)
        items = d.get("Items") or []
        out.extend(items)
        total = d.get("TotalRows", 0)
        if not items or len(out) >= total or len(out) >= 1500:
            break
        page += 1
        time.sleep(0.5)
    return out


def gains(rank_file="rankings_pi_LastTwoYears.json", sub="gain", keep=lambda it: True):
    os.makedirs(os.path.join(RAW, sub), exist_ok=True)
    items = [it for it in json.load(open(os.path.join(RAW, rank_file)))["items"] if keep(it)]
    # les historiques longs d'abord (ce sont eux qui servent au walk-forward)
    # priorité : comptes actifs avant déc. 2021 (TenYearGain != FiveYearGain), puis ancienneté d'inscription
    items.sort(key=lambda it: (abs((it.get("TenYearGain") or 0) - (it.get("FiveYearGain") or 0)) < 1e-6,
                               -(it.get("WeeksSinceRegistration") or 0)))
    if os.environ.get("REVERSE"):  # second processus : parcourt la liste dans l'autre sens
        items = items[::-1]
    n = 0
    for i, it in enumerate(items):
        cid = it["CustomerId"]
        p = os.path.join(RAW, sub, f"{cid}.json")
        if os.path.exists(p):
            continue
        d = get(f"https://www.etoro.com/sapi/userstats/gain/cid/{cid}/history?IncludeSimulation=true")
        if d is None:
            print("failed", cid, flush=True)
            continue
        d["_username"] = it["UserName"]
        with open(p, "w") as f:
            json.dump(d, f)
        n += 1
        if n % 100 == 0:
            print(f"{i+1}/{len(items)} fetched {n}", flush=True)
        time.sleep(1.5)  # rythme poli (un 429 Cloudflare avec Retry-After ≈ 1 h a été reçu à ≈ 2 req/s)
    print("done", n)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "rankings"
    if what == "rankings":
        rankings_partitioned(sys.argv[2] if len(sys.argv) > 2 else "LastTwoYears")
    elif what == "rankings_periods":
        # gains par période pour reconstituer des sous-périodes calendaires (LastYear = depuis 2025-01-01,
        # CurrYear = depuis 2026-01-01) — PI et non-PI copiés
        for per in ("LastYear", "CurrYear"):
            rankings_partitioned(per, "popularInvestor=true", "pi")
            rankings_partitioned(per, "popularInvestor=false&copiersmin=1", "nonpi_copied")
    elif what == "rankings_copied":
        # univers élargi : non-PI avec copieurs (pour comparaison)
        rankings_partitioned("LastTwoYears", "popularInvestor=false&copiersmin=1", "nonpi_copied")
    elif what == "gain":
        gains(sys.argv[2] if len(sys.argv) > 2 else "rankings_pi_LastTwoYears.json")
    elif what == "gain_nonpi":
        # non-PI anciens et copiés par >= 3 personnes (souvent d'anciens PI) : contrôle partiel du biais du survivant
        gains("rankings_nonpi_copied_LastTwoYears.json", "gain_nonpi",
              lambda it: (it.get("WeeksSinceRegistration") or 0) >= 208 and (it.get("Copiers") or 0) >= 3
              and not it.get("IsFund"))
