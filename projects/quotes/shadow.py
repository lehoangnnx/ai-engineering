"""A predeclared decision rule on synthetic shadow logs, never a live rollout."""
from collections import defaultdict
from csv import DictReader
from math import ceil
from pathlib import Path
from statistics import mean


def load():
    with Path(__file__).with_name('shadow.csv').open(encoding='utf8') as f:
        return [{k:v if k in ('id','account') else int(v) for k,v in row.items()}
                for row in DictReader(f)]


def score(rows):
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('Require unique requests')
    groups=defaultdict(list)
    for r in rows:
        if r['correct'] not in (0,1) or r['critical'] not in (0,1):
            raise ValueError('Bad label')
        groups[r['account']].append(r)
    def saved(batch):
        return sum(r['minutes_before']-r['minutes_after'] for r in batch)
    def rate(batch):
        return mean(r['correct'] for r in batch)
    p95=sorted(r['latency_ms'] for r in rows)[ceil(.95*len(rows))-1]
    wins=sum(r['correct'] for r in rows)
    by_account={k:saved(v) for k,v in groups.items()}
    alerts=[]
    if any(r['critical'] for r in rows):
        alerts.append('critical')
    if p95>3000:
        alerts.append('latency')
    if min(by_account.values())<0:
        alerts.append('rework')
    if rate(rows)<.90:
        alerts.append('quality')
    return dict(requests=len(rows),correct=wins,macro=mean(rate(g) for g in groups.values()),
                per_account=by_account,saved=saved(rows),p95_ms=p95,
                cost_per_success=sum(r['credits'] for r in rows)/wins if wins else None,
                alerts=alerts,decision='HOLD' if alerts else 'REVIEW_FOR_PILOT')


if __name__=='__main__':
    print(score(load()))
