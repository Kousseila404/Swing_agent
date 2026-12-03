# 05 · Validation statistique de la recherche stratégie (2026-12-03)

Juge : validateur quantitatif. Lecture seule des rapports 01 à 04, de leurs scripts et de
l'historique git (l'auto-sync commit chaque minute, ce qui permet de dater les écrits par rapport aux résultats).
Recalculs indépendants (`nice -n 19`, 1 thread, < 100 Mo, sans pytest) :
- `check_dd_avant_mariage.py` : drawdown du total avant le mariage pour les stratégies A, B et C25. Moteur
  réécrit sans coûts ni impôt, car le drawdown en TWR n'en dépend presque pas.
- `check_dd_lt_10ans.py` : drawdowns à 10 ans à 80 et 100 % d'actions.
- relance de `01_allocation/daily_vs_monthly_dd.py` ;
- recalcul du momentum US après publication (Newey-West, 6 retards) ;
- relecture de `results_regret.csv`, de `results_pockets.csv` et de `overlays_results/*.csv`.

Recommandation candidate jugée :
- liquider les ≈ 14 lignes directes dans la même année fiscale ;
- capital ≈ 4 100 $ + 1 220 € → 80 % VWCE.DE / 20 % XEON.DE ;
- 140 €/mois en XEON jusqu'à fin 2028, revue en décembre 2027 ;
- aucun timing, aucun satellite, aucun tilt ;
- abandon d'ADR-022/023.

---

## 1. Audit rapport par rapport

### 01 · Allocation

**Pré-enregistrement (contrôlé dans git).**
- §1 a été commité à 22:20 et §1 bis à 22:22, avant `sim_lib.py` (22:24) et avant le premier
  `results_grid.csv` (22:30). C'est réel.
- §1 ter a été commité à 13:29 le 03/12, dans le même commit que la suppression du premier `results_grid.csv`.
  Ce fichier était resté 15 h dans le dépôt. L'affirmation « non analysée » est plausible, mais **invérifiable**.
- §1 quater et §1 quinquies n'apparaissent qu'à 14:12, **après** `results_regret.csv` (13:39) et
  `results_pockets.csv` (13:56). Les décisions de l'utilisateur, elles, sont datées dans le BRIEF à 13:35, donc
  avant ces résultats. Seule la rédaction est postérieure.
- La règle de choix « regret maximal sous P(DD total ≤ −25 %) ≤ 5 % » est **post hoc**. C'est déclaré.
- Non déclaré : `sim_lib.py` a été modifié entre 13:37 et 13:53 (ajout de `sell_for_net`, garde-fous
  numériques), après une première version de `results_regret.csv`, qui a été régénéré à 14:09. Ce sont des
  corrections de bug, sans changement de paramètre. À mentionner en §2.
- **Changement de préférence après lecture** : l'option B (tolérance −40/−50 % sur la poche LT) arrive après
  la grille §1, qui montrait que −25 % imposait 20-40 % d'actions. C'est légitime, car c'est une préférence et
  non un paramètre de modèle. Mais c'est le schéma classique « on assouplit la contrainte quand on voit ce
  qu'elle coûte ». La tolérance déclarée en premier (« au-delà de −25 %, risque de vente panique ») n'a jamais
  été testée.

**Look-ahead.** Aucun signal, donc pas de look-ahead au sens strict. Les glide paths supposent l'horizon connu,
ce qui est déclaré.

**Data snooping.** Il y a ≈ 1 090 configurations, mais les critères sont des contraintes de risque et non des
maximisations : l'argument tient. Exception : le choix final entre B et C25 (voir §3).

**Chiffres vérifiés.**

| Chiffre (rapport) | Recalcul | Verdict |
|---|---|---|
| Actions US en EUR 1976-07 → 2026-09 : 11,2 %/an ; monde dév. 1990+ : 8,6 % ; monétaire : 3,8 % | 11,15 % ; 8,60 % ; 3,77 % | exact |
| B : P(DD total ≤ −25 % avant mariage) = 3,8 % (M1 US) | 3,8 % (moteur indépendant) | exact |
| Idem, M1-dev 3,8 % / M4 3,9 % | 3,5 % / 2,9 % (fenêtres M4 un peu différentes) | cohérent |
| LT 10 ans, 80 % : P(DD ≤ −40 %) / P(DD ≤ −50 %) = 13 % / 3 % (US), 18 % / 4 % (monde) | 13,9 / 3,6 % ; 18,6 / 4,4 % | exact |
| LT 10 ans, 100 % : 32 / 13 % (US), 32 / 16 % (monde) | 31,8 / 12,5 % ; 32,4 / 13,8 % | exact |
| Drawdown quotidien plus profond que mensuel : 5,5 pts en médiane, 14 pts dans les 5 % pires cas | relancé : identique | exact |
| B « respecte » le seuil de 5 % sous M1-edm (« 5,0 % ») | `results_regret.csv` : **0,0505** | **dépasse de justesse** |

**Biais de période non signalé.**
- L'échantillon de base commence en **1976-07** parce que la série GS2 commence en 1976. Il **exclut donc
  1973-74**, le pire marché baissier en EUR de l'après-guerre, ainsi que la baisse de l'USD de 1971-76.
- Depuis 1971-02, les actions US en EUR font **9,8 %/an**, contre 11,2 %.
- Avec 1971+ (M1, mêmes règles) :
  - B : P(DD total ≤ −25 % avant mariage) passe de 3,8 % à **6,8 %** ;
  - poche LT à 80 % : P(DD ≤ −50 %) sur 10 ans passe de 3,6 % à **9,1 %** et P(DD ≤ −40 %) de 14 % à **23 %** ;
  - poche LT à 100 % : 21 % et 43 %.
- Le rapport qualifie 1976-2026 d'« exceptionnel » (variante M1-edm), mais ne voit pas que **la date de départ
  elle-même** supprime la queue gauche. Le rapport 02, qui part de 1972, n'a pas ce biais.

**Drawdowns mensuels.** Le rapport le déclare et fournit un proxy (P(DD ≤ −20 %)), mais **ne l'applique pas à
la règle de choix de B**. Avec un seuil mensuel de −21,5 %, qui correspond à ≈ −25 % quotidien pour un
portefeuille à 50-80 % d'actions (écart ≈ 0,7 × 5,5 pts) :
- **B est à 7-9 %**, au-dessus du seuil de 5 % ;
- C25 est à 4-6 %, à la limite.

**Critère pré-enregistré (b) oublié.**
- Le §1 bis fixait la part LT à « la plus grande valeur satisfaisant (a) et (b) à 10 ans ». L'option B lève (a)
  (le drawdown), pas (b) (CVaR 5 % du résultat final ≥ −10 %).
- À 80 %, la CVaR 5 % à 10 ans vaut −15,6 % (M1), −17,8 % (monde), −25,1 % (prime de 4 %) et −11,1 % (M4) :
  **(b) échoue partout sauf en M3**.
- À 60 % : −8,4 / −10,3 / −16,3 %.
- Le 80 % est donc un **jugement hors critères pré-enregistrés**. Le rapport ne le dit pas.

### 02 · Overlays

**Pré-enregistrement.**
- §1 a été commité à 22:25, avant `rules.py` (22:26), et les résultats datent du 03/12 à 13:27.
- Entre la première version et la version finale, §1 est **inchangé** : seule la ligne « Sections 2 à 6
  rédigées après exécution » a disparu.

**Quatre changements de méthode.**
- (1) Bug d'impôt et de coûts omis, (2) PFU 31,4 % et supports capitalisants, (3) ajout du drawdown en valeur
  liquidative, (4) actualisation du plancher CPPI.
- Aucun ne touche un paramètre de règle.
- (1) et (3) rendent C1 plus juste ou plus sévère. Pour (4), les deux versions sont publiées et les deux échouent.
- Surtout, le verdict ne dépend d'aucun de ces changements : **même sans impôt**, aucune règle ne passe C3
  (au mieux 2 sous-périodes sur 6), et GEM échoue C4 (−3,7 pts/an depuis 2013).
- Ces changements sont donc acceptables. Ils ne datent pas « d'avant la lecture des résultats », et c'est
  invérifiable, puisque les résultats ne sont que dans le cache.

**Look-ahead.**
- Signaux calculés à la clôture du mois t et appliqués en t+1 ; MM200 et vol 1 mois prises à la dernière séance
  du mois. Correct.
- Seul l'étalon « statique de même volatilité » est résolu **ex post** sur tout l'échantillon. C'est un benchmark
  avec recul, standard pour comparer à risque égal ; il ne choisit pas de rendement. Mineur.

**Correction multiple.** Holm sur 11 tests, p ajustées = 1. Correct.

**Chiffres.**
- Buy & hold : 9,79 %/an brut (recalcul, 1972-2025) contre 8,49 % net après TER, retenue de 15 % sur les
  dividendes et PFU à la liquidation. Ordre de grandeur cohérent : l'approximation simple donne 8,6-9,0 %.
- 40/60 : DD −19,8 % avant impôt (recalcul) contre −21,8 % « affiché » après impôts payés. Cohérent à 2 pts près.

**Biais.** Un seul historique, environ 5 marchés baissiers. Les périodes post-publication sont courtes. Déclaré.

### 03 · Facteurs

**Pré-enregistrement.**
- Critères commités à 22:20-22:21, sorties à partir de 22:23. Réel.
- Le paragraphe « coûts de mise en œuvre pré-enregistrés » n'apparaît dans le rapport qu'à 22:28, après
  `out_longonly.csv` (22:24). Les constantes figuraient dans `longonly.py` dès le premier commit.
- Le verdict n'y est pas sensible : même **brut** de coûts, le meilleur tilt long-only (momentum US, +2,0 %/an)
  reste à t ≈ 1,3 < 2.

**Chiffres.** Momentum US long-short après 1993 : 5,0 %/an, t de Newey-West de 1,72 (rapport : 5,0 % et 1,7).
Exact. La liste Holm de 44 tests est complète dans `out_holm.csv`.

**Snooping.** Correctement traité : 44 tests consignés, Holm appliqué, rappel des 54 tests PIT antérieurs.

**Limite honnête.** Un historique ETF de 11 à 23 ans ne peut pas **réfuter** une prime de 1 %/an. La conclusion
correcte est « non démontré », pas « nuisible ». Le rapport le dit.

### 04 · Implémentation

- Ce n'est pas un backtest. Les faits lus sur le compte sont robustes :
  - RSP, SPY et VOO sont des **CFD** en achat ×1 ;
  - les UCITS sont réels.
- Le coût fiscal de la bascule (≈ 3 €) est cohérent avec le tableau ligne à ligne (net +60 €, année 2026 déjà
  à −52 € réalisés).
- Il faut cependant retenir deux points :
  - les clôtures du **copy-trading** (482 en 2026) entrent dans le même calcul annuel : le « ≈ 3 € » vaut au
    2026-12-02 et peut bouger d'ici le 31/12 ;
  - l'absence de frais de change sur un actif en EUR payé en USD est déduite d'**un seul** achat (BNP).
- Le rapport conseillait LEP ou Livret A pour la poche mariage. L'utilisateur les a écartés, et 01 montre
  que XEON ≈ Livret A après PFU. Pas de contradiction.

---

## 2. Cohérence entre rapports

- **02 « 40/60 » contre 01 « 80/20 »** : c'est cohérent.
  - Le 40/60 de 02 est explicitement conditionnel (« si la limite de −25 % est ferme »), et 02 indique que
    chaque palier de 10 pts d'actions ajoute ≈ 0,5 pt/an.
  - Sous l'option B, la limite ne porte plus sur la poche LT, donc 02 ne s'y oppose pas. Les deux rapports
    convergent sur l'essentiel : statique, pas de timing, pas d'actions dans l'argent du mariage.
  - Divergence mineure : 02 tolère 10 % d'actions dans la poche mariage, 01 dit 0 %.
- **Recoupement utile** : 02 donne la frontière historique réelle 1972-2025. Le **80/20 statique a connu
  −48,8 % affiché** (mensuel). Le 80 % est donc **à la limite** de la tolérance « −40 à −50 % », pas
  confortablement dedans comme le laisse entendre 01 (« respectée dans ≈ 95 % des cas »).
- **Drawdowns mensuels, donc sous-estimés.** Oui, dans les trois rapports chiffrés (01, 02, et 03 pour Ken French).
  - L'écart médian est de 5,5 pts à 100 % d'actions, environ 4 pts à 80 %, et monte à 14 pts dans les krachs
    rapides (2020).
  - Les krachs lents (1973-74, 2000-03, 2008) sont peu affectés ; les krachs rapides (1987, 2020) beaucoup.
  - Tous les « P(DD ≤ x) » de 01 sont optimistes. Ordre de grandeur en quotidien : ajouter ≈ 4-5 pts au seuil.
- **Base US contre recommandation monde** : 01 calcule en US (M1) et recommande VWCE (monde).
  - Les médianes citées (« 31 000-32 800 € ») mêlent les deux.
  - Les chiffres monde (M1-dev) sont plus bas d'environ 2 000 € à 10 ans, et plus bas encore avec une prime
    de 4 % (≈ 29 000 €).
- **Hors périmètre, mais structurant** : le copy-trading représente ≈ 59 % du compte. Le drawdown **affiché**
  par eToro, celui qui déclenche la panique, sera dominé par cette partie. Aucun rapport ne l'analyse.

---

## 3. La recommandation candidate est-elle justifiée ?

### Ce qui est démontré (au sens « preuve négative » : aucun edge, mécanisme identifié)

- **Pas de timing.**
  - 11 règles pré-enregistrées, p de Holm = 1, 10 sur 11 derrière la statique de même volatilité.
  - Mécanisme : en CTO, le PFU coûte ≈ 1,5 pt/an aux règles qui sortent du marché. Le résultat tient avec des
    coûts ×3 et avec le proxy monde.
- **Pas de satellite.** C'est de l'arithmétique :
  - commissions par ligne de 4 à 12 %/an à 300-1 200 $, contre une prime plausible de 0 à 2 %/an ;
  - aucune statistique n'est nécessaire.
- **Pas de tilt factoriel.** Aucun critère C1-C6 n'est rempli. Les ETF factoriels réels sont à |t| ≤ 1,6 sur
  11-23 ans.
- **Abandon d'ADR-022/023.**
  - RSP serait un CFD sur ce compte (lu sur l'API) ;
  - la règle de régime n'est pas un contrôle du risque (DD −55/−62 %, −1,25 pt/an contre le 70/30 sans régime) ;
  - le satellite est réfuté par les coûts.
- **Pas d'actions dans l'argent du mariage, en XEON.** 01 et 02 concordent, toutes méthodes confondues.
  XEON ≈ Livret A après PFU, avec un risque de taux borné à ≈ 3-4 % du montant.
- **Bascule dans une seule année civile.** Impôt ≈ 3 €, commissions ≈ 17 €. Règle fiscale exacte : pas de
  report en arrière des moins-values.

### Ce qui est plausible, mais relève de l'hypothèse

- **VWCE comme cœur.** La mise en œuvre est robuste : réel, UCITS, EUR, capitalisant, frais de gestion de 0,14 %.
  Préférer le monde aux USA est un **a priori de diversification**, pas un résultat. Les données (US 11,2 % contre
  monde 8,6 % depuis 1990) iraient même dans l'autre sens, mais c'est précisément le biais de période.
  - **CSPX ou SXR8** = pari sur la poursuite de la surperformance US. À déconseiller comme « marché ».
- **Niveaux de rendement à 10 ans** : fragiles (période favorable, départ en 1976, prime future inconnue).

### Ce qui relève du jugement, présenté comme un résultat

1. **80 % plutôt que 100 % (ou 60-70 %).**
   - Aucun critère pré-enregistré ne désigne 80 %. Le critère (b) du §1 bis l'exclut ; l'option B n'a levé que (a).
   - À 80 % sur 10 ans :
     - P(voir −25 %) = 53-72 % : l'utilisateur verra **plus probablement qu'improbablement** son ancien seuil
       de panique ;
     - P(DD ≤ −40 %) = 13-21 % (23 % avec 1971+) ;
     - P(DD ≤ −50 %) = 3-7 % (9 % avec 1971+), en mensuel.
   - Le 80/20 réel a fait −48,8 % sur 1972-2025.
   - **Verdict** : 80 % est défendable comme compromis, mais il faut le présenter comme **un choix de tolérance
     de l'utilisateur**, avec ces chiffres. 100 % dépasse la tolérance « −50 % » environ une fois sur six
     (une fois sur cinq avec 1971+). Si la vraie limite est −40 %, la part cohérente est plutôt 60-70 %.
2. **B (« progressif ») plutôt que C25.**
   - Les deux stratégies ne sont **pas distinguables** par les données : l'écart de regret va de 9 à 132 € sur
     ≈ 30 000 € à 10 ans, selon la méthode.
   - B ne respecte la contrainte « total ≤ −25 % avant mariage, ≤ 5 % » qu'en mensuel et depuis 1976. Elle est
     violée avec la prime de 4 % (5,05 %), en équivalent quotidien (7-9 %) et avec 1971+ (6,8 %).
   - C25 (≈ 2 030 € en XEON dès aujourd'hui, actions initiales ≈ 47 %) la tient à 4-6 % en équivalent quotidien.
   - Cette contrainte est elle-même une extension de 01 (« si possible, sur le total ») et non une demande
     explicite de l'utilisateur. B reste raisonnable si l'utilisateur accepte ≈ 1 chance sur 10 de voir le
     **compte entier** passer −25 % avant fin 2028.
3. **Revue en décembre 2027** : simple bon sens, rien à valider.

### Nuances à apporter

- **Les dollars déjà détenus.** Les 1 220 € en EUR couvrent presque exactement la poche XEON de départ (≈ 995 €) :
  XEON se paie sans aucune conversion.
  - Pour les ≈ 3 760 € en USD, le choix est entre VWCE.DE (conversion ≤ 0,6 %, soit ≤ ≈ 23 € une fois,
    peut-être 0 si l'observation BNP se confirme) et VWRA.L (même fonds, sans conversion maintenant).
  - La conversion est **proportionnelle** : 0,6 % aujourd'hui ou 0,6 % du montant final à la sortie, c'est le
    même coût relatif. VWRA ne l'économise que si l'argent n'est jamais reconverti en EUR.
  - Une seule ligne (VWCE) simplifie le PMP, la déclaration 2074 et les apports en EUR.
  - **Recommandation** : VWCE.DE pour tout, après avoir vérifié dans la fenêtre d'ordre la ligne « conversion ».
    L'enjeu est ≤ 0,1 % de la richesse à 10 ans. Ne pas en faire une question.
- **Écrire noir sur blanc pour l'utilisateur** : à 80 % d'actions, en 10 ans, un passage par −30 % est le cas
  médian, et −45 à −50 % arrive environ une fois sur dix à vingt (quotidien, queue 1970 incluse). La décision B
  ne vaut que si **ces** chiffres sont acceptés, pas seulement « −40/−50 % » en abstrait.

---

## 4. Verdicts par conclusion

| # | Conclusion | Verdict | Motif principal |
|---|---|---|---|
| 1 | Aucune règle de timing (MM10, MM200, TSMOM, vol target, GEM, TIPP) | **ROBUSTE** | Pré-enregistré, Holm = 1, mécanisme fiscal, résiste à coûts ×3 et au proxy monde |
| 2 | Aucun satellite de sélection | **ROBUSTE** | Coûts de 4-12 %/an contre une prime de 0-2 %/an : arithmétique |
| 3 | Aucun tilt factoriel | **ROBUSTE** (« pas d'edge démontré ») / PLAUSIBLE (« inutile ») | t post-publication < 2 partout ; une prime de 1 %/an ne peut pas être exclue |
| 4 | Abandon d'ADR-022/023 | **ROBUSTE** | RSP = CFD (API) ; régime ≠ contrôle du risque ; satellite réfuté |
| 5 | Poche mariage : 0 % actions, XEON | **ROBUSTE** | 01 et 02 concordent ; risque de taux borné |
| 6 | Tout liquider dans la même année civile | **ROBUSTE** | Règle fiscale ; impôt ≈ 3 € à recalculer au 31/12 (copy-trading) |
| 7 | VWCE (monde, EUR) plutôt que CSPX ou RSP | **PLAUSIBLE** | Mise en œuvre robuste ; monde contre US = a priori |
| 8 | 80 % d'actions dans la poche LT | **FRAGILE** | Jugement ; viole le critère (b) pré-enregistré ; −48,8 % historique ; drawdowns mensuels, départ en 1976 |
| 9 | Stratégie B (140 €/mois en XEON jusqu'en 2028) | **PLAUSIBLE** | Coûte ≈ 1 %, réduit le risque ; mais indistinguable de C25, et la contrainte ≤ 5 % est violée en quotidien, en 1971+ et en M1-edm |
| 10 | Glide paths, or, obligations : rien de mieux | **ROBUSTE** (glide paths, or) / FRAGILE (obligations) | Critères pré-enregistrés non atteints ; l'avantage obligataire dépend de 1981-2020 |
| 11 | Richesse médiane ≈ 31-33 k€ à 10 ans | **FRAGILE** | Période favorable ; ≈ 29 k€ avec une prime de 4 % ; mélange US et monde |
| 12 | « Faire comme le marché » et « −25 % max » sont incompatibles | **ROBUSTE** | 01 et 02 concordent sur toutes les méthodes |

Aucune conclusion n'est **RÉFUTÉE**. La structure de la recommandation candidate est justifiée : un ETF monde
capitalisant en EUR, XEON pour le mariage, ni timing, ni satellite, ni tilt, bascule en une seule année.
**Le dosage (80 %) et le choix B plutôt que C25 sont des choix de tolérance de l'utilisateur, pas des résultats.**

## 5. Prochaines mesures utiles

1. Relancer `run_regret.py` et `run_pockets.py` sur un échantillon **1971+** (actions et monétaire seulement,
   sans obligations) et avec un seuil de drawdown **quotidien** (≈ −21,5 % en mensuel). Si B dépasse encore
   5 %, présenter C25 ou « B à 70/30 » comme variante à l'utilisateur, sans optimiser.
2. Montrer à l'utilisateur les chiffres bruts du §3 (P(−25 %) ≈ 2 sur 3, P(−40 %) ≈ 1 sur 5, P(−50 %) ≈ 1 sur 10-20
   en 10 ans à 80 %) et lui faire confirmer 80 % (ou 60-70 %) **avant** les ordres. C'est la seule variable qui
   change vraiment l'issue.
3. Recalculer l'impôt de la bascule le jour de l'exécution, en incluant les clôtures copy-trading de 2026.
4. Vérifier dans la fenêtre d'ordre « réel » et la ligne « conversion » pour VWCE.DE payé avec le solde USD.

Scripts de cette validation : `05_validation/check_dd_avant_mariage.py`, `05_validation/check_dd_lt_10ans.py`
(lisent le cache partagé `strategie_data/`, n'écrivent rien).
