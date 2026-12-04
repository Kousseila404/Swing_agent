# 06 · Attribution factorielle des 4 traders copiés et de la poche « copies » (2026-12-04)

Agent 06. Lecture seule : aucun ordre, aucun appel eToro, aucune donnée personnelle envoyée (seuls des tickers
publics vont à yfinance, et les CSV publics de la Kenneth French Data Library sont téléchargés). Impôt ignoré
(consigne). Les séries sont en USD. Tous les fichiers sont dans ce dossier.

## Résumé exécutif (10 lignes)

1. **leandrool et robchamow** : leur « alpha » vient d'expositions qu'on peut acheter : marché, big tech US (QQQ) et **Bitcoin** (≈ 16 % chez leandrool). Face à un mélange passif 85 % QQQ + 15 % BTC, il reste −1 à +6 %/an, avec t ≤ 1,15. **ROBUSTE.**
2. Les modèles Fama-French (FF6) donnent à robchamow un alpha de +17 %/an (t 3,4), le seul qui passe la correction de Holm. **C'est un artefact.** Le mélange passif 85 % QQQ + 15 % BTC, qui n'a aucune compétence, obtient lui-même un alpha de +13 %/an (t 2,9) dans le même modèle.
3. **petelu** fait un **pari sur la défense européenne et l'aérien**. Ce secteur apporte 9 des 30 pts/an de son rendement au-dessus du taux sans risque. Un simple panier défense UE équipondéré a un alpha CAPM plus élevé que le sien (+25,9 % contre +17,9 %). Il reste +7 à +10 %/an, avec t de 1,0 à 1,4. **ROBUSTE**, quel que soit le proxy défense européen choisi.
4. **FundManagerZech est le seul dont il reste quelque chose.** Dans son modèle pré-déclaré, l'alpha vaut +13,6 %/an (t 2,5). Mais ≈ 7,5 pts/an viennent d'une exposition **Bitcoin** (β 0,10, t 3,3). Une fois cette exposition prise en compte, il reste +7,6 %/an (t 1,7) ; la style analysis donne +6,0 % (t 1,2). **FRAGILE.**
5. Pour Zech, deux hypothèses du validateur sont **RÉFUTÉES** comme explication : le transport maritime (+1,1 pt/an seulement, quasi nul en 2020-21) et les petites capis value hors US (l'alpha ne baisse pas). Son alpha de 2020-21 (+34 à +49 %/an) reste inexpliqué par les facteurs testés.
6. Le **risque de Zech a changé**. Avant 2022, aucun facteur ne l'explique (R² 0,02-0,08, β 0,1-0,3). Depuis 2022, il se comporte comme un portefeuille actions classique : β 0,5-0,7, petites capis, Chine (β 0,24), shipping (β 0,12), BTC (β 0,14), avec R² 0,70. **Ce n'est plus le diversifiant à β 0,42 de l'historique complet.**
7. **Sous-périodes** : depuis 2022, aucun alpha n'est significatif dans les modèles qui intègrent les secteurs des traders (PRE, RBSA : t ≤ 2,0 ; le maximum, robchamow en RBSA, inclut 5 mois inactifs). Depuis le début de la copie, il est nul ou négatif : de −8,6 à +4,0 %/an (t de −1,7 à +0,7). Un clone factoriel estimé **avant** la copie fait aussi bien que 3 traders sur 4 après.
8. **Correction multiple** (4 traders × 7 modèles = 28 tests, Holm) : seuls 4 tests passent, tous de type FF6 sur les traders tech/BTC, donc l'artefact du point 2. Dans les modèles investissables, aucun test ne passe : le meilleur est Zech, p Holm = 0,11 sur 8 tests.
9. **Poche réelle des 4 copies** (2023-12 → 2026-10) : alpha de −4 à +2 %/an (|t| ≤ 1,4), R² de 0,88 à 0,93. La poche se résume à **marché × 1,0-1,2 + ≈ 15 % de crypto + ≈ 20 % de Chine**, sans alpha. Le t de 3 du « mélange des 4 » sur 2020-26 vient d'une construction faite après coup.
10. **Conclusion** : on peut obtenir ces expositions par ETF, et la plupart sont **non voulues** sous ADR-024 (crypto, Chine, secteur défense, β > 1). La seule trace d'alpha (Zech) ne survit ni à la correction multiple ni au biais de sélection, et elle est concentrée en 2020-21.

## Tableau des verdicts

| # | Affirmation | Verdict | Preuve courte |
|---|---|---|---|
| V1 | L'alpha de leandrool est une exposition marché + BTC achetable | **ROBUSTE** | PRE R² 0,78, α +5,4 % t 1,59 ; contre 85 % QQQ + 15 % BTC : α de −1,1 à +3,6 %, t ≤ 0,86 ; depuis la copie : α ≈ 0 |
| V2 | L'alpha FF6 de robchamow (t 3,4) est de la compétence | **RÉFUTÉ** | le placebo passif QQQ/BTC a +13,1 % (t 2,94) en FF6 ; alpha différentiel +3,9 % (t 0,68) |
| V3 | Il reste un alpha investissable chez robchamow | **FRAGILE** | PRE +6,8 % (t 1,27) ; sans les 11 mois inactifs : +2,9 % (t 0,63) ; depuis la copie : −0,3 % |
| V4 | L'alpha de petelu est un pari défense UE et aérien | **ROBUSTE** | DEF_EU β 0,38 (t 4,1), AIR 0,18 (t 2,6) ; le panier défense passif a un α CAPM de +25,9 %, contre +17,9 % pour petelu ; résiduel t 1,0-1,4 avec le panier EW comme avec DFNS |
| V5 | Zech a un alpha résiduel après facteurs | **FRAGILE** | PRE +13,6 % t 2,49 (p Holm 0,33) ; avec BTC (post hoc) +7,6 % t 1,70 ; RBSA +6,0 % t 1,23 ; depuis 2022 t ≤ 1,6 |
| V6 | L'alpha de Zech vient du shipping 2021 | **RÉFUTÉ** (avec ce proxy) | SHIP β 0,04-0,06, contribution +1,1 pt/an ; alpha 2020-21 inchangé (+44 % avec SHIP) |
| V7 | L'alpha de Zech vient des petites capis value hors US | **RÉFUTÉ** | FF6 ex-US α +16,6 % (t 2,64) ; ajouter DLS (ISV) laisse α à +13,2 % (t 2,52) |
| V8 | Une part de l'alpha de Zech est une exposition crypto | **PLAUSIBLE** | BTC β 0,10 (t 3,3), contribution 7,5 pts/an ; variante post hoc, mais la RBSA pré-déclarée lui donne aussi 10 % de BTC |
| V9 | Zech est aujourd'hui un diversifiant à faible β | **RÉFUTÉ** | depuis 2022 : β marché 0,53-0,72, R² 0,57-0,70 ; depuis la copie, dans le modèle PRE : β 0,86 |
| V10 | Un alpha se maintient depuis le début de la copie (4 traders) | **NON DÉMONTRÉ** (puissance faible) | t de −1,7 à +0,7 ; un clone estimé avant la copie a un résidu de +1 à +3 %/an (t ≤ 0,41), sauf Zech : +9,3 % (t 1,4, gonflé par la dérive du β) |
| V11 | La poche réelle de l'utilisateur a un alpha | **RÉFUTÉ** pour 2023-12 → 2026-10 (point estimé ≈ 0) | α de −4,1 à +2,4 %, \|t\| ≤ 1,41, R² 0,57-0,93 |
| V12 | Le « mélange des 4 » (t ≈ 3 sur 2020-26) prouve un alpha | **FRAGILE** | portefeuille de 4 gagnants assemblé après coup ; depuis la copie : PRE +3,4 % (t 1,03), RBSA +1,5 % (t 0,55) |

---

## 0. Sources, données et méthode

| Donnée | Source | Fichier |
|---|---|---|
| Gains mensuels des traders (USD, rendement pondéré dans le temps calculé par eToro) | agent 01, route publique `/api/v1/user-info/people/{username}/gain` | `../01_historique_traders/trader_gain_history_2026-12-04.json` |
| Fama-French 5 facteurs + momentum : **Developed**, **US**, **Developed ex-US** (mensuels, USD) | Kenneth French Data Library (`Developed_5_Factors`, `Developed_MOM_Factor`, `F-F_Research_Data_5_Factors_2x3`, `F-F_Momentum_Factor`, `Developed_ex_US_5_Factors`, `Developed_ex_US_MOM_Factor`), téléchargés le 2026-12-04 | `sources/french_raw/*.csv` |
| ETF et actions (rendement total, `auto_adjust`), convertis en USD par le change de fin de mois | yfinance 1.2.0 | `data/etf_monthly_usd.csv`, `data/etf_daily_close_local.csv`, `data/etf_meta.json` |
| Scripts | — | `sources/fetch_etf.py`, `sources/attribution.py` |
| Résultats complets (bêtas, t, contributions, sous-périodes, clones, placebo, tests multiples) | — | `data/attribution_results.json`, `data/attribution_stdout.txt` |

**Conventions** (les mêmes que l'agent 01) :
- On exclut le 1er mois de chaque trader (partiel) et décembre 2026.
- **Fin d'échantillon : 2026-10**, dernier mois publié des facteurs Developed (US : 2026-09). Novembre 2026 est donc **absent** ici, alors que 01 l'inclut.
- Taux sans risque : RF de French (T-bill 1 mois).
- α annualisé = α mensuel × 12.
- t de **Newey-West à 3 retards** (6 retards en sensibilité dans le JSON, sans changement qualitatif).

**Facteurs thématiques** (rendement mensuel en USD) :
- Pour chaque thème : rendement de l'ETF ou du panier **moins MSCI World (URTH)**. Le facteur mesure donc le pari sectoriel **en plus** du marché.
  - TECH = QQQ − URTH.
  - DEF_EU = panier équipondéré de 9 valeurs défense/aéro européennes (RHM.DE, BA.L, SAF.PA, LDO.MI, HO.PA, SAAB-B.ST, AIR.PA, RR.L, KOG.OL) − URTH.
  - DEF_US = ITA − URTH.
  - DEF_DFNS = DFNS.L − URTH (depuis 2023-04).
  - AIR = JETS − URTH.
  - SHIP = panier équipondéré DAC/GSL/ZIM − URTH (ZIM à partir de 2021-02).
  - DRYBULK = BDRY − URTH.
  - ENERGY = XLE − URTH.
  - ISV = DLS − URTH (petites capis value internationales).
  - CHINA = MCHI − URTH.
  - GOLD = GDX − URTH.
- Exception : **BTC = BTC-USD − RF**.

**Modèles par trader** (les 7 premiers forment la « famille » de tests) :

| Code | Régresseurs |
|---|---|
| CAPM_DEV | Mkt-RF Developed |
| FF6_DEV / FF6_US / FF6_EXUS | Mkt-RF, SMB, HML, RMW, CMA, WML de la région |
| **PRE** | modèle **parcimonieux pré-déclaré** (§1) |
| PRE+FF6_DEV | FF6 Developed + facteurs thématiques de PRE |
| **RBSA** | style analysis de Sharpe (1992) : poids ≥ 0 et de somme 1 sur 16 ETF/paniers pré-déclarés (BIL, IWD, QQQ, IWN, EFA, DLS, EEM, MCHI, XLE, XLF, GDX, BTC-USD, ITA, DEF_EU, SHIP, JETS). Mesure : rendement de sélection (rendement du trader − rendement du mélange de style) et son t NW |
| TOUT_DIAG | FF6 Developed + 10 thèmes (16 régresseurs). **Diagnostic uniquement**, hors famille de tests : c'est du data-mining par construction |

---

## 1. Modèles parcimonieux pré-déclarés

Ces modèles ont été écrits dans l'en-tête de `sources/attribution.py` **avant** de lancer la moindre régression de cet agent. Ils reposent sur le portefeuille de copie **actuel** (`data/mirror_positions_2026-12-04.json`, agrégé par symbole) et sur les tags eToro (`data/account_and_traders_2026-12-04.json`).

Honnêteté : ils ont été choisis **après** lecture du rapport 01. Ils ne sont donc pas « aveugles » aux résultats CAPM de 01. Ils le sont en revanche à toutes les régressions de ce rapport.

| Trader | Tags eToro | Portefeuille de copie actuel (poids en valeur) | Modèle PRE |
|---|---|---|---|
| leandrool | Investment Trusts, Technology Services | META 10 %, IB01 (T-bills) 8 %, GOOG 8 %, BTC 6 %, AMZN 6 %, MSFT 5 %, MSTR 2 %… | Mkt(Dev) + TECH + BTC |
| robchamow | Internet Software, Technology Services | UBER 16 %, META 11 %, AMZN 11 %, GOOG 10 %, NVDA 8 %, BTC 4 %, BABA 4 %… | Mkt(Dev) + TECH + BTC |
| FundManagerZech | Finance, Marine Shipping | BHF 12 %, GFC.PA 11 %, 0390.HK 8 %, YALA 8 %, ZIM 6 %, HK/Chine ≈ 22 %, BTC + ETH ≈ 4 % | Mkt(Dev) + SMB(Dev) + HML(Dev) + SHIP + CHINA |
| petelu | Aerospace & Defense, Airlines | RR.L 33 %, KOG.OL 25 %, NAS.OL 21 %, RHM.DE 19 % | Mkt(Dev) + DEF_EU + AIR |
| Poche réelle | — | union des 4 | Mkt(Dev) + TECH + BTC + DEF_EU + CHINA |

Limites de ce choix :
- Le portefeuille **actuel** sert à modéliser **tout** l'historique. Si le style a dérivé (Zech avant 2022, RHM ≈ 40 % chez petelu auparavant), le modèle décrit moins bien le passé.
- Zech détient aujourd'hui ≈ 4 % de crypto, mais BTC n'a **pas** été pré-déclaré pour lui. La variante « + BTC » est donc signalée **post hoc** (§4.2).

---

## 2. Tableau principal : alpha résiduel / t (Newey-West) / R², historique complet

`data/attribution_results.json`. α en %/an. Fenêtres : leandrool 2020-04 → 2026-10 (79 mois) ; Zech 2016-05 → 2026-10 (126) ; robchamow et petelu 2020-07 → 2026-10 (76) ; poche réelle 2023-12 → 2026-10 (35). FF6_US s'arrête un mois plus tôt.

| | CAPM Dev | FF6 Dev | FF6 US | FF6 ex-US | **PRE** | PRE + FF6 Dev | **RBSA** | Tout (diag.) |
|---|---|---|---|---|---|---|---|---|
| **leandrool** | +9,5 / 1,77 / 0,63 | +12,1 / 2,28 / 0,67 | +10,1 / 1,98 / 0,68 | +25,9 / 4,28 / 0,54 ᵃ | **+5,4 / 1,59 / 0,78** | +5,4 / 1,57 / 0,80 | **+4,4 / 1,29 / 0,80** | +4,5 / 1,09 / 0,82 |
| **FundManagerZech** | +12,6 / 2,18 / 0,11 | +14,1 / 2,26 / 0,16 | +13,1 / 2,29 / 0,15 | +16,6 / 2,64 / 0,18 | **+13,6 / 2,49 / 0,17** | +12,7 / 2,22 / 0,19 | **+6,0 / 1,23 / 0,32** | +6,4 / 1,39 / 0,38 |
| **robchamow** | +8,6 / 1,56 / 0,49 | +17,1 / 3,36 / 0,63 ᵇ | +14,8 / 3,43 / 0,65 ᵇ | +29,4 / 4,87 / 0,54 ᵃ | **+6,8 / 1,27 / 0,58** | +12,8 / 2,35 / 0,65 | **+5,5 / 1,21 / 0,64** | +12,5 / 1,96 / 0,72 |
| **petelu** | +17,9 / 2,01 / 0,35 | +11,4 / 1,35 / 0,42 | +15,2 / 1,79 / 0,36 | +12,0 / 1,57 / 0,52 | **+9,5 / 1,42 / 0,52** | +7,0 / 0,99 / 0,54 | **+10,3 / 1,36 / 0,54** | +14,1 / 1,52 / 0,60 |
| **Poche réelle (4 copies)** | +2,4 / 0,47 / 0,57 | +1,4 / 0,25 / 0,73 | — | — | **+1,2 / 0,37 / 0,88** | −4,1 / −1,41 / 0,93 | **−1,9 / −0,75 / 0,91** | −5,2 / −1,82 / 0,96 |
| Mélange des 4 de 01 (poids fixes, 2020-07 →) | +11,7 / 3,13 / 0,70 | +13,1 / 3,57 / 0,75 | — | — | +8,5 / 2,98 / 0,84 | +7,0 / 2,45 / 0,86 | +6,8 / 2,81 / 0,85 | +7,8 / 2,43 / 0,87 |

ᵃ **Modèle mal spécifié.** Leurs portefeuilles sont à ≈ 85-90 % américains ; le marché ex-US explique moins de variance (R² 0,54) que le simple CAPM Developed (0,63 / 0,49).
ᵇ Artefact « big tech » : voir le placebo au §3.

Pour la RBSA, la colonne α donne le rendement de sélection et R² = 1 − Var(résidu)/Var(trader).

**Poids RBSA sur l'historique complet** :
- leandrool : QQQ 33 %, **BTC 16 %**, XLF 14 %, EFA 11 %, MCHI 10 %, IWD 8 %.
- Zech : **BIL 60 %**, MCHI 16 %, **BTC 10 %**, SHIP 8 %, GDX 4 %.
- robchamow : **QQQ 59 %**, MCHI 16 %, DEF_EU 8 %, BIL 8 %.
- petelu : **DEF_EU 38 %, JETS 20 %**, DLS 15 %, EEM 15 %.
- Poche réelle : **BTC 20 %, MCHI 18 %**, EFA 16 %, JETS 12 %, IWD 11 %, SHIP 7 %.

**Décomposition du rendement au-dessus du taux sans risque**, modèle PRE (moyenne arithmétique annualisée = α + Σ β × moyenne du facteur) :

| | Rendement en excès | Marché | Thème 1 | Thème 2 | Thème 3 | **α** |
|---|---|---|---|---|---|---|
| leandrool | 25,4 | 11,2 | TECH 0,3 | **BTC 8,4** | — | 5,4 |
| robchamow | 19,8 | 9,1 | TECH 2,0 | BTC 1,9 | — | 6,8 |
| Zech (PRE) | 17,0 | 4,1 | SMB −0,7 / HML −0,2 | SHIP 1,1 | CHINA −0,8 | **13,6** |
| Zech (PRE + BTC, post hoc) | 17,0 | 2,4 | SMB −0,7 / HML −0,1 | SHIP 1,4 | CHINA −1,1 / **BTC 7,5** | 7,6 |
| petelu | 30,3 | 12,0 | **DEF_EU 9,2** | AIR −0,5 | — | 9,5 |
| Poche réelle | 17,4 | 13,9 | TECH −0,8 | **BTC 4,9** | DEF_EU 0,2 / CHINA −2,0 | 1,2 |

---

## 3. Placebo : l'alpha Fama-French des traders tech est une exposition achetable

**Question.** Les modèles FF6 donnent les alphas les plus significatifs aux traders big tech (robchamow t 3,4 ; leandrool FF6 ex-US t 4,3). Faut-il y voir de la compétence ?

**Test.** On applique les mêmes régressions à des ETF passifs, qui par définition n'ont aucune compétence. Fenêtre 2020-07 → 2026-10 (`_placebo` dans le JSON).

| Placebo passif | CAPM Dev | FF6 Dev | FF6 US | FF6 ex-US |
|---|---|---|---|---|
| QQQ | +2,0 % (t 0,53) | **+8,3 % (t 3,11)** | +4,0 % (t 1,68) | — |
| IWF (Russell 1000 Growth) | +0,4 % (t 0,12) | +5,1 % (t 3,04) | +1,5 % (t 1,06) | — |
| BTC-USD | +26,1 % (t 1,14) | +40,6 % (t 1,57) | +34,0 % (t 1,34) | — |
| **85 % QQQ + 15 % BTC** | +5,6 % (t 1,17) | **+13,1 % (t 2,94)** | +8,5 % (t 1,90) | **+31,2 % (t 5,49)** |
| Panier défense UE (EW 9) | **+25,9 % (t 2,21)** | +16,4 % (t 1,47) | +24,0 % (t 2,04) | — |
| URTH (contrôle) | +0,5 % (t 0,95) | −0,1 % (t −0,19) | −1,0 % (t −0,95) | — |

**Alpha différentiel**, c'est-à-dire la régression de (trader − 85 % QQQ − 15 % BTC) sur les facteurs :

| | CAPM Dev | FF6 Dev | FF6 US | FF6 ex-US |
|---|---|---|---|---|
| leandrool | +3,6 % (t 0,86) | −1,1 % (t −0,29) | +1,7 % (t 0,45) | −5,2 % (t −1,06) |
| robchamow | +3,0 % (t 0,48) | +3,9 % (t 0,68) | +6,3 % (t 1,15) | −1,8 % (t −0,27) |

**Lecture.**
- Les facteurs Fama-French ne captent ni la surperformance des mégacapitalisations technologiques de 2023-2025 ni celle du Bitcoin. Ces deux sources de rendement **ressortent donc comme de l'« alpha »**.
- Un portefeuille passif QQQ/BTC sans aucune compétence affiche un alpha FF6 **égal ou supérieur** à celui des deux traders.
- Une fois ce portefeuille soustrait, il ne reste rien de significatif.

**Verdict V2 : RÉFUTÉ ; V1 : ROBUSTE.**

Même constat pour petelu : un panier défense passif équipondéré a un alpha CAPM (+25,9 %) **plus élevé** que celui de petelu (+17,9 %). Sur cette période, choisir le secteur défense européen suffisait.

---

## 4. Par trader

### 4.1 leandrool : bêta marché ≈ 0,8, plus ≈ 16 % de Bitcoin

- **Expositions (PRE)** : β marché 0,79 (t 11,6), BTC 0,16 (t 6,0), TECH 0,06 (t 0,4, non significatif : ses big tech suivent déjà le marché). R² 0,78.
- Le BTC rapporte **8,4 pts/an** sur 25,4 pts de rendement en excès, contre 5,4 pts pour l'alpha.
- La poche IB01 (T-bills, 8 à 27 %) explique pourquoi le β est < 1 alors que les titres détenus ont un β > 1.

| Sous-période (mois) | CAPM Dev | FF6 Dev | PRE | RBSA |
|---|---|---|---|---|
| Avant 2022 (21) | +18,2 % (t 1,80) | +33,0 % (t 3,88) ᶜ | +9,9 % (t 1,69) | — (< 24 mois) |
| Depuis 2022 (58) | +6,2 % (t 0,98) | +5,9 % (t 1,28) | +4,5 % (t 1,12) | +3,6 % (t 0,91) |
| Depuis la copie, 2023-12 (35) | +1,7 % (t 0,23) | −1,3 % (t −0,15) | **+0,1 % (t 0,01)** | −2,7 % (t −0,71) |

ᶜ 21 mois pour 7 paramètres, avec un artefact FF6 + BTC (§3).

**Clone hors échantillon** : bêtas PRE estimés sur 2020-04 → 2023-11, puis appliqués sans alpha sur 2023-12 → 2026-10.
- leandrool : +83,7 % ; clone : +73,5 %.
- Résidu : +3,0 %/an (t 0,41).
- Le clone RBSA (QQQ 44 %, EEM 20 %, ITA 16 %, BTC 11 %) fait **+84,0 %**, soit autant que le trader.

**Verdict.** Exposition achetable **ROBUSTE**. Alpha résiduel **FRAGILE** (non significatif et nul depuis la copie). L'exposition BTC fait partie de ce qu'ADR-024 ne veut pas.

### 4.2 FundManagerZech : le seul résidu notable, concentré en 2020-21 ; profil de risque modifié depuis 2022

Le validateur (04) jugeait le risque de Zech mal décrit (β 0,42, R² 0,11 face au MSCI World). C'est confirmé, et le diagnostic est plus précis :

| Période (mois) | β marché | R² PRE | α PRE | α PRE + BTC (post hoc) | α RBSA |
|---|---|---|---|---|---|
| Historique complet (126) | 0,39 | 0,17 | +13,6 % (t 2,49) | +7,6 % (t 1,70) | +6,0 % (t 1,23) |
| Avant 2022 (68) | **0,11** | **0,06** | +20,1 % (t 2,19) | +9,6 % (t 1,39) | +10,6 % (t 1,34) |
| 2020-2021 (24) | 0,66 | 0,20 | +44,3 % (t 2,49) | +34,0 % (t 2,25) | — |
| Depuis 2022 (58) | 0,72 (0,53 avec BTC) | 0,57 (0,70 avec BTC) | +6,6 % (t 1,61) | +4,4 % (t 0,95) | +2,3 % (t 0,57) |
| Depuis la copie, 2024-01 (34) | 0,86 | 0,62 | +4,0 % (t 0,66) | — | −3,6 % (t −1,04) |

**Expositions depuis 2022** (PRE + BTC) :

| Facteur | β | t |
|---|---|---|
| Marché | 0,53 | 5,2 |
| SMB | 0,46 | 2,6 |
| SHIP | 0,12 | 4,1 |
| CHINA | 0,24 | 5,5 |
| BTC | 0,14 | 5,9 |

R² 0,70. Le style RBSA depuis la copie va dans le même sens : MCHI 34 %, XLE 20 %, BTC 13 %, SHIP 12 %, DLS 11 %.

Pour l'utilisateur, **Zech n'est plus un diversifiant à faible β**. C'est un portefeuille actions mondial orienté petites capis, Chine/HK, shipping et crypto (verdict V9).

**Hypothèses du validateur :**
- **Shipping 2021** : la contribution de SHIP est de +1,1 pt/an sur tout l'historique. En 2020-21, son β n'est que de 0,04 (t 0,9) et l'alpha reste à +44 %/an. Remplacer SHIP par le fret vrac (BDRY) ne change rien (α +14,1 %, t 2,42). **RÉFUTÉ** avec ce proxy. Il reste possible qu'une ligne précise, comme DAC en 2021, ait compté sans que le panier équipondéré le capte.
- **Petites capis value hors US** : FF6 ex-US donne α +16,6 % (t 2,64), avec un SMB ex-US de 0,74. Ajouter DLS au modèle donne α +13,2 % (t 2,52). **RÉFUTÉ** comme explication.
- **Chine** : β 0,12 sur tout l'historique, contribution −0,8 pt/an, puisque la Chine a sous-performé. Elle n'explique pas l'alpha ; elle **ajoute** du risque.
- **Crypto (non pré-déclaré)** : BTC a un β de 0,10, significatif même avant 2022 (t 2,9). Il apporte ≈ 7,5 pts/an et divise l'alpha par près de deux. Le facteur a été ajouté **après** les premiers résultats, mais la RBSA pré-déclarée lui attribue indépendamment 10 % de BTC. **PLAUSIBLE.**

**Clone hors échantillon** (bêtas estimés avant 2024-01) :
- Zech : +61,5 % ; clone PRE : +27,9 % ; résidu : +9,3 %/an (t 1,41).
- Clone RBSA : +43,3 % ; résidu : +5,2 %/an (t 0,93).
- Ce résidu positif est **gonflé par la dérive du bêta**. Le clone garde le β d'avant la copie (0,39, avec 67 % de BIL en RBSA), alors que Zech a ensuite pris ≈ 0,86 de β pendant un marché haussier.
- Si l'on ré-estime le β sur la même période, l'alpha tombe à +4,0 % (PRE, t 0,66), voire −3,6 % (RBSA).

**Ordre de grandeur de la puissance** : avec une volatilité résiduelle de ≈ 17 %/an, détecter +5 %/an à t = 2 demande (2 × 17 / 5)² ≈ **46 ans** de données.

**Verdict V5 : FRAGILE.** C'est le seul trader dont le modèle pré-déclaré garde un t > 2 (2,49). Mais :
1. ce t ne passe aucune correction multiple (p Holm 0,33 sur 28 tests ; 0,11 sur les 8 tests investissables) ;
2. il reste très en dessous du seuil de sélection d'≈ 3 à 3,7 (01 §3.3) ;
3. une exposition crypto en absorbe environ la moitié ;
4. il est concentré en 2020-21, une période où aucun facteur n'explique ses rendements ;
5. il n'est pas significatif depuis 2022.

### 4.3 robchamow : big tech US, plus 11 mois en liquidités en 2021-22

- **Expositions (PRE)** : marché 0,77 (t 5,7), TECH 0,54 (t 2,2), BTC 0,04 (t 1,2). R² 0,58. RBSA : 59 % QQQ.
- **11 mois exactement à 0,00 %** (2021-07 → 2022-05), soit un compte inactif ou entièrement en liquidités.
  - Pendant ces mois, le marché perd du terrain (S1 2022), ce qui gonfle l'alpha.
  - **Sans ces mois (post hoc)** : PRE α +2,9 % (t 0,63), CAPM +6,7 % (t 1,14).
  - Être resté en liquidités pendant la baisse de 2022 est **un seul épisode** : impossible d'en conclure à une compétence de timing.
- Les FF6 et PRE + FF6 restent à +10 à +17 % (t 2,3 à 3,4). Cela tient à des chargements **négatifs** sur HML (−0,45 à −0,66) et WML (−0,43, t −2,5) : FF « attend » une sous-performance d'un portefeuille croissance et anti-momentum, et le trader a gagné grâce aux mégacapitalisations. **Le placebo QQQ/BTC montre le même effet** (§3).

| Sous-période (mois) | CAPM Dev | FF6 Dev | PRE | RBSA |
|---|---|---|---|---|
| Avant 2022 (18, dont 6 inactifs) | −4,9 % (t −0,49) | +11,1 % (t 0,74) | −8,9 % (t −0,81) | — |
| Depuis 2022 (58, dont 5 inactifs) | +10,8 % (t 1,74) | +16,8 % (t 3,17) | +9,4 % (t 1,64) | +10,1 % (t 1,98) |
| Depuis la copie, 2024-08 (27) | −0,5 % (t −0,06) | +9,3 % (t 1,16) | **−0,3 % (t −0,05)** | −1,1 % (t −0,31) |

**Clone hors échantillon** (2024-08 → 2026-10) :
- robchamow : +39,9 % ; clone PRE : +38,6 % ; résidu : +1,0 %/an (t 0,14).
- Clone RBSA (63 % QQQ) : **+49,3 %**, soit mieux que le trader.

**Verdicts** : V2 RÉFUTÉ, V3 FRAGILE.

### 4.4 petelu : défense européenne et compagnies aériennes, β qui a grimpé depuis la copie

- **Expositions (PRE)** : marché 1,01 (t 6,3), DEF_EU 0,38 (t 4,1), AIR 0,18 (t 2,6). R² 0,52.
- Le pari défense rapporte **9,2 pts/an** sur 30,3 pts de rendement en excès.
- La RBSA place 38 % dans le panier défense UE et 20 % dans JETS.

**Sensibilité au proxy défense** (critique du validateur : « panier fait maison ») :

| Variante | α / an | t | R² |
|---|---|---|---|
| Mkt + DEF_EU (EW 9, avec KOG) + AIR = PRE | +9,5 % | 1,42 | 0,52 |
| Mkt + DEF_EU | +7,9 % | 1,20 | 0,49 |
| Mkt + DEF_US (ITA) + AIR | +18,0 % | 2,06 | 0,41 |
| Mkt + DEF_EU + DEF_US + AIR | +8,9 % | 1,31 | 0,53 |
| Depuis 2023-04 : Mkt + **DFNS** (ETF UCITS) + AIR | +13,1 % | 1,21 | 0,50 |
| Depuis 2023-04 : Mkt + DEF_EU + AIR | +7,2 % | 0,91 | 0,61 |

**Lecture.**
- Avec n'importe quel proxy de défense **européenne**, l'alpha est non significatif (t de 0,9 à 1,4).
- Seul ITA (défense **US**) laisse un t de 2,06, mais avec un R² plus faible : c'est le mauvais benchmark, comme l'avait noté le validateur.
- Les variantes qui mettent RHM à ≈ 40 % (pondération passée de petelu) n'ont **pas** été testées. Ce serait répliquer ses choix a posteriori (data-mining).

| Sous-période (mois) | CAPM Dev | PRE |
|---|---|---|
| Avant 2022 (18) | −0,3 % (t −0,02) | +17,5 % (t 0,90) |
| Depuis 2022 (58) | +24,6 % (t 2,39) | +10,6 % (t 1,39) |
| Depuis la copie, 2025-08 (15) | −11,0 % (t −1,29), **β 1,72** | −8,6 % (t −1,71), β 1,83 |

Le FF6 depuis la copie (−55 %, t −5,6) n'est pas interprétable : 15 mois pour 7 paramètres.

**Clone hors échantillon** (2025-08 → 2026-10) :
- petelu : +12,8 % ; clone PRE : +14,9 % ; résidu : +1,1 %/an (t 0,15).
- Clone RBSA : +13,5 %.

**Verdict V4 : ROBUSTE.** L'« alpha » est un pari sectoriel que l'on peut prendre passivement, et que l'on ne souhaite pas sous ADR-024. Depuis la copie, petelu a un β de ≈ 1,7-1,8 : la copie est **plus risquée que le marché**, sans prime.

---

## 5. Correction multiple

**Famille principale** : 4 traders × 7 modèles (CAPM, FF6 Dev/US/ex-US, PRE, PRE + FF6, RBSA), soit **28 tests** bilatéraux sur le t NW (`_multiple_testing`).

| Test | α | t NW | p | p Holm | q BH |
|---|---|---|---|---|---|
| robchamow FF6 ex-US | +29,4 % | 4,87 | < 0,001 | **< 0,001** | < 0,001 |
| leandrool FF6 ex-US | +25,9 % | 4,28 | < 0,001 | **0,002** | 0,001 |
| robchamow FF6 US | +14,8 % | 3,43 | 0,001 | **0,027** | 0,009 |
| robchamow FF6 Dev | +17,1 % | 3,36 | 0,001 | **0,032** | 0,009 |
| Zech FF6 ex-US | +16,6 % | 2,64 | 0,009 | 0,224 | 0,052 |
| **Zech PRE** | +13,6 % | 2,49 | 0,014 | 0,326 | 0,066 |
| robchamow PRE + FF6 | +12,8 % | 2,35 | 0,022 | 0,479 | 0,072 |
| … (21 autres tests) | | ≤ 2,29 | ≥ 0,024 | ≥ 0,50 | ≥ 0,072 |

**Lecture.**
- Les 4 tests qui passent Holm sont **tous** des FF6 appliqués à des portefeuilles big tech + BTC. Le placebo passif fait autant ou mieux (§3) : ce sont des artefacts de modèle, pas de la compétence.
- Restreint aux **modèles investissables pré-déclarés** (PRE et RBSA, 8 tests), le meilleur test est Zech PRE : p = 0,014, soit p Holm = **0,11**. **Aucun alpha investissable ne passe.**
- **Sous-périodes** : 36 tests (3 sous-périodes × CAPM/FF6/PRE × 4 traders). Le plus petit p ajusté par Bonferroni (0,018) correspond à petelu FF6 depuis la copie (t −5,6, **négatif**, 15 mois pour 7 paramètres), un sur-ajustement. Le plus grand t positif est leandrool FF6 avant 2022 (t 3,88, 21 mois), un artefact FF6/BTC.
- **Biais de sélection** en plus (01 §3.3) : ces 4 traders ont été choisis après coup parmi des centaines de Popular Investors. Le seuil réaliste est t ≈ 3 à 3,7. Seuls les artefacts FF6 le dépassent.

---

## 6. Bonus : la poche « 4 copies agrégées »

Deux constructions :

1. **Poche réelle approchée** (2023-12 → 2026-10, 35 mois).
   - Chaque mois : moyenne des copies **actives**, pondérée par leur financement net. leandrool (1 555 $) dès 2023-12 ; Zech (1 500 $) dès 2024-01 ; robchamow (1 000 $) dès 2024-08 ; petelu (1 043 $) dès 2025-08.
   - Rebalancement mensuel implicite.
   - Les vrais versements ont été plus tardifs (01 §4.2). Cette série décrit donc les **expositions** de la poche, pas son rendement monétaire réel (+15,4 %, voir 01).
2. **Mélange des 4 de 01** : poids fixes égaux à la valeur actuelle, de 2020-07 à 2026-10. Ce portefeuille est **assemblé après coup**.

**Poche réelle, expositions (PRE + FF6)** : marché 1,14 (t 15,9), HML 0,51 (t 4,5), RMW 0,65 (t 3,5), TECH 0,32 (t 3,0), **BTC 0,18 (t 9,9)**, **CHINA 0,20 (t 6,8)**, DEF_EU ≈ 0. R² 0,93.

| Poche réelle | α / an | t NW | R² |
|---|---|---|---|
| CAPM Dev | +2,4 % | 0,47 | 0,57 (β 1,11) |
| FF6 Dev | +1,4 % | 0,25 | 0,73 (β 1,24) |
| PRE | +1,2 % | 0,37 | 0,88 |
| PRE + FF6 | −4,1 % | −1,41 | 0,93 |
| RBSA (BTC 20 %, MCHI 18 %, EFA 16 %, JETS 12 %, IWD 11 %) | −1,9 % | −0,75 | 0,91 |

**Mélange des 4 de 01** :
- Sur 2020-07 → 2026-10 : PRE +8,5 % (t 2,98), RBSA +6,8 % (t 2,81).
- Depuis 2023-12 : PRE +3,4 % (t 1,03), RBSA +1,5 % (t 0,55).
- Le t ≈ 3 sur l'historique complet est celui qu'on obtient en combinant quatre gagnants **choisis après coup** et corrélés de 0,3 à 0,7 (V12 FRAGILE).

**Verdict V11.**
- La poche de l'utilisateur équivaut à **≈ 1,1 fois le marché mondial, plus ≈ 15-20 % de crypto et ≈ 20 % de Chine**, sans alpha (point estimé −4 à +2 %/an).
- Rapporté à la poche, l'équivalent passif serait ≈ 80 % actions mondiales, 15-20 % BTC et 20 % MCHI, avec un levier implicite d'≈ 1,1. Cela n'a rien à voir avec l'objectif « faire comme le marché » d'ADR-024.
- La faible puissance (35 mois) ne permet pas d'exclure un alpha modeste, mais rien ne l'indique.

---

## 7. Conclusion : alpha achetable, alpha non voulu, ou alpha réel ?

| Trader | D'où vient l'« alpha » apparent | Achetable par ETF ? | Voulu sous ADR-024 ? | Résidu après facteurs | Verdict global |
|---|---|---|---|---|---|
| leandrool | marché (β 0,8) + **Bitcoin** (≈ 16 %), dont 8,4 pts/an de BTC | Oui : actions mondiales + QQQ + ETP BTC | **Non** (crypto) | +4 à +5 %, t ≤ 1,6 ; ≈ 0 depuis la copie | Exposition achetable **ROBUSTE** ; alpha **non démontré** |
| robchamow | big tech US (≈ 60 % QQQ) + 11 mois en liquidités en 2021-22 | Oui : QQQ | Partiellement (concentration tech US) | +3 à +7 %, t ≤ 1,3 ; ≈ 0 depuis la copie | Exposition achetable **ROBUSTE** ; alpha FF6 **RÉFUTÉ** |
| FundManagerZech | avant 2022 : quasi rien d'expliqué (R² 0,06), ≈ 10 % BTC ; depuis 2022 : petites capis, Chine, shipping, BTC | En partie (MCHI, DLS/SCZ, BTC ; shipping par actions) | **Non** (Chine, crypto, shipping) | +6 à +8 %, t 1,2-1,7 (après BTC) ; +4 % depuis la copie, t 0,7 | **FRAGILE** : seul résidu notable, concentré en 2020-21 |
| petelu | **défense européenne** (9,2 pts/an) + aérien, β ≈ 1 → 1,8 depuis la copie | Oui : ETF défense UCITS (DFNS, EUAD) + JETS | **Non** (pari sectoriel) | +7 à +10 %, t 1,0-1,4 ; −8,6 % depuis la copie | Pari sectoriel **ROBUSTE** ; alpha **non démontré** |
| Poche réelle | marché × 1,1 + crypto + Chine | Oui | **Non** | ≈ 0 (−4 à +2 %) | **Aucun alpha** sur 2023-12 → 2026-10 |

**Réponse à la question.**
- Trois traders sur quatre n'ont pas d'alpha propre : leur alpha apparent s'explique par des expositions à des facteurs ou secteurs qu'on peut acheter en ETF.
  - L'enjeu n'est pas surtout le coût. La copie n'a pas de frais de gestion explicites, mais 0,1 à 0,7 pt/an de frictions selon 04. Les ETF équivalents coûtent environ 0,2 à 0,6 %/an (ordre de grandeur non vérifié ici).
  - L'enjeu est que **l'utilisateur ne veut pas ces expositions** : crypto, Chine, secteur défense, β > 1, concentration tech US. Elles sont contraires à l'objectif « faire comme le marché » et à la contrainte de perte maximale.
- **Zech** garde un résidu de +6 à +14 %/an selon le modèle. Il n'est pas significatif après correction multiple et biais de sélection, il vient surtout de 2020-21, et il est nul depuis 2022 et depuis la copie. Son profil actuel (β ≈ 0,6-0,9, Chine, crypto, shipping) ne correspond plus au diversifiant de l'historique.
- **Ce rapport ne change rien à la recommandation B de 03/04.** Il la renforce sur un point précis : même la seule « trace d'alpha » (Zech) ne justifie pas une copie à titre d'outil de diversification.

---

## 8. Ce qui n'est PAS démontré, et limites

- **Novembre 2026 est exclu** : les facteurs French s'arrêtent en 2026-10 (US : 2026-09). La période depuis la copie compte donc 1 mois de moins que chez 01.
- **Séries eToro non auditées** : rendement pondéré dans le temps calculé par eToro, sans frais de conversion EUR→USD. Toute l'analyse est en USD. Les expositions et alphas en EUR seraient les mêmes, au facteur EURUSD commun près, puisque trader et clone le subissent de la même façon.
- **Paniers maison équipondérés** (défense UE, shipping), sans pondération par capitalisation. Les ETF défense UCITS n'existent que depuis 2023 (DFNS) et 2024 (EUAD) : trop courts pour l'historique complet. Il n'y a pas d'ETF de porte-conteneurs.
- **Facteurs thématiques en écart à URTH** : un β de 0,4 sur DEF_EU signifie « 40 % de défense UE **à la place** du monde ». Les ETF ont des frais (0,1 à 0,6 %) que BTC-USD et les paniers n'ont pas.
- **Modèles pré-déclarés à partir du portefeuille actuel**, appliqués à tout l'historique : le style de Zech avant 2022 et la part de RHM chez petelu ont changé. La variante BTC pour Zech et l'exclusion des mois inactifs de robchamow sont **post hoc** et signalées comme telles. Elles ne font pas partie de la famille de tests.
- **Poche réelle** : pondération par financement net et rebalancement mensuel implicite. Ce n'est pas le rendement pondéré par l'argent réel, qui est moins bon (01 §4.2 ; 04 §1).
- **Faible puissance** : 15 à 35 mois depuis la copie. Un alpha de +3 à +5 %/an ne peut être ni confirmé ni exclu ; il faudrait 17 à 46 ans pour le détecter à t = 2.
- **L'alpha de Zech en 2020-21 reste inexpliqué** : environ +34 %/an avec BTC, t 2,25 sur 24 mois. Seul l'historique de ses positions (non disponible) permettrait de dire s'il vient de quelques titres (DAC ? SPAC ?).
- Pas de test de timing de marché (Treynor-Mazuy, Henriksson-Merton) : hors périmètre, et les 11 mois à 0 % de robchamow ne constituent qu'un seul épisode.

## 9. Fichiers produits (ce dossier)

- `RAPPORT.md` — ce rapport.
- `sources/fetch_etf.py` — téléchargement yfinance et conversion en USD.
- `sources/attribution.py` — régressions OLS + Newey-West, RBSA (SLSQP, poids ≥ 0 de somme 1), sous-périodes, clones hors échantillon, placebo, Holm/Bonferroni/BH. Modèles pré-déclarés en en-tête.
- `sources/french_raw/` — ZIP et CSV de la Kenneth French Data Library (Developed, US, Developed ex-US ; 5 facteurs + momentum).
- `data/etf_monthly_usd.csv`, `data/etf_daily_close_local.csv`, `data/etf_meta.json` — séries ETF et actions.
- `data/attribution_results.json` — tous les résultats (bêtas, t, contributions, R² ajusté, volatilité résiduelle, clones, placebo, tests multiples).
- `data/attribution_stdout.txt` — sortie lisible du script.

Reproduction : `backend/venv/bin/python -I sources/fetch_etf.py <ce dossier>`, puis `backend/venv/bin/python -I sources/attribution.py <ce dossier>`.

## Références

- Fama, E. & French, K. (2015), *A five-factor asset pricing model*, JFE 116 ; Carhart, M. (1997), *On persistence in mutual fund performance*, JF 52 (facteur momentum).
- Kenneth R. French Data Library, https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html (fichiers datés « 202610 Bloomberg » / « 202609 CRSP »).
- Sharpe, W. F. (1992), *Asset allocation: management style and performance measurement*, JPM 18(2) — returns-based style analysis.
- Newey, W. & West, K. (1987), Econometrica 55 ; Holm, S. (1979), Scand. J. Stat. 6 ; Benjamini, Y. & Hochberg, Y. (1995), JRSS-B 57.
- Harvey, C., Liu, Y. & Zhu, H. (2016), *…and the cross-section of expected returns*, RFS 29 (seuil t ≈ 3).
- Rapports 01 (`../01_historique_traders/RAPPORT.md`) et 04 (`../04_validation/RAPPORT.md`) de cette recherche.
