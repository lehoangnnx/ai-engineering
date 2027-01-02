"""Frozen samples. Never send keys, labels or the other half of a pair to inference."""
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import unicodedata
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/"scripts"),str(ROOT/"projects/intent")]
from role_bench import load, extra, fingerprint

REV="42541b07c25a49604be129fba6d70b752be229c1"
URL=f"https://huggingface.co/datasets/GreenNode/banking77-vn/resolve/{REV}/data/test-00000-of-00001.parquet"
GROUPS={"request_refund":"refund","refund_not_showing_up":"review",
        "transfer_timing":"review","card_arrival":"delivery"}
SPLITS=("regression","vi","bitext","reserve","pairs","bank1","bank2")


def normalize(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().split())


def pairs():
    return [(f"{name}-{n}",t,y) for name,a,b,c,d in json.loads((HERE/"vi.json").read_text())
            for n,t,y in [(1,a,b),(2,c,d)]]


def bank():
    import pyarrow.parquet as pq
    with urlopen(URL,timeout=90) as response:
        data=response.read(3_000_000)
    rows=pq.read_table(io.BytesIO(data),columns=["text","label_text"],use_threads=False).to_pylist()
    seen={normalize(t) for part in [load("regression"),load("vi"),pairs()] for _,t,_ in part}
    groups={g:[] for g in GROUPS}
    for row in rows:
        tag=row["label_text"].casefold().strip()
        t=row["text"].strip()
        key=normalize(t)
        if tag in groups and key and len(t)<=360 and key not in seen:
            seen.add(key)
            h=sha256(("vi-refund-v3|"+key).encode()).hexdigest()
            groups[tag].append((h,t))
    selected=[]
    for tag,y in GROUPS.items():
        group=sorted(groups[tag])
        if len(group)<16:
            raise ValueError((tag,len(group)))
        for rank,(digest,t) in enumerate(group[:16]):
            selected.append((rank,tag+"-"+digest[:16],t,y))
    return [[(k,t,y) for rank,k,t,y in selected if rank%2==parity] for parity in (0,1)]


def sample(split):
    if split=="pairs":
        return pairs()
    if split=="reserve":
        return extra()
    if split in ("bank1","bank2"):
        return bank()[int(split[-1])-1]
    return load(split)
