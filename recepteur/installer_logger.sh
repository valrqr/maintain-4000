#!/usr/bin/env bash
# Sur le Pi, depuis le dossier du dépôt : bash recepteur/installer_logger.sh
# Installe et démarre le service qui enregistre les positions (readsb doit être installé).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
USER_NAME="$(id -un)"

ls /run/readsb/aircraft.json /run/dump1090*/aircraft.json >/dev/null 2>&1 \
  || { echo "Ni readsb ni dump1090 ne tournent : voir recepteur/README.md, étape 3."; exit 1; }
python3 "$REPO/scripts/adsb_logger.py" --once

mkdir -p "$REPO/data/receiver"
sed -e "s|USER|$USER_NAME|" -e "s|REPO|$REPO|g" "$REPO/recepteur/adsb-logger.service" \
  | sudo tee /etc/systemd/system/adsb-logger.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now adsb-logger
sleep 2
systemctl --no-pager --lines=5 status adsb-logger
echo "Les fichiers arrivent dans $REPO/data/receiver/ (premier écrit au bout d'une minute)."
