"""Monte Carlo laboratory. Independent replication is the uncertainty unit."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

def study(stress=False,seed=19):
    rng=np.random.default_rng(seed)
    rows=[]
    def record(method,values,truth):
        rows.append(dict(method=method,truth=truth,estimate=values.mean(),bias=values.mean()-truth,
            sd=values.std(ddof=1),p025=np.quantile(values,.025),p975=np.quantile(values,.975)))
    shape=(300,400)
    pre=rng.normal(6,3,shape)
    noise=rng.normal(0,2,shape)
    treated=np.arange(400)%2
    def contrast(x):
        return x[:,1::2].mean(1)-x[:,::2].mean(1)
    post=.85*pre+noise+treated
    record("Randomized difference",contrast(post),1.)
    record("CUPED",contrast(post-.85*pre),1.)
    record("Difference in differences",contrast(post-pre+stress*.6*treated),1.)
    # One treated block per pair, randomized order. Carryover contaminates the next block.
    first=rng.integers(0,2,(300,100))
    assignment=np.stack([first,1-first],axis=2).reshape(300,200)
    previous=np.pad(assignment[:,:-1],((0,0),(1,0)))
    y=np.repeat(rng.normal(4,2,(300,100)),2,axis=1)+assignment+stress*.8*previous+rng.normal(size=assignment.shape)
    record("Paired switchback",((2*assignment-1)*y).mean(1)*2,1.)
    spill=stress*.7*(1-treated)
    record("Shared courier pool",contrast(post+spill),1.)
    # Evaluate customer-level treatment effects on unseen features against the known response.
    x=rng.normal(size=(5000,2))
    t=rng.integers(0,2,len(x))
    tau=1.8*(x[:,0]>0)-.7
    y=4+x[:,1]+t*tau+rng.normal(size=len(x))
    predictions=[]
    for arm in [0,1]:
        mask=(t==arm)&(np.arange(len(t))<4000)
        model=RandomForestRegressor(n_estimators=40,min_samples_leaf=40,random_state=seed)
        predictions.append(model.fit(x[mask],y[mask]).predict(x[4000:]))
    uplift=predictions[1]-predictions[0]
    return pd.DataFrame(rows).set_index("method"),dict(rmse=np.mean((uplift-tau[4000:])**2)**.5,
        targeted=np.mean(tau[4000:]*(uplift>0)),universal=tau[4000:].mean())
