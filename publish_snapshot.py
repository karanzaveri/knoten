"""Freeze the approved subset of the full warehouse for GitHub Pages."""
import gzip
import json
from pathlib import Path
from itertools import product
from platform_server import operations, calculate, ask, CITIES, FOLDER

def write(name,value):
    raw=json.dumps(value,default=lambda v:v.item(),allow_nan=False,separators=(",",":")).encode()
    Path("public_cache").mkdir(exist_ok=True)
    (Path("public_cache")/(name+".json.gz")).write_bytes(gzip.compress(raw,mtime=0))
    print(name,len(raw),flush=True)

if __name__=="__main__":
    assert FOLDER.name=="full"
    write("answers",{q:ask(q) for q in ["orders","margin","sla","leakage"]})
    for city in CITIES:
        write(city,{str(t):operations(city,t) for t in range(900,1440,15)})
        write(city+"-lab",{f"{topic}-{stress}":calculate(topic,city,stress,"median",2,20,"bike",False)
            for topic,stress in product(["customer","commercial","twin","causal","forecast","policy"],[0,20,50])})
    for route in ["hub","expansion"]:
        for k in [1,2,3]:
            write(route+str(k),{f"{mode}-{closure}":calculate(route,"Berlin",0,mode,k,20,"bike",bool(closure))
                for mode,closure in product(["median","coverage","cost"],[0,1])})
