"""Load the receiver's positions (data/receiver/, hourly CSV.gz) into BigQuery.

Table `raw_eco_nice.receiver_positions`, partitioned by UTC day. Each run REPLACES the
partition of every day it loads, so running it twice never duplicates rows.

BigQuery sandbox (no billing): load jobs are allowed, streaming is not, and tables and
partitions expire after 60 days. The CSV.gz files stay the source of truth: keep them.

Usage:
    python scripts/03b_load_receiver.py --project eco-flying-nice-vr            # every complete day
    python scripts/03b_load_receiver.py --project eco-flying-nice-vr --days 2026-01-05 2026-01-06
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from google.cloud import bigquery

RECEIVER = Path(__file__).resolve().parents[1] / "data" / "receiver"
DATASET, TABLE = "raw_eco_nice", "receiver_positions"
SCHEMA = [
    bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
    bigquery.SchemaField("icao24", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("callsign", "STRING"),
    bigquery.SchemaField("latitude", "FLOAT"),
    bigquery.SchemaField("longitude", "FLOAT"),
    bigquery.SchemaField("altitude", "FLOAT", description="ft, 0 on the ground"),
    bigquery.SchemaField("groundspeed", "FLOAT", description="kt"),
    bigquery.SchemaField("vertical_rate", "FLOAT", description="ft/min"),
    bigquery.SchemaField("track", "FLOAT", description="degrees, true north"),
    bigquery.SchemaField("onground", "BOOLEAN"),
]


def read_day(day: str) -> pd.DataFrame:
    files = sorted((RECEIVER / day).glob("*.csv.gz"))
    df = pd.concat((pd.read_csv(f, dtype={"icao24": str, "callsign": str}) for f in files),
                   ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["onground"] = df["onground"].astype(str).str.lower().eq("true")
    df["callsign"] = df["callsign"].fillna("").str.strip()
    return df.drop_duplicates(["icao24", "timestamp"])


def complete_days() -> list[str]:
    """Every day folder in data/receiver/, except today (UTC): still being written."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return sorted(p.name for p in RECEIVER.iterdir() if p.is_dir() and p.name < today)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--project", required=True)
    p.add_argument("--location", default="EU")
    p.add_argument("--days", nargs="*", help="YYYY-MM-DD (default: every complete day)")
    a = p.parse_args()

    client = bigquery.Client(project=a.project)
    dataset = bigquery.Dataset(f"{a.project}.{DATASET}")
    dataset.location = a.location
    client.create_dataset(dataset, exists_ok=True)
    table = bigquery.Table(f"{a.project}.{DATASET}.{TABLE}", schema=SCHEMA)
    table.time_partitioning = bigquery.TimePartitioning(field="timestamp")   # one partition per day
    client.create_table(table, exists_ok=True)

    cfg = bigquery.LoadJobConfig(schema=SCHEMA,
                                 write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE)
    for day in a.days or complete_days():
        df = read_day(day)
        partition = f"{a.project}.{DATASET}.{TABLE}${day.replace('-', '')}"   # this day only
        client.load_table_from_dataframe(df, partition, job_config=cfg,
                                         location=a.location).result()
        print(f"{day}: {len(df):,} positions, {df.icao24.nunique()} aircraft")


if __name__ == "__main__":
    main()
