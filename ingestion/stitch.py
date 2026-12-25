"""Build a deterministic Berlin replay fixture in a single DuckDB transaction."""
import argparse
import csv
import os
import random
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
ZONES = (
    ("z01", "10115", "Mitte", "Mitte", "00433"),
    ("z02", "10435", "Pankow", "Prenzlauer Berg", "00433"),
    ("z03", "10997", "Friedrichshain-Kreuzberg", "Kreuzberg", "00433"),
    ("z04", "12043", "Neukölln", "Neukölln", "00433"),
)
START = datetime(2026, 9, 7)
HOUR = timedelta(hours=1)
TICKETS = (
    ("de", "Die Lieferung kam nach dem zugesagten Zeitfenster."),
    ("en", "The order arrived after the promised delivery window."),
    ("de", "Der Gutscheincode wurde beim Bezahlen nicht akzeptiert."),
    ("en", "The voucher was rejected at checkout."),
)


def context(path, key, value, fallback):
    if path is None:
        return fallback
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [
            (row[key], datetime.strptime(row["hour_utc"], "%Y-%m-%dT%H:%M:%SZ"),
             row[value], row["provenance"])
            for row in csv.DictReader(stream)
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(os.environ.get("BERLIN_DB_PATH", ROOT / "data/berlin.duckdb")))
    parser.add_argument("--weather", type=Path, default=ROOT/"ingestion/weather.csv", help="Normalized station-hour snapshot")
    parser.add_argument("--traffic", type=Path, help="Normalized zone-hour snapshot")
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(202612)
    hours = [START + i * HOUR for i in range(24 * 42)]
    weather = context(args.weather, "station_id", "rain_mm", [
        ("00433", hour, rng.choice([0, 0, 0, 1, 3]), "synthetic") for hour in hours
    ])
    traffic = context(args.traffic, "zone_id", "delay_minutes", [
        (zone[0], hour, rng.randrange(0, 16), "synthetic") for zone in ZONES for hour in hours
    ])
    orders, routes, clicks, tickets = [], [], [], []
    delays = {(zone, hour): int(delay) for zone, hour, delay, _ in traffic}
    for i in range(420):
        hour = hours[i * len(hours) // 420]
        placed = hour + timedelta(minutes=5)
        zone, plz, *_ = ZONES[i % len(ZONES)]
        order_id = f"order-{i:04}"
        lateness = max(0, delays.get((zone, hour), 0) - 7) + (15 if i >= 350 and zone == "z01" else 0)
        orders.append((i, f"event-{i:04}", order_id, f"customer-{random.Random(i+77).randrange(180):03}",
                       "WELCOME" if i % 3 == 0 else None, zone, plz, placed, placed + timedelta(minutes=1),
                       rng.randrange(14, 31), 10, 4 if i % 3 == 0 else 0,
                       1 if i % 3 == 0 else 0, 0, 2 if i % 11 == 0 else 0))
        routes.append((order_id, f"route-{i // 3:04}", placed, hour, placed + timedelta(minutes=30),
                       placed + timedelta(minutes=29 + lateness), 5, 0.25, 4))
        for index, event_type in enumerate(("click", "cart", "order")):
            clicks.append((f"click-{i}-{index}", f"session-{i}", order_id if index == 2 else None,
                           event_type, placed - timedelta(minutes=2-index)))
        if i % 7 == 0:
            language, body = TICKETS[(i // 7) % len(TICKETS)]
            tickets.append((f"ticket-{i:04}", order_id, language, body))

    retry = list(orders[0])
    retry[0] = 420
    retry[8] += timedelta(seconds=30)
    orders.append(tuple(retry))
    for index, field, bad in ((1, 7, None), (2, 6, "99999"), (3, 12, 9)):
        event = list(orders[index])
        event[field] = bad
        orders[index] = tuple(event)

    batches = {
        "zones": ZONES, "order_events": orders, "clickstream": clicks,
        "courier_routes": routes, "weather": weather, "traffic": traffic, "tickets": tickets,
    }
    with duckdb.connect(str(args.db)) as connection:
        connection.begin()
        try:
            connection.execute((ROOT / "ingestion/raw.sql").read_text(encoding="utf-8"))
            with TemporaryDirectory(dir=args.db.parent) as scratch:
                for table, rows in batches.items():
                    if not rows:
                        continue
                    path = Path(scratch) / f"{table}.csv"
                    with path.open("w", encoding="utf-8", newline="") as stream:
                        csv.writer(stream).writerows(rows)
                    connection.execute(
                        f"insert into raw.{table} select * from read_csv(?, header=false, all_varchar=true)",
                        [str(path)],
                    )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
    print(f"Loaded {len(orders)} webhook rows, including four injected defects.")


if __name__ == "__main__":
    main()
