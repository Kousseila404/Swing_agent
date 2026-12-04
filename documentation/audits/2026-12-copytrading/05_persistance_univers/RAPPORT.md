# 05 · Persistance hors échantillon sur l'univers eToro (2026-12-04)

Agent 05. Lecture seule : aucun ordre, aucune route d'écriture, aucune donnée de l'utilisateur envoyée à l'extérieur (seuls des identifiants publics de traders et des tickers d'indices). Impôt ignoré (consigne). Tous les rendements sont en **USD** ; les comparaisons portent sur des écarts à MSCI World en USD, que la conversion en EUR ne modifie pas.

## Résumé (10 lignes)

1. **Univers** : 5 642 Popular Investors (sur 5 774 listés) et 5 552 traders non-PI copiés, issus des classements publics. Les séries **mensuelles** n'ont pu être téléchargées que pour **401 PI** (les plus anciens) : eToro limite l'accès à environ 200 requêtes par heure, avec un blocage d'une heure au-delà (§0).
2. **Gain brut, grand N** : le top quintile sur 3 ans (déc. 2021 → déc. 2024) a fait **+19 %** (médiane) sur les 23 mois suivants, contre **+31 % pour MSCI World**. Seuls **32 %** de ce quintile battent l'indice, contre 28 % pour l'ensemble des PI. La persistance passe surtout par les **perdants** qui restent perdants. Sur le haut du classement, l'effet est nul. Verdict **RÉFUTÉ** pour une sélection par le gain.
3. **Walk-forward mensuel** (33 à 50 cohortes trimestrielles, 2014-2026) : trier sur le gain ou le Sharpe (12, 24 ou 36 mois) ne donne **aucun écart significatif** (Q5−Q1 entre −3 et +7 %/an, |t| ≤ 1,5 ; une seule exception, une variante Sharpe winsorisée à t 2,4, isolée parmi 108 tests). Sur 24 mois, le top quintile y reste dans 18 % des cas, contre 20 % attendus par hasard.
4. **Seul signal : l'alpha sur 36 mois.** Q5−Q1 vaut **+8 %/an** (t 3,5 à 4,4), et ce résultat tient avec une coupure à 2024-11 et avec des rendements winsorisés. Mais il vient **entièrement des traders volatils**. Parmi les traders copiables (volatilité ≤ 30 %, soit un risk score ≤ 5), l'écart est de **−0,6 %/an (t −0,1)**. C'est aussi la zone la plus exposée au biais du survivant. Verdict **FRAGILE**, et **non applicable** aux 4 traders copiés.
5. **Règle « comme l'utilisateur »** (top-10 sur le gain à 24 mois, risque ≤ 5, levier faible) : **+1 à +3 pts/an par rapport à l'univers PI** (t ≤ 0,7 ; IC95 ≈ [−6 ; +11]). Verdict **NON DÉMONTRÉ**.
6. **Biais du survivant** : les PI survivants battent MSCI World de **+7 à +8 pts/an** en moyenne. Si 10 % d'entre eux disparaissaient chaque année en perdant tout, cet avantage serait effacé. Sa vraie valeur ne se mesure pas avec cette API.
7. **Shrinkage bayésien** : la dispersion « vraie » des alphas est d'environ 5 %/an (borne haute 6,6 %), et une hausse de 10 pts d'alpha passé ne prédit que ≈ +0,7 à +0,85 pt d'alpha futur (pente b ≈ 0,07-0,085). Pour les 4 traders, l'alpha futur attendu est **≈ +1 %/an** si l'univers est neutre, et **≈ −2 %/an** si l'univers est à −3 %. **P(battre MSCI World sur 2 ans) ≈ 45-54 %** (resp. 37-46 %). Empiriquement : 39-57 %.
8. La critique 3b de 04 (« tests sous-puissants ») est levée **pour l'univers**. La persistance exploitable par un copieur prudent n'est pas détectée, et un effet de plus de ≈ +8 %/an est exclu (IC95 de l'écart Q5−Q1 dans l'univers peu volatil).
9. **Conséquence pour la décision : aucun argument statistique pour garder une copie**. L'hypothèse alpha = 0 retenue par 03 et 04 est cohérente avec l'univers entier, et même légèrement optimiste une fois le biais du survivant intégré.
10. **Limites** : univers de survivants uniquement, statut PI et risk score historiques inconnus, 401 séries mensuelles seulement (et non 5 600), rendements côté trader (avant frictions de copie). Détail au §7.

## Tableau des verdicts

| # | Affirmation testée | Verdict | Chiffre clé |
|---|---|---|---|
| V1 | Le top quintile par gain passé bat l'univers ensuite | **RÉFUTÉ** | grand N : Q5 médiane +19 % contre Q4 +23 % (23 mois) ; mensuel : Q5−Q1 de −1 à +5 %/an, \|t\| ≤ 1,1 |
| V2 | Le top quintile par gain passé bat MSCI World ensuite | **RÉFUTÉ** (grand N) / **FRAGILE** (mensuel, survivants) | grand N : 32 % battent World (P2 → P34) ; mensuel : 51 % des membres du top quintile contre 50 % de l'univers |
| V3 | Persistance du Sharpe | **NON DÉMONTRÉ** | Q5−Q1 de +2 à +7 %/an, t ≤ 1,0 (1 test sur 18 à t 2,4, en winsorisé) |
| V4 | Persistance de l'alpha 36 mois, tous traders | **FRAGILE** | +8,3 %/an (t NW 4,4) ; tient à la coupure 2024-11 (+9,0, t 3,8) et en winsorisé (+6,4, t 3,7) ; environ 5 blocs indépendants de 2 ans ; Fama-MacBeth b = +0,085 (t 2,4) |
| V5 | Persistance de l'alpha chez les traders copiables (vol ≤ 30 %) | **NON DÉTECTÉE** | −0,6 %/an (t −0,1) ; coupure −1,0 ; winsorisé +2,7 (t 0,6) |
| V6 | La règle de l'utilisateur bat l'univers PI | **NON DÉMONTRÉ** | top-10 −univers : +1,0 à +3,3 pts/an, t 0,2-0,7 |
| V7 | La règle de l'utilisateur bat MSCI World | **FRAGILE** | +8,8 à +10 pts/an bruts (t ≈ 1,7) ; +3,7 si 10 %/an de disparitions à −50 % ; ≈ 0 si 20 %/an |
| V8 | L'alpha historique des 4 traders se prolongera | **RÉFUTÉ** dans sa forme forte (alpha stable) | pente b ≈ 0,07-0,085 au lieu de 1 ; alpha futur attendu ≈ +1 %/an (univers neutre) |

---

## 0. Données et méthode

| Élément | Source / appel | Fichier |
|---|---|---|
| Classement des PI (période LastTwoYears) | `GET www.etoro.com/sapi/rankings/rankings/?Period=LastTwoYears&popularInvestor=true`, découpé en tranches de gain car la pagination plafonne à 1 500 lignes ; 5 642 / 5 774 récupérés | `raw/rankings_pi_LastTwoYears.json` |
| Classements LastYear et CurrYear (PI + non-PI copiés) | même route, `Period=LastYear` / `CurrYear` | `raw/rankings_{pi,nonpi_copied}_{LastYear,CurrYear}.json` |
| Non-PI copiés (≥ 1 copieur) | même route, `popularInvestor=false&copiersmin=1` ; 4 803 / 5 748 (fonds et Smart Portfolios exclus de l'analyse) | `raw/rankings_nonpi_copied_LastTwoYears.json` |
| Gains mensuels | `GET www.etoro.com/sapi/userstats/gain/cid/{cid}/history`. C'est la même série que la route publique `/api/v1/user-info/people/{u}/gain` utilisée par 01 : la série de FundManagerZech est identique au centième. 398 PI téléchargés, plus 3 séries reprises de 01 (leandrool, Zech, robchamow) | `raw/gain/{cid}.json` |
| Indices | yfinance (ajusté des dividendes) : URTH = MSCI World en USD (ACWI avant 02/2012), ^IRX (taux sans risque), SPY, EURUSD | `calc/bench_monthly_px.csv` |

**Pourquoi ces routes plutôt que l'API publique via MCP.** `execute-read` renvoie chaque série dans le contexte de l'agent : environ 1,5 k tokens par trader, impossible pour des milliers de traders. Les routes `sapi` du site public donnent les mêmes données publiques sans authentification. Le décompte de 02 (« 595 PI actifs », API publique) correspond à un filtre plus strict : `copiersmin=50` donne 604 traders. Les 5 774 incluent tous les niveaux de PI, y compris ceux qui ont 0 copieur.

**Limite de débit.** À ≈ 2 requêtes/s, Cloudflare a renvoyé un 429 avec un `Retry-After` de 3 458 s. Il l'a refait après ≈ 200 requêtes à 1 req / 3 s. Le Retry-After a été respecté et le téléchargement arrêté à 401 séries : à ce rythme, l'univers complet demanderait ≈ 28 h. Le script reprend où il s'est arrêté grâce au cache (`python3 -I fetch_universe.py gain`). Les 401 séries ont été choisies par ordre d'ancienneté d'inscription, en privilégiant les comptes actifs avant déc. 2021. Ce sont donc les historiques **les plus longs**, et aussi **les plus fortement survivants**.

**Contrôles des définitions** (sur les séries mensuelles) :

| Champ | Fenêtre réelle | Concordance |
|---|---|---|
| `FiveYearGain` | 2021-12-01 → aujourd'hui | 99,7 % à < 1 pt (315 séries) |
| `TenYearGain` | 2016-12-01 → aujourd'hui | 100 % (146 séries) |
| `Gain` de la période LastYear | 2025-01-01 → aujourd'hui | 100 % à < 0,5 pt (374 séries) |
| `Gain` de la période CurrYear | 2026-01-01 → aujourd'hui | 100 % (395 séries) |

**Panel mensuel** :
- 1er mois (partiel) exclu, déc. 2026 exclu, rendement plancher −100 %.
- 62 mois-trader dépassent ±100 %. Une variante les borne à ±50 % (« winsor »).

**Éligibilité à une date de formation T** : L mois complets se terminant en T, dont au moins 2/3 de mois non nuls.

**Tests** :
- Portefeuilles calendar-time (Jegadeesh-Titman / Carhart) : formation à chaque fin de trimestre, quintiles et top-10 équipondérés, rebalancés chaque mois, détention H = 12 ou 24 mois, moyenne des cohortes actives.
- Erreurs-types Newey-West (retards = H) et block bootstrap (blocs de 12 mois).
- IC de Spearman sur les cohortes de décembre, matrices de transition, Fama-MacBeth.

Scripts : `fetch_universe.py`, `calc/{common,persistence,bign,eb,summarize,import_copied,fetch_bench}.py`. Résultats : `out/*.txt|json`.

---

## 1. Test « grand N » sur tout l'univers classé (≈ 11 000 comptes)

Sans série mensuelle, on reconstitue des sous-périodes calendaires à partir des champs de classement vérifiés au §0 :

| Sous-période | Fenêtre | Formule |
|---|---|---|
| P2 | déc. 2021 → déc. 2024 (37 mois) | (1+Five)/(1+LastYear) − 1 |
| P3 | année 2025 | (1+LastYear)/(1+CurrYear) − 1 |
| P4 | 2026 à date (11 mois) | CurrYear |
| P34 | 2025-01 → 2026-12-04 (23 mois) | LastYear |

Ce test couvre deux cohortes, chacune avec des milliers de traders. Les rendements ne sont **pas ajustés du bêta** : seule la stratification par risk score actuel en tient compte. Source : `calc/bign.py` → `out/bign.txt`.

**(b) Classement sur P2 (37 mois) → résultat sur P34 (23 mois). MSCI World = +30,8 %.**

| Quintile passé | PI : n | PI : gain passé (méd.) | PI : résultat moyen | PI : résultat médian | PI : % battant World | non-PI copiés : résultat médian | non-PI copiés : % battant World |
|---|---|---|---|---|---|---|---|
| Q1 (pires) | 649 | −35 % | +12,2 % | +13,5 % | 24,8 % | −15,2 % | 11,5 % |
| Q2 | 648 | −7 % | +14,9 % | +17,1 % | 25,6 % | +1,9 % | 14,7 % |
| Q3 | 649 | +8 % | +16,6 % | +19,8 % | 25,0 % | +8,1 % | 14,0 % |
| Q4 | 648 | +24 % | +20,8 % | +22,6 % | 32,7 % | +12,1 % | 20,3 % |
| **Q5 (meilleurs)** | 649 | +55 % | **+18,9 %** | **+19,4 %** | **31,9 %** | +5,7 % | 25,0 % |
| Top-10 par gain | 10 | — | +3,9 % | +14,1 % | 10 % | −51 % | 0 % |
| Tous | 3 243 / 2 039 | — | +16,7 % | +18,8 % | 28,0 % | +3,1 % | 17,1 % |

IC de Spearman et transitions, par univers et par test :

| Univers / test | IC de Spearman | IC95 | Q5 → Q5 | Q1 → Q1 |
|---|---|---|---|---|
| PI, test (b) | +0,10 | [+0,06 ; +0,13] | 24 % | 30 % |
| Non-PI copiés, test (b) | +0,19 | — | 28 % | 33 % |
| PI, test (c) : 2025 → 2026 | +0,26 | — | 29 % | **50 %** |

Dans le test (c), le top quintile a une médiane de **+1,5 %**, contre **+7,8 %** pour MSCI World ; 32 % de ses membres battent l'indice. Les IC95 sont calculés par bootstrap sur les traders. Ils **ignorent le choc commun**, puisqu'il n'y a qu'une cohorte : leur largeur réelle est bien supérieure.

**Lecture** :
- L'IC positif vient presque entièrement du **bas** du classement : les pires restent les pires (Q1 → Q1 de 30 à 59 %). Au sommet, Q5 ne fait pas mieux que Q4, et le top-10 par gain est le pire groupe : ce sont des « billets de loterie » qui se retournent.
- L'IC (c) augmente avec le risque : +0,16 au risk score 3-4, +0,50 au risk score 6. Entre deux années haussières (2025 et 2026), une partie de cette « persistance » est celle du **bêta**, pas de la compétence.
- **Pour un copieur, ce qui compte est le haut du classement, et il ne bat pas l'indice.** Seuls 28 % des PI ont battu MSCI World sur 2025-2026 (17 % des non-PI copiés).

**Les 4 traders copiés dans ce test** :

| Trader | P2 (percentile) | P34 | P3 2025 (percentile) | P4 2026 |
|---|---|---|---|---|
| leandrool | +80 % (95e) | +16 % | +21 % (54e) | −4 % |
| FundManagerZech | +33 % (79e) | +28 % | +21 % (55e) | +6 % |
| robchamow | +103 % (97e) | +16 % | +21 % (55e) | −4 % |
| petelu | +139 % (98e) | +101 % | +98 % (99e) | +2 % |

Trois des quatre étaient dans le top quintile de P2, et trois sur quatre ont fait moins que World (+30,8 %) sur P34. Seul petelu a fait mieux, grâce au pari défense de 2025 (01).

---

## 2. Walk-forward mensuel (401 PI, formations 2014-2026)

Le panel compte 401 traders. Le nombre de traders ayant une donnée en décembre passe de 128 en 2014 à 401 en 2025. Chaque cohorte trimestrielle compte en médiane 106 à 146 traders éligibles. Les résultats sont des pts/an ; le t est Newey-West.

| Tri | L | H | Q5−Q1 base | TOP10−univers base | Q5−Q1 coupure 2024-11 | TOP10−univers coupure | Q5−Q1 winsor | Q5 − World |
|---|---|---|---|---|---|---|---|---|
| gain | 12 | 12 | +4,7 (t 0,7) | +8,9 (1,5) | +4,7 (0,6) | +11,0 (1,7) | +4,3 (1,0) | +8,3 (1,4) |
| gain | 24 | 24 | +1,9 (0,2) | +3,4 (0,9) | +1,1 (0,1) | +2,0 (0,5) | +6,9 (1,0) | +8,8 (1,8) |
| gain | 36 | 24 | +4,6 (1,1) | +3,7 (1,1) | +4,2 (0,8) | +3,1 (0,8) | +3,4 (1,2) | +9,4 (1,8) |
| sharpe | 12 | 12 | +4,8 (0,9) | +0,4 (0,1) | +5,3 (0,8) | −0,2 (−0,1) | +8,4 (2,4) | +7,5 (2,1) |
| sharpe | 24 | 24 | +6,5 (1,0) | +3,0 (0,6) | +6,1 (0,8) | +2,4 (0,4) | +8,2 (1,5) | +9,3 (1,9) |
| sharpe | 36 | 24 | +4,3 (0,9) | −1,8 (−0,7) | +3,1 (0,6) | −3,0 (−0,9) | +4,1 (1,3) | +6,5 (1,4) |
| alpha | 12 | 12 | +6,7 (1,5) | +11,0 (1,9) | +7,0 (1,4) | +12,7 (2,0) | +5,4 (1,4) | +11,4 (1,7) |
| alpha | 24 | 24 | +9,1 (1,2) | +11,4 (2,3) | +9,5 (1,0) | +12,2 (2,0) | +9,3 (1,6) | +12,3 (2,3) |
| **alpha** | **36** | **24** | **+9,1 (3,5)** | +12,5 (1,9) | +9,6 (3,0) | +14,4 (1,7) | +6,3 (2,8) | +12,8 (2,1) |

Le tableau complet (18 combinaisons × 3 variantes) est dans `out/summary_calendar.md`. Sur les 108 écarts testés, 10 ont |t| > 2, **tous sur le tri par alpha** (sauf un Sharpe winsorisé).

**IC de Spearman moyen** sur les cohortes de décembre (8 à 11 cohortes) :
- gain → gain futur : entre −0,03 et +0,06 (|t| ≤ 0,8) ;
- Sharpe : +0,04 à +0,10 (t ≤ 1,6) ;
- alpha 36 mois → alpha 24 mois : +0,065 (t 1,6).

**Transitions** (cohortes de décembre, toutes regroupées) :

| Critère | Q5 → Q5 | Q5 → Q1 | Q1 → Q1 | Lecture |
|---|---|---|---|---|
| gain 24 → 24 mois | **18,3 %** | 23,1 % | 23,3 % | aucune persistance (20 % = hasard) |
| gain 12 → 12 mois | 27,9 % | 23,3 % | 32,2 % | les extrêmes restent aux extrêmes : c'est la **volatilité** qui persiste, pas le rang |
| alpha 36 → 24 mois | 26,8 % | 15,5 % | 26,0 % | légère persistance |
| Sharpe 24 → 24 mois | 19,5 % | 21,1 % | 30,4 % | rien en haut |

**Le top quintile (gain 24 mois) contre MSCI World, par cohorte annuelle** : en moyenne, **51 %** de ses membres battent l'indice sur 12 ou 24 mois, contre **50 %** pour l'univers. Sélectionner sur le gain n'apporte rien.

### 2.1 Le signal alpha (36 mois → 24 mois) se décompose

| Portefeuille (alpha 36 m, H = 24) | Tous : vs World | Tous : alpha | Tous : bêta | Vol ≤ 30 % : vs World | Vol ≤ 30 % : alpha | Vol ≤ 30 % : bêta |
|---|---|---|---|---|---|---|
| Q1 | +3,7 | +2,4 | 1,12 | +5,3 | +7,3 | 0,82 |
| Q5 | +12,8 | +10,7 | 1,20 | +6,1 | +6,7 | 0,95 |
| TOP10 | +19,1 | +15,7 | 1,33 | +5,5 | +6,2 | 0,93 |
| Univers | +6,6 | +6,0 | 1,06 | +3,6 | +4,8 | 0,89 |
| **Alpha CAPM de Q5−Q1** | **+8,3 %/an (t 4,4)** | | | **−0,6 %/an (t −0,1)** | | |

Le sous-univers peu volatil (vol ≤ 30 %) compte 68 traders éligibles en médiane. Source : `out/persistence_pi.txt`, § « Signal alpha ».

**Verdict FRAGILE pour le signal « tous traders »**, pour trois raisons :
- 122 mois avec des fenêtres de 24 mois qui se recouvrent, soit environ 5 périodes indépendantes : le Newey-West est peu fiable avec si peu de blocs.
- Le signal est porté par les traders **volatils** (bêta 1,2-1,3, vol > 30 %), qui sont justement ceux dont les ratés disparaissent de l'univers (§4).
- Il passe de +8,3 à +6,4 %/an une fois les mois extrêmes bornés.

**Pour la question posée (copier un trader au risque ≤ 5), il n'y a pas de persistance mesurable.** L'IC95 de l'écart dans l'univers peu volatil (se ≈ 4,3 pts) exclut un effet supérieur à ≈ +8 %/an.

---

## 3. Règle « choisir comme l'utilisateur »

Règle testée :
- à chaque fin de trimestre, garder les traders dont la **volatilité 24 mois ≤ 29,5 %**. C'est le proxy du risk score ≤ 5, car le risk score historique n'existe pas. Le seuil est calibré sur le risk score actuel (exactitude équilibrée 80 % ; volatilité médiane par risk score : 3 → 14 %, 4 → 18 %, 5 → 27 %, 6 → 41 %, 7 → 49 %) ;
- variante « levier faible » : LowLeveragePct ≥ 90 % et HighLeveragePct = 0. C'est la valeur **actuelle**, donc avec un look-ahead léger ;
- prendre le **top-4 / top-10 par gain sur 24 mois** et les détenir 12 ou 24 mois en équipondéré.

| Variante | H | TOP10 vs World (t) | Univers vs World | **TOP10 − univers** (t, IC95 bootstrap) | TOP4 − univers (t) |
|---|---|---|---|---|---|
| vol ≤ 29,5 % | 12 | +8,8 (1,7) | +7,8 | **+1,0 (0,2) [−7,3 ; +9,2]** | +1,2 (0,2) |
| vol ≤ 29,5 % | 24 | +9,0 (1,7) | +6,7 | **+2,3 (0,5) [−5,7 ; +10,3]** | +2,6 (0,4) |
| + levier faible (actuel) | 24 | +10,0 (1,9) | +6,7 | +3,3 (0,7) [−4,9 ; +11,0] | +3,9 (0,7) |
| idem, coupure 2024-11 | 24 | +8,6 (1,3) | +7,0 | +1,3 (0,2) [−8,4 ; +9,9] | +2,2 (0,3) |
| idem, winsor ±50 % | 24 | +9,9 (1,8) | +4,5 | +5,4 (1,2) [−1,5 ; +12,5] | +6,1 (1,2) |
| sans filtre de risque | 24 | +10,1 (1,9) | +6,7 | +3,4 (0,9) [−2,7 ; +9,1] | +2,5 (0,6) |

Sur les cohortes de décembre, le TOP10 avec vol ≤ 29,5 % fait mieux que World sur 24 mois dans **5 cohortes sur 9** (médiane +3,9 %). Les écarts vont de −25 % à +143 % selon la cohorte.

**Lecture** :
- Le gain par rapport à l'univers PI n'est pas significatif.
- Le gain par rapport à World (+9 pts/an) est **du même ordre que l'avance de l'univers survivant lui-même** (+7 à +8 pts/an), qui est précisément l'artefact décrit au §4.
- Au 2023-12, date de choix de l'utilisateur, les 4 traders étaient aux percentiles de gain 24 mois suivants : leandrool 84, Zech 77, robchamow 96, petelu 98 (sur 302). Leur volatilité allait de 18 à 25 %.

---

## 4. Biais du survivant : sens et bornes

**Ce que l'univers exclut** :
- les comptes fermés ou liquidés ;
- les PI qui ont perdu leur statut. Ils peuvent apparaître dans l'univers « non-PI copiés » s'ils sont encore actifs, ce qui en fait un contrôle partiel ;
- tous les comptes sans activité depuis déc. 2024, puisque le classement LastTwoYears ne les liste pas.

L'univers est aussi défini par le **statut PI actuel**, qui dépend de la performance de 2025-2026.

**Sens du biais** :
1. **Niveau** : les rendements futurs de toutes les cohortes sont surestimés, puisque les morts ont des rendements très négatifs. D'où l'avance de +7 à +8 pts/an de l'univers PI sur MSCI World. Les études sans survivants trouvent ≈ 0 ou moins (Dorfleitner 2018, BSW 2010 ; voir 02).
2. **Persistance du haut** : surestimée. Un ancien gagnant qui s'effondre perd son statut et sort de l'échantillon ; l'effet est plus fort pour les traders volatils.
3. **Persistance du bas** : sous-estimée. Un perdant n'est encore là que s'il s'est redressé. L'effet net sur Q5−Q1 est ambigu, mais **le top contre l'indice est surestimé**.
4. **Statut PI actuel** : il gonfle les détentions 2025-2026. La coupure 2024-11 (variante `--cutoff`) ne change presque rien (§2 et §3), donc ce canal est secondaire.

**Borne par simulation.** On réinjecte des « morts » dans chaque cohorte : chaque membre disparaît selon un taux annuel h, uniforme ou proportionnel au rang de volatilité ; il subit une perte X le mois de sa mort, puis sort du portefeuille. Tri sur le gain 24 mois, H = 12 ; résultats en pts/an contre World.

| h/an | X | Profil | Univers | Q5 | TOP10 | Règle (top-10, vol ≤ 29,5 %) |
|---|---|---|---|---|---|---|
| 0 | — | — | +7,8 | +8,9 | +11,8 | +8,8 |
| 5 % | −50 % | uniforme | +5,2 | +6,4 | +9,5 | +6,3 |
| 10 % | −50 % | uniforme | +2,5 | +3,7 | +6,9 | +3,7 |
| 10 % | −100 % | uniforme | −2,7 | −1,3 | +2,0 | −1,2 |
| 10 % | −50 % | ∝ volatilité | +2,3 | +2,1 | +3,9 | +4,6 |
| 20 % | −50 % | ∝ volatilité | −3,8 | −5,4 | −5,1 | +0,4 |
| 20 % | −100 % | ∝ volatilité | −15,0 | −19,2 | −21,6 | −7,6 |

Sur le signal alpha 36 → 24 mois, Q5−Q1 passe de +9,1 à +7,7 (h 10 % ∝ vol) puis à +4,0 (h 20 %, X −100 %). **Le seuil de rentabilité** est atteint quand 10 % des traders disparaissent chaque année en perdant tout, ou 20 % en perdant la moitié : l'avance de l'univers sur l'indice est alors nulle. La règle de l'utilisateur résiste un peu mieux, car elle privilégie les traders peu volatils. Mais **son avance sur l'univers (+1 à +3 pts) reste non significative dans tous les cas**.

**Ce qui n'est pas mesurable** : le vrai taux de disparition des PI. L'API ne fournit ni les comptes fermés, ni l'historique des statuts. Le champ `LastActivity` ne sert pas : 99,5 % des comptes sont « actifs » en déc. 2026, car il date la dernière valorisation et non le dernier trade. Les comptes à ≥ 5 ans d'historique du panel mensuel ont survécu 5 à 15 ans : ils sont le cas **le plus** biaisé.

---

## 5. Shrinkage bayésien : alpha attendu à l'avenir pour les 4 traders

Source : `calc/eb.py` → `out/eb.txt`, `out/eb.json`, `out/eb_oos_pairs.csv`.

**A. Prior « in-sample »** (320 PI avec ≥ 36 mois, alpha CAPM contre MSCI World) :
- alpha médian +5,3 %/an ; écart-type brut 20,9 % ; erreur-type médiane 9,9 % ;
- maximum de vraisemblance a_i ~ N(μ, τ² + se_i²) : μ = +2,7 %, **τ = 5,3 %** (borne haute 95 % : 6,6 %). La dispersion réelle des compétences ne représente donc que ≈ 22 % de la dispersion observée ;
- 5,6 % des PI ont t > 2, contre 2,3 % attendus par hasard ; 0,3 % ont t > 3. Un léger excès, compatible avec la survie.

**B/C. Hors échantillon** (856 paires « passé ≥ 36 mois → 24 mois suivants », 8 cohortes de décembre 2016-2023) :
- alpha futur moyen +4,8 %, médiane +1,0 % ; 50,6 % battent World sur 24 mois ;
- **pente de persistance** : b = +0,085 (Fama-MacBeth, t 2,4) ; b = +0,070 en régression groupée (se 0,048). Un point d'alpha passé ne se retrouve qu'à **7 à 8,5 %** dans l'alpha futur. Le modèle « alpha stable » (shrinkage classique) supposerait un poids de 30 à 50 % : il **surestime** la persistance d'un facteur 4 à 6 ;
- **déciles du t passé** : l'alpha futur est en U inversé. Le décile 10 (t médian 2,26, celui de Zech) a l'alpha futur le **plus faible** après le décile 1 (−2,2 %/an) et ne bat World que dans 31 % des cas.

**D. Résultats par trader.** Alpha annuel en USD, avant frictions de copie, et IC90. L'alpha passé est calculé sur tout l'historique jusqu'en 2026-11 et recoupe 01. P(battre World sur 2 ans) suppose une prime de marché de 5 % (σ 16 %), le bêta et la tracking error du trader.

| Trader | Alpha passé (t) | Bêta / TE | **Alpha futur attendu C0 : univers neutre** [IC90] | Cm3 : univers −3 %/an | C : univers survivant (borne haute) | EB « alpha stable », prior centré sur 0 (borne haute) | **P(> World, 2 ans)** C0 / Cm3 / C | Empirique (t passé ±0,5) |
|---|---|---|---|---|---|---|---|---|
| leandrool | +9,0 % (1,72) | 1,12 / 13 % | **+0,6 %** [−8,3 ; +9,5] | −2,4 % | +5,5 % | +4,6 % [−1,6 ; +10,8] | **54 % / 43 % / 71 %** | 47 % (n 142) |
| FundManagerZech | +12,0 % (2,20) | 0,43 / 17 % | **+0,8 %** [−8,0 ; +9,7] | −2,2 % | +5,6 % | +5,8 % [−0,5 ; +12,3] | **45 % / 37 % / 57 %** | 39 % (n 85) |
| robchamow | +8,0 % (1,38) | 0,95 / 14 % | **+0,6 %** [−8,3 ; +9,4] | −2,4 % | +5,4 % | +3,6 % [−2,8 ; +10,2] | **51 % / 41 % / 67 %** | 57 % (n 206) |
| petelu | +17,2 % (1,97) | 1,03 / 22 % | **+1,2 %** [−7,7 ; +10,1] | −1,8 % | +6,0 % | +4,7 % [−2,8 ; +12,5] | **53 % / 46 % / 65 %** | 46 % (n 111) |

Avec 0,5 pt/an de frictions de copie (04), ces probabilités baissent de 1 à 2 pts. Une prime de 3 % ou 7 % ne les déplace que de ±3 pts, sauf pour Zech : avec un bêta de 0,43, il perd du terrain sur World quand le marché monte (40 % à prime 3 %, 34 % à 7 %, en Cm3).

**Comment lire ces variantes** :
- **C0** est l'estimation centrale. Elle conserve la persistance mesurée (pente b), mais recentre l'univers sur un alpha futur moyen de 0 au lieu des +4,8 % des survivants, conformément aux études sans survivants. **Cm3** reprend l'ordre de grandeur net de frais de Dorfleitner (2018) et BSW (2010).
- **C** reprend l'alpha futur moyen des survivants tel quel. C'est la borne haute, impossible à atteindre en pratique.
- **EB « alpha stable »** (A, A0, B dans `out/eb.txt`) suppose que l'alpha ne varie pas. Le §5 B/C montre que c'est faux : ces chiffres sont des **plafonds**.
- **Aucune des 4 probabilités centrales ne dépasse 54 %.** C'est un pile ou face, avant frictions, et avec un risque de suivi de 13 à 22 %/an qui n'est pas rémunéré.

**Verdict V8** : « l'alpha passé se prolonge » est **RÉFUTÉ** dans sa forme forte. L'alpha futur attendu de chacun des 4 est de **0 à +1 %/an** (IC90 ≈ ±9 pts), et **négatif** si l'univers sans survivants est à −3 %. **Aucun des 4 n'a une probabilité de battre MSCI World sur 2 ans nettement supérieure à 50 %.**

---

## 6. Conséquences pour la recherche copy-trading

- **Critique 3b de 04** (« persistance non démontrée, tests sous-puissants ») : la puissance est désormais celle de l'univers, avec 33 à 50 cohortes et des milliers de traders. La persistance utile au copieur (haut du classement, traders peu risqués) **n'est pas détectée**, et un effet supérieur à ≈ +8 %/an est exclu. Il ne reste qu'un signal alpha chez les traders volatils, fragile et inutilisable pour un profil DD ≤ 25 %.
- L'hypothèse **alpha = 0** de 03 et 04 est **confirmée, et même un peu optimiste**. Le scénario central de ce rapport (C0) donne +0,6 à +1,2 %/an avant frictions, ce qui est dans le bruit ; Cm3 donne −2 %/an.
- La recommandation B (arrêter les copies et appliquer ADR-024 au compte total) **sort renforcée**, sans changer de nature. Garder une copie reste un choix de préférence, pas un pari à espérance positive démontrée.

## 7. Limites : ce que l'API ne fournit pas

| Manque | Conséquence | Traitement ici |
|---|---|---|
| **Traders disparus** : comptes fermés, liquidés ou inactifs depuis plus de 2 ans, absents des classements | biais du survivant : le niveau de l'univers et la persistance du haut (traders volatils) sont surestimés | borne par simulation (§4), univers non-PI copiés (§1), coupure 2024-11 |
| **Statut PI historique** : l'univers est défini par le statut d'aujourd'hui | sélection sur 2025-2026 | coupure 2024-11 : résultats quasi inchangés |
| **Risk score, levier, copieurs et AUM historiques** : seulement la valeur actuelle | la règle de l'utilisateur ne peut pas être reproduite exactement à la date de choix | proxy volatilité calibré (exactitude 80 %) ; levier actuel (look-ahead signalé) |
| **Rendement des copieurs** : `copiersGain` n'est pas alimenté (01), le gain publié est pondéré dans le temps côté trader | rendements avant frictions de copie et sans l'effet calendrier des versements (01 : −511 à −1 800 $) | variante −0,5 pt/an |
| **Méthode de calcul du gain eToro** (dividendes, frais de détention) | inconnue mais commune à tous, donc neutre pour les classements, pas pour le niveau contre l'indice | — |
| **Séries mensuelles** : limite Cloudflare ≈ 200 requêtes/h | 401 séries (PI les plus anciens) au lieu de 5 642 ; ce panel est le plus survivant | grand N par champs de classement (§1) ; script de reprise avec cache |
| **Pagination** des classements plafonnée à 1 500 lignes | 2 à 16 % de comptes manquants selon la période (tranches frontières) | découpage par tranches de gain |
| **Ajustement du risque du grand N** | pas de bêta individuel sans série mensuelle | stratification par risk score actuel |
| **Puissance du signal alpha** | ≈ 5 périodes indépendantes de 2 ans | verdict FRAGILE, pas ROBUSTE |

## 8. Fichiers

- `fetch_universe.py` : téléchargement (classements découpés, gains mensuels avec cache, respect de Retry-After).
- `raw/` : classements (PI et non-PI ; LastTwoYears, LastYear, CurrYear), `raw/gain/*.json` (401 séries mensuelles), journaux.
- `calc/common.py` : panel, indices, CAPM, Newey-West, block bootstrap.
- `calc/persistence.py` : calendar-time, IC, transitions, règle de l'utilisateur, simulation des survivants, décomposition du signal alpha (`--cutoff 2024-11`, `--winsor`).
- `calc/bign.py` : test grand N à partir des champs de classement.
- `calc/eb.py` : prior empirique, prévision hors échantillon, probabilités par trader.
- `calc/summarize.py` → `out/summary_calendar.md` ; `calc/import_copied.py` (séries de 01) ; `calc/fetch_bench.py`.
- `out/` : toutes les sorties texte et JSON.
