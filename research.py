"""Validate uncapacitated p-median on OR-Library. Retain scores only."""
from pathlib import Path
import json
from time import perf_counter
import requests
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
from scipy.sparse.csgraph import shortest_path

base="https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/"
def read(name):
    response=requests.get(base+name+".txt",timeout=30)
    response.raise_for_status()
    return response.text.strip().splitlines()

lines=read("pmed1")
optimum=int(next(line.split()[-1] for line in read("pmedopt") if line.split() and line.split()[0].lower() in ("pmed1","1")))
n,m,p=map(int,lines[0].split())
graph=np.full((n,n),np.inf)
np.fill_diagonal(graph,0)
for line in lines[1:]:
    a,b,c=map(int,line.split())
    graph[a-1,b-1]=graph[b-1,a-1]=c
results={}
for method in ["D","FW"]:
    t=perf_counter()
    d=shortest_path(graph,method=method,directed=False)
    results[method+"_ms"]=round(1000*(perf_counter()-t),3)
    if method=="D":
        reference=d
    else:
        assert np.array_equal(d,reference)
selected=[]
for _ in range(p):
    selected.append(min(set(range(n))-set(selected),key=lambda j:d[selected+[j]].min(axis=0).sum()))
heuristic=d[selected].min(axis=0).sum()
matrix=lil_matrix((1+n+n*n,n+n*n))
matrix[0,:n]=1
for i in range(n):
    for j in range(n):
        col=n+i*n+j
        matrix[1+j,col]=1
        matrix[1+col,col]=1
        matrix[1+col,i]=-1
t=perf_counter()
solution=milp(np.r_[np.zeros(n),d.ravel()],integrality=np.r_[np.ones(n),np.zeros(n*n)],
    bounds=Bounds(0,1),constraints=LinearConstraint(matrix.tocsr(),np.r_[p,np.ones(n),np.full(n*n,-np.inf)],np.r_[p,np.ones(n),np.zeros(n*n)]))
assert solution.success and abs(solution.fun-optimum)<.01
results.update(solver_ms=round((perf_counter()-t)*1000,2),nodes=n,sites=p,greedy=int(heuristic),exact=int(round(solution.fun)),published=optimum)
print(results)
Path("web/benchmark.json").write_text(json.dumps(results,indent=2))
