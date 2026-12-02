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
