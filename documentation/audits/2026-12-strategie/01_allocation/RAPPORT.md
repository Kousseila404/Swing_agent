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
| Actions monde développé (variante) | Fama-French Developed Mkt-RF + RF, USD → EUR | 1990-07 → 2026-09 | — | — |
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
