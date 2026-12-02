# 03 — Facteurs & satellite : rapport (2026-12-02)

> Statut : critères écrits AVANT tout calcul (section 1). Résultats ci-dessous.

## 1. Question et critères écrits d'avance

**Question.** Pour la poche actions de ce profil (≈ 4 100 $ + 140 €/mois, CTO français,
horizon 2-5 ans, drawdown max −25 %, dépense en EUR), une tilt factorielle ou un satellite
de sélection apporte-t-il quelque chose de démontré par rapport à un ETF indiciel large ?

**Dates de publication pré-enregistrées** (coupure in-sample / post-publication, à la
McLean-Pontiff) : value HML 1985 (Rosenberg-Reid-Lanstein), momentum 1993
(Jegadeesh-Titman), profitabilité RMW 2013 (Novy-Marx), investissement CMA 2004
(Titman-Wei-Xie), taille SMB 1981 (Banz), faible variance 2006 (Ang-Hodrick-Xing-Zhang).
Seconde coupure « vrai hors échantillon produit » : date de lancement de chaque ETF.

**Précision reçue avant tout calcul (même jour)** : mariage ≈ fin 2028 avec une partie
seulement du capital → deux poches. Ma question porte sur la **poche actions long terme**
(horizon 5-10 ans et plus, taille = une partie seulement des ≈ 4 100 $ + 140 €/mois).
Les critères C4/S3 ci-dessous sont donc évalués sur fenêtres glissantes de **5 et 10 ans**
(3 ans gardé en sensibilité). Changement fait avant d'avoir vu un seul résultat.

**Critères — tilt factorielle long-only (ETF) retenue seulement si TOUS :**
- C1 : excès long-only vs marché capi, net du surcoût de mise en œuvre, t ≥ 2 sur la
  période post-publication US ;
- C2 : même signe sur les marchés développés hors US / Europe 1990+ (réplication) ;
- C3 : significatif après correction multiple (Holm, sur toutes les variantes consignées) ;
- C4 : sur l'horizon de la poche (fenêtres glissantes de 5 et 10 ans), probabilité de
  faire moins bien que le marché < 40 % ;
- C5 : n'aggrave ni le drawdown maximal ni la CVaR 5 % en EUR ;
- C6 : historique réel de l'ETF depuis son lancement : estimation ponctuelle ≥ 0 vs
  l'indice capi correspondant.

**Critères — satellite 30 titres momentum 12-1 (ADR-022) retenu seulement si :**
- S1 : prime momentum long-only grandes capitalisations post-1993, nette de coûts
  réalistes, t ≥ 2 sur données sans biais de survivance (CRSP / Ken French) ;
- S2 : coût total eToro de CE satellite (commission par ligne, change, spread, impôt)
  inférieur à la moitié de la prime post-publication estimée ;
- S3 : sur 5 et 10 ans, probabilité de sous-performer le marché < 40 %.
Sinon : satellite rejeté.

**Critère — faible volatilité « pour tenir −25 % » :** pertinente seulement si le
proxy low-vol, en EUR, reste ≥ −25 % en 2000-02, 2008-09, 2020 et 2022, OU réduit
le drawdown d'au moins 1/3 vs le marché dans les 4 épisodes sans coûter plus de
1 pt/an de rendement sur longue période. Réduction < 1/3 ou dans < 4 épisodes →
« aide partielle, ne remplace pas l'allocation ».
