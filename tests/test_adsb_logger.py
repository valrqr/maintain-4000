"""Offline test of the receiver logger (no Pi, no readsb)."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("logger", ROOT / "scripts" / "adsb_logger.py")
logger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logger)
sys.path.insert(0, str(ROOT / "src"))
from eco_nice.split import load_positions  # noqa: E402

NOW = 1767225600.4   # 2026-01-01 00:00:00 UTC
PAYLOAD = {"now": NOW, "aircraft": [
    {"hex": "3944ef", "flight": "AFR7700 ", "alt_baro": 7000, "gs": 250.04, "track": 45.21,
     "baro_rate": -1024, "lat": 43.55, "lon": 7.30, "seen_pos": 0.3},
    {"hex": "4ca123", "flight": "EZY45", "alt_baro": "ground", "gs": 12.0, "track": 220.0,
     "lat": 43.66, "lon": 7.21, "seen_pos": 0.9},
    {"hex": "~2a0001", "alt_baro": 3000, "lat": 43.6, "lon": 7.2, "seen_pos": 0.1},   # TIS-B
    {"hex": "abcdef", "alt_baro": 35000, "lat": 45.5, "lon": 7.2, "seen_pos": 0.1},   # outside box
    {"hex": "111111", "alt_baro": 9000, "lat": 43.7, "lon": 7.1, "seen_pos": 30.0},   # stale
    {"hex": "222222", "alt_baro": 12000},                                             # no position
]}


def test_parse_filters_units_and_dedup(tmp_path):
    seen = {}
    rows = logger.parse_aircraft(PAYLOAD, seen)
    assert [r[1] for r in rows] == ["3944ef", "4ca123"]
    afr, ezy = rows
    assert afr[0] == "2026-01-01T00:00:00+00:00"
    assert afr[2] == "AFR7700" and afr[5] == 7000 and afr[6] == 250.0 and afr[7] == -1024
    assert ezy[5] == 0 and ezy[9] is True and ezy[7] == ""
    assert logger.parse_aircraft(PAYLOAD, seen) == []      # same positions: not rewritten


def test_append_is_read_by_the_pipeline(tmp_path):
    rows = logger.parse_aircraft(PAYLOAD, {})
    logger.append(tmp_path, rows)
    logger.append(tmp_path, rows)                         # second gzip member, same hour
    files = sorted(tmp_path.rglob("*.csv.gz"))
    assert [f.name for f in files] == ["2026-01-01_00.csv.gz"]
    df = load_positions(files)                            # same reader as 00_split_flights.py
    assert list(df.columns) == logger.COLUMNS
    assert len(df) == 2                                   # duplicates dropped
    assert df.loc[df.icao24 == "4ca123", "onground"].item()
