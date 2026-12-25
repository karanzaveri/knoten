"""Generate the five-city scenario warehouse. Run from repository root."""
import argparse
import json
import os
import platform
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

CITIES=["Berlin","Hamburg","Munich","Frankfurt","Cologne"]

def build(full):
    started=time.perf_counter()
    folder=Path("data")/("full" if full else "demo")
    folder.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(202612)
    n=500000 if full else 10000
    dates=pd.date_range("2024-12-01","2026-12-01",freq="h",inclusive="left")
    rain=pd.read_csv("ingestion/weather.csv",index_col="hour_utc").rain_mm
    observed=rain.reindex(dates.strftime("%Y-%m-%dT%H:00:00Z")).to_numpy()
    common=rng.lognormal(0,.1,len(dates)//24).repeat(24)
    frames=[]
    for i,city in enumerate(CITIES):
        weather=rng.exponential(2,len(dates))*(rng.random(len(dates))<.13)
        real=(i==0)&np.isfinite(observed)
        weather=np.where(real,observed,weather)
        incident=rng.random(len(dates)//4).repeat(4)<.035
        for j in range(2):
            zone=2*i+j
            hour=dates.hour.to_numpy()
            peak=.24+1.12*np.exp(-((hour-12)/3)**2)+1.85*np.exp(-((hour-18)/3)**2)
            rate=peak*[61,46,43,35,38][i]*(1.18-.36*j)*common
            rate*=1+.17*(dates.dayofweek.to_numpy()>=5)+.25*dates.month.isin([11,12])+.04*np.minimum(weather,5)
            demand=rng.poisson(rate*(1 if full else .025))
            travel=10+3*j+weather+incident*9+rng.uniform(0,4,len(dates))
            shift=np.ceil((peak.reshape(-1,4).mean(axis=1)*[61,46,43,35,38][i]*(1.18-.36*j)*(1 if full else .025)*.36)).repeat(4)
            frames.append(pd.DataFrame(dict(ts=dates,city=city,zone=zone,demand=demand,rain=weather,
                observed=real,incident=incident,travel=travel,staff=shift.astype(int))))
    hourly=pd.concat(frames).sort_values(["ts","zone"]).reset_index(drop=True)
    hourly["first_id"]=hourly.demand.cumsum()-hourly.demand
    customers=pd.DataFrame(dict(customer=np.arange(n),zone=np.arange(n)%10,
        high_value=rng.random(n)<.27))
    customers.to_parquet(folder/"customers.parquet",index=False)
    hourly.to_parquet(folder/"hours.parquet",index=False)
    db=duckdb.connect(config={"threads":4,"memory_limit":"2GB"})
    db.register("customers",customers)
    for month,block in hourly.groupby(hourly.ts.dt.strftime("%Y-%m")):
        target=folder/f"orders/month={month}"
        target.mkdir(parents=True,exist_ok=True)
        db.register("block",block)
        db.execute(f"""
        copy (with ids as (
            select first_id+k as id,ts,zone,travel,staff,demand,incident,rain,
                zone+10*cast(floor(pow((hash(first_id+k,17)%10000000)/10000000.0,1.4)*{n//10}) as bigint) as customer
            from block cross join range({int(block.demand.max())}) t(k) where k<demand
        ), details as (
            select id,customer,ts,zone,round(travel+6+hash(id,3)%9+greatest(0,demand*20/staff-60)) as minutes,
                case when hash(id,1)%100<if(high_value,15,28) then 300 else 0 end as voucher_ct,
                500+cast(hash(id,2)%601 as integer)+if(high_value,300,0) as gross_ct
            from ids join customers using(customer,zone)
        ), ledger as (
            select *,if(hash(id,4)%100<if(minutes>45,12,2),450,0) as refund_ct from details
        )
        select *,gross_ct-voucher_ct-refund_ct-if(minutes>45,250,0) as pre_staff_ct
        from ledger) to '{target.as_posix()}/part.tmp' (format parquet,compression zstd)
        """)
        (target/"part.tmp").replace(target/"part.parquet")
    elapsed=time.perf_counter()-started
    db.execute(f"create view sales as from read_parquet('{folder.as_posix()}/orders/*/*.parquet')")
    counts=db.sql("select count(*),sum(pre_staff_ct),count(distinct customer) from sales").fetchone()
    assert counts[0]==hourly.demand.sum() and (not full or counts[0]>=5000000)
    report=dict(orders=counts[0],customers=n,buyers=counts[2],pre_staff_eur=counts[1]/100,
        staff_eur=int(hourly.staff.sum())*18,seconds=round(elapsed,2),cpu=platform.processor(),
        logical=os.cpu_count(),os=platform.platform(),bytes=sum(p.stat().st_size for p in folder.rglob("*.parquet")))
    (folder/"report.json").write_text(json.dumps(report,indent=2))
    print(report,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--full",action="store_true")
    build(parser.parse_args().full)
