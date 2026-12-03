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
