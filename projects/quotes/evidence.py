"""Retrieval experiment, independently from amount computation. Synthetic data only."""
import re
from contextlib import closing
import desk

# Source key is assigned by the ingestion service, not inferred from chunk text.
DOCS = {
    'S1': ('sen','Giảm giá M8 đơn hàng số lượng lớn từ 100 hộp được ưu đãi 15%.'),
    'S2': ('sen','M8 đóng hộp áp dụng mức cơ bản 4% từ một hộp.'),
    'S3': ('sen','Bảng sỉ M8 quy định giảm 10% khi mua ít nhất một trăm hộp.'),
    'M2': ('mai','Giảm giá M8 đơn hàng từ 100 hộp tại Mai là 20%.'),
}
# (organization, quantity, date, question about the applicable rate, expected reference)
CASES = [
    ('sen',120,desk.DAY,'Giảm giá M8 đơn hàng số lượng lớn từ 100 hộp','S3'),
    ('sen',120,desk.DAY,'Cho xin điều kiện bán buôn','S3'),
    ('sen',99,desk.DAY,'Suýt đủ 100 hộp, lấy ưu đãi M8 chứ?','S2'),
    ('sen',1,desk.DAY,'Mức cơ bản M8','S2'),
    ('sen',120,'2026-12-31','Bảng sỉ M8','S1'),
    ('mai',120,desk.DAY,'Đơn hàng M8','M2'),
    ('mai',1,desk.DAY,'Đơn hàng M8',None),
    ('sen',120,'2028-01-01','Mức cơ bản M8',None),
]


def tokens(text):
    return set(re.findall(r'\w+',text.casefold()))


def find(db, org, qty, date, query, method, docs):
    visible={key:txt for key,(scope,txt) in docs.items() if scope==org}
    if method=='join':
        bid=desk.price(db,org,('M8',qty,'box'),date)
        return bid[0] if bid and bid[0] in visible else None
    if method=='filter':
        valid={r[0] for r in db.execute("""
            SELECT version FROM rates WHERE org=? AND sku='M8' AND unit='box'
              AND minimum<=? AND start<=? AND ?<end""",(org,qty,date,date))}
        visible={k:v for k,v in visible.items() if k in valid}
    scores={key:len(tokens(query)&tokens(txt)) for key,txt in visible.items()}
    best=max(scores,key=scores.get,default=None)
    return best if best and scores[best] else None


def experiment(docs=DOCS):
    with closing(desk.connect()) as db:
        desk.setup(db)
        results={}
        for method in ('words','filter','join'):
            results[method]=[find(db,*case[:-1],method,docs) for case in CASES]
        return results


if __name__=='__main__':
    expected=[c[-1] for c in CASES]
    for mode,answers in experiment().items():
        hits=sum(x==y and y is not None for x,y in zip(answers,expected))
        refused=sum(x is y is None for x,y in zip(answers,expected))
        print(mode, answers, 'source',hits,'/ 6','abstain',refused,'/ 2')
    newer={**DOCS,'S3':('sen','Điều khoản mới được lập chỉ mục.')}
    print('Version match alone cannot detect missing facts:', experiment(newer)['join'][0])
