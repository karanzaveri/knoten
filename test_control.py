import json
import time
import threading
from http.client import HTTPConnection
import tracemalloc
from datetime import date
from pathlib import Path
from api import server
from app_or_bi.control import *
from app_or_bi.policy import optimize
from app_or_bi.causal import study

for mode in ["demo","full"]:
    folder=Path("data")/mode
    if not (folder/"hours.parquet").exists():
        continue
    tracemalloc.start()
    start=time.perf_counter()
    x=load(folder)
    query=time.perf_counter()-start
    start=time.perf_counter()
    x,e=stream(x)
    simulation=time.perf_counter()-start
    start=time.perf_counter()
    c,m,l=snapshot(x,e,1320)
    replay=time.perf_counter()-start
    peak=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(mode,query,simulation,replay,peak,len(e),m)
    assert l.key.is_unique and m["retries"]>0 and m["late_events"]>0
    assert (l.received<=1320).all() and c.id.is_unique
    assert len(snapshot(x,e,9999)[0])==len(x)
    pd.testing.assert_frame_equal(c,snapshot(x,pd.concat([e,e]),1320)[0])
    evidence=investigate(c)
    print(evidence[evidence.dimension=="driver"].to_string())
    assert "Dispatch outage" in evidence.slice.values
    # A cross-month comparison must load both partitions without moving the fixed outage.
    older, older_events=stream(load(folder,date(2025,12,25),date(2025,11,25),"Berlin"))
    assert set(older.day_id)=={23,30}
    assert not older.driver.eq("Dispatch outage").any()
    _, early, _=snapshot(older,older_events,0)
    assert early["open"]>=0
    df=pd.read_parquet(folder/"backtest.parquet")
    hourly=df[(df.zone<2)&(df.ts.dt.day==30)&df.hour.between(16,19)].pivot(index="zone",columns="hour",values="forecast").values
    start=time.perf_counter()
    plan,summary=optimize(hourly)
    print(time.perf_counter()-start,summary)
    assert len(plan)==2 and plan.coverage.sum()>=1.8
    assert summary.loc["Joint plan","staff"]<=summary.loc["Usual","staff"]*1.2
    http=server(folder,0)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
        conn=HTTPConnection("127.0.0.1",http.server_port,timeout=10)
        conn.request("GET","/v1/replay?minute=1320")
        assert json.load(conn.getresponse())["metrics"]==m
        conn.request("GET","/v1/replay?minute=-1")
        assert conn.getresponse().status==400
    finally:
        http.shutdown()
        http.server_close()
clean,uplift=study()
stress,_=study(True)
print(clean,stress,uplift)
assert clean.bias.abs().max()<.05
assert clean.loc["CUPED","sd"]<clean.iloc[0].sd
assert stress.iloc[-1].bias<-.6 and stress.iloc[2].bias>.5
assert uplift["targeted"]>uplift["universal"]
