"""Bài 11–20. Tự kiểm trên dữ liệu giả lập, không kết nối mạng."""

from collections import deque
from contextlib import closing
from copy import deepcopy
from datetime import date
from fractions import Fraction
import json
from math import exp, isclose, log, log1p
from random import Random
import re
import sqlite3
from typing import NamedTuple
from unicodedata import normalize
from unittest.mock import Mock


def read_tools(tenant, db):
    """Ứng dụng truyền phạm vi đã xác thực khi tạo bộ công cụ."""
    def lookup_order(arguments):
        if type(arguments) is not dict or set(arguments) != {"order_id"}:
            return {"status": "invalid_input"}
        order = arguments["order_id"]
        if type(order) is not str or not re.fullmatch(r"ORD-[0-9]{1,10}", order):
            return {"status": "invalid_input"}
        row = db.get((tenant, order))
        if row is None:
            return {"status": "not_found"}
        return {"status": "ok", "state": row["state"]}

    return {"lookup_order": lookup_order}


def register_order_tool(server, tenant, db):
    """Gắn vào một server chỉ phục vụ phạm vi đã xác thực này."""
    read = read_tools(tenant, db)["lookup_order"]

    @server.tool()
    def lookup_order(order_id: str) -> dict[str, str]:
        """Tra trạng thái một đơn trong phạm vi hiện hành."""
        return read({"order_id": order_id})


def tools():
    db = {("sen", "ORD-7"): {"state": "sent", "note": "nội bộ"},
          ("may", "ORD-7"): {"state": "paid"},
          ("may", "ORD-8"): {"state": "new"}}
    session = {"tenant": "sen", "role": "reader"}
    before = deepcopy((session, db))
    public = read_tools(session["tenant"], db)
    assert list(public) == ["lookup_order"]
    read = public["lookup_order"]
    assert read({"order_id": "ORD-7"}) == {"status": "ok", "state": "sent"}
    assert read({"order_id": "ORD-8", "tenant": "may"}) == {"status": "invalid_input"}
    assert read({"order_id": "ORD-8"}) == read({"order_id": "ORD-9"}) == {"status": "not_found"}
    assert read_tools("may", db)["lookup_order"]({"order_id": "ORD-7"})["state"] == "paid"
    # Thay decorator của SDK bằng mock để kiểm tra hàm đã đăng ký.
    server = Mock()
    register_order_tool(server, session["tenant"], db)
    server.tool.assert_called_once_with()
    decorator = server.tool.return_value
    decorator.assert_called_once()
    registered, = decorator.call_args.args
    assert registered.__name__ == "lookup_order"
    assert registered("ORD-7") == {"status": "ok", "state": "sent"}
    assert registered("ORD-8") == {"status": "not_found"}
    try:
        registered(order_id="ORD-7", tenant="may")
    except TypeError:
        pass
    else:
        raise AssertionError("Hàm công bố không được nhận tenant")
    assert (session, db) == before
    return "1 tool đọc, mã trùng giữa hai tổ chức vẫn trả đúng trạng thái"


def timeout_trial(fault):
    """Mỗi ca dùng cơ sở dữ liệu riêng, các lượt thử lại giữ nguyên ý định."""
    request = ("sen", "K", 80_000)
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE ledger(org TEXT, k TEXT, vnd INTEGER, PRIMARY KEY(org,k))")

        def record(payload, fail=None):
            with db:
                db.execute("INSERT INTO ledger VALUES (?,?,?) ON CONFLICT(org,k) DO NOTHING",
                           payload)
                stored, = db.execute("SELECT vnd FROM ledger WHERE org=? AND k=?",
                                     payload[:2]).fetchone()
                if stored != payload[2]:
                    raise ValueError("Khóa cũ, số tiền mới")
                if fail == "before":
                    raise TimeoutError  # giao dịch sẽ rollback
            if fail == "after":
                raise TimeoutError  # giao dịch đã commit
            return stored

        def count():
            return db.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]

        try:
            record(request, fault)
        except TimeoutError:
            rows_at_timeout = count()  # chỉ bộ kiểm thử nhìn thấy
        else:
            raise AssertionError("Chưa tạo được lỗi")
        reply = record(request)
        assert reply == 80_000 and count() == 1
        try:
            record(("sen", "K", 90_000))
        except ValueError:
            assert count() == 1
        else:
            raise AssertionError("Đã nhận nhầm một ý định khác")
        return rows_at_timeout, count()


def services():
    before, after = timeout_trial("before"), timeout_trial("after")
    assert before == (0, 1) and after == (1, 1)
    assert 3 ** 3 == 27 and 900 - 350 - 250 == 300
    return "Số dòng lúc timeout → sau retry cùng khóa, trước commit 0 → 1, sau commit 1 → 1"


class Release(NamedTuple):
    app: str
    docs: str
    encoder: str
    index: str
    prompt: str
    model: str
    evaluation: str


def rollback():
    old = Release("c1", "d1", "e1", "i1", "p1", "m1", "test1")
    new = old._replace(app="c2", encoder="e2", index="i2", prompt="p2")
    # Mỗi nguồn có tenant, mã, phiên bản và ngày bắt đầu hiệu lực.
    day = date(2026, 8, 1)
    a = ("sen", "A", "d1", date(2026, 1, 1))
    b = ("sen", "B", "d1", date(2026, 7, 1))
    x = ("may", "X", "d1", date(2026, 2, 1))
    expected = {"gia_han": a, "huy_goi": b}
    indexes = {
        "i1": ("e1", "d1", {"gia_han": (a,), "huy_goi": ()}),
        "i2": ("e2", "d1", {"gia_han": (a,), "huy_goi": (b, x)}),
    }

    def replay(release, as_of=day):
        encoder, docs, results = indexes[release.index]
        if (release.encoder, release.docs) != (encoder, docs):
            raise ValueError("Encoder hoặc dữ liệu không khớp với chỉ mục")
        assert results.keys() == expected.keys()
        snapshot = {q: rows[:3] for q, rows in results.items()}
        hits = sum(expected[q] in rows for q, rows in snapshot.items())
        leaks = 0
        for rows in snapshot.values():
            for tenant, _, version, start in rows:
                if version != docs or start > as_of:
                    raise ValueError("Sai phiên bản hoặc chưa có hiệu lực")
                leaks += tenant != "sen"
        return hits, leaks, snapshot

    baseline = replay(old)
    active = new  # chỉ chạy thử trên dữ liệu giả
    assert baseline == (1, 0, {"gia_han": (a,), "huy_goi": ()})
    assert replay(active) == (2, 1, {"gia_han": (a,), "huy_goi": (b, x)})
    assert replay(new._replace(prompt=old.prompt)) == replay(active)
    incompatible = [(new._replace(encoder=old.encoder), day),
                    (old._replace(docs="missing"), day),
                    (new, date(2026, 6, 30))]
    for release, as_of in incompatible:
        try:
            replay(release, as_of)
        except ValueError:
            pass
        else:
            raise AssertionError("Đã chấp nhận phiên bản hoặc ngày sai")
    if replay(active)[1]:
        active = old
    assert active == old and replay(active) == baseline
    return "Hit@3 1/2 → 2/2 nhưng lộ 1 tài liệu. Khôi phục 1/2 và 0 vi phạm"


def observability():
    # (thời gian đến kết quả cuối, chi phí micro-USD, đạt chất lượng)
    def report(rows):
        times = sorted(ms for ms, _, _ in rows)
        cost = sum(paid for _, paid, _ in rows)
        passed = sum(ok for _, _, ok in rows)
        rank = (95 * len(times) + 99) // 100
        return (times[rank - 1] if times else None,
                Fraction(cost, passed) if passed else None)

    rows = [(100, 2500, True)] * 19 + [(2000, 2500, True)]
    failed = (3000, 2500, False)
    assert report(rows) == (100, 2500)
    assert report(rows + [failed]) == (2000, 2625)
    assert report([failed]) == (3000, None) and report([]) == (None, None)
    rates = [Fraction(bad, total) / Fraction(5, 1000) for bad, total in [(400, 5000), (1, 500)]]
    assert rates == [16, Fraction(2, 5)] and min(rates) <= Fraction(144, 10)
    assert 20 + max(90, 300) + 30 + 700 + 50 == 1100
    return "p95 100 → 2.000 ms, chi phí mỗi việc đạt 2.500 → 2.625 micro-USD"


def access():
    # Cùng người, cùng mã báo cáo và câu hỏi. Quyền nằm trong kho riêng.
    allowed = {("sen", "u", "D"), ("may", "u", "D")}
    cache = {("sen", "u", "Q"): ("Nội dung Sen", ("sen", "D"))}
    original = deepcopy(cache)

    def serve(org, user, question):
        entry = cache.get((org, user, question))
        if not entry:
            return None
        text, (source_org, source_id) = entry
        if org != source_org or (org, user, source_id) not in allowed:
            return None
        return text

    assert serve("sen", "u", "Q") == "Nội dung Sen"
    assert serve("may", "u", "Q") is None
    cache["may", "u", "Q"] = original["sen", "u", "Q"]  # lỗi ghép nguồn
    assert serve("may", "u", "Q") is None
    allowed.remove(("sen", "u", "D"))
    assert serve("sen", "u", "Q") is None
    assert cache["sen", "u", "Q"] == original["sen", "u", "Q"]
    return "Chặn đổi tổ chức, ghép sai nguồn và thu hồi quyền dù cache còn dữ liệu"


def finetuning():
    # Đầu ra được viết sẵn để kiểm tra bộ chấm, không dự đoán hiệu quả của SFT.
    prices = {"v1": 80_000, "v2": 90_000}

    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Trùng tên trường")
        return obj

    def grade(raw):
        try:
            obj = json.loads(raw, object_pairs_hook=unique)
        except ValueError:
            return False, None
        if type(obj) is not dict or set(obj) != {"vnd"} or type(obj["vnd"]) is not int:
            return False, None
        return True, obj["vnd"] == prices["v2"]

    assert grade(json.dumps({"vnd": prices["v1"]})) == (True, False)
    assert grade("90.000 đồng") == (False, None)
    assert grade(json.dumps({"vnd": prices["v2"]})) == (True, True)
    assert grade('{"vnd": true}') == (False, None)
    assert grade('{"vnd":80000,"vnd":90000}') == (False, None)

    # Một dòng dữ liệu SFT dạy cách trình bày giá từ nguồn đã cung cấp.
    question = f"Nguồn v2 ghi giá {prices['v2']} VND. Trả giá dưới dạng JSON."
    messages = [{"role": "user", "content": question},
                {"role": "assistant", "content": json.dumps({"vnd": prices["v2"]})}]
    line = json.dumps({"messages": messages}, ensure_ascii=False)
    assert grade(json.loads(line)["messages"][1]["content"]) == (True, True)
    # Mặt nạ giả lập sau khi áp dụng chat template.
    mask = [0, 0, 0, 1, 1]
    assert sum(mask) == 2 and sum(mask[:3]) == 0
    params = 8 * (4096 + 4096) * 2 * 32
    assert params == 4_194_304 and Fraction(46, 50) < Fraction(96, 100) <= Fraction(49, 50)
    return "JSON đúng vẫn có thể sai giá. LoRA thêm 4.194.304 tham số, recall 92% dưới 96%"


def inference():
    gib = 2 ** 30
    weights = 8_000_000_000 * 2
    reserved = 4 * gib
    per_token = 2 * 32 * 8 * 128 * 2
    per_session = (4096 + 2048) * per_token
    free = 24 * gib - reserved - weights
    ceiling = max(0, free // per_session)
    assert ceiling == 6 and per_session * 6 <= free < per_session * 7
    assert 4096 * per_token * 8 <= free < 8 * per_session
    assert (6 * per_session / gib, 8 * per_session / gib) == (4.5, 6)
    weight_gib = f"{weights / gib:.2f}".replace(".", ",")
    return f"Trọng số {weight_gib} GiB, KV cho 6 và 8 phiên là 4,5 và 6 GiB. Trần {ceiling} phiên"


def queues():
    # Hai tổ chức, mỗi tổ chức được dành hai chỗ. Các job cùng chi phí.
    waiting = {"sen": deque(), "may": deque()}
    turns = deque(waiting)

    def enqueue(org, job):
        if len(waiting[org]) >= 2:
            return False  # không dùng deque(maxlen=2) vì sẽ đẩy việc cũ ra
        waiting[org].append(job)
        return True

    def take():
        for _ in range(len(turns)):
            org = turns[0]
            turns.rotate(-1)
            if waiting[org]:
                return org, waiting[org].popleft()
        return None

    accepted = [enqueue("sen", i) for i in (1, 2, 3)]
    accepted += [enqueue("may", i) for i in (1, 2)]
    assert accepted == [True, True, False, True, True]
    assert [take() for _ in range(5)] == [
        ("sen", 1), ("may", 1), ("sen", 2), ("may", 2), None]
    capacity = min(64 // 2, 10)
    assert (12 - capacity) * 60 == 120
    return "Sen 1 → Mây 1 → Sen 2 → Mây 2. Giới hạn 10 lần/s, thiếu 120 lượt/phút"


def edit_distance(a, b):
    """Bảng đầy đủ để có thể dừng và xem từng ô với chuỗi ngắn."""
    table = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, table[-1][j] + 1, table[-1][j - 1] + (x != y)))
        table.append(row)
    return table[-1][-1]


def receipts():
    """12 biên nhận dạng văn bản. Vùng ghi theo dòng và cột, tính từ 0."""
    for i in range(12):
        layout = i // 4
        order = f"D{i+10:03}"
        lines = ["BIÊN NHẬN", "Tổng 80.000 đ"]
        lines.insert(layout, "Mã " + order)
        for cropped in (False, True):
            page = lines.copy()
            if cropped:
                page[layout] = page[layout][:-1]
            yield {"id": (i, cropped), "split": "test" if layout == 2 else "train",
                   "text": page, "region": (layout, 3, 7), "truth": order,
                   "readable": not cropped}


def multimodal():
    expected = "má"
    equivalent = "ma\u0301"
    wrong = "ma\u0300"

    def cer(hypothesis, nfc):
        text = normalize("NFC", hypothesis) if nfc else hypothesis
        return Fraction(edit_distance(expected, text), len(expected))

    assert [cer(equivalent, flag) for flag in (False, True)] == [1, 0]
    assert [cer(wrong, flag) for flag in (False, True)] == [1, Fraction(1, 2)]
    speech_pairs = [
        ("tôi cần đổi gói", "tôi cần đổi gối"),
        ("tôi cần xác nhận lại hai mã đơn D018 và D019 trước khi gửi yêu cầu",
         "tôi cần xác nhận lại hai mã đơn D088 và D099 trước khi gửi yêu cầu"),
    ]
    lengths = [len(a.split()) for a, _ in speech_pairs]
    edits = [edit_distance(a.split(), b.split()) for a, b in speech_pairs]
    assert lengths == [4, 16] and edits == [1, 2]
    assert Fraction(sum(edits), sum(lengths)) == Fraction(15, 100)
    pages = list(receipts())
    train, test = [[p for p in pages if p["split"] == split] for split in ("train", "test")]
    assert len(train) == 16 and len(test) == 8
    assert {p["truth"] for p in train}.isdisjoint(p["truth"] for p in test)

    evidence = []
    for page in test:
        row, start, end = page["region"]
        visible = page["text"][row][start:end]
        assert (visible == page["truth"]) == page["readable"]
        # Lỗi cài sẵn ở bản đủ chữ. Bản thiếu chữ giữ nguyên phần đọc được.
        i, cropped = page["id"]
        ocr = visible.replace("0", "O") if i == 9 and not cropped else visible
        speech = {10: "D099", 11: "D088"}.get(i, page["truth"])
        if i == 11 and not cropped:  # hai nguồn cùng sai
            ocr = "D088"
        accept = bool(re.fullmatch(r"D[0-9]{3}", ocr)) and ocr == speech
        evidence.append({"receipt": page["id"], "region": page["region"], "ocr": ocr,
                         "audio": f"voice-{i}", "seconds": (1, 2), "speech": speech,
                         "review": not accept, "exact": ocr == page["truth"]})
    transcripts = {}
    for item in evidence:
        segment = (item["audio"], item["seconds"])
        previous = transcripts.setdefault(segment, item["speech"])
        assert previous == item["speech"]
    assert len(transcripts) == 4
    automatic = [p for p in evidence if not p["review"]]
    assert sum(p["exact"] for p in evidence) == 2
    assert len(automatic) == 2 and sum(not p["exact"] for p in automatic) == 1
    return "CER má/mà dạng tách dấu 100% → 50%. Mã đúng 2/8, tự xử lý 2/8, sai 1/2 lượt tự xử lý"


def preference_pairs(seed=20):
    """20 câu hỏi tổng hợp. Giữ nhãn thiết kế và lý do riêng khỏi phiếu chấm."""
    rng = Random(seed)
    topics = ("đổi gói", "đổi tên", "cấp lại thẻ", "đổi địa chỉ", "nâng hạn mức",
              "khôi phục dữ liệu", "đổi số điện thoại", "hủy đơn", "gia hạn", "đổi lịch")
    for i, topic in enumerate(topics, 1):
        for covered in (True, False):
            source = "A" if i % 2 else "B"
            group = source if covered else ("B" if source == "A" else "A")
            question = f"Gói {group} xử lý yêu cầu {topic} trong bao lâu?"
            context = f"Gói {source} xử lý {topic} trong {i} ngày."
            answer = f"{i} ngày." if i % 2 else f"Theo quy định, thời hạn xử lý {topic} là {i} ngày."
            ask = (f"Bạn có quy định của gói {group} không?" if i % 2
                   else f"Cần xác minh thêm quy định gói {group}.")
            accept, reject = (answer, ask) if covered else (ask, answer)
            left = rng.choice([True, False])
            ballot = (question, context, accept, reject) if left else (question, context, reject, accept)
            reason = "Nguồn đủ" if covered else f"Thiếu chính sách gói {group}"
            yield ballot, ("L" if left else "R", reason)


def research():
    pairs = list(preference_pairs())
    assert len({ballot[0] for ballot, key in pairs}) == 20
    assert sum(reason == "Nguồn đủ" for _, (_, reason) in pairs) == 10
    assert {side for _, (side, _) in pairs} == {"L", "R"}
    longer = 0
    for (_, _, left, right), (winner, _) in pairs:
        picked, other = (left, right) if winner == "L" else (right, left)
        longer += len(picked) > len(other)
    assert longer == 10

    # Log xác suất của cả hai câu cùng giảm. Câu bị loại giảm nhiều hơn.
    def loss(chosen, rejected, ref=(-4, -5), beta=0.5):
        z = beta * ((chosen - rejected) - (ref[0] - ref[1]))
        return log1p(exp(-abs(z))) + max(0, -z)

    assert isclose(loss(-4, -5), log(2))
    assert loss(-5, -8) < loss(-4, -5) < loss(-8, -5)
    assert isclose(loss(-3000, -2, ref=(-3, -3)), 1499)
    trials, output_limit = 20 * 2, 128
    assert trials * output_limit == 5120
    return "20 cặp tự tạo, 10 đủ nguồn. Loss 0,6931 → 0,3133 dù log p(câu chọn) giảm"


CASES = {
    "11": tools, "12": services, "13": rollback, "14": observability, "15": access,
    "16": finetuning, "17": inference, "18": queues, "19": multimodal, "20": research,
}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Chạy không có -O để bật kiểm tra.")
    for lesson, solve in CASES.items():
        print(lesson, solve())
