#!/usr/bin/env bash
# Sur le Pi : bash recepteur/etat.sh  -> le récepteur et l'enregistrement vont-ils bien ?
REPO="$(cd "$(dirname "$0")/.." && pwd)"
echo "== Services"
for s in readsb dump1090-fa adsb-logger; do printf "  %-12s %s\n" "$s" "$(systemctl is-active $s)"; done
echo "== Réception"
python3 - <<'PY'
import glob, json
paths = glob.glob("/run/readsb/aircraft.json") + glob.glob("/run/dump1090*/aircraft.json")
if not paths:
    raise SystemExit("  aircraft.json introuvable : readsb ou dump1090 est-il démarré ?")
d = json.load(open(paths[0]))
ac = d.get("aircraft", [])
pos = [a for a in ac if a.get("seen_pos", 99) < 60]
far = max((a.get("r_dst", 0) for a in pos), default=0)
print(f"  {len(ac)} avions entendus, {len(pos)} avec position, le plus loin à {far:.0f} NM")
print(f"  messages reçus : {d.get('messages', 0):,}")
PY
echo "== Enregistrement"
last=$(ls -t "$REPO"/data/receiver/*/*.csv.gz 2>/dev/null | head -1)
if [ -n "$last" ]; then
  echo "  dernier fichier : ${last#$REPO/} ($(du -h "$last" | cut -f1), modifié $(date -r "$last" +%H:%M))"
  echo "  espace utilisé : $(du -sh "$REPO/data/receiver" | cut -f1), libre : $(df -h "$REPO" | awk 'NR==2{print $4}')"
else
  echo "  aucun fichier encore"
fi
echo "== Température du Pi : $(vcgencmd measure_temp 2>/dev/null | cut -d= -f2)"
