"""Independent simulation, fixed recruitment snapshot and observation cutoff."""
import random
from datetime import date, timedelta
from pathlib import Path
import os

import duckdb
import pandas as pd

rng = random.Random(731)
assignments, purchases = [], []
for customer in range(8200):
    eligible = customer < 8100
    day = date(2026, 9, 1) if customer < 8000 else date(2026, 10, 10)
    arm = rng.choice(["offer", "control"]) if eligible else "excluded"
    segment = rng.choice(["new", "returning"])
    exposed = arm == "offer" and rng.random() < .88
    assignments.append((customer, eligible, day, day + timedelta(days=28), arm, segment, exposed))
    if not eligible:
        continue
    for offset in (2, 10, 20, 32):
        probability = (.31 if segment == "returning" else .18) + .035 * exposed
        if rng.random() < probability:
            burn = 3 if exposed and rng.random() < .7 else 0
            late = rng.random() < .08
            purchases.append((customer, day + timedelta(days=offset), rng.randint(1, 12) - burn - 2*late, late))

people = pd.DataFrame(assignments, columns="id eligible assigned ends arm segment exposed".split())
sales = pd.DataFrame(purchases, columns="id purchased margin late".split())
with duckdb.connect(os.getenv("BERLIN_DB_PATH", "data/berlin.duckdb")) as db:
    db.begin()
    db.execute("create or replace table raw.assignment as select * from people")
    db.execute("create or replace table raw.trial_sales as select * from sales where purchased < date '2026-10-19'")
    db.commit()
