# 11 · Journal des décisions (ADR)

Format : contexte → décision → alternatives écartées → conséquences. Une
décision n'est modifiée que par une nouvelle entrée qui la remplace.

## ADR-001 · 2026-04-17 — Pivot « quantamental long terme », abandon du swing
Contexte : 33 trades swing archivés, stats non concluantes. Décision :
horizon semaines/mois, scoring fondamental + momentum, brackets larges.
Conséquence : toute la chaîne RSI/optimizer supprimée.

## ADR-002 · 2026-04-22 — Journal CSV source de vérité, DuckDB miroir
Contexte : besoin d'analytique sans casser les scripts. Décision : CSV reste
la vérité, DuckDB reconstruit (tmp + rename). Alternative écartée : DuckDB
seul (migration risquée en prod). Conséquence : dual-write à discipliner
(voir ADR-011).

## ADR-003 · 2026-04-24 — Alpaca comme broker, brackets natifs
Décision : bracket (entrée + SL + TP) côté broker. Conséquence : le tracker
n'est plus la seule protection… à condition que les jambes survivent
(ADR-010).

## ADR-004 · 2026-05-12 — Sentiment neutralisé, momentum renforcé (V14.1)
Contexte : diagnostic IC (27 fenêtres) : sentiment −0,108, momentum +0,119.
Décision : sentiment 0 %, insider 4 %, momentum 17 %, revisions 12 %.

## ADR-005 · 2026-08-16 — Ne pas automatiser davantage l'achat sur TITAN ≥ 80
Contexte : l'alpha du bucket ≥ 80 tenait sur 2 tickers (SNDK, MU) en 5 ans.
Décision : statu quo auto-approve (2/run, 5/sem). Remplacée par ADR-013.

## ADR-006 · 2026-09-17 — Brackets GTC + ré-armement automatique des stops
Contexte : jambes `DAY` annulées à la clôture depuis juillet, 6 positions
sans stop. Décision : GTC, `client_order_id`, `ensure_protective_stops` à
chaque cycle (OCO si TP connu), réalignement niveau/qty. Alternative
écartée : ne compter que sur le tracker (dépend d'un cron et d'un provider).

## ADR-007 · 2026-09-17 — Journal fusionné par clé, jamais réécrit en bloc
Contexte : lost-update tracker ↔ API. Décision : `save_journal` fusionne sur
`Order_ID` ; DuckDB rejoué après chaque écriture, co-localisé avec le CSV.

## ADR-008 · 2026-09-17 — Réconciliation broker bornée dans le temps
Décision : grâce 30 min, parent relu par id, fills de sortie postérieurs à
l'entrée. Alternative écartée : conserver la recherche « 10 derniers ordres ».

## ADR-009 · 2026-09-17 — Horaires cron en UTC explicite
Contexte : `CRON_TZ` ignoré par cron Debian. Décision : `deploy/crontab.txt`
versionné, horaires valides été/hiver, auto-approve hors enchère d'ouverture.
Alternative : systemd timers (plus lourd à migrer).

## ADR-010 · 2026-09-17 — Trailing stop LT (15 % / 30 %) et killswitch « freeze »
Contexte : WIN moyen +3 % vs LOSS −16 % ; killswitch −4 % liquidait tout.
Décision : activation 15 %, lock 30 %, ATR 4× ; killswitch −6 % gèle les
entrées, ne vend pas ; circuit breaker −8/−12/−16 % sur 60 séances,
échantillonné 1×/jour.

## ADR-011 · 2026-09-17 — Tests isolés de la prod par construction
Décision : fixture autouse + chemins résolus à l'appel + garde-fou hash.
Conséquence : un test qui écrit en prod est un bug de test, pas un risque.

## ADR-012 · 2026-09-17 — Profil de poids `equal_7`
Contexte : Scoring Lab à taille réelle (21 sem.) : equal_7 +34 %/hit 76 %/
DD −5 % vs V14.1 +18 %. Décision : profil équipondéré sur les 7 piliers à
IC ≥ 0, choisi parce qu'il n'a aucun paramètre ajusté à la fenêtre.
Alternatives écartées : `momentum_tilt` (+43 % top-15 mais DD −8,5 %),
top-5 (concentration). Condition de révision : shadow 3 mois + lab.

## ADR-013 · 2026-09-17 — Stratégie « basket » automatisée (remplace ADR-005)
Contexte : le compte dormait à 80 % en cash ; le backtest gagnant est un
panier plein rebalancé. Décision : `STRATEGY_MODE=basket` — achats par rang
≤ 20, pondération 1/N, rotation rang > 40 / 5 j, rebalance mensuel ±2 pts,
budgets 4/20, vol-target seulement si VIX ≥ 25. Garde-fous conservés
(régime, earnings, caps, killswitch, CB, stops).

## ADR-014 · 2026-09-17 — Interface réduite à 7 pages
Contexte : 20 pages, styles inline, pas de vue « ça gagne ou pas ».
Décision : Cockpit par défaut, suppression de 13 pages, endpoints conservés.

## ADR-015 · 2026-09-17 — Exécution : limite marketable, gate de spread, sweep
Décision : entrée `ask × 1,003` GTC, refus si spread > 0,5 %, remplacement
par market après 60 min, `Entry` corrigé au fill réel. Alternative écartée :
entrées fractionnées J/J+3 (complexifie le journal mono-ligne ; reporté).

## ADR-016 · 2026-09-17 — Forward-test A/B en shadow plutôt qu'un second compte
Décision : portefeuilles virtuels internes (mêmes règles, prix du jour) pour
5 profils ; un vrai second compte reste possible (03-scoring). Raison :
zéro clé supplémentaire, comparaison de scoring pure, résultats dès J+1.

## ADR-017 · 2026-09-17 — Stop de portefeuille −15 % / 60 séances
Décision : gel des entrées via le mécanisme killswitch, alerte. Pas de
liquidation (cohérent ADR-010).

## ADR-018 · 2026-11-18 — Agents : sentinel de résultats + sous-agents Claude en lecture seule
Contexte : le proposer est resté mort du 2026-09-18 au 2026-11-18
(`KeyError` en mode `equal`) sans aucune alerte, car `/api/system/health`
ne mesure que l'âge des logs. 4 runs quotidiens sur 7 étaient KO (API tuée
par l'OOM killer). Décision : (1) `modules/sentinel.py`, déterministe, qui
vérifie des **résultats** (propositions créées, panier déployé, OOM…),
cron 30 min + Telegram dédupliqué ; (2) triage IA headless
(`scripts/sentinel_triage.sh` → agent `sq-ops-investigator`) seulement sur
nouveau CRIT, ≤ 2/24 h, outils allow-listés en lecture ; (3) cinq
sous-agents `.claude/agents/sq-*` + skill `/sq-ops` pour l'usage
interactif. Principe : les agents diagnostiquent et recommandent, ils
n'écrivent ni code, ni données, ni ordres. Alternatives écartées : agent
autonome qui corrige et commit (le dépôt est auto-poussé chaque minute :
aucune revue humaine) ; agent qui trade sur eToro (argent réel, edge non
démontré OOS). Condition de révision : 3 mois de triages utiles.

## ADR-019 · 2026-11-20 — Compte eToro réel visible dans l'app (lecture seule)
Contexte : audit 2026-11-18 P0 #12/#13 — l'accueil ne montrait que le paper
Alpaca ; le copy-trading (~58 % des ~9,6 k$ réels) était invisible et le book
« Mon Portefeuille » était saisi à la main. Décision : `modules/etoro_sync.py`
produit un snapshot normalisé (totaux, lignes directes agrégées par
instrument, copy-traders) dans `backend/data/etoro/` (gitignoré) + une ligne
d'historique par jour. Deux sources au même format : l'API publique eToro
(`GET /api/v1/trading/info/real/pnl`, clés `ETORO_API_KEY` + `ETORO_USER_KEY`
dans `backend/.env`, cron 22:30 UTC) ou l'ingestion d'un « portfolio summary »
du connecteur Claude (`POST /api/etoro/snapshot`, auth complète).
`GET /api/etoro/overview` ajoute les actions du jour (signaux de thèse
`declenche` sur les lignes réellement détenues, stop de copie ≥ 40 %, copie en
pause) et la réconciliation book ↔ eToro (unités, lignes manquantes).
Cockpit : carte « Argent réel · eToro » en tête, au-dessus du paper.
Jamais d'ordre eToro : aucune route d'écriture n'est appelée.
Conséquence : snapshot périmé > 36 h signalé en orange ; sans clés API, la
fraîcheur dépend d'une ingestion manuelle.

## ADR-020 · 2026-11-20 — Toute lecture /api/* est authentifiée
Contexte : 30 GET répondaient sans token et nginx laisse passer `/api/` sans
basic-auth (le frontend porte son propre Bearer) : watchlist, notes,
propositions, alertes, thèses lisibles publiquement. Décision : middleware
ASGI `_ReadAuthMiddleware` (api.py) — GET/HEAD `/api/*` exigent le token
complet ou le token de revue (`api_core.read_auth_status`, comparaison en
temps constant), sauf `/api/market_status` et `/api/data_health`, sondes cron
sans token. Les écritures gardent `require_auth` strict par route.
Conséquence : un client interne qui lit l'API doit envoyer
`Authorization: Bearer $API_TOKEN` ; les tests ne lisent plus le vrai token
de `.env` (conftest).

## ADR-021 · 2026-11-20 — TITAN V15 : value sector-neutre filtrée qualité remplace le composite — **RETIRÉ le jour même** (réfuté sur 15 ans PIT, voir ADR-022)
Contexte : le composite `equal_7` classait à l'envers sur la fenêtre live
(top-20 +2,7 % vs bottom-20 +20,5 %, IC 21 j −0,055) ; seule la Value a un IC
positif et stable. Décision : profil `v15_value_quality` (composite = moyenne
des percentiles intra-secteur EV/EBITDA, P/E fwd, P/B ; plafonné à 40 si
Quality ou Piotroski < 20ᵉ pct), panier top-30 / 4 par secteur / sortie rang
50. Construction fixée a priori, mesurée en walk-forward et dans le harnais
officiel (détails : audit supprimé le 2026-12-02, voir git 3277ae1). Critères d'arrêt écrits
d'avance ; rollback = env. Conséquence : le panier paper tourne
progressivement (10/14 lignes sortiront via la rotation) ; la règle manuelle
« TITAN ≥ 80 » change de sens.

## ADR-022 · 2026-11-20 — Compte paper : 70 % RSP + 30 % satellite momentum 12-1
Contexte : recherche multi-agents (rapport supprimé le 2026-12-02, voir git 3277ae1) —
aucun score de sélection n'a d'edge démontré après biais de survivance ; V15
réfuté (−1,9 à −2,9 %/an sur 15 ans PIT) ; momentum 12-1 seul candidat
plausible (0-2 %/an). Décision (utilisateur, sur recommandation du validateur) :
`STRATEGY_MODE=core_satellite` (`modules/core_satellite.py`).

**Paramètres pré-enregistrés — interdiction de modification avant 24 mois**
(chaque variante testée est consignée) :
- cœur RSP 70 % ; satellite 30 % équipondéré sur 30 titres ;
- score satellite = rendement t−252 → t−21 séances (clôtures ajustées,
  `price_panel`), z-score intra-secteur, 4 titres max par secteur ;
- rebalance mensuel (1ʳᵉ séance ouverte du mois, en séance, ≤ 3 tentatives) ;
- tampon : un titre détenu reste tant que son rang ≤ 60 ;
- régime : SPY < MM200 au rebalance → satellite en RSP (100 % RSP) ;
- stop catastrophe GTC −35 % chez le broker ; aucune sortie logicielle du
  tracker sur les lignes `Signal = CORE_SATELLITE` ;
- killswitch gelé ou illisible → seulement ventes + achat RSP.

**Critères d'arrêt** (satellite vs RSP et vs univers EW, nets de coûts ; shadow
`cs_momentum_12_1` et `rsp`) : drawdown relatif < −20 % → arrêt et revue ;
excès cumulé < −8 pts à 12 mois → 100 % RSP ; excès < 0 à 24 mois → 100 % RSP
définitivement ; rotation > 31 %/mois ou coûts > 60 bps/an → revue de
l'implémentation ; écart de poids compte vs shadow > 10 % → gel (bug).
Ce dispositif protège d'un échec, il ne prouvera pas d'edge (t = 2 demanderait
~25 ans pour 2 %/an). Rollback : `STRATEGY_MODE=basket`.

## ADR-023 · 2026-12-02 — Le compte eToro RÉEL suit l'ADR-022 ; Alpaca gelé — **REMPLACÉ par ADR-024 avant exécution** (aucun ordre passé ; RSP = CFD sur ce compte)
Contexte : audit complet du 2026-12-02 (`audits/2026-12-02-audit-complet.md`).
Le portefeuille réel (14 actions choisies via TITAN, réfuté) ne suivait pas la
stratégie décidée. Décision de l'utilisateur, après explication des limites
(le cœur indiciel est le seul élément « vérifié » ; le satellite momentum n'a
pas d'edge démontré, 0-2 %/an espérés au mieux) :

- **Périmètre** : la part gérée par l'utilisateur sur eToro (actions directes
  + cash du compte Trading). Le copy-trading n'est pas concerné.
- **Règles** : celles de l'ADR-022, inchangées — 70 % RSP, 30 % satellite
  momentum 12-1 (30 titres, 4/secteur, tampon rang ≤ 60), rebalance à la
  1ʳᵉ séance du mois, régime SPY/MM200, stop catastrophe −35 % par ligne, pas
  de TP, pas de sortie discrétionnaire.
- **Mise en place en 2 temps** : séance du 2026-12-03 — clôture des 13 lignes
  hors stratégie (MU, rang 4, conservée) et achat RSP ≈ 70 % ; satellite au
  rebalance du 2027-01-04.
- **Exécution** : chaque liste d'ordres passe par `modules/etoro_pretrade.py`
  puis par le « go » explicite de l'utilisateur pour CETTE liste (connecteur
  eToro, compte `real`). Aucun ordre automatique.
- **Surveillance** : `modules/adr022_monitor.py` (quotidien, `run_titan.sh`
  étape 6 + contrôle sentinel `adr022_criteria`) calcule les critères d'arrêt
  de l'ADR-022 et alerte sur Telegram.
- **Piège eToro** : certains symboles sont ambigus (`WELL` = crypto Moonwell,
  pas Welltower) → toujours ordonner par `instrumentId` vérifié.
- **Alpaca** : crons gelés (tracker, sync, auto-approve), code conservé,
  `ALPACA_ENABLED=false`.

## ADR-024 · 2026-12-03 — Compte eToro réel : 80 % VWCE / 20 % XEON + réserve mariage par les apports
Contexte : recherche multi-agents du 2026-12-02/03 (`audits/2026-12-strategie/`,
6 rapports : allocation, contrôle du risque, facteurs, implémentation eToro,
validation statistique, revue pré-trade). Profil donné par l'utilisateur :
compte-titres France (PFU 31,4 % en 2026), ≈ 4 100 $ + ≈ 1 220 € de cash EUR,
140 €/mois, mariage dans ≈ 2 ans pour un montant inconnu (peut-être nul),
−25 % maximum sur l'argent du mariage, −40/−50 % acceptés sur le reste (option B).

Constats (verdicts du validateur, `05_validation/RAPPORT.md`) :
- ROBUSTE : aucune règle de timing ne bat une allocation statique de même
  volatilité après impôt (11 règles, Holm) ; satellite de 30 titres tué par les
  frais (1,6-16,6 %/an à cette taille) ; aucun tilt factoriel réalisable
  démontré ; ETF US (RSP, SPY…) = **CFD** sur ce compte UE → ADR-022/023
  inapplicables ; 0 % actions pour l'argent du mariage.
- PLAUSIBLE : monde (VWCE) plutôt que S&P 500 seul (a priori de diversification).
- FRAGILE / choix de l'utilisateur : la part de 80 % d'actions. Historique EUR
  brut 1990-2026 : 7,6 %/an, pire baisse −43 à −46 % (fin de mois ; ≈ 4-5 pts de
  plus en quotidien), ≈ 1 chance sur 2 de voir −25 % sur 10 ans. Confirmée par
  l'utilisateur le 2026-12-03 après présentation de 60/70/80/100.

Décision (utilisateur) :
- **Périmètre** : actions directes + cash du compte eToro réel. Copy-trading exclu.
- Clôturer toutes les actions directes **la même année civile** (impôt ≈ 3 €).
- Capital : **80 % VWCE.DE (id 15672, ISIN IE00BK5BQT80) / 20 % XEON.DE (id 10559)**,
  ETF UCITS réels, capitalisants, cotés en EUR ; dollars convertis en EUR en une
  seule opération (≈ 0,6 %).
- **Apports de 140 €/mois en XEON jusqu'à fin 2028** (réserve mariage
  progressive) ; rééquilibrage uniquement par les apports, jamais par la vente.
- Aucun stop, aucun TP, aucune règle de timing, aucun satellite.
- **Revue en décembre 2027** (besoin mariage) ; après le mariage, les apports
  repartent vers 80/20.
- Exécution : liste ordonnée de `06_risk_gate/RAPPORT.md` §7, fenêtre
  14:45-16:15 UTC (NY + Xetra ouverts), **« go » explicite de l'utilisateur pour
  chaque ordre**, ordres par `instrumentId` vérifié, relecture des positions avant.

Conséquences : ADR-022 reste la règle du seul compte paper Alpaca (gelé) ;
`adr022_monitor` ne concerne plus le compte réel. Obligations déclaratives :
deux 3916, 2074, 2047. À refaire avant le 31/12 : le calcul d'impôt incluant
les clôtures du copy-trading.

**ADR-024 — exécution et amendement (2026-12-03)** : 16 positions directes
clôturées en séance (net réalisé ≈ −50 $ ; 0992.HK et KMAR.OL en attente
d'ouverture ; SAGE CVR, valeur nulle, laissée). Amendement décidé par
l'utilisateur : le coussin de 20 % reste en **cash USD rémunéré 3 %** sur le
compte Trading (pas de frais d'achat/vente, le dollar tend à monter face à
l'euro lors des krachs) ; XEON reste le support des apports en EUR pour le
mariage. Achat de VWCE (≈ 80 %) prévu à la séance Xetra suivante.

**ADR-024 — achat VWCE (2026-12-04 10:35 Paris)** : 3 030 $ de VWCE.DE au
marché sur Xetra (ordre 1661327080, position 3654533782), 16,557 parts à
169,40 €, sans levier ni stop/TP. Cash USD restant ≈ 1 081 $ (coussin). Le
solde Cash EUR (1 360 €, dont l'apport de 140 €) est placé par l'utilisateur
dans l'app, en EUR : VWCE, et/ou XEON pour l'apport.
