"""Run from the repository root after ingestion/geo.py."""
import gzip
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
import requests
import numpy as np
from shapely.geometry import shape
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.spatial import cKDTree

ROOT=Path(__file__).parent
manifest={}
def retrieve(key,service,layer,extent):
    url=f"https://gdi.berlin.de/services/wfs/{service}?service=WFS&version=2.0.0&request=GetFeature&typeNames={service}:{layer}&outputFormat=application/json&srsName=EPSG:4326&bbox={extent},EPSG:4326"
    path=Path(f"data/{key}.json")
    if not path.exists():
        r=requests.get(url,timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    data=json.loads(path.read_bytes())
    assert len(data["features"])==int(data["numberMatched"])
    manifest[key]=dict(url=url,features=len(data["features"]),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                       retrieved=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())
    return data["features"]

features=retrieve("detail","detailnetz","c_strassenabschnitte","13.28,52.44,13.55,52.60")
blocks=retrieve("density","ua_einwohnerdichte_2024","ua_einwohnerdichte_2024","13.30,52.46,13.53,52.57")
nodes={}
edges={}
coords={}
roads=[]
for row in features:
    p=row["properties"]
    if p["strassenklasse2"] not in ("STRA","BRUE","TUN") or not p["laenge"]:
        continue
    line=[[round(x,5),round(y,5)] for x,y in row["geometry"]["coordinates"]]
    roads.append(line)
    a,b=[nodes.setdefault(p[k],len(nodes)) for k in ("beginnt_bei_vp","endet_bei_vp")]
    coords[a],coords[b]=line[0],line[-1]
    if p["verkehrsrichtung"]!="G":
        edges[a,b]=(p["laenge"],line)
    if p["verkehrsrichtung"]!="R":
        edges[b,a]=(p["laenge"],line[::-1])

def matrix(items):
    a,b=zip(*items)
    return csr_matrix(([v[0] for v in items.values()],(a,b)),shape=(len(nodes),len(nodes)))
_,labels=connected_components(matrix(edges),connection="strong")
main=np.where(labels==np.bincount(labels).argmax())[0]
scale=np.array([67800,111200])
tree=cKDTree(np.array([coords[i] for i in main])*scale)
def snap(lon,lat):
    return int(main[tree.query(np.array([lon,lat])*scale)[1]])

sites=[("Moabit",13.345,52.527),("Wedding",13.36,52.55),("Mitte",13.403,52.518),
       ("Prenzlauer Berg",13.425,52.544),("Friedrichshain",13.455,52.512),
       ("Kreuzberg",13.40,52.493),("Schöneberg",13.35,52.483),("Neukölln",13.44,52.478)]
hids=[snap(x,y) for _,x,y in sites]
hubs=[dict(name=s[0],lon=coords[i][0],lat=coords[i][1],fixed_eur=330+20*j) for j,(s,i) in enumerate(zip(sites,hids))]
cells={}
for row in blocks:
    p=row["properties"]
    if not p["ew2024"] or p["ew2024"]<0:
        continue
    pt=shape(row["geometry"]).centroid
    if 13.30<=pt.x<13.53 and 52.46<=pt.y<52.57:
        key=(int((pt.x-13.30)*40),int((pt.y-52.46)*60))
        cells.setdefault(key,[]).append((pt.x,pt.y,p["ew2024"],p["alter_18_u65"] or 0))

def polygon_index(name,prop):
    return [(shape(f["geometry"]),f["properties"][prop]) for f in json.loads(Path("data/"+name+".json").read_bytes())["features"]]
districts=polygon_index("alkis_bezirke","namgem")
postal=polygon_index("postleitzahlen","plz")
from shapely.geometry import Point
stops=[]
sids=[]
for i,points in enumerate(cells.values()):
    x,y,pop,work=np.array(points).T
    node=snap(np.average(x,weights=pop),np.average(y,weights=pop))
    lon,lat=coords[node]
    point=Point(lon,lat)
    district=next((v for g,v in districts if g.covers(point)),"Unknown")
    code=next((v for g,v in postal if g.covers(point)),"Unknown")
    stops.append(dict(name=f"{district} {i+1}",district=district,plz=code,lon=lon,lat=lat,
                      weight=int(pop.sum()),population=int(pop.sum()),working_age=int(work.sum())))
    sids.append(node)
allpaths={}
for vehicle in ["car","bike"]:
    graph=edges.copy()
    if vehicle=="bike":
        for (a,b),(length,line) in edges.items():
            graph.setdefault((b,a),(length,line[::-1]))
    for blocked in [False,True]:
        if blocked:
            graph={k:v for k,v in graph.items() if not (13.38<coords[k[0]][0]<13.42 and
                    (coords[k[0]][1]-52.51)*(coords[k[1]][1]-52.51)<=0)}
        dist,pred=dijkstra(matrix(graph),indices=hids,return_predecessors=True)
        paths=[]
        for j,origin in enumerate(hids):
            lines=[]
            for dest in sids:
                path=[]
                while dest!=origin:
                    prev=pred[j,dest]
                    assert prev>=0
                    path.append(graph[prev,dest][1])
                    dest=prev
                lines.append([coords[origin]]+[xy for segment in reversed(path) for xy in segment[1:]])
            paths.append(lines)
        allpaths[vehicle+str(int(blocked))]=dict(km=(dist[:,sids]/1000).round(4).tolist(),lines=paths)
with gzip.open(ROOT/"paths.json.gz","wt",encoding="utf8") as f:
    json.dump(allpaths,f,separators=(",",":"))
base=dict(metadata=manifest,roads=roads,hubs=hubs,stops=stops,routes=[])
(ROOT/"map.json").write_text(json.dumps(base,separators=(",",":")),encoding="utf8")
print(len(roads),len(stops),sum(s["weight"] for s in stops))
