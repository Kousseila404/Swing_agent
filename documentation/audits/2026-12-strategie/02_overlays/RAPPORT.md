# 02 — Overlays de contrôle du risque dynamique (rapport)

> Statut : PRÉ-ENREGISTREMENT écrit le 2026-12-02 avant tout backtest de stratégie
> (seule la construction des séries de données a été vérifiée). Les résultats viennent ensuite.

## 1. Question et critères écrits d'avance

**Question.** Une règle mathématique de gestion dynamique de l'exposition actions permet-elle,
hors échantillon et nette de coûts, de conversion EUR/USD et d'impôt (PFU 30 % en CTO), de tenir
le drawdown sous −25 % en perdant moins de rendement qu'une allocation statique actions/sûr de
même volatilité réalisée ? Deux poches (précision utilisateur) : **poche long terme** (5-10 ans+,
cœur de l'étude) et **poche mariage** (fin 2028, ≈ 24 mois : CPPI/plancher vs monétaire).

**Règles et paramètres fixés avant test (valeurs de la littérature, aucune grille) :**

Poche long terme — actif risqué = marché actions US (CRSP VW, proxy VTI/SPY), vu en EUR non couvert.

| # | Règle | Paramètres figés | Actif de repli |
|---|---|---|---|
| R0 | Buy & hold (référence) | 100 % actions | — |
| V2 | Faber MM 10 mois | indice TR > MM10 mois à la fin du mois → 100 % actions, sinon 0 % | T-bills USD |
| V3 | MM 200 jours (signal ADR-022) | indice TR quotidien > MM200 en fin de mois | T-bills USD |
| V4 | Momentum absolu 12 mois (TSMOM) | rendement 12 m actions > rendement 12 m T-bills | T-bills USD |
| V5 | Volatility targeting | w = min(1 ; 12 % / vol réalisée du mois précédent, quotidienne annualisée) ; bande de non-transaction 5 pts | T-bills USD |
| V6-V9 | V2-V5 avec repli en **monétaire EUR** (conversion 0,5 % à chaque bascule) | idem | Monétaire EUR (taux 3 mois DE/€) |
| V10 | Dual momentum GEM (Antonacci) | si 12 m US > 12 m T-bills : le meilleur 12 m entre US et hors-US ; sinon obligations | Trésor US 10 ans |
| V11 | TIPP / contrôle du drawdown (Grossman-Zhou) | plancher = 80 % du plus haut historique du portefeuille, multiplicateur 3, plafond 100 %, bande 5 pts | Monétaire EUR |
| V12 | Régime ADR-022 | 70 % cœur + 30 % décile momentum haut ; si MM200 baissière → 100 % cœur | (reste 100 % actions) |

Références (non comptées comme tests) : B&H ; **allocation statique de même volatilité réalisée**
(actions + même actif de repli que la règle, rebalancement annuel en janvier, poids résolu ex post
pour égaliser la volatilité — c'est un étalon, pas une stratégie) ; pour V12 : 70/30 sans régime.

Poche mariage — 24 mois, somme unique, objectif en EUR :

| # | Règle | Paramètres figés |
|---|---|---|
| W1 | CPPI plancher 100 % du capital à 24 mois | plancher actualisé au taux 3 mois €, m = 4, risqué = actions US en EUR, sûr = monétaire EUR, révision mensuelle, bande 5 pts |
| W2 | CPPI plancher 90 % | idem |

Références : 100 % monétaire EUR ; statique 20/80 actions/monétaire ; 100 % actions ; statique de même vol.

**Nombre de tests : 11 règles long terme (V2-V12) + 2 règles mariage = 13.** Correction de Holm
sur les 11 p-values long terme (bootstrap par blocs de 12 mois de l'écart mensuel règle − statique
de même vol).

**Critères de succès (poche long terme) — une règle est « retenue » si TOUS sont vrais :**
- C1 : drawdown maximal (mensuel, EUR, net) > −25 % sur l'échantillon complet ;
- C2 : CAGR net après liquidation ≥ CAGR de la statique de même volatilité (et « supérieure »
  seulement si p de Holm < 0,05) ;
- C3 : CAGR ≥ statique de même vol dans au moins 4 des 6 sous-périodes (1972-79, 80-89, 90-99,
  2000-09, 2010-19, 2020-25) ;
- C4 : sur la période post-publication de la règle, écart vs statique de même vol ≥ −1 pt/an ;
- C5 : ≤ 4 transactions/an en moyenne (exécution manuelle sur eToro).
**Échec franc** : C1 ou C2 non tenus. Si aucune règle ne passe → la recommandation est la
statique. **V12 (ADR-022)** est réfutée comme contrôle de risque si son drawdown max reste
≤ −40 % (≈ celui du buy & hold).

**Critères poche mariage — un CPPI n'est utile que si :** (a) P(valeur finale nette < plancher)
≤ 2 % sur toutes les fenêtres de 24 mois ; (b) gain moyen vs monétaire EUR ≥ +1 pt/an net ;
(c) pire fenêtre ≥ plancher − 3 pts. Sinon : monétaire (ou obligations courtes tenues à échéance).

*(Sections 2 à 6 rédigées après exécution.)*
