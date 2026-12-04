# 04 · Validation statistique, 2ᵉ passe : rapports 05, 06, 07 (2026-12-04)

Validateur quantitatif. Lecture seule : aucun ordre, aucun appel eToro, rien d'écrit hors de ce fichier.
Impôt ignoré (consigne). Recalculs faits dans le scratchpad à partir des données de 01, 05, 06 et 07.

## Résumé (10 lignes)

1. **07 fixe le montant** : à flux identiques, le retard sur URTH est de **−501 $ [−570 ; −435]**. Je le reproduis à −501,1 $ par un calcul indépendant. Ma borne de −1 800 $ (04, 1c) est **réfutée**, et j'avais tort d'écrire que l'erreur probable allait dans le sens défavorable.
2. **Le périmètre « 4 copies » est lui-même un échantillon de survivants.** Le compte a eu **13 copies, dont 9 arrêtées**. La copie 9933693 seule (≥ 3 606 $ engagés pendant 20 mois, +87 $) a probablement fait ≈ −1,1 k$ de moins qu'URTH. Le coût total du copy-trading face à l'indice est donc vraisemblablement de −1 à −1,6 k$, et non de −0,5 k$ (montant NON DÉMONTRÉ).
3. **05 lève ma réserve 3b.** Sur l'univers, il n'y a pas de persistance exploitable au sommet ni chez les traders peu risqués. Ce résultat est ROBUSTE en direction, puisque le biais du survivant joue en faveur de la persistance et qu'on ne la trouve pas. La pente de shrinkage b ≈ 0,085 (borne haute ≈ 0,16) est reproduite à partir des 8 cohortes.
4. **Deux libellés « RÉFUTÉ » de 05 et 06 sont trop forts** : V1 de 05 (Q5 > univers) et V11 de 06 (alpha de la poche). Il faut lire NON DÉMONTRÉ, avec un effet ≈ 0. C'est la même erreur que celle que j'avais relevée dans 01.
5. **06 lève ma réserve 3e.** Le placebo QQQ/BTC (α FF6 +13,1 %, t 2,94) et les alphas de Zech sont reproduits à l'identique. Les petites capis value hors US n'expliquent rien (ROBUSTE) ; le shipping n'est « réfuté » qu'avec un proxy faible (PLAUSIBLE).
6. **La part crypto de l'alpha de Zech est FRAGILE**, et non PLAUSIBLE : elle dépend de 2017. Sans cette année, l'alpha résiduel après BTC vaut +10,1 % (t 2,28). Cela ne change rien au verdict, car ce t reste sous le seuil de sélection (≈ 3) et ne passe pas la correction de Holm.
7. **07 lève ma réserve 5b** : le seuil de robchamow est de 500 $, lu dans deux routes et conforme à la spec, ce qui correspond à −59,7 % et P ≈ 2-3 % sur 2 ans. Le « 8 pts inexpliqués » de 04 était un **artefact** : le trader a fait +3,0 % du 1er au 4 juillet 2024, avant le début de la copie. Ce chiffre est vérifié ici.
8. **Ma réserve 1c est levée** pour les 4 copies. Elle est remplacée par une réserve plus large : le coût d'opportunité des 9 copies fermées n'est pas mesuré.
9. **B contre C1** : alpha ≈ 0 est maintenant soutenu par trois approches indépendantes (univers, facteurs, comptabilité). B domine faiblement, et c'est ROBUSTE en signe. L'écart d'espérance est négligeable (+3 à −50 $/an sur la copie gardée), le risque est identique.
10. **Ce qui reste un choix de l'utilisateur** : garder ou non une copie ≤ 15 % sans espérance positive. L'historique de 13 copies dont 9 abandonnées est une donnée comportementale à peser par l'utilisateur, pas une statistique.

## Tableau des verdicts

| # | Conclusion (rapport) | Verdict | Raison courte |
|---|---|---|---|
| **05-a** | Sélectionner sur le gain ou le Sharpe passé n'apporte pas de surperformance exploitable (V1, V3) | **ROBUSTE** (direction) | grand N reproduit : Q5 médiane +19,5 % contre univers +18,8 % et World +30,8 % ; mensuel \|t\| ≤ 1,1 ; le biais du survivant joue *pour* la persistance et elle reste absente au sommet |
| 05-a' | Libellé « RÉFUTÉ » pour Q5 > univers | **trop fort → NON DÉMONTRÉ** | Q5 − univers ≈ +2 pts en moyenne sur 23 mois (IC de Spearman +0,10) ; une seule cohorte, choc commun ignoré |
| **05-b** | Q5 ne bat pas MSCI World (V2) | **ROBUSTE** pour 2025-26 / **PLAUSIBLE** en général | 32 % battent World malgré le biais du survivant ; une seule cohorte, un seul régime (marché porté par les méga-capis US et le dollar) |
| **05-c** | Signal alpha 36 → 24 mois, tous traders (V4) | **FRAGILE** | t 3,5-4,4, mais ≈ 5 blocs indépendants, 10/108 tests à \|t\| > 2, tous sur un seul critère ; porté par les traders volatils, ceux que le biais du survivant favorise |
| **05-d** | Aucune persistance chez les traders copiables, vol ≤ 30 % (V5) | **PLAUSIBLE** | −0,6 %/an (t −0,1) ; ≈ 68 éligibles, donc Q5 ≈ 14 traders ; exclut > +8 %/an sur Q5−Q1, mais pas sur la règle top-10 (IC jusqu'à +11) |
| **05-e** | La règle « comme l'utilisateur » bat l'univers (V6) | **NON DÉMONTRÉ** (ROBUSTE en tant que non-démonstration) | +1 à +3 pts/an, t ≤ 0,7, IC95 ≈ [−7 ; +11] |
| **05-f** | Shrinkage : alpha futur ≈ 0 à +1 %/an pour les 4 (V8) | **PLAUSIBLE** | b = +0,085 reproduit à partir des 8 b par cohorte (de −0,05 à +0,24) ; borne haute ≈ 0,16. Le niveau (C0 / Cm3) dépend d'une hypothèse sur μ. Le β de Zech utilisé (0,43) est périmé (06 : 0,53-0,86) |
| 05-g | Biais du survivant ≈ +7-8 pts/an, effacé à 10 %/an de disparitions totales | **PLAUSIBLE** (ordre de grandeur) | simulation hypothétique ; le vrai taux n'est pas mesurable avec l'API |
| **06-a** | L'alpha FF6 de robchamow et leandrool est un artefact big tech + BTC (V1, V2) | **ROBUSTE** | placebo 85 % QQQ + 15 % BTC reproduit : α FF6 +13,1 % (t 2,94) ; alpha différentiel t ≤ 0,86 |
| **06-b** | petelu = pari défense UE et aérien (V4) | **ROBUSTE** | t de 0,9 à 1,4 avec tous les proxys défense UE, dont DFNS ; lève la réserve « panier maison » de 04 (3d) |
| **06-c** | Zech : résidu non démontré (V5) | **ROBUSTE** (non-démonstration) | α PRE +13,6 % (t 2,49) reproduit ; p Holm 0,11-0,33 ; seuil de sélection ≈ 3 ; concentré en 2020-21 (+44 %, t 2,49, 24 mois) |
| 06-d | Une moitié de l'alpha de Zech est de la crypto (V8) | **FRAGILE** (06 dit PLAUSIBLE) | post hoc ; hors 2017, β BTC 0,145, mais α ne baisse qu'à +10,1 % (t 2,28) ; BTC plafonné à ±30 % : α +8,3 % (t 1,79) |
| 06-e | Shipping : pas l'explication (V6) | **PLAUSIBLE** (06 dit RÉFUTÉ) | proxy = moyenne équipondérée de 2 puis 3 titres (ZIM dès 2021-02) ; une ligne isolée peut avoir compté |
| 06-f | Petites capis value hors US : pas l'explication (V7) | **ROBUSTE** | FF6 ex-US + DLS : α +13,2 % (t 2,52), inchangé |
| **06-g** | Zech n'est plus un diversifiant à faible β (V9) | **ROBUSTE** | β 0,72 depuis 2022 (reproduit), R² 0,57-0,70, contre 0,11 sur l'historique complet |
| 06-h | La poche réelle n'a pas d'alpha (V11, « RÉFUTÉ ») | **trop fort → NON DÉMONTRÉ** | 35 mois, \|t\| ≤ 1,4 ; 06 §8 écrit lui-même « ne permet pas d'exclure » ; en argent réel, 07 montre un retard |
| 06-i | Poche ≈ marché × 1,1 + 15-20 % BTC + 20 % Chine | **PLAUSIBLE** (chargements, pas détentions) | les détentions actuelles sont de ≈ 4-6 % crypto et ≈ 8 % Chine (03) : les poids RBSA captent des actions corrélées à la crypto et l'historique |
| **07-a** | Flux exacts (initial, dates, totaux d'ajouts) | **ROBUSTE** | `/real/pnl` + `aggregate-portfolio` concordants ; robchamow et petelu exacts |
| 07-b | Ajouts de leandrool et Zech en juin-sept. 2025 | **PLAUSIBLE** (fort) | lots de type 16, base du stop, cohérence du suivi |
| **07-c** | Retard −501 $ [−570 ; −435] contre URTH ; −482 € contre VWCE | **ROBUSTE** | reproduit à −501,1 $ (−181 / −156 / −106 / −58) ; conversion EUR dans le bon sens (EURUSD 1,17 → 1,086) ; frais de conversion des dépôts non comptés (quelques dizaines d'€) |
| 07-d | Scénario « tout versé au début » (−1 800 $, de 04) | **RÉFUTÉ** | versements initiaux de 300 / 250 / 333 $ |
| **07-e** | Coût de copie ≈ 0-2 %/an (≈ 0,7 pondéré) ; « ≤ 1 %/an » | robchamow −0,74 %/an **ROBUSTE** (exact) ; autres **PLAUSIBLE** | base du stop à ±1 %, soit ±0,8 pt/an sur 1,2 an ; leandrool −2 %/an dépasse 1 % |
| 07-f | « 8 pts inexpliqués » chez robchamow (04) | **RÉFUTÉ** (artefact de fenêtre) | juillet 2024 = −1,03 % sur le mois, contre −3,92 % du 05 au 31 juillet, donc +3,0 % du 1er au 4 juillet |
| **07-g** | Seuil CSL robchamow = 500 $ (−59,7 %) ; 702 $ (03) réfuté | **ROBUSTE** | 2 routes + spec + aide ; piège : tout mouvement de fonds remet le seuil à 50 % de la nouvelle valeur |
| 07-h | Arrêt en mode « Close », état « Pending Close » pour HK | **ROBUSTE** (documentation) | opérationnel, aucune inférence |
| **07-i** | 13 copies, dont 9 arrêtées, +238 $ réalisés | **ROBUSTE** (données) | `trade/history` ; coût d'opportunité ≈ −1,1 k$ (estimation grossière ici) : **PLAUSIBLE en signe, NON DÉMONTRÉ en montant** |
| **B/C1** | B (tout arrêter) domine faiblement C1 (1 copie ≤ 15 %) | **ROBUSTE en signe, négligeable en montant** ; B contre C1 = **préférence** | alpha ≈ 0 soutenu par 05, 06 et 07 ; risque identique (7,9 contre 7,8 %) ; écart de +3 à −50 $/an |

---

## 1. Comptabilité : montant du retard (réserve 1c)

```
QUESTION : à flux identiques, de combien les 4 copies ont-elles fait moins bien qu'un ETF monde ?
RÉSULTAT : −501 $ contre URTH (central ; [−570 ; −435]) ; −482 € contre VWCE (n = 4 copies, 2023-12 → 2026-12-02, réalisé)
           recalcul indépendant : leandrool −181,5 / Zech −155,6 / robchamow −106,2 / petelu −57,8 = −501,1 $
           XIRR : copies 9,1 / 9,3 / 10,6 / 8,4 %, contre URTH 15,4 / 15,1 / 14,3 / 12,6 %
SIGNIFICATIVITÉ : sans objet (comptabilité) ; les 4 copies sont en retard dans tous les scénarios non exclus
BIAIS DÉTECTÉS : périmètre survivant (9 copies fermées hors calcul) ; frais de conversion EUR→USD des dépôts non comptés ;
                 copie robchamow ouverte le 4 juillet (marché US fermé), URTH pris à la clôture du 3 (effet < 1 %)
VERDICT : ROBUSTE — −501 $ remplace ma fourchette −511 / −1 800 $ ; ma réserve 1c est levée.
PROCHAINE MESURE UTILE : dates et montants des 9 copies fermées (relevé de compte eToro, export PDF/CSV de l'appli).
```

- **J'avais tort sur deux points (04 §1).**
  - Le scénario « tout versé au début » est exclu par `initialInvestment`.
  - Les « 8 pts inexpliqués » de robchamow venaient de la fenêtre de 01, que j'avais reprise sans la vérifier. Le contrôle donne :
    - gain mensuel de juillet 2024 : −1,03 % ;
    - gain du 05 au 31 juillet : −3,92 % ;
    - donc +3,0 % du 1er au 4 juillet, avant le début de la copie.

  Sur la même fenêtre, le suivi est de −1,8 % en 2,4 ans.
- **Circularité limitée.** Les flux de leandrool et de Zech sont répartis pour retomber sur la base du stop, en supposant un suivi parfait. Le suivi mesuré ensuite (§4 de 07) part de cette base exacte. Il ne dépend donc pas de la répartition. La mesure indépendante est celle de robchamow (flux unique) : **−0,74 %/an**.
- **Nouvelle réserve : le périmètre.** Les 9 copies fermées (07 §6) ne sont pas dans le −501 $. Calcul grossier ici : montant du lot d'ouverture, investi d'un bout à l'autre, contre URTH sur la même fenêtre.

| Copie | Fenêtre | Lot d'ouverture | P&L | URTH | Écart |
|---|---|---|---|---|---|
| 9933693 | 2024-12-11 → 2026-08-19 | ≥ 3 606 $ | +87 $ (+2,4 %) | +32,5 % | **≈ −1 085 $** |
| 9739626 | 2024-10 → 2025-06 | 884 $ | −14 $ | +6,4 % | ≈ −71 $ |
| 11090045 | 2026-01 → 2026-08 | 594 $ | −34 $ | +11,9 % | ≈ −104 $ |
| 9 copies | — | — | — | — | ≈ −1,1 k$ |

  Le lot d'ouverture n'est pas le montant financé (9424618 : lot de 32 $, P&L +193 $). Le chiffre n'est donc qu'un ordre de grandeur. **Le signe (retard) est PLAUSIBLE, le montant NON DÉMONTRÉ.** Le bilan du copy-trading du compte face à l'indice est vraisemblablement entre −1 et −1,6 k$, et pas −0,5 k$.
- **Sélection à l'intérieur du compte.**
  - petelu démarre avec **333,33 $ = 1 000/3**, à la même minute que les copies 10567954 et 10567955, fermées depuis.
  - L'utilisateur a gardé celle des trois qui avait fait +98 % en 2025.
  - Les 710 $ ajoutés en septembre 2025 suivent un gain de +10 % en deux mois.

  Fait observé, sans inférence sur la compétence. C'est le schéma « garder et renforcer les gagnants récents » que 05 montre non rémunéré.

## 2. Persistance sur l'univers (réserve 3b)

```
QUESTION : le classement passé (gain, Sharpe, alpha) prédit-il la performance future sur l'univers eToro ?
RÉSULTAT : grand N reproduit (n = 3 166 contre 3 243 dans 05) : Q5 médiane +19,5 %, univers +18,8 %, World +30,8 % ; 32 % de Q5 battent World
           (P2 → P34, 1 cohorte, OOS) ; sous-univers risk score ≤ 4 : Q5 +24,1 %, 35 % battent World
           mensuel 401 PI, 33-50 cohortes : gain/Sharpe |t| ≤ 1,5 ; alpha 36 → 24 mois : +8-9 %/an (t 3,5-4,4), vol ≤ 30 % : −0,6 (t −0,1)
           Fama-MacBeth : b = +0,085 (8 cohortes ; b par cohorte de −0,05 à +0,24 ; erreur-type ≈ 0,035) ; borne haute ≈ 0,16
SIGNIFICATIVITÉ : grand N = 1 cohorte (IC bootstrap sans le choc commun) ; NW lag 1 sur 8 cohortes qui se chevauchent d'1 an : adapté mais fragile
BIAIS DÉTECTÉS : survivant (classements actuels ; 401 séries = PI les plus anciens) ; statut PI actuel (coupure 2024-11 : peu d'effet) ;
                 data snooping : 108 écarts testés, 10 à |t| > 2, tous sur un seul critère (alpha) ; proxy risk score calibré sur la valeur actuelle
VERDICT : ROBUSTE — pas de persistance exploitable par un copieur prudent ; le signal alpha « tous traders » reste FRAGILE et hors sujet (traders volatils).
PROCHAINE MESURE UTILE : univers complet en séries mensuelles (≈ 28 h de téléchargement) et liste des PI disparus (inaccessible par l'API).
```

- **Pourquoi ROBUSTE malgré le biais du survivant.** Ce biais *gonfle* la performance des PI restants et la persistance au sommet. Que le top quintile ne batte pas World (32 %) et ne fasse pas mieux que Q4 **malgré** ce biais rend la conclusion plus solide, pas moins.
- **Libellé trop fort.** Le « RÉFUTÉ » de V1 (Q5 > univers) ne se lit pas dans le tableau.
  - Les moyennes montent de façon quasi monotone de Q1 à Q4 (12,7 → 21,2 %), et Q5 fait +19,2 % contre +17,1 % pour l'univers.
  - Il y a un effet faible, porté par le bas du classement. Pour le copieur, il est d'≈ +1 pt/an au sommet, non significatif.
  - Il faut dire **NON DÉMONTRÉ, effet économiquement nul au sommet**.
- **Shrinkage.** La pente b est l'objet utile : c'est le coefficient prédictif, qui intègre déjà le bruit d'estimation. Même à sa borne haute (≈ 0,16), un alpha passé de +10 pts au-dessus de l'univers ne prédit que ≈ +1,6 pt. **Le niveau** (+0,6 à +1,2 %/an en C0, −2 % en Cm3) vient de l'hypothèse sur μ : c'est un choix de scénario, pas une mesure. C'est PLAUSIBLE, et cohérent avec la littérature sans survivants.
- **Révision de 04.** J'avais qualifié l'estimation bayésienne de 02 (≈ +3 %/an, τ = 3 %) de « meilleure description ». 05 la remplace : la persistance mesurée est 4 à 6 fois plus faible que ce que suppose un modèle « alpha stable ».
- **Incohérence 05/06.** Les probabilités P(> World) de Zech utilisent β = 0,43. 06 mesure 0,53-0,72 depuis 2022 et 0,86 depuis la copie. Avec le β actuel, le frein d'un faible β en marché haussier disparaît et P se rapproche de 50 %. La conclusion « pile ou face » ne change pas.
- **Réserve 3b : LEVÉE.** La question n'est plus la puissance d'un test par trader. L'univers ne montre pas de persistance utile, et le prior qui en découle donne un alpha futur ≈ 0.

## 3. Attribution factorielle (réserve 3e)

```
QUESTION : l'alpha apparent des 4 traders survit-il à des facteurs investissables (FF6, secteurs, BTC, style) ?
RÉSULTAT : recalcul indépendant (NW 3 retards) : placebo 85 % QQQ + 15 % BTC, α CAPM +5,6 % (t 1,17), FF6 Dev +13,1 % (t 2,94) ;
           Zech CAPM +12,6 % (t 2,18), PRE +13,6 % (t 2,49), PRE + BTC +7,6 % (t 1,70) ;
           Zech avant 2022 β 0,11, depuis 2022 β 0,72 / α +6,6 % (t 1,61), 2020-21 +44,3 % (t 2,49) — tous identiques à 06
           tests ajoutés ici (post hoc) : PRE + BTC hors 2017 : α +10,1 % (t 2,28), β BTC 0,145 ; BTC plafonné à ±30 % : α +8,3 % (t 1,79) ;
           sans les 6 meilleurs mois sur 126 : α +6,2 % (t 1,40)
SIGNIFICATIVITÉ : aucun alpha investissable ne passe Holm (meilleur p Holm 0,11 sur 8 tests, 0,33 sur 28) ; seuil de sélection t ≈ 3-3,7
BIAIS DÉTECTÉS : modèles PRE écrits après lecture de 01 (signalé par 06) ; BTC de Zech, exclusion des mois inactifs de robchamow et mes tests
                 hors 2017 / top-6 = post hoc ; portefeuille actuel plaqué sur tout l'historique ; paniers maison équipondérés
VERDICT : ROBUSTE — aucun alpha investissable démontré ; 3 traders sur 4 = expositions achetables ; Zech = non démontré, non réfuté.
PROCHAINE MESURE UTILE : historique des positions de Zech en 2020-21 (non disponible) ; à défaut, rien ne fera passer t ≥ 3 avant des décennies.
```

- **Le placebo est l'argument décisif**, et il est reproduit. Un portefeuille passif sans compétence obtient un « alpha » FF6 de +13 % (t 2,9). Les alphas FF6 des traders tech ne prouvent donc rien. L'alpha différentiel est à t ≤ 0,86.
- **Zech, la part crypto.** 06 la juge PLAUSIBLE ; je la juge **FRAGILE**.
  - Le facteur BTC divise l'alpha par deux sur l'historique complet. Mais hors 2017 (BTC +1 300 %), l'alpha après BTC reste à +10,1 % (t 2,28), avec un β BTC plus élevé.
  - Le montant absorbé dépend donc d'une année.
  - Dans les deux cas, le t reste sous le seuil de sélection et ne passe pas Holm. Le verdict global (non démontré) n'en dépend pas.
- **Shipping** : 06 dit RÉFUTÉ ; je dis PLAUSIBLE. Le proxy est la moyenne équipondérée de DAC et GSL, puis de DAC, GSL et ZIM, et 06 admet qu'une ligne isolée a pu compter. Il faut lire « non expliqué par un panier shipping ».
- **Petites capis value hors US : ROBUSTE.** L'alpha est inchangé en FF6 ex-US et avec DLS.
- **β de Zech (V9) : ROBUSTE et important pour C1.** L'argument de 03 pour garder Zech (« la plus diversifiée ») portait sur le nombre de lignes. En facteurs, Zech est depuis 2022 un portefeuille actions β 0,5-0,9 orienté Chine/HK, petites capis, shipping et crypto, avec un CFD AUD/USD ×10. Le MC de 03 utilisait déjà β 0,95 pour C1, donc le risque calculé ne change pas.
- **Libellé de V11 (poche « RÉFUTÉ »)** : il contredit le §8 de 06 lui-même. Il faut lire NON DÉMONTRÉ avec un point estimé ≈ 0. En argent réel, 07 tranche : la poche a fait moins bien que l'indice.
- **Chargements de la poche contre détentions.** « 15-20 % BTC, 20 % Chine » (RBSA) n'est pas la composition. Les détentions sont de 4-6 % crypto et ≈ 8 % Chine (03 §1). Les poids RBSA captent des actions corrélées à la crypto (MSTR…) et l'historique. Ce n'est pas une contradiction de fond : les deux disent « expositions non voulues sous ADR-024 ».
- **Réserve 3e : LEVÉE pour la décision.** Les facteurs que je listais ont été testés. Le seul résidu (2020-21) est inexplicable sans les positions, et il ne suffirait pas à démontrer un alpha.

## 4. Mécanique (réserve 5b) et coût de copie

```
QUESTION : seuil réel du copy stop-loss de robchamow ; coût de suivi copie / trader
RÉSULTAT : stopLossAmount = 500,00 $ = 50 % × 1 000 $ (aucun mouvement de fonds depuis le 2024-07-04), soit −59,7 % depuis la valeur du 12-04 ;
           suivi : robchamow −0,74 %/an (exact, 2,41 ans), Zech −0,63, leandrool −2,0, petelu +0,4 (1,2-1,3 an, base du stop)
SIGNIFICATIVITÉ : champs bruts concordants sur 2 routes ; suivi hors robchamow ±0,8 pt/an (incertitude sur l'heure de la base du stop)
BIAIS DÉTECTÉS : aucun pour le seuil ; suivi mesuré après des ajouts de 2025 (fenêtres courtes)
VERDICT : ROBUSTE (seuil 500 $, P(déclenchement 2 ans) ≈ 2-3 % avec le modèle de 03) ; coût ≈ 0,7 %/an PLAUSIBLE, « ≤ 1 %/an » vrai sauf pour leandrool.
```

- **Réserve 5b : LEVÉE.** 01 avait raison, 03 avait tort. La probabilité de ≈ 10 % avancée par 03 tombe à ≈ 2-3 % (calcul de 04).
- **Piège opérationnel (07 §5.1)**, à retenir si une copie est gardée : tout ajout ou retrait remet le seuil à 50 % de la nouvelle valeur. Il faut mettre le CSL à 5 % **avant** tout mouvement de fonds.
- **Coût de copie.** 07 (≈ 0,7 %/an pondéré, jusqu'à 2 %) est compatible avec 03 (0,3-0,9 %/an) et avec mon estimation de 04 (0,1-0,7 %/an), en un peu plus élevé. Il ne change pas la décision : sous alpha ≈ 0, c'est un coût pur.
- **Taille minimale d'une position** : 1 $ (relevé réel), ce qui tranche ma contradiction mineure de 04 §5.

## 5. Contradictions relevées

| # | Entre | Objet | Résolution |
|---|---|---|---|
| 1 | 07 contre 04 | −1 800 $ (« tout versé au début ») ; « 8 pts inexpliqués » chez robchamow | **04 avait tort** sur les deux ; 01 avait raison (−511 $ ≈ −501 $) |
| 2 | 07 contre 03 | seuil CSL robchamow 702 $ contre 500 $ ; taille minimale 0,50 $ contre 1 $ | 03 réfuté sur les deux |
| 3 | 05 contre 02 (et 04) | alpha futur ≈ +3 %/an (02, que 04 jugeait la meilleure description) contre +0,6-1,2 % (05) | 05 l'emporte : persistance mesurée sur l'univers |
| 4 | 05 contre 06 | β de Zech 0,43 (05, probabilités) contre 0,53-0,86 récent (06) | 05 utilise un β périmé ; sans effet sur la conclusion |
| 5 | 06 contre 03 | poche : 15-20 % BTC et 20 % Chine (chargements) contre 4 % crypto et 8 % Chine (détentions) | objets différents ; même conclusion qualitative |
| 6 | 06 contre 03 | Zech « la plus diversifiée » (03) contre Chine/HK, shipping, crypto, β en hausse (06) | diversifiée en nombre de lignes, pas en facteurs |
| 7 | 05 et 06 contre eux-mêmes | « RÉFUTÉ » pour V1 (05) et V11 (06) contre leurs propres tables et limites | lire NON DÉMONTRÉ |
| 8 | 07 contre 01-06 | « 4 copies » contre 13 copies sur la vie du compte | le résultat réel (+785 $, −501 $) porte sur des survivants |
| 9 | 07 contre 01 | +869 $ (au 12-02) contre +785 $ (au 12-04) | dates d'arrivée différentes : 84 $ de mouvement de marché en 2 jours ; écarts calculés à date commune, pas de contradiction |

## 6. Erreurs méthodologiques : synthèse

- **Data snooping.**
  - 05 : 108 écarts calendar-time, plus des variantes (coupure, winsor, filtres, survivants). Il le déclare, et ses verdicts en tiennent compte.
  - 06 : 28 tests (Holm) et 36 en sous-périodes, plus des variantes post hoc signalées.
  - Mes tests « hors 2017 » et « sans les 6 meilleurs mois » sont post hoc. Ils servent à mesurer la sensibilité, pas à conclure. Retirer les meilleurs mois biaise contre le trader.
- **Survivant.** Ce biais touche 05 (univers actuel, 401 séries les plus anciennes) et 07 (4 copies sur 13). Dans les deux cas, il joue **en faveur** du copy-trading. Les conclusions négatives en sortent renforcées ; les niveaux positifs (« +7-8 pts/an contre World ») sont des artefacts.
- **Chevauchements et Newey-West.**
  - 05 : H = 24 avec NW à H retards, et ≈ 5 blocs indépendants (FRAGILE à juste titre) ; FM sur 8 cohortes qui se chevauchent d'un an, avec NW lag 1 (adapté, peu de points).
  - 06 : NW à 3 retards sur des données mensuelles sans chevauchement (correct). Les sous-périodes de 15 mois pour 7 paramètres sont signalées.
- **Choix d'indice.** URTH (MSCI World USD) n'est pas VWCE (FTSE All-World, avec émergents) : l'écart est de second ordre. 07 fait la comparaison en EUR contre VWCE, ce qui est correct. Dans 06, les facteurs thématiques sont des écarts à URTH (correct), et BTC est pris contre RF.
- **Conversion EUR.** 07 convertit chaque flux au cours du jour, dans le bon sens : EURUSD passe de 1,17 à 1,086, donc la hausse du dollar gonfle le XIRR en EUR. Les frais de conversion des dépôts ne sont pas comptés. Ils aggraveraient l'écart en EUR de quelques dizaines d'€.
- **Look-ahead.**
  - 05 : levier « actuel » et proxy risk score calibré sur aujourd'hui, signalés ; la volatilité de formation est bien calculée sur la fenêtre de formation (`persistence.py`, l. 83).
  - 06 : modèles PRE construits à partir du portefeuille actuel.
  - 07 : aucun (comptabilité).

## 7. Verdict global mis à jour : B contre C1

```
QUESTION : B (arrêter les 4 copies, ADR-024 sur le compte total) ou C1 (garder une copie ≤ 15 %, CSL 5 %) ?
RÉSULTAT : alpha attendu de la copie gardée (Zech) : C0 +0,8 %/an − suivi 0,6 % ≈ +0,2 %/an ; Cm3 ≈ −2,8 %/an
           → sur ≈ 1 700 $ : de +3 $ à −50 $/an ; P(Zech > World, 2 ans) 37-45 % (05, β périmé ; ≈ 45-50 % avec le β actuel)
           risque du compte : P(−25 %, 2 ans) 7,9 % (B) contre 7,8 % (C1) ; dispersion C1−B ≈ ±0,5 k€ (03)
SIGNIFICATIVITÉ : alpha ≈ 0 désormais soutenu par 3 approches indépendantes (univers 05, facteurs 06, comptabilité 07)
BIAIS DÉTECTÉS : choix de Zech pour C1 = meilleur historique, donc chasse à la performance ; 13 copies dont 9 abandonnées = rotation observée
VERDICT : B domine faiblement C1 — ROBUSTE en signe, négligeable en montant ; B contre C1 reste un choix de préférence.
PROCHAINE MESURE UTILE : aucune mesure statistique ne départagera B et C1 avant des décennies (≈ 46 ans pour détecter +5 %/an à t = 2, 06).
```

**Ce qui est démontré (et a changé depuis 04).**
- L'hypothèse alpha = 0 n'est plus seulement « faute de preuve » : l'univers (05) donne un alpha futur attendu ≈ 0 à +1 %/an avant frictions, et négatif sous l'hypothèse sans survivants.
- Les copies ont fait moins bien que l'indice **chacune** et en argent réel : −501 $ (07).
- Leurs expositions sont achetables et non voulues sous ADR-024 (06) : crypto, Chine/HK, défense, β > 1, et un CFD à levier chez Zech.
- B est donc préférable **en espérance nette de frictions, en dispersion et en simplicité**. Mon verdict de 04 passe de « B PLAUSIBLE » à **B ROBUSTE en signe**. L'enjeu monétaire reste minime : quelques dizaines de $ par an pour C1.

**Ce qui reste un choix de l'utilisateur (non statistique).**
1. Garder une copie ≤ 15 % pour le plaisir ou pour apprendre, en sachant qu'elle n'a pas d'espérance positive démontrée et qu'elle coûte ≈ 0,6 %/an de suivi.
2. Si C1 est retenu :
   - accepter des expositions contraires à « faire comme le marché » (Chine/HK ≈ 22-34 %, crypto, shipping, CFD AUD/USD ×10 chez Zech) ;
   - mettre le CSL à 5 % avant tout mouvement de fonds ;
   - compter la copie dans les 80 % d'actions.
3. Le poids comportemental de l'historique : 13 copies, 9 arrêtées, 3 lancées le même jour dont 1 gardée, renforcement après une hausse. Garder une copie maintient l'outil qui a servi à cette rotation. C'est un constat ; l'interprétation revient à l'utilisateur.
4. La sortie : en une fois ou par étapes (D est une règle de timing sans edge). Pour l'exécution, 07 §5.4 décrit la procédure (« Close / Tout vendre », jamais « Keep All » ; petelu entre 14:30 et 15:20 UTC ; Zech en dernier, car elle reste « Pending Close » jusqu'à l'ouverture de HK). Chaque arrêt demande un go explicite par ordre.

## 8. Statut de mes réserves de 04

| Réserve | Objet | Statut | Par |
|---|---|---|---|
| 1c | Montant du retard (−511 à −1 800 $) | **LEVÉE** : −501 $ [−570 ; −435] ; ma borne basse était fausse. Remplacée par une réserve sur le périmètre (9 copies fermées, ≈ −1,1 k$ non démontré) | 07 |
| 3b | « Persistance réfutée », tests sous-puissants | **LEVÉE** : pas de persistance exploitable sur l'univers (ROBUSTE en direction) ; b ≈ 0,085 | 05 |
| 3e | Zech : benchmark inadapté, facteurs non testés | **LEVÉE pour la décision** : shipping (proxy faible) et value hors US n'expliquent pas l'alpha ; BTC en explique une part fragile ; 2020-21 reste inexpliqué ; aucun test ne passe la correction multiple | 06 |
| 5b | Seuil CSL robchamow 500 $ ou 702 $ | **LEVÉE** : 500 $ (−59,7 %), P ≈ 2-3 % sur 2 ans | 07 |

## Calculs refaits ici (scratchpad, aucune écriture dans les dossiers 01-07)

- XIRR et contrefactuel URTH à flux identiques (scénario central de 07) : `01_historique_traders/sources/idx_daily.csv`, `backend/data/etoro/history.json` (lu seulement) → −501,1 $.
- Coût d'opportunité grossier des 9 copies fermées : `07_comptabilite_mecanique/closed_copies_from_history.json`.
- Vérification de la fenêtre de robchamow en juillet 2024 : `trader_daily_windows.json` et `trader_gain_history_2026-12-04.json`.
- Test grand N de 05 (P2 → P34, quintiles, % battant World, sous-univers risque ≤ 4) : `05_persistance_univers/raw/rankings_pi_*.json`.
- b de Fama-MacBeth par cohorte : `05_persistance_univers/out/eb.txt`.
- Placebo FF6 85 % QQQ + 15 % BTC ; Zech CAPM, PRE, PRE + BTC ; sous-périodes ; sensibilité hors 2017, BTC plafonné, top-6 mois (NW 3 retards) : `06_attribution_factorielle/sources/french_raw/*.csv`, `data/etf_monthly_usd.csv`.
- Sens de la conversion EURUSD aux dates des flux : `idx_daily.csv`.
