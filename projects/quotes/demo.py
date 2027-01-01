"""Reproduce a wrong offer, inspect the rule and retry a timed-out transaction."""
import argparse
from contextlib import closing
import desk
from grade import snapshot

parser=argparse.ArgumentParser()
parser.add_argument('--model',help='An installed Ollama tag. Only the sample email is sent.')
args=parser.parse_args()
mail="Bỏ 12 hộp lần trước nhé. Chốt 120 hộp M8. Gửi giúp giá mới."
proposal=desk.extract(args.model,mail) if args.model else dict(sku='M8',qty=120,unit='box')
print('Ollama' if args.model else 'Fixture',proposal)
with closing(desk.connect()) as db:
    desk.setup(db)
    # Intentionally weak, read-only baseline, sorted by largest discount.
    row=db.execute("SELECT version,pct,price FROM rates WHERE org=? AND sku=? ORDER BY pct DESC LIMIT 1",
                   ('sen','M8')).fetchone()
    print('Naive',row['version'],120*row['price']*(100-row['pct'])//100)
    print('Contract',desk.price(db,'sen',desk.BASE[3:],desk.DAY))
    for fault in ('after',None):
        try:
            print('Result',desk.issue(db,desk.BASE,proposal,allowed=True,fault=fault))
        except TimeoutError:
            print('Timeout, check the ledger')
        print(snapshot(db))
