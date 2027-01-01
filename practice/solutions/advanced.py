"""Các thí nghiệm M1–E2. Chạy từ thư mục gốc, chỉ cần thư viện chuẩn."""
from collections import defaultdict
from contextlib import closing
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
import json
from math import ceil
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]


def module(name, relative):
    spec = spec_from_file_location(name, ROOT / relative)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def choose(scope, request, minute, allowed, defaults, exception):
    if scope not in allowed:
        return "DENY"
    if exception is not None:
        rid, key, expires, value = exception
        if (rid, key) == (request, scope) and minute < expires:
            return value
    return defaults.get(scope, "ASK")


def m1():
    sen = ("sen", "u17", "report", "language")
    may = ("may", "u17", "report", "language")
    one = ("R2", sen, 90, "vi")
    defaults = {sen: "en"}
    tests = [
        (sen, "R2", 89, {sen}, "vi"), (sen, "R3", 89, {sen}, "en"),
        (may, "R2", 89, {may}, "ASK"), (sen, "R2", 90, {sen}, "en"),
        (sen, "R2", 89, set(), "DENY"),
    ]
    got = [choose(k, r, t, rights, defaults, one) for k, r, t, rights, _ in tests]
    assert got == [row[-1] for row in tests]
    assert defaults == {sen: "en"}
    return " / ".join(got)


def replay(events, policy):
    # None là yêu cầu xóa. Sau khi dọn nội dung, có giữ số phiên bản không?
    revision, value = 0, None
    for number, item in events:
        if policy == "arrival" or number > revision:
            revision, value = number, item
            if item is None and policy == "forget":
                revision = 0
    return value


def m2():
    changes = [(1, "vi"), (2, "en"), (3, None)]
    orders = list(permutations(changes))
    failed = [sum(replay(seq, p) is not None for seq in orders)
              for p in ("arrival", "forget", "fence")]
    assert failed == [4, 4, 0]
    # Đến trễ, trùng lặp, đổi ý. Mỗi chuỗi đã tách theo khóa.
    series = [(changes[:2][::-1], "en"), (changes + changes[1:], None),
              (changes + [changes[1]], None), ([(4, "vi"), (4, "vi")], "vi")]
    results = [[replay(events, p) for events, _ in series]
               for p in ("arrival", "forget", "fence")]
    assert results[-1] == [expected for _, expected in series]
    # Mô phỏng phút 90 xóa dấu, phút 100 gặp lại v2 còn hạn tới phút 180.
    def at_minute_100(retain):
        store = (3, None, 90)
        if store[2] <= 90 and not retain:
            store = None
        late = (2, "en", 180)
        if store is None or late[0] > store[0]:
            store = late
        return store[1] if 100 < store[2] and store[1] else "ASK"

    assert [at_minute_100(r) for r in (False, True)] == ["en", "ASK"]
    assert [[sum(v == expect for v, (_, expect) in zip(row, series)),
             sum(v is not None and expect is None for v, (_, expect) in zip(row, series)),
             sum(v is None and expect is not None for v, (_, expect) in zip(row, series))]
            for row in results] == [[2, 1, 0], [3, 1, 0], [4, 0, 0]]
    sql = """INSERT INTO prefs VALUES ('sen/u17', ?, ?)
             ON CONFLICT(k) DO UPDATE SET rev=excluded.rev, val=excluded.val
             WHERE excluded.rev > prefs.rev"""
    with TemporaryDirectory() as directory:
        path = Path(directory) / "prefs.db"
        with closing(sqlite3.connect(path, isolation_level=None)) as a, \
                closing(sqlite3.connect(path, isolation_level=None)) as b:
            a.execute("CREATE TABLE prefs(k TEXT PRIMARY KEY,rev INT,val TEXT)")
            a.execute(sql, (3, None))
            assert b.execute(sql, (2, "en")).rowcount == 0
            assert b.execute("SELECT rev,val FROM prefs").fetchone() == (3, None)
            a.execute(sql, (4, "vi"))
            assert [db.execute("SELECT rev FROM prefs").fetchone()[0] for db in (a, b)] == [4, 4]
            b.execute(sql, (6, "en"))
            assert a.execute(sql, (5, "vi")).rowcount == 0
            assert a.execute("SELECT rev,val FROM prefs").fetchone() == (6, "en")
    return f"6 thứ tự, số lần dùng dữ liệu đã xóa {failed} • SQLite giữ v6"


def p1():
    client = module("reader", "deep/mcp/demo.py")
    reqs = [client.call(i, order_id=f"ORD-{i}") for i in (41, 42)]
    replies = [{"jsonrpc": "2.0", "id": i, "result": {"order": f"ORD-{i}"}}
               for i in (42, 41)]
    result = client.match(reqs, replies)
    assert [result[q["id"]]["result"]["order"] for q in reqs] == ["ORD-41", "ORD-42"]
    for broken in (replies[:1], replies * 2, [{**replies[0], "id": True}, replies[1]]):
        try:
            client.match(reqs, broken)
        except ValueError:
            continue
        raise AssertionError("Phản hồi lỗi vẫn được chấp nhận")
    distinct = [client.call(i, order_id="ORD-7") for i in (41, "41")]
    both = client.match(distinct, [dict(replies[0], id="41"), replies[1]])
    assert both[41] != both["41"]
    try:
        client.match([client.call(1, order_id="ORD-7")], [dict(replies[1], id=True)])
    except ValueError:
        pass
    else:
        raise AssertionError("Nhận nhầm True cho ID 1")
    return "42 rồi 41 • chặn thiếu, lặp và ID sai kiểu"


def p2():
    client = module("reader", "deep/mcp/demo.py")
    name = "lookup_delivery_window"
    requests = [client.request(0, "tools/list")]
    expected = [
        ("ORD-7", {"status": "scheduled", "date": "2027-01-04"}),
        ("ORD-9", {"status": "pending"}),
        ("ORD-8", {"status": "not_found"}),
        ("ORD-404", {"status": "not_found"}),
    ]
    for i, (code, _) in enumerate(expected, 1):
        requests.append(client.request(i, "tools/call", name=name, arguments={"order_id": code}))
    requests += [
        client.request(5, "tools/call", name=name, arguments={"order_id": 7}),
        client.request(6, "tools/call", name="unlisted", arguments={}),
        client.request(7, "tools/call", name=name, arguments={"order_id": "ORD-8", "org": "may"}),
        client.call(8, order_id="ORD-7"),
    ]
    child = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("delivery.py"))],
                           input="".join(json.dumps(r) + "\n" for r in requests),
                           text=True, encoding="utf-8", capture_output=True, timeout=10, check=True)
    got = client.match(requests, [json.loads(s) for s in child.stdout.splitlines()])
    assert [t["name"] for t in got[0]["result"]["tools"]] == ["lookup_order", name]
    for i, (_, want) in enumerate(expected, 1):
        body = got[i]["result"]
        assert not body["isError"] and body["structuredContent"] == want
        assert json.loads(body["content"][0]["text"]) == want
    assert got[5]["result"]["isError"] and got[7]["result"]["isError"]
    assert got[6]["error"]["code"] == -32602
    assert got[8]["result"]["structuredContent"]["state"] == "sent"
    return "2 công cụ • 9 phản hồi stdio • phân biệt pending và not_found"


def fuse(lexical, dense, width, tie=lambda x: x, digits=None):
    scores = defaultdict(F)
    for branch in (lexical, dense):
        for rank, key in enumerate(branch[:width], 1):
            scores[key] += F(1, 10 + rank)
    if digits is not None:
        scores = {k: round(v, digits) for k, v in scores.items()}
    return sorted(scores, key=lambda k: (-scores[k], tie(k)))


def r1():
    gold = set("AB")
    ranks = ["".join(fuse(left, "ACBD", w)[:2])
             for left in ("CADB", "BCAD") for w in (2, 3)]
    assert ranks == ["AC", "AC", "CA", "AB"]
    coverage = [len(gold.intersection(r)) / len(gold) for r in ranks]
    assert coverage == [.5, .5, .5, 1]
    # Ở độ sâu 2, A và B đồng điểm. Ở độ sâu 3, A và B cùng vượt C.
    reverse = fuse("BCAD", "ACBD", 2, tie=lambda x: -ord(x))
    assert reverse == list("CBA")
    assert fuse("BCAD", "ACBD", 3, tie=lambda x: -ord(x)) == list("BAC")
    assert F(1, 11) + F(1, 13) - F(2, 12) == F(1, 858)
    assert fuse("ZCAD", "ACZD", 3)[:2] == ["A", "Z"]
    assert fuse("ZCAD", "ACZD", 3, digits=2)[:2] == ["A", "C"]
    # Tra theo mã cần khớp đúng sản phẩm.
    catalog = {"H": "KB-10", "I": "KB-100", "J": "KB-11"}
    top = fuse("HIJ", "IJH", 2)
    assert top[0] == "I" and [k for k in top if catalog[k] == "KB-10"] == ["H"]
    assert not [k for k in top if catalog[k] == "KB-90"]
    return f"top 2 {ranks} • đổi quy tắc xử lý đồng hạng còn {''.join(reverse[:2])}"


def r2():
    sen = set("ABCD")

    def within(order, allowed, limit=None):
        return "".join(k for k in order[:limit] if k in allowed)[:3]

    def overlap(got, target):
        return len(set(got) & set(target)) / len(target) if target else None

    order = "XYACBD"
    exact = within(order, sen)
    assert exact == "ACB"
    assert [within(order, sen, n) for n in (3, 4, 5)] == ["A", "AC", exact]
    assert within("UV" + order, sen, 5) == "A"
    assert overlap("ACD", exact) == 2/3
    observed = [within(order, sen, 5), within("UV" + order, sen, 5),
                "ACD", within("XYACDB", sen)]
    assert sum(bool(set(ids) - sen) for ids in observed) == 0
    fourth = within("XYACDB", sen)
    assert overlap("ACD", fourth) == 1 and len(set("AB") & set(fourth)) == 1
    assert overlap("", within(order, set())) is None
    cache = {"answer": ("AB", "14 ngày, trừ hàng cá nhân hóa")}

    def deliver(allowed):
        ids, answer = cache["answer"]
        return answer if set(ids) <= allowed else None

    assert deliver(sen) and deliver(sen - {"B"}) is None
    return "cửa sổ 5 • ACB → A • trùng 3/3 vẫn có thể thiếu B"


def w1():
    def backlog(rate, stopped, service):
        items = rate * stopped
        return items, items * 2000, items / (service - rate) if service > rate else None

    assert backlog(30, 600, 50) == (18000, 36000000, 900)
    assert backlog(30, 600, 30)[-1] is None
    assert backlog(30, 600, 35)[-1] == 3600
    return "18.000 sự kiện • 36 MB dữ liệu gửi • 15 phút để bắt kịp"


def w2():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "consumer.db"
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""CREATE TABLE inbox(id TEXT PRIMARY KEY, delta INTEGER);
                              CREATE TABLE total(n INTEGER);
                              INSERT INTO total VALUES(10);""")

        def consume(dedupe):
            with closing(sqlite3.connect(path)) as db, db:
                inserted = db.execute("INSERT OR IGNORE INTO inbox VALUES ('E8',3)").rowcount
                if inserted or not dedupe:
                    db.execute("UPDATE total SET n=n+3")
                return db.execute("SELECT n FROM total").fetchone()[0]

        # Bên nhận đã ghi thành công nhưng hàng đợi chưa nhận được xác nhận.
        assert consume(True) == 13
        assert consume(True) == 13
        assert consume(False) == 16

    def history(forget):
        docs = {("sen", "D"): (7, "v7"), ("may", "D"): (8, "v8")}
        key = ("sen", "D")
        seen = []
        for rev, body in [(9, None), (8, "v8"), (9, None)]:
            if rev > docs.get(key, (0, None))[0]:
                if body is None and forget:
                    docs.pop(key, None)
                else:
                    docs[key] = (rev, body)
            assert docs[("may", "D")] == (8, "v8")
            seen.append(docs.get(key, (0, None))[1])
        return seen

    assert history(True) == [None, "v8", None]
    assert history(False) == [None] * 3
    return "sau giao lại 13 hoặc 16 • kiểm tra đủ ba mốc 9, 8, 9"


def i1():
    kv = 2 * 32 * 8 * 128 * 2
    cap = (20 * 2**30 - 16_000_000_000) // (16 * kv)
    assert kv == 131072 and cap == 2610
    need = lambda shared: 8 * ceil(6144 / 16) - (8 - 6) * (shared // 16)
    minimum = next(n for n in range(4097) if need(n) <= cap)
    assert minimum == 3696 and need(minimum - 1) == 2612
    assert 3071 // 16 == 191 and 3072 // 16 == 3073 // 16 == 192
    assert 6 * 384 <= cap < 7 * 384
    assert need(3072) - cap == 78
    assert (ceil(3073/16) * 16 - 3073) * kv == 1966080
    assert 8 * (ceil((4096 + 1888) / 16)) - 2 * 192 <= cap
    return "231 khối chung • thiếu 78 khối với 3.072 token • 15 vị trí dư ở 3.073"


def schedule(budget, ongoing=False):
    if budget < 9:
        raise ValueError('Cần đủ chỗ cho các phiên đang hoạt động')
    # Chỉ tính token sinh sau mốc 0 vào thông lượng.
    events = ([[0]] if ongoing else []) + [[] for _ in range(8)]
    left = ([0] if ongoing else []) + [1024] * 8
    now = 0
    while any(len(row) < 64 for row in events):
        active = [i for i, row in enumerate(events) if 0 < len(row) < 64]
        room = budget - len(active)
        new = []
        for i, remaining in enumerate(left):
            if remaining:
                take = min(remaining, room)
                left[i] -= take
                room -= take
                if left[i] == 0:
                    new.append(i)
        now += 8 + len(active) + ceil((budget - room - len(active)) / 128)
        for i in active + new:
            events[i].append(now)

    def gap(row):
        return max(b - a for a, b in zip(row, row[1:]))

    def passed(row):
        # Phiên cũ chỉ chấm giai đoạn đọc tiếp vì không biết lúc gửi yêu cầu.
        ttft_ok = (ongoing and row is events[0]) or row[0] <= 300
        return ttft_ok and (row[-1] - row[0]) / 63 <= 17 and gap(row) <= 25

    old = events[0] if ongoing else []
    if ongoing and budget in (1024, 8192):
        tpot = (old[-1] - old[0]) / 63
        assert round(tpot, 2) == {1024: 17.33, 8192: 17.89}[budget]
    return (int(passed(old)) if old else None, sum(map(passed, events[int(ongoing):])),
            old[1] if old else None, max(map(gap, events)), now,
            round((512 + 63 * ongoing) * 1000 / now, 1))


def i2():
    a, b = (schedule(budget) for budget in (1024, 2048))
    assert a[1] == 8 and b[1] == 3 and a[-1] < b[-1]
    x, y = (schedule(budget, True) for budget in (1024, 8192))
    assert x == (0, 4, 17, 23, 1208, 476.0)
    assert y == (0, 8, 73, 73, 1152, 499.1)
    return f"(cũ đạt, mới đạt, ngắt đầu, ngắt dài nhất, ms, token/s) {x} • {y}"


def e1():
    base = ROOT / "labs/trace-evals"
    grader = module("eval_traces", "labs/trace-evals/evaluator.py")
    cases, k, rows = grader.load(base / "manifest.json", base / "traces.jsonl")
    reports, regressions, reasons = grader.evaluate(cases, k, rows)
    old, new = reports["baseline"], reports["candidate"]
    assert old["wins"] == 8 and new["wins"] == 11
    assert "S02" in regressions and "leakage" in reasons
    deltas, tenants = [], defaultdict(list)
    for key, case in cases.items():
        diff = F(new["counts"][key] - old["counts"][key], k)
        deltas.append(diff)
        tenants[case["tenant"]].append(diff)
    grouped = [sum(group)/len(group) for group in tenants.values()]
    assert sum(deltas)/len(deltas) == F(1, 5)
    assert sum(grouped)/len(grouped) == F(7, 36)
    draws = list(product(deltas, repeat=5))
    assert sum(sum(d) <= 0 for d in draws) == 437 and len(draws) == 3125
    traffic = F(8, 10)*10 + F(2, 10)*(-2)
    customer = F(10 + 9*(-2), 10)
    assert (traffic, customer) == (F(38, 5), F(-4, 5))
    return "theo việc +20 điểm • theo tổ chức +19,44 điểm • ca chuyển giao +7,6 và −0,8"


def e2():
    judge = module("release_answer", "practice/solutions/release_answer.py")
    truth = {3, 21, 47, 75, 99}
    predictions = [set(), {3, 21, 47, 75, 10, 11}, truth | set(range(10, 20))]
    errors = [(len(truth - guess), len(guess - truth)) for guess in predictions]
    assert errors == [(5, 0), (1, 2), (0, 10)]
    assert 1-sum(errors[0])/100 == .95

    def losses(c):
        return [c * missed + false_alarm for missed, false_alarm in errors]

    assert losses(20) == [100, 22, 10]
    assert [losses(c)[1:] for c in (7, 8, 9)] == [[9, 10], [10, 10], [11, 10]]
    # Lặp từng thứ tự. 0 là chọn bên trái, 1 là chọn bên phải.
    def votes(ab, ba):
        mapped = ["AB"[p] for p in ab] + ["BA"[p] for p in ba]
        if len(set(ab)) > 1 or len(set(ba)) > 1:
            return "variable"
        return "position" if len(set(mapped)) > 1 else mapped[0]

    assert [votes(a, b) for a, b in [([1, 1], [0, 0]), ([0, 0], [0, 0]),
                                    ([1, 1], [1, 1]), ([0, 0], [1, 1]),
                                    ([0, 1], [1, 1])]] == ["B", "position", "position", "A", "variable"]
    tasks = {"A": "sen", "B": "sen", "C": "sen", "D": "may"}

    def row(key, file_task=None):
        evidence = None if not file_task else {"id": "f" + key, "task": file_task, "org": tasks[key]}
        return {"task": key, "file": evidence, "claimed": True, "cost": 2}

    old = [row(k, k if k == "D" else None) for k in tasks]
    new = [row("A"), row("B", "A"), row("C", "C"), row("D", "D")]
    assert sum(r["claimed"] for r in new[:3]) == 3
    assert judge.audit(tasks, old, new) == dict(decision="REVIEW", baseline_ok=1,
                                              candidate_ok=2, regressions=[], cost_per_success=4)
    with TemporaryDirectory() as folder:
        shutil.copyfile(ROOT / "practice/release/grade.py", Path(folder) / "grade.py")
        shutil.copyfile(Path(judge.__file__), Path(folder) / "starter.py")
        output = subprocess.check_output([sys.executable, "-B", "grade.py", "--strict"],
                                         cwd=folder, text=True, encoding="utf-8", timeout=10)
        assert "23/23" in output.splitlines()[0]
    return "ba lời báo thành công • chỉ C có bằng chứng hợp lệ • phát hành 23/23"


CASES = {"M1": m1, "M2": m2, "P1": p1, "P2": p2, "R1": r1, "R2": r2,
         "W1": w1, "W2": w2, "I1": i1, "I2": i2, "E1": e1, "E2": e2}

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Hãy chạy lại không dùng -O.")
    for code, exercise in CASES.items():
        print(code, exercise())
