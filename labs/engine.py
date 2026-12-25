"""Bounded analyses shared by the public UI and reproducibility tests."""
from functools import lru_cache
import os
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from app_or_bi.policy import optimize
from app_or_bi.causal import study


def folder():
    default = "data/full" if Path("data/full/backtest.parquet").exists() else "data/demo"
    return Path(os.getenv("NETWORK_PATH", default))


def forecast(frame, stress):
    frame = frame.copy()
    frame["actual"] = frame.demand*(1+stress/100)
    frame["day"] = frame.ts.dt.date
    names = {"seasonal":"Last week", "mean4":"Four-week mean", "forecast":"Poisson boosting"}
    rows = []
    for key, name in names.items():
        residual = frame[key]-frame.actual
        daily = residual.groupby(frame.day).sum()
        rows.append({"Model":name, "Zone MAE":round(residual.abs().mean(),2),
                     "Zone WAPE":f"{residual.abs().sum()/frame.actual.sum():.1%}",
                     "City day MAE":round(daily.abs().mean(),1),
                     "RMSE":round((residual.pow(2).mean())**.5,2)})
    periods = frame.groupby("origin")
    drift = [abs(part.forecast-part.actual).mean() for _,part in periods]
    latest = frame[frame.day==frame.day.max()].groupby("hour")
    series = [dict(label=f"{hour:02}:00", value=round(g.forecast.sum(),1),
                   actual=round(g.actual.sum(),1), low=round(g.lower.sum(),1),high=round(g.upper.sum(),1))
              for hour,g in latest]
    winner = min(rows,key=lambda r:r["Zone MAE"])
    return dict(title="How much demand can we anticipate?",
                insight=f"{winner['Model']} has the lowest hourly zone error. Boosting MAE moved from "
                        f"{drift[0]:.2f} to {drift[-1]:.2f} orders between the first and last folds.",
                metrics={"Boosting WAPE":rows[-1]["Zone WAPE"],"Seasonal WAPE":rows[0]["Zone WAPE"],
                         "90% coverage":f"{frame.actual.between(frame.lower,frame.upper).mean():.1%}",
                         "Daily MAE":str(rows[-1]["City day MAE"])},
                rows=rows,series=series,
                notes=f"Three rolling weeks. Stress raises realized volume by {stress}% with forecasts frozen. "
                      "City totals sum zone forecasts. Nov 30 UTC bands add zone bounds. Coverage is measured per zone hour.")


def twin(frame,stress):
    # A fluid queue across both service areas, with paired random numbers across policies.
    peak = frame[frame.ts.dt.day==30].groupby("hour").forecast.sum().to_numpy()
    rng = np.random.default_rng(98)
    demand = rng.poisson(peak*rng.lognormal(-.005,.10,(300,1))*(1+stress/100))
    prep = rng.uniform(5,9,demand.shape)
    travel = rng.uniform(11,17,demand.shape)
    shifts = np.maximum(1,np.ceil(peak.reshape(6,4).mean(1)*.38)).repeat(4)
    # Loss of 15 minutes per four-hour shift to breaks, spread evenly across staff.
    rows,results = [],[]
    for name,extra,delay,availability,expand in [
            ("Usual",0,0,1,0),("Storm",0,8,1,0),("Courier shortage",0,0,.8,0),
            ("Slow preparation",0,6,1,0),("Closure",0,12,1,0),
            ("Extra shifts",.15,0,1,0),("Second hub",0,0,1,1)]:
        staff = np.ceil(shifts*(1+extra))
        queue = np.zeros(300)
        total = demand.sum(1)
        cancelled = np.zeros(300)
        late = np.zeros(300)
        traces=[]
        for h in range(24):
            incident = delay if 16<=h<20 else 0
            minutes = prep[:,h]+travel[:,h]*(1-.2*expand)+incident
            capacity = np.minimum(staff[h]*availability*56.25/minutes, peak.max()*(.9+.5*expand))
            abandoned = queue*.10
            cancelled+=abandoned
            waiting = queue-abandoned+demand[:,h]
            served = np.minimum(capacity,waiting)
            end = waiting-served
            expected = minutes+30*(queue+end)/capacity
            late += served/(1+np.exp(np.clip((45-expected)/5,-50,50)))
            queue=end
            traces.append(queue)
        cancelled+=queue
        net=8*(total-cancelled)-late*5-cancelled*3-staff.sum()*18-expand*800
        results.append(net)
        diff=net-results[0]
        half=1.96*diff.std(ddof=1)/np.sqrt(len(diff))
        rows.append({"Plan":name,"Margin €":round(net.mean()),"Δ €":round(diff.mean()),
                     "95% CI €":f"{diff.mean()-half:,.0f} to {diff.mean()+half:,.0f}",
                     "On time":f"{1-(late+cancelled).sum()/total.sum():.1%}",
                     "Cancelled":f"{cancelled.sum()/total.sum():.1%}"})
        if name=="Usual":
            series=[dict(label=f"{h:02}:00",value=round(q.mean(),1),low=round(np.quantile(q,.1),1),
                         high=round(np.quantile(q,.9),1)) for h,q in enumerate(traces)]
    best=max(rows,key=lambda x:x["Margin €"])
    return dict(title="What keeps the evening queue moving?",
                insight=f"{best['Plan']} leads on daily contribution at €{best['Margin €']:,}. "
                        "Check service reliability and cancellations before committing.",
                metrics={"Demand":f"{demand.sum(1).mean():,.0f}","On time":rows[0]["On time"],
                         "Usual margin":f"€{results[0].mean():,.0f}","Best change":f"€{best['Δ €']:+,}"},
                rows=rows,series=series,
                notes=f"Nov 30 UTC · {stress}% demand shock · 300 paired days. Chart shows usual queue with 10th–90th percentiles. "
                      "Evening shocks apply 16–20 UTC. A second hub costs €800 daily and cuts travel by 20% in this scenario.")


def commercial(frame,stress):
    selected=frame[(frame.ts.dt.day==30)&frame.hour.between(16,19)]
    hourly=selected.pivot(index="zone",columns="hour",values="forecast").values*(1+stress/100)
    candidates=[]
    for budget in [1.,1.2,1.5]:
        _,table=optimize(hourly,budget=budget)
        if table is None:
            continue
        for key,row in table.iterrows():
            candidates.append({"Policy":key,"Cap":f"{budget:.0%}",**row.to_dict()})
    if not candidates:
        return dict(title="Capacity constraint",insight="No plan meets the volume and service constraints. Reduce the demand shock.",
                    metrics={"Stress":f"{stress}%"},rows=[],notes="No feasible plan across tested budgets.")
    df=pd.DataFrame(candidates).drop_duplicates(["margin","on_time","repeat","downside"])
    objectives=df[["margin","on_time","repeat","downside"]].to_numpy()
    best=df.loc[df.margin.idxmax()]
    rows=[]
    for i,(_,r) in enumerate(df.iterrows()):
        dominated=((objectives>=objectives[i]).all(1)&(objectives>objectives[i]).any(1)).any()
        rows.append({"Policy":r.Policy,"Shift cap":r.Cap,"Margin €":round(r.margin),
                     "P10 €":round(r.downside),"On time":f"{r.on_time:.1%}",
                     "Repeat":f"{r['repeat']:.1%}","Frontier":"No" if dominated else "Yes"})
    return dict(title="Which operating policy earns its keep?",
                insight=f"{best.Policy} leads on expected contribution. Repeat purchase moves "
                        f"{100*(best['repeat']-df.iloc[0]['repeat']):+.1f} points versus usual. Test price sensitivity before rollout.",
                metrics={"Expected margin":f"€{best.margin:,.0f}","P10":f"€{best.downside:,.0f}",
                         "On time":f"{best.on_time:.1%}","Repeat proxy":f"{best['repeat']:.1%}"},
                rows=rows,notes="Nov 30, 16–20 UTC. Each distinct policy appears once. Pareto ranking maximizes mean margin, "
                                "downside, promise adherence and repeat proxy. Plans can offer different delivery windows.")


def customer(frame,stress):
    with duckdb.connect(config={"threads":2,"memory_limit":"1GB"}) as con:
        cohort=con.execute("""
          with purchases as (
            select customer,min(ts) as first_order,count(*) as orders,
              min(ts) filter(where purchase_number=2) as second_order,
              sum(pre_staff_ct)/100 as contribution
            from (select customer,ts,pre_staff_ct,row_number() over(partition by customer order by ts,id) purchase_number
                  from read_parquet(?) where zone between ? and ?)
            group by customer
          )
          select date_trunc('quarter', first_order) as acquired,count(*) buyers,
                 sum(orders) orders,sum(contribution) as margin,
                 count(*) filter(where first_order+interval '28 days'<=timestamp '2026-12-01') mature,
                 count(*) filter(where first_order+interval '28 days'<=timestamp '2026-12-01'
                    and second_order<first_order+interval '28 days') as retained
          from purchases group by 1 order by 1
        """,[str(folder()/"orders/*/*.parquet"),int(frame.zone.min()),int(frame.zone.max())]).df()
    buyers=cohort.buyers.sum()
    margin=cohort.margin.sum()/buyers
    rate=cohort.retained.sum()/cohort.mature.sum()
    rows=[{"First order":str(r.acquired.date()),"Buyers":int(r.buyers),"Mature":int(r.mature),
           "Repeat 28d":f"{r.retained/r.mature:.1%}" if r.mature else "Pending",
           "Orders / buyer":round(r.orders/r.buyers,2),"Net / buyer €":round(r.margin/r.buyers-stress,2)}
          for r in cohort.itertuples()]
    return dict(title="How much can we spend to acquire a buyer?",
                insight=f"At €{stress} acquisition cost, €{margin-stress:,.2f} per buyer remains before courier labour. "
                        "Use mature repeat rates to compare cohorts with different observation windows.",
                metrics={"Buyers":f"{buyers:,}","28-day repeat":f"{rate:.1%}","CAC":f"€{stress}",
                         "Pre-labour net":f"€{margin-stress:.2f}"},rows=rows,
                notes="Stress sets customer acquisition cost in euros. First order quarter, observed through November 2026. "
                      "Net contribution includes all purchases to cutoff. Newer cohorts have less time to accumulate margin.")


def causal(frame,stress):
    rng=np.random.default_rng(814+int(frame.zone.min()))
    spill=stress/100
    rows=[]
    def record(label,estimates,se,truth=1.,critical=1.96):
        rows.append({"Method":label,"True €":truth,"Estimate €":round(estimates.mean(),3),
                     "Bias €":round(estimates.mean()-truth,3),
                     "Coverage":f"{np.mean(abs(estimates-truth)<=critical*se):.1%}",
                     "Power":f"{np.mean(abs(estimates)>critical*se):.1%}"})
    def difference(label,a,b,truth=1.,critical=1.96):
        se=np.sqrt(a.var(1,ddof=1)/a.shape[1]+b.var(1,ddof=1)/b.shape[1])
        record(label,a.mean(1)-b.mean(1),se,truth,critical)
    pre=rng.normal(6,3,(400,600))
    y=.85*pre+rng.normal(0,2,pre.shape)
    control,fee,voucher=np.split(y,3,axis=1)
    difference("Fee vs control",fee+1,control,critical=2.2414)
    difference("Voucher vs control",voucher+.4,control,.4,2.2414)
    adjusted=y-.85*pre
    difference("Fee · CUPED",adjusted[:,200:400]+1,adjusted[:,:200],critical=2.2414)
    clusters=rng.normal(size=(400,60))+rng.normal(0,2,(400,60,8)).mean(2)
    difference("Cluster dispatch",clusters[:,:30]+1,clusters[:,30:]+spill)
    # Within each panel, untreated target matches a convex donor combination before treatment.
    time=np.arange(-8,8)
    donors=rng.normal(0,1,(400,16,3))
    target=donors@np.array([.6,.3,.1])+rng.normal(0,.35,(400,16))
    target[:,8:]+=1+spill
    weights=np.linalg.pinv(donors[:,:8])@target[:,:8,None]
    weights=np.maximum(weights,1e-6)
    weights/=weights.sum(axis=1,keepdims=True)
    gap=target-(donors@weights).squeeze(2)
    record("Hub · synthetic control",gap[:,8:].mean(1),gap[:,8:].std(1,ddof=1)/np.sqrt(8),critical=2.365)
    baseline=target-donors.mean(2)
    change=baseline[:,8:]-baseline[:,:8]
    record("Hub · DiD",change.mean(1),change.std(1,ddof=1)/np.sqrt(8),critical=2.365)
    classic,uplift=study(stress>0)
    chart=[dict(label=str(t),value=round(g.mean(),3),low=round(np.quantile(g,.025),3),high=round(np.quantile(g,.975),3))
           for t,g in zip(time,gap.T)]
    return dict(title="Can we trust the measured lift?",
                insight=f"Hub expansion has a known €1 effect. The synthetic control estimates €{gap[:,8:].mean():.2f}. "
                        "Check concurrent shifts in local demand before assigning credit to the opening.",
                metrics={"Cluster bias":f"€{rows[3]['Bias €']:+.2f}","CUPED power":rows[2]["Power"],
                         "Switchback lift":f"€{classic.loc['Paired switchback','estimate']:.2f}",
                         "Targeted uplift":f"€{uplift['targeted']:.2f}"},
                rows=rows,series=chart,notes="400 simulated trials. Stress adds spillover to controls and a concurrent hub shock. "
                    "Chart shows donor gaps around opening with empirical 95% ranges. Separate switchback benchmark enables "
                    "carryover above zero stress. City selects a replication seed.")


TOPICS={"forecast":forecast,"customer":customer,"twin":twin,"causal":causal,"commercial":commercial}


@lru_cache(maxsize=64)
def _compute(topic,city,stress,path,revision):
    frame=pd.read_parquet(path)
    frame=frame[frame.city==city].sort_values(["ts","zone"])
    if frame.empty:
        raise ValueError("Unknown city")
    return TOPICS[topic](frame,stress)


def run(topic,city="Berlin",stress=0):
    if topic not in TOPICS or not 0<=stress<=50:
        raise ValueError("Unknown topic or invalid stress")
    path=folder()/"backtest.parquet"
    return _compute(topic,city,stress,path,path.stat().st_mtime_ns)
