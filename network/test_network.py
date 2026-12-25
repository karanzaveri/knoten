from network.engine import MAP,solve
import json

assert len(MAP["roads"])>15000
assert all(s["plz"]!="Unknown" and s["district"]!="Unknown" for s in MAP["stops"])
assert solve()["distance_km"]>solve()["direct_km"]
assert solve()["coverage"]>=solve(weather=1.3)["coverage"]
assert solve(mode="coverage")["coverage"]>=solve()["coverage"]
assert solve(mode="cost")["margin_eur"]>=solve()["margin_eur"]
assert solve(closure=True)["travel_minutes"]>=solve()["travel_minutes"]
for vehicle in ["bike","car"]:
    for k in [1,2,4]:
        result=solve(k=k,vehicle=vehicle)
        assert len(result["hubs"])==k
        assert all(h["orders"]<=1000 for h in result["hubs"])
        assert len(result["routes"])==len(result["stops"])
        for route,s in zip(result["routes"],result["stops"]):
            assert route[-1]==[s["lon"],s["lat"]]
        json.dumps(result,allow_nan=False)
for k in [1,2]:
    plan=solve(mode="cost",k=k,anchor="Mitte")
    print([h["name"] for h in plan["hubs"]],plan["margin_eur"],plan["coverage"],plan["break_even_eur"])
