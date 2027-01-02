"""Pair a shadow verifier with the exact 29 first-stage proposals preserved in Git."""
from hashlib import sha256
import json
from pathlib import Path
from payer_study import MODELS, ROOT, STUDY, previous
from semantic import route
from refund_gate import decide
from intent_check import metrics


def check():
    evidence=json.loads((ROOT/"projects/intent/payer.json").read_text(encoding="utf-8"))
    before=previous()
    keys={(split,row[0]) for split,rows in before.items() for row in rows if route(row[2])=="refund"}
    assert len(keys)==29 and len(evidence["jobs"])==4
    snapshot=json.loads(STUDY.read_text())
    initial={(s["split"],r[0]):r[3] for s in snapshot["runs"] for r in s["rows"]}
    initial.update({("regression",str(r["case"])):r["semantic"]["intent"]
                    for r in snapshot["integration"]["pairs"]})
    for model in MODELS:
        jobs=[j for j in evidence["jobs"] if j["model"]==model]
        assert len(jobs)==2 and {j["group"] for j in jobs}=={"local","external"}
        assert len({j["weights"] for j in jobs})==1
        outcomes={}
        for j in jobs:
            assert j["script"]==sha256(Path(__file__).with_name("payer_study.py").read_bytes()).hexdigest()
            assert j["snapshot"]==sha256(STUDY.read_bytes()).hexdigest()
            assert len(j["rows"])==j["n"]
            for split,key,payer,i,o,ms in j["rows"]:
                assert (split,key) not in outcomes and min(i,o,ms)>0
                assert payer in ("A","B","C")
                assert (split in ("regression","vi"))==(j["group"]=="local")
                outcomes[split,key]=(payer,i,o,ms)
        assert set(outcomes)==keys
        scores={}
        for split,rows in before.items():
            final=[]
            for key,y,event,*_ in rows:
                label=route(event)
                if label=="refund":
                    payer,i,o,ms=outcomes[split,key]
                    label="refund" if payer=="A" else "review"
                else:
                    i=o=ms=0
                final.append([key,y,event,label,i,o,ms])
            scores[split]=metrics(final)
            print(model,split,{k:scores[split][k] for k in ("correct","fp","fn","reviews")})
        print("Replay",model,decide(scores,reserve=True),"extra tokens",
              sum(i+o for payer,i,o,ms in outcomes.values()))
        if model=="qwen3:8b":
            gold={(s,k):y for s,rows in before.items() for k,y,*_ in rows}
            agreed={k for k in keys if outcomes[k][0]=="A" and initial[k]=="refund"}
            discord={k for k in keys if (outcomes[k][0]=="A")!=(initial[k]=="refund")}
            fp=sum(gold[k]!="refund" for k in agreed)
            fn=sum(y=="refund" and k not in agreed for k,y in gold.items())
            print("Exploratory agreement",len(agreed),"disagree",len(discord),"fp",fp,"fn",fn)
            assert (len(agreed),len(discord),fp,fn)==(16,11,0,18)
    print("Payer replay OK",evidence["run"])


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    check()
