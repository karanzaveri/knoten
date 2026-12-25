"""Discrete two-minute bicycle dispatch decisions using the published Berlin graph."""
import json
import math
import random
import statistics
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

HERE = Path(__file__).parent
MAP = json.loads((HERE.parent/"network/map.json").read_bytes())
NAMES = ["Nearest available", "Earliest feasible", "Batched", "Cost-optimized", "SLA-aware"]
SITES = MAP["hubs"] + MAP["stops"]
FLEET = 24


def distance(a,b):
    return math.hypot((a[0]-b[0])*67.8, (a[1]-b[1])*111.2)


class Roads:
    def __init__(self):
        nodes,edges = {},{}
        for line in MAP["roads"]:
            a,b = [nodes.setdefault(tuple(point),len(nodes)) for point in (line[0],line[-1])]
            length = sum(map(distance,line,line[1:]))
            if a!=b and length < edges.get((a,b),(math.inf,))[0]:
                edges[a,b]=(length,line)
                edges[b,a]=(length,line[::-1])
        self.edges=edges
        starts=[nodes[p["lon"],p["lat"]] for p in SITES]
        matrix=csr_matrix(([v[0] for v in edges.values()],tuple(zip(*edges))),shape=(len(nodes),len(nodes)))
        self.starts=starts
        costs,self.pred=dijkstra(matrix,indices=starts,return_predecessors=True)
        self.km=costs[:,starts]
        assert np.isfinite(self.km).all()
        self.routes={}

    def path(self,a,b):
        if (a,b) not in self.routes:
            node=self.starts[b]
            lines=[]
            while node!=self.starts[a]:
                prev=self.pred[a,node]
                lines.append(self.edges[prev,node][1])
                node=prev
            points=[(SITES[a]["lon"],SITES[a]["lat"])]
            for line in lines[::-1]:
                points.extend(line[1:])
            assert abs(sum(map(distance,points,points[1:]))-self.km[a,b])<1e-5
            self.routes[a,b]=points
        return self.routes[a,b]


def arrivals(roads,seed,size):
    rng=random.Random(seed)
    destinations=rng.choices(range(8,len(SITES)),weights=[s["weight"] for s in SITES[8:]],k=size)
    orders=[]
    for customer,stop in enumerate(destinations):
        placed=rng.triangular(0,120,67)
        site=rng.choice(np.argsort(roads.km[stop,:8])[:3].tolist())
        prep=rng.uniform(4,11)+(8 if site==2 and 45<=placed<90 else 0)
        orders.append((placed,site,stop,placed+prep,customer))
    return sorted(orders)


def simulate(roads,orders,policy,storm=False,record=False):
    started=time.perf_counter()
    positions=[i%8 for i in range(FLEET)]
    free=[0.]*FLEET
    inventory=[22]*8
    queue=[]
    trips=[]
    times=[]
    stockouts=received=batches=0
    busy=km=0.
    for now in range(0,180,2):
        while received<len(orders) and orders[received][0]<=now:
            order=orders[received]
            received+=1
            if inventory[order[1]]>0:
                inventory[order[1]]-=1
                queue.append(order)
            else:
                stockouts+=1
        queue=[q for q in queue if now-q[0]<35]
        idle=[i for i,t in enumerate(free) if t<=now]
        if not queue or not idle:
            continue
        pace=60/(12 if storm and 40<=now<110 else 17)

        def evaluate(i,j):
            placed,site,stop,ready,_=queue[j]
            pickup=roads.km[positions[i],site]
            trip=roads.km[site,stop]
            end=max(now+pickup*pace,ready)+2+trip*pace+1
            late=max(0,end-placed-45)
            if policy==0:
                return pickup
            if policy==3:
                return .3*(end-now)+.18*(pickup+trip)+4*(late>0)+.15*late-.2*(now-placed)
            if policy==4:
                return (end-now)-2*(now-placed)-trip*pace+.35*late
            return end
        if policy==3:
            matrix=[[evaluate(i,j) for j in range(len(queue))] for i in idle]
            assignments=[(idle[row],int(col)) for row,col in zip(*linear_sum_assignment(matrix))]
        else:
            assignments=[]
            pending=list(range(len(queue)))
            while pending and idle:
                if policy==0:
                    j=pending[0]
                    i=min(idle,key=lambda i:evaluate(i,j))
                else:
                    _,i,j=min((evaluate(i,j),i,j) for i in idle for j in pending)
                assignments.append((i,j))
                pending.remove(j)
                idle.remove(i)
        selected={j for _,j in assignments}
        for courier,j in assignments:
            _,site,stop,ready,_=queue[j]
            batch=[j]
            if policy==2:
                candidates=[(roads.km[stop,q[2]],index) for index,q in enumerate(queue)
                    if index not in selected and site==q[1] and q[3]<=ready+3]
                if candidates and min(candidates)[0]<=2:
                    extra=min(candidates)[1]
                    selected.add(extra)
                    batch.append(extra)
                    batches+=1
            at=now
            for leg,index in enumerate([None]+batch):
                origin=positions[courier]
                destination=site if index is None else queue[index][2]
                length=roads.km[origin,destination]
                end=at+pace*length
                if record and length>0:
                    trips.append(dict(courier=int(courier),start=round(float(at),3),end=round(float(end),3),
                        path=roads.path(origin,destination),merchant=SITES[site]["name"],orders=len(batch),
                        leg="pickup" if index is None else "drop",customer=None if index is None else queue[index][4]))
                km+=length
                positions[courier]=destination
                if index is None:
                    at=max(end,max(queue[t][3] for t in batch))+2
                else:
                    at=end+1
                    times.append(at-queue[index][0])
            free[courier]=at
            busy+=at-now
        queue=[q for j,q in enumerate(queue) if j not in selected]
    overtime=sum(max(0,t-180) for t in free)
    paid=180*FLEET+overtime
    delivered=len(times)
    ontime=sum(t<=45 for t in times)
    margin=10*delivered-4*(delivered-ontime)-3*(len(orders)-delivered)-.18*km-.30*paid
    metrics=dict(margin=margin,minutes=statistics.mean(times),utilization=100*busy/paid,
        reliability=100*ontime/len(orders),delivered=delivered,orders=len(orders),km=km,
        stockouts=stockouts,batches=batches,ms=(time.perf_counter()-started)*1000)
    assert 0<=ontime<=delivered<=len(orders)-stockouts and 0<=busy<=paid+.001
    return metrics,dict(trips=trips)


def build():
    started=time.perf_counter()
    roads=Roads()
    graph_ms=(time.perf_counter()-started)*1000
    rows=[]
    runs=[]
    for seed in range(30):
        orders=arrivals(roads,seed,140)
        results=[]
        for policy in range(5):
            metrics,_=simulate(roads,orders,policy)
            storm,_=simulate(roads,orders,policy,storm=True)
            metrics["storm_margin"]=storm["margin"]
            metrics["delta"]=metrics["margin"]-(results[0]["margin"] if policy else metrics["margin"])
            results.append(metrics)
            if seed==0:
                _,run=simulate(roads,orders,policy,record=True)
                runs.append(run)
        rows.append(results)
    policies=[]
    for policy,name in enumerate(NAMES):
        group=[r[policy] for r in rows]
        metrics={key:round(float(np.mean([r[key] for r in group])),2) for key in group[0]}
        half=2.045*statistics.stdev(r["delta"] for r in group)/math.sqrt(len(group))
        metrics.update(name=name,ci_low=round(metrics["delta"]-half,2),ci_high=round(metrics["delta"]+half,2))
        policies.append(metrics)
        print(metrics)
    output=HERE/"results.json"
    output.write_text(json.dumps(dict(policies=policies,runs=runs,graph_ms=round(graph_ms,2),seeds=30),separators=(",",":")))
    print(graph_ms,output.stat().st_size)


if __name__=="__main__":
    build()
