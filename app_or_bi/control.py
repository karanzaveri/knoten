"""Historical event replay. All clock offsets in minutes from 00:00 UTC."""
from datetime import date

import duckdb
import numpy as np
import pandas as pd

FIRST_DATE = date(2024, 12, 1)
CURRENT_DATE = date(2026, 11, 30)
REFERENCE_DATE = date(2026, 11, 23)


def load(folder, selected=CURRENT_DATE, reference=REFERENCE_DATE, city=None):
    dates = (selected, reference)
    if not all(FIRST_DATE <= day <= CURRENT_DATE for day in dates):
        raise ValueError("Replay date outside warehouse coverage")
    if reference >= selected:
        raise ValueError("Comparison date must precede the replay date")
    partitions = sorted({str(folder / f"orders/month={day:%Y-%m}/*.parquet") for day in dates})
    # Keep the existing replay cohort IDs for callers and receipt sequences.
    with duckdb.connect() as db:
        orders=db.execute("""
        select id,customer,o.zone,h.city,
               case when cast(o.ts as date)=? then 30 else 23 end as day_id,
               cast(o.ts as date)=date '2026-11-30' as dispatch_outage_day,
               hour(o.ts) as hour_id,
               minutes,pre_staff_ct/100 as contribution,incident,staff
        from read_parquet(?) o join read_parquet(?) h using(ts,zone)
        where cast(o.ts as date) in (?, ?) and (? is null or h.city=?)
        order by id""",[selected,partitions,str(folder/"hours.parquet"),selected,reference,city,city]).df()
    return orders

def stream(orders):
    x=orders.reset_index(drop=True).copy()
    x["segment"]=np.where(x.customer%3==0,"Frequent","Occasional")
    x["merchant"]=np.where(x.id%3==0,"Grocery","Restaurant")
    x["placed"]=x.hour_id*60+x.id%60
    shock=x.get("dispatch_outage_day",x.day_id==30)&(x.zone==0)&x.hour_id.between(16,19)
    x["driver"]=np.select([shock,x.incident],["Dispatch outage","Road incident"],"Routine")
    x["prep"]=6+x.id%7+4*(x.merchant=="Grocery")
    x["delay"]=shock.astype(int)*32
    x["cancel"]=(x.id%41==0)|(shock & (x.id%9==0))
    x["duration"]=np.maximum(x.minutes,x.prep+8)+x.delay
    x["margin"]=np.where(x.cancel,-2,x.contribution-2.5*((x.minutes<=45)&(x.duration>45)))
    rows=[]
    for rank,(event,offset) in enumerate([("Placed",0),("Prepared",x.prep),
            ("Dispatched",x.prep+x.delay+2),("Delivered",x.duration),("Cancelled",4)]):
        mask=(~x.cancel if rank in (1,2,3) else x.cancel if rank==4 else x.id>=0)
        frame=x.loc[mask,["id","day_id","zone"]].copy()
        frame["event"]=event
        frame["key"]=10*frame.id+rank
        frame["at"]=(x.placed+offset)[mask]
        rows.append(frame)
    shifts=x[["day_id","zone","hour_id","staff"]].drop_duplicates().copy()
    shifts["key"]=-(shifts.day_id*10000+shifts.zone*100+shifts.hour_id+1)
    shifts["at"]=shifts.hour_id*60
    shifts["event"]="Available"
    events=pd.concat(rows+[shifts],ignore_index=True)
    events["lag"]=np.where(events.key%29==0,18,events.key%3)
    events["received"]=events["at"]+events.lag
    retries=events[events.key%17==0].copy()
    retries["received"]+=3
    return x,pd.concat([events,retries]).sort_values(["received","key"]).reset_index(drop=True)

def snapshot(x,events,minute):
    raw=events[events.received<=minute]
    clean=raw.drop_duplicates("key")
    latest=clean[clean.id.notna()].sort_values(["at","key"]).drop_duplicates("id",keep="last")
    visible=x.merge(latest[["id","event"]],on="id")
    closed=visible[visible.event.isin(["Delivered","Cancelled"])].copy()
    closed["failed"]=(closed.duration>45)|closed.cancel
    closed["active_hour"]=closed.hour_id
    capacity=clean[clean.event=="Available"].sort_values("at").drop_duplicates(["day_id","zone"],keep="last")
    live=clean[clean.day_id==30]
    metrics=dict(processed=len(live),retries=len(raw[raw.day_id==30])-len(live),
        late_events=int((live.lag>5).sum()),p95=None if live.empty else float(live.lag.quantile(.95)),
        staff=int(capacity[capacity.day_id==30].staff.sum()),
        open=int(((visible.day_id==30)&~visible.event.isin(["Delivered","Cancelled"])).sum()))
    return closed,metrics,live

def investigate(closed):
    window=closed[closed.hour_id.between(16,19)]
    rows=[]
    for dim in ["city","zone","active_hour","segment","merchant","driver"]:
        for name,group in window.groupby(dim):
            prior=group[group.day_id==23]
            now=group[group.day_id==30]
            if len(now)<2:
                continue
            reference=prior if len(prior)>=2 else window[window.day_id==23]
            if len(reference)<2:
                continue
            delta=now.failed.mean()-reference.failed.mean()
            se=np.sqrt(now.failed.var()/len(now)+reference.failed.var()/len(reference))
            rows.append(dict(dimension=dim,slice=str(name),orders=len(now),
                excess=round(delta*len(now),1),change_pp=round(100*delta,1),
                low_pp=round(100*(delta-1.96*se),1),high_pp=round(100*(delta+1.96*se),1),
                margin_change=round((now.margin.mean()-reference.margin.mean())*len(now),2),
                reference="same slice" if len(prior)>=2 else "network"))
    return pd.DataFrame(rows).sort_values("excess",ascending=False) if rows else pd.DataFrame()
