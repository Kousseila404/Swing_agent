# 04 — Mise en œuvre sur eToro et fiscalité (CTO France) — 2026-12-02

Agent « implémentation eToro et fiscalité ». Lecture seule du compte réel (outils de lecture
du connecteur : positions, soldes, profil, éligibilité, historique). **Aucun ordre, aucun appel
`prepare-*`, `place-*` ni `execute-write`.** Script : `calc_fiscalite.py` (même dossier).
Données personnelles brutes (historique des clôtures) laissées dans le scratchpad, hors dépôt.

---

## 1. Question traitée et critères écrits avant les mesures

**Question.** Quels instruments et quelles modalités sont réellement disponibles et rentables
sur CE compte eToro (client UE, résident fiscal France, compte-titres ordinaire, ≈ 4 100 $
+ 140 €/mois, objectif en EUR), avec deux poches : « mariage » (fin 2028, ≈ 2 ans) et « long terme » ?

**Critères fixés d'avance pour retenir un support :**
1. Exécuté en **actif réel** (`settlementType = real`) pour ce compte en achat ×1 ; un CFD est exclu
   d'office pour une détention de plusieurs années (contrepartie eToro, spread CFD, financement de nuit possible).
2. Fonds **UCITS** (avec KID PRIIPs), sans W-8BEN.
3. **Fractions autorisées** (sinon, un apport de 140 € ne s'investit pas proprement) et ordres limite possibles.
4. Achetable **sans frais de conversion** avec les euros de l'investisseur (compte EUR eToro).
5. **Capitalisant** de préférence (CTO : pas d'impôt avant la vente).
6. Coût annuel total estimé (frais de gestion + spread amorti + conversion), hors impôt : < 0,30 %/an.
7. Poche mariage : pas de risque de change, liquidité quotidienne, perte en EUR à 2 ans quasi impossible
   en conditions normales.

---

## 2. Données et méthode

| Source | Contenu | Date |
|---|---|---|
| `get-my-positions-and-orders` (scope `direct`) | 19 lignes directes (dont SAGE CVR et KMAR.OL à coût 0) | 2026-12-02 22:16 UTC |
| `get-my-balances` | Trading 10 090 $ (cash disponible 1 393 $) ; **compte EUR (eToro Money) 1 220 €** ; EUR/USD 1,08371 | 2026-12-02 |
| `get-my-profile-and-scopes` | niveau Club = **Gold** (playerLevel 3) | 2026-12-02 |
| `POST /api/v2/trading/info/eligibility` (lecture) | type d'exécution réel ou CFD par instrument et levier | 2026-12-02 |
| `get-instruments-overview` | cours acheteur/vendeur, fractions, ordres MIT | 2026-12-02, cotations Xetra/LSE de 16:28 UTC |
| `GET /api/v1/trading/info/trade/history` (minDate 2026-01-01) | 484 clôtures 2026 (2 directes, 482 en copy) | 2026-12-02 |
| FRED DEXUSEU | EUR/USD quotidien, pour convertir les prix d'achat en EUR | jusqu'au 2026-11-23 |
| API BCE | €STR 2,444 % (01/12/2026), taux de dépôt 2,50 % | 2026-12-02 |
| Pages eToro, impots.gouv, service-public, info.gouv, justETF | frais, PFU, Livret A, frais de gestion | consultées le 2026-12-02 |

**Méthode fiscale** (CGI art. 150-0 A et 150-0 D) : prix d'acquisition converti en EUR au cours du
jour d'achat, prix de cession au cours du jour de vente, commission de clôture de 1 $ déduite.
Les gains et pertes d'une année se compensent ; l'excédent de moins-values se reporte sur 10 ans. Sur les
achats échelonnés, le gain se calcule au prix moyen pondéré d'acquisition (art. 150-0 D, 3).

**Variantes calculées (pas de backtest, donc pas de correction pour tests multiples)** :
4 calendriers de clôture (tout en 2026 ; pertes en 2026 et gains en 2027 ; l'inverse ; tout en janvier 2027),
capitalisant contre distribuant (4 horizons), 5 supports pour la poche mariage, 8 cas de retrait partiel en 2028.

---

## 3. Résultats

### 3.1 Constat majeur : les ETF américains sont des CFD sur ce compte

L'appel de lecture `eligibility` renvoie, pour un **achat ×1** :

| Instrument | instrumentId | Exécution achat ×1 | W-8BEN |
|---|---|---|---|
| RSP (Invesco S&P 500 Equal Weight, US) | 1078 | **CFD** | oui |
| SPY | 3000 | **CFD** | oui |
| VOO | 4238 | **CFD** | oui |
| BND, TLT, GLD, IAU (US) | 4271, 3020, 3025, 4365 | **CFD** | oui |
| GOLD (matière première) | 18 | **CFD**, exposition minimale de 1 000 $ | non |
| Tous les UCITS testés (VWCE, XDEW, XEON, SXR8, EUNL, CSPX, VWRA, IGLN, 8PSG, MEUD, EUNA, EUN5, IB01, EIMI…) | voir 3.2 | **réel** | non (sauf IB01) |
| Actions détenues (BNP.PA, CF, FMX, 0992.HK…) | 1238, 1890, 8641, 2312 | réel | US : oui |

C'est la règle PRIIPs : un fonds américain n'a pas de KID, donc un client de détail de l'UE n'y a accès
qu'en CFD. eToro Europe publie un KID « CFD sur ETF » (26/12/2025) qui mentionne des « frais de financement
au jour le jour » et une durée de détention recommandée de **1 jour**.
**Conséquence : la ligne « 70 % RSP » d'ADR-022/ADR-023 aurait été exécutée en CFD.** Les coûts certains
sont 0,15 % de spread CFD à l'ouverture et 0,15 % à la clôture, plus 0,6 % de conversion EUR→USD
dans chaque sens (tarif Gold) si l'argent vient du compte EUR. S'y ajoutent peut-être des frais de nuit
(non chiffrés ici, à lire dans la fenêtre d'ordre) et le risque de contrepartie eToro.
**L'équivalent réel de RSP est XDEW.DE** (Xtrackers S&P 500 Equal Weight UCITS, ID 10556, en EUR sur Xetra, fractions, frais de gestion 0,15 %).

### 3.2 Instruments candidats (vérifiés par instrumentId)

Le spread est celui de la cotation relevée à 16:28 UTC (aller-retour complet). Le coût annuel est
estimé ainsi : frais de gestion + spread / horizon + conversion / horizon. Horizon de 5 ans pour le
long terme, 2 ans pour la poche mariage. Impôt non compris.

| Instrument candidat | instrumentId | Type (achat ×1) | Devise / place | Fractions / ordres limite | Frais de gestion | Spread relevé | Conversion si financé par le compte EUR | **Coût total annuel estimé** | Capitalisant ? |
|---|---|---|---|---|---|---|---|---|---|
| **VWCE.DE** — Vanguard FTSE All-World | 15672 | réel UCITS | EUR, Xetra | oui / oui | 0,14 % (justETF, depuis le 28/07/2026) | 0,035 % | 0 | **≈ 0,15 %** | oui |
| VWRA.L — même fonds, ligne USD | 16117 | réel UCITS | USD, LSE | oui / oui | 0,14 % | 0,022 % | 0 si payé avec les USD déjà présents | ≈ 0,15 % | oui |
| **XDEW.DE** — S&P 500 Equal Weight | 10556 | réel UCITS | EUR, Xetra | oui / oui | 0,15 % (justETF) | 0,053 % | 0 | **≈ 0,16 %** | oui (justETF ; un site tiers dit l'inverse, vérifier le KID) |
| SXR8.DE — iShares Core S&P 500 | 3275 | réel UCITS | EUR, Xetra | oui / oui | 0,07 %* | 0,024 % | 0 | ≈ 0,08 % | oui |
| CSPX.L — même fonds, ligne USD | 3434 | réel UCITS | USD, LSE | oui / oui | 0,07 %* | 0,024 % | 0 (USD) | ≈ 0,08 % | oui |
| EUNL.DE — iShares Core MSCI World | 15348 | réel UCITS | EUR, Xetra | oui / oui | 0,20 %* | 0,015 % | 0 | ≈ 0,20 % | oui |
| IUSQ.DE — iShares MSCI ACWI | 3396 | réel UCITS | EUR, Xetra | oui / oui | 0,20 %* | 0,018 % | 0 | ≈ 0,20 % | oui |
| MEUD.PA — Amundi Stoxx Europe 600 | 15306 | réel UCITS | EUR, Euronext Paris | oui / oui | 0,07 %* | 0,031 % | 0 | ≈ 0,08 % | oui |
| IS3N.DE — iShares Core MSCI EM IMI | 2914 | réel UCITS | EUR, Xetra | oui / oui | 0,18 %* | 0,051 % | 0 | ≈ 0,19 % | oui |
| **XEON.DE** — Xtrackers II EUR Overnight Rate Swap | 10559 | réel UCITS (réplication par swap) | EUR, Xetra | oui / oui | 0,10 % (DWS / justETF) | 0,005 % | 0 | **≈ 0,10 %** (rendement ≈ €STR) | oui |
| DBXP.DE — Eurozone Govt 1-3 ans | 1033112 | réel UCITS | EUR, Xetra | **non (parts entières, ordres au marché)** | 0,15 %* | 0,011 % | 0 | ≈ 0,16 % | oui |
| ERNE.L — iShares EUR Ultrashort Bond | 1035487 | réel UCITS | EUR, LSE | **non (parts entières)** | 0,09 %* | 0,07 % | 0 | ≈ 0,13 % | non (distribuant) |
| EUNA.DE — iShares Core Global Aggregate (couvert EUR, à confirmer sur le KID) | 10586 | réel UCITS | EUR, Xetra | oui / oui | 0,10 %* | 0,10 % | 0 | ≈ 0,12 % | à confirmer |
| EUN5.DE — iShares Core EUR Corp Bond | 3394 | réel UCITS | EUR, Xetra | oui / oui | 0,09 %* | 0,077 % | 0 | ≈ 0,11 % | non (distribuant) |
| IB01.L — US Treasury 0-1 an | 1442 | réel UCITS | USD, LSE (W-8BEN demandé) | oui / oui | 0,07 %* | 0,016 % | 0,6 % × 2 / horizon | ≈ 0,7 %/an à 2 ans, **et risque de change** | oui |
| 8PSG.DE — Invesco Physical Gold ETC | 3393 | réel (ETC) | EUR, Xetra | oui / oui | 0,12 %* | 0,019 % | 0 | ≈ 0,12 % | sans objet (pas de revenu) |
| IGLN.L — iShares Physical Gold ETC | 15440 | réel (ETC) | USD, LSE | oui / oui | 0,12 %* | 0,018 % | 0 (USD) | ≈ 0,12 % | sans objet |
| RSP (pour comparaison) | 1078 | **CFD** | USD | oui | 0,20 % | 0,005 % + **0,30 % de spread CFD** | 0,6 % × 2 / horizon | **≥ 0,5 %/an**, plus les frais de nuit éventuels | — |
| IWDA.L, VUSA.L, VWRL.L, IWDE.L, VUAA.L, XDWD.L, EWLD.PA, IBGS.L, EUNH.DE, VETY.L (IDs 103xxxx-104xxxx) | — | réel | divers | **parts entières, ordres au marché seulement, 0,5 % de réserve** | — | — | — | à éviter pour 140 €/mois | — |

\* Frais de gestion d'après les fiches émetteurs (mémoire de l'agent), non revérifiés ici ; les recouper sur la fiche
eToro et le KID avant tout achat. Pour VWCE, XDEW et XEON, le chiffre a été vérifié sur justETF ou DWS le 2026-12-02.
Non trouvés sur eToro : VT, EQQQ.L, SGLN.L, CW8.PA, WPEA.PA, 4GLD.DE, EGLN.L, XAD5.DE, EWSP.L, ainsi qu'un
ETF d'obligations d'État de la zone euro qui soit à la fois en fractions et capitalisant.

### 3.3 Coûts eToro réels pour CE compte (pages officielles consultées le 2026-12-02)

| Poste | Montant | Source |
|---|---|---|
| Commission ETF (réel) | **0** | etoro.com/fr/trading/fees |
| Commission actions (réel) | 1 $ à l'ouverture et 1 $ à la clôture (France ; 2 $ à Hong Kong et Tokyo) | etoro.com/fr/trading/fees (« 1 ou 2 dollars ») et sources tierces |
| Spread eToro sur ETF et actions réels | 0 (seul le spread du marché s'applique) | idem |
| Spread CFD actions et ETF | 0,15 % par transaction | etoro.com/trading/fees |
| Frais de garde et de nuit (réel) | 0 | idem |
| Frais d'inactivité | **gratuit** | etoro.com/fr/trading/fees (2026-12-02) |
| Retrait depuis le compte USD | 5 $ fixe, minimum 30 $ | idem |
| Retrait depuis le compte EUR (SEPA) | **0** | idem et page « currency accounts » |
| Dépôt par carte ou virement **vers le compte USD** | 150 pips (≈ 1,4 % à 1,08 ; ≈ 1,1 % après la remise Gold de 20 %) | etoro.com/fr/trading/fees/conversion |
| Transfert compte EUR ↔ compte USD | 0,75 %, soit **0,6 %** au niveau Gold | idem |
| Achat d'un actif en EUR (Xetra, Paris) payé par le compte EUR | **0** de conversion (« no conversion fees when you fund trades of EUR-based assets with your EUR account ») ; clôture possible vers le compte EUR | etoro.com/trading/currency-accounts/explained |
| Actif non-USD payé avec le solde USD | pas de surcoût visible : l'achat de BNP.PA du 19/08 implique un cours de 1,1596 contre ≈ 1,158-1,166 sur le marché | déduit du compte |
| Dépôts d'investissement récurrent | conversion gratuite ; pas de commission à l'ouverture | etoro.com/fr/trading/fees |
| Intérêts sur le cash | **USD uniquement**, 3 % de 1 à 50 000 $ (UE), à activer dans le tableau de bord Club ; **0 % sur les EUR** | etoro.com/investing/interest-on-balance |
| Limites du compte EUR | réservé aux ETF et actions réels ; CFD et copy en USD seulement ; position > 50 000 $ clôturée vers le compte USD | page « currency accounts » |

**Pour éviter tout frais de change :** apports par **virement SEPA vers le compte EUR (eToro Money)**, jamais
par carte vers le compte USD ; achat d'ETF cotés en EUR directement depuis le compte EUR ; clôture vers le
compte EUR ; retrait par SEPA (gratuit). Les dollars déjà sur le compte servent à acheter des lignes
UCITS cotées en USD (VWRA.L, CSPX.L) **sans les convertir** : l'exposition économique d'un fonds monde est la
même quelle que soit la devise de cotation.

### 3.4 Fiscalité CTO (règles 2026)

| Règle | Détail | Source |
|---|---|---|
| **PFU 2026 = 31,4 %** (et non plus 30 %) | 12,8 % d'impôt sur le revenu + **18,6 %** de prélèvements sociaux (CSG relevée de 1,4 point par la LFSS 2026, depuis le 1er janvier 2026). Le cahier des charges (30 %) est à corriger. | service-public.gouv.fr, actualité A18796 du 10/02/2026 ; CSS art. L136-8 |
| Option pour le barème | Option globale (tous les revenus du capital de l'année). Intéressante si la tranche marginale est de 0 % ou 11 % : 18,6 % ou 29,6 % au lieu de 31,4 % sur les plus-values ; abattement de 40 % sur les dividendes ; 6,8 points de CSG déductibles (les 1,4 point supplémentaires ne le sont pas). | lafinancepourtous, legifiscal (2026) |
| Dividendes US (actions détenues en direct) | 15 % retenus aux États-Unis (W-8BEN). Le crédit d'impôt français est plafonné à 12,8 %, et les 18,6 % de prélèvements sociaux restent dus : **charge réelle ≈ 33,6 %** | convention fiscale France–États-Unis |
| Dividendes versés par un payeur étranger | Acompte de 12,8 % et prélèvements sociaux à verser soi-même avec le formulaire **2778-DIV** (avant le 15 du mois suivant d'après une source secondaire ; à confirmer). Un **ETF capitalisant supprime cette démarche.** | impots.gouv, formulaire 2778-DIV-SD 2026 |
| Capitalisant ou distribuant | Avec 1,8 %/an de dividende et 7 %/an de rendement total, le capitalisant rapporte +0,02 % au bout de 2 ans, +0,24 % à 5 ans, +1,06 % à 10 ans et +4,1 % à 20 ans (`calc_fiscalite.py`). Les dividendes US subissent 15 % de retenue à l'intérieur d'un fonds irlandais dans les deux cas. | calcul de l'agent |
| Compensation et report | Moins-values imputées sur les plus-values de la **même année**, excédent reportable **10 ans** ; jamais de report en arrière | CGI art. 150-0 D, 11 ; BOI-RPPM-PVBMI-20-10-40 |
| Achats échelonnés | Gain = prix de cession − prix moyen pondéré × nombre de parts vendues | CGI art. 150-0 D, 3 |
| Formulaires | eToro ne fournit **pas d'IFU** (le récapitulatif fiscal des banques françaises) : calcul à faire soi-même. **2074** pour les plus et moins-values (report en 2042-C, cases 3VG/3VH) ; **2047** pour les revenus étrangers (crédit d'impôt en 8VL) ; **3916-3916 bis : un formulaire par compte à l'étranger**, donc au moins 2 (compte de trading eToro Europe Ltd à Chypre, compte EUR eToro Money à Malte). Amende de **1 500 € par compte non déclaré**. | impots.gouv (notice 3916, questions « comptes à l'étranger ») |
| Effet d'un rééquilibrage | Chaque vente en plus-value est imposée l'année même. **Rééquilibrer par les apports** (diriger les 140 € vers la poche sous-pondérée) ne déclenche aucun impôt ; vendre seulement si l'écart dépasse un seuil fixé d'avance. | — |

### 3.5 Coût du passage depuis le portefeuille actuel

Positions directes relevées le 2026-12-02, en EUR fiscal, nettes de la commission de clôture de 1 $ :

| Ligne | Investi ($) | P&L ($) | Coût (€) | Valeur (€) | **PV/MV fiscale (€)** |
|---|---|---|---|---|---|
| 0992.HK | 139,91 | −50,97 | 119,74 | 81,15 | −38,60 |
| BNP.PA (coté en EUR) | 300,00 | −59,98 | 258,71 | 220,35 | −38,36 |
| ERO | 60,00 | −21,57 | 51,44 | 34,54 | −16,90 |
| MU | 90,00 | −20,78 | 77,16 | 62,95 | −14,21 |
| EQT | 250,00 | −32,03 | 213,11 | 200,21 | −12,90 |
| PSX (4 lots, prix moyen pondéré) | 316,32 | −20,78 | 278,65 | 269,02 | −9,63 |
| NUTX | 80,00 | −10,91 | 68,59 | 62,83 | −5,76 |
| KMAR.OL (reçue à coût 0) | 0 | 1,76 | 0 | 0,70 | +0,70 |
| HRTG | 180,00 | −10,32 | 154,32 | 155,65 | +1,33 |
| CNC | 220,00 | −8,25 | 188,61 | 194,47 | +5,86 |
| CF | 251,39 | −0,54 | 214,30 | 230,55 | +16,26 |
| FMX | 280,00 | 10,21 | 240,05 | 266,87 | +26,82 |
| NEM | 200,00 | 28,23 | 175,05 | 209,68 | +34,62 |
| DRH | 220,00 | 35,16 | 188,61 | 234,53 | +45,91 |
| INCY | 250,00 | 52,55 | 213,11 | 278,26 | +65,15 |
| **Total** | **2 837,62** | **−108,22** | **2 441,47** | **2 501,76** | **+196,64 / −136,35 → net +60,29** |

SAGE CVR (ID 12219) vaut 0. **Point à retenir : −108 $ en USD donnent +60 € fiscalement**, parce que
l'EUR/USD est passé d'environ 1,17 à 1,08 depuis les achats. Le fisc raisonne en euros.

**Réalisé en 2026 à ce jour** (clôtures du 29/04 au 22/10, l'API n'en renvoie aucune avant) : −46,56 € en direct
et −5,35 € en copy, soit **−51,91 € net**.

| Calendrier de clôture | Impôt (PFU 31,4 %) |
|---|---|
| Tout clôturer en décembre 2026 | ≈ **3 €** |
| Pertes en 2026, gains en 2027 | ≈ 3 € (la perte nette de 2026 se reporte) |
| Gains en 2026, pertes en 2027 | ≈ **45 €** (à éviter : une perte ne se reporte jamais en arrière) |
| Tout clôturer en janvier 2027 | ≈ 3 € |

À cela s'ajoutent les **commissions de clôture : 18 × 1 $ ≈ 17 €** (≈ 0,7 % de la valeur) plus les spreads.
**Conclusion :** l'impôt ne doit pas guider la bascule (≈ 3 €). La seule règle : **ne jamais réaliser les gains
dans une année antérieure à celle des pertes**, donc tout clôturer d'un coup, en 2026 ou en 2027 indifféremment.
Réaliser des moins-values avant le 31/12 n'apporte rien : 2026 est déjà en perte nette et les pertes se
reportent 10 ans. Les gains et pertes du copy-trading (hors périmètre) entrent dans le **même calcul annuel**.

### 3.6 Poche « mariage » (fin 2028, en EUR)

Rendement à taux constants, de décembre 2026 à décembre 2028. Le €STR était de 2,444 % le 01/12/2026
(BCE) ; le Livret A est à 1,7 % du 01/08/2026 au 31/01/2027 (info.gouv, arrêté du 28/07/2026).

| Support | Brut sur 2 ans | **Net d'impôt sur 2 ans** | Risque de change | Liquidité | Commentaire |
|---|---|---|---|---|---|
| **XEON.DE** (€STR − 0,10 % ; jusqu'à €STR − 0,02 % si l'indice inclut +8,5 pb) | 4,7 à 4,9 % | **3,25 à 3,37 %** (PFU à la vente en 2028) | aucun | quotidienne, fractions, compte EUR | capitalisant, réplication par swap (risque de contrepartie encadré par UCITS) ; rendement qui suit la BCE |
| **Livret A / LDDS** (1,7 % ; révisé tous les 6 mois) | 3,43 % | **3,43 %** (exonéré) | aucun | immédiate | garanti par l'État, aucune déclaration ; plafonds 22 950 € et 12 000 € |
| LEP (2,5 %, sous conditions de revenus) | 5,06 % | **5,06 %** | aucun | immédiate | **le meilleur si l'investisseur y a droit** |
| Cash USD sur eToro (3 %, à activer) | 6,1 % en USD | 4,2 % en USD | **oui** (EUR/USD : environ ±11 % d'écart-type sur 2 ans) | immédiate | **inadapté** à une dépense en EUR |
| Solde EUR sur eToro (0 %) | 0 | 0 | aucun | immédiate | 1 220 € dorment aujourd'hui : manque à gagner ≈ 30 €/an |
| DBXP.DE / ERNE.L (obligations courtes) | ≈ comme XEON | ≈ comme XEON | aucun | parts entières, ordres au marché | aucun avantage sur XEON |

Avec un taux marginal de 0 % et l'option pour le barème, XEON ne serait imposé qu'à 18,6 %, soit
environ 2,0 %/an net, ce qui dépasse le Livret A.

**Retrait partiel fin 2028 :**
- Depuis XEON, l'impôt ≈ 31,4 % × gain ≈ 1,5 % du montant retiré (≈ 45 € pour 3 000 €).
- Depuis une ligne actions, l'impôt = 31,4 % × montant retiré × part de plus-value dans la valeur. Pour un retrait de 3 000 € :
  0 € si la ligne est au prix de revient, 94 € si la plus-value latente fait 10 % de la valeur, 188 € à 20 %, 283 € à 30 %.
  Les moins-values reportées (dont celles de 2026) s'imputent dessus.
- Le gain d'une vente faite en 2028 se déclare au printemps 2029.

### 3.7 Apports de 140 €/mois

Le circuit est le suivant : virement SEPA vers le compte EUR (gratuit), puis achat d'un ETF coté en EUR
(commission 0, conversion 0, spread ≈ 0,02-0,05 %).
- **Coût par apport ≈ 0,03 à 0,07 €.** Aucun frais fixe, donc **investir chaque mois** : regrouper par trimestre ne fait rien gagner.
- Exposition minimale de 10 $ par ordre, ce qui permet de répartir 140 € sur 2 ou 3 lignes.
- Si l'on passait au contraire par une carte vers le compte USD puis RSP : 1,1 % de conversion + 0,15 % de spread CFD, soit environ 1,8 € par apport, plus les frais de nuit éventuels.
- L'investissement récurrent eToro ne prend ni commission à l'ouverture ni frais de conversion sur le dépôt. Vérifier que les lignes Xetra y sont proposées.

### 3.8 Pour information : ce que changerait un PEA (non recommandé d'office)

- eToro ne propose pas de PEA ; il faudrait l'ouvrir chez un courtier français.
- Après 5 ans, les gains sont exonérés d'impôt sur le revenu ; seuls les prélèvements sociaux restent dus (18,6 % en 2026).
  Sur 10 ans à 7 %/an, cela représente ≈ 12 % du gain, soit environ 7 % du capital final.
- **Avant 5 ans, un retrait clôture le plan** et le gain est imposé au PFU : **inutile pour la poche mariage.**
- Pour la poche long terme : ETF « éligibles PEA » (souvent à réplication synthétique, sur MSCI World ou S&P 500), plafond 150 000 €.
  Ouvrir un PEA avec un petit versement fait démarrer le compteur des 5 ans.
- Un PEA impose aussi un second courtier et une seconde gestion. Ce choix relève de l'utilisateur.

---

## 4. Ce qui est robuste, fragile ou réfuté

- **Robuste** (lecture directe de l'API pour ce compte) :
  - RSP, SPY, VOO et les autres ETF US sont des **CFD** en achat ×1 ; les UCITS sont réels.
  - VWCE.DE, XDEW.DE, XEON.DE, SXR8.DE et EUNL.DE sont en EUR sur Xetra, avec fractions et ordres limite.
  - Les lignes aux IDs 103xxxx-104xxxx sont en parts entières et au marché seulement.
  - Le coût fiscal de la bascule est négligeable (≈ 3 €).
- **Robuste** (pages officielles) :
  - commission ETF nulle ; pas de frais d'inactivité ;
  - pas de conversion sur un actif en EUR payé par le compte EUR ;
  - PFU de 31,4 % en 2026 ; amende 3916 de 1 500 € par compte ;
  - Livret A à 1,7 % ; €STR à 2,44 %.
- **Fragile** :
  - frais de gestion marqués * (non revérifiés) ;
  - caractère capitalisant de XDEW (sources en désaccord) ;
  - devise de couverture de EUNA ;
  - frais de nuit exacts des CFD sur ETF (KID illisible en texte, page eToro en erreur 500) ;
  - absence de frais de change sur un actif EUR payé en USD (déduite d'un seul achat, BNP) ;
  - délai de paiement du 2778-DIV ;
  - historique 2026 qui commence au 29/04 (clôtures plus anciennes éventuellement absentes) ;
  - conversion au cours FRED de midi à New York plutôt qu'au cours eToro (écart de ±1 % sur chaque ligne).
- **Réfuté** :
  - l'hypothèse d'ADR-022/ADR-023 selon laquelle « RSP = actif réel détenu au comptant » est fausse pour ce compte ;
  - le taux de 30 % du cahier des charges est dépassé (31,4 % en 2026).

---

## 5. Recommandation pour CE profil (mise en œuvre uniquement ; l'allocation relève des agents 01 à 03)

1. **Ne pas acheter RSP ni aucun ETF américain** : ce sont des CFD. Si une exposition équipondérée est retenue,
   la prendre via **XDEW.DE (ID 10556)**. Pour une exposition « marché » simple, prendre **VWCE.DE (ID 15672)** en EUR.
   Les USD disponibles peuvent acheter VWRA.L (ID 16117) ou CSPX.L (ID 3434) sans conversion.
2. **Circuit des euros** : virements SEPA vers le compte EUR eToro, achats depuis le compte EUR, clôtures vers le compte EUR,
   retrait SEPA gratuit. Jamais de dépôt par carte vers le compte USD.
3. **Poche mariage** : **LEP si l'investisseur y a droit**, sinon **Livret A ou LDDS hors eToro**. C'est plus simple,
   exonéré, garanti, et le rendement net est égal ou supérieur à celui de XEON au taux actuel.
   Sur eToro, la meilleure option est **XEON.DE (ID 10559)**, achetée depuis le compte EUR, en particulier pour les
   1 220 € qui dorment aujourd'hui à 0 %. Éviter le cash USD rémunéré, à cause du risque de change.
4. **Bascule** : clôturer **toutes** les lignes directes **la même année civile** (fin décembre 2026 ou janvier 2027, c'est indifférent).
   Impôt ≈ 3 €, commissions ≈ 17 €. Ne pas vendre les lignes gagnantes en 2026 si les perdantes sont vendues en 2027.
5. **140 €/mois investis chaque mois**, en ETF capitalisants ; rééquilibrer **par les apports**, pas par des ventes.
6. **Déclarations** : 2 formulaires 3916 (eToro Europe et eToro Money), 2074, 2042-C et 2047 si des dividendes sont perçus.
   Tester l'option pour le barème si la tranche marginale est de 0 % ou 11 %. Conserver les relevés eToro, car il n'y a pas d'IFU.

**Confiance** : élevée sur la disponibilité et le caractère réel ou CFD (lu sur le compte), sur la règle du circuit EUR
et sur le coût négligeable de la bascule. Confiance moyenne sur les frais de gestion marqués *, sur la comparaison
XEON contre Livret A (qui dépend des taux BCE et du taux marginal) et sur les frais de nuit des CFD.

---

## 6. Limites

- Aucun conseil fiscal personnalisé. Taux marginal, revenus et droit au LEP inconnus. Dividendes 2026 non quantifiés
  (récapitulatif de compte eToro à exporter).
- Positions copy-trading ouvertes non analysées (hors périmètre), alors que leurs clôtures de 2026 à 2028 entreront dans le même calcul fiscal.
- Éligibilité, spreads et frais lus le 2026-12-02 ; eToro peut les modifier. **Vérifier dans la fenêtre d'ordre**
  la mention « réel » ou « CFD », la ligne des frais de conversion et l'absence de frais de nuit avant chaque premier achat.
- Base fiscale de KMAR.OL (reçue à coût 0, sans doute une scission) non reconstituée ; montant négligeable.
- Rendements de la poche mariage calculés à taux constants ; une baisse des taux BCE réduirait XEON et le Livret A
  (révisé en février et en août).

### Sources (consultées le 2026-12-02)
- eToro, frais : https://www.etoro.com/fr/trading/fees/ et https://www.etoro.com/trading/fees/
- eToro, conversion : https://www.etoro.com/fr/trading/fees/conversion
- eToro, comptes en devise locale : https://www.etoro.com/trading/currency-accounts/explained/
- eToro, intérêts sur le solde : https://www.etoro.com/investing/interest-on-balance/
- eToro, KID « CFD sur ETF » (26/12/2025) : https://www.etoro.com/wp-content/uploads/2026/07/FR-EU-CFD-ETF-Final-26.12.2025.pdf
- PFU 31,4 % : https://entreprendre.service-public.gouv.fr/actualites/A18796 (10/02/2026)
- Livret A 1,7 % : https://www.info.gouv.fr/actualite/augmentation-du-taux-du-livret-a-a-compter-du-1er-aout-2026
- 3916 : https://www.impots.gouv.fr/international-particulier/questions/je-viens-ou-je-reviens-en-france-et-je-ne-conserve-pas-dinterets
- Moins-values : https://bofip.impots.gouv.fr/bofip/2841-PGP.html (BOI-RPPM-PVBMI-20-10-40)
- 2778-DIV : https://www.impots.gouv.fr/sites/default/files/formulaires/2778-div-sd/2026/2778-div-sd_5389.pdf
- XDEW : https://www.justetf.com/en/etf-profile.html?isin=IE00BLNMYC90 ; VWCE : https://www.justetf.com/en-it/etf-profile.html?isin=IE00BK5BQT80
- €STR et taux de dépôt : API BCE data-api.ecb.europa.eu (séries EST et FM.DFR), 2026-12-02
