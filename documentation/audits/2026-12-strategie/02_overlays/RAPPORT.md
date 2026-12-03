# 02 — Overlays de contrôle du risque dynamique (rapport)

> Statut : PRÉ-ENREGISTREMENT écrit le 2026-12-02 avant tout backtest de stratégie
> (seule la construction des séries de données a été vérifiée). Les résultats viennent ensuite.

## 1. Question et critères écrits d'avance

**Question.** Une règle mathématique de gestion dynamique de l'exposition actions permet-elle,
hors échantillon et nette de coûts, de conversion EUR/USD et d'impôt (PFU 30 % en CTO), de tenir
le drawdown sous −25 % en perdant moins de rendement qu'une allocation statique actions/sûr de
même volatilité réalisée ? Deux poches (précision utilisateur) : **poche long terme** (5-10 ans+,
cœur de l'étude) et **poche mariage** (fin 2028, ≈ 24 mois : CPPI/plancher vs monétaire).

**Règles et paramètres fixés avant test (valeurs de la littérature, aucune grille) :**

Poche long terme — actif risqué = marché actions US (CRSP VW, proxy VTI/SPY), vu en EUR non couvert.

| # | Règle | Paramètres figés | Actif de repli |
|---|---|---|---|
| R0 | Buy & hold (référence) | 100 % actions | — |
| V2 | Faber MM 10 mois | indice TR > MM10 mois à la fin du mois → 100 % actions, sinon 0 % | T-bills USD |
| V3 | MM 200 jours (signal ADR-022) | indice TR quotidien > MM200 en fin de mois | T-bills USD |
| V4 | Momentum absolu 12 mois (TSMOM) | rendement 12 m actions > rendement 12 m T-bills | T-bills USD |
| V5 | Volatility targeting | w = min(1 ; 12 % / vol réalisée du mois précédent, quotidienne annualisée) ; bande de non-transaction 5 pts | T-bills USD |
| V6-V9 | V2-V5 avec repli en **monétaire EUR** (conversion 0,5 % à chaque bascule) | idem | Monétaire EUR (taux 3 mois DE/€) |
| V10 | Dual momentum GEM (Antonacci) | si 12 m US > 12 m T-bills : le meilleur 12 m entre US et hors-US ; sinon obligations | Trésor US 10 ans |
| V11 | TIPP / contrôle du drawdown (Grossman-Zhou) | plancher = 80 % du plus haut historique du portefeuille, multiplicateur 3, plafond 100 %, bande 5 pts | Monétaire EUR |
| V12 | Régime ADR-022 | 70 % cœur + 30 % décile momentum haut ; si MM200 baissière → 100 % cœur | (reste 100 % actions) |

Références (non comptées comme tests) : B&H ; **allocation statique de même volatilité réalisée**
(actions + même actif de repli que la règle, rebalancement annuel en janvier, poids résolu ex post
pour égaliser la volatilité — c'est un étalon, pas une stratégie) ; pour V12 : 70/30 sans régime.

Poche mariage — 24 mois, somme unique, objectif en EUR :

| # | Règle | Paramètres figés |
|---|---|---|
| W1 | CPPI plancher 100 % du capital à 24 mois | plancher actualisé au taux 3 mois €, m = 4, risqué = actions US en EUR, sûr = monétaire EUR, révision mensuelle, bande 5 pts |
| W2 | CPPI plancher 90 % | idem |

Références : 100 % monétaire EUR ; statique 20/80 actions/monétaire ; 100 % actions ; statique de même vol.

**Nombre de tests : 11 règles long terme (V2-V12) + 2 règles mariage = 13.** Correction de Holm
sur les 11 p-values long terme (bootstrap par blocs de 12 mois de l'écart mensuel règle − statique
de même vol).

**Critères de succès (poche long terme) — une règle est « retenue » si TOUS sont vrais :**
- C1 : drawdown maximal (mensuel, EUR, net) > −25 % sur l'échantillon complet ;
- C2 : CAGR net après liquidation ≥ CAGR de la statique de même volatilité (et « supérieure »
  seulement si p de Holm < 0,05) ;
- C3 : CAGR ≥ statique de même vol dans au moins 4 des 6 sous-périodes (1972-79, 80-89, 90-99,
  2000-09, 2010-19, 2020-25) ;
- C4 : sur la période post-publication de la règle, écart vs statique de même vol ≥ −1 pt/an ;
- C5 : ≤ 4 transactions/an en moyenne (exécution manuelle sur eToro).
**Échec franc** : C1 ou C2 non tenus. Si aucune règle ne passe → la recommandation est la
statique. **V12 (ADR-022)** est réfutée comme contrôle de risque si son drawdown max reste
≤ −40 % (≈ celui du buy & hold).

**Critères poche mariage — un CPPI n'est utile que si :** (a) P(valeur finale nette < plancher)
≤ 2 % sur toutes les fenêtres de 24 mois ; (b) gain moyen vs monétaire EUR ≥ +1 pt/an net ;
(c) pire fenêtre ≥ plancher − 3 pts. Sinon : monétaire (ou obligations courtes tenues à échéance).

---

## Verdict en une phrase

**Non.** Aucune des 11 règles dynamiques ne tient −25 % *et* ne bat la statique de même volatilité
une fois le PFU payé. Hors impôt, les meilleures règles de tendance gagnaient au mieux +0,5 à
+0,8 pt/an (non significatif). En compte-titres, chaque sortie vers le monétaire déclenche l'impôt
sur la plus-value, ce qui leur coûte environ 1,5 pt/an. Le plus simple l'emporte : une allocation
**statique ≈ 40 % actions / 60 % monétaire EUR** pour la poche long terme, et **le monétaire EUR
(10 % actions au plus)** pour la poche mariage. Le CPPI n'apporte rien à 2 ans.

## 2. Données et méthode

**Séries mensuelles, 1972-01 → 2025-12 (54 ans)** ; GEM sur 1976-2025 (le hors-US commence en 1975).
Scripts : `data.py` (panel), `engine.py` (simulateur fiscal), `rules.py` (règles), `run_lt.py`
(poche long terme), `analyses.py` (A frontière statique, B trajectoires avec apports, C poche
mariage, E coûts/impôt), `crash.py` (krachs en quotidien), `world_check.py` (proxy monde).
Données dans le cache partagé `strategie_data/` (rien dans le repo).

| Série | Source | Usage |
|---|---|---|
| Actions US, total return | Ken French, Mkt-RF + RF (CRSP VW), mensuel 1926+ et quotidien | actif risqué (proxy CSPX) ; corrélation mensuelle 0,987 avec SPY 1993-2026 |
| Actions hors US | Ken French, International Indices `Ind_all` (VW, USD), 1975-2025 | GEM, proxy monde |
| Décile momentum haut | Ken French, 10 portefeuilles Prior 12-2 (VW) | satellite ADR-022 (proxy) |
| T-bills USD | Ken French RF | repli USD |
| Trésor US 10 ans | FRED GS10 → obligation au pair reconstituée | GEM |
| Monétaire EUR | FRED IR3TIB01DEM156N (3 mois DE puis zone €) | repli EUR (proxy XEON) |
| Bund 10 ans | FRED IRLTLT01DEM156N → obligation reconstituée | frontière statique |
| EUR/USD fin de mois | OECD CCUSSP01DEM650N (EUR synthétique) < 1999, FRED DEXUSEU ≥ 1999 | conversion en EUR |
| MM200 quotidienne, vol 1 mois | Ken French quotidien | V3/V7, V5/V9 |
| Rendement du dividende | Shiller ie_data | séparer revenu et prix |

**Simulateur** (`engine.py`), identique pour toutes les règles et références :
- décision à la clôture de fin de mois, appliquée au mois suivant : pas de look-ahead ;
- coûts : 0,15 % par côté ; 0,5 % de conversion EUR↔USD selon la devise de cotation (CSPX en USD :
  oui ; XEON, VWCE : non) ; TER par support ;
- fiscalité : **PFU 31,4 %** (taux 2026, information de l'agent implémentation) sur les plus-values
  nettes de l'année, calculées en EUR au PMP, moins-values reportées, impôt prélevé le 31/12 ;
- supports **capitalisants** (CSPX, VWCE, XEON) : pas d'impôt annuel, seulement la retenue de 15 %
  au niveau du fonds sur les dividendes US ;
- liquidation finale : impôt sur la plus-value latente plus conversion. **CAGR_liq** = ce que
  l'investisseur touche réellement ;
- deux mesures du risque :
  - **valeur liquidative après impôt latent** (« DD liq. », mesure principale) ;
  - **valeur affichée chez le courtier** (« DD aff. », avant impôt latent). C'est elle qui provoque
    la panique : **le critère C1 est appliqué aux deux**, et c'est le plus sévère des deux qui compte.

**Changements de méthode pendant l'étude, tous antérieurs à la lecture des résultats de
validation et sans toucher à aucun paramètre de règle :**
1. Bug corrigé : le premier calcul du rendement mensuel omettait l'impôt réalisé et les coûts.
2. Fiscalité mise à jour après information vérifiée : 30 % → 31,4 %, supports capitalisants.
3. Ajout de la mesure en valeur liquidative après impôt latent. Sans elle, le buy & hold paraît
   artificiellement moins risqué que les règles qui paient l'impôt au fil de l'eau.
4. CPPI : le plancher était actualisé au taux monétaire brut, alors que le monétaire ne capitalise
   qu'au taux net d'impôt. Corrigé ; les deux versions sont publiées (W1/W2 et W1-init/W2-init).

**Variantes testées : 13** (V2-V12, W1, W2). Les références (buy & hold, statiques, 70/30) ne sont
pas des tests. Ont aussi été lancés, sans compter comme tests (mêmes règles, autres hypothèses) :
coûts ×3, sans impôt, proxy monde, exécution J+1. **Correction de Holm** sur les 11 p-values long terme.

## 3. Résultats

### 3.1 Poche long terme — échantillon complet (EUR, net de coûts et de PFU, 1972-2025)

Buy & hold actions US : **CAGR net 8,49 %**, vol 16,5 %, **DD −58,4 % (liq.) / −59,6 % (affiché)**,
pire année glissante −38,5 %.

« Réf. » désigne la statique de même volatilité réalisée, avec le même actif de repli que la règle.

| Code | Règle | CAGR net | Réf. (poids actions) | Écart | DD liq. / aff. | DD liq. réf. | Trans./an | p brut | p Holm | Sous-pér. ≥ réf. | Écart post-publication |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V2 | Faber MM10 → T-bills USD | 5,96 | 7,02 (77 %) | −1,06 | −40,5 / −44,7 | −46,3 | 1,5 | 0,84 | 1 | 2/6 | −1,77 (2007+) |
| V3 | MM200 j → T-bills USD | 5,92 | 6,92 (75 %) | −1,00 | −40,5 / −44,7 | −45,7 | 1,4 | 0,83 | 1 | 1/6 | −0,89 (1993+) |
| V4 | TSMOM 12 m → T-bills USD | 5,94 | 6,90 (75 %) | −0,96 | −33,2 / −42,3 | −45,5 | 0,8 | 0,81 | 1 | 2/6 | −3,57 (2012+) |
| V5 | Vol target 12 % → T-bills | 5,66 | 6,80 (73 %) | −1,14 | −49,4 / −51,3 | −44,9 | 6,6 | 0,99 | 1 | 0/6 | −2,57 (2017+) |
| V6 | Faber → monétaire € | 6,50 | 7,30 (76 %) | −0,80 | −40,5 / −45,0 | −39,7 | 1,5 | 0,73 | 1 | 2/6 | −1,83 |
| V7 | MM200 → monétaire € | 6,28 | 7,24 (75 %) | −0,96 | −37,8 / −44,9 | −38,9 | 1,4 | 0,77 | 1 | 1/6 | −0,53 |
| V8 | TSMOM → monétaire € | 6,63 | 7,27 (76 %) | −0,65 | −27,3 / −33,9 | −39,4 | 0,8 | 0,68 | 1 | 2/6 | −3,55 |
| V9 | Vol target → monétaire € | 5,21 | 7,28 (76 %) | −2,07 | −44,8 / −47,0 | −39,4 | 6,6 | 1,00 | 1 | 0/6 | −3,17 |
| V10 | GEM (1976-2025) | 8,65 | 7,77 (59 % / UST) | **+0,88** | −23,6 / **−32,3** | −29,6 | 1,6 | 0,24 | 1 | 2/6 | **−3,67 (2013+)** |
| V11 | TIPP 80 % HWM, m = 3 → € | 5,02 | 5,57 (41 %) | −0,55 | **−13,1 / −18,6** | −17,1 | 2,9 | 0,94 | 1 | 1/6 | −0,56 (1989+) |
| V12 | ADR-022 70/30 + régime | 7,96 | 9,22 (70/30 sans régime) | −1,25 | −55,0 / −62,4 | −52,4 | 9,6 | 1,00 | 1 | 0/6 | — |

La p-value est unilatérale (H0 : la règle ne fait pas mieux), par bootstrap par blocs de 12 mois.

**Le PFU est le facteur décisif.** Écart avec la statique de même vol selon les hypothèses
(tableau E, en pts/an) :

| | V2 | V3 | V4 | V5 | V6 | V7 | V8 | V9 | V10 | V11 |
|---|---|---|---|---|---|---|---|---|---|---|
| Base (0,15 % / 0,5 %, PFU) | −1,06 | −1,00 | −0,96 | −1,14 | −0,80 | −0,96 | −0,65 | −2,07 | +0,88 | −0,55 |
| Coûts ×3 (0,5 % / 1 %) | −2,29 | −2,21 | −1,66 | −2,08 | −2,84 | −2,94 | −1,80 | −3,67 | −0,48 | −0,91 |
| **Sans impôt** | +0,01 | −0,02 | −0,06 | −0,43 | +0,78 | +0,50 | +0,71 | −1,18 | +2,33 | −0,24 |

### 3.2 Frontière statique : quelle part d'actions tient −25 % ? (1972-2025, net)

| Actions / monétaire € | CAGR net | Vol | DD liq. | **DD affiché** | Pire 12 m | DD 2000-03 | DD 2008 |
|---|---|---|---|---|---|---|---|
| 0 / 100 | 3,41 | 0,8 | −3,0 | −3,2 | −0,6 | 0 | 0 |
| 30 / 70 | 5,03 | 4,3 | −10,7 | −14,9 | −8,4 | −10,7 | −9,0 |
| **40 / 60** | **5,53** | 5,8 | −16,6 | **−21,8** | −12,0 | −16,6 | −13,7 |
| 50 / 50 | 6,02 | 7,3 | −22,4 | −28,1 | −15,8 | −22,4 | −18,4 |
| 60 / 40 | 6,51 | 9,0 | −28,2 | −35,4 | −19,7 | −28,2 | −23,1 |
| 100 / 0 | 8,49 | 16,5 | −58,4 | −59,6 | −38,5 | −52,4 | −45,3 |

Avec le Bund 10 ans comme actif sûr, 30/70 donne 6,17 % et un DD affiché de −20,8 %. Cette période
inclut toutefois le grand marché haussier obligataire 1981-2020 ; en 2022, le Bund a perdu −19 %.
Les T-bills USD **ne sont pas un actif sûr pour un épargnant en EUR** : 100 % T-bills USD a connu
un DD de −43 % (change, 1985-87).

**Proxy monde (60 % US / 40 % hors-US, coté en EUR, 1976-2025)** : 40/60 donne 5,43 % net et un
DD affiché de −21,8 %. Faber → € : +0,12 pt vs statique, DD affiché −33,4 %. TSMOM : −0,42 pt.
TIPP : −0,52 pt. Même conclusion.

### 3.3 Trajectoires réalistes (poche long terme, apports 140 €/mois, toutes fenêtres depuis 1972)

Le « gain » est le multiple net après liquidation, rapporté au montant investi.

| Stratégie | Gain médian 10 ans | P(perte) 10 ans | Pire 10 ans | Gain médian 5 ans | P(perte) 5 ans | Pire 5 ans | P(DD affiché < −25 %) 10 ans |
|---|---|---|---|---|---|---|---|
| B&H actions US | +72,0 % | 6,4 % | −37,5 % | +32,1 % | 17,1 % | −34,0 % | 80,7 % |
| Statique 50/50 € | +39,1 % | 2,3 % | −10,0 % | +18,5 % | 7,0 % | −12,4 % | 18,3 % |
| Statique 44/56 € | +34,8 % | 1,3 % | −6,4 % | +17,0 % | 5,6 % | −9,6 % | **0 %** |
| V11 TIPP | +36,9 % | 1,7 % | −2,6 % | +17,3 % | 4,2 % | −6,3 % | **0 %** |
| V8 TSMOM → € | +48,3 % | 0 % | +0,2 % | +19,3 % | 8,0 % | −20,6 % | 69,4 % |
| V6 Faber → € | +48,0 % | 1,7 % | −10,5 % | +20,2 % | 11,5 % | −29,5 % | 55,4 % |
| V10 GEM (1976+) | +61,1 % | 0 % | +7,3 % | +25,8 % | 2,2 % | −10,4 % | 34,7 % |

### 3.4 Krachs rapides (quotidien, avant impôt, exposition décidée en fin de mois)

| Fenêtre | B&H | Faber / MM200 → € | TSMOM → € | TIPP | Statique 76/24 |
|---|---|---|---|---|---|
| 1987 (USD) | −33,1 % | −32,3 % (sortie après le krach, retour en juin 1988 : −24,8 % sur la fenêtre contre −14,3 %) | −32,3 % | **−16,2 %** | −25,7 % |
| 2000-03 | −56,2 % | −15,2 / −22,3 % | −15,3 % | −19,1 % | −45,4 % |
| 2008-09 | −49,3 % | −14,4 % | −19,0 % | −16,6 % | −39,0 % |
| Covid 2020 | −34,0 % | −17,5 % (sortie fin février, coup de chance) | **−34,0 %** (sort fin mars, rate le rebond : −12,2 % sur l'année contre +4,5 %) | −18,8 % | −26,5 % |
| 2022 | −19,4 % | −15,7 % | −12,8 % | −10,2 % | −14,8 % |

En révision mensuelle, une règle de tendance ne protège **jamais** d'un krach en un mois (1987)
et rate souvent le rebond. Elle protège bien des marchés baissiers lents (2000-03, 2008). Le
décalage d'exécution à J+1 change peu (±2 pts). Le TIPP borne le drawdown par construction.

### 3.5 Poche mariage — 24 mois, somme unique, net après liquidation (625 fenêtres 1972-2023)

| Stratégie | Médiane | Moyenne | p5 | Pire | P(perte) | P(< −10 %) | DD affiché pire |
|---|---|---|---|---|---|---|---|
| Monétaire € 100 % | +5,1 % | +5,4 % | −1,2 % | −1,5 % | 17,4 % (taux négatifs 2015-21) | 0 | −1,2 % |
| **W1 CPPI plancher 100 %, m = 4** | +3,0 % | +6,5 % | −1,2 % | −1,6 % | 19,7 % | 0 | −19,2 % |
| W2 CPPI plancher 90 % | +5,8 % | +10,0 % | −9,4 % | −11,8 % | 31,0 % | 3,2 % | −30,2 % |
| W1-init (actualisation brute) | +2,9 % | +6,8 % | −1,5 % | −4,2 % | 28,6 % | 0 | −21,2 % |
| Statique 10/90 | +5,3 % | +6,4 % | +0,7 % | −0,5 % | 0,2 % | 0 | −3,5 % |
| Statique 20/80 | +6,0 % | +7,3 % | +0,1 % | −5,4 % | 5,0 % | 0 | −7,6 % |
| Statique 40/60 | +8,6 % | +8,9 % | −7,3 % | −17,7 % | 13,3 % | 3,7 % | −18,0 % |
| Actions 100 % | +14,9 % | +13,9 % | −33,5 % | −57,3 % | 22,2 % | 14,9 % | −56,2 % |

Exposition actions moyenne : 25 % pour W1, 61 % pour W2. À 2 ans, le coussin d'un CPPI à 100 %
ne vaut que 2 ans d'intérêts nets (≈ 3-4 % aujourd'hui). L'exposition reste donc faible ; les
reventes après une hausse puis une baisse déclenchent coûts et PFU, et **la médiane passe sous
celle du monétaire** (W1 : 3,0 % contre 5,1 %). À 36 et 48 mois, le W1 reste derrière la statique
20/80 en médiane (+4,3 % contre +9,4 % à 36 mois) avec un pire cas comparable.

## 4. Robuste, fragile, réfuté

**Robuste (cohérent sur 54 ans, coûts ×3, proxy monde, mesure liquidative ou affichée) :**
- En CTO, **aucune règle de timing ne bat la statique de même volatilité** : 10 des 11 règles sont
  derrière, toutes les p-values de Holm valent 1. Le mécanisme est identifié : à risque égal,
  l'avantage avant impôt des règles de tendance (0 à +0,8 pt/an) est inférieur au coût du PFU
  qu'elles paient à chaque sortie (≈ 1,5 pt/an), alors que la statique capitalisante diffère
  l'impôt.
- Le volatility targeting (V5/V9) est dominé même avant impôt et coûte 6,6 transactions/an.
- Tenir −25 % affiché coûte cher en rendement : de 8,5 % (100 % actions) à environ 5,5 % (40 %
  actions), net. **« Faire comme le marché » et « −25 % max » sont incompatibles** sur l'historique.

**Fragile :**
- GEM (V10) : +0,88 pt/an sur l'échantillon, mais p = 0,24 brut et 1 après Holm. Il est
  **−3,7 pts/an derrière la statique depuis sa publication (2013+)**, bat la référence dans seulement
  2 décennies sur 6, et son DD affiché atteint −32 %. Son succès tient aux années 1980 (+19 %/an
  grâce au hors-US).
- La part exacte de 40 % est calibrée sur un seul historique (le DD affiché de −21,8 % laisse
  3 pts de marge). Un krach en EUR plus sévère que 1973-74 ou 2000-03 dépasserait −25 % avec
  40 % d'actions statiques. Prendre 35 % donne plus de marge.

**Réfuté :**
- V12, la règle de régime d'ADR-022, **n'est pas un contrôle du risque** : l'exposition reste à
  100 % actions. DD −55 % (liq.) / −62 % (affiché), −1,25 pt/an vs 70/30 sans régime, 0 décennie
  sur 6 gagnée. De plus, les ETF US sont des CFD sur ce compte, donc la règle n'est pas
  implémentable telle quelle.
- CPPI W1/W2 pour la poche mariage : critère (a) non tenu (P(final < plancher) = 19,7 % pour W1,
  P(< 90 %) = 3,2 % pour W2) ; W1 échoue aussi au critère (b).
- Critères pré-enregistrés :
  - C1 (DD ≥ −25 % affiché et liquidatif) : seul V11 le tient ;
  - C2 (≥ statique) : seul V10 le tient ;
  - C3 (4/6 sous-périodes) : aucune règle ;
  - **aucune règle ne remplit les cinq critères.**

**Cas limite, V11 TIPP :** il tient −25 % par construction (−18,6 % affiché, −16 % en quotidien en
1987), mais coûte 0,55 pt/an vs la statique 41 % (p = 0,94 : plutôt moins bon). Il ne gagne qu'une
sous-période sur 6. **Il n'est pas retenu.** Son seul atout réel : une borne mécanique sur le
drawdown en cas de krach plus grave que l'historique.

## 5. Recommandation pour ce profil — deux poches, CTO, 140 €/mois

**Poche mariage (fin 2028, ≈ 24 mois)** — confiance **élevée** :
**monétaire EUR (XEON) à 90-100 %**, éventuellement 10 % actions (sur 1972-2023 : pire −0,5 %,
P(perte) 0,2 %). **Pas de CPPI** : à 2 ans, en CTO, il fait moins bien que le monétaire en médiane.
Des obligations courtes EUR tenues jusqu'à l'échéance (fin 2028) seraient équivalentes ; non testé,
faute de série 2 ans. Ordre de grandeur actuel : avec un taux 3 mois € de 2,6 %, XEON rapporte
≈ +3,5 % net de PFU sur 2 ans.

**Poche long terme** — confiance **élevée** sur « pas de règle dynamique », **moyenne** sur le
dosage exact :
- **allocation statique ≈ 35-40 % actions (VWCE de préférence : monde, coté en EUR, sans frais de
  conversion) / 60-65 % monétaire EUR**, si la limite de −25 % est ferme ;
- rebalancer **par les apports de 140 € (sans vendre)** et ne vendre qu'au-delà d'une dérive de
  10 pts, pour différer le PFU ;
- si l'utilisateur accepte en réalité −35 à −40 % de drawdown, chaque palier de 10 pts d'actions
  ajoute ≈ 0,5 pt/an de rendement (tableau 3.2). C'est une décision de tolérance au risque, pas de
  modèle ;
- **aucune règle de timing** : ni MM200, ni MM10, ni momentum absolu, ni vol targeting, ni GEM ;
  le régime d'ADR-022 est à abandonner ;
- **option alternative, non recommandée par défaut :** le TIPP V11 (plancher 80 % du plus-haut,
  m = 3), seulement si l'utilisateur préfère une borne mécanique du drawdown pour ≈ 0,5 pt/an.

## 6. Limites

- **Un seul historique** (54 ans, ≈ 5 marchés baissiers majeurs). Les périodes post-publication
  sont courtes ; aucune p-value n'est significative, dans un sens comme dans l'autre, sauf
  l'infériorité de V5/V9/V12.
- Données mensuelles :
  - change avant 1999 en fin de mois (OECD) ;
  - obligations reconstituées à partir de taux moyens mensuels ;
  - pas de change quotidien avant 1999, donc 1987 est mesuré en USD ;
  - le marché CRSP n'est pas le S&P 500 ;
  - le proxy monde 60/40 est figé.
- Fiscalité simplifiée :
  - PFU 31,4 % appliqué à tout l'historique ;
  - moindres-values reportées sans limite (la loi : 10 ans) ;
  - impôt payé au 31/12 et non l'année suivante, ce qui pénalise légèrement les règles actives ;
  - la retenue à la source exacte des fonds irlandais est approchée.
- Coûts eToro supposés (0,15 % par côté, 0,5 % de conversion) ; le test à coûts ×3 renforce la
  conclusion. Les CFD et les frais de nuit ne sont pas modélisés : sur ce compte, les ETF US sont
  des CFD, ce qui serait encore plus défavorable à la règle V12.
- V12 : le satellite est approché par le décile momentum VW de Ken French, brut de sa rotation
  interne (donc optimiste) ; le stop catastrophe à −35 % n'est pas modélisé.
- Poche mariage : somme unique sans apports ; le montant réel (25-75 % du capital) ne change pas
  le classement, car les résultats sont en pourcentage.
- Fichiers de résultats (CSV/PKL) : `strategie_data/overlays_results/` (cache, hors repo). Pour
  reproduire : `nice -n 19 python run_lt.py && python analyses.py && python crash.py && python world_check.py`.
