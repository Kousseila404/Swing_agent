# Agent 01 — Historique des 4 traders copiés et résultat réel de l'utilisateur (2026-12-04)

## Résumé exécutif (10 lignes)

1. **Résultat réel des 4 copies** : 5 098 $ versés, 5 883 $ de valeur → **+785 $ (+15,4 %)**, retraits nuls. Avec les mêmes dates de versement, un ETF MSCI World aurait fait **≈ +511 $ de plus** (estimation). **FRAGILE** sur le montant exact, **ROBUSTE** sur le sens.
2. **L'incohérence −477 $ / +651 $ est élucidée.** Le champ « openPnl » (+651 $) n'est pas un P&L latent : c'est le **P&L total** (réalisé +1 114 $ et latent −477 $). Additionner closedPnl et openPnl compte donc le réalisé deux fois. La bonne mesure est valeur − financement net.
3. Copier un trader reproduit bien sa performance : sur 2 semaines, l'écart est de 0,1 à 0,6 pt. Le grand écart « trader +60 à +78 % / copieur +13 % » vient du **calendrier des versements** : une bonne part de l'argent a été ajoutée en 2025 (lots d'ajout de fonds datés), après les bonnes années des traders.
4. `copiersGain ≈ 0` n'est **pas** une preuve que les copieurs perdent : toute la famille de champs « copieurs » vaut 0 et n'est pas alimentée.
5. **Alpha brut** (régression mensuelle contre MSCI World, en USD) : leandrool +9,0 %/an (t = 1,7) ; FundManagerZech +12,2 %/an (t = 2,2, β 0,42) ; robchamow +8,0 %/an (t = 1,4) ; petelu +17,2 %/an (t = 2,0).
6. Aucun des quatre n'atteint le seuil d'environ 3 qu'impose le **biais de sélection** : on les a choisis après coup parmi des milliers de Popular Investors.
7. **Persistance nulle.** Après la date de copie, l'alpha devient −10 % à +5,5 %/an (t de −0,6 à +0,6). Sur la 2ᵉ moitié de leur historique, il est non significatif pour tous. Sans 2020-2021, Zech tombe à +4,1 %/an (t = 0,7).
8. L'alpha de petelu est un **pari sectoriel défense**. Contre un panier défense européen, il reste +9,6 %/an (t = 1,1) ; avec MSCI World et défense ensemble, +7,4 % (t = 0,9). Rheinmetall, qui pèse ≈ 40 % chez lui, a perdu 56 % depuis le début de la copie.
9. **Verdict « compétence démontrée »** : leandrool FRAGILE, Zech FRAGILE (le meilleur dossier, mais concentré sur 2020-21), robchamow FRAGILE (alpha disparu depuis 2023), petelu FRAGILE en tant que sélectionneur (PLAUSIBLE en tant que bêta défense). **Aucun n'est ROBUSTE.**
10. Le mélange des 4 copies affiche t = 2,9 sur 2020-2026, mais ce chiffre est entièrement in-sample. Depuis 2024 il tombe à t = 0,85 ; en 2026 à date, +0,6 % contre +7,4 % pour MSCI World.

---

## 0. Sources et méthode

| Donnée | Source (appel) | Fichier brut |
|---|---|---|
| Profils publics, 8 périodes | `get-trader-profile-summary` (4 noms par appel), une fois pour chacune des périodes CurrMonth, OneMonthAgo, ThreeMonthsAgo, SixMonthsAgo, CurrYear, OneYearAgo, LastYear, LastTwoYears | `trader_profiles_all_periods_2026-12-04.json` |
| Gains **mensuels et annuels** complets depuis l'ouverture | `execute-read GET /api/v1/user-info/people/{username}/gain` (route publique « Users Info ») | `trader_gain_history_2026-12-04.json` (cohérence vérifiée : le produit des mensuels redonne l'annuel publié à ±0,03 pt) |
| Gains quotidiens 2026-11-20 → 12-03 | `execute-read GET /api/v2/portfolios/{username}/gain/daily` | `tracking_check_2w_2026-12-04.json` |
| Financement, valeur et P&L de chaque copie | `execute-read POST /api/v1/trading/info/aggregate-portfolio` (route en lecture seule : `mirrorLevel=totals`, `instrumentLevel=none`) | `copier_real_results_2026-12-04.json` |
| Dates d'ouverture des positions de copie | `get-my-positions-and-orders` (scope = mirrorId, symbole filtré, detail=full) + `data/mirror_positions_2026-12-04.json` | `deposit_batches_evidence.json` |
| Indices (rendement total, ETF) | yfinance (`auto_adjust`) : URTH (MSCI World, USD), SPY, QQQ, IWN (Russell 2000 Value), ACWI, VWCE.DE (EUR), IWDA.AS, DFNS.L, EURUSD ; panier défense européen équipondéré en USD (RHM.DE, BA.L, SAF.PA, LDO.MI, HO.PA, SAAB-B.ST, AIR.PA, RR.L) ; ^IRX pour le taux sans risque | `sources/*.csv` |
| Scripts | — | `sources/*.py` |

Conventions :
- Toutes les séries de traders sont en **USD**, en rendement pondéré dans le temps calculé par eToro.
- Pour les régressions, on exclut le premier mois (partiel) et décembre 2026 (mois en cours).
- Régression : r_trader − rf = α + β (r_indice − rf), sur données mensuelles. On donne le t de Student classique et celui de Newey-West (3 retards).
- La perte maximale (« DD ») est calculée sur données mensuelles. Elle sous-estime donc le creux intra-mois.
- Les ETF servent d'indices : leurs frais (0,07 à 0,3 %/an) pénalisent légèrement l'indice.

Aucune donnée personnelle n'a été envoyée à un service externe : yfinance ne reçoit que des tickers publics. **Aucun ordre** n'a été passé, aucune route d'écriture n'a été appelée, aucune copie n'a été modifiée.

---

## 1. Définition exacte des périodes eToro (résout `_note_periods`)

Le champ `activity.firstActivity` renvoyé par chaque appel donne le début de la fenêtre. **Toutes les fenêtres se terminent aujourd'hui (2026-12-04)** :

| Période | Fenêtre réelle |
|---|---|
| CurrMonth | 2026-12-01 → auj. (mois en cours) |
| OneMonthAgo | 2026-11-01 → auj. |
| ThreeMonthsAgo | 2026-09-01 → auj. |
| SixMonthsAgo | 2026-06-01 → auj. |
| CurrYear | 2026-01-01 → auj. (année en cours) |
| OneYearAgo | 2025-12-04 → auj. (12 mois glissants) |
| **LastYear** | **2025-01-01 → auj. (≈ 23 mois, PAS l'année civile 2025)** |
| LastTwoYears | 2024-12-04 → auj. (24 mois glissants) |

D'où les « incohérences » apparentes. Pour leandrool, LastYear (+16,2 %) = 2025 (+20,9 %) × 2026 à date (−4,5 %). Pour petelu, LastTwoYears ≈ LastYear parce que décembre 2024 vaut ≈ 0.

Autres limites des profils :
- Les statistiques de portefeuille (trades, instruments) sont **identiques** pour LastYear et LastTwoYears : elles sont plafonnées.
- `peakToValleyStart == peakToValleyEnd` partout : ces dates ne sont pas fiables.
- Pour avoir des années civiles, il faut la route `/gain`, utilisée ci-dessous.

---

## 2. Historique par trader

### 2.1 Rendements annuels civils (USD) contre indices, mêmes mois

Source : `/gain` (trader) et yfinance (indices). Fichier `trader_vs_index_stats.json` → `yearly_vs_index`. Les années partielles sont signalées par (n mois).

| Année | leandrool | Zech | robchamow | petelu | MSCI World (URTH) | S&P 500 | Nasdaq-100 | Russell 2000 Value | Défense UE (panier EW) |
|---|---|---|---|---|---|---|---|---|---|
| 2016 (mai→) | — | +14,0 % | — | — | +6,5 % | +10,1 % | +13,0 % | +26,9 % | — |
| 2017 | — | +18,4 % | — | — | +22,9 % | +21,7 % | +32,7 % | +7,7 % | — |
| 2018 | — | −9,4 % | — | — | −8,6 % | −4,6 % | −0,1 % | −13,0 % | — |
| 2019 | — | +0,4 % | — | — | +28,1 % | +31,2 % | +39,0 % | +22,0 % | — |
| 2020 | +91,9 % (9 m) | +71,0 % | +48,9 % (6 m) | +6,1 % (6 m) | +15,8 % (année) | +18,3 % | +48,4 % | +4,7 % | — |
| 2021 | +36,3 % | +68,4 % | +0,4 % ¹ | +28,3 % | +22,3 % | +28,7 % | +27,4 % | +28,0 % | +0,2 % |
| 2022 | −24,0 % | −11,9 % | −5,7 % ¹ | +0,8 % | −18,0 % | −18,2 % | −32,6 % | −14,8 % | +31,0 % |
| 2023 | +56,2 % | +24,8 % | +60,5 % | +62,9 % | +23,9 % | +26,2 % | +54,9 % | +14,6 % | +66,8 % |
| 2024 | +46,9 % | +20,6 % | +33,9 % | +42,6 % | +18,7 % | +24,9 % | +25,6 % | +7,6 % | +39,2 % |
| 2025 | +20,9 % | +21,2 % | +21,3 % | +97,9 % | +21,4 % | +17,7 % | +20,8 % | +12,4 % | +106,8 % |
| 2026 (→ nov.) | −4,0 % | +6,8 % | −2,3 % | −1,6 % | +7,4 % | +8,3 % | +7,5 % | +16,1 % | −4,2 % |

¹ robchamow a 11 mois consécutifs à exactement 0,00 % (juillet 2021 → mai 2022) : compte inactif ou tout en liquidités. Les années annuelles « publiées » par eToro sont dans le JSON brut. Pour 2020, la colonne URTH donne l'année civile entière. Les comparaisons mois par mois sont dans le JSON.

**À retenir.**
- Depuis 2025, **aucun des quatre ne bat MSCI World**, sauf petelu en 2025. Or petelu fait moins bien que le panier défense en 2025 (+97,9 % contre +106,8 %).
- **En 2026, les quatre font moins bien que MSCI World**, de −0,6 à −11,4 pts.

### 2.2 Risque, style, ancienneté

| | leandrool | FundManagerZech | robchamow | petelu |
|---|---|---|---|---|
| Historique de gains depuis | 2020-03-10 | **2016-04-11** | 2020-06-02 | 2020-06-04 |
| Mois exploitables | 80 | 127 | 77 | 77 |
| Statut / encours géré | pi-elite / 0,31 M$ | pi-certified / **26,6 M$** | pi-elite-pro / 4,3 M$ | pi-elite / 1,1 M$ |
| Copieurs | 141 | 10 890 | 1 739 | 311 |
| Rendement annualisé (CAGR, mensuel) | 28,4 % | 18,6 % | 22,0 % | 32,9 % |
| Volatilité annualisée | 21,5 % | 18,4 % | 20,1 % | **26,5 %** |
| MSCI World, même fenêtre (CAGR / vol / pire baisse) | 16,8 % / 15,2 % / −25,5 % | 12,3 % / 14,5 % / −25,5 % | 14,3 % / 15,0 % / −25,5 % | idem robchamow |
| Pire baisse mensuelle | −26,8 % (2022) | −20,0 % | −16,3 % | −17,4 % (avec un mois à −17,4 % en mars 2026) |
| Pire baisse eToro « peak to valley », 2 ans | −21,2 % | −14,6 % | −21,5 % | −21,4 % |
| Pire baisse quotidienne sur 2 ans | −4,6 % | −4,6 % | −5,9 % | **−9,9 %** |
| Score de risque eToro (actuel / max mensuel) | 4 / 5 | 4 / 5 | 4 / 6 | 5 / 6 |
| Meilleur / pire mois | +18,7 % / −10,8 % | +16,2 % / −10,1 % | +20,7 % / −9,3 % | +27,4 % / −17,4 % |
| Corrélation avec MSCI World | 0,80 | **0,33** | 0,70 | 0,59 |
| Style (secteurs, titres principaux) | Big tech US + BTC/MSTR, Hermès. **IB01.L (T-bills 0-1 an) = 19-27 % du portefeuille.** 25 titres aujourd'hui, 46 sur 2 ans | Valeur / small caps mondiales : finance, transport maritime (DAC, ZIM), Chine-HK (0390.HK), BHF, GFC.PA. 24 titres aujourd'hui, **99 sur 2 ans**, ligne principale ≤ 5 % | Big tech US (META, UBER, GOOG, NVDA, AMZN, NFLX) + BTC. 18 titres aujourd'hui, 33 sur 2 ans | **Défense / aéronautique / compagnies aériennes** : RHM.DE ≈ 40-44 %, RR.L, NAS.OL, KOG.OL. 7 titres dans la copie, 21 sur 2 ans |
| Rotation (trades sur 2 ans) | 688 | 673 | 1 097 | **73** (faible) |
| Levier / vente à découvert | 100 % sans levier, 100 % long | 99,85 % sans levier, 98,9 % long | 100 % sans levier, 100 % long | 98,6 % sans levier (1,4 % levier moyen), 100 % long |
| Taille moyenne d'une position | 0,5 % | 0,5-0,7 % | 0,5 % | 3,5 % |

Sources : `trader_profiles_all_periods_2026-12-04.json`, `trader_vs_index_stats.json`, `trader_alpha_robustness.json`, positions de copie (`data/mirror_positions_2026-12-04.json`). Les identifiants d'instruments ont été résolus via `get-instruments-overview` : 1442 = IB01.L, 9007 = DAC, 1003 = META, 4435 = BHF, 1186 = UBER, 2335 = 0390.HK, 2587 = RHM.DE.

---

## 3. Alpha, bêta et t de Student (chance ou compétence)

### 3.1 Historique complet, plusieurs indices de référence

`trader_vs_index_stats.json`. α annualisé ; t (OLS / Newey-West).

| Trader | Indice | β | α / an | Erreur-type de α | t OLS / NW | R² | Ratio d'information |
|---|---|---|---|---|---|---|---|
| leandrool | MSCI World | 1,12 | +9,0 % | 5,2 % | 1,72 / 1,70 | 0,64 | 0,69 |
| | Nasdaq-100 (QQQ) | 0,75 | +10,7 % | 5,9 % | 1,81 / 1,81 | 0,54 | 0,72 |
| | S&P 500 + Nasdaq-100 | 1,10 / −0,01 | +7,8 % | — | 1,48 | — | — |
| FundManagerZech | MSCI World | **0,42** | +12,2 % | 5,5 % | **2,24 / 2,13** | 0,11 | 0,70 |
| | Russell 2000 Value | 0,26 | +14,4 % | 5,5 % | 2,62 / 2,49 | 0,09 | 0,81 |
| | S&P 500 + R2000 Value | 0,32 / 0,07 | +12,1 % | — | 2,16 | — | — |
| robchamow | MSCI World | 0,95 | +8,0 % | 5,8 % | 1,38 / 1,48 | 0,49 | 0,56 |
| | Nasdaq-100 | 0,73 | +8,0 % | 5,5 % | 1,47 / 1,55 | 0,55 | 0,60 |
| petelu | MSCI World | 1,03 | +17,2 % | 8,7 % | 1,97 / 1,95 | 0,34 | 0,80 |
| | **Défense UE (panier EW)** | 0,58 | **+9,6 %** | 8,5 % | **1,13** / 1,37 | 0,41 | 0,47 |
| | MSCI World + défense UE | 0,65 / 0,42 | +7,4 % | — | **0,94** | — | — |

**Années d'historique nécessaires pour atteindre t = 2** avec le ratio d'information observé, soit (2/IR)² : leandrool 8,4 ans (il en a 6,7) ; Zech 8,1 ans (il en a 10,6 → t = 2,2) ; robchamow 12,8 ans ; petelu 6,3 ans contre MSCI World, mais ≈ 18 ans contre le panier défense.

### 3.2 Robustesse : persistance et années exceptionnelles

`trader_alpha_robustness.json` et `trader_vs_index_stats.json`. α contre MSCI World.

| Trader | 1ʳᵉ moitié | 2ᵉ moitié | 24 derniers mois | Hors 2020-2021 | **Depuis le début de la copie (hors échantillon pour l'utilisateur)** |
|---|---|---|---|---|---|
| leandrool | 2020-04→2023-07 : +11,6 % (t 1,80) | 2023-08→2026-11 : +6,3 % (t 0,76) | −3,9 % (t −0,48) | +5,6 % (t 0,96) | 2023-12→ : +1,2 % (t 0,13), β 1,28 |
| Zech | 2016-05→2021-07 : **+22,5 % (t 2,45)** | 2021-08→2026-11 : +4,5 % (t 0,77) | +4,8 % (t 0,52) | **+4,1 % (t 0,74)** | 2024-01→ : +5,5 % (t 0,63) |
| robchamow | 2020-07→2023-08 : +15,4 % (t 1,59) | 2023-09→2026-11 : **−0,1 % (t −0,02)** | −2,1 % (t −0,23) | +10,0 % (t 1,60) | 2024-08→ : −1,1 % (t −0,13) |
| petelu | +10,3 % (t 1,05) | +19,6 % (t 1,45) | +21,4 % (t 1,33) | +23,5 % (t 2,39) ² | 2025-08→ (16 mois) : −9,9 % (t −0,60), β 1,67 |

² petelu hors 2020-21 contre MSCI World = rallye de la défense 2022-2025. Contre le panier défense, l'alpha n'est pas significatif (§3.1).

### 3.3 Biais de sélection

- Les quatre ont été choisis **après** de bonnes performances, parmi les Popular Investors d'eToro. Ce programme filtre déjà les survivants (encours, copieurs, performance).
- Si l'on prend le meilleur de N traders **sans aucune compétence**, son t de Student attendu vaut ≈ √(2 ln N) : **3,0 pour N = 100, 3,7 pour N = 1 000, 4,1 pour N = 5 000**. Le seuil de 3 de Harvey-Liu-Zhu va dans le même sens.
- Le meilleur t observé ici est 2,24 (Zech). **Aucun n'approche ce seuil.**
- Le panier des 4 copies, pondéré par leur valeur actuelle, montre α = +11,1 %/an, t = 2,94 (77 mois, β 0,94). C'est exactement le chiffre qu'on obtient en assemblant **après coup** quatre gagnants. Sur la partie hors échantillon (depuis 2024), il tombe à +5,6 %/an, t = 0,85. En 2026 à date : +0,6 % contre +7,4 % pour MSCI World (`copies_mix_portfolio_stats.json`).
- Les corrélations entre traders vont de 0,34 à 0,73 : leandrool et robchamow (0,73) font largement le même pari big tech + BTC.

### 3.4 Verdicts « compétence démontrée »

| Trader | Verdict | Motif |
|---|---|---|
| leandrool | **FRAGILE** | t = 1,7 sur l'historique complet, qui tombe à 1,0 hors 2020-21. Alpha ≈ 0 depuis la copie et négatif sur 24 mois. Bêta > 1 avec 20-27 % en T-bills : l'excès de rendement vient surtout du bêta tech/crypto. |
| FundManagerZech | **FRAGILE** (meilleur dossier) | Seul t > 2 (2,2 sur 10,6 ans) avec un bêta faible (0,42), donc vraie diversification. Mais **l'alpha vient de 2020-2021** (+71 %, +68 %) : t = 0,7 hors 2020-21 et 0,8 sur la 2ᵉ moitié. Sous le seuil de sélection. |
| robchamow | **FRAGILE** (quasi réfuté pour la période récente) | t = 1,4. Alpha **nul depuis septembre 2023** (t −0,02) et négatif depuis la copie. 11 mois d'inactivité en 2021-22. |
| petelu | **FRAGILE** comme sélectionneur, **PLAUSIBLE** comme bêta défense | +17 %/an contre MSCI World, mais t = 0,9-1,1 une fois la défense prise en compte. Un seul titre pèse ≈ 40 %. Rheinmetall a perdu 56 % depuis la copie et le panier défense −4 % en 2026 : le pari s'est retourné. |
| Persistance de l'alpha des 4 après sélection | **RÉFUTÉ** pour la période observée | Depuis la date de copie, aucun alpha n'est significatif (t de −0,6 à +0,6) ; 2026 est sous MSCI World pour les quatre. Avec 1 à 3 ans de recul, on ne peut pas exclure un alpha modeste, mais rien ne le montre. |

---

## 4. Résultat RÉEL de l'utilisateur par copie

### 4.1 Élucidation de `_note_pnl` (−477 $ contre +651 $) — ROBUSTE

Source : `POST /api/v1/trading/info/aggregate-portfolio`, 2026-12-04T10:35Z. La spécification de la route définit chaque champ.

| Champ eToro | Définition (spécification de l'API) | Total des 4 copies |
|---|---|---|
| `mirrorNetFunding` | dépôts − retraits dans la copie | **5 098,33 $** (retraits = 0) |
| `mirrorClosedPositionsPnl` (= « closedPnl ») | P&L réalisé cumulé depuis le début | +1 114,46 $ |
| Σ `pnl` des positions ouvertes | P&L **latent**, mesuré contre le coût d'ouverture de chaque position | ≈ −477 $ |
| `mirrorPositionsPnl` (= « openPnl » de l'outil) | « **Total P&L from open AND closed positions** » | +649,43 $ |
| `mirrorActiveMargin − mirrorNetFunding` | crédits hors P&L des positions (**probablement des dividendes** ; plus fort chez Zech, qui détient des valeurs de rendement : 91,9 $) | +135,71 $ |
| `mirrorLiquidationValue` | valeur actuelle | **5 883,47 $** |

Identités vérifiées au centime près :
- Σ des montants investis dans les positions ouvertes = financement + réalisé + crédits − liquidités de la copie. Pour leandrool : 1 555 + 293,80 + 14,73 − 1,24 = 1 862,29 $.
- Valeur = financement + P&L des positions + crédits.

**Explication.**
- Les gains réalisés (1 114 $) ont été **réinvestis** dans de nouvelles positions. Ces positions sont aujourd'hui en moins-value latente (−477 $), d'où le −477 $.
- « openPnl » +651 $ est en fait un P&L **total**, réalisé compris.
- **La formule du brief (closedPnl + openPnl)/invested compte donc le réalisé deux fois** : elle donnerait +34,6 % au lieu de +15,4 %.
- Bonne mesure : (valeur − financement net) / financement net.

### 4.2 Rendement réel par copie et comparaison sur la même fenêtre

Sources : `copier_real_results_2026-12-04.json` et `deposit_batches_evidence.json`. Indices : rendement total du dernier cours avant le début de la copie au 2026-12-03.

| | leandrool | FundManagerZech | robchamow | petelu | **Total** |
|---|---|---|---|---|---|
| Début de copie (preuve) | **2023-12-01** (plus ancienne position ouverte) | ≈ **2023-12-04** (ids interpolés) | **2024-07-05** (position AXP + interpolation de l'id de copie) | **2025-07-07** (lot d'ouverture) | — |
| Financement net (dépôts − retraits) | 1 555 $ | 1 500 $ | 1 000 $ | 1 043,33 $ | 5 098,33 $ |
| Valeur au 2026-12-04 | 1 771,70 $ | 1 695,20 $ | 1 240,65 $ | 1 175,92 $ | 5 883,47 $ |
| **Gain réel en USD** | **+216,7 $ (+13,9 %)** | **+195,2 $ (+13,0 %)** | **+240,7 $ (+24,1 %)** | **+132,6 $ (+12,7 %)** | **+785,1 $ (+15,4 %)** |
| Gain réel en EUR (si tout avait été versé au début) | +15,8 % | +14,0 % | +24,0 % | +22,8 % | — |
| Annualisé si tout avait été versé au début (minorant) | 4,4 %/an | 4,2 %/an | 9,3 %/an | 8,9 %/an | — |
| Trader, même fenêtre (rendement pondéré dans le temps) | +78,1 % | +59,7 % | +32,0 % | +21,2 % | — |
| MSCI World (URTH, USD), même fenêtre | +64,4 % | +63,1 % | +38,2 % | +19,2 % | — |
| VWCE (EUR), même fenêtre | +65,6 % | +64,0 % | +38,3 % | +31,1 % | — |
| Indice propre au style, même fenêtre | Nasdaq-100 +75,8 % | R2000 Value +52,7 % | Nasdaq-100 +38,5 % | ETF défense DFNS +6,3 % ; RHM −56 % | — |

**Pourquoi l'écart copieur / trader est-il si grand (+14 % contre +78 % pour leandrool) ?**

- **Ce n'est pas un défaut de copie.** Sur la seule fenêtre propre disponible, du 2026-11-20 au 2026-12-02 (`tracking_check_2w_2026-12-04.json`), copieur et trader évoluent presque à l'identique :

  | | Copieur | Trader |
  |---|---|---|
  | leandrool | +5,91 % | +5,68 % |
  | Zech | +4,29 % | +4,23 % |
  | robchamow | +6,98 % | +6,69 % |
  | petelu | +7,66 % | +8,21 % |

  Verdict : **PLAUSIBLE** (fenêtre courte, mais cohérente avec le point suivant).
- **C'est le calendrier des versements.** Les positions encore ouvertes montrent des **lots d'ajout de fonds** : des dizaines de positions ouvertes à la même milliseconde, au même cours, sur les titres que le trader détient déjà.
  - leandrool : 2025-06-05, 2025-07-01 et **2025-09-08** (99 positions).
  - petelu : **2025-09-08** (31 positions, ≥ 407 $).
  - Zech : ≈ 2025-08-20.
- **Le calcul inverse le confirme.** Si un seul versement devait reproduire le multiple réel, il faudrait le placer en janvier-février 2025 pour leandrool, juillet-août 2025 pour Zech, septembre-octobre 2024 pour robchamow et juillet-août 2025 pour petelu (`copier_effective_deposit_date.json`). Pour Zech, cela tombe exactement sur le lot d'août 2025.
- **Conclusion.** L'argent a été ajouté **après** les bonnes années des traders (2023-2024). Depuis, ils sont à plat : de septembre 2025 à aujourd'hui, leandrool ×1,007, Zech ×1,032, robchamow ×1,001, petelu ×1,075. C'est le schéma classique du copieur qui suit la performance passée.

**Comparaison à flux identiques** (`copier_vs_index_counterfactual.json` ; estimation, les vraies dates et montants de chaque dépôt n'étant pas exposés par l'API) :

| | Multiple réel du copieur (USD) | MSCI World, mêmes dates effectives | Manque à gagner contre MSCI World | En EUR : copieur / VWCE |
|---|---|---|---|---|
| leandrool | ×1,139 | ×1,311 | **−267 $** | ×1,10 / ×1,26 |
| FundManagerZech | ×1,130 | ×1,196 | **−99 $** | ×1,21 / ×1,27 |
| robchamow | ×1,241 | ×1,318 | **−78 $** | ×1,28 / ×1,36 |
| petelu | ×1,127 | ×1,192 (ETF défense ×1,01) | **−68 $** | ×1,20 / ×1,26 |
| **Total** | ×1,154 | — | **≈ −511 $** (≈ −10 pts sur le financement) | — |

Verdicts :
- « Les copies de l'utilisateur ont battu l'indice » : **RÉFUTÉ**, sur chacune des 4 copies, en USD comme en EUR.
- Montant exact du manque à gagner : **FRAGILE** (méthode de la date effective).

Frais : la valeur de la copie est **nette** de tous les coûts internes à la copie (spreads, éventuels frais par trade, crypto, frais de nuit). Le suivi sur 2 semaines ne montre pas de coût visible. **Non mesuré** : les frais de conversion EUR→USD au moment des dépôts, à la charge du compte.

### 4.3 Écart « gain affiché du trader » contre `copiersGain` ≈ 0

`copiersGain` vaut 0,0 / −0,4 % / +0,1 % / −0,3 % sur **toutes** les périodes. Il va de pair avec `copiedTrades = 0`, `copyTradesPct = 0`, `copyInvestmentPct = 0` et `virtualCopiers = 0`, eux aussi identiques sur toutes les périodes (`trader_profiles_all_periods_2026-12-04.json`, `_note_copiers`). Cette famille de champs **n'est pas alimentée** par la route publique.

**Verdict : non interprétable, RÉFUTÉ comme preuve** que les copieurs ne gagnent rien. Le vrai écart copieur / trader de l'utilisateur vient du calendrier des versements (§4.2), pas du mécanisme de copie.

### 4.4 Stop de copie : pertinence pour la limite de baisse de −25 %

Source : `mirrorStopLoss`, `aggregate-portfolio`.

| Copie | Paramètre | Seuil de liquidation | Baisse correspondante |
|---|---|---|---|
| leandrool | 5 % | 91,89 $ | ≈ −95 % |
| Zech | 5 % | 81,62 $ | ≈ −95 % |
| robchamow | 50 % | 500 $ | ≈ −60 % |
| petelu | 10 % | 107,45 $ | ≈ −91 % |

Concrètement, **aucune protection** compatible avec une perte maximale de −25 % sur l'argent du mariage.

---

## 5. Ce qui n'est PAS démontré / limites

- **Dates et montants exacts de chaque dépôt dans chaque copie** : non exposés par `aggregate-portfolio`. Le rendement pondéré par l'argent exact reste donc estimé. L'appel `GET /api/v1/trading/info/real/pnl` (champs `startedCopyDate`, `initialInvestment`, `depositSummary`) le donnerait. Il n'a pas été lancé ici à cause de sa taille (1 018 positions) ; un script local pourrait l'enregistrer sans passer par le contexte.
- **Nature des +136 $ de crédits hors P&L des positions** : hypothèse « dividendes » non vérifiée.
- Suivi copieur / trader mesuré sur **2 semaines** seulement (deux instantanés de `backend/data/etoro/history.json`, lus sans modification).
- Indices = ETF (URTH, SPY…) via yfinance, rendement total. Le panier défense UE est une construction maison (8 titres équipondérés, en USD) et non un indice officiel.
- Aucune régression multifactorielle complète (Fama-French : value, taille, momentum) : l'alpha de Zech peut en partie être une prime value / small cap mondiale, ce qui affaiblirait encore la thèse de la compétence.
- Les gains eToro sont calculés par eToro et non audités. Petite incohérence entre les gains par période du profil et ceux de la route `/gain` (par exemple Zech LastYear : profil +30,1 % contre +28,4 % recomposé), sans effet sur les conclusions.

## 6. Fichiers produits (dans ce dossier)

- `trader_gain_history_2026-12-04.json` — gains mensuels et annuels bruts des 4 traders, depuis l'ouverture.
- `trader_profiles_all_periods_2026-12-04.json` — profils sur les 8 périodes, avec la définition des périodes.
- `trader_vs_index_stats.json` — CAGR, volatilité, pire baisse, régressions (CAPM et 2 facteurs), moitiés, 24 derniers mois, tableau annuel contre indices.
- `trader_alpha_robustness.json` — hors 2020-21, depuis la copie, années nécessaires pour t = 2.
- `copies_mix_portfolio_stats.json` — mélange des 4 copies pondéré par leur valeur.
- `copier_real_results_2026-12-04.json` — données de la route `aggregate-portfolio`, rendements réels, fenêtres d'indices.
- `copier_effective_deposit_date.json`, `copier_vs_index_counterfactual.json`, `deposit_batches_evidence.json` — calendrier des versements et contrefactuel.
- `tracking_check_2w_2026-12-04.json` — suivi copieur / trader sur 2 semaines.
- `sources/` — CSV des indices (yfinance) et scripts Python de calcul.
