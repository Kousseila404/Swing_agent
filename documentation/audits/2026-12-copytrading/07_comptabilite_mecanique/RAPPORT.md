# Agent 07 — Comptabilité exacte et mécanique des copies (2026-12-04)

Lecture seule. Aucun ordre, aucun `execute-write`, aucune copie modifiée. Impôt ignoré (consigne).
Rien n'a été écrit dans `backend/`. Aucune donnée personnelle n'a été envoyée à l'extérieur : seules
des pages d'aide publiques d'eToro ont été lues sur le web.

## Résumé (10 lignes)

1. **La route `GET /api/v1/trading/info/real/pnl` a été lue en entier.** Elle fait 1,5 Mo ; le harnais l'a enregistrée sur disque et elle a été traitée par script. Elle donne, pour chaque copie, la date et le montant **exacts** du premier versement, ainsi que le total des ajouts. Elle ne date pas chaque ajout.
2. **Flux exacts.** robchamow : 1 000 $ le 2024-07-04, **aucun ajout**. petelu : 333,33 $ le 2025-07-07, puis 710 $ le 2025-09-06/08. leandrool : 300 $ le 2023-12-01, puis 1 255 $ d'ajouts. Zech : 250 $ le 2023-12-05, puis 1 250 $ d'ajouts.
3. Les ajouts de leandrool et de Zech sont tous en **2025** : juin à septembre. Les scénarios « ajouts en 2024 » sont exclus, et le scénario « tout versé au début » (−1 800 $) est **RÉFUTÉ** par l'API.
4. **Retard des 4 copies sur un ETF monde, avec les mêmes flux aux mêmes dates** (valeurs au 2026-12-02) : **−501 $ contre URTH (intervalle plausible −570 / −435 $)** et **−482 € contre VWCE (−539 / −425 €)**. Ces chiffres remplacent la fourchette −511 / −1 800 $.
5. **Rendement pondéré par l'argent (XIRR) des copies** : 9,5 %/an en USD contre 14,6 % pour URTH ; 12,3 %/an en EUR contre 17,7 % pour VWCE. Les 4 copies sont en retard, chacune prise séparément. Verdict : **ROBUSTE**.
6. **Écart de suivi copie / trader, mesuré sur toute la durée de chaque copie** : de −2,0 à +0,4 %/an. robchamow −0,74 %/an (exact sur 2,4 ans), Zech −0,6 %/an, leandrool −2,0 %/an, petelu +0,4 %/an.
7. Les « 8 points inexpliqués » de robchamow relevés par 04 sont un **artefact** : 01 comptait la hausse du trader du 1er au 4 juillet 2024 (+3,0 %), alors que la copie n'avait pas encore commencé.
8. **Seuils de copy stop-loss, champs bruts lus via 2 routes** : robchamow **500 $, soit −59,7 % depuis aujourd'hui**. C'est 50 % des 1 000 $ versés, jamais recalculé faute de mouvement de fonds. Le chiffre de 01 est **ROBUSTE** ; les ≈ 702 $ de 03 sont **RÉFUTÉS**. Les trois autres seuils demandent une baisse de −91 à −95 %.
9. **Sortie** : `POST /api/v2/trading/copy/close` avec `{mirrorID, unregisterType:"Close"}`. Le jeton du connecteur porte le droit `trade.real:write`, donc `execute-write` **pourrait** l'exécuter (appel non effectué). La copie reste « Pending Close » tant qu'un marché est fermé (HK, Tokyo) ; l'argent ne revient qu'à la clôture complète.
10. **Découverte** : l'historique contient **9 autres copies, déjà fermées** (mai 2024 → août 2026). Leur P&L réalisé net cumulé n'est que de **+238 $**.

---

## 1. Sources et méthode

| Donnée | Appel / fichier | Fichier produit ici |
|---|---|---|
| Champs bruts par copie : `initialInvestment`, `depositSummary`, `withdrawalSummary`, `startedCopyDate`, `stopLossPercentage`, `stopLossAmount`, 1 009 positions (type d'ouverture, parentPositionID, montants, frais) | `execute-read GET /api/v1/trading/info/real/pnl`, 2026-12-04T16:40Z. Réponse de 1,5 Mo enregistrée par le harnais, puis lue par script (identifiants client retirés) | `mirror_raw_fields_2026-12-04.json`, `lots_open_positions_2026-12-04.json` |
| Totaux et stop par copie (recoupement) | `execute-read POST /api/v1/trading/info/aggregate-portfolio` (`mirrorLevel=totals`), 16:39Z | cité ci-dessous |
| Trades clos (3 085, mai 2024 → déc. 2026) | `execute-read GET /api/v1/trading/info/trade/history?minDate=2023-11-01`, pages 1 à 4 de 1 000 | `closed_copies_from_history.json` |
| Gains quotidiens des traders autour des dates de versement | `execute-read GET /api/v2/portfolios/{u}/gain/daily` (route publique, 13 fenêtres) | `trader_daily_windows.json` |
| Gains mensuels des traders, URTH / VWCE.DE / EURUSD quotidiens | fichiers de 01 (`trader_gain_history…`, `sources/idx_daily.csv`) | — |
| Valeur des copies au 2026-12-02T21:24Z (après la clôture US) | `backend/data/etoro/history.json`, en lecture seule (produit par `modules/etoro_sync.py` : une ligne de totaux par jour) | — |
| Spécifications des routes | `get-route-spec` : `getTradingInfoRealPnl`, `postAggregatedPortfolio`, `registerCopyTrading`, `closeCopyTradingViaPost`, `getTradingInfoTradeHistory`, `getHistoricalBalances` | — |
| Aide eToro | pages publiques (§5.4) | — |
| Calculs | `flows_xirr.py`, `extras.py` | `results_flows_xirr.json` |

**Date d'arrivée commune : 2026-12-02**, avec la valeur des copies de l'instantané pris après la clôture US et la clôture des indices du même jour. Les valeurs de 01 (2026-12-04 10:35Z) diffèrent de quelques dizaines de dollars, ce qui ne change rien aux écarts.

Limites des autres sources :
- `backend/data/etoro/` ne contient que 2 instantanés (11-20 et 12-02) : aucun historique de flux.
- `GET /api/v1/balances/history` ne remonte qu'à 12 mois et ne descend pas au niveau de chaque copie.
- `trade/history` **ne renvoie pas les trades clos des 4 copies actives** : seulement ceux des copies déjà fermées et les trades directs (voir §6).

## 2. Flux exacts de chaque copie (mission 1)

### 2.1 Champs bruts (`/real/pnl`)

| Copie (mirrorID) | `startedCopyDate` (UTC) | `initialInvestment` | `depositSummary` (ajouts ultérieurs) | `withdrawalSummary` | `closedPositionsNetProfit` | Positions ouvertes |
|---|---|---|---|---|---|---|
| leandrool (8866909) | 2023-12-01 19:02 | **300,00 $** | **1 255,00 $** | 0 | 296,20 $ | 531 |
| FundManagerZech (8878024) | 2023-12-05 20:56 | **250,00 $** | **1 250,00 $** | 0 | 294,82 $ | 200 |
| robchamow (9495062) | 2024-07-04 14:04 | **1 000,00 $** | **0** | 0 | 388,70 $ | 205 |
| petelu (10567953) | 2025-07-07 13:47 | **333,33 $** | **710,00 $** | 0 | 137,14 $ | 73 |

Sources : `mirror_raw_fields_2026-12-04.json`. Le total initial + ajouts redonne exactement `mirrorDepositTotal` de `aggregate-portfolio` (1 555 / 1 500 / 1 000 / 1 043,33 $).

### 2.2 Dater les ajouts

L'API ne donne que la somme des ajouts. Pour les dater, on s'appuie sur trois faits.

1. **Les ajouts laissent des « lots » de positions.** Spec de `registerCopyTrading` : « Every change of funds causes a realignment process that adjusts all the positions inside the sub-portfolio to match the parent portfolio proportions ». Un ajout ouvre donc des dizaines de positions à la même seconde, avec le type `openPositionActionType = 16`.
   - Ce type 16 sert aussi aux réallocations sans ajout. L'aide eToro en cite plusieurs déclencheurs : mouvements de marché, dépôts du trader, reprise après pause. robchamow a des lots de type 16 sans aucun ajout.
   - Seuls les **gros lots** signalent donc un versement : 2025-06-05 (leandrool et Zech à 2 minutes d'intervalle), 2025-07-01 (leandrool), 2025-08-20 (Zech), 2025-09-06/08 (petelu le samedi, crypto d'abord ; leandrool le lundi). Détail dans `lots_open_positions_2026-12-04.json`.
2. **Le stop-loss enregistre la valeur exacte de la copie au dernier mouvement de fonds.** Spec : « Every funds change recalculates the stop-loss amount based on the copy's value including that change ». On en déduit :
   - leandrool : 91,8895 / 5 % = **1 837,79 $** ;
   - Zech : 81,6215 / 5 % = **1 632,43 $** ;
   - petelu : 107,452 / 10 % = **1 074,52 $** ;
   - robchamow : 500 / 50 % = **1 000 $**, soit exactement son versement initial.
3. **Le rapport d'unités d'un lot donne le montant ajouté rapporté à la valeur de la copie.** On compare la position ajoutée à la position existante qui copie la même position du trader (même `parentPositionID`).
   - petelu : 1,875 à 1,920 (23 paires), donc 710 $ ajoutés sur ≈ 370 $. C'est cohérent avec la base du stop : 1 074,52 − 710 = 364,52 $, contre 368,30 $ prédits par la croissance du trader.
   - Zech, lot du 2025-08-20 : 1,505 à 1,57 (8 paires).
   - leandrool : ratios biaisés vers le haut, car le minimum d'environ 1 $ par position s'applique à beaucoup de petites lignes.

**Flux retenus** (USD) :

| Copie | Flux exacts | Flux reconstitués | Statut |
|---|---|---|---|
| robchamow | −1 000 le 2024-07-04 | — | **EXACT** |
| petelu | −333,33 le 2025-07-07 ; −710 (montant exact) | date : 2025-09-06 (samedi, crypto) / 09-08 (actions) | **EXACT** (date à ±2 jours) |
| FundManagerZech | −250 le 2023-12-05 ; total des ajouts 1 250 | ≈ −249 le 2025-06-05 et ≈ −1 001 le 2025-08-20 (ratio de lot 1,53 + croissance du trader) ; écart de 1,5 % avec la base du stop | PLAUSIBLE (répartition) |
| leandrool | −300 le 2023-12-01 ; total des ajouts 1 255 ; valeur de 1 837,79 $ après le dernier ajout | central : −347 le 2025-06-05, −380 le 2025-07-01, −528 le 2025-09-08 (ratios des lots mis à l'échelle pour que le total fasse 1 255 ; écart de 0,95 % avec la base du stop) ; grille complète sur ces 3 dates | PLAUSIBLE (répartition) |

**Scénarios exclus** :
- **Ajouts de leandrool en 2024** (par exemple le 2024-05-28). Ils impliqueraient un retard de la copie sur le trader de −8 à −16 % et un écart de −6 à −14 % avec la base du stop. Or les copies aux flux exacts suivent leur trader à ±2 %. Verdict : RÉFUTÉ.
- **Tous les ajouts de Zech le 2025-06-05.** Ce scénario impliquerait un retard de −10 % sur le trader et un écart de +3,6 % avec la base du stop. Verdict : RÉFUTÉ.
- **« Tout versé au début » (borne de −1 800 $ de 04).** Les versements initiaux n'étaient que de 300, 250 et 333 $. Verdict : **RÉFUTÉ** par l'API.

## 3. Rendements exacts et écart à VWCE / MSCI World à flux identiques (mission 2)

L'indice reçoit les **mêmes montants aux mêmes dates**.
- **En USD** : achat d'URTH (ETF MSCI World coté en USD).
- **En EUR** : chaque versement est converti au cours EURUSD du jour, puis investi en VWCE.DE.
- **Arrivée** : 2026-12-02. Source : `results_flows_xirr.json`.

### 3.1 Rendement pondéré par l'argent (XIRR) et manque à gagner

| | leandrool | FundManagerZech | robchamow | petelu | **Total 4 copies** |
|---|---|---|---|---|---|
| Versements (USD) | 1 555 | 1 500 | 1 000 | 1 043,33 | 5 098,33 |
| Valeur au 2026-12-02 | 1 803,80 | 1 731,80 | 1 274,22 | 1 157,68 | 5 967,50 |
| Gain | +248,8 | +231,8 | +274,2 | +114,4 | +869,2 |
| **XIRR copie, USD** | 9,1 % | 9,3 % | 10,6 % | 8,4 % | **9,5 %** |
| XIRR URTH, mêmes flux | 15,4 % | 15,1 % | 14,3 % | 12,6 % | **14,6 %** |
| **Écart en $ contre URTH** | **−181** (−250 / −136) | **−156** (−156 / −135) | **−106** (exact) | **−58** (exact) | **−501 $ (−570 / −435)** |
| **XIRR copie, EUR** | 12,7 % | 12,8 % | 10,3 % | 15,2 % | **12,3 %** |
| XIRR VWCE (EUR), mêmes flux | 19,1 % | 19,0 % | 14,2 % | 19,9 % | **17,7 %** |
| **Écart en € contre VWCE** | −172 (−229 / −132) | −150 (−150 / −133) | −103 | −57 | **−482 € (−539 / −425)** |

Lecture des intervalles :
- Seules les répartitions des ajouts de leandrool et de Zech font varier les chiffres. Pour leandrool, la grille couvre toutes les répartitions entre les 3 dates de 2025 compatibles avec la base du stop à ±2,5 %. Pour Zech, les trois scénarios non exclus sont retenus.
- robchamow et petelu n'ont pas d'incertitude sur les flux.

**Verdicts.**
- « Chaque copie a fait moins bien que VWCE / MSCI World à flux identiques » : **ROBUSTE**. C'est vrai pour les 4 copies, dans tous les scénarios non exclus, en USD comme en EUR.
- « Retard ≈ −500 $ (−435 à −570 $) » : **ROBUSTE**. La fourchette de 01/04 (−511 à −1 800 $) est remplacée.
- Les frais de conversion EUR→USD des dépôts sur eToro ne sont **pas** comptés. Ils aggraveraient légèrement l'écart en EUR, car un achat de VWCE depuis le compte EUR n'en paie pas.

### 3.2 Rendement pondéré par le temps (TWR) : le talent apparent contre le résultat réel

Mêmes fenêtres, du début de chaque copie au 2026-12-02 :

| | Trader (USD) | Copie (USD) ¹ | URTH (USD) | Copie (EUR) | VWCE (EUR) |
|---|---|---|---|---|---|
| leandrool (3,0 ans) | +78,3 % | **+75,5 %** | +63,0 % | +76,1 % | +63,3 % |
| Zech (3,0 ans) | +59,3 % | +55,6 % | +64,2 % | +55,3 % | +63,3 % |
| robchamow (2,4 ans) | +29,7 % | **+27,4 %** (exact) | +38,0 % | +26,7 % | +37,7 % |
| petelu (1,4 an) | +18,4 % | +18,6 % (+17,8 % par la base du stop) | +20,1 % | +28,7 % | +30,1 % |

¹ Trader × (1 + écart de suivi, §4).

**Lecture.**
- leandrool est la seule copie qui bat l'indice **en rendement pondéré par le temps** : +75 % contre +63 %.
- Elle perd pourtant ≈ 180 $ **en argent réel** : 81 % des fonds y sont arrivés entre juin et septembre 2025. Le trader a fait +0,6 % du 2025-09-08 au 2026-12-02, contre ≈ +17 % pour URTH.
- C'est le coût du calendrier des versements (01 §4.2), désormais chiffré sur flux exacts.

## 4. Écart de suivi copie / trader sur toute la durée (mission 3)

Deux mesures indépendantes :
- **(a) Depuis le dernier mouvement de fonds** : exacte, car la valeur de départ vient de la base du stop.
- **(b) Depuis l'ouverture** : valeur actuelle contre le trader avec les mêmes flux.

| Copie | (a) Fenêtre | Copie | Trader | **Écart total** | **Par an** | (b) Écart depuis l'ouverture, mêmes flux |
|---|---|---|---|---|---|---|
| robchamow | 2024-07-04 → 2026-12-02 (2,41 ans) | ×1,2742 | ×1,2971 | **−1,8 %** | **−0,74 %/an** | identique (flux unique) |
| FundManagerZech | 2025-08-20 → 2026-12-02 (1,28 an) | ×1,0609 | ×1,0695 | −0,8 % | −0,63 %/an | −2,3 % (−1,1 à −0,2 selon la répartition) |
| leandrool | 2025-09-08 → 2026-12-02 (1,23 an) | ×0,9815 | ×1,0064 | −2,5 % | **−2,0 %/an** | −1,6 % (−4,2 à 0) |
| petelu | 2025-09-06 → 2026-12-02 (1,23 an) | ×1,0774 | ×1,0716 | +0,5 % | +0,4 %/an | +0,2 % |

**Coût réel de la copie : de 0 à 2 %/an selon le trader, soit ≈ 0,7 %/an pondéré.**
- Il regroupe le décalage d'exécution, les positions sous le minimum non ouvertes, le cash oisif de la copie et les arrondis.
- Il est **net** des dividendes reçus : `totalFees` des positions ouvertes = −42 $, un montant négatif qui correspond, selon la spec, aux dividendes crédités.
- Il est aussi net des frais externes (`totalExternalFees` = 3,4 $ au total).
- leandrool (−2 %/an) est le cas le plus coûteux. C'est cohérent avec ses 531 positions, souvent à ≈ 1 $, et son BTC fractionné.

**Résolution du point 6 de 04 (robchamow).** 01 mettait en regard un multiple du trader de ×1,320 et un multiple de la copie de ×1,241. Mais il prenait le mois de juillet 2024 en entier : du 1er au 4 juillet, le trader a fait +3,0 % alors que la copie ne démarre que le 4. Il utilisait aussi une autre date de fin. Sur la même fenêtre, l'écart réel est de **−1,8 % en 2,4 ans**. Il n'y a ni dépôt invisible ni grosse friction. Verdict : **ROBUSTE** (flux unique exact).

**Taille minimale des positions copiées.**
- Les données montrent un plancher de **≈ 1,00 $** : 22 positions ouvertes entre 1,00 et 1,05 $, seulement 2 en dessous de 1 $ (0,68 et 0,71 $).
- L'aide US d'eToro donne « Minimum individual buy order size in Copy investment = $1 » ; la page mondiale CopyTrader donne « $0.50 ». Le relevé réel penche pour **1 $**.
- Verdict : PLAUSIBLE. La contradiction 1 $ (02) / 0,50 $ (03) est tranchée en faveur de 02 pour ce compte.

Verdicts :
- « La copie reproduit le trader à environ 1 %/an près » : **ROBUSTE** (4 copies, 1,2 à 2,4 ans, deux méthodes).
- « L'écart copieur / trader vient du calendrier des versements, pas de la copie » : **ROBUSTE**.

## 5. Copy stop-loss (mission 4) et mécanique de sortie (mission 5)

### 5.1 Seuils de stop : champs bruts

Deux routes indépendantes renvoient les mêmes chiffres. `/real/pnl` donne `stopLossPercentage` et `stopLossAmount` ; `aggregate-portfolio` donne `mirrorStopLossPercentage` et `mirrorStopLoss`.

| Copie | % | **Seuil (USD)** | Base = valeur au dernier mouvement de fonds | Valeur 2026-12-04 16:39Z | **Baisse nécessaire depuis aujourd'hui** | Seuil / versements |
|---|---|---|---|---|---|---|
| leandrool | 5 % | **91,89 $** | 1 837,79 $ (lot 2025-09-08) | 1 774,81 $ | **−94,8 %** | 5,9 % |
| FundManagerZech | 5 % | **81,62 $** | 1 632,43 $ (2025-08-20) | 1 695,07 $ | **−95,2 %** | 5,4 % |
| robchamow | 50 % | **500,00 $** | 1 000,00 $ (ouverture 2024-07-04, aucun mouvement depuis) | 1 241,59 $ | **−59,7 %** | 50 % |
| petelu | 10 % | **107,45 $** | 1 074,52 $ (2025-09-06) | 1 182,40 $ | **−90,9 %** | 10,3 % |

**Le chiffre de 03 (≈ 702 $) est RÉFUTÉ.**
- `stopLossAmount` est un **montant en dollars figé** : spec « USD value of the mirror at which MirrorStopLoss will be triggered ».
- Il n'est recalculé qu'à chaque mouvement de fonds (spec `registerCopyTrading`), ou lors d'une modification du stop. L'aide eToro le confirme : « a percentage of your copy equity at the time of the edit ».
- robchamow n'a eu aucun mouvement de fonds : son seuil est resté à 50 % × 1 000 $.

**Le chiffre de 01 (500 $, −60 %) est ROBUSTE.** Si 03 se trompe, c'est qu'il a appliqué le pourcentage aux « fonds réalisés actuels », alors que la base date du dernier mouvement de fonds.

**Conséquences.**
- robchamow ne se liquide que si la copie perd **−59,7 %** depuis aujourd'hui. D'après le modèle de 03 repris par 04, la probabilité est d'environ 2-3 % sur 2 ans.
- Les trois autres seuils sont inertes.
- **Piège** : tout ajout ou retrait sur robchamow recalcule le seuil à 50 % de la nouvelle valeur. Le stop se déclencherait alors dès −50 % à partir de ce jour-là. Si la copie est conservée, il faut porter le stop à 5 % avant tout mouvement de fonds.
- Par l'API, le stop ne peut changer qu'avec un mouvement de fonds (« On edit, the stop-loss can only be changed together with a funds change »). Dans l'application, il se modifie seul.
- Bornes : 5 % à 95 % ; 40 % par défaut (aide eToro).

### 5.2 Route d'arrêt d'une copie (spec, NON appelée)

`POST /api/v2/trading/copy/close` (`closeCopyTradingViaPost`). `DELETE /api/v2/trading/copy` (`closeCopyTrading`) en est l'équivalent, avec les paramètres passés en query.

| Élément | Spécification |
|---|---|
| Corps | `{"mirrorID": <int>, "unregisterType": "Close", "clientRequestID": "<uuid>"}`. Désigner la copie par **un seul** des trois champs `mirrorID`, `parentCID` ou `parentUsername` |
| `unregisterType` | `Close` (**par défaut**) : « close all positions and withdraw the funds back to the main portfolio balance ». `Detach` : les positions deviennent des positions manuelles (« Keep All » dans l'app), ce qui entraîne des commissions de 1-2 $ à la clôture de chacune des ≈ 1 009 positions (03 §3.2) |
| `clientRequestID` | Clé d'idempotence optionnelle : renvoyer la même valeur ne relance pas l'opération |
| Réponse | 200 `{token}` = **simple accusé de réception**. « close completion is not pollable through this API ». Le suivi se fait par lecture : la copie passe en `mirrorStatusID = 2` / `pendingForClosure = true`, puis disparaît de `aggregate-portfolio` |
| Erreurs | 400 (champ manquant ou en double), 404 (copie inconnue ou déjà fermée), 429 (60 requêtes/min) |
| Droits | `etoro-public:real:write` ou `trade.real:write`, avec `x-real-money: true` |
| Le connecteur pourrait-il l'exécuter ? | **Oui techniquement.** `GET /api/v1/me` montre que le jeton porte `etoro-public:trade.real:write`, et la route est classée `mutatingRouteIds`. Elle passerait par `execute-write`, avec la confirmation obligatoire de l'outil. **Elle n'a pas été appelée.** Conforme à la mémoire « ordres eToro : un go explicite par ordre », il faudrait un go explicite de l'utilisateur pour chaque copie |
| Retrait partiel | `POST /api/v2/trading/copy` avec `mirrorID` et `amount` négatif. Déclenche une réallocation proportionnelle ; impossible de descendre sous le minimum de la copie (200 $ selon l'aide US) |

### 5.3 Marchés fermés, délai de règlement, contenu des copies

Contenu par marché (valeur, `/real/pnl` × symboles de `data/mirror_positions_2026-12-04.json`) :

| Copie | US | Europe | **Hong Kong / Tokyo** | Crypto (24 h/24, 7 j/7) | CFD |
|---|---|---|---|---|---|
| leandrool | ≈ 80 % | Londres (IB01) 8 %, Paris 4 %, Xetra 2 % | — | 6,4 % (89 positions) | — |
| FundManagerZech | 55 % | Paris 16 % | **HK 22,4 % (51 positions), Tokyo 2,2 %** | 5,0 % | **AUDUSD ×10 (marge 15 $, ≈ 150 $ d'exposition ; forex ouvert 24 h/24, 5 j/7)** |
| robchamow | 85 % | Paris 5 %, Milan 4 % | HK 1,8 % | 4,4 % | — |
| petelu | 1 % | **Oslo 46 %**, Londres 33 %, Xetra 19 % | — | 0,4 % | — |

Mécanique documentée par l'aide eToro (« Why can't I close my copy? ») :
- « When you stop copying a trader, we create orders to close all copied positions. »
- « If the markets of some of these positions are closed at that moment, the whole copy will remain in your Portfolio and show as 'Pending Close'. »
- « The orders to close the positions will execute as soon as the relevant markets reopen. »
- « The funds in the copy will move back to your available balance only once the entire copy has closed. »
- « You cannot cancel the closure while the copy is in 'Pending Close' status. »

Conséquences pratiques (heures d'hiver, UTC) :
- **Il n'existe aucun créneau où tout est ouvert pour Zech** : HK (01:30-08:00) et New York (14:30-21:00) ne se chevauchent pas. En arrêtant Zech pendant la séance US, 75 % de la copie est vendue tout de suite. Les 25 % de HK et Tokyo restent exposés une nuit et sont vendus à l'ouverture asiatique suivante. Les ≈ 1 700 $ ne reviennent en cash qu'à ce moment-là. Ce n'est pas un problème en espérance, seulement un délai d'environ 12 heures.
- **petelu** : Oslo ferme vers 15:20 UTC, donc arrêter entre **14:30 et 15:20 UTC** pour que New York, Oslo, Londres et Xetra soient ouverts ensemble (même fenêtre que 03).
- **leandrool et robchamow** : entre 14:30 et 16:30 UTC, tout est ouvert sauf la part HK de robchamow (1,8 %, vendue la nuit suivante).
- **La crypto se vend tout de suite. L'AUDUSD aussi**, en semaine.
- **Délai de règlement** : l'aide dit seulement que le produit va en « Cash Available ». Aucun délai de règlement n'est documenté pour réinvestir. Pour un retrait bancaire, **non trouvé**. Verdict : NON DÉMONTRÉ.
- **Réallocation en cours** : pendant une réallocation (jusqu'à 2 jours ouvrés selon l'aide US, 7 selon la page mondiale), on ne peut ni ajouter ni retirer de fonds, ni fermer une position isolée. L'aide ne dit pas si l'arrêt de la copie est bloqué. **Non démontré** ; si l'arrêt est refusé, réessayer le lendemain.

### 5.4 Procédure pas à pas dans l'application eToro (alternative à l'API)

À exécuter **seulement** si l'utilisateur décide l'option B (ou C) de 03. Une copie à la fois. Un jour ouvré, de préférence **entre 14:30 et 15:20 UTC** (15:30-16:20 à Paris en hiver).

1. Ouvrir **Portfolio** (Portefeuille) et toucher la ligne du trader copié (par exemple « petelu »).
2. Ouvrir le menu de la copie (roue dentée ou « … »), puis choisir **« Stop Copying »** (Arrêter la copie).
3. Dans la fenêtre de choix, prendre **« Sell All » / « Close all positions » (Tout vendre)**. **Jamais « Keep All » (Garder)** : les ≈ 200-530 positions deviendraient manuelles et chaque clôture coûterait 1-2 $ de commission.
4. Vérifier le montant affiché, puis confirmer.
5. Contrôler que la copie disparaît, ou affiche **« Pending Close »** s'il y a des positions HK ou Tokyo. Dans ce dernier cas, attendre l'ouverture asiatique suivante ; l'opération ne peut pas être annulée.
6. Une fois la copie fermée, vérifier que le **solde disponible (Cash Available)** a augmenté d'environ la valeur de la copie, moins ≈ 0,1-0,2 % de spread.
7. Recommencer pour chaque copie. Ordre suggéré :
   - petelu (fenêtre d'Oslo) ;
   - leandrool et robchamow ;
   - **FundManagerZech en dernier** : elle restera « Pending Close » jusqu'à la nuit.
8. Réinvestir ensuite selon 03 §4.1, avec un ordre et un go par ordre.

**Si une copie est conservée (option C)** :
- dans le même menu, choisir « Edit Copy » / « Modifier la copie », puis **Copy Stop Loss = 5 %** ;
- ne pas modifier robchamow par un ajout ou un retrait de fonds avant d'avoir changé son stop (§5.1).

Libellés exacts : l'aide US emploie « Sell All » / « Keep All » et la page CopyTrader « Stop copying », « Pause Copy », « Edit ». Les libellés de l'application française n'ont pas été vérifiés.

Pages d'aide eToro utilisées :
- https://www.etoro.com/en-us/help/copy-trading-and-smart-portfolios/how-do-i-stop-copying-someone-us/
- https://www.etoro.com/en-us/help/copy-trading-and-smart-portfolios/why-can-t-i-close-my-copy-us/
- https://www.etoro.com/help/copy-trading-and-smart-portfolios/what-is-copy-stop-loss-us/
- https://www.etoro.com/copytrader/how-it-works/
- https://www.etoro.com/en-us/help/copy-trading-and-smart-portfolios/what-are-the-investment-limits-for-copytrader-us/
- https://www.etoro.com/en-us/help/copy-trading-and-smart-portfolios/what-does-automatic-reallocation-mean-in-copytrader-us/
- https://www.etoro.com/en-us/help/copy-trading-and-smart-portfolios/how-do-i-remove-cash-from-a-copy-us/

## 6. Découverte : 9 copies déjà fermées

`trade/history` (3 085 trades clos) contient 3 004 trades copiés, appartenant à **9 copies déjà arrêtées** (`socialTradeId` = identifiant de la copie). Aucune ne correspond aux 4 copies actives. Fichier `closed_copies_from_history.json`.

| Copie (id) | Ouverture → dernière clôture | Trades | P&L net réalisé | `fees` (négatif = crédits) |
|---|---|---|---|---|
| 9403986 | 2024-05-28 → 2025-01-31 | 123 | +7,19 $ | −3,40 |
| 9424618 | 2024-06-05 → 2025-07-11 | 137 | +193,38 $ | −2,38 |
| 9739626 | 2024-10-15 → 2025-06-06 | 72 | −14,26 $ | −36,00 |
| 9933693 | 2024-12-11 → 2026-08-19 | 738 | +87,32 $ | +26,10 |
| 10134711 | 2025-02-08 → 2026-03-09 | 340 | −10,35 $ | +2,52 |
| 10161527 | 2025-02-18 → 2025-06-05 | 101 | −14,08 $ | −0,19 |
| 10567954 | 2025-07-07 → 2026-04-29 | 512 | +24,26 $ | −32,80 |
| 10567955 | 2025-07-07 → 2025-12-16 | 148 | −2,05 $ | −1,31 |
| 11090045 | 2026-01-08 → 2026-08-19 | 833 | −33,60 $ | −2,39 |
| **Total** | | 3 004 | **+237,81 $** | −49,85 |

Observations :
- Les copies 10567954 et 10567955 ont été ouvertes **à la même minute** que petelu : 3 copies lancées ensemble le 2025-07-07.
- Le lot d'ouverture de la copie 9933693 (2024-12-11) représentait ≈ 3 600 $ engagés, pour +87 $ réalisés en 20 mois.

Ce que cela montre :
- Le parcours complet de l'utilisateur en copy-trading compte **13 copies**, et non 4. Les 9 copies arrêtées ont rapporté **+238 $ réalisés au total**, sur des montants de plusieurs milliers de dollars.
- Leur coût d'opportunité contre l'indice n'est **pas calculable** : leurs dates de financement et de retrait ne sont pas exposées.
- Ce constat renforce le biais de sélection décrit par 01/02 : les 4 copies actuelles sont les **survivantes** d'un ensemble de 13.

Verdicts :
- « Les 4 copies actuelles sont un échantillon survivant » : **PLAUSIBLE → ROBUSTE** pour ce compte.
- Le montant investi dans les 9 copies fermées : **NON DÉMONTRÉ**. L'`initialInvestment` d'un trade copié n'est pas le versement de la copie.

## 7. Verdicts

| # | Affirmation | Verdict | Preuve |
|---|---|---|---|
| 1 | Versements initiaux, dates de départ et totaux des ajouts par copie | **ROBUSTE** (exact) | `/real/pnl`, recoupé par `aggregate-portfolio` |
| 2 | robchamow : un seul versement de 1 000 $, aucun ajout | **ROBUSTE** | `depositSummary = 0` |
| 3 | Ajouts de Zech et de leandrool en juin-septembre 2025 | **PLAUSIBLE** (fort) | lots, base du stop, cohérence du suivi |
| 4 | Retard de −501 $ contre URTH à flux identiques (−570 / −435 $) ; −482 € contre VWCE (−539 / −425 €) | **ROBUSTE** | §3.1 |
| 5 | Scénario « tout versé au début » (−1 800 $) | **RÉFUTÉ** | versements initiaux exacts |
| 6 | Coût de suivi copie / trader ≈ 0 à 2 %/an (robchamow −0,74 %/an exact) | **ROBUSTE** | §4 |
| 7 | « 8 pts inexpliqués » chez robchamow (04) | **RÉFUTÉ** (artefact de fenêtre) | §4 |
| 8 | Stop de robchamow = 500 $ (−59,7 %) ; 702 $ (03) | 500 $ **ROBUSTE** ; 702 $ **RÉFUTÉ** | 2 routes + spec + aide |
| 9 | Le stop est recalculé à chaque mouvement de fonds | **ROBUSTE** | spec `registerCopyTrading` + aide |
| 10 | `closeCopyTradingViaPost` en mode `Close` = mode par défaut, réalisable par le connecteur | **ROBUSTE** (spec + droit lu) ; non exécuté | §5.2 |
| 11 | Copie « Pending Close » jusqu'à la réouverture des marchés fermés ; argent rendu à la clôture complète | **ROBUSTE** (aide officielle) | §5.3 |
| 12 | Délai de règlement avant réinvestissement ou retrait | **NON DÉMONTRÉ** | non documenté |
| 13 | Taille minimale d'une position copiée ≈ 1 $ | **PLAUSIBLE** | relevé + aide US |

## 8. Ce qui n'est PAS démontré

- Les **dates exactes, à la seconde, des ajouts** de leandrool et de Zech, et leur répartition. Aucune route publique ne date chaque ajout à une copie. Les intervalles du §3 en tiennent compte.
- Les **frais de conversion EUR→USD** des dépôts sur le compte eToro.
- L'**heure de référence de la base du stop** (avant ou après l'exécution du lot) : un effet de moins de 1 %.
- Les gains quotidiens des traders sont calculés par eToro. Les gains mensuels de 01 et les fenêtres quotidiennes diffèrent légèrement par endroits : leandrool, octobre 2024 donne 0,0 % en mensuel contre +2,2 % du 4 au 31 octobre en quotidien. Effet nul sur 2025-2026.
- Les montants financés et les dates des **9 copies fermées**.

## 9. Fichiers de ce dossier

- `mirror_raw_fields_2026-12-04.json` — champs bruts par copie (`/real/pnl`), sans identifiant client.
- `lots_open_positions_2026-12-04.json` — lots d'ouverture (types 3 et 16) des positions encore ouvertes.
- `closed_copies_from_history.json` — les 9 copies fermées.
- `trader_daily_windows.json` — gains quotidiens des traders autour des dates de versement.
- `flows_xirr.py`, `extras.py` — calculs (lecture seule ; `backend/data/etoro/history.json` lu sans écriture).
- `results_flows_xirr.json` — résultats complets : scénarios, grilles, TWR, suivi.
