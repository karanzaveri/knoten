"""Offline answer checks against reviewed fixture totals. No provider calls."""
import json
from statistics import median
from analyst.engine import ROOT, run

cases = [
    ("margin","Explain Berlin margin","Wie hoch ist der Deckungsbeitrag?", "2,056.50"),
    ("delivery","Rank SLA charges","Welcher Bezirk trägt die SLA Kosten?", "116.25"),
    ("voucher","Voucher incrementality","Gutschein ausweiten?", "-0.92"),
    ("recovery","Estimate leakage","Gutscheinverlust prüfen", "58.50"),
    ("weather","Check rainfall","Bei Regen verspätet?", "13.77"),
    ("hub","Next hub?","Welcher Standort?", "8.28"),
]
observations=[]
for language,idx in [("en",1),("de",2)]:
    for case in cases:
        result=run(case[idx])
        assert result["id"]==case[0] and case[-1] in result["answer"]
        assert result["evidence"] and result["steps"] and result["rows"]
        assert result["sql"].startswith("select") or result["id"]=="hub"
        assert all(set(result["chart"].values())<=set(row) for row in result["rows"])
        observations.append(dict(language=language,topic=case[0],latency_ms=result["ms"]))
for unsupported in ["Madrid", "weather and margin", "orders", "Hamburg SLA", "DROP TABLE margin", "margin;"]:
    assert run(unsupported)["abstain"]
report=dict(passed=len(observations), abstentions=6,
            median_ms=median(o["latency_ms"] for o in observations),
            external_inference_eur=0, observations=observations)
(ROOT/"evaluation.json").write_text(json.dumps(report,indent=2))
print(report)
