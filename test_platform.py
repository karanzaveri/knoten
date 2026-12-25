"""Offline application contracts for both deployment profiles."""
from http.client import HTTPConnection
from threading import Thread
import json
from statistics import median

from platform_server import Handler, ThreadingHTTPServer, ask, endpoint, history

def verify():
    cases=[
        ("How many orders in Berlin?",417),("Wie viele Bestellungen?",417),
        ("What is the margin?",2056.5),("Wie hoch war der Deckungsbeitrag?",2056.5),
        ("Voucher leakage",117),("Gutscheinverlust",117),
        ("SLA costs",266.5),("Vertragsstrafen",266.5)]
    timings=[]
    for question,value in cases:
        answer=ask(question)
        assert answer["value"]==value and "analytics.operations" in answer["sql"]
        timings.append(answer["ms"])
    for question in ["orders by merchant","delete from orders","Was kostet Hamburg?","sales","margin orders"]:
        assert ask(question)["abstain"]
    print("Approved metrics",len(cases),"median ms",median(timings))
    orders,events=history()
    assert {"key","day_id","received","at","lag","event","zone","id"}<=set(events.columns)
    assert (events.received>=events["at"]).all()
    assert set(events.event)=={"Placed","Dispatched","Delivered","Prepared","Cancelled","Available"}
    service=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    Thread(target=service.serve_forever,daemon=True).start()
    try:
        for path,status in [("health",200),("ops?city=Berlin",200),("ops?minute=1450",400),
                            ("hub?k=9",400),("expansion?mode=cost",200),("unknown",404),
                            ("ask?q=orders",200),("forecast?city=Foo",400)]:
            conn=HTTPConnection("127.0.0.1",service.server_port,timeout=20)
            conn.request("GET","/api/"+path)
            response=conn.getresponse()
            result=json.load(response)
            assert response.status==status,(path,result)
            if path.startswith("expansion"):
                assert {h["name"] for h in result["hubs"]}=={"Mitte","Schöneberg"}
                assert abs(result["coverage"]-55.05)<.01
            if path.startswith("ops?city"):
                assert sum(result["status"][:3])==result["current"][0]
                assert result["status"][3]==result["metrics"]["open"]
    finally:
        service.shutdown()
        service.server_close()
    print("Replay, hub, analytics and API contracts passed")

if __name__=="__main__":
    verify()
