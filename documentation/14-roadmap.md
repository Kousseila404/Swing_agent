# 14 · Roadmap

Par ordre de valeur attendue sur le PnL, avec le critère de « fini ».

> ✅ **À jour au 2026-12-04** — priorités actuelles (eToro seul, argent réel, ADR-024) ; les sections « Court terme »
> et suivantes plus bas datent de l'ère basket/Alpaca et sont conservées pour l'historique.
>
> 1. ~~2026-12-03 : clôturer les actions directes~~ ✅ 16 clôtures faites (0992.HK, KMAR.OL en attente d'ouverture).
> 2. **2026-12-04** : achat VWCE.DE ≈ 80 % (ordre USD via Claude + ordre EUR de 1 220 € par l'utilisateur dans l'app).
> 3. **Chaque mois jusqu'à fin 2028** : 140 € → XEON.DE en euros. **Décembre 2027** : revue du besoin mariage.
> 4. **Avant le 31/12/2026** : vérifier que toutes les clôtures sont faites dans l'année ; préparer 3916 ×2, 2074, 2047.
> 5. **Phase 2** (audit §4) : snapshot eToro historisé chaque jour, page « Aujourd'hui » (actions à décider, perf vs RSP/SPY, concentration copy incluse), bouton « Vérifier un ordre », sauvegardes hors VPS + test de restauration.
> 4. **Phase 3** : retirer ou étiqueter « sans edge » tout ce qui vient de TITAN / prix cible / buy_signal dans l'UI et Telegram ; bloquer la calibration sur données rétro-remplies.
> 5. **Phase 4** : archiver le code mort (≈ 18 k lignes, ADR à écrire), pre-commit dans l'auto-sync.

> 🧭 **2026-12-03 — ADR-024** : recherche 6 agents ([audits/2026-12-strategie/](audits/2026-12-strategie/README.md)), le compte réel passe à 80 % VWCE / 20 % coussin ; ADR-022/023 abandonnés pour le réel (RSP = CFD).
>
> 🧭 **2026-11-20 — compte paper en cœur-satellite (ADR-022)** : 70 % RSP + 30 % momentum 12-1, paramètres figés 24 mois ; recherche : rapport supprimé le 2026-12-02 (git 3277ae1). Prochaine brique utile : univers S&P 500 point-in-time avec délistés.
>
> 🔎 **2026-12-02 — audit complet 10 agents** : voir [audits/2026-12-02-audit-complet.md](audits/2026-12-02-audit-complet.md) — recadrage eToro seul (argent réel), Alpaca mis de côté ; plan Phase 0→4. Les audits antérieurs ont été supprimés (historique git).

## Court terme (validation de la stratégie)

1. **Laisser tourner sans toucher aux paramètres** jusqu'au 2026-12-17
   (3 mois de shadow + lab). Fini quand : le Cockpit montre 3 mois de
   compte vs panier, et le shadow classe les profils avec des drawdowns.
2. **Vérifier la première semaine de la chaîne basket** (18 → 25/09) :
   propositions en 1/N à 06:00, achats à 15:00 UTC, entrées limites fillées,
   sweep corrigeant `Entry`, rotation EIX au 5ᵉ jour, stops présents. Fini
   quand : `/api/portfolio/protection` = 100 % et `Slippage_Bps` renseigné sur
   chaque nouvelle ligne.
3. **Rebalance du 1er octobre** : premier passage réel de `basket_rebalance`
   (aperçu dans le Cockpit). Fini quand : `rebalance_log.jsonl` contient les
   ordres et les stops ont suivi les quantités.

## Moyen terme (exécution et robustesse)

4. **Entrées fractionnées** (J / J+3) : reporté (ADR-015) ; nécessite un
   journal multi-lots ou un agrégat par ticker. Valeur : lissage du prix
   d'entrée, faible en 1/N.
5. **Filtre de régime testé** : lire les variantes « regime » du lab
   (Momentum 5 ans avec/sans MA200). Si le filtre réduit le drawdown sans
   coûter plus de 2 pts/an, l'activer comme gate d'achat supplémentaire.
6. **Second compte paper réel** (profil challenger) si le shadow montre un
   écart > 5 pts sur 3 mois : réalisme d'exécution.
7. **Russell 1000** : élargir l'univers (source à trouver : iShares IWB
   refuse les robots, Nasdaq API ne couvre pas). Coût : budget providers ×2.

## Long terme (passage en réel)

8. **Réel à 10 %** (`LIVE_CAPITAL_FRACTION`) après 2 mois de paper avec
   journal fiable et 20 trades clos propres ; comparaison paper vs réel
   (fills, slippage) 2 semaines ; puis 25 %, 50 %, 100 %.
9. **Résilience infra** : systemd timers à la place de cron, alerte si
   `swing-api` redémarre en séance, seconde VM ou conteneur de secours.

## Ce qu'on ne fera pas sans preuve

- Re-pondérer le composite « à la main », ajouter des piliers, brancher un
  LLM dans le scoring, passer en top-5. Chaque idée passe par le lab puis le
  shadow, et une entrée dans 11-decisions.
