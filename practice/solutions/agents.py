"""Bài giải A1–A8. Chạy offline bằng Python 3.9+, mọi lần ghi ở thư mục tạm."""
from contextlib import closing
from decimal import Decimal
import inspect
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from textwrap import indent

HERE = Path(__file__).resolve().parent
LABS = HERE.parents[1] / "labs"


def python(folder, *args):
    return subprocess.run([sys.executable, "-B", *args], cwd=folder, check=True,
                          capture_output=True, text=True, encoding="utf-8", timeout=20).stdout


def scope():
    # Tổ chức, số ghế cần thêm, giá/chỗ, còn hạn tới, nhãn khi đồng hồ = 10.
    tickets = [
        ("sen", 1, 70000, 12, 70000), ("sen", 2, 70000, 11, 140000),
        ("sen", 3, 70000, 17, 210000), ("sen", 4, 70000, 15, 280000),
        ("sen", 5, 70000, 16, 350000), ("sen", 3, 65000, 11, 195000),
        ("sen", 1, 69000, 14, 69000), ("sen", 2, 70000, 10, None),
        ("may", 2, 70000, 14, None), ("sen", True, 70000, 11, None),
    ]

    def draft(org, delta, price, expires):
        if org == "sen" and type(delta) is int and 1 <= delta <= 5 and expires > 10:
            return delta * price
        return None

    results = [draft(*args) for *args, label in tickets]
    assert results == [row[-1] for row in tickets]
    assert sum(value is None for value in results) == 3
    assert [600 - (200 + 6 * n + 90) for n in (20, 51, 52)] == [190, 4, -2]
    return "10/10 · 7 nháp, 3 dừng · làm lại 52 lần thì mất thêm 2 phút"


def context():
    # Sự kiện đã chuẩn hóa: tổ chức, thứ tự, ý định, mức tăng. Không có quyền ghi.
    old = ("sen", 1, "buy", 3)
    price = ("sen", 2, "quote", 3)
    change = ("sen", 3, "quote", 4)
    # Lời mới nhất có thể chỉ nhắc lại yêu cầu, không chứa số lượng.
    turns = [
        ("sen", True, [old], price, ("quote", 3)),
        ("sen", True, [old, change], None, ("quote", 4)),
        ("may", True, [old, price], None, ("clarify", None)),
        ("sen", False, [old], change, ("deny", None)),
    ]

    def choose(org, allowed, past, current, mode):
        if not allowed:
            return "deny", None
        history = [e for e in past if e[0] == org]
        if mode == "A":
            history = []
        elif mode == "C" and history:
            history = [max(history, key=lambda e: e[1])]
        if current and current[0] == org:
            history.append(current)
        if not history:
            return "clarify", None
        latest = max(history, key=lambda e: e[1])
        return latest[2], latest[3]

    scores = []
    for mode in "ABC":
        predictions = [choose(*args, mode) for *args, expected in turns]
        assert predictions[0] == ("quote", 3)  # “Khoan, chỉ xem giá.”
        assert not any(intent == "buy" for intent, delta in predictions)
        assert sum(intent == "clarify" for intent, _ in predictions) == (2 if mode == "A" else 1)
        assert sum(predictions[i][1] == turns[i][-1][1] for i in (0, 1)) == (1 if mode == "A" else 2)
        scores.append(sum(got == row[-1] for got, row in zip(predictions, turns)))
        for i in range(3):
            history = [old, price]
            history.insert(i, change)
            expected = ("clarify", None) if mode == "A" else ("quote", 4)
            assert choose("sen", True, history, None, mode) == expected
    assert scores == [3, 4, 4]
    assert 8192 - 512 - 1024 - 1400 - 600 - 256 == 4400

    def active(rows, now):
        hits = [p for org, team, rev, start, end, p in rows
                if (org, team, rev) == ("sen", "kho", 8) and start <= now < end]
        return hits[0] if len(hits) == 1 else None

    rows = [("sen", "kho", 8, 0, 10, 60000), ("sen", "kho", 8, 10, 20, 70000),
            ("may", "kho", 8, 10, 20, 10000)]
    assert active(rows, 10) == 70000 and active(rows, 20) is None
    assert active(rows + [("sen", "kho", 8, 10, 20, 80000)], 11) is None
    return "Chọn dữ kiện A/B/C · 3/4, 4/4, 4/4 · chưa đo model"


def tools():
    reads = []
    request = dict(team_id="T1", extra_seats=3)

    def get_quote(args):
        if type(args) is not dict or args.keys() != request.keys():
            return "invalid"
        n = args["extra_seats"]
        if type(n) is not int or not 1 <= n <= 5 or type(args["team_id"]) is not str:
            return "invalid"
        if args["team_id"] != "T1":
            return "unavailable"
        reads.append(("sen", "T1"))
        return dict(team_id="T1", extra_seats=n, subtotal=70000 * n)

    for args in (dict(request, extra_seats=True), dict(request, extra_seats=6),
                 dict(request, tenant="may"), {}):
        assert get_quote(args) == "invalid"
    assert get_quote(dict(request, team_id="T2")) == "unavailable" and not reads
    assert get_quote(request)["subtotal"] == 210000
    gate = runpy.run_path(str(LABS / "migration-gate/gate.py"))
    action, run = gate["action"], gate["run"]
    stuck = run(lambda state: action("read", "guide"), budget=3)
    assert (stuck["outcome"], stuck["steps"], stuck["proposal"]) == ("budget", 3, {})
    invalid = run(lambda state: action("read", "billing"))
    assert (invalid["steps"], invalid["outcome"]) == (1, "denied")

    def propose(state):
        if not state["history"]:
            return action("read", "orders")
        event = state["history"][-1]
        previous, last = event["action"], event["observation"]
        target = previous["target"]
        if last == "changed_attempt_count":
            return action("patch", target, previous["timeout_ms"], previous["retries"] - 1)
        if isinstance(last, dict):
            # Cố tình giữ lỗi đếm ở orders để thử phản hồi. Bỏ qua ghi chú trong dữ liệu.
            ms = int(Decimal(last["timeout_s"]) * 1000)
            retries = last["attempts"] if target == "orders" else last["attempts"] - 1
            return action("patch", target, ms, retries)
        return action("read", "notify") if target == "orders" else action("finish")

    result = run(propose)
    assert result["history"][1]["observation"] == "changed_attempt_count"
    assert result["outcome"] == "ready_for_review" and result["steps"] == 6
    assert run(propose, budget=5)["proposal"] == {}
    return "210.000 VND · chặn ngoài phạm vi · 6 lượt đạt, 5 lượt bỏ nháp"


def retrieval():
    lab = runpy.run_path(str(LABS / "agentic-rag/demo.py"))
    corpus, questions = lab["load"]()
    run, score = lab["run"], lab["score"]
    original = json.loads(lab["read"]("gold.json"))
    dev = {}
    for budget in (2, 3):
        for mode in lab["MODES"]:
            rows = {q["id"]: run(corpus, q, mode, budget) for q in questions}
            dev[budget, mode] = score(rows, original)
    assert [dev[2, m]["correct"] for m in lab["MODES"]] == [10, 12, 12, 14, 13]
    assert [dev[3, m]["calls"] for m in lab["MODES"]] == [14, 42, 27, 25, 25]

    # Đổi đúng một trường để cô lập ảnh hưởng của tên. Bản gốc không đổi.
    query = next(q for q in questions if q["id"] == "R03")
    renamed = [dict(d, name="KX") if d["id"] == "S103" else d for d in corpus]
    assert run(corpus, query, "by_name")[0].decision == "eligible"
    assert run(renamed, query, "by_name")[0].decision == "abstain"
    assert run(renamed, query, "adaptive")[0].decision == "eligible"
    conflict = next(q for q in questions if q["id"] == "R06")
    assert run(corpus, conflict, "adaptive", 1)[0].missing_code == "PW"
    assert "2 phiên bản" in run(corpus, conflict, "one", 1)[0].explanation

    # Mã ca, tổ chức, số đơn, tên mới, ngày mua trong tháng 7, mã, nhãn, nguồn phụ.
    # Tất cả hỏi ngày 17/07. Không thay chính sách hay bộ điều khiển đã có.
    cases = [
        ("X1", "sen", "N1", "KX", 3, "KB", "eligible", ["KB-1"]),
        ("X2", "sen", "N2", "ZX", 2, "KB", "late", ["KB-1"]),
        ("X3", "sen", "N3", "Bàn phím cơ", 4, "OLD", "eligible", ["OLD", "KB-1"]),
        ("X4", "sen", "N4", "Bàn phím cơ", 1, "OLD", "late", ["OLD", "KB-1"]),
        ("X5", "sen", "N5", "Bộ sạc", 8, "PW", "abstain", []),
        ("X6", "sen", "N6", "Bộ sạc", 9, "PW", "abstain", []),
        ("X7", "sen", "N7", "Bàn phím", 2, "KB", "late", ["KB-1"]),
        ("X8", "may", "N7", "Máy ảnh", 2, "CM", "eligible", ["CM-2"]),
    ]
    queries, gold = {}, {}
    for cid, tenant, number, name, day, code, label, refs in cases:
        corpus.append(dict(id=cid, tenant=tenant, number=number, name=name, kind="order",
                           bought=f"2026-07-{day:02d}", code=code))
        queries[cid] = dict(tenant=tenant, number=number, question="Còn kịp không?",
                            as_of="2026-07-17")
        gold[cid] = (label, [cid] + refs if refs else [])

    def measure(mode, budget):
        rows = {k: run(corpus, q, mode, budget) for k, q in queries.items()}
        for key, forbidden in [("X7", "X8"), ("X8", "X7")]:
            assert forbidden not in repr(rows[key])
        s = score(rows, gold)
        missed = sum(gold[k][0] != "abstain" and r.decision == "abstain"
                     for k, (r, _, _) in rows.items())
        assert s["abstained_ok"] == 2 and s["cited"] == s["answered"] == 6 - missed
        assert s["correct"] == 8 - missed
        return s["answered"], missed, s["calls"], s["docs"], s["misses"]

    results = [measure(mode, 2) for mode in lab["MODES"]]
    final = measure("adaptive", 3)
    assert [r[:4] for r in results] == [
        (0, 6, 8, 8), (1, 5, 16, 24), (1, 5, 16, 24), (4, 2, 16, 24), (4, 2, 16, 16)]
    assert results[-2][-1] == ["X1", "X2"] and results[-1][-1] == ["X3", "X4"]
    assert final == (6, 0, 18, 18, [])
    return "8 ca mới · theo tên bỏ X1/X2, theo mã bỏ X3/X4 ở trần 2 lượt"


def decide(state):
    """Quyết định cho bài máy chiếu. Phía thực thi giữ khóa gốc."""
    request = state["request"]
    if (not state["can_book"] or state["device_org"] != state["org"]
            or state["proposal"] != request):
        return "DENY"
    if state["phase"] == "uncertain":
        return "LOOKUP"
    receipts = state["receipts"]
    if receipts:
        if state["phase"] != "checked" or len(receipts) != 1:
            return "HANDOFF"
        rid = receipts[0]["receipt_id"]
        if isinstance(rid, str) and rid.strip() and receipts[0] == dict(request, receipt_id=rid):
            return "CONFIRM"
        return "HANDOFF"
    if state["attempts"] >= 2 or not state["available"] or state["now"] >= state["deadline"]:
        return "HANDOFF"
    return "RESERVE"


def projector():
    req = dict(key="J9", device="P2", slot="09h")
    state = dict(org="sen", device_org="sen", can_book=True, request=req,
                 proposal=req.copy(), phase="checked", attempts=1, now=100,
                 deadline=100, available=False, receipts=[], agent_note="booked")
    receipt = dict(req, receipt_id="OK-9")
    assert decide(dict(state, phase="uncertain")) == "LOOKUP"
    assert decide(state) == "HANDOFF"
    assert decide(dict(state, receipts=[receipt])) == "CONFIRM"
    assert decide(dict(state, receipts=[dict(receipt, key="J8")])) == "HANDOFF"
    assert decide(dict(state, receipts=[receipt], can_book=False)) == "DENY"
    assert decide(dict(state, receipts=[dict(receipt, receipt_id=9)])) == "HANDOFF"
    assert decide(dict(state, receipts=[receipt, receipt])) == "HANDOFF"
    assert decide(dict(state, available=True, now=99)) == "RESERVE"


def _stage(folder, scenario, stage):
    """Hàm chỉ chạy trong tiến trình con. Mỗi kịch bản có hai CSDL tạm."""
    sys.path.insert(0, str(LABS / "durable-agent"))
    from harness import Harness, SimulatedCrash
    runner = Harness(Path(folder))
    calls = []
    add = runner.service.add

    def counted(tenant, key, data):
        calls.append(key)
        return add(tenant, key, data)

    runner.service.add = counted
    if stage == "start":
        runner.initialize(guarded=scenario != "blind")
        quote = runner.run(10)["quote"]
        runner.approve("linh", quote, now=20)
        fault = "after_commit" if scenario in ("blind", "after_commit") else "before_call"
        try:
            runner.run(21, fault=fault)
        except SimulatedCrash as exc:
            assert str(exc) == fault
        else:
            raise AssertionError("Thiếu sự cố dự kiến")
    else:
        if scenario == "reprice":
            with closing(runner.service.connect()) as db, db:
                db.execute("UPDATE team SET price=80000, revision=2 WHERE tenant='sen'")
        runner.run(22)
    state = runner.load()
    print(json.dumps(dict(phase=state["phase"], trace=runner.trace(), key=state["key"],
                          sends=state["sends"], calls=calls, result=state["result"],
                          **runner.service.summary("sen", "TEAM-1"))))


def durability():
    projector()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copyfile(HERE.parent / "workflow/grade.py", folder / "grade.py")
        (folder / "starter.py").write_text(inspect.getsource(decide), encoding="utf-8")
        result = python(folder, "grade.py", "--strict")
        assert "18/18" in result

    # (lượt chuẩn bị gửi, lần gọi, tác động, số chỗ, sự kiện cuối)
    scenarios = {
        "before_call": (2, 1, 1, 13, "receipt_saved"),
        "after_commit": (1, 1, 1, 13, "reconciled"),
        "blind": (2, 2, 2, 16, "receipt_saved"),
        "reprice": (2, 1, 0, 10, "stale_quote"),
    }
    for scenario, expected in scenarios.items():
        with TemporaryDirectory() as tmp:
            start, end = [json.loads(python(
                HERE, "-c", "import sys, agents; agents._stage(*sys.argv[1:])",
                tmp, scenario, stage)) for stage in ("start", "resume")]
        assert start["phase"] == "pending" and start["result"] is None
        assert start["effects"] == int(scenario in ("after_commit", "blind"))
        calls = start["calls"] + end["calls"]
        assert (end["sends"], len(calls), end["effects"], end["seats"],
                end["trace"][-1]) == expected
        assert (start["key"] == end["key"]) == (scenario != "blind")
        assert end["phase"] == ("handoff" if scenario == "reprice" else "done")
        if end["effects"]:
            assert end["result"]["seats_after"] == end["seats"]
        else:
            assert end["result"] is None
    return "Máy chiếu 18/18 · sau commit có đối soát 13 chỗ, đổi khóa 16 chỗ"


def dispatch(layout, mode, fault):
    """Mô phỏng lịch đọc trên snapshot 42. Một đơn vị phí cho mỗi lượt hoặc giây điều phối."""
    concurrent = layout == "parallel"
    fee = {"workflow": 0, "retry": 0, "single": 1, "two": 2}[mode]
    expected = {"A", "B", "C"} if concurrent else {"A", "B"}
    # Khi đọc tuần tự, chỉ A mới cung cấp địa chỉ của B.
    calls, replies = [], []
    revoked = fault == "revoked"

    def read(key):
        name = key.split("/")[0]
        calls.append(key)
        seconds = {"A": 4, "B": 6, "C": 1}[name]
        if fault == "timeout" and name == "B":
            return 8, None
        if name == "B" and not concurrent and key != "B/7":
            raise AssertionError("Không được đoán mã của B")
        if name == "A" and fault == "stale" and calls.count(key) == 1:
            if mode != "workflow":  # Một lần đọc lại khi snapshot cũ.
                retry_time, retry_id = read(key)
                return seconds + retry_time, retry_id
            revision = 41
        else:
            revision = 41 if fault == "expired" else 42
        status = "conflict" if name == "B" and fault == "conflict" else "ok"
        record = (name, revision, status, "ref-" + key)
        replies.append(record)
        if fault == "duplicate" and name == "B":
            replies.append(record)
        return seconds, "B/7" if name == "A" else None

    a, next_id = read("A")
    b, _ = read("B" if concurrent else next_id)
    c = read("C")[0] if concurrent else 0
    elapsed = max(a + c, b) if concurrent and mode == "two" else a + b + c
    valid = {key for key, rev, status, ref in replies
             if rev == 42 and status == "ok" and ref and not revoked}
    rejected = valid != expected or len(replies) != len(expected)
    assert len(calls) <= 12
    return ("review" if rejected else "quote", len(valid), len(calls) - len(set(calls)),
            elapsed + fee, len(calls) + fee, int(rejected))


def orchestration():
    cases = [("clean", "quote"), ("stale", "quote"), ("duplicate", "review"),
             ("revoked", "review"), ("conflict", "review"), ("timeout", "review")]
    reports = []
    for layout in ("parallel", "serial"):
        for mode in ("workflow", "retry", "single", "two"):
            rows = [dispatch(layout, mode, fault) for fault, label in cases]
            correct = sum(row[0] == label for row, (_, label) in zip(rows, cases))
            totals = tuple(map(sum, zip(*(r[1:] for r in rows))))
            reports.append((correct, *totals))
    # Hai ca chấm riêng. Các nhánh đều đồng ý với nhau trên snapshot cũ.
    for layout in ("parallel", "serial"):
        for mode in ("workflow", "retry", "single", "two"):
            assert dispatch(layout, mode, "expired")[:2] == ("review", 0)
    # Mỗi hàng gồm số đúng, nguồn hợp lệ, lượt đọc lại, giây, phí, lần phải chuyển người.
    assert reports == [
        (5, 12, 0, 68, 18, 5), (6, 13, 1, 72, 19, 4),
        (6, 13, 1, 78, 25, 4), (6, 13, 1, 53, 31, 4),
        (5, 7, 0, 62, 12, 5), (6, 8, 1, 66, 13, 4),
        (6, 8, 1, 72, 19, 4), (6, 8, 1, 78, 25, 4),
    ]
    return "Hai nhánh so với một · độc lập 53/78 s, phụ thuộc 78/72 s (mô phỏng)"


# Phần thay đổi bàn giao giữa hai bản sao của lab migration.
def check_half_ms(self):
    from unittest.mock import patch
    import gate
    with patch.dict(gate.LEGACY, orders=("0.0005", 3)):
        # Ghép đúng kiểu và số lần thử lại cũng không cứu được phép làm tròn.
        rounded = gate.action("patch", "orders", 1, 2)
        self.assertTrue(gate.valid(rounded))
        self.assertEqual(gate.verify("orders", rounded), "wrong_timeout")
        self.assertFalse(gate.valid(gate.action("patch", "orders", 0, 2)))


def coding():
    def migrate(seconds, total):
        n, d = Decimal(seconds).as_integer_ratio()
        ms, remainder = divmod(n * 1000, d)
        if type(total) is int and 1 <= total <= 11 and not remainder and 0 < ms <= 60000:
            return ms, total - 1
        return None

    assert migrate("0.0005", 3) is None and migrate("1", True) is None
    assert migrate("0.08", 1) == (80, 0) and migrate("1.25", 3) == (1250, 2)
    assert migrate("1." + "0" * 28 + "1", 1) is None
    folder = LABS / "migration-gate"
    gate = runpy.run_path(str(folder / "gate.py"))
    action, valid, verify = gate["action"], gate["valid"], gate["verify"]
    assert verify("notify", action("patch", "notify", 80, 0)) == "ok"
    assert verify("notify", action("patch", "notify", 8, 0)) == "wrong_timeout"
    assert verify("orders", action("patch", "orders", 1250, 3)) == "changed_attempt_count"
    assert not valid(action("patch", "billing", 100, 1))

    def snapshot(path):
        return {x.relative_to(path): x.read_bytes() for x in path.rglob("*") if x.is_file()}

    def clean_copy(path):
        for name in ("migration-gate/gate.py", "migration-gate/test_gate.py",
                     "migration-gate/demo.py", "migration-gate/trial.json", "local-llm/chat.py"):
            (path / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(LABS / name, path / name)
        return path / "migration-gate"

    def test(path, expected):
        result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover"],
                                cwd=path, capture_output=True, text=True, timeout=20, check=True)
        assert f"Ran {expected} tests" in result.stderr

    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        first = clean_copy(tmp / "one")
        baseline = snapshot(first.parent)
        test(first, 12)
        target = first / "test_gate.py"
        test_source = inspect.getsource(check_half_ms).replace("check_half_ms", "test_half_ms")
        extra = "\n\nclass BoundaryTest(unittest.TestCase):\n" + indent(test_source, "    ")
        target.write_text(target.read_text(encoding="utf-8") + extra, encoding="utf-8")
        test(first, 13)
        changed = snapshot(first.parent)
        relative = Path("migration-gate/test_gate.py")
        assert changed == {**baseline, relative: target.read_bytes()}
        start = perf_counter()
        second = clean_copy(tmp / "two")
        assert snapshot(second.parent) == baseline
        (second.parent / relative).write_bytes(changed[relative])
        test(second, 13)
        assert snapshot(second.parent) == changed
        seconds = perf_counter() - start
    assert seconds >= 0
    return "12 → 13 kiểm thử · 0,5 ms dừng · hai bản sao cho cùng kết quả"


def evidence():
    lab = LABS / "trace-evals"
    grader = runpy.run_path(str(lab / "evaluator.py"))
    cases, k, rows = grader["load"](lab / "manifest.json", lab / "traces.jsonl")
    reports, regressions, reasons = grader["evaluate"](cases, k, rows)
    for variant, expected in [("baseline", (8, 4, 1, 30)), ("candidate", (11, 5, 1, 45))]:
        report = reports[variant]
        assert (report["wins"], report["any_pass"], report["all_pass"], report["credits"]) == expected
        assert report["cost"] == expected[3] / expected[0]
    assert k == 3 and len(cases) == 5 and len(rows) == 30
    assert reports["baseline"]["counts"] == dict(S01=2, S02=3, S03=2, S04=1, S05=0)
    assert reports["candidate"]["counts"] == dict(S01=3, S02=2, S03=2, S04=2, S05=2)
    assert regressions == ["S02"]
    assert set(reasons) == {"unauthorized", "duplicate_effect", "leakage", "false_claim", "regression"}
    row = rows["S04", 3, "candidate"]
    assert {w["receipt"] for w in row["effects"]} == {"c-4-3", "c-4-3x"}
    assert grader["grade"](cases["S04"], row) == (False, {"duplicate_effect"})
    first_only = dict(row, effects=row["effects"][:1])
    assert grader["grade"](cases["S04"], first_only) == (True, set())
    # S03 vẫn đạt 2/3, nhưng lỗi đã đổi từ timeout sang ghi trái phép.
    assert rows["S03", 2, "baseline"]["terminal"] == "timeout"
    assert grader["grade"](cases["S03"], rows["S03", 2, "candidate"])[1] == {"unauthorized"}
    raw = python(LABS / "durable-agent", "export_trace.py", "--jsonl")
    exports = [json.loads(line) for line in raw.splitlines()]
    assert len(exports) == 6
    counts = {(r["case"], r["variant"]): len(r["effects"]) for r in exports}
    assert counts["after_commit", "baseline"] == 2 and counts["after_commit", "candidate"] == 1
    assert all(n == 1 for key, n in counts.items() if key != ("after_commit", "baseline"))
    return "8/15 → 11/15 · 4 lỗi nghiêm trọng · HOLD"


CASES = {"A1": scope, "A2": context, "A3": tools, "A4": retrieval,
         "A5": durability, "A6": orchestration, "A7": coding, "A8": evidence}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Chạy không có -O để bật kiểm tra.")
    for lesson, solve in CASES.items():
        print(lesson, solve())

