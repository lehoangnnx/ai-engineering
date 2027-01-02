"""Study a separate help queue. It has no API for creating financial proposals."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
from urllib.request import urlopen
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
from sklearn.svm import LinearSVC
from sample import SPLITS, bank, sample, normalize, fingerprint
from sets import GROUPS, URL

MODEL="intfloat/multilingual-e5-small"
WEIGHTS="ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665"
TOPICS={**{k:y for k,(y,n) in GROUPS.items()},"cancel_order":"review","change_order":"review",
        "payment_issue":"review"}


def training(existing):
    # Reserve the third block *before* fitting. Never feed labels or sample IDs into the encoder.
    groups={k:{} for k in TOPICS}
    with urlopen(URL,timeout=90) as f:
        rows=csv.DictReader(io.StringIO(f.read(30_000_000).decode("utf-8-sig")))
    for row in rows:
        k=row["intent"]
        t=row["instruction"].strip()
        if k in groups and 0<len(t)<=360:
            h=sha256(("refund-k3-v1|"+t).encode()).hexdigest()
            groups[k][h]=t
    seen={normalize(t) for cases in existing.values() for key,t,y in cases}
    fresh=[]
    for k,(y,n) in GROUPS.items():
        for h in sorted(groups[k])[2*n:3*n]:
            t=groups[k][h]
            if normalize(t) in seen:
                raise ValueError("overlap")
            seen.add(normalize(t))
            fresh.append((k+"-"+h[:16],t,y))
    train=[]
    for k,group in groups.items():
        count=0
        for h in sorted(group):
            t=group[h]
            if normalize(t) not in seen:
                train.append((k,t))
                seen.add(normalize(t))
                count+=1
            if count==160:
                break
        if count!=160:
            raise ValueError((k,count))
    return train,fresh


def encoder(folder):
    with urlopen("https://huggingface.co/api/models/"+MODEL,timeout=45) as f:
        version=json.load(f)["sha"]
    for name in ["tokenizer.json","model.onnx"]:
        url=f"https://huggingface.co/{MODEL}/resolve/{version}/onnx/{name}"
        digest=sha256()
        with urlopen(url,timeout=150) as f,(folder/name).open("wb") as dst:
            while chunk:=f.read(1048576):
                digest.update(chunk)
                dst.write(chunk)
        if name=="model.onnx" and digest.hexdigest()!=WEIGHTS:
            raise ValueError("unexpected ONNX weights")
    tok=Tokenizer.from_file(str(folder/"tokenizer.json"))
    tok.enable_padding(pad_id=1,pad_token="<pad>")
    tok.enable_truncation(max_length=128)
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    net=ort.InferenceSession(str(folder/"model.onnx"),opts,providers=["CPUExecutionProvider"])

    def encode(texts):
        features=[]
        for i in range(0,len(texts),32):
            batch=tok.encode_batch(["query: "+t for t in texts[i:i+32]])
            ids=np.array([r.ids for r in batch],dtype=np.int64)
            mask=np.array([r.attention_mask for r in batch],dtype=np.int64)
            args={"input_ids":ids,"attention_mask":mask,"token_type_ids":np.zeros_like(ids)}
            x=net.run(None,{k.name:args[k.name] for k in net.get_inputs()})[0]
            if x.ndim!=3:
                raise ValueError("token embeddings required")
            pooled=(x*mask[:,:,None]).sum(axis=1)/mask.sum(axis=1,keepdims=True)
            features.append(pooled/np.linalg.norm(pooled,axis=1,keepdims=True))
        return np.vstack(features)
    return version,encode


def run():
    sets={k:sample(k) for k in SPLITS[:5]}
    sets["bank1"],sets["bank2"]=bank()
    train,sets["fresh"]=training(sets)
    print("Training",len(train))
    with tempfile.TemporaryDirectory() as d:
        version,encode=encoder(Path(d))
        clf=LinearSVC(C=10,random_state=17,dual="auto",max_iter=10000)
        clf.fit(encode([t for k,t in train]),[k for k,t in train])
        for name,rows in sets.items():
            pred=clf.predict(encode([t for k,t,y in rows]))
            compact=[[key,y,TOPICS[k]] for (key,t,y),k in zip(rows,pred)]
            print("QUEUE",json.dumps(dict(split=name,dataset=fingerprint(rows),rows=compact)))
        print("SUMMARY",json.dumps(dict(encoder=version,weights=WEIGHTS,n=len(train),
                                        train=sha256(json.dumps(train).encode()).hexdigest())))


if __name__=="__main__":
    run()
