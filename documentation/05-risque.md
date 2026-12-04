# 05 · Gestion du risque

## Garde-fou pré-trade eToro

`backend/modules/etoro_pretrade.py` (2026-12-02). Poids calculés sur la
valeur **totale** du compte Trading (copy + cash inclus), depuis le dernier
snapshot `etoro_sync`. Aucun score TITAN.

| Règle | WARN | BLOCK |
|---|---|---|
| fraîcheur du snapshot | — | > 24 h |
| levier / vente à découvert | — | toujours |
| cash après achat | réserve < 5 % du compte | cash insuffisant |
| une action individuelle | > 5 % du compte | > 8 % |
| ETF indiciel large (`ETF_BROAD` : RSP, SPY, VOO…) | — | > 70 % |
| secteur (actions directes) | > 10 % | > 15 % |
| résultats trimestriels | dans ≤ 5 jours | — |
| corrélation 1 an avec une ligne détenue | > 0,70 | — |
| thèse | renfort d'une ligne au signal de vente déclenché, ou pas de thèse | — |
| montant | — | < 10 $ (minimum eToro) |
| vente | — | aucune position, ou montant > valeur détenue |

Un contrôle réseau indisponible (secteur, résultats, corrélation) donne
WARN « non vérifié », jamais GO.

## Stratégie du compte réel (ADR-024, 2026-12-03)

Aucun stop, aucun TP, aucune règle de timing : le risque est piloté par la
**répartition** (≈ 80 % VWCE / ≈ 20 % cash USD, réserve mariage en XEON) et
par le fait de **ne pas vendre** pendant une baisse. Baisse historique possible
de la poche actions : −40 à −50 % (voir [02-strategie.md](02-strategie.md)).
Les supports UCITS (VWCE.DE, VWRA.L, XDEW.DE, XEON.DE) sont dans `ETF_BROAD`.
`adr022_monitor` est désactivé (ADR-022 ne régit plus que le paper Alpaca gelé).

---

# Paper Alpaca (gelé depuis le 2026-12-02)

> Les sections ci-dessous concernent la chaîne Alpaca, à l'arrêt.

Cinq couches, de la ligne au portefeuille. Toutes sont paramétrées dans
`backend/config.py` (voir 15-configuration).

## 1. Stop catastrophe par ligne (broker)

- Niveau : σ-scaled, borné entre −5 % et **−35 %** (`portfolio/_trade_levels.py`),
  posé chez Alpaca en jambe STOP **GTC** dès l'entrée, ré-armé à chaque cycle
  s'il manque. TP à +100 % (plafond nominal, la sortie fondamentale prime).
- Ce stop n'est pas un signal : c'est le filet anti-accident (fraude, gap,
  panne du tracker). Il tient sans le tracker et sans l'API.

## 2. Trailing stop (tracker, `tracker/evaluation.py`)

- Activation à **+15 %** (ou 50 % de la distance au TP si inférieure),
  verrouille **30 %** du gain ; mode ATR si OHLCV disponible : activation
  4 × ATR, trail 4 × ATR. Une mise à jour par jour maximum, poussée au broker
  (`update_stop_loss`).
- Avant le 2026-09-17 : 8 % / 40 % → gagnants coupés à +3 % puis rachetés
  (CF ×3, NEM ×3). Justification dans 11-decisions.

## 3. Time-exit et couche fondamentale

- 60 jours de détention → clôture, **sauf** si la dernière décision LT
  (≤ 3 j) est HOLD/ADD_ON avec thèse intacte.
- `lt_exit_policy.decide` agrège thèse (`thesis_stop`), valorisation
  (`fundamentals_levels`), catégorie Buffett, confiance des données, insiders :
  HOLD / ADD_ON / TRIM / EXIT_THESIS / EXIT_VALUATION / EXIT_CATASTROPHE.
  Informative (alertes Telegram), sauf exemption de rotation pour ADD_ON.
  Depuis le 2026-09-17 : **jamais d'ADD_ON si rang > 40 ou pilier Risk < 40**.

## 4. Rotation et rebalance (stratégie)

- Rang > 40 pendant 5 jours → vente (max 3/jour). Rebalance 1/N mensuel,
  bande ±2 pts. Voir 02-strategie.

## 5. Freins de portefeuille

| Frein | Déclencheur | Effet | Levée |
|---|---|---|---|
| Killswitch journalier | equity −6 % vs départ du jour (`MAX_DAILY_DRAWDOWN_PCT`) | `freeze` : gel des **entrées** ; positions et stops conservés (mode `liquidate` disponible, non recommandé) | nouveau jour **et** equity ≥ 96 % du peak |
| Circuit breaker progressif | drawdown vs plus haut 60 séances : −8 % → taille 75 %, −12 % → 50 %, −16 % → pause 5 séances | réduit/bloque les nouvelles entrées | automatique |
| Stop de portefeuille | equity ≤ −15 % sous le plus haut 60 séances (`portfolio_stop`, quotidien 06:00) | gel des entrées + alerte | hysteresis du killswitch |
| Régime macro | BEAR/CRASH confirmé 3 jours (S&P vs MA200, VIX ≥ 35 = panique) | aucune proposition ; hedge SH 10 % en BEAR | retour BULL confirmé |
| Vol-target | VIX ≥ 25 | scale le book vers 18 % de vol annualisée (leverage 0,5–1,0) | VIX < 25 |
| Caps | secteur 30 %, nom 10 %, ADTV 5 %, corrélation moyenne 0,55 | sizing | — |

Le tracker **continue de surveiller** les positions pendant un gel (avant le
2026-09-17, un killswitch actif rendait le tracker aveugle).

## Ce qui n'est pas couvert

- Risque de gap overnight au-delà du stop (le stop est un ordre marché
  déclenché : exécution au prix suivant). Le clamp comptable du journal
  (1,5 %) ne change pas le fill réel.
- Risque de contrepartie / broker : un seul compte, une seule VM. Backups
  quotidiens du journal (`backups/`), reconstruction possible depuis Alpaca.
- Risque de modèle : 21 semaines de preuve. D'où shadow + lab avant tout
  changement.
