# 02 · Stratégie « cœur-satellite » (ADR-022 / ADR-023)

> Remplace la stratégie « basket TITAN top-20 » (2026-09-17 → 2026-11-20),
> retirée parce que le score TITAN n'a aucun edge démontré (voir
> [11-decisions.md](11-decisions.md) ADR-021/022 et [12-historique.md](12-historique.md)).
> L'ancienne version de ce fichier reste dans l'historique git.

## En une phrase

**70 % dans un ETF indiciel (RSP, S&P 500 équipondéré) + 30 % répartis sur
30 actions choisies par une règle fixe (momentum 12-1)**, revue une fois par
mois, sans take-profit ni sortie discrétionnaire.

## Où elle s'applique

| Compte | Depuis | Exécution |
|---|---|---|
| **eToro réel** — part gérée par l'utilisateur (actions directes + cash du compte Trading ; le copy-trading n'est pas concerné) | 2026-12-03 (ADR-023) | manuelle assistée : Claude prépare, garde-fou `etoro_pretrade`, « go » explicite de l'utilisateur, connecteur eToro |
| Paper Alpaca | 2026-11-20 → **gelé le 2026-12-02** | automatique (`core_satellite.run_monthly`), crons commentés |

## Pourquoi celle-ci

- La recherche du 2026-11-20 (15 ans de données point-in-time) a montré
  qu'**aucun score de sélection** (TITAN V14/V15, value, qualité…) ne bat
  l'indice une fois le biais de survivance retiré.
- Le **cœur indiciel** est l'élément le mieux établi : il donne le rendement
  du marché, à bas coût, très diversifié.
- Le **momentum 12-1** est le seul facteur resté plausible (documenté dans la
  littérature depuis 1993) mais **sans edge démontré** : 0 à 2 %/an espérés au
  mieux, t = 2 demanderait ~25 ans. Il est donc limité à 30 % et encadré par
  des critères d'arrêt écrits d'avance.
- L'utilisateur a validé ce cadre le 2026-12-02 en connaissant ces limites.

## Règles (paramètres figés 24 mois, `backend/modules/core_satellite.py`)

1. **Cœur** : RSP = 70 % de la part gérée.
2. **Satellite** : 30 % à parts égales sur 30 titres de l'univers
   (`universe.json`, ~500 titres US).
   - score = rendement de t−252 à t−21 séances (12 mois en sautant le dernier),
     clôtures ajustées (`price_panel`) ;
   - z-score **intra-secteur**, 4 titres max par secteur ;
   - **zone tampon** : un titre détenu reste tant que son rang ≤ 60.
3. **Rebalance mensuel** à la 1ʳᵉ séance ouverte du mois, en séance US.
4. **Régime** : si SPY < sa moyenne mobile 200 jours au rebalance, le
   satellite passe en RSP (100 % RSP) jusqu'au rebalance suivant en régime haussier.
5. **Protection** : un stop catastrophe −35 % par ligne chez le broker ;
   **pas de TP**, pas de trailing, pas de sortie sur score ou sur thèse.
6. **Pas de levier, pas de vente à découvert.**

## Critères d'arrêt (calculés chaque jour par `adr022_monitor`)

| Critère (satellite net de coûts vs RSP) | Action |
|---|---|
| drawdown relatif < −20 % | arrêt du satellite et revue |
| excès cumulé < −8 pts à 12 mois | 100 % RSP |
| excès cumulé < 0 à 24 mois | 100 % RSP définitivement |
| rotation > 31 %/mois ou coûts > 60 bps/an | revue de l'implémentation |
| écart de poids compte vs cible > 10 pts | gel : bug d'exécution à corriger |

Alerte Telegram + contrôle sentinel `adr022_criteria` (CRIT si atteint).

## Mise en place sur eToro (ADR-023)

- **2026-12-03** : clôture des 13 lignes historiques choisies via TITAN
  (seule MU, rang momentum 4, est conservée) puis achat de RSP ≈ 70 %.
  Plan détaillé : [audits/2026-12-02-audit-complet.md](audits/2026-12-02-audit-complet.md) §9.
- **2027-01-04** : premier rebalance satellite (≈ 30 × 40 $).
- Ordres toujours passés par `instrumentId` vérifié : certains symboles sont
  ambigus sur eToro (`WELL` = crypto Moonwell, pas Welltower).

## Ce que la stratégie ne fait pas

- Elle ne promet pas de battre le marché : le cœur suit le marché, le
  satellite est un pari limité et surveillé.
- Elle ne réagit pas aux nouvelles, aux résultats ou aux scores TITAN : ces
  signaux restent affichés dans certaines pages historiques mais **ne
  pilotent aucune décision** (nettoyage UI prévu, audit §4 Phase 3).
- Elle ne gère pas le copy-trading (59 % du compte au 2026-12-02), qui
  reste une décision séparée de l'utilisateur.
