"""Grounded Berlin analysis. Run python -m analyst.engine to build offline cards."""
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import time

import duckdb

ROOT = Path(__file__).parent
QUESTIONS = {
    "margin": "Where did Berlin's margin go?",
    "delivery": "Which district incurred the most SLA costs?",
    "voucher": "Should we expand the voucher?",
    "hub": "Where should the next Berlin hub open?",
    "recovery": "How much could we recover from voucher leakage?",
    "weather": "Was rain associated with late deliveries?",
}
KEYS = {
    "delivery": {"sla", "district", "bezirk", "penalties", "lieferzeit"},
    "voucher": {"voucher", "gutschein", "incrementality", "experiment", "gutscheine"},
    "margin": {"margin", "profit", "deckungsbeitrag", "marge"},
    "hub": {"hub", "standort", "lager", "location"},
    "recovery": {"recover", "leakage", "gutscheinverlust", "erstattung"},
    "weather": {"rain", "regen", "weather", "wetter", "rainfall"},
}
SQL = {
    "margin": """
        select sum(revenue_eur) revenue, sum(variable_cost_eur) as "variable",
          sum(courier_cost_eur) courier, sum(voucher_burn_eur) voucher,
          sum(refund_eur) refunds, sum(sla_breach_cost) sla,
          sum(contribution_margin_eur) margin
        from analytics.operations limit 1""",
    "delivery": """
        select bezirk, count(*) orders, sum(late) late_orders,
          sum(sla_breach_cost) cost_eur, round(avg(sla_breach_cost),2) per_order
        from analytics.operations group by 1 order by cost_eur desc, bezirk limit 12""",
    "voucher": """
        select arm, count(*) eligible, sum(if(orders=0,1,0)) zero_orders,
          avg(margin) mean_eur, var_samp(margin) variance, avg(orders) frequency
        from analytics.experiment group by arm order by arm limit 2""",
    "recovery": """
        select sum(leakage_eur) leakage, sum(contribution_margin_eur) booked,
          sum(voucher_burn_eur) burn from analytics.operations limit 1""",
    "weather": """
        select case when rain_mm is null then 'Unknown' when rain_mm>0 then 'Wet'
          else 'Dry' end conditions, count(*) orders, sum(late) late_orders,
          round(100*avg(late),2) late_pct from analytics.operations
        group by 1 order by 1 limit 3""",
}


def identify(question):
    if not isinstance(question, str) or len(question)>180 or re.search(r"[^\w\s?'.,€-]",question):
        return None
    tokens=set(re.findall(r"\w+", question.casefold()))
    if tokens.intersection("delete drop sql select insert hamburg munich frankfurt cologne paris london".split()):
        return None
    hits={key for key,terms in KEYS.items() if terms.intersection(tokens)}
    if "recovery" in hits:
        hits.discard("voucher")
    if "voucher" in hits:
        hits.discard("margin")
    return hits.pop() if len(hits)==1 else None


@lru_cache(maxsize=1)
def hub_plans():
    from network.engine import solve
    rows=[]
    for k in (1,2):
        result=solve(mode="cost",anchor="Mitte",k=k)
        rows.append(dict(sites=" + ".join(h["name"] for h in result["hubs"]),
            coverage_pct=result["coverage"],margin_eur=result["margin_eur"],
            break_even=result["break_even_eur"],low_margin=result["low_margin_eur"]))
    return rows


def run(question):
    started=time.perf_counter()
    topic=identify(question)
    if topic is None:
        return dict(answer="Choose one Berlin investigation. / Bitte eine Berliner Analyse auswählen.",abstain=True)
    sql=SQL.get(topic,"").strip()
    if sql:
        with duckdb.connect(os.getenv("BERLIN_DB_PATH","data/berlin.duckdb"),read_only=True) as db:
            rows=json.loads(db.execute(sql).df().to_json(orient="records"))
    kind="Descriptive · synthetic Berlin replay"
    evidence="analytics.operations · six-week Berlin replay"
    link="#commercial"
    steps=["Read the order ledger"]
    if topic=="margin":
        ledger=rows[0]
        net=ledger.pop("margin")
        gross=ledger.pop("revenue")
        assert abs(gross-sum(ledger.values())-net)<.01
        rows=[dict(cost=name,eur=value) for name,value in sorted(ledger.items(),key=lambda x:-x[1])]
        answer=f"€{gross:,.2f} revenue leaves €{net:,.2f} contribution. The largest deduction is {rows[0]['cost']} cost at €{rows[0]['eur']:,.2f}."
        steps+=["Rank deductions","Reconcile the bridge to booked contribution"]
        keys=("cost","eur")
    elif topic=="delivery":
        leader=rows[0]
        share=leader["cost_eur"]/sum(r["cost_eur"] for r in rows)
        answer=f"{leader['bezirk']} accounted for {share:.1%} of SLA charges (€{leader['cost_eur']:.2f}). Check its {leader['late_orders']} late orders first."
        steps+=["Group by district","Rank and normalize SLA charges"]
        keys=("bezirk","cost_eur")
    elif topic=="recovery":
        base=rows[0]
        rows=[dict(recovery_pct=p,recovered_eur=p*base["leakage"]/100,
                   margin_eur=base["booked"]+p*base["leakage"]/100) for p in (0,25,50,75,100)]
        answer=f"Repeat subsidies account for €{base['leakage']:.2f} of €{base['burn']:.2f} voucher spend. Recovering half would add €{rows[2]['recovered_eur']:.2f} at unchanged demand."
        kind="Scenario · fixed demand"
        steps+=["Isolate repeated subsidies","Sweep five recovery levels"]
        keys=("recovery_pct","recovered_eur")
    elif topic=="voucher":
        from app_or_bi.analysis import srm
        a,b=rows
        assert a["arm"]=="control" and b["arm"]=="offer"
        p=srm(a["eligible"],b["eligible"])
        change=b["mean_eur"]-a["mean_eur"]
        half=1.96*sum(r["variance"]/r["eligible"] for r in rows)**.5
        decision="Investigate allocation" if p<.001 else "Stop the offer" if change+half<0 else "Review guardrails"
        answer=f"{decision}. The 28-day contribution effect is €{change:+.2f} per eligible customer (95% interval €{change-half:+.2f} to €{change+half:+.2f})."
        steps=["Include all mature assignments",f"Check 50/50 allocation (p={p:.3f})","Estimate ITT and independent-arm uncertainty"]
        evidence="analytics.experiment · randomized 28-day holdout"
        kind="Causal · randomized simulation"
        link="#causal"
        keys=("arm","mean_eur")
    elif topic=="weather":
        groups={r["conditions"]:r for r in rows}
        diff=groups["Wet"]["late_pct"]-groups["Dry"]["late_pct"]
        answer=f"Wet hours differed from dry hours by {diff:+.2f} percentage points in late deliveries. The comparison excludes unknown rainfall. Shared hours and demand mix limit causal interpretation."
        steps+=["Separate missing station readings","Compare wet and dry late rates"]
        evidence+=" · DWD 00433 station-hour rainfall"
        kind="Association · observed rain and synthetic delays"
        keys=("conditions","late_pct")
    else:
        rows=hub_plans()
        a,b=rows
        answer=f"{b['sites']} gains {b['coverage_pct']-a['coverage_pct']:.2f} points of coverage against Mitte alone. At €8 per order the plan yields €{b['margin_eur']:.2f}/day. Require €{b['break_even']:.2f} before network costs to break even."
        steps=["Hold Mitte open","Solve one and two sites","Stress demand by −20%"]
        evidence="network.engine.solve(mode='cost', anchor='Mitte', k=1,2) · bike · 20 minutes"
        link="#hub"
        kind="Scenario · public road graph and population weights"
        keys=("sites","coverage_pct")
    return dict(id=topic,question=QUESTIONS[topic],answer=answer,kind=kind,sql=sql,rows=rows,
                evidence=evidence,link=link,steps=steps,chart=dict(zip(["label","value"],keys)),
                ms=round(1000*(time.perf_counter()-started),2),abstain=False)


if __name__=="__main__":
    cards=[run(question) for question in QUESTIONS.values()]
    assert all(not card["abstain"] for card in cards)
    (ROOT/"results.json").write_text(json.dumps(cards,ensure_ascii=False,indent=2),encoding="utf8")
