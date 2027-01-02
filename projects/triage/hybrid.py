"""End-to-end shadow triage: two live models, no credentials for payment."""
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from urllib.request import urlopen

from sample import HERE, normalize, GROUPS, SPLITS, URL, bank, sample
from decision import PRIMARY, classify, route

def previous():
    saved=json.loads((HERE.parent/"intent/round2.json").read_text())
    by_split={s["split"]:[r[:2]+[r[3]] for r in s["rows"]] for s in saved["runs"]}
    by_split["regression"]=[[str(r["case"]),r["gold"],r["semantic"]["intent"]]
                            for r in saved["integration"]["pairs"]]
    return by_split


def combine(event,topic):
    if topic not in ("refund","review","delivery"):
        raise ValueError("unknown topic")
    action=route(event)
    support=route(event,True)
    if topic=="refund":
        support="refund"
    return action,support


def unseen(existing):
    import pyarrow.parquet as pq
    # The training split of the external corpus is unused by either classifier in this lab.
    with urlopen(URL.replace("/test-","/train-"),timeout=90) as f:
        raw=f.read(4000000)
    rows=pq.read_table(io.BytesIO(raw),columns=["text","label_text"],use_threads=False).to_pylist()
    seen={normalize(t) for rs in existing.values() for k,t,y in rs}
    groups={g:[] for g in GROUPS}
    for r in rows:
        g=r["label_text"].casefold().strip()
        t=r["text"].strip()
        key=normalize(t)
        if g in groups and key and len(t)<=360 and key not in seen:
            seen.add(key)
            groups[g].append((sha256(("vi-independent-v4|"+key).encode()).hexdigest(),t))
    return [(g+"-"+h[:16],t,GROUPS[g]) for g in groups for h,t in sorted(groups[g])[:8]]


def old_errors(sets):
    originals=previous()
    wanted={(s,k) for s,rows in originals.items() for k,y,p in rows if (y=="refund")!=(p=="refund")}
    return [(s+"/"+k,t,y) for s,rows in sets.items() for k,t,y in rows if (s,k) in wanted]


def run(split):
    from assist import training,encoder,LinearSVC,TOPICS
    from run import container,pull_chat,GEMMA_RUNTIME
    from models import api
    if split not in ("old16","new32"):
        raise ValueError(split)
    sets={k:sample(k) for k in SPLITS[:5]}
    sets["bank1"],sets["bank2"]=bank()
    rows=old_errors(sets) if split=="old16" else unseen(sets)
    if len(rows)!={"old16":16,"new32":32}[split]:
        raise ValueError("missing cases")
    train,_=training(sets)
    ref=json.loads((HERE/"queue.json").read_text())
    if sha256(json.dumps(train).encode()).hexdigest()!=ref["train"]:
        raise ValueError("training mismatch")
    if {normalize(t) for k,t in train} & {normalize(t) for k,t,y in rows}:
        raise ValueError("train/test overlap")
    with tempfile.TemporaryDirectory() as d:
        version,encode=encoder(Path(d))
        if version!=ref["encoder"]:
            raise ValueError("encoder changed")
        clf=LinearSVC(C=10,random_state=17,dual="auto",max_iter=10000)
        clf.fit(encode([t for k,t in train]),[k for k,t in train])
        topics=clf.predict(encode([t for k,t,y in rows]))
        del encode
    with container(GEMMA_RUNTIME,11434,{"OLLAMA_NUM_PARALLEL":"1"},["ollama","list"]) as (cid,port):
        os.environ["COURSE_OLLAMA_PORT"]=str(port)
        pull_chat(cid,PRIMARY)
        weights,=[m["digest"] for m in api("tags")["models"] if m["name"]==PRIMARY]
        for (key,t,y),topic in zip(rows,topics):
            result=classify(PRIMARY,t,lambda payload:api("chat",payload))
            event=result["event"]
            action,support=combine(event,TOPICS[topic])
            if action!=result["intent"]:
                raise ValueError("routing changed authorization")
            print("MERGE",json.dumps([key,y,event,TOPICS[topic],action,support]))
        print("SUMMARY",json.dumps(dict(split=split,weights=weights,encoder=version,train=ref["train"],
            sample=sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest())))


if __name__=="__main__":
    run(sys.argv[1])
