# Récepteur ADS-B personnel

Ce dossier installe le récepteur de MAINTAIN sur un Raspberry Pi (4B ou 5) et enregistre les positions des avions autour de Nice, dans le même format que les données OpenSky des chapitres précédents : `00_split_flights.py` et la suite du pipeline les lisent sans changement.

```
antenne 1090 MHz → clé RTL-SDR → readsb ou dump1090 (décodage) → aircraft.json
                                                   → adsb_logger.py → data/receiver/AAAA-MM-JJ/AAAA-MM-JJ_HH.csv.gz
                                                   → rapatrier.sh (Mac) → 00_split_flights.py
```

| Fichier | Où il tourne | Rôle |
|---|---|---|
| [`../scripts/adsb_logger.py`](../scripts/adsb_logger.py) | Pi | lit `aircraft.json` chaque seconde, garde la zone de Nice, écrit un fichier par heure |
| `adsb-logger.service` | Pi | fait tourner l'enregistrement en continu, et le relance après une coupure |
| `installer_logger.sh` | Pi | installe et démarre ce service |
| `etat.sh` | Pi | état du récepteur et de l'enregistrement en un coup d'œil |
| `rapatrier.sh` | Mac | copie les nouveaux fichiers du Pi vers `data/receiver/` |

Par rapport à l'API OpenSky (une position toutes les 25 s), le récepteur donne une position par seconde : les paliers courts deviennent mesurables.

## 1. Préparer la carte du Pi

Avec [Raspberry Pi Imager](https://www.raspberrypi.com/software/) : ton modèle de Pi, **Raspberry Pi OS Lite (64-bit)**, puis dans les réglages :
- nom d'hôte : `maintain` (le Pi sera joignable à `maintain.local`) ;
- ton nom d'utilisateur et un mot de passe ;
- le Wi-Fi (ou un câble Ethernet, plus fiable pour un appareil qui tourne en continu) ;
- SSH activé, avec ta clé publique de préférence.

Branche la clé RTL-SDR et l'antenne, puis l'alimentation officielle (15 W pour un Pi 4, 27 W pour un Pi 5) : un Pi sous-alimenté coupe les ports USB, donc la clé.

## 2. Première connexion

Depuis le Mac :
```bash
ssh <utilisateur>@maintain.local
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y git
```

## 3. Installer readsb (le décodeur)

**Déjà dump1090 (dump1090-fa ou dump1090-mutability) ?** Passe directement à l'étape 4 : l'enregistreur lit aussi son `aircraft.json`.

```bash
sudo bash -c "$(wget -O - https://github.com/wiedehopf/adsb-scripts/raw/master/readsb-install.sh)"
sudo reboot
```
Puis, après reconnexion :
```bash
sudo readsb-set-location <latitude> <longitude>   # position de l'antenne, 4 décimales suffisent
sudo readsb-gain auto
```

- Si ta clé est une **RTL-SDR Blog V4**, elle demande un pilote supplémentaire : voir la [page d'installation de readsb](https://github.com/wiedehopf/adsb-scripts/wiki/Automatic-installation-for-readsb).
- La carte des avions reçus s'affiche sur `http://maintain.local/tar1090`. Si la page n'existe pas : `sudo bash -c "$(wget -nv -O - https://github.com/wiedehopf/tar1090/raw/master/install.sh)"`.

**Confidentialité** : la position de l'antenne, c'est l'adresse du domicile. Elle reste sur le Pi, n'est jamais écrite dans ce dépôt, et les fichiers enregistrés ne la contiennent pas. Attention aussi aux cartes de portée (« polar plots ») : leur centre la révèle.

## 4. Lancer l'enregistrement

```bash
git clone https://github.com/valrqr/maintain-4000.git
cd maintain-4000
bash recepteur/installer_logger.sh
```
Le script fait d'abord une lecture d'essai (combien d'avions entendus, combien dans la zone de Nice), puis installe et démarre le service. Rien à installer côté Python : l'enregistreur n'utilise que la bibliothèque standard.

## 5. Vérifier

```bash
bash recepteur/etat.sh                     # services, avions entendus, portée, dernier fichier, espace libre, température
journalctl -u adsb-logger -n 20            # journal de l'enregistreur (une ligne toutes les 10 min)
```

## 6. Récupérer les données sur le Mac

```bash
cd ~/data-portfolio/"Data - Portfolio perso"/maintain-4000
bash recepteur/rapatrier.sh                # seuls les nouveaux fichiers sont copiés
.venv/bin/python scripts/00_split_flights.py --src data/receiver
```
`data/receiver/` est exclu de git, comme les autres données brutes.

## 7. Avant de publier quoi que ce soit

Le changement de source suit la [liste de contrôle](../docs/securite/gestion_du_changement.md) du chapitre 2.3 : comparaison avec ADSB.lol sur les mêmes jours, SPI-1 et SPI-2 sur au moins 7 jours, cadence des positions, tests, recalcul des chapitres 1 et 2.2, puis une ligne dans le [journal des événements](../docs/securite/journal_evenements.md).
