# 06 - Revue de risque pré-trade : bascule du compte eToro réel - 2026-12-03

Contrôle indépendant, lecture seule. Aucun ordre, aucun appel eToro, aucun POST /api/proposals.
Sources : BRIEF.md, 04_implementation/RAPPORT.md (lectures eToro du 2026-12-02), 01_allocation/RAPPORT.md,
backend/data/trade_journal.csv. Je n'ai pas pu relire eToro moi-même : tout ce qui vient du 12-02
doit être revérifié dans la fenêtre d'ordre avant exécution.

## 1. Verdict global : GO AVEC RÉSERVES

La cible (VWCE 80 % / XEON 20 %, apports en XEON) est cohérente avec 01_allocation (stratégie B) et
avec la mise en œuvre 04. Les réserves portent sur l'exécution, pas sur la cible.

## 2. Verdict par étape

| Étape | Verdict | Raison principale | Réserve |
|---|---|---|---|
| A. Clôturer toutes les actions directes | GO avec réserves | Impôt ≈ 3 € (net +60 € fiscal − 52 € déjà réalisés), commissions ≈ 18 $, tout en 2026 | 18 positions (15 lignes, PSX = 4 lots) + SAGE CVR (valeur 0), pas « ≈ 14 ». 0992.HK (HKEX fermée) et KMAR.OL (0,70 €) peuvent s'exécuter à part ; reste en 2026 si fait avant le 31/12. Relire positions et ordres en attente (données du 12-02 22:16 UTC, périmées) |
| B. Conversion USD → EUR | GO avec réserves | Une seule conversion ≈ 22-23 € (0,6 % de ≈ 3 750 €), moins chère que le report (voir §3) | Le tarif 0,6 % suppose le niveau Gold ; le compte est à ≈ 10 090 $, juste au seuil. Lire le taux affiché. Pas de conversion le week-end |
| C. Achat XEON.DE (ID 10559) ≈ 990 € | GO | Réel, fractions, EUR, spread 0,005 %, aucune conversion, finançable dès maintenant avec les 1 220 € EUR | Vérifier ISIN et libellé « réel » dans la fenêtre ; aucun SL/TP par défaut |
| D. Achat VWCE.DE (ID 15672) ≈ 3 970 € | GO avec réserves | Réel UCITS, capitalisant, 0,14 %, spread 0,035 %, compte EUR | ISIN IE00BK5BQT80 à contrôler (ligne Xetra, pas Milan ni VWRA.L). Exécuter 14:45-16:15 UTC. Lump sum non testé contre un échelonnement |
| E. 140 €/mois SEPA en XEON jusqu'à fin 2028 | GO avec réserves | Coût ≈ 0,03-0,07 € par apport, ordre ≥ 10 $ respecté, fractions nécessaires (1 part ≈ 150 €) | SEPA entrant gratuit et recurring Xetra disponible : à confirmer sur le 1er apport. Un « go » par ordre est requis s'il passe par Claude (§5) |
| F. Variante USD (VWRA.L 16117 / CSPX.L 3434) | NO-GO (CSPX) / GO avec réserves seulement si l'utilisateur tient à éviter la conversion (VWRA) | CSPX = S&P 500 seul, autre pari que l'étude. VWRA = même fonds que VWCE | Voir §3 |

## 3. Question ouverte : convertir les dollars ou acheter VWRA.L / CSPX.L en USD ?

Chiffres (EUR/USD 1,0837 du 12-02) : dollars à placer ≈ 4 086 $ ≈ 3 770 €. Cash EUR 1 220 €.
Besoin total ≈ 4 970 € : VWCE ≈ 3 970 €, XEON ≈ 990 €.

- Convertir : coût unique ≈ 0,6 % × 3 750 € ≈ 22,5 € (≈ 0,45 % du capital, ≈ 0,05 %/an sur 10 ans).
- Le « risque de change » n'est pas évité par VWRA : VWCE.DE et VWRA.L sont le même fonds (même ISIN).
  Le cours en EUR de VWCE suit déjà l'EUR/USD, donc l'exposition économique d'un investisseur en EUR est
  identique. Seule la devise de cotation change.
- VWRA reporte la conversion, il ne la supprime pas : il faudra convertir à la sortie, et la commission
  de 0,6 % portera alors sur une valeur plus grande (4 990 €·g contre 4 967 €·g pour VWCE si g > 1), plus un
  retrait depuis le compte USD (5 $, minimum 30 $). Convertir maintenant est donc légèrement moins cher
  dès que le rendement est positif ; le report ne gagne que la valeur-temps de 22 €, de l'ordre de 10 €.
- Coût continu de la voie USD : tout apport en EUR (140 €/mois, rebalancement par les apports après 2028)
  devrait être converti ou ne pourrait pas alimenter la ligne USD ; deux lignes d'un même fonds ; dollars
  mélangés au compte du copy-trading ; intérêts de 3 % sans usage.
- CSPX.L : réfuté. Il change l'allocation (S&P 500 au lieu du monde, pas de pays hors US) sans preuve
  d'avantage, et l'étude 01 a rejeté les ETF en USD (coût de conversion sans contrepartie).

**Recommandation : convertir en une seule opération, puis acheter VWCE.DE.** Alternative acceptable : acheter
VWCE.DE directement avec le solde USD ; la page 04 déduit l'absence de frais d'un seul achat (BNP.PA), ce
qui est fragile. Lire la ligne de conversion dans la fenêtre d'ordre : si elle affiche 0,6 %, le résultat est
le même ; si elle est cachée, préférer la conversion explicite, dont le taux est visible.

## 4. Vérifications demandées

| Contrôle | Résultat |
|---|---|
| Réel et non CFD | Lu le 12-02 (`eligibility`) : VWCE, XEON, VWRA, CSPX réels en achat ×1. À reconfirmer dans la fenêtre (mention « réel », pas de frais de nuit, pas de levier). Rappel : RSP/SPY/VOO sont des CFD, jamais à acheter |
| Fractions | Oui pour VWCE.DE et XEON.DE (ordres limite aussi). Nécessaire pour XEON à 140 € |
| IDs non ambigus | 15672 / 10559 sont ceux de 04, non revérifiés par moi. VWCE a plusieurs lignes (Xetra EUR, Milan EUR, Londres USD VWRA 16117) ; contrôler le symbole « .DE », la devise EUR et l'ISIN avant chaque premier ordre |
| Liquidité et spread | Spread relevé 0,035 % (VWCE) et 0,005 % (XEON). Ordres de 1 000 à 4 000 € : très loin de 1 % de l'ADTV (non mesuré ici). Spreads possiblement plus larges pour NUTX, HRTG, ERO à la vente : montants de 35 à 160 €, impact en centimes |
| Séance | Xetra 08:00-16:30 UTC en décembre. Les ETF actions mondiales sont plus nets après l'ouverture de New York : visée 14:45-16:15 UTC |
| Minimum par ordre | ≈ 10 $ d'exposition (04) ; tous les ordres du plan dépassent largement ce montant |
| SL cohérent | Aucun SL ni TP pour des ETF réels ×1 (un SL à −25 % contredirait le choix B). Vérifier qu'aucun SL par défaut n'est pré-rempli |
| Corrélation avec les positions OPEN du journal | `backend/data/trade_journal.csv` : 23 OPEN, tailles de type Alpaca paper (RSP × 326, etc.), donc le compte gelé, pas le compte réel. Sans objet pour le réel, mais VWCE est corrélé à ces lignes si elles sont comptées |
| Earnings < 5 j | Sans objet pour des ETF ; les lignes vendues ne sont plus concernées |
| Poids par nom et secteur | VWCE ≈ 80 % de la poche, diversifié (quelques milliers de titres ; plus gros titres de l'ordre de 4-5 % et technologie de l'ordre de 25 %, ordre de grandeur de mémoire, non vérifié). Aucun nom ne dépasse le plafond effectif |
| Fraîcheur des données | Positions et soldes du 12-02 22:16 UTC, spreads du 12-02 16:28 UTC. À relire le jour J |
| Règle TITAN ≥ 80 / wait-pullback | Non applicable (ETF sans score TITAN). Le plan abandonne volontairement la règle d'achat ; ADR-022/023 doivent être formellement révisés (ADR-024 à écrire) |

## 5. Cohérence avec la règle « go explicite par ordre »

- L'ancien « go sur liste complète » (ADR-023 : 13 clôtures + RSP) porte sur une autre liste, suspendue
  par le BRIEF, et RSP est un CFD. **Il ne couvre rien dans ce plan.**
- Il faut un nouveau « go » pour chacun des ≈ 21 ordres (18 clôtures, 1 conversion, 2 achats), idéalement donné
  sur la liste numérotée ci-dessous puis confirmé ligne par ligne. Les apports mensuels : soit un go par
  achat, soit l'investissement récurrent eToro configuré par l'utilisateur lui-même (hors Claude).
- Aucun accord d'un agent ne tient lieu de go de l'utilisateur.

## 6. Séquence, jour et heure

Principe : ventes d'abord, puis une conversion, puis achats. Les ETF Xetra n'ont besoin que d'euros ; les
ventes US ne se font que pendant la séance de New York (14:30-21:00 UTC). Fenêtre de chevauchement :
**14:45-16:15 UTC**, en évitant l'ouverture et la clôture. Le cours du jour J est inconnu : montants indicatifs.

- Jour : un jour ouvré sans événement majeur (le vendredi 04/12 est probablement jour de publication de
  l'emploi américain à 13:30 UTC : éviter ou attendre 15:00 UTC). Aujourd'hui, jeudi 03/12, il reste
  moins de deux heures de fenêtre à la lecture de ce rapport : 21 « go » en si peu de temps invitent à
  l'erreur. Rien ne presse : l'échéance fiscale est le 31/12.
- Option 1 (préférée si 2 h de disponibilité) : tout dans le même créneau 14:45-16:15 UTC.
- Option 2 : jour J ventes US (15:00-20:00 UTC), jour J+1 conversion à 14:45 UTC puis achats. Le surcoût est
  sans effet en espérance : une nuit d'USD inactif ≈ 1 €/jour de rendement d'opportunité (4 000 € à 7 %/an) et
  ≈ ±15 € d'écart de change à 1σ (0,4 %/nuit), sans biais.
- Risque principal du cash inactif : l'oubli (état à moitié exécuté). Règle : conversion et achats dans les
  24 h suivant la dernière vente.
- Le XEON ne dépend d'aucune vente : acheter ≈ 990 € dès le matin avec le cash EUR (Xetra, 08:30-16:00 UTC)
  retire du risque l'argent qui dort à 0 % et ne gêne rien si l'on s'arrête en cours de route.

## 7. Liste d'ordres ordonnée (montants approximatifs, données du 12-02)

| # | Ordre | Montant approx. | Fenêtre UTC |
|---|---|---|---|
| 0 | Contrôles (lecture) : positions, ordres en attente, soldes, EUR/USD, niveau Club, ISIN VWCE et XEON | - | avant |
| 1 | Achat XEON.DE (10559), limite = vendeur + 0,1 % | ≈ 990 € (cash EUR) | 08:30-16:00 |
| 2 | Clôture BNP.PA | ≈ 220 € | 08:00-16:30 |
| 3 | Clôture KMAR.OL (si exécutable) | ≈ 0,7 € | 08:00-15:20 |
| 4 | Clôtures US, 15 positions : INCY ≈ 278 €, PSX 4 lots ≈ 269 €, FMX ≈ 267 €, DRH ≈ 235 €, CF ≈ 231 €, EQT ≈ 200 €, CNC ≈ 194 €, HRTG ≈ 156 €, NEM ≈ 210 €, MU ≈ 63 €, NUTX ≈ 63 €, ERO ≈ 35 € | ≈ 2 200 € (≈ 2 400 $) | 14:45-20:00 |
| 5 | Clôture 0992.HK (ordre pour l'ouverture suivante, avant le 31/12) | ≈ 81 € (≈ 88 $) | 01:30-08:00 du jour suivant |
| 6 | Vérifier le solde USD, puis conversion USD → EUR en une seule opération | ≈ 4 080 $ → ≈ 3 745 € (frais ≈ 22,5 €) | 14:45-16:00 |
| 7 | Achat VWCE.DE (15672), limite = vendeur + 0,1 % | ≈ 3 970 € | 14:45-16:15 |
| 8 | Chaque mois jusqu'à fin 2028 : SEPA puis achat XEON.DE | 140 € (≈ 25 apports) | 08:30-16:00 |

Le montant de l'étape 5 (≈ 81 €) arrive après le reste : l'ajouter à l'achat suivant de XEON ; ne pas bloquer la
bascule dessus. SAGE CVR (valeur 0) : le laisser. Vérifier le solde EUR après l'étape 6 : il doit valoir
≈ 1 220 € − 990 € + 3 745 € ≈ 3 975 €.

## 8. Synthèse portefeuille (3 lignes)

1. Structure juste mais le compte total n'est pas couvert : le copy-trading (≈ 59 % du compte, hors périmètre) est
   probablement corrélé aux actions ; la probabilité de −25 % « du total » de 01 (≈ 4 %) ne vaut que pour la poche
   directe, et le risque réel du compte est plus élevé.
2. L'edge n'est pas démontré : ce plan remplace la sélection de titres par une exposition de marché (pas de
   prétention d'alpha) ; elle reste jusqu'à −40/−50 % de baisse (80 % actions : ≈ 4 % de chance de −50 % sur 10 ans, M1).
   La taille doit rester celle de la poche (≈ 5 000 €), sans renforcer sur un coup de cœur.
3. Fiscalité : tout clôturer dans la même année civile (impôt ≈ 3 €), deux formulaires 3916, 2074 ; conserver les relevés.
