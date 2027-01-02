"""One runner per pair of model and dataset. Synthetic or public text only."""
from hashlib import sha256
import json
import os
import sys
from time import monotonic
from sample import HERE, sample, fingerprint, SPLITS
from decision import MODELS, classify
from run import container, pull_chat, GEMMA_RUNTIME
from models import api


def run(model,split):
    if model not in MODELS or split not in SPLITS:
        raise ValueError("unknown experiment")
    rows=sample(split)
    digest=fingerprint(rows)
    print("SAMPLE",split,digest)
    with container(GEMMA_RUNTIME,11434,{"OLLAMA_NUM_PARALLEL":"1"},["ollama","list"]) as (cid,port):
        os.environ["COURSE_OLLAMA_PORT"]=str(port)
        pull_chat(cid,model)
        weights,=[m["digest"] for m in api("tags")["models"] if m["name"]==model]
        results=[]
        for key,ticket,gold in rows:
            start=monotonic()
            out=classify(model,ticket,lambda payload:api("chat",payload))
            row=[key,gold,out["event"],*out["tokens"],round(1000*(monotonic()-start))]
            print("TRACE",json.dumps(row))
            results.append((gold,out))
        summary=dict(model=model,split=split,weights=weights,dataset=digest,
                     contract=sha256((HERE/"decision.py").read_bytes()).hexdigest())
        for field in ("intent","support"):
            summary[field]=[sum(y==o[field] for y,o in results),
                            sum(y!="refund" and o[field]=="refund" for y,o in results),
                            sum(y=="refund" and o[field]!="refund" for y,o in results)]
        print("SUMMARY",json.dumps(summary))


if __name__=="__main__":
    run(*sys.argv[1:])
