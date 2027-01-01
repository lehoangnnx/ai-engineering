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


def evaluate(scores, train, items, segments, eligible):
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
    for name,group in segments.items():
        batch = group & valid
        if batch.any():
            result[name] = dict(n=int(batch.sum()),hit10=round(float(hits[batch].any(axis=1).mean()),5))
    return result


def ease(likes, ridge):
    # Item-item regression, zero diagonal. Columns correspond to predicted items.
    gram = likes.astype("float64").T @ likes
    precision = np.linalg.inv(gram + ridge*np.eye(gram.shape[0]))
    weights = -precision/np.diag(precision)[None,:]
    np.fill_diagonal(weights,0.)
    raw = likes@weights
    return np.where((likes.sum(axis=1)>0)[:,None],raw,likes.sum(axis=0))


def select_ridge(training):
    # Inner temporal split: do not access the outer test interactions.
    dates = np.sort(training[:,3])
    inner = dates[int(.8*len(dates))]
    previous = training[training[:,3]<inner]
    later = training[(training[:,3]>=inner)&(training[:,2]>=4)]
    known = np.zeros((943,1682),dtype=np.float32)
    known[previous[:,0]-1,previous[:,1]-1] = previous[:,2]
    candidates = (known>0).any(axis=0)
    target = np.zeros_like(known,dtype=bool)
    target[later[:,0]-1,later[:,1]-1] = True
    target[:,~candidates] = False
    val = {}
    for ridge in (20,100,500):
        result = ease((known>=4).astype(np.float32),ridge)
        val[ridge] = evaluate(result,known,target,{},candidates)["ndcg10"]
    return int(inner),val,max(val,key=val.get)


def run(out,db):
    from search import search
    catalog_check = search(db)
    print("HYBRID",catalog_check)
    with urlopen(URL,timeout=60) as response:
        data = response.read(8000000)
    assert hashlib.sha256(data).hexdigest()=="50d2a982c66986937beb9ffb3aa76efe955bf3d5c6b761f4e3a7cd717c6a3229"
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
    relevant = np.zeros_like(test)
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
    # A zero row must have exactly zero scores. Eliminate machine-dependent
    # roundoff before stable ranking rather than treating noise as preference.
    scores[likes.sum(axis=1)==0] = 0.
    # No history → popularity, instead of resolving zero-vector ties by item ID.
    routed = np.where((likes.sum(axis=1)>0)[:,None],scores,popular)
    inner,validation,ridge = select_ridge(raw[before])
    enhanced = ease(likes,ridge)
    results = {k:evaluate(x,train,relevant,groups,eligible)
               for k,x in [("popularity",popular),("svd",scores),("routed",routed),("ease",enhanced)]}
    assert np.isfinite(scores).all() and results['routed']['users']>0
    return dict(search=catalog_check,validation=validation,ridge=ridge,inner_cutoff=inner,sha256=hashlib.sha256(data).hexdigest(),cutoff=cutoff,
                train=int(before.sum()),test=int((~before).sum()),
                unavailable_positives=excluded, catalog=int(eligible.sum()),metrics=results)
