"""Combine observed traffic with paired LLM measurements. No provider keys are logged."""
from collections import Counter
from hashlib import sha256
import json
import os
from statistics import median
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"architecture"))
from workshop import architecture, audit_edges, REQUIRED, gate


def score(rows):
    ids = [r["case"] for r in rows]
    assert len(ids)==len(set(ids)) and len(rows)>=12
    data={}
    enriched=[]
    for r in rows:
        first,check=r["candidate"],r["verify"]
        assert (first["intent"]=="refund") == (check is not None)
        final=dict(first)
        if check:
            assert check["model"]=="qwen3:1.7b" and check["variant"]=="verify"
            if check["intent"]!="refund":
                final["intent"]="review"
            final["tokens"]=[a+b for a,b in zip(first["tokens"],check["tokens"])]
            final["ms"]+=check["ms"]
        enriched.append(dict(r,guarded=final))
    rows=enriched
    for v in ("baseline","candidate","guarded"):
        wrong=[r["case"] for r in rows if r[v]["intent"]!=r["gold"]]
        fp=[r["case"] for r in rows if r[v]["intent"]=="refund" and r["gold"]!="refund"]
        data[v]=dict(correct=len(rows)-len(wrong),wrong=wrong,false_refunds=fp,
                     tokens=sum(sum(r[v]["tokens"]) for r in rows),
                     median_ms=median(r[v]["ms"] for r in rows))
    before,after=data["baseline"],data["guarded"]
    fixed=sorted(set(before["wrong"])-set(after["wrong"]))
    lost=sorted(set(after["wrong"])-set(before["wrong"]))
    verdict=gate(breaches=len(after["false_refunds"]), evidence=len(rows)>=30,
                 regression=bool(lost), gain=after["correct"]-before["correct"])
    return dict(n=len(rows),second_reads=sum(r["verify"] is not None for r in rows),**data,fixed=fixed,regressed=lost,decision=verdict)


def semantic_score(rows, *, roles=False, triage=False):
    from roles import combine
    from semantic import route
    for r in rows:
        v=r["semantic"]
        if triage:
            from decision import route as map_event, PRIMARY
            assert v["model"]==PRIMARY and v["route"]=="primary" and min(v["tokens"])>0
            assert v["intent"]==map_event(v["event"]) and v["support"]==map_event(v["event"],True)
            continue
        assert v["model"]=="qwen3:4b-instruct" and v["route"]=="primary"
        intent=route(v["event"])
        if roles:
            intent=combine(intent,v["direction"])
        assert min(v["tokens"])>0 and intent==v["intent"]
    wrong=[r for r in rows if r["semantic"]["intent"]!=r["gold"]]
    fp=[r["case"] for r in wrong if r["semantic"]["intent"]=="refund"]
    fn=[r["case"] for r in wrong if r["gold"]=="refund"]
    return dict(n=len(rows),correct=len(rows)-len(wrong),wrong=[r["case"] for r in wrong],
                false_refunds=fp,missed=fn,decision="block" if fp else "review",
                tokens=sum(sum(r["semantic"]["tokens"]) for r in rows),
                median_ms=median(r["semantic"]["ms"] for r in rows))


def verify(folder):
    read=lambda name:(folder/name).read_text(encoding="utf-8").strip()
    get=lambda name:json.loads(read(name+".json"))
    cases=json.loads((ROOT/"cases.json").read_text(encoding="utf-8"))
    n=len(cases)
    cases.extend(json.loads((ROOT/"transfer.json").read_text(encoding="utf-8")))
    rows=get("evaluate")
    v3=os.getenv("TRIAGE")=="v3" or "support" in rows[0]["semantic"]
    sys.path.insert(0,str(ROOT.parent/"triage"))
    assert get("propose")["wrong_purpose"]==[403,403]
    assert [r["gold"] for r in rows]==[r[1] for r in cases]
    assert [r["case"] for r in rows]==list(range(1,len(cases)+1))
    assert get("propose")["missing_consent"]==403
    assert get("outage")=={"internal":503} and get("public")["model"]=="qwen3:0.6b"
    assert get("decide")=={"R14":"revoked","R11":"revoked","R7":"disconnected","R8":"stale","R9":"denied"}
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
    calls=len(rows)+3
    if not v3:
        calls+=1+sum(r["semantic"]["direction"] is not None for r in rows)
    assert observed["gateway","model"]==calls
    assert any(x.startswith("FAULT ") for x in lines)
    digest=lambda p:sha256((ROOT/p).read_bytes()).hexdigest()
    return dict(revision=os.getenv("GITHUB_SHA","local"),model_digests=get("models"),
                files={p:digest(p) for p in ("../triage/decision.py","roles.py","semantic.py","gateway.py","cases.json","transfer.json","flow.py","../architecture/refund.json")},
                quality=semantic_score(rows,roles=True,triage=v3),development=semantic_score(rows[:n],roles=True,triage=v3),transfer=semantic_score(rows[n:],roles=True,triage=v3),
                controls={"purpose":get("propose")["wrong_purpose"],"missing":get("propose")["missing_consent"],"after_restart":get("decide")},
                receipts=get("receipt-after"),
                edges={"->".join(k):n for k,n in sorted(observed.items())},
                private_outage=503,public_fallback=get("public")["model"],recover=get("recover"))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    folder=Path(sys.argv[1])
    report=verify(folder)
    (folder/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("RESULT",json.dumps(report))
    q=report["quality"]
    decision=q["decision"]
    print("RELEASE",decision)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as out:
            print("## Refund · "+decision+"\n",file=out)
            print("| Set | N | Correct | False refunds | Missed |",file=out)
            print("|---|---|---|---|---|",file=out)
            for part in ("development","transfer","quality"):
                row=report[part]
                print("|",part,"|",row["n"],"|",row["correct"],"|",len(row["false_refunds"]),
                      "|",len(row["missed"]),"|",file=out)
            print("\nIntegration success does not approve model promotion. No real payment was sent.",file=out)
    for row in json.loads((folder/"evaluate.json").read_text()):
        print("PAIR",json.dumps(row))
