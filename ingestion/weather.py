import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import zipfile
import requests

url="https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/recent/stundenwerte_RR_00433_akt.zip"
archive=Path("data/dwd.zip")
archive.parent.mkdir(exist_ok=True)
if not archive.exists():
    response=requests.get(url,timeout=45)
    response.raise_for_status()
    archive.write_bytes(response.content)
with zipfile.ZipFile(archive) as z:
    rows=z.read(next(n for n in z.namelist() if "produkt_rr" in n)).decode("latin1").splitlines()
observations=[]
for station,hour,quality,rain,*_ in csv.reader(rows[1:],delimiter=";"):
    if "2026090700"<=hour<"2026101900" and float(rain)>=0:
        observations.append(["00433",datetime.strptime(hour,"%Y%m%d%H").strftime("%Y-%m-%dT%H:00:00Z"),rain.strip(),"DWD CDC RR 00433"])
if not observations:
    raise ValueError("Archive outside replay period. Retain the bundled snapshot.")
target=Path("ingestion/weather.csv")
with target.open("w",newline="") as stream:
    writer=csv.writer(stream)
    writer.writerow(["station_id","hour_utc","rain_mm","provenance"])
    writer.writerows(observations)
target.with_suffix(".json").write_text(json.dumps(dict(source=url,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
    cached=datetime.fromtimestamp(archive.stat().st_mtime,timezone.utc).isoformat(),hours=len(observations)),indent=2))
print(len(observations))
