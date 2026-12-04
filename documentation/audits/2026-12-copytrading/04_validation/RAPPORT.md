# 04 · Validation statistique de la recherche copy-trading (2026-12-04)

Validateur quantitatif. Lecture seule : aucun ordre, aucun appel eToro, rien écrit hors de ce dossier.
Impôt ignoré (consigne). Les recalculs ont été faits localement à partir des JSON/CSV des agents 01 à 03.

## Résumé (10 lignes)

1. **Le résultat réel est ROBUSTE** : +785 $ (+15,4 %) sur 5 098 $ versés, recoupé par trois méthodes à ±1 %.
2. **Le retard sur MSCI World est ROBUSTE en signe, mais −511 $ est le cas le MOINS défavorable**. Avec des versements cohérents avec les lots datés, on obtient −511 à −588 $. Si l'écart copieur/trader vient de frictions plutôt que de versements tardifs, on va jusqu'à ≈ −1 800 $.
3. **La réconciliation des P&L est ROBUSTE**. 01 et 03 concordent sur les chiffres. Seul 01 identifie correctement « openPnl » comme P&L total : réalisé + latent = 637 $ contre 649 $, un écart de 1,9 % dû à l'heure des instantanés.
4. **« Aucune compétence démontrée » est ROBUSTE pour les 4 traders**. FundManagerZech n'est significatif que si l'on suppose qu'au plus 3 ou 4 traders ont été regardés (p unilatéral 0,013 à 0,018).
5. **« Persistance RÉFUTÉE » (01) est exagéré : il faut dire NON DÉMONTRÉ**. Les tests postérieurs à la copie ont 14 à 27 % de puissance. Les alphas observés depuis la copie restent à 0,8-1,6 erreur-type des alphas historiques.
6. **Le classement MC est partiellement robuste**. « A1 est l'option la plus risquée » est ROBUSTE. « A2 est plus risqué que B » est FRAGILE : à β = 1,0 (le β mesuré sur 2 ans est 0,96), A2 tombe à 7,4-7,7 % contre 7,9 % pour B. Ce qui est robuste, c'est la dispersion non rémunérée de A.
7. **Contradiction 01/03 sur le copy stop-loss de robchamow** : 500 $ (≈ −60 %) selon 01, ≈ 702 $ (−43 %) selon 03. La définition « valeur restante » est ROBUSTE, le seuil est FRAGILE. Au seuil −60 %, P(déclenchement sur 2 ans) ≈ 2-3 %, contre 10 % au seuil −43 %.
8. **Close plutôt que Detach : ROBUSTE** (documenté). **Commissions nulles en copie : PLAUSIBLE** (documenté, non vérifiable sur relevé).
9. **Recommandation B : justifiée sous alpha = 0**, ce qui est l'hypothèse correcte faute d'edge démontré. **B contre C1 est indiscernable en risque et en espérance** : c'est un choix de préférence, pas un résultat.
10. **02 contient une erreur** (§3.4) : il lit le copy stop-loss 5 % comme une perte de −5 %. 01 et 03 le réfutent.

## Tableau des verdicts

| # | Point | Verdict | Raison courte |
|---|---|---|---|
| 1a | Résultat réel +785 $ / +15,4 % | **ROBUSTE** | valeur − financement net (API), recoupé par unités × bid ±1 % |
| 1b | Écart vs MSCI World, signe négatif | **ROBUSTE** (sous lots datés) | −511 à −588 $ si versements cohérents avec les lots ; de −674 à +274 $ seulement si on admet des calendriers arbitraires |
| 1c | Montant ≈ −511 $ | **FRAGILE** (borne optimiste) | ignore les frictions de copie ; robchamow n'a aucun lot d'ajout ; jusqu'à ≈ −1 800 $ |
| 2 | Réconciliation −477 / +651 / +1 114 | **ROBUSTE** | 01 et 03 concordent sur les chiffres ; seul 01 explique openPnl ; Σ invested identique au centime |
| 3a | « Aucune compétence démontrée » (4 traders) | **ROBUSTE** | aucun t ne passe une correction multi-tests au-delà de N ≈ 4 ; Zech est significatif seulement si N ≤ 3-4 |
| 3b | « Persistance RÉFUTÉE » (01 §3.4) | **FRAGILE → NON DÉMONTRÉ** | puissance de 14 à 27 % ; données compatibles avec alpha = 0 comme avec l'alpha historique |
| 3c | Simulation de chance de 02 (N = 595) | **ROBUSTE** | reproduite : t moyens des 4 premiers = 3,21 / 2,87 / 2,70 / 2,58 |
| 3d | petelu = pari défense | **PLAUSIBLE** | α tombe à t 0,94 avec un facteur défense UE ; panier maison équipondéré, RHM sous-pondéré |
| 3e | Zech contestable ? | **NON DÉMONTRÉ, non réfuté** | R² 0,11 : benchmark inadapté ; facteurs non testés (petites capis value mondiales hors US, shipping 2021, Chine) ; test « hors 2020-21 » biaisé |
| 4a | A1 la plus risquée | **ROBUSTE** | A1 ≥ 12,1 % dans toutes les variantes, contre 7,9 % pour B |
| 4b | A2 > B en P(−25 %) | **FRAGILE** | A2 < B à β 1,0 / TE ≤ 8,5 % (table de sensibilité de 03) ; β mesuré 0,96-1,14 |
| 4c | B ≈ C1 ≈ D | **ROBUSTE** | écarts ≤ 0,3 pt, du niveau du bruit MC |
| 4d | Niveaux 7,9 / 9,6 / 14,4 % | **FRAGILE** | modèle, fins de mois, 1990+ ; US 1971+ : 13,7 / 15,6 / 21,1 % |
| 5a | CSL = valeur restante | **ROBUSTE** | spec API + aide eToro + les copies ont survécu à −15/−21 % avec un CSL de 5 % |
| 5b | robchamow : vente vers −43 %, P ≈ 10 % | **FRAGILE** (contredit par 01 : 500 $, −60 %, P ≈ 2-3 %) | 03 calcule une base ; 01 lit le champ API |
| 5c | Close plutôt que Detach (≈ 1 000 $ évités) | **ROBUSTE** (mécanisme) / PLAUSIBLE (montant) | texte d'aide officiel ; 1 018 positions |
| 5d | Commissions nulles sur les trades copiés | **PLAUSIBLE** | 2 pages officielles ; relevé non disponible ; sans effet sur le +785 $, qui est net |
| 6 | Option B plutôt que C | **PLAUSIBLE** (B domine faiblement) ; **B contre C1 = préférence** | sous alpha = 0, C1 n'apporte rien et ajoute ±0,5 k€ de dispersion ; le risque est identique |

---

## 1. Résultat réel et écart vs MSCI World

```
QUESTION : la copie a-t-elle fait mieux ou moins bien qu'un ETF monde, à versements identiques ?
RÉSULTAT : +785 $ (+15,4 %) ; écart vs URTH −511 $ (01) ; recalcul −511 à −588 $ (lots) ; jusqu'à −1 795 $ (tout versé au début)
           (n = 1 trajectoire, 4 copies, 2023-12 → 2026-12, réalisé = hors échantillon par nature)
SIGNIFICATIVITÉ : sans objet (comptabilité, pas inférence). Cela décrit ce qui s'est passé, pas ce qu'il faut attendre.
BIAIS DÉTECTÉS : l'attribution « 100 % calendrier » (01) n'est pas prouvée pour robchamow ; frais de conversion EUR→USD des dépôts non comptés
VERDICT : ROBUSTE en signe, FRAGILE en montant ; −511 $ est la borne la moins défavorable.
PROCHAINE MESURE UTILE : GET /api/v1/trading/info/real/pnl (depositSummary daté), enregistré par script.
```

**Le gain réel.** valeur − financement = 5 883,47 − 5 098,33 = 785,14 $. Le calcul indépendant unités × bid + cash (03, `out_reconcile.txt`) donne 5 869 $ : écart −0,25 %. Le résultat n'intègre pas les frais de conversion EUR→USD des dépôts : en EUR, il est donc un peu surestimé.

**Robustesse du signe** (recalcul à partir de `copier_effective_deposit_date.json`, `sources/idx_daily.csv` et `trader_gain_history`) :

| Hypothèse sur les versements | leandrool | Zech | robchamow | petelu | Total |
|---|---|---|---|---|---|
| 01 : date effective unique | −267 | −99 | −78 | −68 | **−511 $** |
| Lots datés de 01 (`deposit_batches_evidence.json`), suivi parfait | −158 à −235 | −142 | inatteignable* | −50 | **−511 à −588 $** |
| Tout versé au début (l'écart copieur/trader est alors une friction) | −785 | −771 | −161 | −79 | **≈ −1 795 $** |
| Calendrier arbitraire à 2 dates, suivi parfait (bornes LP) | −289 / +174 | −198 / +111 | −119 / −21 | −68 / +11 | −674 / +274 $ |

\* robchamow : 01 ne trouve aucun lot d'ajout. Le multiple du copieur (×1,241) est pourtant inférieur à celui du trader depuis le début de la copie (×1,320). Il reste donc 8 pts inexpliqués : soit des dépôts invisibles (lots entièrement clôturés), soit une **friction de copie**. Cela contredit en partie la phrase de 01 « ce n'est pas un défaut de copie ». Le suivi sur 2 semaines (écart ≤ 0,6 pt) ne peut pas exclure une dérive de ≈ 3 pts/an.

Pour que l'écart devienne positif, il faudrait un calendrier où l'argent arrive surtout tôt (fin 2023), et que l'écart copieur/trader soit malgré tout dû au calendrier. Ces deux conditions sont incompatibles avec les lots observés. **Le signe est robuste, le montant ne l'est pas, et l'erreur probable va dans le sens défavorable.**

## 2. Réconciliation des P&L : 01 et 03 concordent-ils ?

```
QUESTION : −477 $ (Σ pnl positions) vs +651 $ (openPnl) vs +1 114 $ (closedPnl)
RÉSULTAT : Σ invested(positions) = financement + réalisé + crédits − cash, au centime pour les 4 copies (6 251,72 $) ;
           réalisé + latent = 1 114,46 − 477,40 = 637,06 $, contre mirrorPositionsPnl 649,43 $ (Δ 12,4 $, 1,9 %)
SIGNIFICATIVITÉ : identité comptable
BIAIS DÉTECTÉS : instantanés à 5 min d'écart (positions 10:30, aggregate 10:35) → Δ 12 $
VERDICT : ROBUSTE — « openPnl » = P&L total (réalisé + latent) ; (closed + open)/invested compte le réalisé deux fois.
```

- **Concordance chiffrée** : 03 trouve Σ invested ≈ invested + closedPnl « à moins de 16 $ près ». Ces ≤ 16 $ sont exactement les « crédits hors P&L − cash » de 01 (leandrool 14,73 − 1,24 = 13,5 ; Zech 91,86 − 76,26 = 15,6 ; robchamow 9,0 ; petelu 0,9). **Pas de contradiction numérique.**
- **Divergence d'interprétation** : 03 écrit que openPnl a « une autre définition, non élucidée ». 01 l'élucide, avec la spec API et l'identité ci-dessus. 03 est simplement en retard sur 01 et ses conclusions d'exposition n'en dépendent pas.
- **Précision** : l'expression « vérifié au centime » de 01 vaut pour l'identité des montants investis, **pas** pour réalisé + latent = openPnl (Δ 1,9 %).
- La nature des +136 $ de « crédits » (dividendes ?) n'est pas vérifiée (01 le dit).

## 3. Compétence des traders

```
QUESTION : les alphas CAPM (8-17 %/an, t 1,4-2,2) traduisent-ils une compétence ?
RÉSULTAT : meilleur t = 2,24 (Zech, NW 2,13, 127 mois, IS) ; depuis la copie, t de −0,60 à +0,63 (OOS, 16-36 mois)
SIGNIFICATIVITÉ : p unilatéral Zech 0,013 (OLS) / 0,018 (NW) ; Bonferroni N=4 : 0,054-0,070 ; N=20 : 0,27-0,35 ; N=595 : 1.
                  Zech n'est significatif à 5 % que si N ≤ 3,8 (OLS) / 2,9 (NW) candidats examinés.
                  Simulation de chance de 02 reproduite : t moyens des 4 premiers parmi 595 = 3,21 / 2,87 / 2,70 / 2,58.
BIAIS DÉTECTÉS : sélection après coup (ROBUSTE) ; survivants (595 PI visibles) ; benchmark inadapté pour Zech (R² 0,11) ;
                 test « hors 2020-2021 » = retrait a posteriori des meilleures années (biaisé contre le trader) ;
                 tests OOS de faible puissance ; t de « 4 copies mélangées » (2,94) = portefeuille construit après coup
VERDICT : « aucune compétence démontrée » ROBUSTE ; « persistance réfutée » NON DÉMONTRÉ (formulation de 01 trop forte).
PROCHAINE MESURE UTILE : 36 mois de plus de suivi OOS par trader ; régression Zech sur petites capis value mondiales + shipping.
```

**Puissance des tests postérieurs à la copie** (recalcul à partir de `trader_alpha_robustness.json`). Si le vrai alpha était l'alpha historique, la probabilité d'obtenir t > 2 depuis la copie ne serait que de 16 % (leandrool), 27 % (Zech), 14 % (robchamow) et 17 % (petelu). Les alphas observés depuis la copie sont à z = −0,9, −0,8, −1,1 et −1,6 de l'alpha historique. **On ne peut ni confirmer ni rejeter.** « RÉFUTÉ pour la période observée » (01 §3.4) doit se lire NON DÉMONTRÉ. La sous-performance des 4 en 2026 (11 mois, écart de suivi 13-27 %, deux traders corrélés à 0,73) est du bruit.

**FundManagerZech, le seul cas discutable.**
- C'est le seul trader avec t > 2, sur 10,6 ans, avec un β faible (0,42). Sa diversification est réelle (corrélation 0,33). Contre le Russell 2000 Value, son t **monte** à 2,62 : la value US à petites capis n'explique donc pas son alpha.
- Mais il ne survit à aucune correction pour plus de 3 ou 4 candidats, et son R² de 0,11 signifie que MSCI World décrit mal son risque.
- Facteurs non testés :
  - petites capis value hors US ;
  - transport maritime 2020-21 (DAC/ZIM, tag « Marine Shipping ») ;
  - Chine/HK.
- Sa 2ᵉ moitié (t 0,77) et sa période depuis la copie (t 0,63) sont compatibles à la fois avec 0 et avec ≈ +5 %/an.
- Verdict : **non démontré, non réfuté**. L'estimation bayésienne de 02 (≈ +3 %/an avant frictions, avec τ = 3 %) est la meilleure description, et elle est hypothétique.

**petelu, attribution défense.**
- Le sens est robuste : l'alpha passe de 17 % à 7-10 % (t ≈ 1) dès qu'on ajoute la défense européenne.
- Le niveau ne l'est pas : le panier est fait maison et équipondéré, alors que RHM pèse ≈ 40 % chez petelu.
- 02 utilise ITA (défense US), qui est le mauvais benchmark pour un portefeuille RHM/KOG/RR.
- Verdict PLAUSIBLE.

**Écart entre 01 et 02** : alpha de Zech 12,2 % (t 2,24) contre 13,4 % (t 2,43). La différence vient du traitement du taux sans risque. Sans incidence sur la conclusion.

## 4. Monte Carlo et classement des options

```
QUESTION : le classement A1 > A2 > B ≈ C1 ≈ D en P(compte ≤ −25 % en 2 ans) tient-il ?
RÉSULTAT : base β 1,10 / TE 8,5 % : B 7,9 %, A2 9,6 %, A1 14,4 %, C1 7,8 %, D 7,6 % (20 000 chemins, bootstrap 1990+, fins de mois)
SIGNIFICATIVITÉ : erreur MC ≈ ±0,2 pt (nombres aléatoires communs) ; B/C1/D indiscernables
BIAIS DÉTECTÉS : β supposé 1,10 alors que 03 mesure 0,96 (2 ans) et 1,14 (5 ans) ; un seul régime de rendement ; fins de mois
VERDICT : A1 la plus risquée ROBUSTE ; A2 > B FRAGILE ; niveaux FRAGILES.
```

- **Contradiction interne à 03** : le texte annonce un « classement ROBUSTE à toutes les variantes ». Or sa propre table de sensibilité (`out_mc_eq_dev.txt`) donne, à β = 1,00 :
  - A2 = 7,4 % (TE 6 %) et 7,7 % (TE 8,5 %), donc **en dessous de B (7,9 %)** ;
  - A2 = 8,6 % à TE 12 %.

  Avec le β mesuré sur 2 ans (0,96), A2 et B sont à égalité en risque de baisse.
- **Ce qui est robuste** :
  - A1 est la plus risquée dans toutes les variantes (≥ 12,1 % contre 7,9 %) ;
  - A1 et A2 ont une dispersion finale contre B de −0,8 à −2,3 k€ / +0,9 à +3,3 k€ dans toutes les variantes, pour une espérance nulle.
- **Conséquence** : l'argument contre A est la **dispersion non rémunérée**, pas le risque de −25 %. 03 le dit au §2.2 (iii), mais le résumé insiste sur les probabilités.
- **Rappel** : la contrainte de −25 % porte sur l'argent du mariage, placé en XEON dans toutes les options. Ces probabilités concernent le compte affiché, ce qui est un critère comportemental légitime mais pas la contrainte elle-même.

## 5. Faits opérationnels

| Fait | 01 | 02 | 03 | Validation |
|---|---|---|---|---|
| CSL = % de valeur **restante** | oui (§4.4) | **non** : lit 5 % comme −5 % (§3.4) | oui (spec `mirrorSLPercentage` + aide) | ROBUSTE. 02 a tort : un CSL de « −5 % » aurait fermé leandrool et Zech, qui ont subi −15 à −21 % |
| Seuil robchamow | **500 $** (champ `mirrorStopLoss` lu dans l'API, non archivé) → ≈ −60 % | — | **≈ 702 $** = 50 % × (valeur − latent) → −43 % | **Contradiction.** La base de 01 n'est égale ni au financement ni à valeur − latent pour les autres copies (leandrool 1 838, Zech 1 632, petelu 1 075) : eToro semble mettre à jour le montant par événements. La valeur lue par 01 est préférable. P(déclenchement sur 2 ans), modèle de 03 : **10,1 % à −43 %, 2,6 % à −60 %** (β 1,45), 1,0-1,9 % si β = 1,2-1,4. FRAGILE ; à lire dans l'appli |
| Seuils 5 % / 10 % inertes | oui | — | oui | ROBUSTE (−90 à −95 %) |
| Close plutôt que Detach | — | — | oui, texte d'aide | ROBUSTE (mécanisme). Montant ≈ 1 018 $ PLAUSIBLE (les crypto ont un barème différent) |
| Commissions nulles en copie | — | — | 2 pages officielles | PLAUSIBLE (non vérifiable sur relevé). Sans effet sur le +785 $ historique, qui est déjà net |
| Taille minimale d'une position | — | 1 $ | 0,50 $ | Contradiction mineure, non tranchée ; sans effet sur la décision |

Dans tous les cas, la conclusion opérationnelle ne change pas : si une copie est gardée, son CSL est mis à 5 % (inerte) ; si elle est arrêtée, c'est en mode « Close ».

## 6. Recommandation B contre C

```
QUESTION : B (tout arrêter, ≈ 80 % VWCE / 9,5 % cash USD / 10,5 % XEON) vs C (1 copie ≤ 15 %)
RÉSULTAT : sous alpha = 0 : écart de médiane C1−B = −40 €, P(−25 %) 7,8 % vs 7,9 %, dispersion C1−B ±0,5 k€ ;
           arithmétique de B vérifiée (3 034 + 5 875 + 270 = 9 179 $ = 80,0 % de 11 474 $ ; cash 1 086 $ = 9,5 % ; XEON 1 110 € ≈ 10,4 %)
SIGNIFICATIVITÉ : B et C1 statistiquement indiscernables en risque et en espérance
BIAIS DÉTECTÉS : la sélection de Zech pour C « sur le risque » coïncide avec le meilleur historique (risque de chasse à la performance)
VERDICT : B PLAUSIBLE (domination faible : moins de frictions, pas de dispersion, simple) ; B contre C1 = choix de préférence.
```

- **Ce qui est un résultat** :
  - aucune compétence démontrée, d'où alpha = 0 comme hypothèse de travail ;
  - garder les copies n'ajoute pas d'espérance et ajoute de la dispersion ainsi que 0,1 à 0,7 pt/an de frictions ;
  - A1 est l'option la plus risquée ;
  - les copies sont un portefeuille actif concentré (active share ≈ 81 %), pas un doublon de VWCE.
- **Ce qui reste un choix de l'utilisateur** :
  - garder ou non un satellite sans edge, « pour le plaisir » ou pour apprendre : c'est le seul argument en faveur de C ;
  - le niveau de 80 % d'actions sur le compte total (ADR-024, recherche précédente) ;
  - placer les 1 360 € en VWCE (≈ 250 €) ou entièrement en XEON (écart de 2,4 pts sur VWCE, négligeable) ;
  - sortir en une fois ou en plusieurs fois : D est une règle de timing sans edge, son seul intérêt est psychologique.
- L'amendement d'ADR-024 (règle 80/20 mesurée sur le compte total, copies comprises) relève de la cohérence de mesure, pas de la statistique. Il est fondé.

## Contradictions entre agents (récapitulatif)

1. **CSL de robchamow** : 500 $ / −60 % (01) contre 702 $ / −43 % (03). La probabilité de 10 % avancée par 03 dépend de son seuil.
2. **openPnl** : élucidé par 01, « non élucidé » pour 03. Les chiffres concordent.
3. **Définition du CSL** : 02 §3.4 se trompe, 01 et 03 ont raison.
4. **Persistance** : 01 conclut « RÉFUTÉ », alors que la puissance des tests ne permet que NON DÉMONTRÉ. 02, plus prudent, conclut FRAGILE.
5. **Classement MC** : 03 le dit « ROBUSTE à toutes les variantes », alors que sa propre sensibilité met A2 ≤ B à β = 1,0.
6. **Attribution de l'écart copieur/trader** : 01 l'attribue entièrement au calendrier des versements, ce qui n'est pas établi pour robchamow (aucun lot d'ajout). La date effective Sep-Oct 2024 retenue par 01 pour robchamow n'est étayée par aucun lot.
7. **Écarts mineurs** : position minimale 1 $ (02) contre 0,50 $ (03) ; corrélation leandrool/robchamow 0,73 (01, rendements des traders) contre 0,94 (03, positions actuelles). Ce sont des objets différents, pas une contradiction.

## Calculs refaits ici (reproductibles, sans écriture)

- Bornes du contrefactuel par programmation linéaire sur les mélanges de deux dates, et sur les lots datés : `copier_effective_deposit_date.json`, `sources/idx_daily.csv`, `trader_gain_history_2026-12-04.json`.
- Identités P&L : `data/mirror_positions_2026-12-04.json`, `copier_real_results_2026-12-04.json`.
- Alignement mensuel URTH vérifié (mars 2020 = −13,1 %) : pas de décalage, donc pas de look-ahead dans les régressions.
- Maximum des t sous hypothèse de chance (t de Student à 75 ddl, 4 000 tirages), p-values Bonferroni/Šidák, puissance des tests postérieurs à la copie.
- P(seuil CSL de robchamow) aux seuils −43 % et −60 %, avec le bootstrap de 03 (`alloc_monthly_eur.csv`, scratchpad).
