"""Bounded read-only portfolio service. Run from the repository root."""
import json
import os
import mimetypes
import time
from datetime import date, timedelta
from functools import lru_cache
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore
from urllib.parse import urlparse,parse_qs

import duckdb
import pandas as pd
from app_or_bi.control import CURRENT_DATE, FIRST_DATE, REFERENCE_DATE, load,stream,snapshot,investigate

CITIES=["Berlin","Hamburg","Munich","Frankfurt","Cologne"]
FOLDER=Path(os.getenv("NETWORK_PATH","data/full" if Path("data/full/backtest.parquet").exists() else "data/demo"))
STATIC=Path("web")
SLOTS=BoundedSemaphore(3)
QUESTIONS={
    "orders":(["orders","bestellungen","aufträge"],"select count(*) from analytics.operations","Berlin fulfilled orders","orders"),
    "margin":(["margin","deckungsbeitrag"],"select sum(contribution_margin_eur) from analytics.operations","Berlin contribution","EUR"),
    "leakage":(["leakage","gutscheinverlust"],"select sum(leakage_eur) from analytics.operations","Repeated welcome subsidies","EUR"),
    "sla":(["sla","penalties","vertragsstrafen"],"select sum(sla_breach_cost) from analytics.operations","SLA costs","EUR"),
}

def ask(question):
    start=time.perf_counter()
    words=set(question.casefold().strip(" ?!.").split())
    matches=[key for key,(terms,*_) in QUESTIONS.items() if words.intersection(terms)]
    allowed=set("what is the total how many were there in berlin wie hoch war der die das viele gab es was betragen sind show me fulfilled kosten voucher costs".split())
    if len(matches)!=1 or words-allowed-set(QUESTIONS[matches[0]][0]):
        return {"answer":"Choose a Berlin metric below. / Bitte eine Berliner Kennzahl auswählen.","abstain":True}
    _,sql,label,unit=QUESTIONS[matches[0]]
    with duckdb.connect(os.getenv("BERLIN_DB_PATH","data/berlin.duckdb"),read_only=True) as db:
        value=float(db.execute(sql+" limit 1").fetchone()[0])
    return dict(answer=f"{label} · {value:,.2f} {unit}",value=value,sql=sql,abstain=False,
                ms=round((time.perf_counter()-start)*1000,2),cost_eur=0)

@lru_cache(maxsize=8)
def history(city=None, selected=CURRENT_DATE, reference=REFERENCE_DATE):
    return stream(load(FOLDER, selected, reference, city))

@lru_cache(maxsize=32)
def operations(city,minute,selected=CURRENT_DATE,reference=REFERENCE_DATE):
    x,e=history(city,selected,reference)
    closed,metrics,feed=snapshot(x,e,minute)
    now=closed[closed.day_id==30]
    prior=closed[closed.day_id==23]
    def indicators(f):
        return [len(f),round(100*(1-f.failed.mean()),1) if len(f) else 0,int(f.failed.sum()),round(f.margin.sum(),2)]
    trend=[]
    failure_trend=[]
    counts = closed.groupby(["day_id","hour_id"]).failed.agg(["size","mean"])
    for hour in range(minute//60+1):
        current_hour = counts.loc[(30,hour)] if (30,hour) in counts.index else None
        prior_hour = counts.loc[(23,hour)] if (23,hour) in counts.index else None
        trend.append([hour,int(current_hour["size"]) if current_hour is not None else 0,
                           int(prior_hour["size"]) if prior_hour is not None else 0])
        failure_trend.append(dict(hour=f"{hour:02}:00", outcomes=trend[-1][1],
            selected_pct=round(100*current_hour["mean"],1) if current_hour is not None else None,
            comparison_pct=round(100*prior_hour["mean"],1) if prior_hour is not None else None))
    events=feed[feed.id.notna()].tail(40).iloc[::-1][["id","event","received","zone","lag"]]
    return dict(metrics=metrics,current=indicators(now),prior=indicators(prior),trend=trend,
        activity=events.to_dict("records"),evidence=investigate(closed).to_dict("records"),
        failure_trend=failure_trend,
        status=[int((~now.failed).sum()),int((now.failed & ~now.cancel).sum()),int(now.cancel.sum()),metrics["open"]],
        causes=now[now.failed].groupby("driver").size().to_dict())

@lru_cache(maxsize=24)
def calculate(route,city,stress,mode,k,minutes,vehicle,closure):
    if route in ("hub","expansion"):
        from network.engine import solve
        return solve(mode=mode,k=k,minutes=minutes,weather=1+stress/100,vehicle=vehicle,closure=closure,
                     anchor="Mitte" if route=="expansion" else None)
    if route=="policy":
        from app_or_bi.policy import optimize
        df=pd.read_parquet(FOLDER/"backtest.parquet")
        block=df[(df.city==city)&(df.ts.dt.day==30)&df.hour.between(16,19)]
        chosen,summary=optimize(block.pivot(index="zone",columns="hour",values="forecast").values*(1+stress/100))
        if chosen is None:
            return dict(title="No feasible plan",metrics={},rows=[],insight="Reduce demand pressure or revisit shift capacity.",notes="")
        return dict(title="Evening pricing and staffing",metrics={"Contribution":f"€{summary.iloc[-1].margin:,.0f}",
            "On time":f"{summary.iloc[-1].on_time:.1%}","Repeat":f"{summary.iloc[-1]['repeat']:.1%}"},
            rows=summary.reset_index().round(3).to_dict("records"),plans=chosen.to_dict("records"),
            insight="Compare the repeat rate before changing fees. A longer promise also changes the on-time metric.",
            notes="Scenario assumption · 16:00–20:00 UTC · 250 holdout draws · margin and downside in EUR")
    from labs.engine import run
    return run(route,city,stress)

def endpoint(route,q):
    def choice(key,values):
        value=q.get(key,[values[0]])[0]
        if value not in values:
            raise ValueError(key)
        return value
    def number(key,default,low,high):
        value=int(q.get(key,[default])[0])
        if not low<=value<=high:
            raise ValueError(key)
        return value
    city=choice("city",CITIES)
    if route=="health":
        return {"status":"ok"}
    if route=="ops":
        selected=date.fromisoformat(q.get("date",[CURRENT_DATE.isoformat()])[0])
        if not FIRST_DATE < selected <= CURRENT_DATE:
            raise ValueError("date")
        reference=date.fromisoformat(q.get("reference",[(selected-timedelta(days=7)).isoformat()])[0])
        return operations(city,number("minute",1170,0,1439),selected,reference)
    if route=="replay-dates":
        return dict(first=FIRST_DATE.isoformat(),last=CURRENT_DATE.isoformat())
    if route=="ask":
        return ask(q.get("q",[""])[0])
    if route=="investigate":
        from analyst.engine import run
        return run(q.get("q",[""])[0])
    if route in ("forecast","twin","causal","commercial","customer","hub","expansion","policy"):
        return calculate(route,city,number("stress",0,0,50),choice("mode",["median","coverage","cost"]),
            number("k",2,1,3),number("minutes",20,10,40),choice("vehicle",["bike","car"]),bool(number("closure",0,0,1)))
    raise KeyError(route)

class Handler(BaseHTTPRequestHandler):
    def respond(self,status,payload,kind="application/json"):
        if not isinstance(payload,bytes):
            payload=json.dumps(payload,allow_nan=False,default=lambda v:v.item()).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(payload)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if len(self.path)>512:
            return self.respond(414,{"error":"Request too long"})
        url=urlparse(self.path)
        paths={"/":STATIC/"index.html","/map.json":Path("network/map.json"),
               "/catalog.json":Path("market/catalog.json"),"/cities.json":Path("market/cities.json"),
               "/roads.json":Path("web/roads.json"),"/geo.json":Path("app_or_bi/berlin.json")}
        paths.update({"/"+p.name:p for p in STATIC.iterdir() if p.is_file()})
        paths.update({"/dispatch.json":Path("dispatch/results.json"),
                      "/audit.json":Path("population/audit.json"),
                      "/analyst.json":Path("analyst/results.json"),
                      "/evaluation.json":Path("analyst/evaluation.json")})
        if url.path in paths:
            p=paths[url.path]
            if p.exists():
                return self.respond(200,p.read_bytes(),mimetypes.guess_type(p.name)[0] or "application/octet-stream")
        if not url.path.startswith("/api/"):
            return self.respond(404,{"error":"Unknown resource"})
        if not SLOTS.acquire(False):
            return self.respond(429,{"error":"Busy. Retry shortly."})
        try:
            self.respond(200,endpoint(url.path[5:],parse_qs(url.query,max_num_fields=10)))
        except ValueError as exc:
            self.respond(400,{"error":"Invalid input","field":str(exc)[:48]})
        except KeyError:
            self.respond(404,{"error":"Unknown endpoint"})
        except Exception:
            import traceback
            traceback.print_exc()
            self.respond(503,{"error":"Analysis unavailable. Check the build log."})
        finally:
            SLOTS.release()

if __name__=="__main__":
    ThreadingHTTPServer((os.getenv("BIND_HOST","127.0.0.1"),int(os.getenv("PORT","8530"))),Handler).serve_forever()
