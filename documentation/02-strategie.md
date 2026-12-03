# 02 · Stratégie : ETF monde + coussin (ADR-024)

> Remplace la stratégie « cœur-satellite » ADR-022/023 (RSP + momentum), abandonnée
> le 2026-12-03 avant exécution : sur un compte eToro européen, RSP et tous les ETF
> américains sont des **CFD**, et un satellite de 30 titres coûte plus en frais que
> sa prime espérée. Recherche complète : [audits/2026-12-strategie/](audits/2026-12-strategie/)
> (6 rapports). Décision : [11-decisions.md](11-decisions.md) ADR-024.
> L'ancienne version de ce fichier reste dans l'historique git.

## En une phrase

**80 % dans un seul ETF actions monde (VWCE) + 20 % de coussin en cash**, sans
timing, sans stop, sans sélection d'actions ; les apports mensuels constituent
la réserve du mariage.

## Où elle s'applique

| Compte | Depuis | Exécution |
|---|---|---|
| **eToro réel** — part gérée par l'utilisateur (actions directes + cash). Le copy-trading n'est pas concerné. | 2026-12-03 (ADR-024) | manuelle assistée : Claude prépare via le connecteur eToro, « go » explicite de l'utilisateur pour chaque ordre |
| Paper Alpaca | gelé depuis le 2026-12-02 | reste sur ADR-022 (code conservé, crons commentés) |

## Profil qui a fixé ces choix

- Compte-titres ordinaire, résident fiscal France → **PFU 31,4 %** (2026) à chaque vente en plus-value.
- ≈ 4 100 $ + ≈ 1 220 € au départ, **140 €/mois** d'apports.
- Mariage dans ≈ 2 ans (fin 2028), montant inconnu, peut-être nul.
- Baisse acceptée : −25 % maximum sur l'argent du mariage ; **−40 à −50 %** sur le reste (option « B »).
- LEP et Livret A écartés par l'utilisateur : tout reste sur eToro.

## Règles

| Poche | Support | Rôle |
|---|---|---|
| **Actions ≈ 80 %** | **VWCE.DE** (instrumentId 15672, ISIN IE00BK5BQT80) — Vanguard FTSE All-World, UCITS, capitalisant, coté en EUR sur Xetra, frais ≈ 0,2 %/an | rendement du marché mondial |
| **Coussin ≈ 20 %** | **cash USD rémunéré 3 %** sur le compte Trading (amendement du 2026-12-03) | amortir les krachs (le dollar tend à monter face à l'euro dans les crises), sans frais d'achat ni de vente |
| **Réserve mariage** | **XEON.DE** (instrumentId 10559) — monétaire EUR, achetée en euros avec les apports de 140 €/mois jusqu'à fin 2028 | argent qui ne doit pas baisser, en euros |

1. **Aucune vente pour rééquilibrer** : on oriente les apports vers la poche
   en retard (une vente en plus-value déclenche le PFU).
2. **Aucun stop, aucun take-profit, aucune règle de timing** (moyennes
   mobiles, momentum, régime…), **aucun satellite ni tilt factoriel**.
3. Ordres en euros payés depuis le solde EUR quand c'est possible : aucune
   conversion. Achat d'un ETF en EUR depuis le solde USD : ≈ 0,15 % de frais.
4. Ordres toujours passés par `instrumentId` vérifié : certains symboles sont
   ambigus sur eToro (`WELL` = crypto Moonwell, pas Welltower).
5. **Revue en décembre 2027** (besoin réel pour le mariage) ; après le mariage,
   les apports repartent vers 80/20.

## Pourquoi celle-ci (verdicts du validateur statistique)

| Conclusion | Verdict |
|---|---|
| Aucune règle de timing ne bat une allocation fixe de même risque après impôt (11 règles testées sur 1972-2025, correction de Holm) | ROBUSTE |
| Satellite de 30 titres : frais de 1,6 à 16,6 %/an à cette taille | ROBUSTE |
| Aucun tilt factoriel réalisable n'a de prime démontrée après publication | ROBUSTE |
| ETF US = CFD sur ce compte → ADR-022/023 inapplicables | ROBUSTE |
| 0 % d'actions pour l'argent du mariage | ROBUSTE |
| Monde (VWCE) plutôt que S&P 500 seul | PLAUSIBLE (a priori de diversification) |
| **80 %** d'actions | **choix de l'utilisateur**, jugé FRAGILE : historique EUR 1990-2026 ≈ 7,6 %/an brut, pire baisse −43 à −46 % (fin de mois), ≈ 1 chance sur 2 de voir −25 % sur 10 ans |

## Ce que la stratégie ne fait pas

- Elle ne cherche pas à battre le marché : elle le suit, à bas coût.
- Elle ne protège pas contre une baisse de −40 à −50 % de la poche actions :
  **le seul « stop » est de ne pas vendre** pendant la baisse.
- Elle ne réagit pas aux nouvelles, aux résultats ni aux scores TITAN : ces
  signaux restent affichés dans certaines pages mais **ne pilotent aucune
  décision**.
- Elle ne gère pas le copy-trading (≈ 59 % du compte au 2026-12-02), qui reste
  une décision séparée de l'utilisateur et n'est pas couvert par les chiffres
  de risque ci-dessus.

## Fiscalité (rappel)

- ETF capitalisants : pas d'impôt tant qu'on ne vend pas.
- Chaque année : formulaires **3916** (un par compte à l'étranger : eToro Chypre
  et compte EUR Malte), **2074** (plus/moins-values), **2047** (revenus étrangers).
- eToro ne fournit pas de récapitulatif fiscal : conserver les relevés.
