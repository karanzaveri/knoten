from pathlib import Path
import sys
import duckdb
import numpy as np
import pandas as pd

folder=Path("data/full" if "--full" in sys.argv else "data/demo")
db=duckdb.connect(config={"threads":4})
db.execute(f"""copy (
with purchases as (
 select customer,min(ts) as acquired,count(*) as orders,
        min(ts) filter(where purchase_number=2) as second_order
 from (select customer,ts,row_number() over(partition by customer order by ts,id) as purchase_number
       from read_parquet('{folder.as_posix()}/orders/*/*.parquet'))
 group by customer
)
select date_trunc('month',acquired) as cohort,count(*) as buyers,
       avg(orders) as orders_per_buyer,
       avg(case when acquired+interval '28 days'<=timestamp '2026-12-01'
           then if(second_order<acquired+interval '28 days',1,0) end) as repeat_28
from purchases group by 1 order by 1
) to '{folder.as_posix()}/cohorts.parquet' (format parquet)""")
# Independent eligible populations. All participants observed for 28 days.
for name,seed,burn,boost in [("flat",151,3,.035),("threshold",159,2,.02)]:
    rng=np.random.default_rng(seed)
    n=20000
    offered=rng.random(n)<.5
    exposed=offered & (rng.random(n)<.85)
    returning=rng.random(n)<.4
    bought=rng.random((n,4))<(.16+.13*returning+boost*exposed)[:,None]
    basket=rng.integers(10,51,bought.shape)
    redeemed=exposed[:,None] & (basket>=(35 if name=="threshold" else 10)) & bought
    late=(rng.random(bought.shape)<.09)&bought
    margin=(basket*.25-2)*bought-burn*redeemed-3*late
    frame=pd.DataFrame(dict(id=np.arange(n),arm=np.where(offered,"offer","control"),exposed=exposed,
        segment=np.where(returning,"returning","new"),orders=bought.sum(1),margin=margin.sum(1),
        repeat_purchase=(bought.sum(1)>=2).astype(int),late_customer=late.any(1).astype(int)))
    frame.to_parquet(folder/f"{name}.parquet",index=False)
