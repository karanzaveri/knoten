"""Freeze the approved subset of the full warehouse for GitHub Pages."""
import gzip
import json
import argparse
from datetime import date, timedelta
from pathlib import Path
from itertools import product
from platform_server import operations, calculate, ask, CITIES, FOLDER
from app_or_bi.control import FIRST_DATE, CURRENT_DATE

PUBLIC_DAYS = {
    "2026-11-30": "Monday · Dispatch incident",
    "2026-11-29": "Sunday · Weekend",
    "2026-11-27": "Friday · Weekday",
    "2026-09-13": "Sunday · Rain in Berlin",
    "2025-12-25": "Thursday · Christmas Day",
}

def write(name,value):
    raw=json.dumps(value,default=lambda v:v.item(),allow_nan=False,separators=(",",":")).encode()
    Path("public_cache").mkdir(exist_ok=True)
    (Path("public_cache")/(name+".json.gz")).write_bytes(gzip.compress(raw,mtime=0))
    print(name,len(raw),flush=True)

def publish_replays():
    if FOLDER.name != "full":
        raise ValueError("Build the full warehouse before exporting replay snapshots")
    write("replay-dates", dict(first=FIRST_DATE.isoformat(), last=CURRENT_DATE.isoformat(), public=PUBLIC_DAYS))
    for day in PUBLIC_DAYS:
        selected = date.fromisoformat(day)
        for offset in (1, 7):
            reference = selected - timedelta(days=offset)
            for city in CITIES:
                snapshots = {str(minute): operations(city, minute, selected, reference)
                             for minute in range(0, 1440, 15)}
                write(f"replay-{city}-{day}-{reference}", snapshots)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    publish_replays()
    if args.replay_only:
        raise SystemExit(0)
    write("answers",{q:ask(q) for q in ["orders","margin","sla","leakage"]})
    for city in CITIES:
        write(city+"-lab",{f"{topic}-{stress}":calculate(topic,city,stress,"median",2,20,"bike",False)
            for topic,stress in product(["customer","commercial","twin","causal","forecast","policy"],[0,20,50])})
    for route in ["hub","expansion"]:
        for k in [1,2,3]:
            write(route+str(k),{f"{mode}-{closure}":calculate(route,"Berlin",0,mode,k,20,"bike",bool(closure))
                for mode,closure in product(["median","coverage","cost"],[0,1])})
