# Audit complet SwingQuant — 2026-12-02

> 10 agents en parallèle, lecture seule (ops, quant, code récent, architecture, sécurité, données,
> frontend, tests/CI, portefeuille réel eToro, risque/exécution). Aucun fichier modifié, aucun ordre passé.
>
> Les audits précédents (2026-05-07, 2026-08-16, 2026-09-17, 2026-11-18, 2026-11-20 boost /
> recherche scoring / TITAN V15) ont été supprimés le 2026-12-02 pour ne garder que ce rapport.
> Ils restent consultables dans l'historique git (`git log --diff-filter=D -- documentation/audits docs backend/docs/titan`).

## 0. Recadrage du 2026-12-02 : eToro seul, argent réel

Décision de l'utilisateur après l'audit : **on met Alpaca de côté pour l'instant et on ne travaille
qu'avec eToro (argent réel)**. Conséquences sur ce rapport :

- Les constats liés au compte paper Alpaca (rebalance cœur-satellite, brackets, bear hedge, killswitch,
  market clock, tests qui touchent Alpaca) passent en **priorité basse / gel**, sauf ce qui peut
  encore déclencher un ordre automatique tant que les crons Alpaca tournent.
- Les priorités deviennent : **suivi fiable du portefeuille réel**, **garde-fous avant chaque ordre
  eToro**, **honnêteté de l'UI** (aucun score sans edge présenté comme un signal), **sauvegardes**.

## 1. Verdict global

Le socle technique est sain : 1502 tests verts, ruff/eslint propres, auth fail-closed et en temps
constant, API sur 127.0.0.1 derrière nginx HTTPS, aucun secret dans l'historique git, prix ajustés
corrects, OOM `_SNAP_CACHE` corrigé.

Le problème : **le système n'a pas suivi la décision du 2026-11-20 (ADR-022)**. Code, UI, alertes et
monitoring vivent encore comme si TITAN existait, tandis que le portefeuille réel est mal suivi et
sans garde-fou.

## 2. Portefeuille réel eToro (état au 2026-12-02)

| Bloc | Montant | Part |
|---|---|---|
| Copy-trading (4 traders) | 5 983 $ | 59,1 % du compte Trading |
| Actions directes (15 lignes dont 2 résidus) | 2 746 $ | 27,1 % |
| Cash Trading | 1 393 $ | 13,8 % |
| Compte Cash EUR (hors Trading) | ≈ 1 322 $ | — |
| **Total global** | **≈ 11 445 $** | cash total ≈ 24 % |

Copy : leandrool 1 811 $ (stop 5 %), FundManagerZech 1 735 $ (stop 5 %), robchamow 1 279 $ (stop 50 %),
petelu 1 158 $ (stop 10 %).

**Réconciliation** : quantités et PRU des 14 lignes déclarées concordent avec eToro. Écarts :
- KMAR.OL (0,288 u., prix d'ouverture 0, probable spin-off) et SAGE CVR : absents de SwingQuant.
- PSX : `target_amount` 230 $ vs 316 $ investis (+37 %, 4 achats DCA), aucune alerte.
- Enveloppe SwingQuant fixe à 2 000 $ : les poids affichés ne représentent pas le compte réel.
- `my_portfolio_executions.csv` n'existe pas : journal d'exécution jamais alimenté (clôture APH −12,43 $ non tracée).
- Thèses toutes revues le 18/11 ; `universe.json` ne contient plus de score TITAN par ticker.

**Par ligne** (poids sur 2 746 $ directs) :

| Ticker | Poids | P&L | Thèse | Point d'attention |
|---|---|---|---|---|
| INCY | 11,1 % | +22,5 % | intacte | TP 139 $, SL 72 $ |
| PSX | 11,0 % | −4,7 % | intacte | dérive +37 % vs cible |
| FMX | 10,6 % | +3,6 % | intacte | — |
| DRH | 9,3 % | +16,5 % | intacte | — |
| CF | 9,1 % | −0,1 % | intacte | — |
| BNP.PA | 8,7 % | −20,0 % | intacte, cours en cause | pas de SL |
| NEM | 8,3 % | +14,6 % | intacte | **TP 1 042,69 $ = typo** (≈104 $ probable, déjà dépassé), pas de SL |
| EQT | 8,0 % | −12,0 % | affaiblie | signal de sortie déclenché depuis 18/11, SL 47,12 $ |
| CNC | 7,7 % | −3,5 % | intacte | — |
| HRTG | 6,2 % | −4,7 % | intacte | — |
| 0992.HK (Lenovo) | 3,2 % | −36,4 % | forte pression | 2 trimestres manqués |
| MU | 2,6 % | −22,0 % | cours cassé | ligne minuscule |
| NUTX | 2,5 % | −14,0 % | fragilisée | à réexaminer |
| ERO | 1,4 % | −35,4 % | sous pression | corr. NEM 0,56 |

Concentration directe : énergie 19 %, matériaux 18 %, santé 21 %. Bêta direct 0,56, corrélation moyenne
0,085. Seules INCY, CF, EQT ont un SL.

**Structure** : le portefeuille réel ne suit pas l'ADR-022 (aucune ligne RSP, sélection fondée sur un
score réfuté, 59 % de copy-trading hors cadre). Arbitrage à faire par l'utilisateur.

**Décisions en attente (utilisateur)** : Lenovo, ERO, MU, BNP (≈ 438 $, −152 $ latents) ; TP NEM ;
SL/sortie EQT ; structure globale (copy / cash / direct / RSP).

## 3. Constats par priorité

### P0

| # | Domaine | Constat | Preuve | Correctif |
|---|---|---|---|---|
| 1 | Réel | Aucun garde-fou avant un ordre eToro (poids, secteur, corrélation, earnings, liquidité) | `etoro_sync.py` lecture seule ; `portfolio_risk.py` hebdo informatif | Fonction pré-trade unique appelée avant tout ordre (UI et Claude) : verdict bloquant/avertissement |
| 2 | Réel | Synchro eToro coupée depuis le 23/11 (clés API absentes), snapshot de 286 h | `logs/etoro_sync.log` | Renseigner `ETORO_API_KEY`/`ETORO_USER_KEY` ou ingestion via connecteur |
| 3 | Réel | Deux sources de vérité : `POSITIONS` codé en dur vs snapshot eToro | `my_portfolio_data.py:42`, `main.py:127,133` ; `CASH_RESERVE_PCT` défini 2× (l.121, 140) | Snapshot eToro = source unique des quantités/prix ; le fichier ne garde que cibles et thèses |
| 4 | Quant/UI | Prix cible « calibré IC 0.127 » sans edge : OOS IC +0.027, t ≈ 0.27 (n=3) ; le 0.127 vient de 5 rounds in-sample sur paires chevauchantes | commits `c483a6b`→`823f0ae` ; `state.json` `validated_oos=false` | Retirer « calibré/IC » de l'UI ou le badge |
| 5 | Quant | Look-ahead : l'export de calibration contient 2021-08→2026-04 avec fondamentaux/targets d'août 2026 (MU target 1501 $ en 2021). Relancer `run_walk_forward()` → poids contaminés écrits dans `state.json` | `data/calibration/universe_history_export.jsonl.gz` ; `price_target_snapshot.py:49-67` | Borne `LIVE_START` dans `price_target_calibration` et `wfo_calibration`, purge/embargo |
| 6 | UI | La modale ticker affiche BUY TITAN, sizing « % du budget TITAN », QuantRating vert ≥ 80, prix cible TITAN — y compris sur les positions réelles | `TickerAnalysisModal.jsx:125-148, 603, 669-676, 957-971` | Retirer ou replier sous bandeau « expérimental, aucun edge » |
| 7 | UI | Cockpit : propositions TITAN au même niveau que l'argent réel, KPI « vs panier TITAN », deux titres « À décider aujourd'hui » | `CockpitPage.jsx:37, 196, 331-338, 390-434` | Sortir Alpaca/TITAN du Cockpit |
| 8 | Données | Sauvegardes sur le même disque, 3 fichiers seulement, jamais restaurées. Non sauvegardés : thèses réelles, `.core_satellite_state.json`, `etoro/history.json`, `.universe_history` (118 Mo, irremplaçable) | `scripts/backup_journal.sh` ; `backups/` gitignoré | Périmètre élargi, `EXPORT DATABASE`, copie chiffrée hors VPS (restic/rclone), test de restauration hebdo |
| 9 | Tests | Les tests envoient de vrais messages Telegram et appellent Alpaca live | `test_tracker_evaluation.py::test_evaluate_long_sl_hit` → api.telegram.org ; `test_auto_proposer_gates.py::test_top_n_mode_max_holdings_exceeds_free_slots` → `get_account_equity()` (24,6 s) ; `config.py` charge le `.env` prod | Fixture autouse : `TELEGRAM_BOT_TOKEN=""`, faux broker ; `pytest-socket` |
| 10 | Process | Tout le code part sur `main` via auto-sync sans revue ni CI bloquante (96 commits depuis le 01/11, dont broker_gateway/auto_approve le 20/11) | `scripts/git_auto_sync.sh` | Pre-commit local (ruff + tests rapides) qui bloque l'auto-commit des `.py` en échec |
| 11 | Déploiement | L'API tourne **sans** `--reload` (doc dit l'inverse) : API = version du dernier restart, crons = HEAD | `/etc/systemd/system/swing-api.service` vs `06-operations.md:37` | Restart contrôlé après pre-commit vert, SHA déployé dans `/api/status`, corriger la doc |
| 12 | Paper (gelé) | Bear hedge actif (`BEAR_HEDGE_ENABLED=True`) lancé chaque jour : achèterait SH 10 % en régime baissier | `config.py:139`, `run_titan.sh:316`, `bear_hedge.py:301` | Passer à False |
| 13 | Paper (gelé) | `STRATEGY_MODE` par défaut = `basket` (TITAN invalidé) si `.env` perdu | `config.py:185`, `auto_approve.py:66`, `auto_proposer.py:92`, `basket_*` | Défaut `core_satellite` ou refus de démarrer |
| 14 | Paper (gelé) | Rebalance décembre 14/22 : 8 achats refusés (spread 1,8–10 % > 0,5 %), 3 tentatives en 1 h puis `done_month` ; ventes INCY/FOX/FOXA/EOG refusées (qty bloquée par brackets, 40310000) | `logs/auto_approve.log:1948-1986`, `.core_satellite_state.json`, `core_satellite.py:383` | Annuler les brackets avant vente, tentatives étalées sur plusieurs jours, limite au mid |

### P1

| # | Domaine | Constat | Preuve / correctif |
|---|---|---|---|
| 1 | Sécurité | Token API complet dans le bundle JS (`VITE_API_TOKEN`), protégé seulement par un basic-auth partagé, pas de fail2ban `nginx-http-auth`, `/api/` en `auth_basic off` | `frontend/dist/assets/client-*.js` → retirer du build, rotation du token, jail + `limit_req` |
| 2 | Sécurité | Auto-sync peut pousser des secrets : dossiers non suivis non scannés (`?? dir/`), motifs incomplets (Anthropic, Telegram, Alpaca, FMP, Finnhub) | `git_auto_sync.sh` → `--porcelain -z --untracked-files=all`, gitleaks |
| 3 | Sécurité | Pull sans vérification CI (`~/.git-credentials` vide, branche `error|*` fail-open) : quiconque pousse sur `main` exécute du code sur le VPS | Pull fail-closed, protection de branche GitHub. Vérifier si le repo est public (il contient `my_portfolio_data.py`) |
| 4 | Exécution | Approbations manuelles (UI `proposals.py:281,676`, Telegram `/approve`) contournent le killswitch | `is_trading_allowed()` dans `submit_order` |
| 5 | Exécution | Market clock fail-open : si `get_clock()` lève, l'ordre passe (docstring dit fail-closed) | `broker_gateway.py:552-553` |
| 6 | Monitoring | Sentinel : CRIT `proposals_flow` = faux positif depuis ADR-022 ; 404 runs → 13 OK, 293 WARN, 98 CRIT | `sentinel.py:137-160` → N/A en core_satellite ; `etoro_snapshot` en INFO sans clés |
| 7 | Monitoring | Aucun dead-man : si cron/VPS/sentinel meurent, rien ne prévient | `HEALTHCHECKS_PING_URL` absent → healthchecks.io |
| 8 | Git/disque | `universe_history_export.jsonl.gz` (16,6 Mo) recommité chaque jour → `.git` 1,6 Go, ≈ +6 Go/an | `.gitignore` + `git rm --cached` + `git gc` |
| 9 | Données | Écritures non atomiques : `equity_state.json` réécrit toutes les 2 min (référence du drawdown) | `killswitch.py:401-403`, `macro_engine.py:76`, `evaluation.py:100-222`, `telegram_inbox.py:44`, `sentinel.py:409` → helper `atomic_write_json` |
| 10 | Données | `market.duckdb` n'existe pas → alertes de prix ne se déclenchent jamais | `market_db.py:205`, `monitor_alerts.py:213-224`, `price_alerts.py:126-139` |
| 11 | Données | Survivorship/PIT non garantis avant 2026-04-22 ; filtre PIT désactivé en silence | `universe_history_bootstrap.py:22-30`, `backtest.py:847-851`, `delisted.py:220-222` |
| 12 | Données | Circuit breaker yfinance contourné : 31 appels directs dans 20 fichiers, erreurs batch avalées | `yfinance_provider.py:713-716` |
| 13 | Données | FX : `entry_price` reconverti au taux du jour → P&L de change ignoré ; table FX dupliquée 3× | `my_portfolio_data.py:18-24`, `routers/my_portfolio.py:152`, `portfolio_risk.py:97`, `my_portfolio_executions.py:57` |
| 14 | Code | Journal d'exécution : mise à jour perdue entre deux POST (lock relâché entre lecture et écriture) | `my_portfolio_executions.py:log_execution` |
| 15 | Code | Ordre de rééquilibrage My Portfolio ignore `shares_per_adr` (latent) | `routers/my_portfolio.py:_rebalance_order` vs `_safe_price` l.201 |
| 16 | Code | Gate « marché fermé » sauté si le broker n'a pas `market_status` | `basket_rebalance.py` (`getattr`) |
| 17 | UI | Pas de réponse à « que faire aujourd'hui sur mon vrai portefeuille » : pas de perf dans le temps (`etoro/history.json` = 1 entrée), pas de comparaison RSP/SPY, pas de risque copy-trading, pas de calendrier earnings sur les 14 lignes | Page « Aujourd'hui » (§5) |
| 18 | UI | Erreurs silencieuses Cockpit (seuls RealMoney/CoreSatellite gèrent `isError`) ; tables coupées sur mobile (`overflow:hidden`) | `CockpitPage.jsx:298-307, 340`, `cockpit.css:81,102` |
| 19 | Quant | Critères d'arrêt ADR-022 non calculés ; shadow ≠ compte (pas de régime, rebalance 28 j, pas de dividendes) | `sentinel.py:246`, `shadow_portfolios.py:168, 244-257` |
| 20 | Signaux | Couches sans edge qui émettent encore vers le réel (Telegram/UI/digest) : `lt_exit_policy`, `thesis_stop`, `fundamentals_levels`, `support_score`, `buy_signal` (`daily_digest.py:89`), alertes TITAN, prix cible | Couper ou marquer « non validé » |
| 21 | Tests | `conftest.py` force `STRATEGY_MODE=basket` ; `portfolio_stop` (gel) non testé et avale l'erreur Telegram | Couverture : tracker/cycle 35,6 %, portfolio_stop 38,1 %, broker_gateway 57,8 % |
| 22 | Docs | `02-strategie.md` décrit encore le basket equal_7 ; README/CHANGELOG figés depuis le 17/09 | Réécrire |
| 23 | Architecture | Code mort depuis le retrait de TITAN : ≈ 11 k LOC backend, ≈ 5 k tests, ≈ 2 k frontend (chaîne propositions, couches de sortie du tracker, price_target*, wfo_*, bootstraps, titan_alerts) | Plan d'archivage §4 |
| 24 | Architecture | ≈ 30 JSON d'état, 58 modules en `json.load/dump`, 20 seulement avec FileLock ; journal en double CSV + DuckDB | Consolider dans un seul DuckDB d'état |

### P2

- Logrotate vise `backend/logs/` alors que plusieurs scripts écrivent dans `logs/` (`git_auto_pull.log` 11,7 Mo) ; `api.log`, `sentinel.log`, `telegram_inbox.log`, `thesis_review_bridge.log`, `etoro_sync.log` non rotés.
- Service `streamlit-ipv6-proxy` en boucle de redémarrage (353 512) → journal système 301 Mo : à désactiver.
- 14 logs d'avril obsolètes ; `sec_cache` sans purge (29 Mo) ; orphelins `macro_calendar.json`, `watchlist.duckdb`, `.jobs/`.
- `is_paper` = sous-chaîne `"paper"` dans l'URL (`broker_gateway.py:464`).
- Pas de rate limiting ; `/api/data_health` public ; `detail=f"API eToro: {e}"` (`routers/etoro.py:47`) renvoie l'exception.
- Triage IA du sentinel peut lire `.env` puis envoyer 30 lignes sur Telegram (`sentinel_triage.sh:62-80`).
- TLS : ports 8441-8444 en auto-signé, pas de HSTS, vhost avec certificat d'un autre domaine.
- `check:types` frontend cassé (178 lignes de diff, `continue-on-error`) ; ~20 hooks morts dans `useApi.js` ; marque « V5 · TITAN ».
- `deploy/swing-api.service` sans `EnvironmentFile`/`MemoryMax` (non reproductible) ; `docker-compose.yml` en double ; pas de procédure de rollback.
- `rebalance_log.jsonl` : `ok:false` écrit avant le calcul (`broker_gateway.py:~1364/1375`).
- `momentum_12_1` indexé par position et non par date (`core_satellite.py:84`).
- Config : 53 constantes `config.py`, 44 variables d'env lues dont 16 présentes ; flags orphelins (`BASKET_*`, `TITAN_WEIGHT_PROFILE`, `VETO_COOLDOWN_DAYS`…).

## 4. Plan d'action (recadré eToro)

**Phase 0 — sécuriser (1 jour)**
1. Décider du sort des crons Alpaca (tracker, alpaca-sync, auto-approve/core_satellite, bear hedge) : gel propre ou maintien en paper.
2. Tests isolés de Telegram et des brokers.
3. Export 16 Mo hors git + `git gc`.
4. Sentinel adapté (plus de faux CRIT, check eToro pertinent, dead-man).
5. Token API hors bundle + rotation.

**Phase 1 — ordres eToro sûrs**
- Garde-fou pré-trade unique (poids ligne/secteur, corrélation, earnings < 5 j, liquidité, cash restant, règles d'achat) appelé avant chaque `prepare-trade`.
- Journal d'exécution alimenté automatiquement à chaque ordre et depuis l'historique eToro.
- Confirmation explicite de l'utilisateur pour chaque ordre réel.

**Phase 2 — suivi fiable**
- Snapshot eToro source unique (clés API ou ingestion connecteur), historisé chaque jour.
- Page « Aujourd'hui » : valeur, P&L, cash, actions à décider (thèses déclenchées, dérives, earnings, stops aberrants, copy), perf vs RSP/SPY, concentration copy incluse.
- Sauvegardes hors VPS + test de restauration.

**Phase 3 — honnêteté**
- Retirer ou étiqueter tout ce qui vient de TITAN / prix cible / buy_signal / lt_exit dans l'UI et Telegram.
- Bloquer toute calibration sur données rétro-remplies.

**Phase 4 — nettoyage**
- Archiver la chaîne propositions, les couches mortes du tracker et Alpaca si gelé (ADR-023).
- Pre-commit dans l'auto-sync ; docs (`02-strategie`, README, CHANGELOG) à jour.
