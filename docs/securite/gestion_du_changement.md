# Gestion du changement et procédure de confinement

## 1. Gestion du changement : passer d'OpenSky / ADSB.lol à mon propre récepteur

MAINTAIN recevra bientôt ses données d'un récepteur ADS-B personnel (Raspberry Pi) installé près de Nice. Changer de capteur, c'est changer ce que voit l'outil : l'expérience du chapitre 2.2 l'a montré (une source voyait 57 atterrissages par an à Nice, l'autre environ 200 par jour). Le changement suit donc une liste de contrôle, et les résultats ne sont publiés qu'une fois chaque point validé.

| # | Contrôle avant mise en service | Critère d'acceptation | Danger couvert |
|---|---|---|---|
| 1 | Comparer, sur les mêmes jours, les arrivées captées par le récepteur et par ADSB.lol | Écart de moins de 5 % du nombre d'arrivées | H1 |
| 2 | Mesurer la couverture par rapport au trafic EUROCONTROL (SPI-1) sur au moins 7 jours | SPI-1 ≥ 90 % chaque jour | H1 |
| 3 | Vérifier la profondeur de suivi en finale, pistes 04 et 22 séparément (SPI-2) | SPI-2 ≥ 90 % pour chaque piste | H1, H4 |
| 4 | Vérifier la cadence des positions (une toutes les 1 à 2 s attendue, contre 25 s via l'API OpenSky) | Seuils de détection des paliers revus si la cadence change | H3, H4 |
| 5 | Relancer les tests sur trajectoires simulées (`pytest`) | Tous les tests passent | H3, H4 |
| 6 | Recalculer les chapitres 1 et 2.2 sur une même période avec l'ancienne et la nouvelle source | Écarts expliqués avant publication | H1, H9 |
| 7 | Noter le changement dans le journal des événements et dans le README (date, source, version) | Toute figure indique sa source et sa période | H11 |

## 2. Procédure de confinement : si une erreur est trouvée après publication

Inspirée du confinement immédiat d'un SMS : d'abord limiter les effets de l'erreur, ensuite la corriger, enfin apprendre.

1. **Signaler** (dans l'heure) : une ligne en tête du chapitre concerné dans le README : « Erratum en cours : [chiffre ou figure] est en cours de vérification. »
2. **Évaluer** : l'erreur change-t-elle une conclusion, ou seulement un chiffre ? La placer dans la matrice de risque (gravité × probabilité).
3. **Corriger** : relancer le script concerné, jamais de correction à la main d'un chiffre ou d'une figure.
4. **Informer** : si la conclusion change, un commentaire sous le post LinkedIn concerné, avec le chiffre corrigé et le lien vers l'erratum.
5. **Apprendre** : une ligne dans le [journal des événements](journal_evenements.md), avec la barrière ajoutée.

## 3. Désidentification

Les données ADS-B sont publiques, mais une remise de gaz reste un événement de sécurité. Le projet ne publie donc **aucun indicatif ni immatriculation** lié à une remise de gaz : la [revue des cas](revue_remises_de_gaz.csv) ne donne que la date, la piste et la raison de chaque décision. Les fichiers avec indicatifs restent dans `data/processed/`, non versionné.
