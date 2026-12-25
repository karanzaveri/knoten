"""Multiple-choice mixed integer program for two zones and one four-hour block."""
from itertools import product
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

def optimize(hourly,wage=18.,fuel=1.75,vat=.19,vehicle=.22,premium=0.,speed=1.,budget=1.2):
    # Rows are core and outer. Demand is the held-out model prediction.
    baseline=np.maximum(1,np.ceil(hourly.mean(axis=1)*.38)).astype(int)
    menu=[]
    for z in range(2):
        levels=sorted(set(max(1,round(baseline[z]*r)) for r in [.8,1,1.15,1.35,1.55]))
        for staff,fee,voucher,basket,coverage,promise in product(
                levels,[2,3,4],[0,1.5],[10,25],[.8,1],[45,60]):
            menu.append((z,staff,fee,voucher,basket,coverage,promise))
    frame=pd.DataFrame(menu,columns="zone staff fee voucher basket coverage promise".split())
    zone,staff,fee,voucher,basket,coverage,promise=[frame[k].to_numpy()[:,None] for k in frame]
    base_idx=frame.index[(frame.staff==baseline[frame.zone])&(frame.fee==2)&(frame.voucher==0)&
                         (frame.basket==10)&(frame.coverage==1)&(frame.promise==45)].to_numpy()

    def evaluate(seed):
        rng=np.random.default_rng(seed)
        demand_multiplier=coverage*(1-.09*(fee-2)+.055*voucher-.012*(basket-10)-.004*(promise-45))
        queue=volume=misses=0
        for h in range(4):
            orders=hourly[zone,h]*demand_multiplier*rng.lognormal(-.01125,.15,(1,250))
            minutes=(20+zone*3)*speed*rng.uniform(.9,1.15,(1,250))
            capacity=staff*60/minutes
            end=np.maximum(0,queue+orders-capacity)
            wait=(queue+end)*.5*minutes/staff
            misses=misses+orders/(1+np.exp(np.clip((promise-wait-minutes)/5,-50,50)))
            queue=end
            volume=volume+orders
        sla=1-misses/np.maximum(volume,.00001)
        repeat=np.clip(.32-.035*(fee-2)+.025*voucher-.002*(basket-10)-.18*(1-sla)-.002*(promise-45),0,1)
        cost=staff*4*wage*(1+premium)
        margin=volume*(6+fee/(1+vat)-voucher+.08*(basket-10)-vehicle*3*.075*fuel)-cost-5*misses-12*queue
        return volume,margin,sla,repeat

    volume,profit,sla,repeat=evaluate(122)
    def weighted(rate):
        return (volume*rate).mean(axis=1)
    constraints=np.vstack([(zone[:,0]==i).astype(float) for i in [0,1]]+[
        staff[:,0],weighted(sla-.8),weighted(repeat-.23),weighted(voucher),coverage[:,0]])
    cap=int(baseline.sum()*budget)
    result=milp(-profit.mean(axis=1),integrality=np.ones(len(frame)),bounds=Bounds(0,1),
        constraints=LinearConstraint(constraints,[1,1,0,0,0,0,1.8],
        [1,1,cap,np.inf,np.inf,hourly.sum()*.6,2]))
    if not result.success:
        return None,None
    chosen=np.flatnonzero(result.x>.5)
    volume,profit,sla,repeat=evaluate(123)
    rows=[]
    fixed=frame[(frame.fee==2)&(frame.voucher==0)&(frame.basket==10)&(frame.coverage==1)&(frame.promise==45)]
    heuristic=base_idx.copy()
    score=evaluate(122)[1].mean(axis=1)
    while True:
        neighbors=[]
        for z in range(2):
            options=fixed[fixed.zone==z].index.to_list()
            i=options.index(heuristic[z])
            for j in [i-1,i+1]:
                if 0<=j<len(options):
                    candidate=heuristic.copy()
                    candidate[z]=options[j]
                    if frame.staff[candidate].sum()<=cap:
                        neighbors.append(candidate)
        if not neighbors:
            break
        best=max(neighbors,key=lambda idx:score[idx].sum())
        if score[best].sum()<=score[heuristic].sum():
            break
        heuristic=best
    for label,idx in [("Usual",base_idx),("Staff only",heuristic),("Joint plan",chosen)]:
        net=profit[idx].sum(0)
        rows.append(dict(plan=label,margin=net.mean(),downside=np.quantile(net,.1),
            orders=volume[idx].sum(0).mean(),on_time=weighted(sla)[idx].sum()/volume[idx].sum(0).mean(),
            repeat=weighted(repeat)[idx].sum()/volume[idx].sum(0).mean(),staff=frame.staff[idx].sum()))
    return frame.loc[chosen],pd.DataFrame(rows).set_index("plan")
