# Agent 02 : preuves empiriques sur le copy-trading et la persistance des performances (2026-12-04)

## Résumé exécutif

1. **Persistance des gérants : faible. Verdict ROBUSTE.** Sur les données SPIVA 2025 sans biais du survivant, aucun fonds large-cap du top quartile 2021 n'y est resté jusqu'en 2025 (0 %). Seuls 4,5 % des fonds de la moitié haute y sont restés, alors que le hasard en donnerait 6,25 %. Carhart (1997), Fama-French (2010) et Barras-Scaillet-Wermers (2010) vont dans le même sens : la persistance s'explique par les facteurs et les frais, et la part de gérants « compétents » nets de frais est d'environ 0 %.
2. **Social trading : la performance passée prédit mal la suite. Verdict RÉFUTÉ pour une sélection naïve, FRAGILE en général.** Sur eToro (2011-2013), la performance des traders n'est pas corrélée dans le temps et la popularité n'est pas liée à la performance (Joseph et al. 2025). Acheter les meilleurs historiques fait perdre 79 % sur Wikifolio et 92 % sur Ayondo, et aucune stratégie n'a d'alpha positif après coûts (Dorfleitner et al. 2018).
3. **Incitations et risque. Verdict PLAUSIBLE.** Les leaders suivis vendent moins volontiers leurs positions perdantes (effet de disposition) : Pelster-Hofmann 2018, en différence de différences. Le copy-trading pousse à prendre trop de risques (Apesteguia et al. 2020). Les leaders à la traîne parient sur des actions « loterie » (Oehler-Schneider 2023). eToro rémunère les Popular Investors à environ 1,5 %/an de l'AUM copié, pas selon le gain des copieurs.
4. **Le calcul.** Un alpha de 5 %/an avec 15 % de tracking error exige **36 ans** pour atteindre t = 2, et **64 ans** avec 20 % de tracking error. Avec le seuil t = 3 recommandé contre la multiplicité des tests, il faut 81 ans et 144 ans.
5. **Les 4 traders (séries mensuelles eToro, en USD, comparées au MSCI World).** Leurs alphas vont de +8 à +17 %/an, avec t entre 1,4 et 2,4. Mais si l'on prend les 4 meilleurs parmi les 595 Popular Investors actifs **sans aucune compétence**, la chance seule donne en moyenne un alpha de +17 à +21 %/an et t entre 2,4 et 3,2. Leurs chiffres sont donc **indiscernables de la chance**. Verdict FRAGILE.
6. **Pas de persistance visible chez eux.** Pour 3 des 4 traders, l'alpha baisse fortement entre la première et la seconde moitié de l'historique. Robchamow passe de +15,5 % à −0,5 %, et FundManagerZech de +22,8 % à +5,7 %. **En 2026 (janvier à novembre), les 4 font moins bien que le MSCI World** : de −4,0 % à +6,8 % en USD contre +7,4 % pour l'indice.
7. **Conclusion pour la décision.** Rien ne démontre qu'une copie de ces 4 Popular Investors ait une espérance supérieure à un ETF monde de même risque. La littérature et leurs propres chiffres vont plutôt dans le sens contraire, une fois prises en compte la sélection après coup et les frictions de copie (positions plancher de 1 $, timing, conversion EUR/USD).

---

## 0. Méthode et hiérarchie des preuves

- **Niveau A** : article publié avec relecture par les pairs, ou base de données sans biais du survivant (CRSP via SPIVA).
- **Niveau B** : working paper ou prépublication (arXiv, SSRN), article publié dont je n'ai pas pu lire le texte intégral (seulement le résumé), ou résumé fait par un tiers sérieux (AAII).
- **Niveau C** : données brutes de la plateforme, extraites par l'API eToro en lecture seule le 2026-12-04, et mes propres calculs (scripts dans `calc/`).
- **Niveau D** : pages marketing eToro, blogs, mémoires d'étudiants. Je les **cite seulement pour les écarter** ou pour documenter un fait contractuel (frais, règles).

Les calculs (section 5) se reproduisent avec `calc/series.py`, `calc/analyze.py`, `calc/analyze2.py` et `calc/luck_simulation.py`. Les indices viennent de yfinance (mensuel, ajusté des dividendes) : URTH (MSCI World, USD), ACWI, SPY, QQQ, ITA, XLF, IWF, IWD, MTUM, EURUSD=X.

---

## 1. Études sur le social trading et le copy-trading

| # | Référence | Données | Résultat chiffré | Niveau |
|---|---|---|---|---|
| 1 | **Joseph, Riedl, Pentland, Moro (2025)**, *When Influence Misleads: Informational and Strategic Limits of Social Learning in Trading Networks*, arXiv:2507.01817 — [lien](https://arxiv.org/abs/2507.01817) | eToro, juin 2011 → nov. 2013, 87,9 M de trades ; fenêtre stable avr.→oct. 2013 ; 73 % des traders copient | ROI moyen des copieurs **−10,98 bps** par ordre, contre **+1,15 bps** pour les non-copieurs. Les trades copiés font **−61,24 bps**, contre −6,88 bps pour les trades faits soi-même. Corrélation popularité-performance : 0,11. « Past performance […] is not predictive of future performance. » Le choix de qui copier se fait surtout sur la **popularité**. | B (prépublication ; époque forex et levier, pas actions longues) |
| 2 | **Dorfleitner, Fischer, Lung, Willmertinger, Stang, Dietrich (2018)**, *To follow or not to follow*, Quarterly Review of Economics and Finance 70, 160-171 — [IDEAS](https://ideas.repec.org/a/eee/quaeco/v70y2018icp160-171.html), [résumé AAII](https://www.aaii.com/journal/article/returns-for-social-trading-platforms-are-negative) | Wikifolio et Ayondo, 2013-2016 | Investir dans les meilleurs rendements cumulés perd **−79 % en 29 mois** (Wikifolio) et **−92 % en 36 mois** (Ayondo). Avec un filtre de Sharpe, les pertes tombent à −13 % et −36 %. **Aucune stratégie n'a d'alpha positif significatif après coûts** (modèle de Carhart à 4 facteurs). Le nombre de suiveurs et le capital investi ne prédisent pas le rendement ; une activité de trading élevée prédit un rendement plus faible. | A |
| 3 | **Oehler, Horn, Wendt (2016)**, *Benefits from social trading? Empirical evidence for certificates on wikifolios*, International Review of Financial Analysis 46, 202-210 — [IDEAS](https://ideas.repec.org/a/eee/finana/v46y2016icp202-210.html) | 1 084 certificats Wikifolio émis en 2012-2013 | **En moyenne, pas de surperformance** du marché. Les meilleurs ont un excès de rendement **à court terme** seulement. | A |
| 4 | **Röder, Walter (2019)**, *What Drives Investment Flows into Social Trading Portfolios?*, Journal of Financial Research 42(2), 383-411 — [vLex](https://law-journals-books.vlex.com/vid/what-drives-investment-flows-855644904) | Plateforme européenne, depuis 2012 | Les flux suivent le **rendement brut passé**, pas l'alpha factoriel. La relation est convexe et concentrée sur les meilleurs : les suiveurs courent après le bruit. | A (résumé seulement) |
| 5 | **Pelster, Hofmann (2018)**, *About the fear of reputational loss: Social trading and the disposition effect*, Journal of Banking & Finance 94, 75-88 — [IDEAS](https://ideas.repec.org/a/eee/jbfina/v94y2018icp75-88.html) | Grande plateforme de social trading | Les leaders suivis vendent moins volontiers leurs positions perdantes (**effet de disposition plus fort**) que les non-suivis. **Devenir leader pour la première fois accentue cet effet** (différence de différences). Cause avancée : la peur de perdre ses suiveurs. | A |
| 6 | **Apesteguia, Oechssler, Weidenholzer (2020)**, *Copy Trading*, Management Science 66(12), 5608-5622 — [EconPapers](https://econpapers.repec.org/RePEc:inm:ormnsc:v:66:y:12:i:2020:p:5608-5622) | Expérience en laboratoire calquée sur eToro et ZuluTrade | Montrer le succès des autres **augmente la prise de risque**, et la possibilité de copier l'augmente encore : « copy trading leads to excessive risk taking ». | A (laboratoire : validité externe limitée) |
| 7 | **Oehler, Schneider (2023)**, *Social trading: do signal providers trigger gambling?*, Review of Managerial Science 17(4), 1269-1331 — [IDEAS](https://ideas.repec.org/a/spr/rvmgts/v17y2023i4d10.1007_s11846-022-00560-6.html) | Wikifolio | Les signal providers **sous-performants augmentent leur exposition aux actions « loterie »**, ce qui expose leurs suiveurs à des rendements de type loterie. | A |
| 8 | **Glaser, Risius (2018)**, *Effects of transparency: analyzing social biases on trader performance in social trading*, Journal of Information Technology 33(1), 19-30 — [lien](https://link.springer.com/article/10.1057/s41265-016-0028-0) | ZuluTrade | Le capital confié influence le comportement des traders (effet de disposition, ratio de gains) : la surveillance par les suiveurs **modifie** la stratégie copiée. | A (texte intégral non lu) |
| 9 | **Pan, Altshuler, Pentland (2012)**, cité dans [Tong & Preda, Cambridge 2025, ch. 25](https://doi.org/10.1017/9781009428118.029) | eToro 2011-2012 | Contre-exemple : les trades sociaux font mieux que les trades individuels, mais « not consistently optimal ». La référence est le trader forex moyen (perdant), pas un indice. | B |
| 10 | **Kromidha, Li (2019)**, *Determinants of leadership in online social trading*, Journal of Business Research — [lien](https://research.birmingham.ac.uk/en/publications/determinants-of-leadership-in-online-social-trading-a-signaling-t) | eToro | Ce sont les **signaux de crédibilité** (statut, profil), plus que la performance, qui font devenir leader. | A (résumé seulement) |

**Synthèse.** Aucune étude rigoureuse ne montre qu'un **copieur** d'eToro ou d'une plateforme comparable bat un indice de même risque après frais. Plusieurs montrent le contraire (2, 3, 1), et d'autres documentent des mécanismes qui dégradent la performance après l'arrivée des suiveurs (5, 6, 7, 8).

**Limite importante.** Les données eToro académiques datent de 2011-2013, quand la plateforme était surtout du forex à fort levier. Les 4 traders copiés font des actions sans levier ou presque (`leverage` « 98,6-100 % low », `long` 98-100 %, dans `data/account_and_traders_2026-12-04.json`). **Aucune étude académique publiée ne porte sur les Popular Investors « actions » d'eToro sur la période 2020-2026.** La transposition est donc PLAUSIBLE, pas démontrée.

Je n'ai trouvé **aucune étude indépendante** sur Darwinex ou ZuluTrade qui mesure l'écart entre leaders et copieurs avec des données appariées. Les chiffres qui circulent (« leaders +38,6 %, copieurs +9,4 % », « 97 % des leaders gagnants contre 43,6 % des copieurs ») viennent de blogs ou d'études auto-déclarées non vérifiables. Je les **écarte** (niveau D).

---

## 2. Persistance des gérants de fonds (littérature de référence)

| Référence | Résultat | Verdict |
|---|---|---|
| **Carhart (1997)**, *On Persistence in Mutual Fund Performance*, Journal of Finance 52(1), 57-82 — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v52y1997i1p57-82.html) | Données sans biais du survivant. Les facteurs communs (dont le momentum) et les frais expliquent presque toute la persistance. La seule persistance significative restante concerne les **pires** fonds. Les résultats « do not support the existence of skilled or informed mutual fund portfolio managers ». | ROBUSTE |
| **Choi, Zhao (2020)**, *Did Mutual Fund Return Persistence Persist?*, NBER WP 26707 — [lien](https://www.nber.org/papers/w26707) | Réplique Carhart sur 1963-1993. **Pas de persistance significative sur 1994-2018.** | ROBUSTE |
| **Fama, French (2010)**, *Luck versus Skill in the Cross-Section of Mutual Fund Returns*, Journal of Finance 65(5), 1915-1947 — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i5p1915-1947.html) | Par bootstrap : « few funds produce benchmark-adjusted expected returns sufficient to cover their costs ». Avant frais, il existe un peu de compétence dans les queues de distribution, dans les deux sens. | ROBUSTE |
| **Barras, Scaillet, Wermers (2010)**, *False Discoveries in Mutual Fund Performance*, Journal of Finance 65(1), 179-216 — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html) | Environ **75 % des fonds ont un alpha nul** net de frais. La part de fonds compétents, significative avant 1996, est **quasi nulle en 2006** (≈ 0,6 % dans l'article). Le contrôle des fausses découvertes est indispensable pour repérer les rares fonds persistants. | ROBUSTE |
| **Kosowski, Timmermann, Wermers, White (2006)**, Journal of Finance 61(6), 2551-2595 — [DOI](https://doi.org/10.1111/j.1540-6261.2006.01015.x) | Contrepoint : par bootstrap, une petite frange des fonds « growth » du décile supérieur a un alpha qui n'est pas dû au hasard. | ROBUSTE (mais une frange très étroite, impossible à identifier à l'avance pour un particulier) |
| **Berk, Green (2004)**, *Mutual Fund Flows and Performance in Rational Markets*, Journal of Political Economy 112(6), 1269-1295 — [DOI](https://doi.org/10.1086/424739) | Modèle : la compétence existe, mais les flux vont vers les gérants performants jusqu'à ce que les rendements décroissants avec la taille ramènent l'alpha **net pour l'investisseur** à environ 0. D'où pas de persistance, même avec de la compétence. Dans le cas eToro, la capacité d'un trader individuel est moins contrainte par la taille. En revanche, l'incitation à l'AUM (§3.3) et les effets de réputation (Pelster-Hofmann) jouent le même rôle d'érosion. | ROBUSTE (théorie confirmée empiriquement par Barras et al.) |
| **S&P DJI, U.S. Persistence Scorecard Year-End 2025** (Ganti, Di Gioia, Didio, Flaherty) — [PDF](https://www.spglobal.com/spdji/en/documents/spiva/persistence-scorecard-year-end-2025.pdf) | Base CRSP sans biais du survivant. Voir le détail ci-dessous. | ROBUSTE |

Détail du Persistence Scorecard 2025 :

- **Top quartile 2021 resté au top quartile chaque année jusqu'en 2025** : 0,00 % pour l'ensemble des fonds actions US (505 fonds), 0,00 % pour les large-cap (164), 2,42 % pour les small-cap. Dès 2023, il n'en restait que 0,40 % pour l'ensemble.
- **Moitié haute large-cap restée dans la moitié haute sur 5 ans** : 4,5 %, contre **6,25 % attendus sous hasard pur**. C'est pire que le hasard.
- Horizon de 3 ans, meilleur : 29 % du top quartile large-cap 2023 y est encore en 2025.
- **Matrice de transition sur 5 ans** (2015-2020 → 2020-2025, ensemble des fonds actions) : parmi les fonds du top quartile, **11,8 % y restent**, **31,2 % finissent dans le dernier quartile**, 9,8 % sont fusionnés ou liquidés et 21,6 % changent de style.
- Les fonds du **4e quartile** sont fusionnés ou liquidés à **23 %**, contre 10 % pour ceux du top quartile : la persistance existe **surtout chez les perdants**, comme chez Carhart.

**Ce qu'il faut en retenir pour le copy-trading.** Même chez des professionnels régulés, avec des données propres, le top quartile d'une période ne prédit pas le top quartile de la suivante au-delà du hasard sur 4-5 ans. Les Popular Investors ont des historiques **plus courts**, **plus volatils** et **sélectionnés par la plateforme** (§3). On n'a aucune raison d'attendre une meilleure persistance chez eux.

**Quelle durée d'historique faut-il ?** La règle standard (Grinold-Kahn) est t ≈ IR × √T, où IR = alpha / tracking error et T est en années, d'où T = (t / IR)². Bailey et López de Prado (2012, *The Sharpe Ratio Efficient Frontier*, Journal of Risk 15(2) — [IDEAS](https://ideas.repec.org/a/rsk/journ4/2223785.html)) donnent la « minimum track record length ». Elle **augmente** quand les rendements ont une asymétrie négative et des queues épaisses, ce qui est le cas de portefeuilles concentrés. Harvey, Liu et Zhu (2016, *…and the Cross-Section of Expected Returns*, Review of Financial Studies 29(1) — [DOI](https://doi.org/10.1093/rfs/hhv059)) recommandent un seuil **t > 3** dès que beaucoup de candidats ont été examinés. Application au §5.

---

## 3. Biais spécifiques à notre cas

### 3.1 Biais du survivant (ROBUSTE)

Brown, Goetzmann, Ibbotson et Ross (1992, *Survivorship Bias in Performance Studies*, Review of Financial Studies 5(4) — [DOI](https://doi.org/10.1093/rfs/5.4.553)) montrent qu'un échantillon de survivants crée une **fausse persistance**, même quand il n'y a aucune compétence. Sur eToro, l'API rankings recense **3 595 723 portefeuilles classés**, dont **595 Popular Investors actifs** (`GET /api/v2/portfolios/rankings?period=LastTwoYears&popularInvestor=true`, `totalItems`, 2026-12-04). Les PI qui ont échoué (pertes, perte du statut, arrêt) ne sont plus dans la vitrine. Les 4 traders copiés sont donc des **survivants d'un filtre de survie**.

### 3.2 Sélection après coup (ROBUSTE, chiffrée au §5.4)

Les 4 traders ont été choisis **après** leurs bons résultats, à partir d'un classement. C'est exactement le cas « top performer chasing » de Dorfleitner et al. (2018), qui produit −79 % et −92 %. C'est aussi le cas des flux qui suivent le rendement brut chez Röder et Walter (2019). Sans correction pour le nombre de candidats examinés, un t de 2 ne veut rien dire (§5.4).

### 3.3 Incitations eToro (le fait est ROBUSTE, l'effet sur le comportement est PLAUSIBLE)

- **Rémunération des Popular Investors** : environ **1,5 % par an de l'AUC** (montants copiés) pour les niveaux Elite et Elite Pro, versé chaque mois. Il y a des plafonds selon la région, par exemple 1,5 % jusqu'à 20-30 M$ puis 0,5 % au-delà ([page officielle](https://www.etoro.com/en/investing/popular-investor/), [guide des paiements](https://etoro.com/news-and-analysis/etoro-updates/pi-upgrade-and-payment-guide), pages non datées). La rémunération dépend de **l'argent attiré**, pas du gain des copieurs. Le PI est donc incité à maximiser la visibilité et la régularité apparente (mois positifs, faible risk score), pas l'alpha net du copieur. Le cadre est celui de Chevalier et Ellison (1997, Journal of Political Economy 105(6) — [DOI](https://doi.org/10.1086/516389)) et Brown, Harlow et Starks (1996, Journal of Finance 51(1) — [DOI](https://doi.org/10.1111/j.1540-6261.1996.tb05203.x)) : les gérants modulent leur risque selon l'incitation liée aux flux.
- **Classements et prise de risque** : Kirchler, Lindner et Weitzel (2018, *Rankings and Risk-Taking in the Finance Industry*, Journal of Finance 73(5), 2271-2302 — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:73:y:2018:i:5:p:2271-2302)) le montrent sur 657 professionnels : **les professionnels mal classés prennent plus de risque**. Sur eToro, les classements sont publics et en temps réel. Avec Oehler-Schneider (2023), cela donne un mécanisme crédible d'augmentation du risque après une mauvaise passe. Pour nos 4 traders, ce n'est pas mesuré.
- **eToro lui-même** est rémunéré sur l'activité (spreads, conversions, frais). Ses contenus « Popular Investors qui battent le marché » (par exemple « 62 % des PI battent le S&P 500 au T3 2020 », [eToro](https://etoro.com/news-and-analysis/copytrader/popular-investors-q3-2020)) sont du **marketing après coup, sans contrôle du survivant**. Niveau D, écarté.

### 3.4 Frais et frictions de copie (PLAUSIBLE, l'ampleur n'est pas mesurée ici)

- **Plancher de 1 $ par position copiée** : « Positions lower than this will not open » ([aide eToro](https://www.etoro.com/help/copy-trading-and-smart-portfolios/why-is-my-copy-not-aligned-after-automatic-reallocation-us/), [CopyTrader](https://www.etoro.com/trading/copytrader/), minimum de copie 200 $). Notre fichier `data/mirror_positions_2026-12-04.json` montre que :
  - la copie de **leandrool** compte **540 positions** pour environ 1 862 $ investis, soit une **médiane de 2,73 $** par position ; **228 positions font moins de 2 $** et 462 moins de 5 $ ;
  - pour petelu, robchamow et FundManagerZech, les médianes sont de 4,41 $, 5,17 $ et 9,96 $.

  Dès qu'une nouvelle position du trader représente moins de 1 $ à notre échelle, **elle n'est pas copiée**. Les petits renforcements et allègements créent donc un écart de suivi structurel avec la courbe publiée du trader.
- **Timing** : la copie démarre à notre date d'entrée et suit les ajouts et retraits du trader. Le « gain » public est time-weighted sur le compte du trader et ne correspond pas au parcours d'un copieur (Joseph et al. : −61 bps par trade copié).
- **Conversion de devises** : compte en USD, dépenses en EUR. eToro facture une conversion sur les dépôts et retraits non-USD (0,75 % à 3 % selon la source et le moyen de paiement ; [frais eToro](https://www.etoro.com/trading/fees/), [Wise](https://wise.com/gb/blog/etoro-review)). Le spread est inclus dans le prix d'exécution, et les dividendes et frais de garde suivent la structure eToro. L'ampleur nette pour nos copies **n'est pas mesurée ici** : c'est le rôle des agents qui ont l'historique des transactions.
- **Copy stop-loss** : il est réglé à 5 % pour leandrool et FundManagerZech (`copyStopLossPercentage`), alors que leurs pertes maximales historiques du sommet au creux sont de −21 % et −15 %. Ce réglage peut **couper la copie près d'un creux** et cristalliser une perte que le trader, lui, a récupérée. C'est une friction propre au copieur, invisible dans la courbe publiée.

---

## 4. Données publiques eToro

| Donnée | Valeur | Source | Lecture |
|---|---|---|---|
| Comptes CFD de particuliers perdants | **50 %** (communiqué de février 2026), 51 % (page AU), 52-55 % selon l'entité selon des tiers | [Communiqué eToro](https://www.etoro.com/news-and-analysis/press-releases/retail-investors-come-of-age-displaying-discipline-and-diversification/), [page AU](https://www.etoro.com/au/customer-service/) | Ce chiffre concerne les **CFD**, pas spécifiquement les copieurs. Pour référence, ESMA en 2018 : 74-89 % des comptes CFD perdants dans l'UE ([ESMA](https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors)). |
| Nombre de Popular Investors actifs | **595** | API rankings, 2026-12-04 | Taille minimale de l'univers où les 4 traders ont été choisis (§5.4). |
| Portefeuilles classés | **3 595 723** | API rankings, 2026-12-04 | L'univers non filtré est énorme : la chance seule produit des milliers de « stars ». |
| `copiersGain` des 4 traders | 0,00 % ; −0,44 % ; +0,06 % ; −0,32 %, contre des `gain` de +13 % à +98 % sur la même période | `data/account_and_traders_…json` | Ces valeurs proches de 0 % chez tous les traders, y compris le premier PI eToro (+42 % de gain, `copiersGain` −0,26 %), font penser à **une autre définition** que « gain moyen des copieurs sur la période ». **Non interprétable sans définition.** Verdict FRAGILE : ne pas s'en servir comme preuve dans un sens ou dans l'autre. |
| Performance des CopyPortfolios / Smart Portfolios contre indice | Aucune étude indépendante trouvée | Recherche web 2026-12-04 | Seulement du contenu eToro et un mémoire de licence (28 portefeuilles). **Non démontré.** |

**Définition des périodes (élucide en partie `_note_periods`)**

D'après la spécification OpenAPI de `getPortfoliosRankings` :

- `LastYear` = du 1er janvier de l'année précédente à la date de rafraîchissement, soit **2025-01-01 → 2026-12-04, environ 23 mois** ;
- `LastTwoYears` = « from January 1st two calendar years ago », soit 2024-01-01 en théorie ;
- `CurrYear` = depuis le 1er janvier.

**Les données observées ne suivent pas la définition de `LastTwoYears`.** Pour le premier PI, `firstActivity` = 2024-12-04 et `activeWeeks` = 105. En composant les gains mensuels, on retrouve `LastTwoYears` ≈ **24 mois glissants (déc. 2024 → déc. 2026)** :

- leandrool : 0,9869 × 1,2095 × 0,9554 − 1 = **+14,0 %**, contre 13,37 % publié ; la définition théorique donnerait +69,8 % ;
- petelu : environ +100 % contre 98,3 % publié ; la définition théorique donnerait +187 %.

`LastYear` correspond à peu près à « depuis le 1er janvier 2025 » (leandrool : +15,6 % calculé contre 16,2 % publié). Conséquence : `LastTwoYears` et `LastYear` se chevauchent à environ 95 %, ce qui explique les « incohérences » apparentes.

---

## 5. Calcul : significativité de l'alpha, appliquée aux 4 traders

### 5.1 Formule et tableau générique (ROBUSTE : c'est de l'arithmétique)

T (années) = (t × TE / α)², ce qui suppose des rendements i.i.d. et normaux. Avec des queues épaisses et une asymétrie négative, T est **plus long** (Bailey et López de Prado).

| α annuel | TE 10 % | TE 15 % | TE 20 % |
|---|---|---|---|
| 2 % | 100 ans (t=3 : 225) | 225 (506) | 400 (900) |
| 3 % | 44 (100) | 100 (225) | 178 (400) |
| **5 %** | 16 (36) | **36 (81)** | **64 (144)** |
| 10 % | 4 (9) | 9 (20) | 16 (36) |

Prenons un trader avec un **vrai** alpha de 5 % et 17 % de tracking error. Son t attendu vaut 0,42 après 2 ans, 0,66 après 5 ans, 0,75 après 6,5 ans et 0,93 après 10 ans. **Un vrai talent modeste est statistiquement invisible sur des horizons humains.** Un t supérieur à 2 sur 5-7 ans exige donc soit un alpha énorme (10 % ou plus), soit de la chance, soit un **risque factoriel mal mesuré** (secteur, style).

### 5.2 Mesures sur les 4 traders (niveau C)

Les données sont les gains mensuels publics de `GET /api/v1/user-info/people/{u}/gain`, en USD, nets des coûts **du trader** mais pas de ceux du copieur. Le premier mois (partiel) et décembre 2026 (partiel) sont exclus. Les gains annuels recomposés concordent à ±0,02 point avec les champs `yearly` (contrôle dans `calc/results.json`). La régression est un CAPM mensuel contre **URTH** (MSCI World, USD).

| Trader | Période | Mois | CAGR trader | CAGR MSCI World | Vol trader | β | α annuel | t(α) | Vol. résiduelle | IR | Années pour t=2 à cet IR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| leandrool | 2020-04 → 2026-11 | 80 | 28,4 % | 16,8 % | 21,5 % | 1,12 | **+8,6 %** | 1,63 | 13,0 % | 0,66 | 9,1 |
| FundManagerZech | 2016-05 → 2026-11 | 127 | 18,6 % | 12,3 % | 18,4 % | 0,42 | **+13,4 %** | 2,43 | 17,4 % | 0,77 | 6,7 |
| robchamow | 2020-07 → 2026-11 | 77 | 22,0 % | 14,3 % | 20,1 % | 0,94 | **+8,2 %** | 1,39 | 14,4 % | 0,57 | 12,3 |
| petelu | 2020-07 → 2026-11 | 77 | 32,9 % | 14,3 % | 26,5 % | 1,04 | **+17,0 %** | 1,92 | 21,6 % | 0,79 | 6,5 |

Remarques :

- **robchamow** a 11 mois à 0,00 % (juillet 2021 → mai 2022) : il était inactif ou en cash. Son historique actif est donc plus court que ses 77 mois.
- **Tests de robustesse** (`calc/analyze2.py`) :
  - contre QQQ, l'alpha de leandrool passe à +11,4 % (t 1,92), mais l'excès de rendement simple tombe à +6,0 %/an (t 1,01) ;
  - avec URTH + IWF/IWD (style croissance/valeur), leandrool garde +8,3 % (t 1,57) et robchamow +11,1 % (t 2,08) ;
  - avec URTH + ITA (aérospatial et défense, cohérent avec ses tags), petelu passe à **+15,2 % (t 1,77)**, avec un β défense de 0,41 : une partie de son rendement est un **pari sectoriel** (défense 2022-2025) ;
  - avec URTH + XLF, FundManagerZech reste à +13,4 % (t 2,43).
- **Aucun des 4 ne passe t > 3** (seuil de Harvey, Liu et Zhu). Un seul (FundManagerZech) dépasse t = 2, sur 10,6 ans.

### 5.3 Persistance chez eux-mêmes : moitié contre moitié, et 2026 hors échantillon

Alpha CAPM contre URTH sur chaque moitié de l'historique :

| Trader | 1re moitié | 2e moitié |
|---|---|---|
| leandrool | +11,5 % (t 1,77), 2020-04 → 2023-07 | **+5,6 % (t 0,65)** |
| FundManagerZech | +22,8 % (t 2,48), 2016-05 → 2021-07 | **+5,7 % (t 0,96)** |
| robchamow | +15,5 % (t 1,60) | **−0,5 % (t −0,08)** |
| petelu | +10,7 % (t 1,08) | +16,5 % (t 1,18), mais β passe de 0,72 à **1,69** |

Trois traders sur quatre voient leur alpha **diminuer nettement**. Pour petelu, la hausse s'accompagne d'un **β multiplié par plus de 2**. C'est cohérent avec Berk-Green (décroissance de l'alpha) et avec Apesteguia / Oehler-Schneider (montée du risque).

Rendements de 2026, de janvier à novembre (l'année qui a suivi des années 2023-2025 brillantes) :

| | USD | EUR |
|---|---|---|
| MSCI World (URTH) | +7,4 % | +15,4 % |
| leandrool | −4,0 % | +3,2 % |
| robchamow | −2,3 % | +5,0 % |
| petelu | −1,6 % | +5,8 % |
| FundManagerZech | +6,8 % | +14,7 % |

**Les 4 font moins bien que l'indice**, en USD comme en EUR. Le passage en EUR (+7,45 % de change, EURUSD 1,175 → 1,093) touche indice et traders de la même façon puisque tous sont en USD. Un an ne prouve rien à lui seul, mais c'est **l'inverse** de ce que prédirait une compétence persistante.

### 5.4 Quelle part est de la chance ? (simulation, `calc/luck_simulation.py`)

On simule N traders **sans aucune compétence** (alpha vrai = 0, vol résiduelle de 17 %/an, 77 mois), on garde les 4 meilleurs alphas, et on répète 2 000 fois.

| N candidats | Alpha moyen des 4 « meilleurs » (%/an) | t moyen | P(t max ≥ 2,4) |
|---|---|---|---|
| 100 | 16,8 / 14,4 / 13,0 / 12,1 | 2,57 / 2,19 / 1,96 / 1,77 | 61 % |
| **595 (PI actifs)** | **20,7 / 18,7 / 17,6 / 16,8** | **3,20 / 2,85 / 2,64 / 2,42** | 99,5 % |
| 3 000 | 23,8 / 22,0 / 21,1 / 20,4 | 3,70 / 3,36 / 3,15 / 2,93 | 100 % |

Les alphas observés (+8 à +17 %) et les t observés (1,4 à 2,4) sont **inférieurs** à ce que la chance seule produit chez les 4 meilleurs d'un univers de 595 PI sans talent. Ce calcul est même **favorable** aux traders : le vrai univers d'où ils ont émergé est plus grand, à cause des survivants absents (§3.1).

**Rétrécissement bayésien (illustratif).** Supposons, ce qui est généreux au vu de Barras et al., un a priori sur l'alpha vrai des traders de loi N(0, τ). L'alpha net de chance attendu est alors :

- avec τ = 3 %/an : leandrool **+2,3 %**, FundManagerZech **+3,2 %**, robchamow **+1,8 %**, petelu **+1,9 %** ;
- avec τ = 2 % : entre +0,9 % et +1,6 %.

Ces chiffres sont **avant** les frictions du copieur (§3.4), l'érosion de type Berk-Green et la prise de risque induite. Avec les ordres de grandeur du §3.4 (planchers de 1 $, timing, conversion), l'espérance nette par rapport à un ETF monde de même β est **proche de zéro, voire négative**. Ce dernier point est une estimation, NON DÉMONTRÉE.

---

## 6. Verdicts

| Affirmation | Verdict | Fondement principal |
|---|---|---|
| La performance passée relative d'un gérant ou trader prédit faiblement sa performance future au-delà de 1-3 ans | **ROBUSTE** | SPIVA 2025, Carhart 1997, Choi-Zhao 2020, Barras et al. 2010 |
| Copier les meilleurs historiques d'une plateforme sociale bat le marché après coûts | **RÉFUTÉ** (sélection naïve) / non démontré (sélection sophistiquée) | Dorfleitner et al. 2018, Oehler et al. 2016, Joseph et al. 2025 |
| Les copieurs font moins bien que les leaders copiés (timing, frictions) | **PLAUSIBLE** | Joseph et al. (−61 contre −7 bps, époque forex) ; planchers de 1 $ observés dans nos données ; pas de mesure appariée récente |
| Devenir populaire ou être classé modifie le comportement (risque, effet de disposition) au détriment des suiveurs | **PLAUSIBLE** | Pelster-Hofmann 2018 (différence de différences), Apesteguia et al. 2020 (laboratoire), Oehler-Schneider 2023, Kirchler et al. 2018 ; non mesuré pour nos 4 traders (sauf le β de petelu ×2,3) |
| Les incitations eToro sont indexées sur l'AUM, pas sur le gain des copieurs | **ROBUSTE** (fait contractuel) | Page du programme PI |
| Un alpha de 5 %/an avec 15-20 % de TE exige 36-64 ans pour t = 2 | **ROBUSTE** | Arithmétique, Grinold-Kahn, Bailey-López de Prado |
| L'alpha des 4 traders traduit une compétence durable | **FRAGILE** | t de 1,4 à 2,4 (< t de chance de 2,4 à 3,2 pour N = 595), décroissance entre moitiés pour 3/4, sous-performance 2026 pour 4/4, pari sectoriel chez petelu |
| Copier ces 4 PI a une espérance supérieure à un ETF monde de même risque | **NON DÉMONTRÉ ; le poids des preuves va contre** (FRAGILE pour l'hypothèse favorable) | Ensemble des sections 1 à 5 |

---

## 7. Ce qui n'est PAS démontré, et les limites de ce rapport

- **Aucune étude académique publiée** ne porte sur les Popular Investors actions et sans levier d'eToro en 2020-2026. La transposition des résultats Wikifolio/Ayondo (2013-2016) et eToro forex (2011-2013) est un raisonnement par analogie.
- Mes régressions utilisent la courbe **publiée du trader**, pas celle de nos copies. L'écart réel entre trader et copie (frais, planchers, timing, copy stop-loss) n'est pas quantifié ici. Il faut l'historique des transactions (`get-my-trading-history`) et la note `_note_pnl` (écart de −477 $ contre +651 $ entre la somme des positions et le résumé).
- Les gains eToro sont calculés par eToro (méthode time-weighted, documentation partielle). Je n'ai pas pu vérifier l'inclusion exacte des dividendes et des frais de détention.
- Les modèles factoriels sont rudimentaires : des ETF comme proxys, pas de Fama-French 5 facteurs ni de facteurs locaux UE. Un alpha résiduel de type « style » reste possible. Cela renforcerait la conclusion, car le vrai alpha serait encore plus faible.
- Hypothèses de la simulation de chance : rendements i.i.d. normaux, vol résiduelle homogène de 17 %. Les queues épaisses et l'hétérogénéité de la vol **augmentent** les maxima dus à la chance, donc la conclusion est conservatrice.
- Certaines sources n'ont été lues qu'en résumé : Röder-Walter, Glaser-Risius, Kromidha-Li, et le chiffre de 0,6 % de Barras et al., qui vient de l'article et non de la page IDEAS. Joseph et al. est une **prépublication** non relue.
- Le contenu du champ `copiersGain` est inconnu (§4) ; je ne l'ai pas utilisé comme preuve.

---

## 8. Les références les plus importantes

1. **S&P Dow Jones Indices (2026), U.S. Persistence Scorecard Year-End 2025** : 0 % de persistance du top quartile sur 5 ans, 4,5 % de la moitié haute contre 6,25 % sous hasard. [PDF](https://www.spglobal.com/spdji/en/documents/spiva/persistence-scorecard-year-end-2025.pdf)
2. **Dorfleitner et al. (2018), Quarterly Review of Economics and Finance 70**, *To follow or not to follow* : acheter les meilleurs historiques perd −79 % (Wikifolio) et −92 % (Ayondo), et il n'y a aucun alpha après coûts. [IDEAS](https://ideas.repec.org/a/eee/quaeco/v70y2018icp160-171.html)
3. **Joseph, Riedl, Pentland, Moro (2025), arXiv:2507.01817** : sur eToro, la popularité n'est pas liée à la performance, la performance n'est pas persistante, les trades copiés font −61 bps. [arXiv](https://arxiv.org/abs/2507.01817)
4. **Barras, Scaillet, Wermers (2010), Journal of Finance 65(1)**, *False Discoveries* : 75 % des fonds ont un alpha nul, les fonds compétents sont devenus quasi inexistants, et il faut contrôler les fausses découvertes. [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html)
5. **Pelster, Hofmann (2018), Journal of Banking & Finance 94** : devenir leader accentue l'effet de disposition (différence de différences). Avec **Apesteguia et al. (2020), Management Science 66(12)** : le copy-trading induit une prise de risque excessive. [JBF](https://ideas.repec.org/a/eee/jbfina/v94y2018icp75-88.html) · [MS](https://econpapers.repec.org/RePEc:inm:ormnsc:v:66:y:12:i:2020:p:5608-5622)

Références complémentaires :

- Carhart (1997), JF 52(1) — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v52y1997i1p57-82.html)
- Fama, French (2010), JF 65(5) — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i5p1915-1947.html)
- Berk, Green (2004), JPE 112(6) — [DOI](https://doi.org/10.1086/424739)
- Kosowski et al. (2006), JF 61(6) — [DOI](https://doi.org/10.1111/j.1540-6261.2006.01015.x)
- Choi, Zhao (2020), NBER w26707 — [lien](https://www.nber.org/papers/w26707)
- Oehler, Horn, Wendt (2016), IRFA 46 — [IDEAS](https://ideas.repec.org/a/eee/finana/v46y2016icp202-210.html)
- Oehler, Schneider (2023), RMS 17(4) — [IDEAS](https://ideas.repec.org/a/spr/rvmgts/v17y2023i4d10.1007_s11846-022-00560-6.html)
- Röder, Walter (2019), JFR 42(2)
- Kirchler, Lindner, Weitzel (2018), JF 73(5) — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:73:y:2018:i:5:p:2271-2302)
- Barber, Lee, Liu, Odean (2014), *The cross-section of speculator skill*, JFM 18 : moins de 1 % des day traders sont rentables de façon prévisible — [IDEAS](https://ideas.repec.org/a/eee/finmar/v18y2014icp1-24.html)
- Brown, Goetzmann, Ibbotson, Ross (1992), RFS 5(4) — [DOI](https://doi.org/10.1093/rfs/5.4.553)
- Harvey, Liu, Zhu (2016), RFS 29(1) — [DOI](https://doi.org/10.1093/rfs/hhv059)
- Bailey, López de Prado (2012), Journal of Risk 15(2) — [IDEAS](https://ideas.repec.org/a/rsk/journ4/2223785.html)
- Tong, Preda (2025), *Trading on Social Trading Platforms*, Cambridge UP, ch. 25 — [DOI](https://doi.org/10.1017/9781009428118.029)
