"""Run the isolated direction check and score it against the same first pass."""
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys
from time import monotonic
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"projects/intent"),str(ROOT/"projects/refund"),str(ROOT/"live")]
from sets import load, fingerprint, PRIMARY, GROUPS, URL
from roles import classify
from run import container, pull_chat, OLLAMA
from models import api


def extra():
    # Same frozen version and rank function, next disjoint block per stratum.
    with urlopen(URL,timeout=90) as response:
        raw=response.read(30_000_000)
    groups={k:{} for k in GROUPS}
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        text=r["instruction"].strip()
        if r["intent"] in groups and 0<len(text)<=360:
            key=sha256(("refund-k3-v1|"+text).encode()).hexdigest()
            groups[r["intent"]][key]=text
    return [(label+"-"+h[:16],groups[label][h],target)
            for label,(target,n) in GROUPS.items() for h in sorted(groups[label])[n:2*n]]


def evaluate(split):
    rows=extra() if split=="reserve" else load(split)
    digest=fingerprint(rows)
    with container(OLLAMA,11434,{"OLLAMA_NUM_PARALLEL":"1"},["ollama","list"]) as (cid,port):
        os.environ["COURSE_OLLAMA_PORT"]=str(port)
        pull_chat(cid,PRIMARY)
        weights,=[m["digest"] for m in api("tags")["models"] if m["name"]==PRIMARY]
        results=[]
        for key,text,gold in rows:
            start=monotonic()
            r=classify(PRIMARY,text,lambda payload:api("chat",payload))
            row=[key,gold,r["event"],r["intent"],*r["tokens"],round(1000*(monotonic()-start)),r["direction"]]
            print("ROLE",json.dumps(row))
            results.append(row)
        summary=dict(model=PRIMARY,weights=weights,split=split,dataset=digest,n=len(rows),
                     files={p:sha256((ROOT/"projects/refund"/p).read_bytes()).hexdigest()
                            for p in ("semantic.py","roles.py")},
                     correct=sum(y==p for _,y,_,p,*_ in results),
                     fp=sum(y!="refund" and p=="refund" for _,y,_,p,*_ in results),
                     fn=sum(y=="refund" and p!="refund" for _,y,_,p,*_ in results))
        print("BENCH",json.dumps(summary))


if __name__=="__main__":
    evaluate(sys.argv[1])
