# 03 — Facteurs & satellite : rapport (2026-12-02)

> Statut : critères écrits AVANT tout calcul (section 1), puis résultats. Verdict : satellite NON (confiance élevée), tilt factorielle NON (confiance moyenne à élevée).

## 1. Question et critères écrits d'avance

**Question.** Pour la poche actions de ce profil (≈ 4 100 $ + 140 €/mois, CTO français,
horizon 2-5 ans, drawdown max −25 %, dépense en EUR), une tilt factorielle ou un satellite
de sélection apporte-t-il quelque chose de démontré par rapport à un ETF indiciel large ?

**Dates de publication pré-enregistrées** (coupure in-sample / post-publication, à la
McLean-Pontiff) : value HML 1985 (Rosenberg-Reid-Lanstein), momentum 1993
(Jegadeesh-Titman), profitabilité RMW 2013 (Novy-Marx), investissement CMA 2004
(Titman-Wei-Xie), taille SMB 1981 (Banz), faible variance 2006 (Ang-Hodrick-Xing-Zhang).
Seconde coupure « vrai hors échantillon produit » : date de lancement de chaque ETF.

**Précision reçue avant tout calcul (même jour)** : mariage ≈ fin 2028 avec une partie
seulement du capital → deux poches. Ma question porte sur la **poche actions long terme**
(horizon 5-10 ans et plus, taille = une partie seulement des ≈ 4 100 $ + 140 €/mois).
Les critères C4/S3 ci-dessous sont donc évalués sur fenêtres glissantes de **5 et 10 ans**
(3 ans gardé en sensibilité). Changement fait avant d'avoir vu un seul résultat.

**Critères — tilt factorielle long-only (ETF) retenue seulement si TOUS :**
- C1 : excès long-only vs marché capi, net du surcoût de mise en œuvre, t ≥ 2 sur la
  période post-publication US ;
- C2 : même signe sur les marchés développés hors US / Europe 1990+ (réplication) ;
- C3 : significatif après correction multiple (Holm, sur toutes les variantes consignées) ;
- C4 : sur l'horizon de la poche (fenêtres glissantes de 5 et 10 ans), probabilité de
  faire moins bien que le marché < 40 % ;
- C5 : n'aggrave ni le drawdown maximal ni la CVaR 5 % en EUR ;
- C6 : historique réel de l'ETF depuis son lancement : estimation ponctuelle ≥ 0 vs
  l'indice capi correspondant.

**Critères — satellite 30 titres momentum 12-1 (ADR-022) retenu seulement si :**
- S1 : prime momentum long-only grandes capitalisations post-1993, nette de coûts
  réalistes, t ≥ 2 sur données sans biais de survivance (CRSP / Ken French) ;
- S2 : coût total eToro de CE satellite (commission par ligne, change, spread, impôt)
  inférieur à la moitié de la prime post-publication estimée ;
- S3 : sur 5 et 10 ans, probabilité de sous-performer le marché < 40 %.
Sinon : satellite rejeté.

**Critère — faible volatilité « pour tenir −25 % » :** pertinente seulement si le
proxy low-vol, en EUR, reste ≥ −25 % en 2000-02, 2008-09, 2020 et 2022, OU réduit
le drawdown d'au moins 1/3 vs le marché dans les 4 épisodes sans coûter plus de
1 pt/an de rendement sur longue période. Réduction < 1/3 ou dans < 4 épisodes →
« aide partielle, ne remplace pas l'allocation ».

**Coûts de mise en œuvre pré-enregistrés** pour les proxies long-only (surcoût annuel vs
un ETF capi : frais + rotation) : momentum 0,60 %/an, autres tilts 0,30 %/an,
équipondéré 0,20 %/an. Fixés avant de lancer `longonly.py`.

## 2. Données et méthode

| Source | Contenu | Période |
|---|---|---|
| Ken French Data Library (CRSP, **sans biais de survivance**) | facteurs US SMB/HML/RMW/CMA/Mom ; portefeuilles 5×5 taille × (momentum 12-2, profitabilité, B/M, variance, beta) ; quintiles de variance ; quintiles de taille équipondérés | 1926/1963 → 2026-09 |
| Ken French (Bloomberg) | Developed ex-US et Europe : facteurs + 5×5 taille × (momentum, OP, B/M) | 1990 → 2026-10 |
| yfinance (clôtures ajustées) | 14 paires ETF factoriel / ETF capi de référence (US, EAFE, UCITS Xetra) | lancement → 2026-11 |
| FRED | USD/EUR (DEXUSEU 1999+, DEM synthétique OCDE 1960-1998) | 1960 → |
| eToro (page officielle « fees ») | 1 $ à l'ouverture et 1 $ à la clôture de chaque position action (UE) ; ETF 0 commission ; conversion EUR↔USD 0,75 % ; ETF US accessibles aux clients UE seulement en CFD (pas de KID PRIIPs, source tierce) | consulté 2026-12-02 |

Méthode : rendements mensuels ; excès vs marché capi de la même région ; t de
Newey-West (6 retards) ; coupure avant / après publication ; fenêtres glissantes 3/5/10 ans
(pas mensuel, donc chevauchantes : descriptif, pas un test) ; drawdowns en EUR
(mensuels pour Ken French, journaliers pour les ETF) ; correction de Holm sur les 44
p-values décisionnelles. Proxy « grandes capis » = quintile de taille supérieur (seuils
NYSE) — c'est ce qu'un ETF factoriel grandes capis détient, pas un panier de 30 titres.

**Variantes consignées (toutes rapportées, aucune écartée après coup)** :
- A. long-short (`premia.py`) : 6 US + 4 DevExUS + 4 Europe = 14 séries, chacune plein
  échantillon / pré / post-publication + décennies + corrélations ;
- B. long-only nets (`longonly.py`) : 7 US + 3 DevExUS + 3 Europe = 13 séries ; 4 épisodes ;
- B2. low-vol vs mélange marché+T-bill au même beta (β estimé avant 2006) : 3 séries ;
- C. ETF réels (`etf_live.py`) : 14 paires + DD journaliers EUR ;
- D. satellite eToro (`satellite_cost.py`) : 4 tailles de poche × 3 rotations ; impôt :
  2 taux × 3 rotations × 3 horizons (bootstrap 4 000 chemins, blocs de 12 mois) ;
- E. Holm (`holm.py`) sur A-post (14) + B (13) + B2-post (3) + C (14) = 44 tests.
  Avec les 54 tests PIT du 2026-11-20, la barre réelle est encore plus haute.

Reproduire : `fetch_factors.py` puis `premia.py`, `longonly.py`, `lowvol_beta.py`,
`etf_live.py --daily`, `satellite_cost.py`, `holm.py` (tous `nice -n 19 python -I`,
< 80 Mo de RAM, < 20 s chacun). Résultats bruts : `out_*.csv`.

## 3. Résultats

### 3.1 Primes long-short (papier, brutes de coûts, non accessibles à un particulier)

| Série | Début | Prime /an plein | t | Pré-pub /an (t) | Post-pub /an (t) | Baisse post-pub | Pire 12 mois (somme) | DD max |
|---|---|---|---|---|---|---|---|---|
| US Mom | 1927 | 7,4 % | 4,7 | 8,7 % (4,7) | 5,0 % (1,7) | −42 % | −102 % (1932) | −78 % |
| US HML (value) | 1926 | 4,2 % | 3,1 | 5,8 % (3,2) | 2,0 % (1,0) | −66 % | −49 % | −58 % |
| US RMW (profitab.) | 1963 | 3,0 % | 2,7 | 3,3 % (2,6) | 1,6 % (0,8) | −52 % | −45 % | −42 % |
| US CMA (invest.) | 1963 | 2,9 % | 2,9 | 4,6 % (3,5) | 0,0 % (0,0) | −101 % | −17 % | −28 % |
| US SMB (taille) | 1926 | 2,0 % | 1,7 | 3,4 % (2,0) | 0,2 % (0,2) | −93 % | −40 % | −55 % |
| US LowVar (Lo−Hi, non couvert) | 1963 | 1,3 % | 0,4 | 2,5 % (0,7) | −1,3 % (−0,2) | — | −93 % | −84 % |
| DevExUS Mom | 1990 | 7,8 % | 3,4 | — | 8,0 % (3,3) | — | −45 % | −41 % |
| Europe Mom | 1990 | 10,2 % | 4,2 | — | 9,9 % (3,9) | — | −49 % | −46 % |
| DevExUS HML | 1990 | 5,0 % | 2,7 | — | 5,0 % (2,7) | — | −31 % | −35 % |
| Europe HML | 1990 | 4,2 % | 2,0 | — | 4,2 % (2,0) | — | −34 % | −51 % |
| DevExUS / Europe RMW | 1990 | 3,3 / 3,7 % | 3,8 / 3,6 | 4,3 / 4,9 % | 1,6 / 1,6 % (1,3 / 1,1) | −63 / −67 % | −10 / −13 % | −20 / −20 % |

- **McLean-Pontiff reproduit** : baisse post-publication médiane ≈ 60 % aux US (leur
  étude : −26 % hors échantillon, −58 % après publication, 97 anomalies). **Aucune prime
  US n'est significative après sa publication.**
- Instabilité : value US −56 % cumulé de 2007-01 à 2020-10 (« décennie perdue ») ;
  momentum −49 % en mars-mai 2009 et −74 % en juillet-août 1932 (krachs de rebond).
  Décennie 2020 : momentum +3,7 %/an, value +1,8 %, low-vol −13,6 %.
- Corrélations US 1963+ : HML-CMA 0,68 ; momentum ≈ 0 avec tout (−0,19 avec HML) —
  la diversification entre facteurs est réelle, mais sur primes post-publication faibles.
- Seules **momentum DevExUS et Europe long-short** passent Holm (p ajusté 0,03 et 0,004).
  Mais long-short, petites capis incluses, brut de coûts : pas investissable ici.

### 3.2 Tilts long-only réalisables (grandes capis, nets du coût pré-enregistré)

| Proxy | β | Excès post-pub /an | t post | TE | P(sous-perf.) 5 ans | 10 ans | DD max EUR (vs marché) |
|---|---|---|---|---|---|---|---|
| US équipondéré grandes (≈ RSP), 1981+ | 1,04 | −0,2 % | −0,3 | 3 % | 43 % | 37 % | −61 % (−59 %) |
| US momentum, 1993+ | 0,96 | +1,4 % | 0,9 | 9 % | 38 % | 42 % | −59 % (−59 %) |
| US profitabilité, 2013+ | 0,93 | +0,7 % | 0,6 | 5 % | 11 % | 0 % (46 fen.) | −59 % (−59 %) |
| US value, 1985+ | 1,31 | +2,0 % | 0,8 | 18 % | 53 % | 68 % | −70 % (−59 %) |
| US faible variance grandes, 2006+ | 0,62 | −2,6 % | −1,1 | 9 % | 53 % | 55 % | −50 % (−59 %) |
| US faible beta grandes, 2006+ | 0,65 | −3,3 % | −1,8 | 9 % | 85 % | 96 % | −51 % (−59 %) |
| US quintile faible variance, 2006+ | 0,70 | −0,6 % | −0,4 | 7 % | 39 % | 16 % | −53 % (−59 %) |
| DevExUS momentum, 1993+ | 0,94 | +0,5 % | 0,3 | 9 % | 54 % | 54 % | −65 % (−52 %) |
| Europe momentum, 1993+ | 0,91 | +1,2 % | 0,7 | 10 % | 34 % | 32 % | −59 % (−54 %) |
| DevExUS / Europe profitab., 2013+ | 0,95 / 0,88 | −0,8 / −0,5 % | −0,6 / −0,3 | 5-6 % | 50 / 51 % | 43 / 43 % | −60 / −57 % |
| DevExUS / Europe value, 1990+ | 1,14 / 1,20 | +2,1 / +1,4 % | 1,4 / 0,9 | 9-10 % | 45 / 65 % | 53 / 75 % | −61 / −65 % |

**Aucun tilt long-only n'atteint t ≥ 2 après publication** (C1 échoue partout ; Holm :
aucun). Les seules estimations positives cohérentes entre régions sont momentum (+0,5 à
+1,4 %/an) et value (+1,4 à +2,0 %/an, mais avec un TE de 9-18 % et 53-75 % de chances
de sous-performer sur 10 ans). Le long-only ne capte qu'une fraction de la prime
long-short (Israel-Moskowitz 2013 : une grande partie vient de la jambe vendeuse et des
petites capis). Long-only, le momentum n'a pas « krashé » en 2009 : il a sous-performé
(+7,9 % contre +26,4 % en mars-mai 2009). Limite : le portefeuille « grandes capis value »
ne compte que 12-22 titres depuis 2019 (bruité).

### 3.3 Historique réel des ETF factoriels depuis leur lancement (hors échantillon produit)

| ETF | vs | Depuis | Écart géom. /an | t | TE | DD jour EUR 2020 (réf.) | 2022 (réf.) |
|---|---|---|---|---|---|---|---|
| RSP (S&P 500 équipondéré) | SPY | 2003-07 | −0,2 % | 0,1 | 5 % | −38 % (−33 %) ; 2008 : −57 % (−51 %) | −16 % (−17 %) |
| XDEW (S&P 500 EW, UCITS EUR) | SXR8 | 2014-10 | −2,5 % | −1,3 | 6 % | −39 % (−34 %) | −15 % (−17 %) |
| USMV (min-vol US) | SPY | 2011-12 | −2,9 % | −1,6 | 7 % | −32 % (−33 %) | −13 % (−17 %) |
| SPLV (low-vol US) | SPY | 2011-07 | −3,6 % | −1,5 | 10 % | −35 % (−33 %) | −14 % (−17 %) |
| MVOL (min-vol Monde UCITS) | URTH | 2013-01 | −2,7 % | −1,3 | 9 % | −28 % (−33 %) | −13 % (−17 %) |
| EFAV (min-vol EAFE) | EFA | 2011-12 | −0,4 % | −0,4 | 7 % | −29 % (−34 %) | −14 % (−17 %) |
| MTUM (momentum US) | SPY | 2013-06 | +0,3 % | 0,3 | 9 % | −34 % (−33 %) | −23 % (−17 %) |
| IMTM (momentum EAFE) | EFA | 2015-03 | +0,8 % | 0,4 | 6 % | −31 % (−34 %) | −18 % (−17 %) |
| IS3R (momentum Monde UCITS) | EUNL | 2014-12 | +1,2 % | 0,6 | 8 % | −31 % (−34 %) | −20 % (−17 %) |
| QUAL (qualité US) | SPY | 2013-09 | −0,4 % | −0,4 | 3 % | −33 % (−33 %) | −19 % (−17 %) |
| IQLT (qualité EAFE) | EFA | 2015-03 | +0,8 % | 0,9 | 3 % | −33 % (−34 %) | −18 % (−17 %) |
| IS3Q (qualité Monde UCITS) | EUNL | 2014-12 | +0,1 % | 0,1 | 3 % | −32 % (−34 %) | −18 % (−17 %) |
| VLUE (value US) | SPY | 2013-06 | −1,5 % | −0,3 | 9 % | −38 % (−33 %) | −15 % (−17 %) |
| IS3S (value Monde UCITS) | EUNL | 2014-12 | −1,2 % | −0,3 | 8 % | −35 % (−34 %) | −14 % (−17 %) |

Aucun écart significatif (|t| max 1,6). Sur 11-23 ans de vie réelle, **les ETF
factoriels n'ont rien apporté de mesurable** : momentum et qualité ≈ +0 à +1 %/an,
min-vol / value / équipondéré −1 à −3,6 %/an (période de marché haussier tiré par les
méga-capis, défavorable par construction à ces tilts). C6 échoue pour min-vol, value
et équipondéré.

### 3.4 Faible volatilité et la contrainte −25 %

| Épisode (DD en EUR, mensuel) | Marché US | LowVar grandes | Mélange même β (≈ 65 % actions + T-bill) |
|---|---|---|---|
| 2000-02 | −53 % | −40 % | −41 % |
| 2008-09 | −45 % | −27 % | −29 % |
| 2020 | −20 % | −14 % | −13 % |
| 2022 | −12 % | −6 % | −8 % |

- La faible volatilité réduit le drawdown de 25 à 54 % selon l'épisode, mais **pas d'un
  tiers dans les 4 épisodes** et **pas sous −25 % en 2000-02 ni en 2008** ; en 2020,
  en données journalières, USMV a perdu −32 % en EUR (SPY −33 %) : aucune protection
  dans un krach rapide. Rendement long terme : −1,8 %/an vs marché (grandes capis).
- Elle fait **à peu près la même chose que détenir moins d'actions** : vs un mélange
  marché + T-bill au même beta, mêmes drawdowns à ±3 pts, alpha +0,7 %/an (t 0,8)
  en grandes capis ; +1,7 %/an (t 2,6, post-2006 t 2,5) pour le quintile toutes tailles,
  qui ne passe pas Holm (p ajusté 0,46).
- Verdict selon le critère écrit : **aide partielle, ne remplace pas l'allocation**.
  Tenir −25 % se règle par la part actions / poche sûre (agent allocation), pas par un tilt.

### 3.5 Le satellite ADR-022 sur eToro, à cette taille

Coût de mise en œuvre (commission 1 $ par côté + spread 0,10 %), hors change et impôt :

| Poche long terme | Satellite (30 %) | Par ligne | Rotation 10 % /mois | 20 % | 30 % | Taille pour coût ≤ 0,5 %/an |
|---|---|---|---|---|---|---|
| 25 % du capital | 308 $ | 10 $ | 26 % an 1 ; 5,8 %/an sur 10 ans | 44 % ; 11,2 % | 62 % ; 16,6 % | 14 400 $ / 28 800 $ / 43 200 $ |
| 50 % | 615 $ | 21 $ | 13 % ; 3,0 % | 22 % ; 5,8 % | 31 % ; 8,6 % | idem |
| 75 % | 923 $ | 31 $ | 8,7 % ; 2,1 % | 15 % ; 4,1 % | 21 % ; 6,0 % | idem |
| 100 % (ADR-022 initial) | 1 230 $ | 41 $ | 6,6 % ; 1,6 % | 11 % ; 3,2 % | 16 % ; 4,7 % | idem |

(Moyenne 10 ans plus basse car les apports grossissent la poche.) Le seuil de
rentabilité dépend du nombre d'ordres, pas du capital : 30 lignes × 20 % × 2 côtés ×
12 mois = 144 ordres/an = 144 $/an.

Traînée fiscale PFU (rotation vs achat-conservation, gains imposés chaque année vs à la
liquidation ; proxy momentum en EUR, borne haute) : médiane −0,6 %/an à 5 ans,
**−1,0 %/an à 10 ans**, −1,6 %/an à 20 ans (rotation 20 %) ; 30 % ou 31,4 % : même
ordre. Un ETF capitalisant UCITS ne déclenche **aucun** impôt sur sa rotation interne.

Total (rotation 20 %, 10 ans) : **4,2 à 12,2 %/an** selon la taille de la poche, contre
une prime brute plausible de 0 à 2 %/an. Probabilité de sous-performer le marché sur
5 ans : 91 à 100 % ; sur 10 ans : ≈ 100 % (S1, S2, S3 échouent).

## 4. Robuste / fragile / réfuté

**Robuste**
- Les primes factorielles baissent de ≈ 40-100 % après publication aux US ; aucune n'y
  est significative ensuite (montré ici et par McLean-Pontiff 2016, Hou-Xue-Zhang 2020).
- En long-only grandes capis, aucun tilt n'a d'excès significatif ; les ETF factoriels
  réels n'ont rien apporté de mesurable sur 11-23 ans.
- Un satellite de 30 actions sur eToro à 300-1 200 $ coûte 4-12 %/an : réfuté par
  l'arithmétique, indépendamment de toute statistique. Il faudrait ≥ 15-40 k$.
- Équipondéré (RSP) : pas de prime (−0,2 %/an sur 100 ans de proxy et 23 ans de RSP),
  drawdowns plus profonds (2008 : −57 % vs −51 % en EUR).

**Fragile**
- Momentum hors US (long-short) : seul résultat qui passe Holm, mais ni investissable
  ni retrouvé en long-only grandes capis (t 0,3-0,7) ni en ETF (t 0,4-0,6).
- Alpha low-vol au même beta (+1,7 %/an, t 2,5) : dépend de la construction, ne passe
  pas la correction multiple.
- Value hors US (+1,4 à +2,1 %/an long-only) : TE élevé, 53-75 % de chances de faire
  moins bien sur 10 ans.

**Réfuté pour ce profil** : satellite de sélection d'actions ADR-022 ; tilt équipondéré ;
faible volatilité comme moyen de tenir −25 %.

## 5. Recommandation (poche actions long terme, CTO, petits montants)

1. **Satellite : NON** — confiance **élevée**. À 300-1 200 $, les commissions par ligne
   seules (4-12 %/an) dépassent la meilleure prime plausible (0-2 %/an) d'un facteur 2
   à 10. Ne pas le rouvrir avant une poche satellite ≥ 30 k$ ET une preuve d'edge
   (qui n'existe pas aujourd'hui).
2. **Tilt factorielle : NON** — confiance **moyenne à élevée**. Aucun critère C1-C6
   n'est rempli par aucun facteur. Le cœur reste **un seul ETF actions large, pondéré
   par la capitalisation, UCITS, capitalisant, coté en EUR** (0 commission sur eToro, pas
   de change sur les apports, aucun impôt avant la vente). Choix Monde vs S&P 500 :
   agent allocation / implémentation.
3. **RSP : NON** — pas de prime démontrée, drawdowns plus profonds, et pour un client UE
   un ETF US passe en CFD sur eToro (frais overnight) avec dividendes distribués imposés
   chaque année.
4. **Low-vol / min-vol : pas comme protection.** Si l'on veut un risque plus faible,
   réduire la part actions de la poche (même effet, plus simple, plus transparent).
5. Option tolérée, non recommandée : si l'utilisateur tient à « un peu de facteur »,
   une ligne **ETF UCITS momentum ou qualité monde ≤ 20 % de la poche** (0 commission,
   pas d'impôt sur la rotation interne), tenue ≥ 10 ans et pré-enregistrée — en sachant
   que l'espérance est 0 à +1 %/an et qu'il y a ≈ 40-50 % de chances de faire moins bien
   que l'ETF capi sur 10 ans.

## 6. Limites

- Proxies Ken French bruts de coûts ; les coûts pré-enregistrés (0,2-0,6 %/an) sont des
  ordres de grandeur. Les portefeuilles « grandes capis » ne sont pas exactement les
  indices MSCI / S&P des ETF.
- Drawdowns Ken French mensuels (sous-estiment les creux intra-mois ; les ETF sont en
  journalier). EUR avant 1999 = DEM synthétique ; avant 1960 pas de conversion.
- Historique ETF court (11-23 ans), une seule grande phase de marché (méga-capis
  croissance) : il ne peut pas réfuter une prime de 1 %/an, seulement ne pas la montrer.
- Modèle fiscal au prorata (borne haute de la traînée) ; impôt payé « dans » le
  portefeuille ; PFU 2026 à 31,4 % (hausse de CSG) à confirmer — effet négligeable ici.
- Frais eToro : page officielle consultée le 2026-12-02 ; la restriction CFD sur ETF US
  pour clients UE et le taux de change 0,75 % (vs 1,5 % annoncé ailleurs après 06/2026)
  viennent de sources tierces : à vérifier par l'agent implémentation sur le compte.
- Le satellite réel (30 titres équipondérés, 4/secteur) est plus concentré que le proxy ;
  rien n'indique qu'il ferait mieux, et il porterait plus de risque spécifique.
