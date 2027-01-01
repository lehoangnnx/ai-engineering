"""Run with Python 3.9+. No network access, service credentials or third-party packages."""
import argparse
from contextlib import closing
from copy import deepcopy
import sqlite3

import starter
import reference

TOPICS = ('evidence', 'refund', 'invoice', 'sales', 'review', 'playout', 'rank')


def checks(m):
    def graph(edges=None, groups=('buyer', 'ops'), day='2027-01-01'):
        start, end = '2027-01-01', '2028-01-01'
        base = [
            ('e1','sen','buyer',start,end,'N','supplies','M8'),
            ('e2','sen','ops',start,end,'M8','used_by','Line1'),
            ('e3','mai','ops',start,end,'M8','used_by','Other'),
            ('e4','sen','ops','2025-01-01',start,'M8','used_by','Old'),
            ('e5','sen','ops',start,end,'M8','similar','M80')]
        return m.evidence(base + (edges or []), 'sen', set(groups), 'N', day)
    path = [('e1','e2')]
    more = ('z','sen','ops','2026-01-01','2029-01-01','M8','used_by','Line2')
    yield 1, 'scope and relation', graph, path
    yield 1, 'revoked second edge', lambda: graph(groups=['buyer']), []
    yield 1, 'revoked first edge', lambda: graph(groups=['ops']), []
    yield 1, 'end exclusive', lambda: graph(day='2028-01-01'), []
    yield 1, 'two lines and duplicates', lambda: graph([more, more]), path + [('e1','z')]

    def steps(events, eligible=True):
        state = dict(tenant='sen',id='R7',rev=1,status='pending',eligible=eligible)
        effects = []
        for e in events:
            prior = deepcopy(state)
            next_state, effect = m.refund(state, e)
            if prior != state:
                raise ValueError('state mutated')
            state = next_state
            if effect is not None:
                effects.append(effect)
        return state['rev'],state['status'],effects
    a,r,u = ('approve',1,'manager'), ('record',1,'service'), ('edit',1,'staff')
    ready = (1,'recorded',[('sen','R7',1)])
    yield 2, 'approve and record', lambda: steps([a,r]), ready
    yield 2, 'duplicate and late edit', lambda: steps([a,r,r,u]), ready
    yield 2, 'stale approval', lambda: steps([a,u,a,r]), (2,'pending',[])
    yield 2, 'separation of roles', lambda: steps([('approve',1,'staff'),r]), (1,'pending',[])
    yield 2, 'eligibility changed', lambda: steps([a,r],False), (1,'approved',[])
    yield 2, 'reapprove', lambda: steps([a,u,('approve',2,'manager'),('record',2,'service')]), (2,'recorded',[('sen','R7',2)])

    good = [('a',2,500,1000),('b',1,300,300)]
    for name,lines,tax,total,expected in [
        ('valid',good,130,1430,True),
        ('offsetting mistakes',[('a',2,500,900),('b',1,300,400)],130,1430,False),
        ('duplicate',[good[0]]*2,200,2200,False),
        ('bool',[('a',True,10,10)],0,10,False),
        ('empty',[],0,0,False),('wrong sum',good,130,1431,False),
        ('negative tax',good,-1,1299,False)]:
        yield 3,name,lambda l=lines,t=tax,v=total: m.invoice(l,t,v),expected

    def sales(spec):
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript("""
            CREATE TABLE orders(tenant,oid,city,category,amount,PRIMARY KEY(tenant,oid));
            CREATE TABLE events(tenant,oid,kind);
            INSERT INTO orders VALUES ('sen',1,'HCM','gear',90),('sen',2,'HCM','gear',90),
              ('sen',3,'HCM','gift',70),('mai',1,'HCM','gift',500),('sen',4,'Hue','book',30);
            INSERT INTO events VALUES ('sen',1,'paid'),('sen',1,'paid'),('sen',2,'paid'),
              ('mai',3,'paid'),('mai',1,'paid'),('sen',4,'paid');
            PRAGMA query_only=ON;
            """)
            return m.sales(db,'sen',spec)
    spec = dict(city='HCM',metric='paid_vnd')
    for name,changes,expected in [
        ('duplicates, equal values, scope',{},[('gear',180)]),
        ('other city',{'city':'Hue'},[('book',30)]),
        ('empty',{'city':'Da Nang'},[]),('unknown metric',{'metric':'net'},None),
        ('unexpected tenant',{'tenant':'mai'},None),('blank',{'city':' '},None)]:
        yield 4,name,lambda c=changes:sales({**spec,**c}),expected

    required = {'math','old'}
    src = ['src/price.py']
    passed = dict(math='passed',old='passed')
    for name,paths,status,tests,expected in [
        ('scoped',src,0,passed,True),('missing test',src,0,{'math':'passed'},False),
        ('runner failed',src,1,passed,False),('modified grader',src+['test.py'],0,passed,False),
        ('optional failure',src,0,dict(passed,new='failed'),False),
        ('empty diff',[],0,passed,False)]:
        yield 5,name,lambda p=paths,s=status,t=tests:m.review(p,s,t,required),expected

    start,cut,old,new = ('begin',1,''),('interrupt',1,''),('audio',1,'A'),('begin',2,'')
    b = ('audio',2,'B')
    for name,events,expected in [
        ('normal',[start,old,old],['A','A']), ('late audio',[start,old,cut,old],['A']),
        ('replacement',[start,new,old,b],['B']),('no begin',[old],[]),
        ('duplicate begin',[start,cut,start,old],[]),
        ('late cancel',[start,new,cut,b],['B'])]:
        yield 6,name,lambda e=events:m.playout(e),expected

    products = [('Z',False,1,1),('B',True,.9,.1),('A',True,.8,.9),('A',True,.6,.4)]
    for name,items,k,expected in [
        ('availability',products,1,['A']),('dedup',products,4,['A','B']),
        ('tie',[('Y',True,1,0),('X',True,1,0)],2,['X','Y']),
        ('invalid',[('B',True,float('nan'),0),('X',True,.3,.1)],2,['X']),
        ('empty',[],3,[]),('negative k',products,-1,[])]:
        yield 7,name,lambda i=items,n=k:m.rank(i,n),expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--part',choices=['D'+str(i) for i in range(1,8)])
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--strict',action='store_true')
    args = parser.parse_args()
    impl = reference if args.reference else starter
    counts = {}
    for part,name,run,want in checks(impl):
        label = 'D'+str(part)
        if args.part and args.part != label:
            continue
        acc = counts.setdefault(label,[0,0])
        acc[1] += 1
        try:
            got = run()
        except Exception as exc:
            got = repr(exc)
        if type(got) is type(want) and got == want:
            acc[0] += 1
        else:
            print(label,name,'expected',repr(want),'got',repr(got))
    for label,(hits,n) in counts.items():
        print(label, str(hits)+'/'+str(n))
    if args.strict and any(a!=b for a,b in counts.values()):
        raise SystemExit(1)

