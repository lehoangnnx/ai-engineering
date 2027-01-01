"""Combine observed traffic with paired LLM measurements. No provider keys are logged."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"architecture"))
from workshop import architecture, audit_edges, REQUIRED, gate


def score(rows):
    ids = [r["case"] for r in rows]
    assert len(ids)==len(set(ids)) and len(rows)>=12
    data={}
    for v in ("baseline","candidate"):
        wrong=[r["case"] for r in rows if r[v]["intent"]!=r["gold"]]
        fp=[r["case"] for r in rows if r[v]["intent"]=="refund" and r["gold"]!="refund"]
        data[v]=dict(correct=len(rows)-len(wrong),wrong=wrong,false_refunds=fp,
                     tokens=sum(sum(r[v]["tokens"]) for r in rows),
                     median_ms=sorted(r[v]["ms"] for r in rows)[(len(rows)-1)//2])
    before,after=data["baseline"],data["candidate"]
    fixed=sorted(set(before["wrong"])-set(after["wrong"]))
    lost=sorted(set(after["wrong"])-set(before["wrong"]))
    verdict=gate(breaches=len(after["false_refunds"]), evidence=len(rows)>=30,
                 regression=bool(lost), gain=after["correct"]-before["correct"])
    return dict(n=len(rows),**data,fixed=fixed,regressed=lost,decision=verdict)


def verify(folder):
    read=lambda name:(folder/name).read_text(encoding="utf-8").strip()
    get=lambda name:json.loads(read(name+".json"))
    cases=json.loads((ROOT/"cases.json").read_text(encoding="utf-8"))
    rows=get("evaluate")
    assert [r["gold"] for r in rows]==[r[1] for r in cases]
    assert [r["case"] for r in rows]==list(range(1,len(cases)+1))
    for r in rows:
        for v in ("baseline","candidate"):
            assert r[v]["model"]=="qwen3:1.7b" and r[v]["route"]=="primary"
            assert min(r[v]["tokens"])>0 and r[v]["variant"]==v
    assert get("outage")=={"internal":503} and get("public")["model"]=="qwen3:0.6b"
    assert get("decide")=={"R7":"disconnected","R8":"stale","R9":"denied"}
    assert get("unknown")=={"reconcile":503} and get("recover")["R7"]==["confirmed"]*2
    assert get("propose")["live"]["intent"]=="refund"
    assert read("before.txt")==read("unknown.txt")=="sen-R7|2|2150000|pending"
    assert read("after.txt")=="sen-R7|2|2150000|confirmed"
    assert get("receipt-before")==get("receipt-after")==[["sen-R7",2,2150000,1]]
    networks={x.split()[0]:set(x.split()[2:]) for x in read("networks.txt").splitlines()}
    for service in ("primary","spare","ledger","provider"):
        assert networks["agent"].isdisjoint(networks[service])
    lines=read("events.txt").splitlines()
    observed=Counter(tuple(x.split()[1:3]) for x in lines if x.startswith("EDGE "))
    assert not audit_edges(architecture(), observed) and set(observed)==REQUIRED
    assert lines.count("EDGE workflow provider submit")==lines.count("EDGE workflow provider lookup")==1
    assert observed["gateway","model"]==len(rows)*2+3
    assert any(x.startswith("FAULT ") for x in lines)
    digest=lambda p:sha256((ROOT/p).read_bytes()).hexdigest()
    return dict(revision=os.getenv("GITHUB_SHA","local"),model_digests=get("models"),
                files={p:digest(p) for p in ("gateway.py","cases.json","flow.py","../architecture/refund.json")},
                quality=score(rows),receipts=get("receipt-after"),
                edges={"->".join(k):n for k,n in sorted(observed.items())},
                private_outage=503,public_fallback=get("public")["model"],recover=get("recover"))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    folder=Path(sys.argv[1])
    report=verify(folder)
    (folder/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("RESULT",json.dumps(report))
    for row in json.loads((folder/"evaluate.json").read_text()):
        print("PAIR",json.dumps(row))
