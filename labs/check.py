"""Execute from repository root with python -m labs.check."""
import json
import os
from pathlib import Path
from labs.engine import run, TOPICS

for mode in ("demo","full"):
    root=Path("data")/mode
    if not (root/"backtest.parquet").exists():
        continue
    os.environ["NETWORK_PATH"]=str(root)
    for topic in TOPICS:
        for stress in (0,50):
            output=run(topic,"Berlin",stress)
            json.dumps(output,allow_nan=False)
            assert output["insight"] and output["metrics"]
            for point in output.get("series",[]):
                assert point["low"]<=point["high"]
    assert run("causal")["rows"][3]["Bias €"]>-.1
    assert run("causal","Berlin",50)["rows"][3]["Bias €"]<-.4
    for city in ("Munich","Hamburg","Frankfurt","Cologne"):
        assert len(run("forecast",city)["series"])==24
    print(mode,"passed")
