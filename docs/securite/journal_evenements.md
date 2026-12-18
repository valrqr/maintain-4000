# Journal des événements de MAINTAIN

Chaque erreur trouvée dans le projet est notée ici, comme un événement remonté dans un système de gestion de la sécurité : ce qui s'est passé, comment on l'a vu, pourquoi c'est arrivé, ce qui a été corrigé, et la barrière ajoutée pour que ça ne se reproduise pas.

Le principe est celui de la **Just Culture** : on cherche la faille du processus, pas un coupable. Un projet sans événement notifié n'est pas un projet sans erreur ; c'est un projet où personne ne les cherche.

| # | Date | Événement | Détection | Cause | Correction | Barrière ajoutée | Danger |
|---|---|---|---|---|---|---|---|
| E1 | 18/11/2026 | Date de version des données inventée dans le README (« version du 16/11/2026 ») | Relecture des sources | Date écrite de mémoire, pas tirée du fichier | Remplacée par la date réelle de téléchargement | Dates de données lues dans les fichiers | H9, H11 |
| E2 | 18/11/2026 | Post LinkedIn : trafic « trois fois plus dense » | Recalcul avant publication | Ordre de grandeur non vérifié | Corrigé en « 2,1 fois » | Tout chiffre publié vient d'un calcul | H9 |
| E3 | 25/11/2026 | Écart MAINTAIN / EUROCONTROL présenté « à 25 % près » | Relecture de l'auteur | Formulation plus favorable que les données | Reformulé : « juste au-dessus de la fourchette, légère surestimation probable » | Relecture du vocabulaire des conclusions | H10 |
| E4 | 02/12/2026 | Chapitre 2.1 : rôle du Point Merge mal décrit, et hypothèse « file d'attente » présentée comme une explication | Relecture de l'auteur | Hypothèse énoncée avant d'être testée | Rôle corrigé ; hypothèse testée et non confirmée (corrélation de Spearman −0,14 sur 75 aéroports) | Une hypothèse est testée avant d'être écrite | H10 |
| E5 | 02/12/2026 | Vocabulaire hors usage métier (« arcs » au lieu de « branches de séquencement ») | Relecture métier de l'auteur | Terme non vérifié | Remplacé par le terme d'usage | Relecture métier | H10 |
| E6 | 02/12/2026 | Piste 22 décrite comme « délaissée » | Retour d'expérience de l'auteur (13 ans à l'aéroport) | Interprétation : l'usage de la piste est dicté par le vent, pas par un choix | Reformulé | Relecture métier | H10 |
| E7 | 02/12/2026 | « 7 à 12 points » de progression des aéroports de province | Revue complète avant publication | Fourchette élargie par un aéroport non cité | Corrigé en « 10 à 12 points » | Chiffres tirés de la sortie du script | H9 |
| E8 | 02/12/2026 | Contradiction apparente entre deux figures (14 % et 27,8 % de descentes continues à Nice) | Doute de l'auteur avant publication | Deux définitions différentes (EUROCONTROL et DGAC) non signalées | Définition écrite sous la figure | Définition de chaque indicateur sous chaque figure | H8 |
| E9 | 14/12/2026 | La source de référence sur les remises de gaz (OpenSky 2019) ne voyait que 57 atterrissages à Nice sur l'année | Contrôle des volumes avant analyse | Finale au-dessus de la mer mal couverte par les récepteurs en 2019 | Changement de source (ADSB.lol 2025), testé sur un jour avant adoption | SPI-1 et SPI-2 : couverture quotidienne mesurée | H1 |
| E10 | 14/12/2026 | Faux positifs dans la détection des remises de gaz (hélicoptères, bombardier d'eau, calibration de l'ILS, avion posé puis reparti) | Revue visuelle de chaque cas | Règle de détection pensée pour les avions de ligne | Filtres ajoutés ; 7 candidats sur 30 écartés | Revue de 100 % des cas ; SPI-4 | H3 |
| E11 | 15/12/2026 | Archive d'un jour (03/09/2025) téléchargée incomplètement | Erreur de lecture signalée par le script | Téléchargement interrompu | Jour retéléchargé | Contrôle du nombre d'arrivées par jour (SPI-1) | H2 |
| E12 | 15/12/2026 | Chapitre 2.2 : décompte de la revue publié comme « 27 cas, 4 écartés » | Construction du fichier de revue (chapitre 2.3) | Décompte fait sur une version intermédiaire de la détection | Corrigé en « 30 candidats, 7 écartés » ; le taux publié (23 remises de gaz) ne change pas | Revue conservée dans un fichier (`revue_remises_de_gaz.csv`) | H9 |

**Ce que montre ce journal** : 12 événements en un mois, la plupart détectés avant publication. Deux ont conduit à reprendre une analyse entière (E4 : le chapitre 2.1 a été réécrit ; E9 : le chapitre 2.2 a changé de source), les autres ont corrigé un chiffre ou un mot. La barrière la plus efficace a été la plus simple : relire avant de publier, avec un regard métier.
