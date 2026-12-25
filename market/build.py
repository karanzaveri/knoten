"""Rebuild market intelligence and provenance offline from pinned JSON-stat extracts."""
import json
from fetch import SNAP, ROOT, DATASETS, CITIES, REGIONS

NAMES=["Berlin","Hamburg","Munich","Cologne","Frankfurt"]
METRICS={
    "urb_cpop1":[("population","DE1001V",2025)],
    "urb_cpopstr":[("median_age","DE1073V",2025)],
    "demo_r_d3dens":[("density","PER_KM2",2024)],
    "urb_clivcon":[("households","DE3001V",2021),("single_pct","DE3002I",2021),
                   ("children_pct","DE3011I",2021),("income_eur","EC3039V",2019)],
    "urb_ctran":[("bike_pct","TT1007V",2016),("commuters","TT1064V",2018)],
    "urb_clma":[("jobs","EC2020V",2024)],
}


def build():
    cities=[dict(city=name,year=2025) for name in NAMES]
    catalog=[]
    for dataset in DATASETS:
        cache=json.loads((SNAP/(dataset+".json")).read_text(encoding="utf-8"))
        raw=cache["data"]
        _,unit,geo,_=raw["id"]
        index={key:dim["category"]["index"] for key,dim in raw["dimension"].items()}
        years=index["time"]
        assert raw["size"][0]==1 and raw["size"][2]==5
        notes=[]
        for field,code,year in METRICS.get(dataset,[]):
            notes.append(f"{field} ({year}, {code})")
            for record,city in zip(cities,REGIONS if geo=="geo" else CITIES):
                position=(index[unit][code]*5+index[geo][city])*len(years)+years[str(year)]
                value=raw["value"][str(position)]
                assert value>0 and (not field.endswith("_pct") or value<=100)
                record[field]=value
        total=raw["size"][1]*raw["size"][2]*raw["size"][3]
        if dataset=="urb_ctran":
            notes.append("TT1079V excluded due to implausible reported distance units")
        catalog.append(dict(name=raw["label"],url=cache["url"],publisher="Eurostat",
            license="Eurostat reuse policy · acknowledge source",
            terms="https://ec.europa.eu/eurostat/help/copyright-notice",
            coverage=f"Five German cities · {min(years)}–{max(years)}",
            classification="Observed public data",retrieved=cache["retrieved"],
            version=raw["updated"],grain="NUTS 3 × year" if geo=="geo" else "City × indicator × year",
            notes=", ".join(notes) or "Archived for reference. Excluded from market ranking.",
            missing_cells=total-len(raw["value"]),source_cells=total))
    metadata=json.loads((ROOT.parent/"app_or_bi/berlin.json").read_text(encoding="utf8"))["metadata"]
    for key,item in metadata.items():
        postal=key=="postleitzahlen"
        catalog.append(dict(name="Berlin postal areas" if postal else "Berlin district boundaries",
            url=item["url"],publisher="Amt für Statistik Berlin-Brandenburg" if postal else "Geoportal Berlin",
            license="CC BY 3.0 DE" if postal else "DL-DE Zero 2.0",
            coverage="Berlin · 2026",classification="Derived from observed public data",
            retrieved=item["fetched"][:10],version=item["version"],grain="Simplified polygon",
            notes="Intersections for four service areas. PLZ may cross district boundaries."))
    weather=json.loads((ROOT.parent/"ingestion/weather.json").read_text())
    catalog.append(dict(name="Hourly rainfall",url=weather["source"],publisher="Deutscher Wetterdienst",
        license="DWD open data · attribution",coverage="Berlin · Sep–Oct 2026",
        classification="Observed public data",retrieved=weather["cached"][:10],
        version=weather["sha256"],grain="Station 00433 × UTC hour",missing_cells=1008-weather["hours"],
        source_cells=1008,notes="Millimetres per hour. One station represents the city."))
    for path,rows in [("catalog",catalog),("cities",cities)]:
        (ROOT/(path+".json")).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf8")
    print(f"{len(catalog)} sources, {len(cities)} markets, {len(cities)*(len(cities[0])-2)} complete indicators.")


if __name__=="__main__":
    build()
