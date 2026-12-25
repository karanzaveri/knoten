"""Refresh reproducible Eurostat Urban Audit inputs."""
import concurrent.futures
import datetime
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).parent
SNAP = ROOT / "snapshots"
DATASETS = ["urb_cpop1","urb_clivcon","urb_ctran","urb_clma","urb_cenv","urb_cpopstr","urb_cecfi","urb_cfermor","demo_r_d3dens"]
CITIES = ["DE001C","DE002C","DE003C","DE004C","DE005C"]
REGIONS = ["DE300","DE600","DE212","DEA23","DE712"]


def fetch(dataset):
    url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/" + dataset
    density=dataset=="demo_r_d3dens"
    key,ids=("geo",REGIONS) if density else ("cities",CITIES)
    url += "?lang=en" + "".join("&"+key+"=" + city for city in ids)
    with urllib.request.urlopen(url,timeout=30) as response:
        data=json.load(response)
    assert data["id"]==["freq","unit" if density else "indic_ur",key,"time"] and data["source"]=="ESTAT"
    assert set(data["dimension"][key]["category"]["index"])==set(ids)
    cache=dict(url=url,retrieved=datetime.date.today().isoformat(),data=data)
    path=SNAP/(dataset+".json")
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(cache,ensure_ascii=False),encoding="utf-8")
    temp.replace(path)


if __name__=="__main__":
    SNAP.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,DATASETS))
