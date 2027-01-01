"""Non-commercial educational evaluation on GroupLens MovieLens 100K.
F. Maxwell Harper & Joseph A. Konstan, 2015, doi:10.1145/2827872.
No data or per-user predictions are redistributed.
"""
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
import hashlib
import numpy as np

URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"


def evaluate(scores, train, items, genre, eligible):
    masked = np.where(eligible & (train==0),scores,-np.inf)
    top = np.argsort(-masked,axis=1,kind="stable")[:,:10]
    assert not np.any(np.take_along_axis(train,top,axis=1))
    assert np.all(eligible[top])
    hits = np.take_along_axis(items,top,axis=1)
    weights = 1/np.log2(np.arange(2,12))
    counts = items.sum(axis=1)
    valid = counts>0
    ideal = weights.cumsum()[np.minimum(counts[valid],10)-1]
    result = dict(users=int(valid.sum()),recall10=round(float((hits.sum(axis=1)[valid]/counts[valid]).mean()),5),
                  ndcg10=round(float(((hits@weights)[valid]/ideal).mean()),5),
                  coverage=int(np.unique(top[valid]).size))
    for name,group in genre.items():
        batch = group & valid
        if batch.any():
            result[name] = dict(n=int(batch.sum()),hit10=round(float(hits[batch].any(axis=1).mean()),5))
    return result


def run(out):
    with urlopen(URL,timeout=60) as response:
        data = response.read(8000000)
    with ZipFile(BytesIO(data)) as z:
        with z.open("ml-100k/u.data") as f:
            raw = np.loadtxt(f,dtype=np.int64)
    assert raw.shape==(100000,4)
    # One global cutoff. At no point does the factorization see a future user event.
    cutoff = int(np.sort(raw[:,3])[80000])
    before = raw[:,3]<cutoff
    train = np.zeros((943,1682),dtype=np.float32)
    test = np.zeros_like(train,dtype=bool)
    for rows,target in [(raw[before],train),(raw[~before],test)]:
        target[rows[:,0]-1,rows[:,1]-1] = rows[:,2]
    eligible = (train>0).any(axis=0)
    seen = (train>0).sum(axis=1)
    relevant = (test & False)
    holdout = raw[~before & (raw[:,2]>=4)]
    relevant[holdout[:,0]-1,holdout[:,1]-1] = True
    assert not ((train>0) & test).any()
    excluded = int(relevant[:,~eligible].sum())
    relevant[:,~eligible] = False
    groups = {"cold":seen==0, "warm":seen>0}
    likes = (train>=4).astype(np.float32)
    popular = np.broadcast_to(likes.sum(axis=0),train.shape)
    u,s,v = np.linalg.svd(likes,full_matrices=False)
    scores = (u[:,:32]*s[:32])@v[:32]
    # No history → popularity, instead of resolving zero-vector ties by item ID.
    routed = np.where((likes.sum(axis=1)>0)[:,None],scores,popular)
    results = {k:evaluate(x,train,relevant,groups,eligible)
               for k,x in [("popularity",popular),("svd",scores),("routed",routed)]}
    assert np.isfinite(scores).all() and results['routed']['users']>0
    return dict(sha256=hashlib.sha256(data).hexdigest(),cutoff=cutoff,
                train=int(before.sum()),test=int((~before).sum()),
                unavailable_positives=excluded, catalog=int(eligible.sum()),metrics=results)
