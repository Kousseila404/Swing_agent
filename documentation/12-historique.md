# 12 · Historique du projet

Chronologie condensée ; le détail commit par commit est dans
[CHANGELOG.md](../CHANGELOG.md) et l'historique git (les commits `auto: sync`
sont le déploiement continu).

## 2026-03 → 04 — Swing Agent (héritage)
- Bot swing court terme (RSI, chandelier, optimizer, Streamlit). Stats
  archivées dans `data/.archive/`.

## 2026-04-17 → 04-24 — Pivot TITAN
- 17 : hardening phase 1 (auth fail-closed, CI, schémas), Streamlit remplacé
  par React/FastAPI (11 onglets).
- 20 : blindage données (breaker yfinance, adapters FMP/Polygon), perf
  frontend (code-splitting), cron `run_titan.sh`.
- 22 : tracker découpé en package, split portfolio/sector_metrics, TITAN
  V14 → V14.1 (Piotroski, PEG, momentum 6 M), historisation des snapshots,
  backtest top-N, premiers ordres Alpaca (NEM, EQT, CF, INCY).
- 24 : fusion reco → propositions (veto humain), market-hours gate,
  scoring V14.1, purge des stats swing.

## 2026-04-27 → 05-12 — Long terme « Buffett »
- Support score, SL/TP recalibrés (−30 % / +100 %), couche LT (thèse,
  catastrophe floor, valuation), alertes thèse Telegram, data confidence.
- 05-07 : audit scoring (24 défauts, 18 patchés). 05-12 : trailing 8 %/40 %,
  bear hedge SH, seuils VIX alignés.

## 2026-06 → 08 — Exploitation et mesures
- 06-05 : diagnostic IC par pilier (momentum et revisions seuls robustes).
- 07-09 : 3 trades (NEM, CF, EOG) coupés par trailing à +2–4 %.
- 07-16 : disque plein (cause des lenteurs), sync git bidirectionnel,
  auto-approve TITAN ≥ 80 + digest.
- 08-14 : audit asymétrie TS/SL (WIN +3 % / LOSS −16 %), fuite tests → DuckDB
  prod corrigée, escalade des propositions récurrentes.
- 08-16 : audit edge du composite (concentration SNDK/MU) → statu quo achat.
- 08-17 → 09-01 : 6 achats auto (MU, CF, EIX, EOG, HAS, NEM), tous à 13:30
  UTC (ouverture), brackets DAY → stops perdus le soir même.

## 2026-09-17 — Audit intégral et refonte (une journée)
- Matin : audit complet (rapport supprimé, git 3277ae1) :
  4 bugs P0, cron en mauvais fuseau, cash drag 80 %, compte −1 % vs SPY +7,5 %
  vs panier +18 %.
- Après-midi : Lots 1→6 livrés — brackets GTC + ré-armement (6 stops posés
  automatiquement), journal fusionné et reconstruit depuis Alpaca (PnL
  réalisé −169 $ au lieu de −591 $), sync bornée, crontab UTC installé,
  auto-approve durci, sizing sans vol-target en régime calme, trailing
  15 %/30 %, killswitch freeze, tests isolés, Telegram échappé, cockpit
  (benchmark, protection, santé), Scoring Lab.
- Soir : stratégie **basket** (`equal_7`, top-20, rotation, budgets), UI
  réduite à 7 pages, Nasdaq-100 via API officielle, ADD_ON gaté par rang/Risk.
- Nuit : exécution intelligente (limite marketable, spread, sweep), rebalance
  1/N mensuel, stop de portefeuille, shadow portfolios A/B, attribution de
  l'écart, variantes de régime au lab, commandes Telegram, cache des
  snapshots (backtest 19 s → 0,7 s), ce dossier de documentation.

## État au 2026-09-18 00:00 UTC
- Compte paper : 6 positions protégées (2 OCO + 4 stops GTC), 14 lignes
  journal alignées Alpaca, 0 proposition pending (régénération à 06:00 en
  1/N), rotation armée (EIX rang 48, jour 1/5).
- Suite : 1 428 tests verts, lint/typage propres, frontend construit.
- Premier passage complet de la nouvelle chaîne : 2026-09-18, 06:00 UTC
  (propositions) puis 15:00 UTC (achats).

## 2026-11-06 → 11-20 — Audits, argent réel, fin de la sélection par score
- 11-06 : audit des pertes — proposer mort depuis le 09-18 (`KeyError`),
  SL/TS évalués sur des prix hors séance, aucun edge hors échantillon.
- 11-18 : architecture d'agents (sentinel de résultats + triage IA, 5 agents
  `sq-*`) ; audit intégral 11 agents (rapport supprimé, git 3277ae1) :
  IC TITAN live négatif, OOM `_SNAP_CACHE`, insider faux, copy-trading invisible.
- 11-20 après-midi : les 11 premiers P0 corrigés (OOM, warm hors API,
  insider, WFO sans bootstrap, prix shadow, lock fundamentals, sizing 10 k$,
  killswitch borné, CI, requirements, bannière 401).
- 11-20 soir (rapport supprimé, git 3277ae1) :
  - argent réel eToro visible (`etoro_sync`, carte Cockpit, ADR-019) ;
  - toutes les lectures `/api/*` authentifiées (ADR-020) ;
  - chaîne d'ordres P1-1/3/4/5/6 (séance, univers partiel, double achat,
    ordre non journalisé, killswitch fail-closed) ; sentinel +2 contrôles ;
  - TITAN V15 (value + filtre qualité) déployé puis **retiré** le soir même ;
  - recherche 6 agents (rapport supprimé, git 3277ae1) : aucun
    score de sélection n'a d'edge démontré après biais de survivance
    (+5,5 à +6,6 pts/an) ; bugs momentum 8M-1M, dividende ×100, seuil Risk ;
  - compte paper passé en **cœur-satellite** : 70 % RSP + 30 % momentum
    12-1, paramètres figés 24 mois (ADR-022).

## État au 2026-11-20 23:30 UTC
- Compte paper : 14 positions basket, equity ≈ 93,8 k$ ; SPY −5,5 % sous
  MM200 → premier rebalance cœur-satellite (lundi 11-23, 15-20 h UTC) =
  100 % RSP.
- Argent réel eToro ≈ 9,6 k$ : 58 % copy-trading, 27 % actions, 14 % cash.
- 23:28 UTC : API redémarrée (tout le code du 11-20 actif, vérifié) et
  crontab installée (sentinel 30 min + synchro eToro 22:30) ; ancienne
  crontab sauvegardée dans `~/.crontab.bak-20261120`.
- **Reste côté utilisateur** : clés API eToro (`ETORO_API_KEY`,
  `ETORO_USER_KEY` dans `backend/.env`) — sans elles le snapshot eToro reste
  celui du 11-20 et le sentinel passera en WARN après 72 h.
- **À surveiller lundi 11-23** (15-20 h UTC) : 1er rebalance cœur-satellite
  (100 % RSP, régime baissier) ; le WARN sentinel « deployment 38 % » doit
  disparaître ensuite.
- Suite : 1 502 tests verts, ruff/mypy/eslint propres.

## 2026-12-02 — Audit 10 agents, recentrage sur eToro (argent réel)
- Audit complet par 10 agents en lecture seule (ops, quant, code, architecture,
  sécurité, données, frontend, tests/CI, portefeuille eToro, risque) :
  [audits/2026-12-02-audit-complet.md](audits/2026-12-02-audit-complet.md).
  Verdict : socle technique sain, mais le système n'avait pas suivi l'ADR-022
  (UI/alertes encore TITAN, critères d'arrêt non mesurés, compte réel sans
  garde-fou). Prix cible « calibré IC 0,127 » réfuté (OOS +0,027) et export de
  calibration contaminé par du look-ahead.
- Anciens audits (05-07, 08-16, 09-17, 11-18, 11-20) supprimés du dépôt pour
  ne garder que ce rapport ; consultables dans git (`3277ae1`).
- **Décisions de l'utilisateur** : Alpaca mis de côté (crons gelés) ; on ne
  travaille qu'avec eToro ; Claude peut passer des ordres réels via le
  connecteur après un « go » explicite (par ordre ou par liste complète).
- **Phase 0** : bear hedge coupé ; `STRATEGY_MODE` par défaut
  `core_satellite` ; tests isolés du réseau (190 s → 48 s) ; sentinel sans
  faux CRIT Alpaca (`ALPACA_ENABLED`) ; export 16 Mo retiré de git
  (`.git` 1,6 Go → 39 Mo) ; token API retiré du bundle JS et régénéré.
- **Phase 1** : garde-fou `etoro_pretrade` (GO/WARN/BLOCK, CLI + endpoint) ;
  journal d'exécution sans perte concurrente + CLI ; critères d'arrêt
  automatisés (`adr022_monitor`, run_titan étape 6, check sentinel).
- **ADR-023** : le compte eToro réel suit l'ADR-022 (70 % RSP / 30 % momentum)
  sur la part gérée par l'utilisateur, copy-trading exclu. Mise en place en
  2 temps : 13 clôtures + RSP le 2026-12-03, satellite le 2027-01-04.

## État au 2026-12-02 22:00 UTC
- eToro réel : 10 093 $ — copy-trading 59,1 % (4 traders), actions directes
  27,1 % (14 lignes + 2 résidus), cash 13,8 % ; + 1 220 € sur le compte Cash.
  Snapshot rafraîchi via le connecteur à 21:24 UTC. **Aucun ordre passé.**
- Paper Alpaca : gelé (23 positions CORE_SATELLITE en l'état, stops GTC −35 %).
- Sentinel : OK (seule surveillance réelle : eToro + critères ADR-022).
- 1 522 tests verts, ruff/mypy/eslint/vitest propres.
- **Prochaine étape** : séance US du 2026-12-03 (après 14:30 UTC) — exécuter
  le plan §9 de l'audit (possible depuis le téléphone via Remote Control,
  voir [06-operations.md](06-operations.md)).
- **Reste côté utilisateur** : clés API eToro (sinon ingestion via le
  connecteur) ; décision sur la structure copy-trading / cash EUR.

## 2026-12-02/03 — Recherche stratégie 6 agents → ADR-024 (compte réel)
- L'utilisateur suspend ADR-023 avant exécution et remet tout en cause.
  Profil recueilli : compte-titres France, ≈ 4 100 $ + 1 220 €, 140 €/mois,
  mariage dans ≈ 2 ans (montant inconnu, peut-être nul), −25 % max sur l'argent
  du mariage, −40/−50 % acceptés sur le reste ; LEP/Livret A écartés.
- 4 chercheurs (allocation, contrôle du risque, facteurs, implémentation
  eToro/fiscalité) + validateur statistique + revue pré-trade :
  [audits/2026-12-strategie/](audits/2026-12-strategie/README.md).
- Découvertes clés : **RSP et tous les ETF US sont des CFD** sur ce compte UE ;
  PFU 2026 = 31,4 % ; aucune règle de timing ne bat une allocation fixe après
  impôt ; satellite de 30 titres tué par les frais ; aucun tilt factoriel démontré.
- **ADR-024** : 80 % VWCE.DE / 20 % coussin, apports 140 €/mois en XEON jusqu'à
  fin 2028, revue décembre 2027. Amendement de l'utilisateur : le coussin reste
  en **cash USD rémunéré 3 %** plutôt qu'en XEON.
- **Exécution 2026-12-03 (16h-16h50 Paris)** : 16 positions directes clôturées
  (INCY, FMX, DRH, CF, NEM, EQT, CNC, HRTG, PSX ×4, MU, NUTX, ERO, BNP.PA),
  net réalisé ≈ −50 $ ; 0992.HK et KMAR.OL en attente d'ouverture ; SAGE CVR
  (valeur 0) laissé. Cash Trading ≈ 4 026 $. Achat VWCE reporté au 12-04
  (Xetra fermé).
- Rangement : `adr022_monitor` désactivé (run_titan étape 6) ; check sentinel
  `adr022_criteria` rattaché aux contrôles Alpaca ; `02-strategie.md` réécrit ;
  VWCE/XEON ajoutés à `ETF_BROAD` du garde-fou pré-trade (sinon BLOCK « action > 8 % »).
- Permissions Claude élargies (`.claude/settings.local.json`) ; seules les
  exécutions d'ordres eToro demandent encore une confirmation.

## État au 2026-12-04 03:00 Paris
- eToro réel : actions directes clôturées sauf 0992.HK / KMAR.OL (ordres en
  attente) ; ≈ 4 026 $ de cash Trading à 3 % ; 1 220 € sur le compte Cash EUR ;
  copy-trading inchangé (hors périmètre).
- **Prochaine étape** : 2026-12-04 09:35 Paris (rappel programmé) — achat
  VWCE.DE ≈ 3 040 $ (go explicite) ; l'utilisateur passe l'ordre VWCE de
  1 220 € en EUR dans l'app.

## 2026-12-04 — Achat VWCE (ADR-024)
- 10:35 Paris : 3 030 $ de VWCE.DE exécutés (16,557 parts à 169,40 €,
  position 3654533782). Cash USD ≈ 1 081 $ (coussin à 3 %). 0992.HK et
  KMAR.OL clôturées. Reste : l'utilisateur place 1 360 € du compte Cash EUR
  dans l'app (VWCE, et XEON pour l'apport de 140 €).

