"""A SQL answer can be executable, plausible and wrong. All fixtures are synthetic."""
import sqlite3
from contextlib import closing

# Task: edit only CANDIDATE on your own branch. Never execute model SQL on real data.
CANDIDATE = """
SELECT COUNT(*), SUM(q.total)
FROM offers AS q JOIN events AS e ON e.request = q.request
WHERE q.org = ? AND e.status = 'accepted'
"""

REFERENCE = """
SELECT COUNT(*), COALESCE(SUM(q.total), 0)
FROM offers AS q
WHERE q.org = ? AND EXISTS (
  SELECT 1 FROM events AS e
  WHERE e.org = q.org AND e.request = q.request AND e.status = 'accepted'
)
"""


def check(query):
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript("""
          CREATE TABLE offers(org TEXT,request TEXT,total INTEGER,PRIMARY KEY(org,request));
          CREATE TABLE events(org TEXT,request TEXT,status TEXT);
          INSERT INTO offers VALUES ('sen','Q17',5400000), ('sen','Q18',900000);
          INSERT INTO events VALUES ('sen','Q17','accepted'),('sen','Q18','pending');
        """)
        for label,sql,org,expected in [
            ('one acceptance','SELECT 1','sen',(1,5400000)),
            ('redelivery',"INSERT INTO events VALUES('sen','Q17','accepted')",'sen',(1,5400000)),
            ('same key in another org',"INSERT INTO events VALUES('mai','Q18','accepted')",'sen',(1,5400000)),
            ('two equal offers',"""INSERT INTO offers VALUES('sen','Q19',5400000);
                                   INSERT INTO events VALUES('sen','Q19','accepted');""",'sen',(2,10800000)),
            ('no offers','SELECT 1','dao',(0,0))
        ]:
            db.executescript(sql)
            actual=db.execute(query,(org,)).fetchall()
            yield label,actual,expected


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--strict',action='store_true')
    args=parser.parse_args()
    hits=0
    for name,actual,expected in check(REFERENCE if args.reference else CANDIDATE):
        hits+=actual==[expected]
        print(name, 'actual',actual, 'expected',[expected])
    print(f'{hits}/5')
    if args.strict and hits!=5:
        raise SystemExit(1)

