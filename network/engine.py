"""Berlin location allocation model using cached road paths."""
import json,gzip
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import lil_matrix

ROOT=Path(__file__).parent
MAP=json.loads((ROOT/"map.json").read_bytes())
PATHS=json.loads(gzip.decompress((ROOT/"paths.json.gz").read_bytes()))

@lru_cache(maxsize=32)
def solve(mode="median",k=2,minutes=20,weather=1.,vehicle="bike",closure=False,anchor=None):
    if mode not in ("median","coverage","cost") or vehicle not in ("bike","car"):
        raise ValueError("Invalid mode or vehicle")
    if type(k)!=int or not 1<=k<=8 or not 1<=minutes<=120 or not .5<=weather<=3:
        raise ValueError("Invalid location settings")
    paths=PATHS[vehicle+str(int(bool(closure)))]
    km=np.array(paths["km"])
    time=km*weather*60/(17 if vehicle=="bike" else 24)+3
    h,n=time.shape
    population=np.array([p["weight"] for p in MAP["stops"]])
    orders=population*.0005
    fixed=np.array([p["fixed_eur"] for p in MAP["hubs"]])
    variable=time*.25+km*.14
    score={"median":time,"coverage":(time>minutes).astype(float),"cost":variable+4*(time>minutes)}[mode]
    # One indivisible zone per hub assignment. Each open site accepts at most 1,000 daily orders.
    mat=lil_matrix((1+n+h+h*n,h+h*n))
    mat[0,:h]=1
    for i in range(h):
        mat[1+n+i,i]=-1000
        for j in range(n):
            col=h+i*n+j
            mat[1+j,col]=1
            mat[1+n+i,col]=orders[j]
            mat[1+n+h+i*n+j,col]=1
            mat[1+n+h+i*n+j,i]=-1
    lower=np.r_[k,np.ones(n),np.full(h+h*n,-np.inf)]
    upper=np.r_[k,np.ones(n),np.zeros(h+h*n)]
    required=np.zeros(h+h*n)
    if anchor:
        required[[site["name"] for site in MAP["hubs"]].index(anchor)]=1
    result=milp(np.r_[fixed if mode=="cost" else np.zeros(h),(score*orders).ravel()],
        integrality=np.ones(h+h*n),bounds=Bounds(required,1),constraints=LinearConstraint(mat.tocsr(),lower,upper),
        options={"time_limit":4})
    if not result.success:
        raise RuntimeError(result.message)
    chosen=np.flatnonzero(result.x[:h]>.5)
    alloc=result.x[h:].reshape(h,n).argmax(0)
    if mode=="coverage":
        # All demand fits at each site. Select the shortest trip among equal coverage allocations.
        alloc=chosen[time[chosen].argmin(axis=0)]
    keys=alloc,np.arange(n)
    served=time[keys]<=minutes
    mean=lambda a:round(float(np.average(a,weights=population)),2)
    costs=float(fixed[chosen].sum()+orders@(variable[keys]+4*~served))
    hubs=[dict(MAP["hubs"][i],orders=round(float(orders[alloc==i].sum()),1)) for i in chosen]
    stops=[]
    routes=[]
    direct=[]
    for j,s in enumerate(MAP["stops"]):
        i=alloc[j]
        hub=MAP["hubs"][i]
        stops.append(dict(s,hub=hub["name"],minutes=round(float(time[i,j]),2),covered=bool(served[j])))
        routes.append(paths["lines"][i][j])
        direct.append(np.hypot((s["lon"]-hub["lon"])*67.8,(s["lat"]-hub["lat"])*111.2))
    heuristic=np.argsort(time@population)[:k]
    margin=float(orders.sum()*8-costs)
    return dict(routes=routes,hubs=hubs,stops=stops,coverage=mean(100*served),travel_minutes=mean(time[keys]),
        cost_eur=round(costs,2),margin_eur=round(margin,2),distance_km=mean(km[keys]),direct_km=mean(direct),
        heuristic_minutes=mean(time[heuristic].min(0)),population=int(population.sum()),
        break_even_eur=round(costs/orders.sum(),2),orders=round(orders.sum(),1),
        low_margin_eur=round(.8*margin-.2*fixed[chosen].sum(),2))

if __name__=="__main__":
    import time
    for mode in ("median","coverage","cost"):
        start=time.perf_counter()
        plan=solve(mode)
        print(mode,round(time.perf_counter()-start,3),{k:v for k,v in plan.items() if k not in ["routes","stops"]})
        if mode=="median":
            MAP["routes"]=plan["routes"]
            (ROOT/"map.json").write_text(json.dumps(MAP,separators=(",",":")),encoding="utf8")
