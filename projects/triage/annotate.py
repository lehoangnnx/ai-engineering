"""Local, shuffled, blind review packets. No external texts are committed."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import random
from sample import bank, pairs, normalize
from decision import EVENTS


def packets():
    rows=pairs()+sum(bank(),[])
    items={sha256(normalize(t).encode()).hexdigest()[:24]:t for k,t,y in rows}
    if len(items)!=96:
        raise ValueError("duplicate or missing prompts")
    return items


def export(items,path):
    rows=[{"key":k,"text":v,"event":""} for k,v in items.items()]
    random.SystemRandom().shuffle(rows)
    with path.open("x",encoding="utf-8") as f:
        json.dump(rows,f,indent=2,ensure_ascii=False)


def labels(items,path):
    rows=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows,list) or len(rows)!=len(items):
        raise ValueError("wrong size")
    result={}
    for r in rows:
        k=r["key"]
        if k in result or k not in items or r["text"]!=items[k] or r["event"] not in EVENTS.values():
            raise ValueError("unknown ID, changed text, missing event or duplicate annotation")
        result[k]=r["event"]
    return result


def compare(items,a,b):
    if a.samefile(b):
        raise ValueError("two distinct files required")
    left,right=labels(items,a),labels(items,b)
    conflicts=sorted(k for k in items if left[k]!=right[k])
    print("Exact event agreement",len(items)-len(conflicts),"/",len(items))
    print("Resolve manually",*conflicts)
    return conflicts


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["create","compare"])
    p.add_argument("first",type=Path)
    p.add_argument("second",type=Path)
    args=p.parse_args()
    if args.mode=="create":
        if args.first.exists() or args.second.exists() or args.first.resolve()==args.second.resolve():
            raise SystemExit("Use two new paths outside the repository")
        items=packets()
        for path in [args.first,args.second]:
            export(items,path)
    else:
        compare(packets(),args.first,args.second)
