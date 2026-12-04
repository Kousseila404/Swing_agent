# BRIEF — Copy-trading : faut-il le garder, et faut-il changer ADR-024 ? (2026-12-04)

## Question de l'utilisateur
« Analyse en profondeur l'histoire des copytraders et si on doit du coup changer la strat. »

## Contexte (lire aussi)
- Stratégie en vigueur : `documentation/11-decisions.md` ADR-024 et `documentation/02-strategie.md`
  (80 % VWCE.DE + ≈ 20 % cash USD rémunéré 3 % ; 140 €/mois en XEON.DE jusqu'à fin 2028 ;
  pas de timing, de stop, de stock-picking). Recherche précédente : `documentation/audits/2026-12-strategie/`
  (BRIEF + 6 rapports ; conclusions : aucun timing ni tilt factoriel n'a d'edge démontré ; part
  d'actions = seul levier qui compte).
- **Le copy-trading a été exclu du périmètre d'ADR-024**. Il représente ≈ 59 % du compte Trading.
- Profil : mariage dans ≈ 2 ans (fin 2028), montant inconnu, peut-être nul ; DD max −25 % sur
  l'argent du mariage, −40/−50 % accepté sur la poche long terme ; objectif « faire comme le
  marché » ; dépense en EUR ; 140 €/mois d'apport.
- **IMPÔT : l'utilisateur demande de l'ignorer complètement (considérer qu'il n'en paie pas).**

## Données
`documentation/audits/2026-12-copytrading/data/` :
- `account_and_traders_2026-12-04.json` — compte (≈ 10 005 $ dont ≈ 5 885 $ en 4 copies),
  métriques par copie (invested, value, openPnl, closedPnl, copy stop-loss) et profils publics
  des 4 traders (leandrool, FundManagerZech, robchamow, petelu) sur LastTwoYears / LastYear /
  CurrYear. **Lire les deux notes `_note_*`** (incohérences connues à élucider).
- `mirror_positions_2026-12-04.json` — 1 018 positions ouvertes des 4 copies (symbol, units, invested, pnl).

Les agents qui ont les outils eToro en LECTURE (get-trader-profile-summary,
get-my-trading-history, get-my-portfolio-summary, get-instruments-overview, execute-read)
peuvent compléter (autres périodes : OneMonthAgo, ThreeMonthsAgo, SixMonthsAgo, OneYearAgo ;
historique des trades clos ; routes publiques de stats/gain mensuel via get-all-routes +
execute-read). Les profils sont des données publiques ; ne pas envoyer de donnée personnelle
de l'utilisateur à un service externe.

## Interdits absolus
- **Aucun ordre** : jamais prepare-trade, place-trade, prepare-close, place-close, execute-write,
  ni arrêt/modification d'une copie.
- Ne pas toucher `backend/data/`, `.env`, crontab, systemd ; pas de pytest global ; pas de Telegram.
- Écrire uniquement dans votre dossier `documentation/audits/2026-12-copytrading/0X_.../`.

## Méthode exigée
- Distinguer **chance et compétence** : taille d'échantillon, biais du survivant (on a choisi ces
  traders APRÈS leurs bons résultats), persistance, comparaison à un indice de **même risque**
  (beta, secteur, devise) sur les **mêmes périodes**.
- Toujours en USD **et** en EUR quand c'est pertinent ; nets de frais (spread, conversion, petites positions).
- Chaque affirmation : chiffre + source (fichier, appel, référence). Dire explicitement ce qui
  n'est PAS démontré. Verdicts : ROBUSTE / PLAUSIBLE / FRAGILE / RÉFUTÉ.
- Rapport en français, `RAPPORT.md`, avec un résumé exécutif de 10 lignes max en tête.
