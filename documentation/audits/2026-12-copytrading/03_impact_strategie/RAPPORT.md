# 03 · Impact du copy-trading sur la stratégie (ADR-024) — 2026-12-04

Agent 03 « impact sur la stratégie ». Lecture seule : aucun ordre, aucune modification de copie.
Impôt ignoré (consigne du BRIEF). Chiffres au 2026-12-04 ≈ 10:30 UTC, EUR/USD 1,08.

## Résumé exécutif

1. Les 4 copies (5 885 $) représentent **51 %** du compte total (11 474 $ avec les 1 360 € du compte Cash EUR). Elles sont à 91 % en actions, 4 % en crypto, 3 % en CFD AUD/USD à levier ×10 et 4 % en cash ou monétaire (IB01.L). Verdict : ROBUSTE.
2. Part d'actions du compte total : **86 %** (+ 2 % de crypto) si les 1 360 € vont en VWCE, **73 %** (+ 2 %) s'ils vont en XEON. Avec XEON, le compte respecte déjà « 80/20 » au niveau total. Le problème des copies n'est donc pas la part d'actions.
3. Le problème, c'est ce qu'il y a dans les actions. L'active share des copies face au FTSE All-World est d'environ 81 % : défense 17 %, Norvège 10 %, Chine 8 %, techno −13 pts, 18 % hors indice (petites valeurs), 63 lignes. Le top 10 pèse 45 % des copies et petelu = 4 titres. Bêta ≈ 1,1, écart de suivi ≈ 8,5 %/an. Verdict : PLAUSIBLE.
4. Risque sur 2 ans (modèle, monde 1990+), probabilité de voir le compte total à −25 % (fins de mois) : **7,9 %** sans copies (B) ; **9,6 %** en gardant les copies avec les 1 360 € en XEON ; **14,4 %** avec les 1 360 € en VWCE. Fourchette de sensibilité de l'option A2 : 7-16 % (US 1971+ : 13,7 / 15,6 / 21,1 %). Le classement est ROBUSTE, les niveaux sont FRAGILES.
5. Sans alpha (hypothèse neutre), garder les copies ne change presque pas l'espérance de gain (médiane à 2 ans −34 € contre B). Cela ajoute en revanche une **dispersion non rémunérée de −1 200 € / +1 460 €** (5ᵉ et 95ᵉ centiles) sur ≈ 16 000 €. Ce n'est pas « faire comme le marché ».
6. Coûts : eToro ne facture pas de commission sur les actions et cryptos copiées. La friction des copies est d'environ **0,3-0,9 %/an**, contre ≈ 0,2 %/an pour VWCE. L'argument « frais » d'ADR-024 contre le satellite ne s'applique donc pas ici. Le seul argument qui reste est l'absence d'alpha démontré (agents 01/02). Verdict : PLAUSIBLE.
7. **Piège à ≈ 1 000 $** : arrêter une copie en mode « Garder / Detach » transforme les 1 018 positions en positions manuelles. Chaque clôture coûte alors 1-2 $, soit ≈ 17 % des copies. Il faut toujours arrêter en mode « Close / Tout vendre ». Verdict : ROBUSTE.
8. Copy stop-loss : le pourcentage est la valeur **restante**, pas la perte. Les seuils de 5 % et 10 % ne se déclenchent qu'à −90 % ou −95 % : ils sont inertes. Celui de robchamow (50 %) se déclenche vers 700 $, soit **−43 %** par rapport à aujourd'hui. Cela représente ≈ 10 % de chances sur 2 ans de vendre au fond d'un krach.
9. Recommandation, sous réserve qu'aucune compétence ne soit démontrée par 01/02 : **B, arrêt total**. Les copies sont vendues en mode « Close » ; le produit va en VWCE ; les 1 360 € vont pour ≈ 250 € en VWCE et pour ≈ 1 110 € en XEON. C'est le plus simple et le plus proche du marché, pour un risque égal ou inférieur. C (une copie ≤ 15 %, CSL 5 %) est un compromis acceptable : son coût en risque est quasi nul. A1 est à exclure.
10. ADR-024 doit être amendé dans tous les cas : la règle 80/20 se mesure sur le **compte total** (Trading + Cash EUR), et toute copie conservée compte comme actions, avec un plafond et un CSL inerte.

---

## 0. Données, méthode, réconciliation

| Source | Usage |
|---|---|
| `../data/mirror_positions_2026-12-04.json` | 1 018 positions des 4 copies (63 instruments) |
| `../data/account_and_traders_2026-12-04.json` | totaux du compte, valeur des copies, CSL |
| `get-instruments-overview` (eToro, lecture, 2026-12-04 10:32 UTC) | nom, cours bid/ask, spread des 63 instruments + VWCE, XEON et taux de change (`instruments.py`) |
| Yahoo Finance (yfinance), 5 ans de cours quotidiens | risque du portefeuille actuel des copies (`fetch_prices.py`, cache dans le scratchpad) |
| `strategie_data/alloc_monthly_eur.csv` (cache de 01_allocation) | Monte Carlo en EUR (`mc.py`) |
| Pages eToro (aide, frais, spécification API) | commissions, copy stop-loss, mécanique d'arrêt (§3, §7) |

**Réconciliation (`reconcile.py`, `out_reconcile.txt`) — réponse à `_note_pnl`.**
- Le champ `pnl` par position est bien en **USD**.
- Pour chaque copie, Σ(invested + pnl) + cash de la copie retombe sur la `value` du résumé à **±0,5 %**. Le calcul indépendant unités × cours bid × taux de change donne le même résultat (±1 %).
- Le `invested` par position est le **prix de revient des lots ouverts**, gains réalisés réinvestis compris. Σ invested(positions) ≈ invested(résumé) + closedPnl, à moins de 16 $ près par copie :
  - leandrool : 1 862 contre 1 849 ;
  - FundManagerZech : 1 810 contre 1 795 ;
  - robchamow : 1 398 contre 1 389 ;
  - petelu : 1 181 contre 1 180.
- Les −477 $ sont donc la moins-value latente des lots encore ouverts, mesurée sur leur prix de revient. Le `openPnl` du résumé (+651 $) a une autre définition, non élucidée. **Cela n'affecte pas l'exposition** : la valeur de marché est cohérente sous trois méthodes. Verdict : ROBUSTE.

Exposition = invested + pnl. Exception pour AUDUSD : on retient le notionnel (240 AUD ≈ 158 $ pour 15,9 $ de marge, soit un **levier ≈ ×10**).

## 1. Exposition réelle du compte total

### 1.1 Composition

| Poche | USD | % du compte total (11 474 $) |
|---|---|---|
| 4 copies | 5 885 | 51,3 % |
| VWCE.DE (direct) | 3 034 | 26,4 % |
| Cash USD (compte Trading, 3 %) | 1 086 | 9,5 % |
| Compte Cash EUR (1 360 €) | 1 469 | 12,8 % |

Contenu des copies (`exposure.py`, `out_exposure.txt`) :

| Classe | USD | % des copies |
|---|---|---|
| Actions (59 titres) + 1 ETF actions (CBRS.DE, cybersécurité) | 5 368 | 91,2 % |
| Crypto (BTC, ETH, BNB, LINK) | 252 | 4,3 % |
| CFD AUD/USD, notionnel à levier ≈ ×10 (FundManagerZech) | 158 | 2,7 % |
| Monétaire IB01.L (T-bills USD, leandrool) | 140 | 2,4 % |
| Cash non investi dans les copies | 97 | 1,6 % |

### 1.2 Part d'actions du compte total

| Hypothèse sur les 1 360 € | Actions | Crypto | Défensif (cash USD + XEON + monétaire et cash des copies) | Part des copies dans les actions |
|---|---|---|---|---|
| en **VWCE** | **86,0 %** | 2,2 % | 11,8 % | 54 % |
| en **XEON** | **73,2 %** | 2,2 % | 24,6 % | 64 % |
| Compte Trading seul (hors EUR) | 84,0 % | 2,5 % | — | — |

L'ADR-024 visait 80/20 sur la seule part gérée.
- Mesuré sur le compte total, le choix XEON donne ≈ 75/25 (actions + crypto) : il respecte la règle.
- Le choix VWCE donne ≈ 88/12 : il la dépasse.

### 1.3 Concentration

| Rang | Titre | Exposition $ | % copies | % compte Trading | Thème / pays | Copie(s) |
|---|---|---|---|---|---|---|
| 1 | RR.L Rolls-Royce | 382 | 6,5 | 3,8 | défense-aéro / R-U | petelu |
| 2 | META | 322 | 5,5 | 3,2 | communication / US | leandrool, robchamow |
| 3 | KOG.OL Kongsberg | 290 | 4,9 | 2,9 | défense / Norvège | petelu |
| 4 | UBER | 281 | 4,8 | 2,8 | transport / US | leandrool, robchamow |
| 5 | GOOG | 263 | 4,5 | 2,6 | communication / US | leandrool, robchamow |
| 6 | NAS.OL Norwegian Air | 246 | 4,2 | 2,5 | compagnie aérienne / Norvège (hors FTSE AW) | petelu |
| 7 | AMZN | 242 | 4,1 | 2,4 | conso. discrétionnaire / US | leandrool, robchamow |
| 8 | RHM.DE Rheinmetall | 223 | 3,8 | 2,2 | défense / Allemagne | petelu |
| 9 | BTC | 219 | 3,7 | 2,2 | crypto | 3 copies |
| 10 | BHF Brighthouse | 191 | 3,3 | 1,9 | assurance / US (hors FTSE AW) | FundManagerZech |

- Top 10 = 2 657 $ = **45 % des copies** = 27 % du compte Trading.
- Nombre effectif de lignes (1/HHI) = 34.
- petelu a 7 instruments, dont 4 font 97 % de sa copie : RR 33 %, KOG 25 %, NAS 21 %, RHM 19 %.
- leandrool et robchamow sont corrélés à 0,94 (même panier de méga-caps US). Les deux copies sont donc **largement redondantes** entre elles.

### 1.4 Secteurs et pays (poche actions des copies) contre l'indice monde

Référence : poids MSCI ACWI / FTSE All-World approximatifs (fin 2025, ±1 pt, non revérifiés ce jour). Les écarts sont si grands que cette imprécision ne change rien.

| Secteur (GICS) | Copies | Monde ≈ | Écart |
|---|---|---|---|
| Industrie | **33,6 %** | 10,8 % | **+22,8** (défense-aéro 17,4 %, compagnie aérienne 4,6 %, BTP chinois 3,1 %, transport maritime 1,8 %) |
| Communication | 14,9 % | 8,6 % | +6,3 |
| Conso. discrétionnaire | 15,1 % | 10,2 % | +4,9 |
| Immobilier | 4,1 % | 1,9 % | +2,2 |
| Technologie | 13,1 % | 26,5 % | **−13,4** |
| Finance | 9,7 % | 17,0 % | −7,3 |
| Santé | 3,0 % | 8,8 % | −5,8 |
| Énergie | 0,0 % | 3,6 % | −3,6 |

| Pays (siège) | Copies | Monde ≈ |
|---|---|---|
| États-Unis | 50,6 % | 63,5 % |
| **Norvège** | **10,0 %** | 0,15 % |
| Chine (HK + ADR) | 8,1 % | 3,0 % |
| France | 7,4 % | 2,4 % |
| Royaume-Uni | 7,1 % | 3,2 % |
| Allemagne | 4,2 % | 2,1 % |
| Brésil, Émirats, Israël | 7,1 % | ≈ 0,7 % |
| Japon | 0,7 % | 4,9 % |

- **Devise de cotation** des positions des copies : USD 66 %, EUR 12 %, NOK 9 %, HKD 6,5 %, GBP 6,5 %, JPY 0,6 %. En EUR, le risque de change est du même ordre que celui de VWCE (≈ 70 % non EUR).
- **Paris sectoriels identifiés** :
  - défense européenne (17 % des actions des copies, ≈ 9 % du compte total) ;
  - Norvège ;
  - Chine (BTP d'État, BYD, Xiaomi, Alibaba, Tencent) ;
  - petites valeurs hors indice (≈ 18,6 % des actions des copies : BHF, EEFT, EMBC, YALA, ZIM, PAGS, NAS, ETOR, ABVX, 02386.HK) ;
  - crypto et proxy crypto (BTC, ETH, MSTR : ≈ 5 %) ;
  - un CFD de change à levier.
- Le thème « Marine Shipping » affiché pour FundManagerZech ne pèse plus que ≈ 1,8 % (ZIM).

### 1.5 Chevauchement avec VWCE

| Mesure | Valeur | Verdict |
|---|---|---|
| Part des actions des copies dont l'émetteur est dans le FTSE All-World (classement de l'agent, non vérifié contre la liste officielle) | ≈ 81 % | PLAUSIBLE |
| Recouvrement de poids Σ min(w_copies, w_indice), poids indice approximatifs | ≈ 19 % → **active share ≈ 81 %** | PLAUSIBLE (ordre de grandeur) |
| Poche actions totale (copies + VWCE), 1 360 € en XEON / en VWCE | active share ≈ 52 % / 44 % | PLAUSIBLE |

Les copies détiennent surtout des titres déjà présents dans VWCE, mais **à des poids sans rapport avec l'indice**. Ce n'est pas un doublon de VWCE : c'est un portefeuille actif concentré.

## 2. Risque

### 2.1 Risque du portefeuille actuel des copies (`risk_hist.py`, `out_risk_hist.csv`)

Méthode : poids figés au 2026-12-04, rendements hebdomadaires, bêta de Dimson (±1 semaine, qui corrige les clôtures décalées Europe/Asie), comparés à ACWI.
- Ce calcul mesure **le risque de ce qui est détenu aujourd'hui**, pas la performance des traders : la rotation n'est pas modélisée.
- Les rendements « ann » sont biaisés à la hausse, car les titres détenus aujourd'hui sont par construction ceux qui ont monté (biais de recul). Ils ne prouvent **aucune compétence**.

| Portefeuille (EUR) | Vol. 2 ans | Bêta 2 ans | Écart de suivi 2 ans | Vol. 5 ans | Bêta 5 ans | Écart de suivi 5 ans | Pire baisse 5 ans (hebdo) |
|---|---|---|---|---|---|---|---|
| 4 copies agrégées | 16,5 % | 0,96 | 8,3 % | 16,8 % | 1,14 | 8,6 % | −19,5 % (USD −30,7 %) |
| leandrool | 18,3 % | 1,12 | 8,8 % | 18,9 % | 1,20 | 9,9 % | −25,3 % |
| FundManagerZech | 16,8 % | 0,82 | 12,7 % | 17,4 % | 0,95 | 12,4 % | −20,0 % |
| robchamow | 22,5 % | 1,40 | 13,2 % | 23,9 % | 1,49 | 14,7 % | −35,5 % (USD −42,9 %) |
| petelu | 29,1 % | 0,46 | 27,1 % | 26,4 % | 0,95 | 24,1 % | −29,5 % |
| VWCE.DE | 14,1 % | 1,05 | 7,5 %* | 13,2 % | 0,96 | 6,5 %* | −18,0 % |
| ACWI en EUR | 16,2 % | 1 | — | 15,1 % | 1 | — | −18,8 % |

\* Écart VWCE/ACWI = bruit de synchronisation des cours de clôture (Xetra 17:30, NYSE 22:00), pas un vrai écart de suivi.

**Lecture.**
- L'agrégat des 4 copies se comporte comme le marché avec un **bêta ≈ 1,0-1,15** et un **écart de suivi ≈ 8,5 %/an**. La diversification entre traders efface une partie des paris.
- Prise isolément, chaque copie est bien plus risquée : robchamow a un bêta de 1,4-1,5 ; petelu un écart de suivi de 24-27 %.
- Les profils eToro publiés (peak-to-valley −14,6 à −21,5 % sur 2 ans) sont cohérents avec ces ordres de grandeur.

Verdict : PLAUSIBLE. Ce sont les positions d'aujourd'hui, et les traders changent.

### 2.2 Monte Carlo du compte total sur 24 mois (`mc.py`)

**Hypothèses explicites :**
- monde = bootstrap par blocs (12 mois) des rendements mensuels en EUR des actions développées 1990-2026, en excès du monétaire EUR + 2,5 %/an (convention M1-dev de 01) ;
- copies = monétaire + β (monde − monétaire) + ε, avec β = 1,10, écart de suivi 8,5 %/an, **alpha = 0**, coût 0,5 %/an ;
- cash USD = 3 %/an + variation EUR/USD du même mois tiré ;
- XEON = 2,4 %/an ;
- VWCE = monde − 0,2 %/an ;
- apports de 140 €/mois en XEON ;
- drawdown sur la performance du compte total, en **fins de mois** (le seuil de −21,5 % mensuel correspond à ≈ −25 % quotidien, cf. 05_validation) ;
- 20 000 trajectoires ; départ 10 624 €.

| Option | P(DD ≤ −25 %) | P(DD ≤ −21,5 %) ≈ −25 % quotidien | DD médian | DD 5 % pires | Richesse médiane fin 2028 | Richesse 5 % pire | Écart final vs B (5ᵉ / 50ᵉ / 95ᵉ centile) |
|---|---|---|---|---|---|---|---|
| **B** arrêt total, 80/20 sur le compte | **7,9 %** | 12,1 % | −9,9 % | −27,3 % | 16 006 € | 11 838 € | — |
| A1 tout garder, 1 360 € en VWCE | 14,4 % | 22,0 % | −13,0 % | −33,1 % | 16 165 € | 11 225 € | −1 068 / +107 / +1 937 € |
| A2 tout garder, 1 360 € en XEON | 9,6 % | 15,3 % | −11,6 % | −28,8 % | 15 930 € | 11 631 € | −1 201 / −34 / +1 458 € |
| C1 une copie ≈ 15 % (β 0,95, écart 12,5 %) | 7,8 % | 12,1 % | −10,1 % | −27,3 % | 15 981 € | 11 838 € | −534 / −40 / +568 € |
| C2 une copie ≈ 11 % (β 1,45, écart 14 %) | 9,8 % | 14,3 % | −10,8 % | −28,9 % | 16 071 € | 11 676 € | −353 / +23 / +736 € |
| D réduction linéaire sur 12 mois | 7,6 % | 12,3 % | −10,1 % | −27,1 % | 15 980 € | 11 840 € | −535 / −22 / +489 € |

La variante actions US 1971+, qui inclut 1973-74 (`out_mc_eq_us_1971.txt`), donne pour P(DD ≤ −25 %) : B 13,7 %, A1 21,1 %, A2 15,6 %, C1 13,5 %, C2 15,5 %, D 13,2 %.

**Sensibilité (A2 / A1 contre B, monde 1990+, normale ou Student t4)** :
- β de 1,0 à 1,3 et écart de suivi de 6 à 16 % donnent P(DD ≤ −25 %) de **7,4 à 16,4 %** pour A2 et de **12 à 22 %** pour A1, contre 7,9 % pour B.
- La dispersion finale A2 − B va de ±0,9 k€ (écart de 6 %) à −2,3 / +3,3 k€ (écart de 16 %, β 1,3).
- Les queues épaisses (t4) ne changent rien à 0,3 pt près.

**Lecture.**
- (i) Avec les 1 360 € en XEON, garder les copies n'ajoute que ≈ 2 pts de probabilité de voir −25 %. Leur bêta ≈ 1,1 compense la part d'actions plus basse (73 % contre 80 %).
- (ii) Mettre aussi les 1 360 € en VWCE (A1) **double presque** ce risque : 14 % contre 8 %.
- (iii) Le vrai coût de A est la **dispersion du résultat** : ±1,2-1,5 k€ en 2 ans, soit ≈ ±8 % du patrimoine, pour une espérance nulle. C'est le risque de faire très différemment du marché, à la hausse comme à la baisse.
- (iv) C et D sont indiscernables de B en risque.

Verdict : niveaux FRAGILES (modèle, monde 1990+, fins de mois) ; classement A1 > A2 ≈ C2 > B ≈ C1 ≈ D ROBUSTE à toutes les variantes.

**Rappel du profil.** La limite de −25 % porte sur l'argent du mariage. Dans ADR-024, cet argent est en XEON (apports), donc **hors risque actions quelle que soit l'option**. Les probabilités ci-dessus portent sur le **compte entier affiché par eToro**, celui qui provoque les ventes paniques (05_validation §2). Si le budget du mariage dépasse les ≈ 3 360 € d'apports prévus d'ici fin 2028, les ≈ 5 400 € libérés par l'arrêt des copies sont la source naturelle du complément, en XEON (0 % d'actions, conclusion ROBUSTE n° 5 de 05).

### 2.3 Chocs instantanés sur la composition d'aujourd'hui (`stress.py`)

Hypothèses : monde en EUR ; dollar +5 à +10 % ; copies = 1,1 × monde, plus un choc spécifique de −10 % dans la variante « paris perdants » (défense ou Chine qui décroche).

| Choc monde (€) | Spécifique copies | A1 | A2 | B | C1 |
|---|---|---|---|---|---|
| −20 % | 0 | −18,7 % | −16,1 % | −15,5 % | −15,8 % |
| −20 % | −10 % | −23,8 % | −21,2 % | −15,5 % | −17,3 % |
| −35 % (≈ 2002 / 2020) | 0 | −32,5 % | −28,1 % | −27,1 % | −27,6 % |
| −35 % | −10 % | −37,7 % | −33,2 % | −27,1 % | −29,0 % |
| −50 % (≈ 2008-09) | −10 % | −52,0 % (−5 526 €) | −45,6 % | −39,1 % | −41,3 % |

Une correction banale de −20 % combinée à un mauvais pari sectoriel suffit à amener A1 à −24 %, quand B reste à −15,5 %.

## 3. Coûts et mécanique eToro

### 3.1 Grille eToro, client UE, vérifiée le 2026-12-04

| Point | Constat | Source | Verdict |
|---|---|---|---|
| Commission actions (1-2 $ par ouverture et par clôture) | **ne s'applique pas** aux actions dans CopyTrader | aide eToro « Do I pay a commission… » (« Stocks within CopyTrader and Smart Portfolios » exemptés) ; page frais (« Crypto fees and stock commissions do not apply to copy trading ») | ROBUSTE (deux pages officielles) ; non vérifié sur relevé : l'historique API ne renvoie pas les trades copiés |
| Frais crypto 1 % | ne s'appliquent pas en copie | page frais | PLAUSIBLE |
| Frais de copie ou de gestion | aucun (« No extra fees ») ; spreads et frais de nuit des CFD s'appliquent | page frais | ROBUSTE |
| Arrêt en mode « Keep / Detach » puis clôtures manuelles | **1 $ (2 $ à HK/Tokyo) par position** : ≈ 1 018-1 100 $, soit **≈ 17-19 % des copies** | aide eToro (« If you stop copying… and keep your positions, they convert into manual trades. When closed, a commission fee will be charged for each stock position ») | ROBUSTE |
| Conversion pour les titres non USD (34 % des positions) | aucun tarif explicite publié pour le cas « solde USD → titre en EUR/GBP/HKD » ; ≈ 0,15 % observé à l'achat de VWCE.DE payé en USD (02-strategie.md) | page conversion ; observation | FRAGILE (0 à 0,15 % par sens, retenu en sensibilité) |
| Spread de marché pondéré des copies (aller-retour) | **0,13 %** : relevé en séance pour l'Europe, HK et la crypto ; 0,05 % supposé pour les titres US cotés hors séance ; YALA 2,6 % | `costs.py` | PLAUSIBLE |
| Taille minimale d'une position copiée | 0,50 $ (page CopyTrader) ; 85 positions < 1 $, 654 < 5 $, médiane 3,72 $ | page « how it works » ; données | ROBUSTE |

### 3.2 Friction annuelle des copies (`out_costs.txt`)

La rotation réelle est inconnue : l'API ne renvoie pas l'historique des trades copiés. Le nombre de trades des traders sur 2 ans (73 à 1 097) suggère une rotation annuelle de 0,5 à 2 fois.

| Rotation / an | Conversion 0 % | Conversion 0,15 % | Conversion 0,5 % |
|---|---|---|---|
| 0,5× | 0,24 % | 0,29 % | 0,41 % |
| 1× | 0,30 % | 0,40 % | 0,64 % |
| 2× | 0,43 % | 0,63 % | 1,11 % |

Ce tableau inclut ≈ 0,17 %/an de frais de nuit supposés sur le CFD AUD/USD.

**Fourchette retenue : 0,3-0,9 %/an**, contre ≈ 0,2 %/an pour VWCE (frais de gestion ≈ 0,19-0,22 %, spread 0,02 %). L'écart vaut ≈ **+0,1 à +0,7 pt/an** sur 51 % du compte, soit ≈ 5-40 € par an aujourd'hui.

Il existe aussi des coûts non mesurés :
- le décalage d'exécution entre le trader et le copieur ;
- les positions de moins de 0,50 $ qui ne sont pas ouvertes (écart de réplication) ;
- le cash oisif des copies (1,6 %).

Verdict : PLAUSIBLE. **Ce n'est pas l'argument décisif**, contrairement au satellite de 30 titres d'ADR-024 (1,6-16,6 %/an, à cause des commissions).

### 3.3 Copy stop-loss (CSL) : ce qu'il signifie

- **Définition** : la copie est fermée **quand sa valeur tombe à X % de ses fonds réalisés**. Ce n'est pas une perte de X %.
  - Spécification API `registerCopyTrading`, champ `mirrorSLPercentage` : « the copy closes when its value falls to this percentage of its realized equity ».
  - Page d'aide : exemple 60 % → fermeture à 600 $ sur 1 000 $, soit −40 %.
  - Confirmation indirecte : un CSL de 5 % lu comme « −5 % » aurait déjà fermé des copies dont les traders ont subi −15 à −21 % sur 2 ans.
- **Exécution** : toutes les positions de la copie sont fermées au marché ; les marchés fermés le sont à leur réouverture. Le solde revient en cash USD.

| Copie | CSL | Fonds réalisés ≈ valeur − PnL latent | Seuil de fermeture | Baisse nécessaire depuis aujourd'hui | Probabilité sur 2 ans (modèle) |
|---|---|---|---|---|---|
| leandrool | 5 % | 1 872 $ | ≈ 93 $ | −95 % | ≈ 0 (inerte) |
| FundManagerZech | 5 % | 1 888 $ | ≈ 94 $ | −94 % | ≈ 0 (inerte) |
| robchamow | **50 %** | 1 404 $ | **≈ 702 $** | **−43 %** | **≈ 10 %** (β 1,45, écart 14 %, fins de mois ; davantage en quotidien) |
| petelu | 10 % | 1 199 $ | ≈ 120 $ | −90 % | ≈ 0 (inerte) |

**Implication.** Le CSL de robchamow est une **règle de vente au fond d'un krach**, c'est-à-dire exactement le timing qu'ADR-024 exclut (ROBUSTE n° 1 de 05 : aucune règle de sortie n'a d'edge). Il vend après −43 % et ne rachète jamais. Les trois autres CSL ne protègent de rien. Si une copie est conservée, il faut porter son CSL au minimum (5 %) pour le rendre inerte, comme le reste de la stratégie.

Par l'API, le CSL ne peut être modifié qu'avec un mouvement de fonds. Dans l'application, il se modifie directement. Ce point est à vérifier au moment de le faire.

Verdict : ROBUSTE pour la définition ; PLAUSIBLE pour la probabilité.

## 4. Options comparées

Profil retenu :
- mariage fin 2028 ;
- −25 % maximum sur l'argent du mariage, qui est en XEON ;
- −40/−50 % acceptés sur le long terme ;
- objectif « comme le marché ».

Espérance : **alpha = 0** pour les traders. Aucun rapport ne démontre de compétence persistante à la date de rédaction. Si 01/02 en démontrent une, seule la colonne « espérance » change.

| | **A** tout garder | **B** tout arrêter, ADR-024 sur le compte total | **C** garder 1 copie ≤ 15 % | **D** réduire progressivement |
|---|---|---|---|---|
| Actions du compte total | 86 % (A1, € en VWCE) / 73 % (A2, € en XEON), + 2 % crypto | 80 % (VWCE) | 80 % (dont copie ≈ 11-15 %) | de 73 % vers 80 % |
| Espérance (alpha 0) | = marché × β, moins 0,1-0,7 pt/an de frais sur 51 % du compte ; médiane à 2 ans : A1 +107 €, A2 −34 € contre B (bruit) | = marché − 0,2 %/an | ≈ B (−40 € à +23 €) | ≈ B |
| P(compte ≤ −25 %) en 2 ans, monde 1990+ / US 1971+ | A1 14 % / 21 % ; A2 10 % / 16 % | **8 % / 14 %** | 8-10 % / 14-16 % | 8 % / 13 % |
| Dispersion contre le marché (écart final vs B, 5ᵉ-95ᵉ centile) | **−1,1 à −1,2 / +1,5 à +1,9 k€** | 0 | ±0,4-0,7 k€ | ±0,5 k€ |
| Paris non voulus | défense 17 %, Norvège 10 %, Chine 8 %, petites valeurs 19 %, crypto, CFD ×10 | aucun | ceux d'une seule copie | décroissants |
| Ventes forcées | CSL robchamow (≈ 10 % de chances en 2 ans) | aucune | aucune si CSL = 5 % | jusqu'à la fin de la réduction |
| Coûts courants | 0,3-0,9 %/an sur les copies | ≈ 0,2 %/an | ≈ 0,2 %/an + 0,05-0,14 pt | décroissants |
| Coût unique de sortie | 0 | ≈ 4-10 $ de spread + ≈ 9 $ de conversion vers VWCE (≈ 0,3 %) | ≈ 0,3 % sur la part vendue | idem B, étalé |
| Simplicité | 1 018 positions, 4 traders à surveiller | **1 ligne VWCE + cash + XEON** | 1 copie à plafonner | plusieurs ordres de retrait |
| « Comme le marché » | non (active share ≈ 44-52 % sur les actions) | **oui** | presque (≈ 15 %) | oui à terme |

**Classement sous l'hypothèse alpha = 0 : B ≥ D ≈ C1 > C2 > A2 >> A1.**
- B domine A : même espérance, moins de risque, pas de dispersion, plus simple.
- D n'apporte rien en espérance. Étaler une sortie est une règle de timing (ROBUSTE : aucune n'a d'edge). Son seul intérêt est psychologique : moins de regret si le marché monte juste après.
- C ne coûte presque rien en risque. Il ne se justifie que si l'utilisateur tient à garder un contact avec le copy-trading. Le choix de la copie **ne doit pas** se faire sur la performance passée (biais du survivant ; voir 01/02). Sur le critère du risque :
  - FundManagerZech est la plus diversifiée (99 instruments, top 3,6 %, bêta ≈ 0,8-0,95) ;
  - robchamow est la plus risquée (bêta 1,4-1,5) ;
  - leandrool fait doublon avec robchamow et avec VWCE.

### 4.1 Mécanique concrète (à exécuter seulement après un « go » explicite de l'utilisateur pour chaque opération)

**Option B :**
1. **Arrêt de chaque copie en mode « Close » / « Vendre tout »**, jamais « Garder / Detach » (≈ 1 000 $ de commissions évités). L'API correspondante est `closeCopyTradingViaPost` avec `unregisterType: "Close"`, mais l'utilisateur peut le faire dans l'application.
2. **Quand** : un jour ouvré, entre 14:45 et 16:15 UTC (NY et Xetra ouverts, même fenêtre qu'ADR-024).
   - Avant 15:20 UTC pour qu'Oslo (≈ 9 % des positions) soit encore ouvert. Les positions de HK et Tokyo (≈ 7 %) seront fermées à la réouverture de leur marché.
   - La crypto est en continu.
   - Il n'y a aucun « bon moment » : la date est neutre en espérance.
3. **Montant attendu** : ≈ 5 875 $ (5 885 $ moins ≈ 10 $ de spread), qui reviennent en cash USD sur le compte Trading. La valeur bouge d'ici là.
4. **Réallocation chiffrée** sur un total de ≈ 11 474 $, avec une cible de 80 % VWCE, soit ≈ 9 180 $ :
   - acheter **≈ 5 875 $ de VWCE.DE** depuis le solde USD (≈ 0,15 % de frais ≈ 9 $), dans la même séance ;
   - sur le compte EUR, **≈ 250 € de VWCE.DE** et **≈ 1 110 € de XEON.DE** ;
   - coussin final : cash USD 1 086 $ (9,5 %) + XEON ≈ 1 110 € (10,5 %) ≈ 20 % ;
   - si l'utilisateur préfère tout le compte EUR en XEON, VWCE fait 77,6 % : écart négligeable.
5. Les apports de 140 €/mois restent en XEON jusqu'à fin 2028 (ADR-024 inchangé).

**Option C** (exemple : garder FundManagerZech, ≈ 1 696 $ = 14,8 %) :
- fermer les 3 autres copies en mode « Close » (≈ 4 185 $) ;
- acheter ≈ 4 180 $ de VWCE + ≈ 245 € de VWCE depuis l'EUR ; XEON ≈ 1 115 € ;
- **porter le CSL à 5 %** ;
- règle écrite à l'avance : si la copie dépasse **20 %** du compte, retirer des fonds (montant négatif ; réalignement proportionnel, pas de commission) pour revenir à 15 %. Aucune autre intervention.

**Option D** : retirer chaque mois ou chaque trimestre une fraction fixe des copies (montant négatif ou « Close » copie par copie) et l'investir en VWCE. Calendrier fixé à l'avance, par exemple 1/4 par trimestre. Pas de mode « Detach ».

### 4.2 Ce que cela implique pour ADR-024

- **Amendement nécessaire quelle que soit l'option** : la règle 80/20 et toutes les mesures de risque se mesurent sur le **compte total** (compte Trading + compte Cash EUR, copies comprises). L'exclusion du copy-trading laisse aujourd'hui 51 % du compte hors règle. Or c'est ce compte total que l'utilisateur voit baisser.
- Si **B** : supprimer l'exception « copy-trading exclu ». Le compte devient 80 % VWCE / 20 % cash USD + XEON. Pas d'autre changement.
- Si **C** : la copie conservée compte comme actions (bêta pris à 1). Elle est plafonnée à 15 % (seuil d'action à 20 %), avec un CSL de 5 % et aucune nouvelle copie. VWCE = 80 % − la part de la copie. Il faut écrire noir sur blanc qu'il s'agit d'un **satellite sans edge démontré, toléré par choix**, comme pour la part de 80 %.
- Si **A** (déconseillé) : au minimum, mettre les 1 360 € en XEON (A2 plutôt que A1), porter le CSL de robchamow à 5 % et accepter une dispersion de ±1,2-1,5 k€ en 2 ans. Le texte d'ADR-024 « faire comme le marché » ne serait alors plus vrai pour la moitié du compte.

## 5. Verdicts

| # | Conclusion | Verdict | Motif |
|---|---|---|---|
| 1 | Copies = 51 % du compte total ; 91 % actions, 4 % crypto, 3 % CFD ×10, 4 % cash ou monétaire | ROBUSTE | données réconciliées à ±0,5 % par 3 méthodes |
| 2 | Part d'actions du compte : 86 % (€ en VWCE) / 73 % (€ en XEON) | ROBUSTE | arithmétique sur des données réconciliées |
| 3 | Paris sectoriels et géographiques (défense +17 pts, Norvège 10 %, techno −13 pts, 19 % hors indice) | PLAUSIBLE | classement manuel ; poids de l'indice approximatifs ; ordres de grandeur sûrs |
| 4 | Active share des copies ≈ 81 % ; compte total ≈ 44-52 % | PLAUSIBLE | poids indice approximatifs (±30 %) ; conclusion « pas un doublon de VWCE » robuste |
| 5 | Bêta des copies ≈ 1,0-1,15, écart de suivi ≈ 8,5 %/an | PLAUSIBLE | positions d'aujourd'hui seulement ; rotation des traders non modélisée |
| 6 | Garder les copies avec les € en XEON ≈ +2 pts de P(−25 %) ; avec les € en VWCE ≈ +6,5 pts | classement ROBUSTE / niveaux FRAGILES | modèle ; fins de mois ; sensibilité 7-16 % |
| 7 | Garder les copies = dispersion ±1,2-1,5 k€ en 2 ans pour une espérance nulle | PLAUSIBLE | dépend de l'écart de suivi (6-16 %) et de l'hypothèse alpha = 0 |
| 8 | Pas de commission sur les trades copiés ; friction 0,3-0,9 %/an | PLAUSIBLE | pages officielles ; rotation et conversion inconnues |
| 9 | « Detach » puis ventes manuelles ≈ 1 000 $ | ROBUSTE | texte d'aide eToro ; 1 018 positions |
| 10 | CSL = valeur restante ; 5 et 10 % inertes ; robchamow à −43 % | ROBUSTE (définition) / PLAUSIBLE (seuil, probabilité ≈ 10 %) | spécification API + aide ; « fonds réalisés » calculés comme valeur − PnL latent |
| 11 | B ≥ D ≈ C1 > C2 > A2 >> A1 sous l'hypothèse alpha = 0 | PLAUSIBLE | conditionnel à l'absence de compétence démontrée (01/02) |
| 12 | Les copies ont surperformé (rendements « ann » du §2.1) | **RÉFUTÉ comme preuve** | biais de recul : poids d'aujourd'hui appliqués au passé |

## 6. Ce qui n'est PAS démontré

- La compétence des traders : ce n'est pas le rôle de ce rapport. L'alpha est fixé à 0. Une compétence robuste démontrée par 01/02 remonterait C, pas A1.
- La rotation réelle des copies et le coût de conversion sur les titres non USD.
- Le poids exact des titres dans le FTSE All-World à la date du jour : la fiche MSCI n'a pas pu être lue.
- Le comportement du CSL en séance quotidienne : le modèle est en fins de mois, donc la probabilité réelle est plus élevée.
- La gestion fiscale des 1 018 clôtures : ignorée par consigne, mais de toute façon sans commission.

## 7. Sources et scripts

- eToro, aide « Do I pay a commission when trading stocks » : https://www.etoro.com/help/fees-and-charges/do-i-pay-a-commission-when-trading-stocks-on-etoro/
- eToro, frais : https://www.etoro.com/trading/fees/ ; conversion : https://etoro.com/trading/fees/conversion
- eToro, Copy Stop Loss : https://www.etoro.com/help/copy-trading-and-smart-portfolios/what-is-copy-stop-loss-us/ ; CopyTrader « how it works » : https://www.etoro.com/copytrader/how-it-works/
- eToro Public API v1.441.0, spécifications `registerCopyTrading` (champ `mirrorSLPercentage`) et `closeCopyTradingViaPost` (`Close` / `Detach`), lues via get-route-spec (lecture seule).
- Rapports précédents : `../../2026-12-strategie/01_allocation/RAPPORT.md`, `05_validation/RAPPORT.md`, `04_implementation/RAPPORT.md` ; `../../../11-decisions.md` (ADR-024) ; `../../../02-strategie.md`.

Scripts (dans ce dossier, lecture seule des données, rien dans `backend/`) :
- `instruments.py` (métadonnées et cotations) ;
- `reconcile.py` ;
- `exposure.py` ;
- `fetch_prices.py` (cache dans le scratchpad) ;
- `risk_hist.py` ;
- `costs.py` ;
- `mc.py` (`python3 mc.py` ; variante `python3 mc.py eq_us 1971-02`) ;
- `stress.py`.

Sorties : `out_*.txt` / `out_*.csv`.
