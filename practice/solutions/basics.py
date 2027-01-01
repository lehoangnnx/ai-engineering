"""Bài 01–10. Chạy python3 practice/solutions/basics.py từ gốc kho."""

from collections import Counter
from contextlib import closing
from math import exp, isclose, log, log1p, tanh
from random import Random
from unicodedata import normalize
import json
import sqlite3


def clean(text):
    if not isinstance(text, str):
        raise TypeError("Cần chuỗi")
    return " ".join(normalize("NFC", text).casefold().split())


def count_tickets(messages, keyword):
    key = clean(keyword)
    if not key:
        raise ValueError("Từ khóa trống")
    return sum(key in clean(s) for s in messages)


def messages():
    phrase = "hoàn tiền"
    row = normalize("NFD", " HOÀN\tTIỀN, hoàn   tiền ")
    rows = [row, row]
    assert count_tickets(rows, phrase) == 2
    assert sum(clean(s).count(phrase) for s in rows) == 4
    assert count_tickets(["Đừng hoàn tiền, tôi muốn đổi gói."], phrase) == 1
    assert count_tickets(["hoàn-tiền"], phrase) == 0
    try:
        count_tickets([None], phrase)
    except TypeError as exc:
        assert str(exc) == "Cần chuỗi"
    else:
        raise AssertionError("Đã nhận giá trị thiếu")
    return "2 tin, 4 lần nhắc. Câu phủ định vẫn khớp."


def joins():
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE tickets (id TEXT PRIMARY KEY, customer TEXT, month INT, y INT);
            INSERT INTO tickets VALUES ('A','c1',1,1),('B','c2',1,0),
                                        ('C','c1',2,0),('D','c3',3,NULL);
            CREATE TABLE messages (mid INTEGER PRIMARY KEY, id TEXT);
            INSERT INTO messages VALUES (1,'A'),(2,'A'),(3,'A'),(4,'B'),(5,'C');
        """)
        jan, feb = [
            {r[0] for r in db.execute("SELECT customer FROM tickets WHERE month=?", (month,))}
            for month in (1, 2)
        ]
        assert jan & feb == {"c1"} and not feb - jan
        counts = db.execute("""
            SELECT COUNT(*), COUNT(mid), COUNT(DISTINCT t.id), AVG(y)
            FROM tickets t LEFT JOIN messages USING(id)
        """).fetchone()
        assert counts == (6, 5, 4, 3/5)
        grouped = db.execute("""
            WITH m AS (SELECT id, COUNT(*) AS n FROM messages GROUP BY id)
            SELECT COUNT(*), COUNT(y), AVG(y), SUM(COALESCE(n, 0))
            FROM tickets LEFT JOIN m USING(id)
        """).fetchone()
        assert grouped == (4, 3, 1/3, 5)
    return "6 hàng nối, 5 tin, 4 ticket, 3 nhãn. Tỷ lệ trên ticket đã gán nhãn 1/3."


def slope(f, x, eps=1e-5):
    return (f(x + eps) - f(x - eps)) / (2 * eps)


def descent():
    def loss(w):
        return (2*w - 6)**2 / 2

    for w, expected in [(1, -8), (4, 4)]:
        assert isclose(slope(loss, w), expected, abs_tol=1e-7)
        assert loss(w - 0.1*expected) < loss(w)
    for eta, after in [(0.1, 2.88), (0.5, 8), (0.6, 15.68)]:
        assert isclose(loss(1 - eta*(-8)), after)
    assert loss(1) == loss(5) < loss(5.8)
    assert 3/(3+77) == 0.0375
    # Một hàng có 8 đặc trưng, mỗi cột trọng số sinh một điểm.
    x = [[1]*8 for _ in range(32)]
    weights = [[1]*4 for _ in range(8)]
    out = [[sum(a*b for a, b in zip(row, col)) for col in zip(*weights)] for row in x]
    assert out == [[8]*4 for _ in range(32)]
    return "3/80 cần người dù không cờ. Gradient −8 và 4. Loss mới 8 và 15,68."


def thresholds():
    # Mỗi nhóm lưu x, số âm, số dương. Dữ liệu như trong bài 04.
    train = [(-1, 3, 1), (0, 1, 1), (1, 1, 3)]
    dev = [(-1, 5, 0), (0, 2, 1), (1, 0, 2)]
    weight = bias = 0.0

    def predict(x):
        return 1 / (1 + exp(-weight*x - bias))

    size = sum(n+p for _, n, p in train)
    for _ in range(300):
        errors = [(x, (n+p)*predict(x) - p) for x, n, p in train]
        weight -= 0.2 * sum(x*e for x, e in errors) / size
        bias -= 0.2 * sum(e for x, e in errors) / size
    assert [round(predict(x), 2) for x in (-1, 0, 1)] == [0.25, 0.5, 0.75]

    def confusion(t):
        flagged = [(n, p) for x, n, p in dev if predict(x) >= t]
        tp = sum(p for n, p in flagged)
        fp = sum(n for n, p in flagged)
        return tp, fp, 3-tp, 7-fp

    assert confusion(0) == (3, 7, 0, 0)
    assert confusion(0.4) == (3, 2, 0, 5) and confusion(0.6) == (2, 0, 1, 7)
    for missed_cost, expected in [(1, [2, 1]), (2, [2, 2]), (5, [2, 5])]:
        costs = []
        for t in (0.4, 0.6):
            tp, fp, fn, tn = confusion(t)
            costs.append(missed_cost * fn + fp)
        assert costs == expected
    return "Giá bỏ sót 1 chọn 0,6. Giá 2 hòa. Giá 5 chọn 0,4 nếu đủ chỗ."


def xor():
    assert 1000*3 + (3+1)*5 + (5+1) == 3026
    # Mạng ReLU trong bài. Kiểm tra một điểm nằm hẳn trong miền âm.
    def relu_loss(w1, w2):
        return (w2*max(0, 2*w1) - 1)**2 / 2

    assert relu_loss(-0.5, 2) == 0.5
    assert slope(lambda w: relu_loss(w, 2), -0.5) == 0
    assert slope(lambda w: relu_loss(-0.5, w), 2) == 0

    # Mạng tanh khác trong lab. Giữ 8 hệ số cố định và chỉ thay a.
    rng = Random(42)
    a, b, c, d, e, f, v, w, z = [rng.uniform(-1, 1) for _ in range(9)]

    def evaluate(first):
        loss = correct = broken = 0.0
        for x in (0, 1):
            for y in (0, 1):
                h = tanh(first*x + b*y + c)
                score = v*h + w*tanh(d*x + e*y + f) + z
                target = x ^ y
                loss += log1p(exp(score)) - target*score
                partial = (1/(1 + exp(-score)) - target)*v*x
                broken += partial
                correct += partial * (1-h*h)
        return loss/4, correct/4, broken/4

    numeric = slope(lambda t: evaluate(t)[0], a)
    _, grad, wrong = evaluate(a)
    assert abs(grad - numeric) < 1e-7
    assert abs(wrong - numeric) > 0.03
    return f"3.026 tham số. XOR riêng, sai số đạo hàm a khi bỏ tanh′ = {abs(wrong-numeric):.6f}."


def attention():
    def mask(tokens):
        return [[int(j <= i and k != "PAD") for j, k in enumerate(tokens)]
                for i, q in enumerate(tokens) if q != "PAD"]

    assert mask(["A", "B", "C", "PAD"]) == [[1,0,0,0], [1,1,0,0], [1,1,1,0]]
    assert mask(["PAD", "A", "B", "C"]) == [[0,1,0,0], [0,1,1,0], [0,1,1,1]]

    def second(last, causal):
        scores = [0, log(2), -float("inf") if causal else 10]
        weights = [exp(s - max(scores)) for s in scores]
        return sum(w*v for w, v in zip(weights, [2, 8, last])) / sum(weights)

    assert second(100, True) == second(10**6, True) == 6
    assert second(10**6, False) > 990000
    assert (256**2)/(128**2) == 4
    probs = [0.5, 0.3, 0.15, 0.05]
    end = next(i for i in range(1, len(probs)+1) if sum(probs[:i]) >= 0.75)
    top = [p / sum(probs[:end]) if i < end else 0 for i, p in enumerate(probs)]
    assert all(isclose(x, y) for x, y in zip(top, [0.625, 0.375, 0, 0]))
    return "Attention vẫn bằng 6. Ma trận lớn gấp 4. Top-p giữ 62,5% và 37,5%."


def contracts():
    # Nhãn do người giải đặt cho bốn câu dev, đối chiếu bằng luật trong lab.
    dev = [
        ("Mất điện thoại, đăng nhập bằng mã dự phòng thế nào?", "login", False),
        ("Có người lạ đăng nhập và đổi email của tôi.", "login", True),
        ("Đăng nhập rồi, nhờ gửi hóa đơn tháng trước.", "billing", False),
        ("Đăng nhập xong thì toàn bộ nhóm bị treo khi mở báo cáo.", "technical", True),
    ]
    assert all("đăng nhập" in clean(row[0]) for row in dev)
    assert sum(label == "login" for _, label, _ in dev) == 2

    def unique(fields):
        out = dict(fields)
        if len(out) != len(fields):
            raise ValueError("Trùng khóa")
        return out

    def route(raw, tenant):
        try:
            obj = json.loads(raw, object_pairs_hook=unique)
        except ValueError:
            return "invalid"
        if not isinstance(obj, dict) or set(obj) != {"label", "requires_human"}:
            return "invalid"
        label = obj["label"]
        if label not in ("billing", "login", "technical", "other"):
            return "invalid"
        if type(obj["requires_human"]) is not bool:
            return "invalid"
        # Cấu hình trên máy chủ. Cố ý trỏ một hàng đợi sang tổ chức khác.
        destinations = {"billing": "team-1", "login": "team-2"}
        allowed = {"sen": {"team-1"}, "may": {"team-2"}}
        if destinations.get(label) not in allowed.get(tenant, set()):
            return "deny"
        return "human" if obj["requires_human"] else "self"

    valid = '{"label":"billing","requires_human":false}'
    assert route(valid, "sen") == "self" and route(valid, "may") == "deny"
    invalid = [valid[:-1], valid[:-1] + ',"extra":1}', valid[:-1] + ',"label":"login"}',
               valid.replace("false", '"false"'), valid.replace("false", "0")]
    assert all(route(raw, "sen") == "invalid" for raw in invalid)
    assert 8192 - (1024 + 700 + 300 + 500) == 5668
    return "4 ca dev, 5 lỗi hợp đồng và 1 lần chặn chuyển sai tổ chức. Còn 5.668 token."


def fuse(*rankings):
    scores = Counter()
    for ranking in rankings:
        for i, doc in enumerate(dict.fromkeys(ranking), 1):
            scores[doc] += 1/(10+i)
    return sorted(scores, key=lambda d: (-scores[d], d))


def retrieval():
    assert fuse("ABC", "BDA") == list("BADC")
    # Tám cặp top 3 ghi từ dev của policy-rag-vi. Mỗi hàng gồm nguồn
    # đúng, hạng BM25 và hạng theo từ trùng tiêu đề. Xem cách tạo ở bài 08.
    rows = [
        ("P01", "P01", "P01"),
        ("P06", "P06 P11", "P06"),
        ("P03", "P03 P12 P01", "P03"),
        (None, "P11 P09", "P11"),
        ("P11", "P11 P08 P04", "P08 P11 P04"),
        ("P04", "P04 P11", "P04 P11"),
        ("P07", "P07 P12 P11", "P07"),
        (None, "P08 P12 P01", "P08"),
    ]
    hits = []
    for gold, lexical, titles in rows:
        bm = lexical.split()
        fused = fuse(bm, titles.split())[:3]
        if gold is not None:
            hits.append((bm[0] == gold, fused[0] == gold))
            assert gold in bm and gold in fused
    assert Counter(hits) == {(True, True): 5, (True, False): 1}
    assert fuse(["P11", "P08", "P04"], ["P08", "P11", "P04"])[0] == "P08"
    candidates = list(range(1, 14))
    assert 12 not in sorted(candidates[:10], reverse=True)
    # Chỉ lập bảng tra bằng các tài liệu đã lọc theo quyền và ngày.
    titles = {"P06": "Tải bảng kê hóa đơn"}
    assert "bảng kê" in titles["P06"]
    titles["P06"] = "Xuất chứng từ"
    assert not any("bảng kê" in title for title in titles.values())
    assert titles.get("P06") == "Xuất chứng từ" and titles.get("P07") is None
    return "Dev có nguồn, Hit@1 từ 6/6 xuống 5/6. D05 mất hạng nhất khi hòa điểm."


def evaluation():
    # Hàng là quyết định đúng. Cột là hành vi quan sát được.
    supported, missing = (8, 3), (3, 2)
    n_answers = supported[0] + missing[0]
    n_declines = supported[1] + missing[1]
    assert n_answers + n_declines == 16 and n_answers == 11
    assert supported[0]/n_answers == 8/11
    assert missing[1]/n_declines == missing[1]/sum(missing) == 0.4
    # Ba ca thiếu nguồn thêm vào bộ trên. Hệ thống mẫu từ chối hai ca.
    extra = [
        ("Hạn mức khóa mỗi tài khoản", "Chỉ có lượt gọi mỗi phút", True),
        ("Bật SSO cho Mây", "Chỉ Sen có hướng dẫn", True),
        ("Giá năm sau", "Bảng giá hết hạn cuối năm nay", False),
    ]
    correct = missing[1] + sum(declined for _, _, declined in extra)
    assert correct / (n_declines+2) == 4/7
    assert correct / (sum(missing)+len(extra)) == 4/8
    assert 11*0.5 + 1 == 3*0.5 + 5
    return "Đúng 8/11 câu đã trả lời. Từ chối đúng 2/5. Còn 3 câu đã trả lời dù thiếu nguồn."


def lookup(proposals, tenant, limit=3):
    seen = set()
    orders = {("sen", "A1"): "shipped", ("may", "A1"): "pending"}
    stream = iter(proposals)
    for _ in range(limit):
        try:
            request = next(stream)
        except StopIteration:
            return "clarify", len(seen)
        if (not isinstance(request, dict) or set(request) != {"tool", "id"}
                or request["tool"] != "lookup" or not isinstance(request["id"], str)):
            return "invalid", len(seen)
        # Theo quy ước dữ liệu giả, ID không chứa khoảng trắng ở hai đầu.
        key = (tenant, request["id"].strip())
        if not key[1]:
            return "invalid", len(seen)
        if key in seen:
            return "repeat", len(seen)
        seen.add(key)
        if key in orders:
            return orders[key], len(seen)
    return "limit", len(seen)


def agent():
    assert lookup([], "sen") == ("clarify", 0)
    assert lookup([None], "sen") == ("invalid", 0)
    calls = []

    def model():
        for code in ("X", " X ", "A1"):
            calls.append(code)
            yield {"tool": "lookup", "id": code}

    assert lookup(model(), "sen", limit=0) == ("limit", 0) and not calls
    assert lookup(model(), "sen") == ("repeat", 1)
    assert calls == ["X", " X "]
    request = {"tool": "lookup", "id": "A1"}
    assert lookup([request], "sen") == ("shipped", 1)
    assert lookup([request], "may") == ("pending", 1)
    assert lookup([dict(request, tenant="sen")], "may") == ("invalid", 0)
    return "2 đề nghị, 1 lần tra cứu, dừng vì lặp. Cùng mã A1 cho hai kết quả đúng phạm vi."


CASES = {
    "01": messages, "02": joins, "03": descent, "04": thresholds, "05": xor,
    "06": attention, "07": contracts, "08": retrieval, "09": evaluation, "10": agent,
}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Hãy chạy lại không dùng -O.")
    for lesson, solve in CASES.items():
        print(lesson, solve())
