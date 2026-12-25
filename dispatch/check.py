"""Run python -m dispatch.check from the project root."""
from dispatch.sim import HERE, Roads, arrivals, simulate, NAMES
import json

roads=Roads()
results=json.loads((HERE/"results.json").read_bytes())
orders=arrivals(roads,0,140)
assert orders==arrivals(roads,0,140)
for i,name in enumerate(NAMES):
    metrics,run=simulate(roads,orders,i,record=True)
    assert name==results["policies"][i]["name"]
    assert json.loads(json.dumps(run))==results["runs"][i]
    ends={}
    delivered=set()
    for leg in run["trips"]:
        courier=leg["courier"]
        if courier in ends:
            last_end,point=ends[courier]
            assert leg["start"]>=last_end and tuple(leg["path"][0])==tuple(point)
        ends[courier]=leg["end"],leg["path"][-1]
        assert leg["start"]<leg["end"] and leg["orders"] in [1,2]
        if leg["leg"]=="drop":
            assert leg["customer"] not in delivered
            delivered.add(leg["customer"])
    assert metrics["batches"]==0 or i==2
    print(name,len(run["trips"]),"verified")

