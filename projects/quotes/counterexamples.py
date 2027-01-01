"""Generate new contracts and compute expected money without the SQL implementation."""
from argparse import ArgumentParser
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP
from random import Random
import desk
import starter


def exercise(implementation,seed):
    rng=Random(seed)
    failures=[]
    for i in range(32):
        with closing(desk.connect()) as db:
            desk.setup(db)
            org,sku,unit='lab'+str(i),'X'+str(rng.randrange(200,900)),rng.choice(['piece','box'])
            minimum,price,pct=rng.randint(2,200),rng.randint(1,50000),rng.randint(1,99)
            # Revisit a known SKU under changed terms, not just unknown product names.
            if i % 4 == 0:
                sku,unit='Z4','piece'
            version='T'+str(i)
            row=(org,sku,unit,minimum,'2027-01-01','2027-02-01',version,price,pct)
            other=('another',*row[1:6],'other',10,99)
            entries=[row,other]
            rng.shuffle(entries)
            db.executemany('INSERT INTO rates VALUES(?,?,?,?,?,?,?,?,?)',entries)
            for qty,day,eligible in [(minimum-1,desk.DAY,False),(minimum,desk.DAY,True),
                                      (minimum+1,'2027-01-31',True),(minimum+1,'2027-02-01',False)]:
                total=(Decimal(qty*price)*(100-pct)/100).quantize(Decimal('1'),rounding=ROUND_HALF_UP)
                expected=(version,int(total)) if eligible else None
                actual=implementation.price(db,org,(sku,qty,unit),day)
                if expected!=actual:
                    failures.append((row,qty,day,expected,actual))
    return failures


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--seed',type=int,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    failures=exercise(desk if args.reference else starter,args.seed)
    print('seed',args.seed,'failed',len(failures),'of 128')
    if failures:
        print('first failure: rate, qty, day, expected, actual',failures[0])
        raise SystemExit(1)

