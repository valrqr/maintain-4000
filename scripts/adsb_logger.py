"""Own ADS-B receiver: readsb / dump1090 aircraft.json -> hourly CSV.gz around Nice.

Runs on the Raspberry Pi next to the decoder (readsb, dump1090-fa or dump1090-mutability:
they all keep the same aircraft.json up to date). Every second it reads that file, keeps fresh positions inside the box around Nice
and writes them with the SAME columns as opensky_live_collector.py (feet, knots,
ft/min), so 00_split_flights.py and the rest of the pipeline do not change.

Standard library only (nothing to install on the Pi).

    python3 scripts/adsb_logger.py --out data/receiver
    python3 scripts/adsb_logger.py --once            # one read, then exit (test)
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import time
from datetime import datetime, timezone
from pathlib import Path

# Where each decoder writes aircraft.json; the first one found is used.
AIRCRAFT_JSONS = ["/run/readsb/aircraft.json", "/run/dump1090-fa/aircraft.json",
                  "/run/dump1090-mutability/aircraft.json", "/run/dump1090/aircraft.json"]
# Same box as the OpenSky collector, so both sources cover the same area.
BBOX = {"lamin": 43.0, "lamax": 44.2, "lomin": 6.4, "lomax": 8.0}
POLL_S = 1.0          # readsb refreshes aircraft.json every second
MAX_AGE_S = 2.0       # older positions are stale: already written or lost
FLUSH_S = 60          # write to the SD card once a minute, not every second

COLUMNS = ["timestamp", "icao24", "callsign", "latitude", "longitude",
           "altitude", "groundspeed", "vertical_rate", "track", "onground"]


def _v(x, nd=None):
    if x is None:
        return ""
    return round(x, nd) if nd is not None else round(x)


def parse_aircraft(payload: dict, last_seen: dict) -> list[list]:
    """readsb aircraft.json -> rows; skips stale, out-of-box and already-written positions."""
    now = payload.get("now")
    rows = []
    if now is None:
        return rows
    for a in payload.get("aircraft", []):
        hex_ = a.get("hex", "")
        lat, lon, age = a.get("lat"), a.get("lon"), a.get("seen_pos")
        if (not hex_ or hex_.startswith("~")          # '~' = not a real ICAO address (TIS-B)
                or lat is None or lon is None or age is None or age > MAX_AGE_S):
            continue
        if not (BBOX["lamin"] <= lat <= BBOX["lamax"] and BBOX["lomin"] <= lon <= BBOX["lomax"]):
            continue
        t_pos = round(now - age)                       # one position per second at most
        if last_seen.get(hex_) == t_pos:
            continue
        last_seen[hex_] = t_pos

        alt = a.get("alt_baro")
        onground = alt == "ground"
        rate = a.get("baro_rate", a.get("geom_rate"))
        rows.append([
            datetime.fromtimestamp(t_pos, tz=timezone.utc).isoformat(timespec="seconds"),
            hex_.lower(),
            (a.get("flight") or "").strip(),
            round(lat, 5), round(lon, 5),
            0 if onground else _v(alt),
            _v(a.get("gs"), 1),
            _v(rate),
            _v(a.get("track"), 1),
            onground,
        ])
    return rows


def append(out_dir: Path, rows: list[list]) -> None:
    """Append rows to one CSV.gz per UTC hour (a buffer can straddle two hours)."""
    by_hour: dict[str, list[list]] = {}
    for r in rows:
        by_hour.setdefault(r[0][:13].replace("T", "_"), []).append(r)
    for hour, part in by_hour.items():
        path = out_dir / hour[:10] / f"{hour}.csv.gz"
        path.parent.mkdir(parents=True, exist_ok=True)
        new = not path.exists()
        with gzip.open(path, "at", newline="") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(COLUMNS)
            w.writerows(part)


def read_json(path: str) -> dict | None:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):       # readsb not started yet, or file being replaced
        return None


def find_json() -> str:
    for path in AIRCRAFT_JSONS:
        if Path(path).exists():
            return path
    return AIRCRAFT_JSONS[0]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="data/receiver")
    p.add_argument("--json", default=None, help="aircraft.json (default: first one found)")
    p.add_argument("--once", action="store_true", help="one read, print, exit (test)")
    a = p.parse_args()

    a.json = a.json or find_json()
    out, last_seen, buffer = Path(a.out), {}, []
    last_flush = last_log = time.time()

    if a.once:
        payload = read_json(a.json)
        if payload is None:
            raise SystemExit(f"Cannot read {a.json}: is readsb / dump1090 running?")
        rows = parse_aircraft(payload, last_seen)
        n = len(payload.get("aircraft", []))
        print(f"{n} aircraft heard, {len(rows)} fresh positions in the Nice box")
        for r in rows[:10]:
            print("  ", r)
        return

    try:
        while True:
            started = time.time()
            payload = read_json(a.json)
            if payload is not None:
                buffer += parse_aircraft(payload, last_seen)
            if started - last_flush >= FLUSH_S and buffer:
                append(out, buffer)
                if started - last_log >= 600:          # one log line every 10 min
                    print(f"{datetime.now():%H:%M:%S}  {len(buffer)} positions written "
                          f"in the last minute, {len(last_seen)} aircraft tracked", flush=True)
                    last_log = started
                buffer, last_flush = [], started
                cutoff = time.time() - 3600           # forget aircraft gone for an hour
                last_seen = {k: v for k, v in last_seen.items() if v > cutoff}
            time.sleep(max(0.0, POLL_S - (time.time() - started)))
    finally:                                           # systemd stop: save the buffer
        append(out, buffer)


if __name__ == "__main__":
    main()
