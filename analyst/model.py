"""Optional CLI intent resolver. The model never receives warehouse records."""
import json
import os
import sys
from urllib.request import Request, urlopen
from analyst.engine import QUESTIONS, run


def route(question):
    schema={"type":"object","properties":{"topic":{"type":"string","enum":[*QUESTIONS,"unknown"]}},
            "required":["topic"],"additionalProperties":False}
    payload=dict(model=os.environ["KNOTEN_ANALYST_MODEL"],store=False,input=question[:180],
                 instructions="Choose one Berlin investigation. Use unknown if ambiguous or unsupported. "+json.dumps(QUESTIONS),
                 text={"format":{"type":"json_schema","name":"intent","schema":schema,"strict":True}})
    request=Request("https://api.openai.com/v1/responses",data=json.dumps(payload).encode(),
                    headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"],"Content-Type":"application/json"})
    with urlopen(request,timeout=30) as reply:
        response=json.load(reply)
    labels=[json.loads(part["text"])["topic"] for item in response["output"] if item["type"]=="message"
            for part in item["content"] if part["type"]=="output_text"]
    topic=labels[0] if response["status"]=="completed" and len(labels)==1 else "unknown"
    return run(QUESTIONS.get(topic,""))


if __name__=="__main__":
    print(json.dumps(route(" ".join(sys.argv[1:]))))
