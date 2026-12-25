import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import duckdb
sys.path.insert(0,"app_or_bi")
from simulator import compare,simulate
from analysis import trial

for folder in [Path("data/demo"),Path("data/full")]:
    if not (folder/"backtest.parquet").exists():
        continue
    report=json.loads((folder/"report.json").read_text())
    db=duckdb.connect()
    count,margin,months=db.sql(f"select count(*),sum(pre_staff_ct),count(distinct month) from read_parquet('{folder.as_posix()}/orders/*/*.parquet')").fetchone()
    assert count==report["orders"] and months==24 and margin/100==report["pre_staff_eur"]
    hours=pd.read_parquet(folder/"hours.parquet")
    assert len(hours)==175200 and hours.demand.sum()==count
    assert hours.staff.sum()*18==report["staff_eur"]
    df=pd.read_parquet(folder/"backtest.parquet")
    assert len(df)==5040 and (df.ts-pd.Timedelta(hours=168)<df.origin).all()
    assert not df.duplicated(["zone","ts"]).any()
    assert (df.error.sum()<df.naive_error.sum())
    values=df[df.zone==0].tail(24).forecast.to_numpy()
    usual,revised=compare(values,.1,0,1.1)
    assert revised[0].sum()<=usual[0].sum()*1.1 and min(revised[0])>=1
    assert (revised[0].reshape(6,4).std(axis=1)==0).all()
    for staff,result in [usual,revised]:
        print(folder,staff[::4],result["cost"],result["margin"].mean(),result["sla"].mean())
    print(np.quantile(revised[1]["margin"]-usual[1]["margin"],[.1,.9]))
    for name in ["flat","threshold"]:
        p,stats,decision=trial(pd.read_parquet(folder/f"{name}.parquet"))
        assert p>.001
        print(name,stats.loc["margin","delta"],decision)
    db.close()
demand=np.full((2,24),20)
duration=np.full_like(demand,20)
low=simulate(np.full(24,3),demand,duration)
high=simulate(np.full(24,10),demand,duration)
assert low["queue"][-1]>0 and high["queue"][-1]==0
assert high["sla"].mean()>low["sla"].mean()
assert simulate(np.full(24,10),demand,duration*2)["sla"].mean()<high["sla"].mean()
