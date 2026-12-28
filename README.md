<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/logo_maintain_dark.png">
    <img src="docs/img/logo_maintain.png" alt="MAINTAIN" width="520">
  </picture>
</p>

# MAINTAIN : les paliers en descente vers Nice Côte d'Azur (LFMN)

> *« Descend and maintain 4000 feet »* : chaque palier imposé en descente se paie en carburant.

**Combien de carburant et de CO₂ coûtent les paliers pendant la descente vers Nice ?**

Une descente continue (CDO) se fait presque moteurs au ralenti. Un avion qui vole en palier pendant sa descente doit au contraire remettre de la poussée : chaque palier a donc un coût en carburant. À partir de données ADS-B publiques (OpenSky Network), ce projet reconstruit les arrivées à Nice, détecte leurs paliers et estime le carburant et le CO₂ en jeu.

> **Pourquoi Nice ?** J'ai travaillé aux opérations piste de l'aéroport Nice Côte d'Azur. J'ai vu ces pratiques depuis le tarmac, et je les mesure ici dans la donnée.

## Résultats

Données : **385 arrivées** à Nice collectées du 14 au 17 novembre 2026 (près de 3 jours, aucune heure sans données), dont 319 en piste 04, 28 en piste 22 et 38 dont la piste n'a pas pu être identifiée. **427 paliers** détectés.

| Constat | Chiffre |
|---|---|
| Paliers dont le carburant est estimé (types couverts par OpenAP) | 235, soit ≈ 14,4 t de carburant et ≈ 45,7 t de CO₂ en jeu |
| Concentration | 35 % des paliers concentrent 80 % de ce carburant |
| Altitude | 63 % des paliers se situent entre 3 000 et 4 499 ft |
| Trafic | Aux heures calmes (1 à 3 arrivées/h), 33 % des arrivées font un palier ; dès 4 arrivées/h, c'est 76 % |
| Alignement (piste 04) | Dispersion des trajectoires : 82° à 60 km, 62° à 40 km, 18° à 20 km, 9° à 10 km |

**Ce que ça suggère.** Les paliers se concentrent au-dessus de la mer, au sud-ouest de l'aéroport, dans l'anneau de 20 à 40 km où les arrivées sont mises en file avant l'axe final de la piste 04. Ils sont rares quand le ciel est calme et deviennent la norme dès que le trafic monte : ils semblent surtout liés à la mise en séquence par le contrôle aérien. L'étalement entre 3 000 et 4 500 ft est cohérent avec un palier de procédure autour de 4 000 ft : les altitudes sont des altitudes pression (1013 hPa), qui se décalent de quelques centaines de pieds selon la pression atmosphérique du jour. En piste 22, la carte montre le schéma inverse : les arrivées convergent vers un point en mer au sud-est, au large de Monaco, puis longent la côte jusqu'à l'aéroport, et leurs paliers se font là aussi sur les branches menant à ce point (28 arrivées seulement : lecture indicative). Ces lectures restent à confirmer avec les cartes d'approche officielles.


<p align="center"><img src="docs/img/fig1_exemple_arrivee.png" width="720" alt="Une arrivée réelle à Nice avec son palier en descente"></p>

<p align="center"><img src="docs/img/fig2_concentration.png" width="720" alt="Concentration du carburant en jeu sur les paliers les plus coûteux"></p>

<p align="center"><img src="docs/img/fig3_altitudes.png" width="720" alt="Répartition des paliers par altitude"></p>

<p align="center"><img src="docs/img/fig4_carte_approches.png" width="720" alt="Carte des trajectoires d'arrivée à Nice, paliers surlignés"></p>

<p align="center"><img src="docs/img/fig4b_pistes.png" width="900" alt="Arrivées en piste 04 et en piste 22 comparées sur deux cartes"></p>

<p align="center"><img src="docs/img/fig5_trafic.png" width="720" alt="Part des arrivées avec palier selon le nombre d'arrivées dans la même heure"></p>

## Chapitre 2 : Nice face à l'Europe

EUROCONTROL publie gratuitement, pour plus de 250 aéroports européens, ses propres indicateurs de paliers en descente, calculés sur les trajectoires radar avec le même seuil que MAINTAIN : 300 ft/min. Ces données officielles permettent de situer Nice et de valider la méthode ADS-B.

| Constat (2025, 84 aéroports d'au moins 30 000 arrivées) | Nice |
|---|---|
| Temps en palier sous 7 000 ft, par arrivée | **124 s, 3ᵉ sur 84**, derrière Istanbul et Paris-CDG |
| Temps en palier total en descente, par arrivée | 209 s, 13ᵉ sur 84 |
| Arrivées en descente continue | 14 % (26 % à Amsterdam, 32 % à Barcelone) |
| Temps additionnel en approche (ASMA) | 3,9 min par arrivée, 8ᵉ sur 71 |
| Roulage additionnel au départ | 3,0 min par départ, 51ᵉ sur 70 |
| CO₂ attribué aux paliers en descente | ≈ 8 000 t sur l'année |

<p align="center"><img src="docs/img/fig6_europe_classement.png" width="720" alt="Classement européen du temps en palier sous 7 000 ft par arrivée"></p>

**L'effet du trafic, confirmé sur 8 ans.** Mois par mois, le temps en palier par arrivée à Nice suit le nombre d'arrivées (corrélation de 0,93 hors Covid) : 169 s en novembre 2025, 262 s en juillet 2025, avec 2,1 fois plus d'arrivées. C'est à l'échelle de la saison ce que MAINTAIN observe à l'échelle de l'heure.

<p align="center"><img src="docs/img/fig7_trafic_mensuel.png" width="720" alt="Temps en palier par arrivée selon le nombre d'arrivées mensuelles à Nice"></p>

**MAINTAIN face à l'indicateur officiel.**

| Par arrivée | MAINTAIN (ADS-B, 3 jours de nov. 2026, 80 km) | EUROCONTROL (radar, mois entiers, 200 NM) |
|---|---|---|
| Temps en palier total | 146 s | 169 s (nov. 2025) |
| Dont sous 7 000 ft | 135 s | 90 à 127 s (octobre et novembre, 2024 à 2026) |

Avec des données publiques et gratuites, MAINTAIN mesure 135 s de palier sous 7 000 ft par arrivée, juste au-dessus de la fourchette d'EUROCONTROL (90 à 127 s selon les mois d'automne) : même ordre de grandeur, avec une légère surestimation probable. Elle viendrait surtout de la résolution (un point toutes les 25 s, qui compte chaque palier par tranches), mais aussi de la période (3 jours contre des mois entiers) et de règles de découpage voisines, pas identiques. Le total est plus bas car MAINTAIN n'observe que 80 km autour de Nice : l'essentiel des paliers se joue pourtant déjà dans cette zone.

*Source : [EUROCONTROL, Performance Review Unit](https://ansperformance.eu/), fichiers « Vertical Flight Efficiency », « ASMA Additional Time » et « Taxi-Out Additional Time », téléchargés le 18/11/2026 depuis le [portail de données](https://aiu-portal.netlify.app/data).*

## Chapitre 2.1 : qui fait mieux que Nice, et comment ?

Les chapitres précédents montrent où et quand les avions font des paliers à Nice. Celui-ci cherche, chez les autres, ce qui permet d'en faire moins.

### En France : Nice est le seul aéroport de province à reculer

Avec le même prestataire de navigation (DSNA), les mêmes règles et des procédures de descente continue publiées partout, Nice est passée de 30,9 % à 27,8 % d'arrivées en descente continue depuis le FL75 entre 2019 et 2025, tandis que Lyon, Toulouse, Nantes ou Bordeaux gagnaient 10 à 12 points.

<p align="center"><img src="docs/img/fig8_dgac_cdo.png" width="720" alt="Descente continue depuis le FL75 dans les aéroports français, 2019 et 2025"></p>

Les procédures existent donc à Nice : l'enjeu est leur taux d'utilisation. Le relief, la mer et la concentration du trafic jouent sans doute, mais d'autres aéroports contraints progressent.

### Ce qui marche : des routes fixes jusqu'à l'ILS (Orly)

À Orly, la DSNA a lancé le projet « PBN to ILS » : des routes satellitaires fixes qui conduisent jusqu'à l'atterrissage aux instruments, pour que le pilote connaisse à l'avance la distance restante et puisse planifier sa descente. L'objectif annoncé est de porter le taux de descente continue de 51 % à 100 % en configuration face à l'ouest, à partir du printemps 2025. Dans les données d'EUROCONTROL, le palier sous 7 000 ft par arrivée y passe de 109 s (2019) à 76 s (2025), à trafic comparable, et la part DGAC de descentes continues de 30,1 % à 40,4 %. La baisse a toutefois commencé avant ce projet (76 s dès 2024) : les données ne permettent pas de l'attribuer à une mesure précise.

C'est exactement la zone du palier de 4 000 ft que MAINTAIN mesure à Nice. Mais la recette n'est pas directement transposable : à Nice, l'ILS ne dessert que la piste 04, alors que les atterrissages en piste 22, dont l'usage est dicté par le vent, sont nettement plus fréquents qu'il y a une dizaine d'années, et son axe survole le Cap d'Antibes, où les riverains se plaignent régulièrement du bruit *(retour d'expérience de l'auteur, ancien coordinateur des opérations à l'aéroport)*.

### Le même outil, des résultats opposés (Point Merge)

<p align="center"><img src="docs/img/fig9_point_merge.png" width="720" alt="Part des descentes continues à Oslo, Dublin, Lisbonne et Nice"></p>

Le Point Merge a été conçu par EUROCONTROL pour faciliter des arrivées plus vertes, descente continue comprise. Oslo l'utilise depuis 2011 avec 57 % de descentes continues. À Lisbonne, sa mise en service en mai 2024 s'est accompagnée d'une rupture nette, alors que Porto et Faro, dans le même pays, ne bougeaient pas :

| Juin à octobre, par arrivée | Lisbonne 2023 | Lisbonne 2025 | Porto 2023 → 2025 | Faro 2023 → 2025 |
|---|---|---|---|---|
| Temps en palier en descente | 64 s | **146 s** | 86 → 90 s | 38 → 41 s |
| Dont sous 7 000 ft | 41 s | 65 s | 26 → 26 s | 21 → 19 s |
| Arrivées en descente continue | 51 % | **28 %** | 45 → 46 % | 61 → 62 % |

Ces données montrent une rupture, pas sa cause : la conception des branches de séquencement (les *sequencing legs*, sur lesquelles les avions attendent avant le point de convergence), les contraintes de l'espace aérien portugais ou d'autres changements de 2024 peuvent jouer. Une hypothèse simple (« les branches de séquencement créent des paliers quand la file d'attente est longue ») a été testée sur 75 aéroports et n'est pas confirmée : le temps additionnel en approche n'explique pas la part de descentes continues (corrélation de rang de −0,14).

### Une amélioration à vérifier : Luton

Après la refonte de ses routes d'arrivée en 2022, Luton a vu son palier sous 7 000 ft passer de 131 s à 71 s par arrivée entre 2019 et 2025, mais son palier total est resté stable (290 → 299 s). Une partie des paliers est donc montée plus haut, ce que l'indicateur sous 7 000 ft ne montre pas à lui seul.

### Ce que ça suggère pour Nice

1. **Les procédures existent, leur usage recule** : le premier levier est opérationnel et se discute avec le contrôle et les compagnies.
2. **Des routes fixes jusqu'à la finale**, comme à Orly, visent précisément le palier de 4 000 ft. À Nice, elles devraient s'appuyer sur des approches satellitaires plutôt que sur l'ILS : des segments courbes (RNP avec virages RF) pourraient contourner le Cap d'Antibes en configuration 04 et guider la finale en configuration 22, aujourd'hui terminée à vue. C'est une piste à étudier, pas une solution validée.
3. **Un Point Merge n'est pas une garantie** : sa conception compte autant que l'outil.

*Note : la DGAC compte les descentes continues depuis le FL75, EUROCONTROL sur toute la descente dans un rayon de 200 NM ; les deux taux ne se comparent pas entre eux.*

*Sources : [DGAC, descentes continues sur les grands aéroports français](https://www.ecologie.gouv.fr/politiques-publiques/mise-oeuvre-procedures-descente-continue-grands-aeroports-france) (lu le 30/11/2026) ; DSNA, [concertation sur les descentes continues à Orly](https://www.consultations-publiques.developpement-durable.gouv.fr/IMG/pdf/rapport_bilan_concertation_pbn_to_ils_orly.pdf) et [avis de la commission d'enquête](https://www.consultations-publiques.developpement-durable.gouv.fr/IMG/pdf/avis_enquete_descente_douce_orly.pdf) ; [Linköping University, Point Merge à Oslo (ATM2023)](https://itn-web.it.liu.se/~tatpo46/pps/ATM2023.pdf) ; [NAV Portugal, Point Merge à Lisbonne](https://www.eurocontrol.int/sites/default/files/2026-06/03-point-merge-lisbon.pdf) ; [EUROCONTROL, Performance Review Unit](https://ansperformance.eu/).*

## Chapitre 2.2 : « Go around, maintain 3000 ft »

Quand une approche est interrompue à Nice, l'instruction du contrôleur se termine par : *« maintain 3000 ft »*. Les chapitres précédents mesuraient les paliers subis pendant la descente ; celui-ci regarde ceux qu'impose la sécurité.

> **L'objectif n'est jamais d'avoir moins de remises de gaz, mais d'avoir moins de raisons d'en faire.** Une remise de gaz est une barrière de sécurité : selon la Flight Safety Foundation, l'absence de décision de remise de gaz est la première cause des sorties de piste.

### Trouver une source qui voit Nice

Le jeu de données ouvert de référence sur les remises de gaz (OpenSky, 2019, publié sur Zenodo) ne compte que **57 atterrissages à Nice sur toute l'année**, aucun en piste 22 : la finale, au-dessus de la mer, était alors mal couverte par ses récepteurs. Ce chapitre utilise donc l'historique d'**ADSB.lol** (réseau communautaire, licence ODbL), qui agrège aussi des récepteurs italiens et côtiers.

- **Échantillon** : 30 jours de 2025, un tous les 12 jours, soit **6 151 arrivées**.
- **Couverture** : 97 % des arrivées IFR comptées par EUROCONTROL les mêmes jours (75 % au plus bas, le 11 février).
- **Détection** : après un premier passage bas en finale, l'avion remonte de plus de 800 ft avant de toucher la piste. Sur 30 candidats, 7 ont été écartés après examen de chaque trace : 4 passages d'hélicoptères, 1 bombardier d'eau, 1 vol de calibration de l'ILS et 1 avion posé puis reparti (voir la [revue des cas](docs/securite/revue_remises_de_gaz.csv)). Les **23 remises de gaz** retenues montrent toutes le même profil : montée, palier à 3 000 ft, tour de piste, nouvelle approche.

<p align="center"><img src="docs/img/fig10_remise_de_gaz.png" width="720" alt="Profil d'altitude d'une remise de gaz à Nice, avec le palier à 3000 ft"></p>

### Un taux dans la moyenne, une piste à part

<p align="center"><img src="docs/img/fig11_taux_par_piste.png" width="720" alt="Taux de remises de gaz par piste à Nice"></p>

| Pour 1 000 arrivées | Taux | Intervalle à 95 % | Remises de gaz / arrivées |
|---|---|---|---|
| Nice, toutes pistes | **3,7** | 2,4 à 5,6 | 23 / 6 151 |
| Piste 04 | 2,6 | 1,4 à 4,4 | 13 / 5 072 |
| Piste 22 | **10,4** | 5,0 à 19,1 | 10 / 964 |

Le taux global se situe dans la fourchette observée sur 20 grands aéroports européens (1,5 à 6 pour 1 000). Mais les remises de gaz sont quatre fois plus fréquentes en piste 22, et l'écart dépasse la marge d'incertitude. Quatre des dix remises de gaz en 22 ont toutefois eu lieu le même jour (15 septembre) ; sans ce jour, le taux en 22 reste de 7,0 pour 1 000.

Les données ne disent pas pourquoi. Deux différences connues entre les pistes sont des pistes de lecture, pas des causes démontrées : l'approche de précision (ILS) ne dessert que la piste 04, et la finale en piste 22 se termine à vue, après un virage le long de la côte ; l'usage de la 22 est par ailleurs dicté par le vent *(retour d'expérience de l'auteur)*.

### Ce que coûte une remise de gaz

| Par remise de gaz (médiane) | |
|---|---|
| Temps de vol en plus | 13,6 min |
| Distance en plus | 42 NM |
| Carburant (OpenAP, hypothèse A320) | environ 540 kg |
| CO₂ | environ 1,7 t |

Rapporté aux 75 676 arrivées IFR de 2025, cela représente environ **280 remises de gaz par an** (180 à 425), soit environ **150 t de carburant** (100 à 230 t) et **480 t de CO₂**.

### Réduire les raisons d'en faire

Une remise de gaz a des causes connues : approche non stabilisée, piste encore occupée, vent ou cisaillement, obstacle sur la piste, instruction du contrôle. Chacune appelle un levier en amont de la décision :

| Cause | Levier en amont |
|---|---|
| Piste encore occupée | Temps d'occupation de piste, sorties rapides, espacement adapté |
| Vent, cisaillement | Information météo en temps réel, choix de la piste |
| Approche trop haute ou trop rapide | Gestion de l'énergie, procédures prévisibles |
| Obstacle sur la piste (véhicule, animal) | Prévention des incursions, péril animalier |

Ce tableau est une grille de lecture : les données ADS-B ne donnent pas la cause de chaque remise de gaz, et aucune part n'est attribuée à chaque cause.

### Limites

- **Un échantillon** : 30 jours sur 365. Les taux sont donnés avec leur intervalle de confiance, et le détail par mois n'aurait pas de sens.
- **Une détection automatique** : les cas retenus ont tous été vérifiés à l'œil, mais une remise de gaz très basse ou un suivi interrompu peuvent échapper au seuil. Le taux est donc plutôt un minimum.
- **Une couverture variable** selon les jours (de 75 à 100 %).
- **Le carburant** est estimé pour un A320 (le type de chaque avion n'est pas extrait), le vent est ignoré, et les altitudes sont des altitudes-pression (le palier apparaît vers 2 900 ft selon la pression du jour).

*Sources : [ADSB.lol, données historiques](https://www.adsb.lol/docs/open-data/historical/) (ODbL) ; [Figuet et al., « Analysing the Impact of Go-Around Occurrences at Large European Airports », OpenSky Symposium 2023](https://doi.org/10.59490/joas.2023.7219) ; [jeu de données de remises de gaz 2019 (Zenodo)](https://zenodo.org/records/7148117) ; [Flight Safety Foundation, Go-Around Decision-Making and Execution Project](https://flightsafety.org/?p=2347) ; [EUROCONTROL, Performance Review Unit](https://ansperformance.eu/) pour le trafic.*

## Chapitre 2.3 : un système de gestion de la sécurité appliqué à l'outil

Un outil de données peut lui aussi conduire à une mauvaise décision de sécurité : il suffit qu'il publie un indicateur faux. Ce chapitre applique à MAINTAIN les outils d'un système de gestion de la sécurité (SMS) : identifier les dangers, évaluer les risques, surveiller des indicateurs, apprendre des événements.

### Le danger principal : publier un indicateur faux

<p align="center"><img src="docs/img/fig14_bowtie.png" width="760" alt="Nœud papillon du danger : un indicateur erroné est publié"></p>

À gauche, ce qui peut produire un indicateur faux ; à droite, ce que ça peut causer ; entre les deux, les barrières en place. Les onze dangers identifiés sont détaillés dans le [registre des dangers](docs/securite/registre_dangers.csv).

### Évaluer les risques

<p align="center"><img src="docs/img/fig13_matrice_risque.png" width="760" alt="Matrice de risque avant et après barrières"></p>

Chaque danger est placé selon sa probabilité et sa gravité, sur une matrice inspirée du manuel SMS de l'OACI (Doc 9859). La gravité mesure la conséquence d'une décision prise sur un résultat faux. Avant barrières, un danger était intolérable : **H1, une source qui ne voit pas tout**. C'est ce qui est arrivé au chapitre 2.2 : la source de référence ne voyait que 57 atterrissages à Nice sur l'année 2019. Cinq dangers restent « tolérables » après barrières (H1, H4, H5, H6, H10) : ils sont surveillés, pas supprimés.

### Surveiller : des indicateurs de qualité des données

| Indicateur | Mesure | Seuil d'alerte | Résultat (30 jours de 2025) |
|---|---|---|---|
| SPI-1 Couverture | Arrivées captées / arrivées IFR EUROCONTROL | < 90 % un jour donné | 97,0 % ; plus bas : 75 % (11/02) |
| SPI-2 Profondeur | Arrivées suivies jusqu'à 300 ft en finale | < 90 % un jour donné | 95,6 % ; plus bas : 12 % (11/02) |
| SPI-3 Piste trouvée | Arrivées dont la piste reste inconnue | > 5 % un jour donné | 1,9 % ; plus haut : 63 % (11/02) |
| SPI-4 Revue | Candidats écartés à la revue visuelle | suivi, sans seuil | 7 sur 30 (23 %) |

<p align="center"><img src="docs/img/fig12_spi_qualite.png" width="720" alt="Indicateurs de qualité des données par jour"></p>

Quatre jours sur trente passent sous un seuil. Le 6 janvier, toutes les arrivées sont captées, mais seulement 36 % jusqu'en courte finale : un trou de couverture à basse altitude, invisible si l'on ne compte que les vols. Le 11 février cumule les trois alertes.

Chaque alerte appelle une décision. Sans ces quatre jours, le taux de remises de gaz du chapitre 2.2 passe de 3,7 à 3,4 pour 1 000 arrivées (intervalle 2,1 à 5,3) : la conclusion ne change pas, donc les jours sont gardés. Si elle avait changé, ils auraient été remplacés.

### Apprendre : le journal des événements

Douze erreurs ont été trouvées dans le projet en un mois : un chiffre recopié, une formulation trop favorable, une source aveugle, des faux positifs… Chacune est notée dans le [journal des événements](docs/securite/journal_evenements.md) : comment elle a été vue, pourquoi elle est arrivée, la barrière ajoutée. L'esprit est celui de la culture juste (Just Culture) : chercher la faille du processus, pas un coupable. La dernière ligne concerne d'ailleurs le chapitre 2.2 : la revue des cas, refaite pour ce chapitre, compte 30 candidats dont 7 écartés, et non 27 dont 4 comme écrit d'abord. Le taux publié ne change pas.

### Changer de capteur sans perdre la maîtrise

Le passage à mon propre récepteur ADS-B suivra une [liste de contrôle](docs/securite/gestion_du_changement.md) : comparaison des sources sur les mêmes jours, indicateurs de qualité sur 7 jours, tests, recalcul des chapitres. Le même document fixe la procédure si une erreur est trouvée après publication (signaler, évaluer, corriger, informer, apprendre) et la règle de désidentification : aucun indicatif ni immatriculation n'est publié pour une remise de gaz.

*Sources : OACI, [Safety Management Manual (Doc 9859)](https://www.icao.int/safety/SafetyManagement/Pages/default.aspx) ; [EUROCONTROL, trafic des aéroports](https://ansperformance.eu/) ; [ADSB.lol](https://www.adsb.lol/docs/open-data/historical/).*

---

## Architecture


<p align="center"><img src="docs/img/maintain-architecture.png" width="900" alt="Architecture de MAINTAIN : trois chaînes de traitement (paliers, comparaisons européennes, remises de gaz), une branche BigQuery et dbt, et une bande qualité et sécurité"></p>

```
API OpenSky ──► collecte (25 s) ──► découpage en vols ──► paliers + carburant ──► BigQuery ──► dbt ──► (Power BI, à venir)
               opensky_live_         00_split_flights     02_build_tables  │     03_load_     staging
               collector                                                 │     bigquery     → marts
                                                                         └──► 04_figures (graphiques et carte du README)
```

| Étape | Outil | Sortie |
|---|---|---|
| Collecte | API REST OpenSky (`scripts/opensky_live_collector.py`) | positions de tous les avions autour de Nice, un fichier par heure |
| Découpage | pandas (`src/eco_nice/split.py`) | arrivées et départs de Nice, un fichier par jour |
| Paliers | pandas (`src/eco_nice/features.py`) | un palier = début, fin, altitude, durée |
| Carburant | OpenAP (`src/eco_nice/fuel.py`) | kg de carburant et de CO₂ estimés par palier |
| Modélisation | dbt + BigQuery | `fct_arrivals_efficiency` : une ligne par arrivée |
| Restitution | matplotlib (`04_figures.py`, `05_dispersion.py`, `06_europe.py`, `07_benchmark.py`, `08_go_arounds.py`, `09_qualite.py`) | graphiques et carte de ce README ; tableau de bord Power BI prévu |

## Méthode

**Palier de descente** : entre le sommet de descente et 1 500 ft, toute période où l'avion descend de moins de 300 ft/min pendant au moins 20 s. La méthode est inspirée de celle d'EUROCONTROL pour mesurer les CDO. Un vol sans aucun palier est classé en descente continue.

**Données espacées** : la collecte donne un point toutes les 25 s. La pente est donc calculée entre deux points consécutifs (différence d'altitude / temps écoulé), plutôt qu'à partir de la vitesse verticale instantanée transmise par l'avion. Cette dernière sous-estimait la durée des paliers : je l'ai repéré en traçant des vols réels.

**Surcoût d'un palier** = (débit carburant en palier − débit en descente au ralenti) × durée. Les débits viennent du modèle OpenAP, au même point de vol.

Tous les paramètres sont dans [`src/eco_nice/config.py`](src/eco_nice/config.py).

## Limites

- **Estimations, pas des mesures.** Sans les données de l'enregistreur de vol, la consommation vient d'un modèle de performance (OpenAP). La masse est supposée (90 % de la masse maximale à l'atterrissage), et la vitesse sol sert d'approximation de la vitesse air (le vent est ignoré).
- **Types d'avions.** Le type est inconnu pour une partie des vols, et quelques types non modélisés par OpenAP sont approchés par un modèle proche (colonne `fuel_type_proxy`). Les totaux de carburant sont donc des minimums.
- **Altitudes ADS-B.** Elles sont mesurées par rapport à la pression standard (1013 hPa), pas au QNH du jour : un écart de quelques dizaines à quelques centaines de pieds est possible avec les altitudes des cartes d'approche.
- **Une courte période, en basse saison.** Les données couvrent quelques jours de novembre (saison IATA hiver). Nice accueille beaucoup plus de vols l'été : les résultats ne sont pas extrapolables à l'année.
- **Contraintes de procédure et d'ATC.** Certains paliers sont imposés par la procédure d'approche ou par le contrôle aérien (séparations, relief autour de Nice). Le projet mesure un *potentiel*, il ne juge pas les équipages.

## Lancer le projet

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest                                   # tests sur trajectoires simulées, sans réseau

export OPENSKY_CLIENT_ID="…" OPENSKY_CLIENT_SECRET="…"
python scripts/opensky_live_collector.py           # collecte en continu (Ctrl+C pour arrêter)

python scripts/00_split_flights.py --src data/opensky_live
python scripts/02_build_tables.py
python scripts/03_load_bigquery.py --project MON_PROJET_GCP
python scripts/04_figures.py                       # régénère les graphiques du README
python scripts/05_dispersion.py                    # dispersion des arrivées à 10/20/40/60 km
python scripts/06_europe.py                        # chapitre 2 : fichiers EUROCONTROL à placer dans data/eurocontrol/
python scripts/07_benchmark.py                     # chapitre 2.1 : qui fait mieux que Nice, et comment
python scripts/08_go_arounds.py                    # chapitre 2.2 : remises de gaz (télécharge ~3,5 Go par jour, en flux)
python scripts/09_qualite.py                       # chapitre 2.3 : indicateurs de qualité, matrice de risque, bow-tie

cd dbt && cat profiles.example.yml >> ~/.dbt/profiles.yml   # ajoute le profil sans écraser les autres, puis renseigner le projet GCP
dbt build
```

## Structure

```
├── src/eco_nice/        config · split (vols) · features (paliers, piste) · fuel (OpenAP)
├── scripts/             collecte · 00 découpage · 02 tables d'analyse · 03 chargement BigQuery · 04 graphiques · 05 dispersion · 06 comparaison européenne · 07 comparaisons · 08 remises de gaz · 09 qualité des données
├── dbt/models/          staging (vues + tests) · marts (une ligne par arrivée)
├── tests/               trajectoires synthétiques avec réponses connues
├── docs/img/            logo et visuels du README
├── docs/securite/       registre des dangers · revue des remises de gaz · journal des événements · gestion du changement
├── docs/code_commente/  copie de chaque script, commentée ligne par ligne en français
└── data/                données collectées et produites (ignorées par git)
```

## Suite du projet

- **Données à la seconde** : un récepteur ADS-B personnel (Raspberry Pi) près de Nice, et l'accès à la base historique OpenSky, pour mesurer aussi les paliers courts.
- **Saison IATA été** : les données EUROCONTROL montrent déjà que le temps en palier augmente l'été ; refaire la collecte ADS-B en juillet-août dirait où ces paliers supplémentaires se produisent.
- **Roulage au sol** : temps de roulage et potentiel du roulage sur un moteur. Les positions au sol sont captées pour 95 à 100 % des vols, mais les roulages au départ semblent tronqués (médiane de 3,3 min), probablement faute de couverture près des terminaux.
- **Paliers de procédure ou non** : distinguer les paliers imposés par la procédure d'approche des autres, en croisant avec les cartes d'approche du SIA.
- **Modélisation** : prédire le temps passé en palier (heure, type d'avion, trafic) avec un modèle expliqué (XGBoost + SHAP).

## Comment ce projet a été réalisé

Conception, choix des indicateurs, collecte des données, validation des résultats et analyse : Valentin Rouquier. Le code a été développé avec l'assistance d'une IA (Claude), puis relu, testé et documenté ligne par ligne ([`docs/code_commente/`](docs/code_commente/)).
