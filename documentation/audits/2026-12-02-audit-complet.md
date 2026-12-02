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

## 5. Annexes détaillées (pour reprise par une autre session)

### 5.1 Ce qui est sain (ne pas casser)
- 1502 tests verts (143–190 s), couverture `modules/` 64,9 % (seuil 60 %), ruff OK, mypy OK (avec cible), eslint OK, vitest 58/58.
- Auth : toutes les routes mutantes ont `require_auth` ; `_ReadAuthMiddleware` sur tous les GET `/api/*` sauf `/api/market_status`, `/api/data_health` (`api.py:232-262`) ; `hmac.compare_digest` (`api_core.py:105,118,148`) ; 503 si `API_TOKEN` absent.
- uvicorn sur 127.0.0.1:8000 derrière nginx HTTPS ; CORS liste explicite (`api.py:165-185`) ; `.env` en 600, gitignoré ; aucun secret réel dans `git log -p`.
- `etoro_sync.py` : uniquement des GET ; aucun chemin d'ordre eToro dans le code ; le triage IA n'a pas les outils eToro.
- Pas d'injection SQL/shell trouvée ; tickers validés `isalnum` pour les chemins de cache.
- Idempotence : `client_order_id` déterministe par jour (`broker_gateway.py:85-92`) ; `_record_unjournaled_order` durable.
- `price_panel` : prix ajustés (`auto_adjust=True`), RSP 507 points sans trou > 6 j ; FX live fail-closed (`routers/my_portfolio.py:195-198`) ; HKD converti en `1/rate`, `rate<=0` rejeté.
- OOM corrigé : `backtest.py:670-707` une entrée, ≤ 120 snapshots (≈ 530 Mo max < MemoryMax 2 Gio).
- Fournisseurs : yfinance quasi exclusif (507/508), FMP désactivé, Polygon unitaire, Finnhub 508/508 ; 0 erreur 429 récente.

### 5.2 Risque & exécution (détails)
| Limite | Paper Alpaca | Réel eToro |
|---|---|---|
| Position | `MAX_POSITION_PCT=0.18` (`risk.py:25,93`) | aucune |
| Secteur | `SAT_MAX_PER_SECTOR=4` noms (`core_satellite.py:45`), pas en $ | aucune |
| Corrélation | seuil 0,55 avant proposition (`auto_proposer.py:905-949`), fail-open si erreur ou < 4 titres | aucune |
| Drawdown | circuit breaker −8/−12/−16 % (`config.py:165-169`), `portfolio_stop` −15 %/60 j gèle les entrées (06h, données veille), killswitch 6 %/jour | aucune |
| Levier | aucune | aucune |

- Stops paper : catastrophe −35 % (`CATASTROPHE_SL=0.65`, `core_satellite.py:52`), TP bracket 3× inoffensif. TS config actuelle 15 % activation / 30 % lock (`config.py:113-117`).
- Journal paper : 15 WIN +5,3 % moy. vs 7 LOSS −16,7 % (sans frais). Clôtures : 10 CORE_SATELLITE_REBAL, 6 TRAILING_STOP, 3 SL_HIT, 2 ROTATION, 1 TIMEOUT.
- Coûts : limite ask×1,003, gate spread 0,5 % (`config.py:199-201`), `MIN_TRADE_USD=250`, `REBALANCE_MIN_TRADE_USD=300`. Pas de contrôle ordre/ADTV.
- `proposals.json` : 100 entrées (83 expirées, 17 exécutées), aucune en attente, dernière OXY 20/11 ; toutes `expires_at=9999-12-31`.
- Ré-armement des stops : identifiants non idempotents `{ticker}-STOP` (`broker_gateway.py:1007-1014`).
- Le « générateur d'ordres de rééquilibrage My Portfolio » est `routers/my_portfolio.py:_rebalance_order`.

### 5.3 Quant (détails)
- Prix cible : IC live PIT 3 paires 60 j non chevauchantes (2026-04-22→10-19) : −0,036 / +0,220 / −0,105 ; consensus −0,004. Gate `price_target_calibration.py:59-61` : test 15 j pour horizon 60 j, sans purge/embargo ; `min_folds=3` atteint par 4 folds non indépendants. Survivorship l.156-163, prix seul l.177, grille 11 configs l.325. Usage : badge et propositions (`auto_proposer.py:1016,1062-1066`).
- WFO : runs oct./nov. (IC 0,04) contaminés par le rétro-remplissage ; déc. (33 snapshots) IC −0,087. `scoring_lab.py:37` filtre bien `LIVE_START`.
- Momentum 12-1 : formule correcte t−273→t−21 (`core_satellite.py:83`) ; régime juste (SPY < MM200 le 23/11, > le 01/12). Shadow `cs_momentum_12_1` +10,3 % vs RSP +5,4 % sur 12 j : non interprétable.
- Critères d'arrêt ADR-022 à calculer : drawdown relatif vs RSP, excès cumulé 12/24 mois, rotation, coûts annualisés, écart de poids compte vs shadow (> 10 % → gel).
- `backtest.py:239` `slippage_bps=0` par défaut ; benchmark SPY dividendes inclus (`:471`) vs stratégie prix seul.
- Univers = `universe.json` (508), pas le S&P 500 PIT. `delisted` ne démarre que le 2026-04-22.

### 5.4 Données & stockage (chiffres)
- Disque 23/38 Go (64 %). `backend/data` 195 Mo (7 752 JSON, 587 gz, 2 DuckDB) ; `.universe_history` 118 Mo (469 snapshots, +250 Ko/j) ; `sec_cache` 29 Mo ; `.universe_backups_quantamental` 19 Mo ; `.git` 1,6 Go (5 332 objets en vrac).
- Sauts > 40 % à vérifier vs splits : MRNA +177 % (2026-08-19), CNC −40 %, FISV −44 %.
- `price_panel.py:61-72` fusion sans reset de base d'ajustement ; prix d'ordre sans contrôle de fraîcheur (`core_satellite.py:258`).
- SEC EDGAR : 6 tickers `cik_unknown`.

### 5.5 Tests & CI (chiffres)
- Couverture critique : `tracker/cycle.py` 35,6 %, `portfolio_stop.py` 38,1 % (l.34-61 jamais testées), `basket_rotation` 49 %, `broker_gateway` 57,8 % (sweep l.1166-1252, 1673-1750), `sentinel` 59,8 %, `killswitch` 67,6 % (l.332-382), `core_satellite` 71,9 % (`build_plan` l.233-262), `etoro_sync` 81 % ; `alpaca_*.py` exclus.
- `test_my_portfolio_executions*.py` n'isolent pas `CSV_PATH`.
- `gh` non installé ; `ERR fetch failed` (access rights) 25/11 et 01/12 dans `logs/git_auto_pull.log`.
- Doc `10-tests-qualite.md` annonce 1 428 tests / 70 s (obsolète).

### 5.6 Frontend (détails)
- Pages (`App.jsx:36-44`, `nav.js:11-41`) : Cockpit, Propositions (1 450 LOC, vide), Portfolio & Journal (Alpaca), Univers (2 019 LOC, 70 mentions TITAN), Scoring Lab, Mon Portefeuille (« 10 positions » vs 14), Préférences.
- Bundle : index 223 kB (71 gzip), recharts 322 kB chargé au 1er écran du Cockpit, modale 70 kB, CSS 77 kB.
- Spec OpenAPI committé : 72 routes vs 76 réelles (manquent `/api/core_satellite`, `/api/etoro/overview|snapshot|sync`).
- A11y : 9 `<div onClick>` non focusables ; `TradingViewWidget.jsx` injecte un script tiers.
- **Refonte cible (4 pages)** : 1) *Aujourd'hui* — valeur eToro, P&L jour/total, cash, fraîcheur + bouton synchro, liste unique « actions à décider » (thèses déclenchées, dérives, earnings < 7 j, stops copy, écarts de réconciliation), « rien à faire » explicite ; 2) *Mon Portefeuille* — 14 lignes + traders copiés, poids réel/cible/dérive/P&L/thèse/secteur, concentration, journal d'exécution, sans score ; 3) *Performance* — courbe eToro (historiser `etoro/history` chaque jour) vs RSP/SPY + drawdown ; 4) *Système & Réglages*. Option : Labo hors navigation avec bandeau « expérimental ».

### 5.7 Architecture (inventaire)
- Backend : 36 k LOC `modules/` (85 fichiers + 4 packages), 6,1 k `routers/` (26 routers, 82 endpoints), 22,6 k tests (106 fichiers). Frontend 18,4 k LOC (`api/types.ts` 4 764 lignes, non importé).
- Gros fichiers : `broker_gateway.py` 1 787 (AlpacaBroker l.427-1758, PaperBroker l.241 inutilisé), `sector_metrics/_scoring.py` 1 619, `auto_proposer.py` 1 172, `backtest.py` 1 112, `routers/proposals.py` 1 046, `tracker/evaluation.py` 1 040.
- Orphelins/morts : `auto_approve` après l.232-241 ; `auto_proposer`, `buy_signal` 448, `support_score` 299, `signal_qualification` 349, `basket_rotation` 229, `basket_rebalance` 179, `portfolio/` 2 065 ; `lt_exit_policy` 599, `fundamentals_levels` 294, `thesis_stop` 285, `data_confidence` 316 (tracker exclut CORE_SATELLITE, `evaluation.py:358`) ; `titan_alerts` 218, `price_alerts` 365 ; `price_target*` 951 ; `wfo_*` 879 ; `universe_history_bootstrap` 358, `simfin_bootstrap` 351, `backfill_entry_scores` 261 ; endpoints `/api/etoro/snapshot`, `/api/portfolio/recommendations`, `/api/proposals/veto-history` non appelés.
- Dépendance à préserver : `core_satellite.py:287` importe `basket_rotation._tag_close_reason`.
- `sector_metrics` (2 617 LOC) importé par 35 fichiers dont 10 routers ; `universe.json` lu en direct par 12 modules.

### 5.8 Sécurité (détails non listés en §3)
- `swing.htpasswd` un seul compte ; fail2ban : botsearch, bad-request, recidive seulement.
- `universe.py:333` `--force` accepte toute chaîne (valider `^[A-Z0-9.\-]{1,12}$`).
- ufw non vérifié (sudo) ; visibilité du repo GitHub non vérifiée.

## 6. État de la session et décisions en attente (reprise)

- **Fait le 2026-12-02** : audit (lecture seule) ; ce rapport ; suppression des anciens audits (commit `3dab5e6`, restauration possible depuis `3277ae1`). **Aucun correctif de code appliqué.**
- **Décision utilisateur** : Alpaca mis de côté, travail sur eToro seul avec l'argent réel.
- **Connecteur eToro** : scope `etoro-public:trade.real:write` présent (vérifié via `get-my-profile-and-scopes`) → Claude peut techniquement passer des ordres réels (`prepare-trade` puis `place-trade`, `prepare-close` puis `place-close`).
- **Règle proposée, à valider par l'utilisateur** : chaque ordre réel est préparé et présenté (ticker, sens, montant, SL/TP, poids après ordre, secteur, earnings proches) puis exécuté uniquement après un « go » explicite pour cet ordre précis ; jamais d'ordre à l'initiative de Claude, d'un cron, d'une alerte ou d'un agent. Remplace l'ancienne règle mémoire « jamais d'ordre eToro par l'app ».
- **À valider** : désactiver proprement les crons Alpaca (tracker */2, `--alpaca-sync` */15, `--auto-approve-proposals` qui lance `core_satellite.run_monthly`, bear hedge dans `run_titan.sh:316`) en gardant le code.
- **Décisions de portefeuille (utilisateur)** : niveau du TP NEM (actuel 1 042,69 $ = typo, cours 108,59 $) ; sortie ou SL EQT ; Lenovo / ERO / MU / BNP ; structure globale (59 % copy, 24 % cash, 0 RSP) ; résidus KMAR.OL / SAGE CVR ; dérive PSX.
- **À fournir par l'utilisateur** : clés `ETORO_API_KEY` / `ETORO_USER_KEY` dans `backend/.env` (ou acter l'ingestion via connecteur : `python -m modules.etoro_sync --ingest fichier.json`).
- **Prochaine étape technique suggérée** : Phase 0 (§4), puis garde-fou pré-trade eToro (Phase 1).

## 7. Avancement Phase 0 (2026-12-02, session Sonnet)

Décisions utilisateur actées :
- **Ordres eToro réels par Claude** : autorisés, **un « go » explicite par ordre** après présentation complète (ticker, sens, montant, SL/TP, poids après ordre, secteur, earnings proches). Jamais à l'initiative de Claude, d'un cron, d'une alerte ou d'un agent.
- **Alpaca gelé**, code conservé.

Fait :
- [x] Crons Alpaca commentés (`# [ALPACA GELÉ 2026-12-02]`) dans `deploy/crontab.txt` + crontab réinstallée : tracker, `--alpaca-sync`, `--auto-approve-proposals`. Réactivation : retirer le préfixe puis `crontab deploy/crontab.txt`. Sauvegarde de l'ancienne crontab : scratchpad de session (`crontab.before`).
- [x] `BEAR_HEDGE_ENABLED=False` ; `STRATEGY_MODE` par défaut `core_satellite` (`config.py`).
- [x] Tests isolés du réseau (`tests/conftest.py`) : Telegram coupé, broker forcé paper, equity et support score stubés. 1502 tests verts, 190 s → 48 s.
- [x] `config.ALPACA_ENABLED` (défaut false) : le sentinel passe en N/A proposals_flow / tracker_heartbeat / deployment / equity_sanity / unjournaled_orders. Seule alerte restante : `etoro_snapshot` (vraie). Test ajouté.
- [x] Export de calibration retiré de git (`.gitignore`) et désactivé dans `run_titan.sh` ; `git gc` : `.git` 1,6 Go → 39 Mo.
- [x] Token API retiré du bundle JS (`client.js` sans repli `VITE_API_TOKEN`, variable retirée de `frontend/.env.production.local`), `API_TOKEN` régénéré dans `backend/.env`, frontend reconstruit (`dist/` vidé des anciens chunks).

Reste à faire par l'utilisateur (refusé à Claude par le classifieur) :
- [x] `sudo systemctl restart swing-api` — fait le 2026-12-02 (nouveau token 200, sans token 401).
- [ ] Coller le nouveau token dans l'UI → Préférences (lecture : `grep ^API_TOKEN backend/.env`).
- Le processus `vite build --watch` ne reconstruisait plus depuis le 2026-11-20 : à relancer ou supprimer (le build est désormais manuel : `cd frontend && npm run build`).

Suite : Phase 1 (garde-fou pré-trade eToro + journal d'exécution), puis décisions portefeuille (§6).

## 8. Phase 1 — garde-fou eToro (2026-12-02)

Fait :
- [x] `backend/modules/etoro_pretrade.py` : verdict **GO / WARN / BLOCK** avant tout ordre eToro réel, sur la valeur totale du compte (copy + cash inclus). Règles : snapshot < 24 h (BLOCK), pas de levier ni de short (BLOCK), cash suffisant (BLOCK) et réserve ≥ 5 % (WARN), action individuelle > 5 % (WARN) / > 8 % (BLOCK), ETF indiciel large ≤ 70 %, secteur des actions directes > 10 % (WARN) / > 15 % (BLOCK), résultats dans ≤ 5 j (WARN), corrélation 1 an > 0,70 avec une ligne détenue (WARN), renfort d'une ligne au signal de vente déclenché ou sans thèse (WARN), vente ≤ valeur détenue (BLOCK). Contrôles réseau indisponibles → WARN « non vérifié », jamais GO silencieux. Aucun score TITAN utilisé.
- [x] CLI : `cd backend && ./venv/bin/python -m modules.etoro_pretrade TICKER BUY|SELL MONTANT_USD`.
- [x] Endpoint `POST /api/etoro/pretrade` `{ticker, side, amount_usd, leverage?}` (actif après redémarrage de l'API).
- [x] Journal d'exécution : bug de perte de fill concurrent corrigé (un seul verrou) ; `Market_Open_At_Fill` NaN n'est plus compté « en séance » ; CLI `python -m modules.my_portfolio_executions TICKER BUY|SELL PARTS PRIX_NATIF ISO8601 --notes "..."`.
- [x] Snapshot eToro rafraîchi via le connecteur le 2026-12-02 21:24 UTC (10 093 $ ; direct 27,1 % / copy 59,1 % / cash 13,8 %).
- [x] Tests : 11 tests pré-trade + test de concurrence du journal ; 1515 tests verts ; ruff + mypy OK. `routers/etoro.py` ne renvoie plus le détail d'exception httpx au client.

**Procédure d'un ordre réel (règle utilisateur : « go » explicite par ordre)** :
1. Rafraîchir le snapshot (connecteur `get-my-portfolio-summary` → `python -m modules.etoro_sync --ingest fichier.json`, ou `/api/etoro/sync` si clés API).
2. `python -m modules.etoro_pretrade …` → BLOCK = on n'envoie pas ; WARN = chaque avertissement présenté à l'utilisateur.
3. `prepare-trade` / `prepare-close` (connecteur eToro, compte `real`) → présentation complète.
4. « go » explicite de l'utilisateur pour CET ordre → `place-trade` / `place-close`.
5. Journaliser le fill (`python -m modules.my_portfolio_executions …`), puis rafraîchir le snapshot.

Reste :
- [x] API redémarrée, `POST /api/etoro/pretrade` actif (vérifié : RSP 500 $ → GO).
- [ ] Bouton « Vérifier un ordre » dans l'UI (Phase 2, page « Aujourd'hui »).
- [ ] Reprendre l'historique eToro dans le journal d'exécution (ex. clôture APH du 22/10).

## 9. Plan d'exécution ADR-023 — séance du 2026-12-03 (approuvé en principe, « go » sur la liste)

Snapshot de référence : 2026-12-02 21:24 UTC — compte 10 093 $, actions directes 2 746 $, cash 1 393 $.
Part gérée ≈ 4 140 $ → cible RSP 70 % ≈ 2 900 $ ; MU conservée (rang momentum 4) ; ≈ 1 170 $ de cash
attendent le satellite du 2027-01-04.

**Étape A — clôtures (positions entières, `prepare-close` → go → `place-close`)**

| Ticker | positionId | Valeur au 02/12 | P&L latent |
|---|---|---|---|
| INCY | 3417667688 | 302,55 $ | +52,55 |
| PSX (4 lots) | 3549999615, 3579133262, 3607467795, 3637111596 | 300,89 $ | −15,43 |
| FMX | 3550411382 | 290,22 $ | +10,22 |
| DRH | 3550411241 | 255,16 $ | +35,16 |
| CF | 3417442314 | 250,86 $ | −0,53 |
| BNP.PA (Euronext) | 3550027592 | 240,02 $ | −59,98 |
| NEM | 3501034464 | 225,77 $ | +25,77 |
| EQT | 3417432709 | 217,98 $ | −32,02 |
| CNC | 3550110495 | 211,75 $ | −8,25 |
| HRTG | 3551180307 | 169,69 $ | −10,31 |
| 0992.HK (HKEX, séance 01:30–08:00 UTC) | 3552179750 | 88,94 $ | −50,97 |
| NUTX | 3551188694 | 69,10 $ | −10,90 |
| ERO | 3551182025 | 38,44 $ | −21,56 |
| *Résidus optionnels* KMAR.OL / SAGE CVR | 3416873333 / 3098056389 | 1,78 $ | — |

Total ≈ 2 671 $ récupérés, P&L réalisé ≈ −86 $. Hors séance, eToro exécute la clôture à l'ouverture.

**Étape B — achat cœur** (après rafraîchissement du snapshot et `etoro_pretrade RSP BUY montant`)
- RSP (instrumentId 1078), ≈ 2 900 $ (70 % de la part gérée recalculée sur le snapshot post-ventes),
  levier 1, ordre au marché en séance US, **SL catastrophe = 65 % du prix d'achat** (−35 %), pas de TP.

**Après exécution**
- Journaliser chaque fill (`python -m modules.my_portfolio_executions …`).
- Écrire `backend/data/etoro/strategy_targets.json` (`{"weights": {"RSP": 0.70, "MU": …}, "cash_share": 1.0}`)
  pour activer le critère d'écart de poids du monitor.
- Mettre à jour `my_portfolio_data.py` / thèses (lignes clôturées → archivées).

**2027-01-04** : rebalance satellite (30 titres, ≈ 1/30 de 30 % chacun), en ordonnant par `instrumentId`
(attention `WELL` = crypto sur eToro ; Welltower à rechercher par nom).
