import numpy as np
import pandas as pd

def draws(prediction, uplift, disruption, seed, runs=200):
    rng=np.random.default_rng(seed)
    common=rng.lognormal(-.005,.1,(runs,1))
    demand=rng.poisson(prediction*common*(1+uplift))
    travel=rng.uniform(11,17,demand.shape)+disruption
    service=rng.uniform(5,9,demand.shape)
    return demand,travel+service

def simulate(staff,demand,duration):
    queue=np.zeros(len(demand))
    late=np.zeros(len(demand))
    backlog=[]
    for h in range(24):
        capacity=np.floor(60*staff[h]/duration[:,h])
        arrivals=demand[:,h]
        # Uniform arrivals. Mark new orders whose expected completion exceeds 45 minutes.
        tolerance=np.maximum(0,(45-duration[:,h])*staff[h]/duration[:,h])
        growth=arrivals-capacity
        start=queue
        end=np.maximum(0,queue+growth)
        fraction=np.where(growth>=0,(end-tolerance)/np.maximum(1,growth),
                          (start-tolerance)/np.maximum(1,-growth))
        fraction=np.where(growth==0,start>tolerance,fraction)
        late+=arrivals*np.clip(fraction,0,1)
        queue=end
        backlog.append(queue.mean())
    volume=demand.sum(axis=1)
    cost=staff.sum()*18
    margin=volume*8-cost-late*5-queue*12
    return dict(cost=cost,margin=margin,sla=1-late/np.maximum(volume,1),queue=np.array(backlog))

def compare(prediction, uplift=0, disruption=0, budget=1., seed=42):
    base=np.maximum(1,np.ceil(prediction.reshape(6,4).mean(axis=1)*.38)).astype(int)
    limit=max(6,int(base.sum()*budget))
    training=draws(prediction,uplift,disruption,seed,60)
    # Coordinate search with a fixed total shift cap. Use common random numbers.
    current=base.copy()
    def score(plan):
        return simulate(plan.repeat(4),*training)["margin"].mean()
    steps=np.eye(6,dtype=int)
    while current.sum()>limit:
        candidates=[current-step for step in steps if (current-step).min()>=1]
        current=max(candidates,key=score)
    for iteration in range(100):
        candidates=[current-step for step in steps if (current-step).min()>=1]
        if current.sum()<limit:
            candidates.extend(current+steps)
        if not candidates:
            break
        scores=[score(c) for c in candidates]
        best=int(np.argmax(scores))
        if scores[best]<=score(current):
            break
        current=candidates[best]
    validation=draws(prediction,uplift,disruption,seed+1)
    return [(plan.repeat(4),simulate(plan.repeat(4),*validation)) for plan in [base,current]]
