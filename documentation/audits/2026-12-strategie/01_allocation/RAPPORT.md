# 01 · Allocation & horizon — rapport

> Section 1 écrite le 2026-12-02 AVANT tout calcul de résultat (pré-enregistrement).
> Les sections 2 à 6 sont complétées après exécution des scripts.

## 1. Question et critères écrits d'avance

**Question.** Capital ≈ 4 100 $ (≈ 3 760 € au cours EUR/USD 1,089 du 2026-11-23) + 140 €/mois,
pour une dépense en EUR dans 2, 3, 4 ou 5 ans, drawdown supportable −25 %, objectif
« comme le marché ». Quelle part d'actions, quel défensif, quelle trajectoire ?

**Grille FIXÉE avant les calculs** (aucune variante ajoutée après coup sans être listée en §2) :

| Dimension | Valeurs |
|---|---|
| Part actions `e` | 0, 20, 40, 60, 80, 100 % |
| Défensif `D` | MON (monétaire EUR), OCT (oblig. 2 ans couvertes EUR), OMT (oblig. 5 ans couvertes EUR), MIX (50 MON / 50 OMT), LIVA (livret A 1,7 % net, hors eToro) — **références de base : MIX et LIVA** |
| Actions | US (CRSP/FF marché total, 1976-07+) non couvert en EUR — **base** ; Monde développé (FF Developed, 1990-07+) — variante |
| Or | 60/30/10 et 40/50/10 (actions / MIX / or) |
| Glide paths (horizon supposé connu, cible révisée tous les 12 mois) | GP-A : e = min(80, 20 × années restantes) ; GP-B : e = min(50, 10 × années restantes) ; GP-C : 60 % puis 0 % sur les 12 derniers mois — défensif MIX |
| Rebalancement | R-ann (base) : apports vers les poches sous-pondérées + rebalancement annuel si écart > 5 pts (ventes imposées) ; R-none : apports au poids cible, jamais de vente |
| Méthode | M1 (base) block bootstrap stationnaire, bloc moyen 12 mois, 10 000 trajectoires, rendements en excès du monétaire EUR + taux monétaire prospectif 2,5 % ; M2 = M1 bloc 24 mois ; M3 = bootstrap des rendements bruts historiques ; M4 = fenêtres historiques glissantes réelles (tous les mois de départ) |
| Coûts | C-EUR (base) : ETF UCITS cotés en EUR depuis le compte EUR eToro, 0 commission, 0 conversion, spread 0,10 %/ordre ; C-USD : idem + conversion 0,75 % à chaque versement et au retrait final |
| Horizons | 2, 3, 4, 5 ans |
| Fiscalité | PFU 30 % sur plus-values nettes réalisées (rebalancements + liquidation finale), report des moins-values ; ETF de capitalisation ; livret A exonéré |

**Critères de compatibilité avec le profil (écrits avant les calculs)** — une allocation est
« compatible » à l'horizon H si, sous M1 / C-EUR / R-ann :

- (a) P(drawdown max en cours de route ≤ −25 %) ≤ 5 % (drawdown sur l'indice de performance, TWR) ;
- (b) CVaR 5 % du résultat final net (valeur nette d'impôt / somme versée − 1) ≥ −10 %.

« Les actions deviennent raisonnables à partir de H » = horizon à partir duquel une
allocation à ≥ 50 % d'actions satisfait (a) et (b). La part d'actions recommandée à H est la
plus grande valeur de la grille satisfaisant (a) et (b). Contrôle de robustesse : la même
allocation doit aussi satisfaire (a) et (b) sous M2 et M3 ; dans M4, toute fenêtre historique
réelle franchissant −25 % est signalée (« fragile ») même si le critère probabiliste passe.

**Critère glide path** : un glide path n'est retenu que s'il améliore le CVaR 5 % final d'au
moins 2 pts face à l'allocation fixe d'exposition actions moyenne comparable, sans dégrader la
médiane de plus de 1 pt de rendement annualisé. Sinon : « rien ne bat le simple ».

**Critère défensif** : un défensif obligataire (OCT/OMT/MIX) n'est préféré au LIVA que si sa
médiane nette d'impôt dépasse celle du LIVA d'au moins 0,5 pt/an à part actions égale sans
dégrader (a)/(b).

### 1 bis. Addendum pré-enregistré (2026-12-02, après la précision « mariage ≈ 2 ans, pas tout le capital », AVANT tout calcul)

Cas de base désormais : **deux poches**. Montant mariage W fixé d'avance en euros comme une
fraction f ∈ {25, 50, 75 %} du capital projeté à 2 ans **à rendement nul**
(3 760 + 24 × 140 = 7 120 €) → **W = 1 780 €, 3 560 €, 5 340 €** (dépense fin 2028 = mois 24).

Stratégies comparées (mêmes trajectoires aléatoires, appariées) :

| Code | Description |
|---|---|
| S1 « séparé » | Poche mariage sur LIVA (livret A 1,7 %), dotée de la valeur actualisée de W prélevée sur le capital initial, complétée si besoin par une part fixe des apports mensuels ; le reste (capital + apports restants) va à la poche long terme (LT) investie à `e_LT` actions / MIX. |
| S1-eq | Variante : poche mariage elle-même à 20 % actions / 80 % LIVA (mêmes dotations). |
| S2 « unique fixe » | Un seul portefeuille à exposition actions agrégée identique à S1 au départ ; au mois 24 on vend au prorata de quoi encaisser W **net du PFU** ; puis il continue à `e_LT`. |
| S3 « unique glide » | Un seul portefeuille, actions à e_LT × (1 − f) jusqu'au mois 24 (cible annuelle), retrait de W net d'impôt, puis remonte à e_LT. |

`e_LT` ∈ {40, 60, 80, 100 %}. Mesures : P(manque au mariage : net disponible < W), manque moyen
dans les 5 % pires cas, richesse totale nette à 5 et 10 ans (médiane, CVaR 5 %), impôts payés,
drawdown max de la poche LT et du total.

**Critère poche mariage (avant calcul)** : la poche mariage doit avoir P(perte vs versé) ≤ 10 %
et CVaR 5 % ≥ −5 % à 2 ans (dépense datée non reportable).
**Critère poche LT** : critères (a) et (b) du §1 évalués à 5 et 10 ans ; part actions LT
recommandée = la plus grande valeur satisfaisant (a) et (b) à 10 ans.
**Critère séparé vs unique** : S1 est préféré si P(manque au mariage) est plus faible d'au moins
2 pts à richesse totale médiane à 10 ans au moins égale (tolérance −1 %) ; sinon le plus simple
(un portefeuille) l'emporte.

**Variantes d'hypothèses ajoutées avant calcul** (sensibilité, pas d'optimisation) :
M1-edm = M1 avec prime actions recentrée à +4 %/an au-dessus du monétaire (l'historique US
1976-2026 est exceptionnellement favorable) ; M1-bdm = M1 avec excès obligataires recentrés à
+0,5 %/an (OMT) et +0,2 %/an (OCT) (la baisse séculaire des taux 1981-2020 gonfle l'historique).
Horizons 3-5 ans du §1 conservés en sensibilité pour un portefeuille à objectif unique.

### 1 ter. Corrections d'entrées (2026-12-03, AVANT lecture des résultats ; règles inchangées)

Informations vérifiées transmises par l'agent implémentation, intégrées comme **entrées**
(les règles et critères ci-dessus ne changent pas) :
- capital = 4 100 $ (≈ 3 760 €) **+ 1 220 € de cash EUR** → C0 = 4 980 € (seule la part USD
  subit une conversion) ; d'où, par la règle f × capital projeté à rendement nul
  (4 980 + 24 × 140 = 8 340 €) : **W = 2 085 €, 4 170 €, 6 255 €** ;
- conversion eToro = **0,6 %** (au lieu de 0,75 %) ; ETF US = CFD sur ce compte → seuls des
  ETF UCITS réels sont modélisés (C-EUR ≈ VWCE/XEON cotés en EUR, C-USD ≈ CSPX/VWRA) ;
- cash EUR chez eToro rapporte 0 % → le « monétaire » MON = ETF XEON, pas le cash eToro ;
- PFU 2026 = 31,4 % → **variante** M1-pfu314 (la base pré-enregistrée reste 30 %) ;
  LEP 2,5 % → variante M1-LEP pour la poche mariage (si éligible).
- Ajout d'une mesure informative : P(drawdown fin de mois ≤ −20 %), proxy d'un −25 %
  quotidien (le drawdown quotidien affiché par eToro est plus profond, cf. §6).

### 1 quater. Décision utilisateur (2026-12-03, avant exécution de `run_pockets.py`)

Livret A et LEP écartés par l'utilisateur : **la poche mariage reste sur eToro, en monétaire
EUR (XEON, ≈ 0,10 %/an, PFU sur la plus-value à la sortie)**. Dans §1 bis, « LIVA » est donc
remplacé par MON pour S1, S1-eq et S2 ; LIVA n'est conservé qu'en comparaison (S1-LIVA).
Dotation de la poche mariage calculée à 1,5 %/an net (XEON ≈ 2,4 % brut × (1 − 30 %) ≈ 1,7 %,
moins une marge). La variante M1-LEP est supprimée. Le critère « défensif » du §1 (LIVA vs
obligations) devient informatif.

### 1 quinquies. Décisions utilisateur suivantes (2026-12-03) et analyses ajoutées

Ajoutées **après** lecture de la grille §1 mais **avant** tout résultat deux-poches :
- **option B** : la limite −25 % ne s'applique plus à la poche long terme (baisses de −40 à
  −50 % acceptées) ; elle reste valable pour la poche mariage et, si possible, pour le total
  jusqu'au mariage → mesure ajoutée : drawdown du total (mariage + LT) sur les 24 premiers mois ;
  poche LT comparée à 80 % et 100 % actions (VWCE ; reste XEON) ; défensif LT = XEON au lieu de
  MIX (décision utilisateur, §1 quater).
- **montant du mariage inconnu, peut-être nul** → `run_regret.py` : 5 stratégies fixées
  d'avance (A tout LT ; B « progressif » = capital en LT, 140 €/mois vers XEON jusqu'à fin
  2028 ; C25/C50 = poche XEON dotée aujourd'hui pour 25/50 % ; D = tout XEON jusqu'à fin 2028)
  × besoin réel {0, 25, 50, 75 %}. Le mariage est payé en vendant XEON d'abord. Règle de choix
  (**non pré-enregistrée** : formulée en rédigeant le §5, après lecture des résultats ; les
  5 stratégies, elles, ont été fixées avant calcul) : **regret maximal** sur les 4 besoins
  (écart de richesse médiane à 10 ans avec la meilleure stratégie du même scénario), sous
  contrainte P(drawdown total ≤ −25 % avant le mariage) ≤ 5 %, qui reprend le seuil du critère (a).

## 2. Données et méthode

### Séries (mensuelles, en EUR, point de vue d'un investisseur français)

Scripts : `fetch_data.py` (téléchargement vers le cache partagé
`…/scratchpad/strategie_data/`), `build_data.py` (construction), `sim_lib.py` (moteur),
`run_grid.py` (grille §1), `run_pockets.py` (deux poches §1 bis), `daily_vs_monthly_dd.py`
(calibration du drawdown), `analyze.py` (tables). Résultats : `results_grid.csv`,
`results_pockets.csv`, `results_wedding_pocket.csv`.

| Actif | Source | Période | Rdt géo. annuel EUR | Vol. |
|---|---|---|---|---|
| Actions US (EQ) | CRSP marché total = Fama-French Mkt-RF + RF (sans biais de survivance), USD → EUR non couvert | 1976-07 → 2026-09 | 11,2 % | 17,5 % |
| Actions monde développé (variante, ≈ VWCE hors émergents) | Fama-French Developed Mkt-RF + RF, USD → EUR | 1990-07 → 2026-09 | 8,6 % (US sur la même période : 11,2 %) | 14,7 % |
| Monétaire EUR (MON ≈ XEON) | OCDE taux 3 mois Allemagne (FIBOR puis Euribor), taux du mois t-1 / 12 | 1976+ | 3,8 % | 0,9 % |
| Oblig. 2 ans couvertes EUR (OCT) | Obligation au pair UST 2 ans (FRED GS2) réévaluée chaque mois, + couverture : − T-bill 3 m + Euribor 3 m | 1976-07+ | 4,6 % | 2,6 % |
| Oblig. 5 ans couvertes EUR (OMT) | idem avec GS5 | 1976-07+ | 5,2 % | 4,8 % |
| Or | datahub gold-prices (LBMA, mensuel), USD → EUR | 1976+ | 6,4 % | 17,1 % |
| Livret A (LIVA) | constant 1,7 % net (taux au 2026-08-01), exonéré, hors eToro | — | 1,7 % | 0 |
| EUR/USD | OCDE CCUSSP01DEM650N (DEM × 1,95583, fin de période) jusqu'en 1998, puis FRED DEXUSEU (dernier cours du mois) | 1960+ | | |

Raccord EUR/USD contrôlé sur le recouvrement 1999-2023 : écart médian 0,26 % entre les deux
sources. Corrélations mensuelles 1976-2026 : actions/oblig. 5 ans −0,05, actions/or +0,15.
Échantillon commun de base : **1976-07 → 2026-09, 603 mois** (inclut 1987, 2000-02, 2008,
2011, 2020, 2022). Remarque : l'historique 1976-2026 est exceptionnellement favorable aux actions
US (11,2 %/an en EUR) et aux obligations (baisse séculaire des taux 1981-2020) → variantes
M1-edm / M1-bdm.

### Simulation

- **M1 (base)** : block bootstrap stationnaire (Politis-Romano, bloc moyen 12 mois, circulaire),
  10 000 trajectoires, mois tirés **conjointement** pour tous les actifs (corrélations et
  régimes conservés, aucune normalité supposée). On rééchantillonne les **excès de rendement
  sur le monétaire EUR historique** puis on ajoute un monétaire prospectif de 2,5 %/an
  (Euribor 3 m = 2,63 % en oct. 2026), pour ne pas importer les taux à 8-10 % des années 1980.
- M2 : bloc moyen 24 mois. M3 : rendements bruts historiques (taux du passé). M4 : **fenêtres
  historiques réelles glissantes**, un départ par mois (≈ 580 fenêtres à 2 ans, 484 à 10 ans ;
  fortement chevauchantes → ≈ 25 fenêtres indépendantes à 2 ans, 5 à 10 ans).
- M1-edm : prime actions recentrée à +4 %/an au-dessus du monétaire (au lieu de ≈ +7 %
  historique). M1-bdm : excès obligataires recentrés à +0,2 %/an (OCT) / +0,5 %/an (OMT).
  M1-dev : actions monde développé (1990+). M1-pfu314 : PFU 31,4 %.
- **Flux** : C0 = 4 980 € au mois 0 (dont 3 760 € en USD), 140 € au début de chaque mois.
- **Coûts (C-EUR, base)** : ETF UCITS cotés en EUR achetés depuis le compte EUR (0 commission,
  0 conversion) ; spread 0,10 %/ordre actions et obligations, 0,05 % monétaire, 0,15 % or ;
  frais courants 0,20 %/an actions (VWCE 0,19-0,22 %, CSPX 0,07 % : hypothèse prudente),
  0,20 % obligations couvertes, 0,10 % monétaire, 0,15 % or ; conversion 0,6 % unique sur la
  part USD du capital initial. **C-USD** : ETF en USD, conversion 0,6 % sur chaque apport et
  au retrait final.
- **Fiscalité CTO** : ETF de capitalisation (aucun impôt avant la vente) ; prix moyen pondéré
  par ligne ; PFU 30 % (variante 31,4 %) sur les plus-values nettes réalisées par période de
  12 mois, report des moins-values ; impôt de la liquidation finale déduit ; livret A exonéré.
  Les impôts des rebalancements sont payés « de l'extérieur » et retranchés de la richesse
  finale (approximation : leur coût d'opportunité est ignoré).
- **Rebalancement R-ann (base)** : chaque apport va aux poches sous-pondérées ; revue tous les
  12 mois, vente/achat vers la cible si une poche s'écarte de plus de 5 pts. **R-none** : apports
  au poids cible, jamais de vente.
- **Mesures** : résultat final net d'impôt / somme versée − 1 (médiane, quantile 5 %, CVaR 5 %
  = moyenne des 5 % pires), probabilité de finir sous la somme versée, TRI annualisé (TRI de
  l'investisseur, flux réels), drawdown maximal de l'indice de performance (TWR, **fins de
  mois**), P(drawdown ≤ −25 %) et P(≤ −20 %).

### Liste exhaustive des variantes simulées

- Grille §1 : 26 allocations (e ∈ {0,20,40,60,80,100} × D ∈ {MON,OCT,OMT,MIX,LIVA}, 100 % commun)
  + 2 avec or + 3 glide paths = 31 sous M1 / C-EUR / R-ann ; + 11 allocations (MIX, LIVA) en
  R-none et 11 en C-USD ; + 11 allocations (MIX, LIVA) sous chacune des méthodes M2, M3, M4,
  M1-edm, M1-bdm, M1-dev, M1-pfu314 ; × 4 horizons → **520 simulations** (cf. `results_grid.csv`).
- Deux poches §1 bis (défensif = XEON après §1 quater) : 3 montants W × 4 e_LT × 5 stratégies
  (S1, S1-eq, S1-LIVA, S2, S3) sous M1, M1-dev, M3, M4 et 3 stratégies (S1, S2, S3) sous M1-edm,
  M1-USD, M1-pfu314 → 348 lignes ; poche mariage seule : e ∈ {0, 20, 40 %, LIVA} sous
  M1/M1-dev/M3/M4, e = 0 sous les autres → 57 lignes (`results_pockets.csv`,
  `results_wedding_pocket.csv`).
- Montant inconnu (§1 quinquies, `run_regret.py`) : 5 stratégies (A, B, C25, C50, D) × besoin réel
  {0, 25, 50, 75 %} × poche LT {80, 100 %} × méthodes {M1, M1-dev, M1-edm, M4} → 160 simulations
  (`results_regret.csv`).
- Aucune variante n'a été retirée ni ajoutée après lecture des résultats. La première exécution
  de la grille (C0 = 3 760 €, conversion 0,75 %) a été remplacée par celle-ci suite aux
  corrections d'entrées du §1 ter ; elle n'a pas été analysée (fichier hors dépôt). Seul un test
  de fumée du moteur (8 allocations à 2 ans) a été lu avant le pré-enregistrement des deux poches.
- Nombre total de configurations : ≈ 1 090. Aucune n'est « sélectionnée » sur la performance :
  les critères (a)/(b) sont des contraintes de risque fixées d'avance, pas des maximisations
  de rendement ; il n'y a donc pas de correction de tests multiples au sens d'un test d'edge.

## 3. Résultats

Sauf mention contraire : M1 (bootstrap, monétaire prospectif 2,5 %), C-EUR, R-ann, PFU 30 %,
C0 = 4 980 € + 140 €/mois. « Résultat » = valeur nette d'impôt et de frais / somme versée − 1.
Drawdowns = fins de mois (un −25 % quotidien correspond à environ −20 % en fin de mois, §3.7).

### 3.1 Un seul objectif, défensif XEON : quelle part d'actions ? (grille §1)

| H (ans) | actions | P(finir sous le versé) | médiane | CVaR 5 % | TRI médian /an | drawdown 5 % pire | P(DD ≤ −25 %) | P(DD ≤ −20 %) | compatible (a)+(b) |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 % | 0 % | +2.5 % | +2.5 % | 1.5 % | 0 % | 0.0 % | 0.0 % | oui |
| 2 | 20 % | 9 % | +4.6 % | -3.6 % | 2.8 % | -7 % | 0.0 % | 0.0 % | oui |
| 2 | 40 % | 16 % | +6.7 % | -10.3 % | 4.1 % | -15 % | 0.1 % | 0.8 % | non (b, de justesse) |
| 2 | 60 % | 19 % | +8.6 % | -16.6 % | 5.2 % | -23 % | 2.9 % | 11.8 % | non |
| 2 | 80 % | 21 % | +10.6 % | -22.8 % | 6.4 % | -31 % | 13.1 % | 21.3 % | non |
| 2 | 100 % | 23 % | +12.4 % | -28.9 % | 7.5 % | -38 % | 21.3 % | 33.8 % | non |
| 3 | 20 % | 5 % | +6.7 % | -2.5 % | 2.9 % | -8 % | 0.0 % | 0.0 % | oui |
| 3 | 40 % | 12 % | +9.6 % | -9.5 % | 4.1 % | -17 % | 0.3 % | 2.3 % | oui |
| 3 | 60 % | 15 % | +12.4 % | -16.3 % | 5.2 % | -27 % | 6.6 % | 19.2 % | non |
| 3 | 100 % | 20 % | +17.9 % | -29.4 % | 7.4 % | -43 % | 32.5 % | 48.1 % | non |
| 5 | 0 % | 0 % | +5.8 % | +5.8 % | 1.6 % | 0 % | 0.0 % | 0.0 % | oui |
| 5 | 20 % | 2 % | +10.6 % | +0.0 % | 2.9 % | -9 % | 0.0 % | 0.0 % | oui |
| 5 | 40 % | 7 % | +15.2 % | -6.9 % | 4.1 % | -20 % | 0.9 % | 5.9 % | oui |
| 5 | 60 % | 10 % | +19.7 % | -14.0 % | 5.2 % | -31 % | 13.6 % | 31.8 % | non |
| 5 | 80 % | 12 % | +24.2 % | -21.0 % | 6.3 % | -41 % | 34.9 % | 50.1 % | non |
| 5 | 100 % | 15 % | +28.9 % | -28.1 % | 7.4 % | -50 % | 50.5 % | 67.9 % | non |

Part d'actions maximale compatible (a)+(b), toutes méthodes (entre crochets : avec le proxy
« −25 % quotidien » = P(DD fin de mois ≤ −20 %) ≤ 5 %) :

| méthode | défensif | 2 ans | 3 ans | 4 ans | 5 ans |
|---|---|---|---|---|---|
| M1 | MIX (½ XEON, ½ oblig. 5 ans couvertes) | 40 % [40] | 40 % [40] | 40 % [40] | 40 % [40] |
| M1 | LIVA ≈ XEON | 20 % [20] | 20 % [20] | 40 % [40] | 40 % [20] |
| M2 (blocs 24 m) | MIX / LIVA | 40 / 20 | 40 / 20 | 40 / 40 | 40 / 40 |
| M3 (historique brut) | MIX / LIVA | 40 / 40 | 40 / 40 | 40 / 40 | 40 / 40 |
| M4 (fenêtres réelles) | MIX / LIVA | 40 / 20 | 40 / 20 | 40 / 40 | 40 / 40 |
| M1-edm (prime actions 4 %) | MIX / LIVA | 20 / 20 | 40 / 20 | 40 / 20 | 40 / 20 |
| M1-dev (monde développé) | MIX / LIVA | 40 / 20 | 40 / 20 | 40 / 20 | 40 / 40 |
| M1-bdm, M1-pfu314 | MIX / LIVA | identiques à M1 | | | |

**Lecture.** Avec un seul objectif à 2-5 ans et −25 %, la réponse est **« peu d'actions »** :
20 à 40 % selon le défensif, et jamais ≥ 50 % sur 2-5 ans (même à 5 ans, 60 % d'actions donne
13,6 % de chances de passer −25 % et un CVaR de −14 %). Le critère qui casse en premier est (b)
(CVaR) à 2 ans, puis (a) (drawdown) dès 3 ans. Plus l'horizon s'allonge, plus le drawdown en
cours de route s'aggrave (P(DD ≤ −25 %) à 100 % actions : 21 % à 2 ans, 51 % à 5 ans, 76 % à
10 ans) : l'horizon réduit la probabilité de **perte finale**, pas celle de **voir** −25 %.
Pré-enregistré « actions raisonnables à partir de H » : **aucun H ≤ 5 ans** sous la contrainte
−25 % ; à 10 ans (poche LT, reste en XEON), la plus grande part satisfaisant (a)+(b) est 40 %
(60 % : P(DD ≤ −25 %) = 28 %). C'est pourquoi l'option B de l'utilisateur (tolérance −40/−50 %
sur la poche LT) change la réponse pour cette poche — et seulement pour elle.

### 3.2 Défensifs, or, glide paths, rebalancement, coûts

- **XEON ≈ Livret A après impôt** : à 0 % d'actions, TRI net 1,52 %/an (XEON, 2,5 % − 0,10 % de
  frais − PFU) contre 1,53 % (LIVA). Le choix de rester sur eToro ne coûte rien en espérance.
- **Obligations** : MIX rapporte +0,2 à +0,4 pt/an de TRI de plus que LIVA/XEON à part d'actions égale
  et améliore le CVaR (40 % actions, 2 ans : −8,8 % vs −10,3 %) ; l'oblig. 5 ans seule (OMT) a
  P(perte) = 20 % à 2 ans sans actions. Critère pré-enregistré (+0,5 pt/an) **non atteint** →
  les obligations ne sont pas retenues ; de plus, leur avantage repose sur un historique
  1976-2026 de baisse des taux (avec M1-bdm la part compatible ne change pas). Fragile.
- **Or** (10 %) : médiane +0,3 à +0,4 pt/an, CVaR et drawdown légèrement **pires** → réfuté
  comme amortisseur dans ce cadre.
- **Glide paths** : à exposition moyenne égale (interpolée), gain de CVaR ≤ 1,3 pt (GP-A à 5 ans :
  −9,3 % vs −10,6 %), ≤ 1,0 pt pour GP-B, GP-C toujours pire. Critère (≥ 2 pts) non atteint :
  **rien ne bat l'allocation fixe la plus simple** quand l'horizon est court.
- **Rebalancement** : R-none (apports au poids cible, aucune vente) ≈ R-ann (médiane identique
  à ±0,2 pt, CVaR meilleur de 0,3 à 0,9 pt car pas de ventes imposées) → rebalancer **par les
  apports**, ne jamais vendre pour rebalancer.
- **Coûts** : ETF en USD (C-USD, conversion 0,6 % sur chaque apport + sortie) coûte ≈ 0,4-0,5 pt/an
  de TRI à 2 ans et 0,2 pt/an à 10 ans vs ETF cotés en EUR. **PFU 31,4 %** au lieu de 30 % :
  −0,2 à −0,6 pt de résultat cumulé, aucune conclusion ne change.

### 3.3 Poche mariage (2 ans, XEON) — montant dédié dès aujourd'hui

| W (mariage) | dotation XEON aujourd'hui | apport mensuel pris | P(manque) XEON | manque moyen 5 % pires | P(manque) 20 % actions | gain médian des 20 % actions |
|---|---|---|---|---|---|---|
| 2 085 € (25 %) | 2 029 € | 0 € | 0 % (M1) ; 24 % (M3/M4) | 0 € ; 73-77 € | 25 % | +52 € |
| 4 170 € (50 %) | 4 065 € | 0 € | 0 % ; 23-24 % | 0 € ; 147-154 € | 24 % | +105 € |
| 6 255 € (75 %) | 4 980 € (tout) | 47 € | 0 % ; 23-24 % | 0 € ; 202-212 € | 23 % | +151 € |

Les manques sous M3/M4 viennent des périodes historiques à taux nuls/négatifs (2015-2021) : le
risque d'une poche XEON est un **risque de taux**, borné à ≈ 3-4 % de W. Mettre 20 % d'actions
dans la poche mariage passe de justesse le critère pré-enregistré (P(perte) 8-9 %, CVaR −3 à −5 %)
mais donne 1 chance sur 4 de ne pas avoir W pour un gain médian de 50 à 150 € : **0 % d'actions**.

### 3.4 Poche long terme (10 ans), reste en XEON — 80 % vs 100 % actions

| méthode | actions | P(perte) 5 ans | P(perte) 10 ans | médiane 5 ans | médiane 10 ans | CVaR 5 % 10 ans | TRI méd. 10 ans | DD médian | DD 5 % pire | P(DD ≤ −40 %) | P(DD ≤ −50 %) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1-dev (≈ VWCE) | 80 % | 15 % | 8 % | +18 % | +36 % | −18 % | 5.7 % | −26 % | −48 % | 18 % | 4 % |
| M1-dev (≈ VWCE) | 100 % | 17 % | 10 % | +21 % | +43 % | −26 % | 6.6 % | −33 % | −58 % | 32 % | 16 % |
| M1 (US) | 80 % | 14 % | 7 % | +20 % | +43 % | −16 % | 6.7 % | −29 % | −47 % | 13 % | 3 % |
| M1 (US) | 100 % | 16 % | 8 % | +23 % | +53 % | −23 % | 7.8 % | −36 % | −58 % | 32 % | 13 % |
| M1-edm (prime 4 %) | 80 % | 21 % | 13 % | +14 % | +29 % | −25 % | 4.7 % | −30 % | −52 % | 21 % | 7 % |
| M1-edm (prime 4 %) | 100 % | 23 % | 16 % | +16 % | +33 % | −34 % | 5.4 % | −38 % | −63 % | 44 % | 20 % |
| M4 (fenêtres réelles) | 80 % | 12 % | 5 % | +24 % | +54 % | −11 % | 7.9 % | −29 % | −43 % | 20 % | 0 % |
| M4 (fenêtres réelles) | 100 % | 15 % | 6 % | +29 % | +66 % | −19 % | 9.3 % | −37 % | −53 % | 38 % | 22 % |

(poche LT de S1 pour W = 50 % : 915 € + 140 €/mois ; « perte » = valeur nette < somme versée.)
Passer de 80 % à 100 % rapporte ≈ +0,7 à +1,4 pt/an de TRI médian mais double la probabilité de
voir −40 % (≈ 1 sur 3) et multiplie par 3-4 celle de voir −50 % (13-22 %). Avec une tolérance
déclarée de « −40 à −50 % », **80 % est la part qui la respecte dans ≈ 95 % des cas** ; 100 % la
dépasse une fois sur six environ (en fins de mois ; plus souvent en quotidien).

### 3.5 Séparer les poches ou un portefeuille unique ? (pré-enregistré §1 bis, W = 50 %)

| stratégie (poche LT 80 %) | P(manque) | P(DD total ≤ −25 % avant mariage) | richesse médiane 10 ans | CVaR 5 % 10 ans | impôts médians |
|---|---|---|---|---|---|
| S1 séparé (poche XEON dotée) | 0 % | 0,0 % | 25 432 € | 14 965 € | 3 298 € |
| S2 unique, même composition, retrait au prorata | 0 % | 0,0 % | 25 128 € | 14 829 € | 3 158 € |
| S3 unique, actions 80 % × (1 − f) puis 80 % | 0 % | 0,1 % | 25 532 € | 14 959 € | 3 279 € |
| S1-LIVA (comparaison) | 0 % | 0,0 % | 25 431 € | 14 964 € | 3 298 € |

Écarts ≤ 1,6 % de richesse finale dans toutes les variantes (M1, M1-dev, M1-edm, M3, M4, USD,
PFU 31,4 %). P(manque) est nul partout → la règle pré-enregistrée (« S1 seulement s'il réduit le
manque d'au moins 2 pts ») donne **pas de différence : le plus simple l'emporte**. Sur eToro les
deux poches vivent de toute façon dans le même compte ; ce qui compte est **la part en XEON
jusqu'au mariage**, pas l'étiquetage. Interaction fiscale : payer le mariage en vendant des
actions au lieu de XEON n'augmente pas l'impôt total (S2 paie même un peu moins) mais l'avance et
réduit le capital qui compose ; l'effet est ≈ 1 % de la richesse finale. Le vrai risque fiscal
est ailleurs : **vendre des actions en moins-value au mauvais moment** (§3.6).

### 3.6 Montant inconnu (0 à 75 %) : regret des 5 stratégies (poche LT 80 % / 20 % XEON)

| stratégie | richesse méd. 10 ans si besoin 0 / 25 / 50 / 75 % | regret max (médiane) | P(vendre des actions en perte pour payer le mariage) besoin 25 / 50 / 75 % | P(DD total ≤ −25 % avant le mariage) | DD total 5 % pire |
|---|---|---|---|---|---|
| A tout LT maintenant | 33 094 / 29 589 / 26 053 / 22 455 € | 0 € | 22 / 22 / 22 % | **13,5 %** | −31 % |
| **B progressif** | 32 812 / 29 334 / 25 854 / 22 282 € | **282 €** | **0 / 0 / 23 %** | **3,8 %** | −24 % |
| C25 poche 2 085 € dotée | 32 741 / 29 301 / 25 799 / 22 218 € | 353 € | 0 / 23 / 23 % | 1,3 % | −22 % |
| C50 poche 4 065 € dotée | 32 371 / 28 896 / 25 459 / 21 915 € | 722 € | 0 / 0 / 23 % | 0,0 % | −12 % |
| D tout XEON jusqu'à fin 2028 | 31 825 / 28 349 / 24 886 / 21 422 € | 1 269 € | 0 / 0 / 0 % | 0,0 % | 0 % |

(M1, actions US. Somme versée sur 10 ans : 21 780 € ; « regret » = écart avec la meilleure
stratégie pour le même besoin.) Robustesse du regret max et de P(DD total ≤ −25 %) :

| méthode | A | B | C25 | C50 | D |
|---|---|---|---|---|---|
| M1-dev (≈ VWCE) | 0 € / 11,3 % | 179 € / 3,8 % | 251 € / 1,9 % | 527 € / 0 % | 892 € / 0 % |
| M1-edm | 0 € / 15,3 % | 156 € / 5,0 % | 165 € / 2,3 % | 366 € / 0 % | 678 € / 0 % |
| M4 (fenêtres réelles) | 0 € / 18,2 % | 373 € / 3,9 % | 505 € / 0,4 % | 820 € / 0 % | 1 481 € / 0 % |
| M1, poche LT à 100 % | 0 € / 21,8 % | 382 € / 12,1 % | 489 € / 9,0 % | 970 € / 0 % | 1 740 € / 0 % |

B accumule ≈ 3 420 € en XEON fin 2028 ; avec les ≈ 20 % de XEON de la poche LT, le total XEON
couvre un besoin jusqu'à ≈ 50 % sans toucher aux actions. **B coûte 160 à 370 € de médiane à
10 ans (≈ 1 %) et divise par 3-4 la probabilité de voir le total passer −25 % avant le mariage**
(13-18 % → 4-5 %). A est le meilleur en médiane mais, si le mariage coûte, il y a ≈ 1 chance sur
4-5 de devoir vendre des actions en moins-value fin 2028. Avec une poche LT à 100 %, aucune
stratégie sauf C50/D ne tient −25 % sur le total (B : 12 %).

### 3.7 Calibrage drawdown quotidien vs fins de mois (`daily_vs_monthly_dd.py`)

S&P 500 en EUR, 1999-2026, fenêtres glissantes : le drawdown quotidien dépasse celui de fin de
mois de 5,5 pts en médiane (14 pts dans les 5 % pires cas, mars 2020). À 2 ans, 100 % actions :
P(DD quotidien ≤ −25 %) = 31 % contre 21 % en fin de mois. Toutes les probabilités de drawdown
de ce rapport sont donc **optimistes** ; la colonne « P(DD ≤ −20 %) » en donne l'ordre de
grandeur quotidien.

## 4. Robuste / fragile / réfuté

**Robuste** (toutes méthodes M1-M4, monde ou US, prime réduite, PFU 31,4 %, coûts USD) :
- objectif unique à 2-5 ans avec −25 % ⇒ 20-40 % d'actions au plus ; ≥ 50 % jamais compatible ;
- poche mariage : 0 % d'actions ; XEON ≈ livret A après PFU (écart < 0,05 pt/an) ;
- glide paths et or n'apportent rien de mesurable ; rebalancer par les apports suffit ;
- séparer ou non les poches change < 2 % de la richesse finale ; seul compte le montant en XEON ;
- stratégie « progressive » B : regret ≤ 1,7 % de la richesse médiane, P(DD total ≤ −25 % avant
  le mariage) 4-5 % avec une poche LT à 80 % (contre 11-18 % en investissant tout maintenant) ;
- 100 % actions sur 10 ans : P(DD ≤ −50 %) = 13-22 % ; 80 % : 0-7 %.

**Fragile** :
- niveaux de rendement : l'historique 1976-2026 (11,2 %/an en EUR pour les actions US) est
  exceptionnel ; avec une prime de 4 % (M1-edm) les médianes LT baissent d'un tiers et
  P(perte à 10 ans) passe de 7-8 % à 13-16 % ;
- avantage des obligations (+0,4 pt/an) : dépend de la baisse séculaire des taux ;
- les drawdowns sont mesurés en fins de mois (sous-estimation, §3.7) ;
- M4 : ≈ 25 fenêtres indépendantes à 2 ans, ≈ 5 à 10 ans — anecdotique pour les queues.

**Réfuté / non retenu** : or comme amortisseur ; glide paths « classiques » ; 20-40 % d'actions
dans la poche mariage ; ETF en USD (coût de conversion sans contrepartie) ; obligations 5 ans
seules comme défensif à 2 ans (P(perte) 20 %).

## 5. Recommandation pour ce profil

Niveau de confiance : **élevé** sur la structure (part XEON jusqu'à fin 2028, pas d'actions dans
l'argent du mariage, ETF EUR) ; **moyen** sur 80 % vs 100 % dans la poche LT (question de
tolérance, pas de données) ; **faible** sur les rendements chiffrés (dépendent de la prime future).

1. **Un seul compte eToro, deux lignes : VWCE (actions monde, EUR) et XEON (monétaire EUR).**
   Pas d'or, pas d'obligations, pas d'ETF en USD, pas de glide path.
2. **Stratégie B « progressive »** (montant du mariage inconnu, peut-être nul) :
   - aujourd'hui : le capital (≈ 4 980 €) en **80 % VWCE / 20 % XEON** (≈ 3 985 € / 995 €) ;
   - **chaque mois jusqu'à fin 2028 : les 140 € vont en XEON** (≈ 3 420 € accumulés fin 2028,
     soit ≈ 4 400 € de XEON avec la part LT → couvre un mariage jusqu'à ≈ 4 000-4 400 €,
     ≈ 50 % du capital projeté, sans vendre d'actions) ;
   - **revue dans 12 mois (déc. 2027)** : si le budget mariage est connu et dépasse ≈ 4 400 €,
     doter tout de suite la différence en XEON (vers C50) ; s'il est nul, rediriger les apports
     vers 80/20 ;
   - **après le mariage** : apports vers la cible 80/20 (rebalancement par les apports, sans
     vente) ; le reliquat XEON non dépensé est réinvesti progressivement vers la cible.
   Coût attendu de cette prudence : ≈ 160-370 € à 10 ans (≈ 1 %) ; gain : la probabilité que le
   compte entier passe −25 % avant le mariage tombe de ≈ 14 % à ≈ 4 % (fins de mois), et on ne
   vend jamais d'actions en moins-value pour payer le mariage si le besoin reste ≤ 50 %.
3. **Poche long terme : 80 % VWCE / 20 % XEON** plutôt que 100 % : −0,7 à −1,4 pt/an de TRI
   médian, mais P(DD ≤ −50 %) ≈ 4 % au lieu de ≈ 16 %, ce qui reste dans la tolérance déclarée
   (−40/−50 %). 100 % VWCE n'est raisonnable que si l'utilisateur est sûr de ne pas vendre à
   −50 % (≈ 1 chance sur 6 de le vivre en 10 ans).
4. **Fiscalité CTO** : ETF de capitalisation ; ne jamais vendre pour rebalancer ; payer le
   mariage avec XEON (plus-value ≈ 2-3 %, PFU ≈ 30 € par 1 000 €) ; vendre des actions en
   moins-value réalise une perte reportable 10 ans, mais au pire moment — c'est ce que B évite.
5. **Comparaison sans risque** : livret A 1,7 % (et XEON après PFU ≈ 1,5-1,7 %) rapporterait
   ≈ 8 340 € versés → ≈ 8 550 € à 2 ans. Le portefeuille recommandé fait mieux en médiane à
   10 ans (≈ 31 000-32 800 € si aucun mariage selon US/monde, vs ≈ 24 150 € en livret A au même
   rythme), avec une probabilité de finir sous la somme versée de ≈ 5-13 % à 10 ans selon la
   prime (poche 80 %).

Message franc : **pour l'argent du mariage, la bonne quantité d'actions est zéro** ; pour le
reste, « faire comme le marché » est possible à 80 % actions si l'on accepte d'y voir ≈ −30 %
une fois sur deux et −50 % environ une fois sur vingt-cinq (0-7 %) en 10 ans.

## 6. Limites

- Rendements futurs inconnus : le bootstrap rejoue 1976-2026 (US) ou 1990-2026 (monde
  développé) ; VWCE inclut ≈ 10 % d'émergents non modélisés ; aucune série ne garantit l'avenir.
- Monétaire prospectif fixé à 2,5 % pendant 10 ans (pas de modèle de taux) ; livret A fixé à
  1,7 %. Une baisse des taux réduit le rendement de XEON (risque borné à quelques % de W).
- Drawdowns en fins de mois (sous-estimés de ≈ 5 pts en médiane vs quotidien) ; pas de modèle
  du comportement (vente panique) ni de la volatilité intra-mois.
- Fiscalité simplifiée : PFU sur année glissante, impôt payé hors portefeuille, pas
  d'interaction avec les autres revenus (copy-trading, option barème) ; moins-values finales non
  valorisées. PFU 2026 31,4 % testé en variante seulement.
- Coûts eToro figés (spread 0,05-0,15 %, conversion 0,6 %, frais VWCE ≈ 0,19-0,22 %, modélisés
  à 0,20 %) ; une remise Club ou une hausse de frais changerait peu les conclusions.
- Obligations couvertes reconstruites à partir de taux US (pas d'indice EUR long) ; or : série
  mensuelle datahub (moyenne ou fin de mois non documentée).
- Le capital initial est supposé disponible en cash ; vendre les 14 lignes actuelles pour
  passer à VWCE/XEON réalise des plus/moins-values (PFU) non modélisées ici.
- Règle de choix « regret maximal » formulée après lecture des résultats (§1 quinquies) ; les
  stratégies et toutes les autres règles ont été fixées avant calcul.
