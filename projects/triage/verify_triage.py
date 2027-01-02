"""Reconstruct all strict and broad scores. Review the difference, not just the sum."""
import argparse
from hashlib import sha256
from collections import Counter
import json
from statistics import median
import sys
from sample import HERE, GROUPS, SPLITS, normalize, sample, bank, fingerprint
from decision import MODELS, PRIMARY, route
from hybrid import previous

sys.path.insert(0,str(HERE.parent/"refund"))
from report import semantic_score, audit_edges, architecture, REQUIRED


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def score(rows,broad=False):
    bad=[]
    missed=[]
    false=[]
    for k,y,event,*_ in rows:
        label=route(event,broad)
        if label!=y:
            bad.append(k)
            if label=="refund":
                false.append(k)
            if y=="refund":
                missed.append(k)
    return (len(rows)-len(bad),len(false),len(missed))


def deltas(old,by_split):
    result={}
    for name,rows in old.items():
        assert [r[:2] for r in rows]==[r[:2] for r in by_split[name]]
        for (k,y,p),(_,_,event,*_) in zip(rows,by_split[name]):
            before=(y=="refund")!=(p=="refund")
            after=(y=="refund")!=(route(event)=="refund")
            if before or after:
                result[name+"/"+k]=("retained" if before and after else "fixed" if before else "new",event)
    return result


def gate(by_split):
    if set(by_split)!=set(SPLITS) or any(len(r)!=32 for r in by_split.values()):
        return "incomplete"
    scores={s:score(r) for s,r in by_split.items()}
    if any(fp for _,fp,_ in scores.values()):
        return "block"
    if any(fn for _,_,fn in scores.values()) or scores["regression"][0]<27:
        return "review"
    return "eligible_for_human_review"


def check(remote=False,verbose=False):
    old=previous()
    runs=read("measurements.json")["runs"]
    index={(s["model"],s["split"]):s for s in runs}
    expected={(m,s) for m in MODELS[:2] for s in SPLITS}|{(MODELS[2],s) for s in SPLITS[:2]}
    assert set(index)==expected and len(runs)==len(expected)==len({j["job"] for j in runs})
    contract=sha256((HERE/"decision.py").read_bytes()).hexdigest()
    inputs={s:sample(s) for s in ("regression","vi","pairs")}
    if remote:
        inputs.update({s:sample(s) for s in ("bitext","reserve")})
        inputs["bank1"],inputs["bank2"]=bank()
    texts=[normalize(t) for rs in inputs.values() for k,t,y in rs]
    assert len(texts)==len(set(texts))
    for s in SPLITS:
        ref=index[PRIMARY,s]
        labels=[row[:2] for row in ref["rows"]]
        if s in inputs:
            assert fingerprint(inputs[s])==ref["dataset"]
            assert labels==[[k,y] for k,t,y in inputs[s]]
        if s.startswith("bank"):
            assert Counter(k.split("-")[0] for k,y in labels)=={g:8 for g in GROUPS}
            assert all(GROUPS[k.split("-")[0]]==y for k,y in labels)
    assert not set(r[0] for r in index[PRIMARY,"bank1"]["rows"]) & set(r[0] for r in index[PRIMARY,"bank2"]["rows"])
    for (model,s),entry in index.items():
        ref=index[PRIMARY,s]
        rows=entry["rows"]
        assert len({r[0] for r in rows})==len(rows)==32
        assert [r[:2] for r in rows]==[r[:2] for r in ref["rows"]]
        assert entry["contract"]==contract and entry["dataset"]==ref["dataset"]
        assert entry["weights"]==index[model,"regression"]["weights"]
        assert all(min(i,o,ms)>0 for k,y,e,i,o,ms in rows)
        for broad,field in [(False,"intent"),(True,"support")]:
            assert list(score(rows,broad))==entry[field]
    for model in MODELS:
        sets={s:index[model,s]["rows"] for s in SPLITS if (model,s) in index}
        for s,rows in sets.items():
            good=[y==route(e) for k,y,e,*_ in rows]
            paired=sum(a and b for a,b in zip(good[::2],good[1::2])) if s in ("vi","pairs") else "-"
            print(model,s,score(rows),score(rows,True),"pairs",paired,"tokens",sum(i+o for k,y,e,i,o,t in rows),
                  "median ms",median(r[-1] for r in rows))
        if len(sets)!=len(SPLITS):
            continue
        change=deltas(old,sets)
        counts=Counter(flag for flag,event in change.values())
        assert counts["fixed"]+counts["retained"]==16
        print("Prior 128",model,score(sum((sets[s] for s in old),[])),dict(counts))
        print("All 224",model,score(sum(sets.values(),[])),gate(sets))
        if verbose:
            for k,(flag,event) in change.items():
                print(model,k,flag,event)
    live=read("integration.json")
    result=live["report"]
    pairs=live["pairs"]
    ref=index[PRIMARY,"regression"]
    assert result["files"]["../triage/decision.py"]==contract
    assert result["model_digests"][PRIMARY]==ref["weights"]
    assert [[str(r["case"]),r["gold"]] for r in pairs]==[r[:2] for r in ref["rows"]]
    assert result["quality"]==semantic_score(pairs,triage=True)
    assert result["controls"]=={"missing":403,"purpose":[403,403],"after_restart":{
        "R7":"disconnected","R8":"stale","R9":"denied","R11":"revoked","R14":"revoked"}}
    assert result["private_outage"]==503 and result["public_fallback"]=="qwen3:0.6b"
    assert result["recover"]["R7"]==["confirmed","confirmed"] and result["receipts"]==[["sen-R7",2,2150000,1]]
    edges={tuple(k.split("->")) for k,v in result["edges"].items() if v>0}
    assert edges==REQUIRED and not audit_edges(architecture(),edges)
    assert result["edges"]["gateway->model"]==35 and result["edges"]["workflow->provider"]==2
    changes=[p["case"] for p,r in zip(pairs,ref["rows"]) if p["semantic"]["event"]!=r[2]]
    print("Gateway event changes vs direct call",changes)
    verdict=gate({s:index[PRIMARY,s]["rows"] for s in SPLITS})
    if result["quality"]["false_refunds"]:
        verdict="block"
    if changes and verdict=="eligible_for_human_review":
        verdict="review"
    verify_shadow(index,inputs,remote)
    print("Triage evidence OK",live["run"],verdict)
    return verdict


def verify_shadow(index,inputs,remote):
    from hybrid import combine, old_errors, unseen
    shadow=read("queue.json")
    queue={s["split"]:s for s in shadow["sets"]}
    assert len(queue)==len(shadow["sets"])==8 and shadow["n"]==1440
    assert score([[k,y,{"refund":"request","delivery":"shipment","review":"other"}[t]]
                  for k,y,t in queue["fresh"]["rows"]])==(32,0,0)
    base=previous()
    before={(s+"/"+k):(y,p) for s,rows in base.items() for k,y,p in rows}
    expected={k for k,(y,p) in before.items() if (p=="refund")!=(y=="refund")}
    archived={}
    for s in SPLITS:
        measured=index[PRIMARY,s]
        assert measured["dataset"]==queue[s]["dataset"]
        assert len(queue[s]["rows"])==len(measured["rows"])
        for row,(k,y,topic) in zip(measured["rows"],queue[s]["rows"]):
            assert row[:2]==[k,y] and topic in ("refund","delivery","review")
            action,support=combine(row[2],topic)
            assert action==route(row[2])
            archived[s+"/"+k]=[y,row[2],topic,action,support]
    for title,names in [("old",SPLITS[:4]),("pairs",["pairs"]),("external",SPLITS[-2:]),("all",SPLITS)]:
        subset=[r for k,r in archived.items() if k.split("/")[0] in names]
        for i in (2,4):
            print(title,"E5" if i==2 else "assisted",
                  sum(r[0]==r[i] for r in subset),
                  sum(r[0]!="refund" and r[i]=="refund" for r in subset),
                  sum(r[0]=="refund" and r[i]!="refund" for r in subset))
    replays=read("shadow.json")["jobs"]
    assert len(replays)==2 and {j["split"] for j in replays}=={"old16","new32"}
    for job in replays:
        name=job["split"]
        rows=job["rows"]
        assert job["encoder"]==shadow["encoder"] and job["train"]==shadow["train"]
        assert job["weights"]==index[PRIMARY,"vi"]["weights"]
        assert len(rows)==len({r[0] for r in rows})==(16 if name=="old16" else 32)
        if remote:
            source=old_errors(inputs) if name=="old16" else unseen(inputs)
            assert [[k,y] for k,t,y in source]==[r[:2] for r in rows]
            assert sha256(json.dumps(source,ensure_ascii=False).encode()).hexdigest()==job["sample"]
        for k,y,event,topic,action,support in rows:
            assert combine(event,topic)==(action,support)
        if name=="old16":
            assert {r[0] for r in rows}==expected
            print("Replay differences", [k for k,*r in rows if r!=archived[k]])
        else:
            assert Counter(r[0].split("-")[0] for r in rows)=={g:8 for g in GROUPS}
            assert all(GROUPS[r[0].split("-")[0]]==r[1] for r in rows)
        for i in (4,5):
            print(name,"strict" if i==4 else "assisted",sum(r[1]==r[i] for r in rows),
                  sum(r[1]!="refund" and r[i]=="refund" for r in rows),
                  sum(r[1]=="refund" and r[i]!="refund" for r in rows))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    parser=argparse.ArgumentParser()
    parser.add_argument("--remote",action="store_true")
    parser.add_argument("--verbose",action="store_true")
    parser.add_argument("--strict",action="store_true")
    args=parser.parse_args()
    decision=check(args.remote,args.verbose)
    if args.strict and decision!="eligible_for_human_review":
        raise SystemExit(1)
