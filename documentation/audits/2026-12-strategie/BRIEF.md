# Recherche stratégie long terme — cahier des charges commun (2026-12-02)

Mission : définir la stratégie d'investissement de la part **actions directes + cash** du
compte eToro réel de l'utilisateur. Le copy-trading (~59 % du compte) est HORS périmètre.
ADR-022 (70 % RSP + 30 % momentum 12-1) et ADR-023 sont **remis en cause** : tout est sur
la table, y compris « ADR-022 était bon » ou « un seul ETF suffit ». Ordres ADR-023 suspendus.

## Profil de l'investisseur (réponses de l'utilisateur)
- Capital concerné : ≈ 4 100 $ (actions directes + cash Trading), + **140 € / mois** d'apports.
- **Objectif : financer un mariage dans « quelques années »** (date exacte inconnue :
  tester 2, 3, 4 et 5 ans). L'argent sert à une dépense datée, en EUROS.
- **PRÉCISION (2026-12-02, plus tard)** : mariage dans **≈ 2 ans (fin 2028)** ; l'utilisateur
  n'utilisera **PAS tout le capital** pour le mariage. Conséquence : raisonner en
  **deux poches** — une poche « mariage » à horizon 2 ans (montant inconnu : tester 25 %,
  50 % et 75 % du capital projeté à 2 ans) et une poche « long terme » pour le reste
  (horizon 5-10 ans et plus). Le cas de base est 2 ans ; les horizons 3-5 ans restent en
  analyse de sensibilité.
- **2026-12-03** : l'utilisateur écarte le LEP et le Livret A → tout reste sur eToro
  (poche mariage = monétaire EUR XEON). PFU 2026 = 31,4 %.
- **2026-12-03, choix « B »** : la limite −25 % ne s'applique qu'à la poche mariage ; la poche
  long terme accepte −40 à −50 % pour viser le rendement du marché.
- Objectif de rendement : « faire fructifier, globalement comme le marché ».
- **Drawdown maximal supportable : −25 %** (au-delà, risque de vente panique).
- Fiscalité : résident fiscal France, **compte-titres ordinaire** (pas de PEA, pas
  d'assurance-vie) → PFU 30 % sur plus-values réalisées et dividendes ; chaque vente
  gagnante déclenche l'impôt ; dividendes US retenus à la source 15 % (W-8BEN).
- Courtier : eToro (UE). Devise de vie : EUR ; beaucoup d'actifs eToro en USD (frais de
  conversion, risque de change).
- Temps disponible : beaucoup. Système : « on peut simplifier, mais avec des
  mathématiques complexes et vérifiées ».

## Leçons déjà acquises (ne pas refaire, ne pas contredire sans preuve)
- Aucun score de sélection d'actions TITAN/V15/composite n'a d'edge démontré ; le biais
  de survivance mesuré est de +5,5 à +6,6 pts/an sur l'univers S&P 500 actuel.
- Momentum 12-1 : seul candidat plausible, 0-2 %/an espérés au mieux, non significatif.
- 54 tests PIT → seuil de Bonferroni t ≈ 3,3, jamais atteint.
- Anciens scripts de recherche : `git show 3dab5e6^:documentation/audits/2026-11-20-recherche/<chemin>`
  (ex. `README.md`, `live_2026/lib.py`) ; synthèse : `git show 3dab5e6^:documentation/audits/2026-11-20-recherche-scoring.md`.
- Docs projet : `documentation/02-strategie.md`, `05-risque.md`, `11-decisions.md`.

## Règles méthodologiques (obligatoires)
1. **Pas de choix de paramètres in-sample.** Fixer la règle AVANT de regarder le résultat,
   ou walk-forward / validation hors échantillon. Consigner CHAQUE variante testée
   (nombre de tests → correction multiple).
2. Critères de succès / d'échec écrits AVANT le backtest, en tête du rapport.
3. Toujours net de coûts : spread + frais eToro + conversion EUR/USD + **impôt PFU 30 %
   sur les ventes en plus-value** (un rebalancement fréquent coûte en impôt en CTO).
4. Rendements en EUR du point de vue de l'investisseur (ou justifier l'usage de l'USD).
5. Historique le plus long possible (incluant 2000-2002, 2008, 2020, 2022). Indices /
   séries longues acceptées (Shiller, Fama-French, FRED, ETF depuis leur création).
6. Résultats exprimés en distributions, pas en moyennes : probabilité de perte à
   l'horizon, distribution du drawdown, CVaR 5 %, pire fenêtre.
7. « Complexe » ne veut pas dire « meilleur » : une méthode n'est retenue que si elle bat
   une référence simple hors échantillon. Dire clairement quand rien ne bat le simple.

## Contraintes techniques (VPS partagé avec l'API de prod — 3 Go de RAM)
- Python : `/home/swing/swingquant/backend/venv/bin/python` (pandas, numpy, yfinance…).
  Lancer avec `nice -n 19` et `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` ; garder chaque
  processus < 400 Mo ; jamais plusieurs gros calculs en parallèle dans un même agent.
- Données brutes téléchargées : cache PARTAGÉ dans
  `/tmp/claude-1000/-home-swing-swingquant/7397b649-1ba8-5911-8b5b-4f9cf89361d8/scratchpad/strategie_data/`
  (regarder s'il existe déjà avant de retélécharger ; nommer les fichiers clairement).
- Scripts + rapport : `documentation/audits/2026-12-strategie/<ton_dossier>/`
  (scripts courts, reproductibles, chemins de données en tête). Pas de gros fichiers
  de données dans le repo (git auto-sync commit chaque minute).
- INTERDIT : modifier `backend/modules`, `backend/data`, `.env`, crontab, services
  systemd ; lancer `pytest` (des tests touchent Telegram/Alpaca) ; envoyer un message
  Telegram ; tout outil eToro d'écriture (`place-*`, `prepare-*`, `execute-write`) ;
  Alpaca. Lecture eToro autorisée seulement pour l'agent « implémentation ».
- Pas de données personnelles de l'utilisateur dans des requêtes web.

## Format du rapport (`RAPPORT.md` dans ton dossier, en français)
1. Question traitée et critères écrits d'avance. 2. Données et méthode (+ liste des
variantes testées). 3. Résultats (tableaux). 4. Ce qui est robuste / fragile / réfuté.
5. Recommandation pour CE profil (horizon court, −25 %, CTO, 140 €/mois), avec le niveau
de confiance. 6. Limites.
