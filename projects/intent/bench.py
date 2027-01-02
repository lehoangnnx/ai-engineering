"""Run one frozen split against a real ephemeral Ollama server."""
from hashlib import sha256
import json
import os
import sys
from time import monotonic
from sets import ROOT, MODELS, fingerprint, load

sys.path[:0]=[str(ROOT.parent/"refund"),str(ROOT.parents[1]/"live")]
from run import container, pull_chat, OLLAMA, GEMMA_RUNTIME
from models import api
from semantic import build, parse


def run(model, split):
    if model not in MODELS:
        raise ValueError(model)
    rows=load(split)
    digest=fingerprint(rows)
    image=GEMMA_RUNTIME if model.startswith("gemma") else OLLAMA
    with container(image,11434,{"OLLAMA_NUM_PARALLEL":"1"},["ollama","list"]) as (cid,port):
        os.environ["COURSE_OLLAMA_PORT"]=str(port)
        pull_chat(cid,model)
        weights,=[m["digest"] for m in api("tags")["models"] if m["name"]==model]
        results=[]
        for key,ticket,gold in rows:
            start=monotonic()
            reply=api("chat",build(model,ticket))
            result=parse(reply,model)
            ms=round((monotonic()-start)*1000)
            row=[key,gold,result["event"],result["intent"],reply["prompt_eval_count"],reply["eval_count"],ms]
            print("MEASURE",json.dumps(row))
            results.append(row)
        summary={"model":model,"split":split,"weights":weights,"dataset":digest,
                 "contract":sha256((ROOT.parent/"refund/semantic.py").read_bytes()).hexdigest(),
                 "correct":sum(y==p for _,y,_,p,*_ in results),
                 "fp":sum(y!="refund" and p=="refund" for _,y,_,p,*_ in results),
                 "fn":sum(y=="refund" and p!="refund" for _,y,_,p,*_ in results)}
        print("BENCH",json.dumps(summary))


if __name__=="__main__":
    run(*sys.argv[1:])
