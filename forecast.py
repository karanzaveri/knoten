import os
os.environ["OMP_NUM_THREADS"]="3"
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

def forecast(folder):
    start=time.perf_counter()
    df=pd.read_parquet(folder/"hours.parquet")
    df["hour"]=df.ts.dt.hour
    df["weekday"]=df.ts.dt.dayofweek
    df["month"]=df.ts.dt.month
    df["seasonal"]=df.groupby("zone").demand.shift(168)
    df["mean4"]=sum(df.groupby("zone").demand.shift(168*i) for i in range(1,5))/4
    cols=["zone","hour","weekday","month","seasonal","mean4"]
    df=df.dropna()
    results=[]
    for week in [3,2,1]:
        origin=df.ts.max()+pd.Timedelta(hours=1)-pd.Timedelta(weeks=week)
        cutoff=origin-pd.Timedelta(days=7)
        train=df[df.ts<cutoff]
        calibration=df[(df.ts>=cutoff)&(df.ts<origin)]
        test=df[(df.ts>=origin)&(df.ts<origin+pd.Timedelta(days=7))].copy()
        model=HistGradientBoostingRegressor(loss="poisson",max_iter=90,early_stopping=False,random_state=71)
        model.fit(train[cols],train.demand)
        residual=abs(calibration.demand-model.predict(calibration[cols]))
        width=residual.groupby(calibration.zone).quantile(.9)
        test["forecast"]=model.predict(test[cols])
        test["lower"]=(test.forecast-test.zone.map(width)).clip(lower=0)
        test["upper"]=test.forecast+test.zone.map(width)
        test["origin"]=origin
        results.append(test)
    out=pd.concat(results)
    out["covered"]=out.demand.between(out.lower,out.upper)
    out["error"]=abs(out.forecast-out.demand)
    out["naive_error"]=abs(out.seasonal-out.demand)
    out.to_parquet(folder/"backtest.parquet",index=False)
    print(folder,round(time.perf_counter()-start,2),out.error.mean(),out.error.sum()/out.demand.sum(),
          out.naive_error.sum()/out.demand.sum(),out.covered.mean())
    print(out.groupby("city")[["error","naive_error","covered"]].mean())

if __name__=="__main__":
    forecast(Path("data/full" if "--full" in sys.argv else "data/demo"))
