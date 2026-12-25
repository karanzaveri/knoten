import json
from pathlib import Path
from shapely.geometry import shape, mapping
from shapely import make_valid

def layer(name, field):
    source=json.loads(Path(f"data/{name}.json").read_text(encoding="utf8"))
    metadata[name]={key:source[key] for key in ["url","version","fetched"]}
    return {f["properties"][field]:make_valid(shape(f["geometry"])) for f in source["features"]}

metadata={}
districts=layer("alkis_bezirke","namgem")
postal=layer("postleitzahlen","plz")
zones=[]
for code,district in zip(["10115","10435","10997","12043"],["Mitte","Pankow","Friedrichshain-Kreuzberg","Neukölln"]):
    polygon=postal[code].intersection(districts[district])
    if polygon.area>0:
        zones.append(dict(plz=code,bezirk=district,geometry=mapping(polygon.simplify(.00004))))
print(list(districts),len(zones))
if len(zones)==4:
    Path("app_or_bi/berlin.json").write_text(json.dumps(dict(metadata=metadata,zones=zones,
        districts={k:mapping(v.simplify(.00045)) for k,v in districts.items()})),encoding="utf8")
