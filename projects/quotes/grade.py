"""Executable acceptance tests for three seams of the quote desk."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

import desk
import starter

P = {'sku': 'M8', 'qty': 120, 'unit': 'box'}
B = desk.BASE


def cases(impl):
    for name, fields, expected in [
        ('exact', P, B[3:]), ('bool', dict(P, qty=True), None),
        ('decimal', dict(P, qty=120.0), None), ('zero', dict(P, qty=0), None),
        ('extra', dict(P, org='mai'), None), ('missing', {'qty':120}, None),
        ('blank', dict(P, sku='  '), None), ('unknown_unit', dict(P, unit='bag'), None),
        ('new_sku', {'sku':'Z4','qty':1,'unit':'piece'}, ('Z4',1,'piece'))
    ]:
        yield 'parse', name, lambda db, f=fields: impl.parse(f), expected
    for name, org, qty, day, expect in [
        ('min', 'sen', 1, desk.DAY, ('S2',48000)),
        ('below', 'sen', 99, desk.DAY, ('S2',4752000)),
        ('edge', 'sen', 100, '2027-01-01', ('S3',4500000)),
        ('past', 'sen', 120, '2026-12-31', ('S1',5100000)),
        ('other', 'mai', 120, desk.DAY, ('M2',4800000)),
        ('expired', 'sen', 120, '2028-01-01', None),
        ('none', 'dao', 120, desk.DAY, None)
    ]:
        yield 'price', name, lambda db,o=org,q=qty,d=day: impl.price(db,o,('M8',q,'box'),d), expect

    def varied(db, tie=False):
        values = ('dao','Z4','piece',7,'2025-01-01','2028-01-01','D8',101,50)
        db.execute('INSERT INTO rates VALUES(?,?,?,?,?,?,?,?,?)', values)
        if tie:
            db.execute('INSERT INTO rates VALUES(?,?,?,?,?,?,?,?,?)', (*values[:6],'D9',101,10))
        return impl.price(db,'dao',('Z4',7,'piece'),desk.DAY)
    yield 'price','round_once',varied,('D8',354)
    yield 'price','tie',lambda db: varied(db,True),None

    def scenario(db, change='', values=P, request=B, **kw):
        if change:
            db.execute(change)
        kw.setdefault("allowed",True)
        status=impl.issue(db, request, values, **kw)
        return status, snapshot(db)
    empty=([],[])
    full=([(*B,'S3',5400000)],[('sen','Q17','pending')])
    for name, options, result in [
        ('issued',{},('created',full)),
        ('forbidden',{'allowed':False},('denied',empty)),
        ('revoked',{'change':'UPDATE approvals SET active=0'},('review',empty)),
        ('new_price',{'change':"UPDATE rates SET price=55000 WHERE version='S3'"},('review',empty)),
        ('new_policy',{'change':"UPDATE rates SET version='S4' WHERE version='S3'"},('review',empty)),
        ('new_customer',{'request':('sen','Q17','C8',*B[3:])},('review',empty)),
        ('mismatch',{'values':dict(P,qty=12)},('clarify',empty)),
        ('no_policy',{'day':'2028-01-01'},('review',empty)),
        ('other_org',{'request':('mai',*B[1:])},('review',empty)),
    ]:
        yield 'issue',name,lambda db,opt=options:scenario(db,**opt),result

    def retry(db, fault):
        try:
            impl.issue(db,B,P,allowed=True,fault=fault)
        except TimeoutError:
            initial=snapshot(db)
        else:
            return 'expected timeout'
        return initial, scenario(db)
    yield 'issue','before_commit',lambda db:retry(db,'before'),(empty,('created',full))
    yield 'issue','after_commit',lambda db:retry(db,'after'),(full,('replay',full))

    def conflict(db):
        impl.issue(db,B,P,allowed=True)
        return scenario(db,request=(*B[:4],121,'box'),values=dict(P,qty=121))
    yield 'issue','conflict',conflict,('conflict',full)

    def parallel(_):
        with TemporaryDirectory() as tmp:
            file=Path(tmp)/'quotes.sqlite'
            with closing(desk.connect(file)) as db:
                desk.setup(db)
                barrier=Barrier(2)
                def send(n):
                    with closing(desk.connect(file)) as worker:
                        barrier.wait(timeout=5)
                        return impl.issue(worker,B,P,allowed=True)
                with ThreadPoolExecutor(max_workers=2) as pool:
                    return sorted(pool.map(send,range(2))),snapshot(db)
    yield 'issue','parallel',parallel,(['created','replay'],full)


def snapshot(db):
    return tuple([tuple(r) for r in db.execute('SELECT * FROM '+t+' ORDER BY org,request')]
                 for t in ('quotes','outbox'))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--strict',action='store_true')
    parser.add_argument('--part',choices=['parse','price','issue'])
    args=parser.parse_args()
    passed=total=0
    for part,name,test,expected in cases(desk if args.reference else starter):
        if args.part and args.part!=part:
            continue
        total+=1
        with closing(desk.connect()) as db:
            desk.setup(db)
            try:
                got=test(db)
            except Exception as exc:
                got=repr(exc)
        if got==expected:
            passed+=1
        else:
            print(part,name,'expected',repr(expected),'got',repr(got))
    print(f'{passed}/{total} checks passed')
    if args.strict and passed!=total:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
