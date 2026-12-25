"""Rebuild feature importance and registry from the exact published replay."""
import os
os.environ["OMP_NUM_THREADS"] = "3"

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor


def register(folder):
    history = pd.read_parquet(folder / "hours.parquet")
    history["hour"] = history.ts.dt.hour
    history["weekday"] = history.ts.dt.dayofweek
    history["month"] = history.ts.dt.month
    weekly = [history.groupby("zone").demand.shift(168*i) for i in range(1,5)]
    history["seasonal"] = weekly[0]
    history["mean4"] = sum(weekly)/4
    history = history.dropna()
    test = pd.read_parquet(folder / "backtest.parquet")
    features = ["zone", "hour", "weekday", "month", "seasonal", "mean4"]
    rng = np.random.default_rng(42)
    records = []
    for origin, block in test.groupby("origin"):
        cutoff = origin - pd.Timedelta(days=7)
        train = history[history.ts < cutoff]
        model = HistGradientBoostingRegressor(loss="poisson", max_iter=90,
                                              random_state=71, early_stopping=False)
        model.fit(train[features], train.demand)
        predictions = model.predict(block[features])
        np.testing.assert_allclose(predictions, block.forecast, atol=1e-5)
        importance = {}
        for key in features:
            probe = block[features].copy()
            probe[key] = rng.permutation(probe[key].values)
            importance[key] = round(float(abs(model.predict(probe)-block.demand).mean()-block.error.mean()),4)
        records.append(dict(origin=str(origin),training_before=str(cutoff),
                            training_rows=len(train),test_rows=len(block),
                            importance_extra_mae=importance,mae=block.error.mean(),
                            coverage=block.covered.mean()))
    metadata = dict(algorithm="HistGradientBoostingRegressor", sklearn=sklearn.__version__,
                    parameters=model.get_params(), folds=records,
                    digest=hashlib.sha256((folder/"hours.parquet").read_bytes()).hexdigest())
    target = Path(__file__).with_name(f"registry-{folder.name}.json")
    target.write_text(json.dumps(metadata,indent=2))
    print(target)


if __name__=="__main__":
    for mode in sys.argv[1:] or ["demo","full"]:
        register(Path("data")/mode)
