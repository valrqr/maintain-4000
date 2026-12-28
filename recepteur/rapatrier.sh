#!/usr/bin/env bash
# Sur le Mac, depuis le dossier du dépôt : bash recepteur/rapatrier.sh [nom-du-pi]
# Copie les fichiers du Pi vers data/receiver/ (seuls les nouveaux sont transférés).
set -euo pipefail
PI="${1:-maintain.local}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
REMOTE_REPO="${REMOTE_REPO:-maintain-4000}"      # dossier du dépôt sur le Pi, depuis ~
mkdir -p "$REPO/data/receiver"
rsync -av "$PI:$REMOTE_REPO/data/receiver/" "$REPO/data/receiver/"
echo "Ensuite : python3 scripts/00_split_flights.py --src data/receiver"
