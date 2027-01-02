"""Frozen splits. No text or labels from a split are used to generate prompts."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
VERSION="430d1a89bd93bd1fa23c16f29dd53e73f0087443"
URL=("https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset/"
     "resolve/"+VERSION+"/Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv")
GROUPS={"get_refund":("refund",8), "track_order":("delivery",8), "get_invoice":("review",4),
        "check_invoice":("review",4), "check_refund_policy":("review",4), "track_refund":("review",4)}
MODELS=("qwen3:1.7b","qwen3:4b-instruct","gemma3:4b")
PRIMARY="qwen3:4b-instruct"


def local(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def load(split):
    if split=="regression":
        rows=local("../refund/cases.json")+local("../refund/transfer.json")
        return [(str(n),t,y) for n,(t,y) in enumerate(rows,1)]
    if split=="vi":
        return [(f"{family}-{s}",text,y) for family,a,b,c,d in local("vi.json")
                for s,text,y in [(1,a,b),(2,c,d)]]
    if split!="bitext":
        raise ValueError(split)
    with urlopen(URL,timeout=90) as response:
        raw=response.read(30_000_000)
    groups={k:{} for k in GROUPS}
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        text=r["instruction"].strip()
        if r["intent"] in groups and 0<len(text)<=360:
            key=sha256(("refund-k3-v1|"+text).encode()).hexdigest()
            groups[r["intent"]][key]=text
    selected=[]
    for label,(target,count) in GROUPS.items():
        if len(groups[label])<count:
            raise ValueError(label)
        for h in sorted(groups[label])[:count]:
            selected.append((label+"-"+h[:16],groups[label][h],target))
    return selected


def fingerprint(rows):
    if len(rows)!=32 or len({s.casefold() for _,s,_ in rows})!=32:
        raise ValueError("invalid split")
    return sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()
