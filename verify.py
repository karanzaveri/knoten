import sys
import os
import duckdb
import pandas as pd
from streamlit.testing.v1 import AppTest
sys.path.insert(0,"app_or_bi")
from analysis import effect, planning, srm, trial

assert srm(50,50)==1 and srm(90,10)<.001
assert planning(1,1,16)[0]==16
check=effect(pd.Series([0,2]),pd.Series([2,4]))
assert check["delta"]==2 and abs(check["lower"]-(2-1.96*2**.5))<1e-8
with duckdb.connect(os.getenv("BERLIN_DB_PATH","data/berlin.duckdb"),read_only=True) as db:
    count,margin,leak=db.sql("select sum(orders),sum(margin_eur),sum(leakage_eur) from analytics.districts").fetchone()
    people=db.sql("from analytics.experiment").df()
    assert len(people)==8000 and people.id.is_unique and (people.orders==0).any()
    print(count,margin,leak,db.sql("from analytics.retention").fetchall())
    print(db.sql("select arm,count(*),avg(margin) from analytics.experiment group by arm").fetchall())
    print(db.sql("select sum(sla_breach_cost),sum(voucher_burn_eur) from analytics.operations").fetchall())
    print(db.sql("select count(*) from analytics.operations where contribution_margin_eur<0").fetchone())
app=AppTest.from_file("app_or_bi/dashboard.py",default_timeout=45).run()
assert not app.exception,app.exception
if "Digital Twin" in app.sidebar.radio[0].options:
    app.sidebar.radio[0].set_value("Digital Twin").run()
    assert len(app.metric)==4
    from simulator import compare
    from pathlib import Path
    network=Path("data/full") if Path("data/full/backtest.parquet").exists() else Path("data/demo")
    data=pd.read_parquet(network/"backtest.parquet")
    _,(_,result)=compare(data[data.zone==0].tail(24).forecast.to_numpy(),.1,0,1.1)
    assert app.metric[1].value==f"{result['sla'].mean():.1%}"
    assert app.metric[0].value==f"€{result['margin'].mean():,.0f}"
    app.selectbox[0].set_value("Hamburg").run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Executive Overview").run()
assert app.metric[3].value==f"€{trial(people)[1].loc['margin','delta']:+.2f}"
assert app.metric[4].value==str(count) and app.metric[5].value==f"€{margin/count:.2f}"
for page in app.sidebar.radio[0].options:
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception,app.exception
    print(page,"passed")
    if page=="Margin Explorer":
        assert app.metric[0].value==f"€{margin:,.2f}"
        app.slider[0].set_value(100).run()
        assert app.metric[1].value==f"€{margin+leak:,.2f}"
