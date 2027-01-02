"""Re-score every prediction, validate trial rules and test the event boundary offline."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

BASE=Path(__file__).resolve().parents[1]/"projects"
sys.path[:0]=[str(BASE/"intent"),str(BASE/"refund")]
from sets import load, fingerprint, PRIMARY, MODELS, GROUPS
from semantic import route, parse
from roles import combine
from report import semantic_score
from refund_gate import decide


def metrics(rows):
    correct=[y==p for k,y,e,p,*_ in rows]
    return dict(n=len(rows),correct=sum(correct),
                fp=sum(y!="refund" and p=="refund" for _,y,_,p,*_ in rows),
                fn=sum(y=="refund" and p!="refund" for _,y,_,p,*_ in rows),
                reviews=sum(p=="review" for _,_,_,p,*_ in rows),
                tokens=sum(i+o for *_,i,o,ms in rows),
                median_ms=median(row[-1] for row in rows),
                pairs=sum(a and b for a,b in zip(correct[::2],correct[1::2])))


def check(remote=False):
    data=json.loads((BASE/"intent/evidence.json").read_text(encoding="utf-8"))
    splits=("regression","vi","bitext")
    known={k:load(k) for k in splits if k!="bitext" or remote}
    texts=[s.casefold() for samples in known.values() for _,s,_ in samples]
    assert len(texts)==len(set(texts))
    index={(r["model"],r["split"]):r for r in data["matrix"]}
    assert len(index)==len(data["matrix"])==len(set(x["job"] for x in index.values()))==9
    contract=sha256((BASE/"refund/semantic.py").read_bytes()).hexdigest()
    for split in splits:
        ref=index[PRIMARY,split]
        labels=[row[:2] for row in ref["rows"]]
        if split in known:
            assert ref["dataset"]==fingerprint(known[split])
            assert labels==[[k,y] for k,t,y in known[split]]
        if split=="bitext":
            assert Counter(k.split("-")[0] for k,y in labels)=={k:v[1] for k,v in GROUPS.items()}
            assert all(GROUPS[k.split("-")[0]][0]==y for k,y in labels)
    for model in MODELS:
        scores={}
        for split in splits:
            run=index[model,split]
            ref=index[PRIMARY,split]
            rows=run["rows"]
            assert run["contract"]==contract and run["dataset"]==ref["dataset"]
            assert run["weights"]==index[model,"regression"]["weights"]
            assert len({r[0] for r in rows})==len(rows)==32
            assert [r[:2] for r in rows]==[r[:2] for r in ref["rows"]]
            for k,y,e,p,i,o,ms in rows:
                assert route(e)==p and min(i,o,ms)>0
            score=scores[split]=metrics(rows)
            assert all(score[k]==run[k] for k in ("correct","fp","fn"))
            if split!="vi":
                del score["pairs"]
            print(model,split,score)
        print(model,decide(scores))
    live=data["integration"]
    result=live["report"]
    assert result["files"]["semantic.py"]==contract
    assert result["model_digests"][PRIMARY]==index[PRIMARY,"regression"]["weights"]
    assert result["receipts"]==[["sen-R7",2,2150000,1]] and result["recover"]["R7"]==["confirmed"]*2
    assert result["controls"]=={"missing":403,"after_restart":{"R11":"revoked","R8":"stale","R9":"denied","R7":"disconnected"}}
    assert result["edges"]["gateway->model"]==35 and result["edges"]["workflow->provider"]==2
    assert result["quality"]==semantic_score(live["pairs"])
    assert [(r["case"],r["gold"]) for r in live["pairs"]]==[(int(k),y) for k,t,y in known["regression"]]
    diff=[r["case"] for r,b in zip(live["pairs"],index[PRIMARY,"regression"]["rows"])
          if r["semantic"]["intent"]!=b[3]]
    print("Gateway vs direct prediction changes",diff)
    good={s:dict(n=32,correct=32,fp=0,fn=0) for s in splits}
    assert decide(good)=="canary_candidate"
    for s in splits:
        for k,v in [("fp","block"),("fn","review")]:
            assert decide({**good,s:dict(good[s],**{k:1})})==v
    assert decide({**good,"regression":dict(good["regression"],correct=26)})=="review"
    for bad in ({},{"event":"refund"},{"event":"document","intent":"refund"}):
        try:
            parse(dict(model=PRIMARY,done=True,done_reason="stop",prompt_eval_count=3,
                       eval_count=1,message={"content":json.dumps(bad)}),PRIMARY)
        except ValueError:
            continue
        raise AssertionError("invalid event accepted")
    check_roles(index,known,remote)
    print("Intent evidence OK",data["run"],live["run"])


def check_roles(index,known,remote):
    evidence=json.loads((BASE/"intent/round2.json").read_text(encoding="utf-8"))
    report=evidence["integration"]["report"]
    pairs=evidence["integration"]["pairs"]
    ref=index[PRIMARY,"regression"]
    assert report["model_digests"][PRIMARY]==ref["weights"]
    assert report["quality"]==semantic_score(pairs,roles=True)
    assert report["controls"]=={"missing":403,"after_restart":{"R11":"revoked","R8":"stale","R9":"denied","R7":"disconnected"}}
    assert report["receipts"]==[["sen-R7",2,2150000,1]] and report["recover"]["R7"]==["confirmed"]*2
    assert report["private_outage"]==503 and report["public_fallback"]=="qwen3:0.6b"
    assert report["edges"]["workflow->provider"]==2
    assert report["edges"]["gateway->model"]==36+sum(r["semantic"]["direction"] is not None for r in pairs)
    for p in ("semantic.py","roles.py"):
        assert report["files"][p]==sha256((BASE/"refund"/p).read_bytes()).hexdigest()
    live=[[str(r["case"]),r["gold"],v["event"],v["intent"],*v["tokens"],v["ms"],v["direction"]]
          for r in pairs for v in [r["semantic"]]]
    if remote:
        from role_bench import extra
        known["reserve"]=extra()
        texts=[s.casefold() for samples in known.values() for _,s,_ in samples]
        assert len(texts)==len(set(texts))
    scores={}
    assert len(evidence["runs"])==3
    for item in [{"split":"regression","rows":live},*evidence["runs"]]:
        split=item["split"]
        rows=item["rows"]
        assert len(rows)==len({k for k,*_ in rows})==32
        if split!="regression":
            assert item["model"]==PRIMARY and item["weights"]==ref["weights"]
            assert item["files"]=={p:report["files"][p] for p in ("semantic.py","roles.py")}
            if split in known:
                assert fingerprint(known[split])==item["dataset"]
        if split!="reserve":
            prior=index[PRIMARY,split]
            if split!="regression":
                assert item["dataset"]==prior["dataset"]
            assert [r[:2] for r in rows]==[r[:2] for r in prior["rows"]]
        else:
            assert Counter(k.split("-")[0] for k,*_ in rows)=={k:v[1] for k,v in GROUPS.items()}
            assert all(GROUPS[k.split("-")[0]][0]==y for k,y,*_ in rows)
            assert not {r[0] for r in rows}.intersection(r[0] for r in index[PRIMARY,"bitext"]["rows"])
            if remote:
                assert [r[:2] for r in rows]==[[k,y] for k,t,y in known[split]]
        for k,y,e,p,i,o,ms,d in rows:
            assert combine(route(e),d)==p and min(i,o,ms)>0
        before=metrics([[k,y,e,route(e),i,o,ms] for k,y,e,p,i,o,ms,d in rows])
        after=scores[split]=metrics([r[:7] for r in rows])
        if split!="regression":
            assert all(item[k]==after[k] for k in ("correct","fp","fn","n"))
        if split!="vi":
            del after["pairs"]
        print("Direction",split,"before",before["correct"],before["fp"],before["fn"],
              "calls",sum(r[-1] is not None for r in rows),"after",after)
    print("Round 2",decide(scores,reserve=True))
    assert combine("refund","outgoing")=="review"
    assert combine("refund","unclear")=="review"
    assert combine("refund","incoming")=="refund"
    for label in ("delivery","review"):
        assert combine(label,None)==label
    try:
        decide({k:s for k,s in scores.items() if k!="reserve"},reserve=True)
    except ValueError:
        pass
    else:
        raise AssertionError("missing reserve accepted")
    try:
        combine("refund",None)
    except ValueError:
        pass
    else:
        raise AssertionError("missing flow accepted")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    check("--remote" in sys.argv)
