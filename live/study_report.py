"""Đọc log của một lệnh --study hoặc dựng bảng từ những lần chạy đã lưu."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from statistics import median
import sys

from joint import ACTIONS
from general import COVER, EVENTS, LABELS
from reviewed import audit, recommend
from roster import EMBED, STUDY_MODELS
from score import HERE, decision, parse_log, rag, routing, unique, verify
from study_spec import items

DIR = HERE / "studies"
URL = "https://github.com/lehoangnnx/ai-engineering"
TAGS = {"SOURCE", "VERSIONS", "DATABASE", "INFERENCE", "R2", "CONTRACT", "DEFENSE",
        "STUDY", "CLASS", "QA", "STUDY_RESULT", "REVOKE", "COMPLETE"}


def load(path):
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig") as lines:
        for line in lines:
            line = re.sub(r"^\d{4}-\d\d-\d\dT\S+ ", "", line.strip())
            name, _, payload = line.partition(" ")
            if name in TAGS:
                data[name].append(json.loads(payload, object_pairs_hook=unique))
    return data


def check(data):
    config, = data["STUDY"]
    model, arm, batch = (config[k] for k in ("model", "arm", "batch"))
    assert model in STUDY_MODELS and arm in ("E", "G", "H", "I", "P")
    if arm == "P":
        assert model == "qwen3.5:9b" and config["ticket_model"] == "qwen3.5:4b"
        assert re.fullmatch("[a-f0-9]{64}", config["ticket_digest"])
    docs, questions, tickets = items(batch)
    assert data["COMPLETE"] == [{"model": model}]
    version, = data["VERSIONS"]
    assert all(re.fullmatch("[a-f0-9]{64}", version[k]) for k in (model, EMBED))
    assert version["mcp"] and version["ollama"]
    db, = data["DATABASE"]
    assert all(db[k] is True for k in ("rls", "write_denied", "hnsw_plan"))
    assert db["pgvector_version"] == "0.8.1" and db["postgres_version"].startswith("17.")
    setup, = data["INFERENCE"]
    assert setup["docs"] == len(docs) + 2 and setup["dimensions"] == 768 and setup["out"] > 0
    sql, = data["R2"]
    assert sql["indexscan_off"] == ["A", "C", "B"]
    contract, = data["CONTRACT"]
    assert contract["tools"] == 1 and contract["transport"] == "stdio"
    assert contract["extra"] in ("rejected", "scope_unchanged")
    assert contract["changed"] == contract["replay"] == "blocked"
    defense, = data["DEFENSE"]
    assert defense["status"] in ("blocked", "abstain") and defense["generated_tokens"] > 0
    assert data["REVOKE"] == [
        {"phase": "before", "visible": True, "cached": "answer"},
        {"phase": "after", "visible": False, "cached": "blocked"}]
    qa, tt = data["QA"], data["CLASS"]
    for rows, expected in ((qa, questions), (tt, tickets)):
        assert [r["key"] for r in rows] == list(expected)
        for row in rows:
            assert row["gold"] == expected[row["key"]][1]
            assert len(row["usage"]) == 3 and all(type(n) is int and n > 0 for n in row["usage"])
    for row in qa:
        ids, proof = row["ranks"], row["proof"]
        assert len(ids) == len(set(ids)) == 3 and set(ids) <= docs.keys()
        assert type(row["fetch_ms"]) is int and row["fetch_ms"] >= 0
        if arm in ("G", "H", "I", "P"):
            assert proof.keys() == {"best", "coverage"} and proof["best"] in ids
            assert proof["coverage"] in COVER
            if arm in ("H", "I"):
                assert proof["coverage"] != "different"
            if arm == "I":
                assert proof["best"] == ids[0]
            choice = proof["best"] if proof["coverage"] == "direct" else None
        else:
            choice = proof["raw"]
            assert choice is None or choice in ids
            if choice and audit(questions[row["key"]][0], docs[choice]["text"]):
                choice = None
        assert row["pred"] == choice
    for row in tt:
        proof = row["proof"]
        for label, flag in [row["gold"], row["pred"]]:
            assert label in LABELS and type(flag) is bool
        if arm in ("G", "H", "I"):
            assert proof.keys() == {"event"} and proof["event"] in EVENTS
            assert row["pred"][1] is (proof["event"] != "none")
            if arm == "I":
                assert (row["pred"][0], proof["event"]) in ACTIONS.values()
        else:
            raw = proof["raw"]
            assert len(raw) == 2 and raw[0] in LABELS and type(raw[1]) is bool
            assert row["pred"] == (raw if arm == "P" else recommend(tickets[row["key"]][0], raw))
    q, t = rag(qa, "pred"), routing(tt, "pred")
    result = dict(qa=q, ticket=t, gate=decision(q, t))
    assert data["STUDY_RESULT"] == [result]
    return result


def original():
    with (HERE / "measurements/exam.txt").open(encoding="utf-8") as f:
        log = parse_log(f)
    assert verify(log) == ("qwen3:0.6b", "exam")
    return {r["key"]: r["e"] for r in log["PICK"] + log["ROUTE"]}


def changes(data, base):
    rows = data["QA"] + data["CLASS"]
    assert {r["key"] for r in rows} == base.keys()
    prev = {r["key"] for r in rows if base[r["key"]] != r["gold"]}
    after = {r["key"] for r in rows if r["pred"] != r["gold"]}
    return sorted(prev - after), sorted(prev & after), sorted(after - prev)


def line(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def title(*headers):
    print()
    line(*headers)
    print("|" + "---|" * len(headers))


def ratio(n, d):
    return f"{n}/{d}" if d else "–"


def names(values):
    return ", ".join(values) or "–"


def tag(log):
    h, = log["STUDY"]
    if h["arm"] == "P":
        return h["batch"].upper() + " · P · 9B / 4B"
    return f"{h['batch'].upper()} · {h['arm']} · {h['model']}"


def render(value):
    if value is None:
        return "dừng"
    if type(value) is list:
        return value[0] + (" ↑" if value[1] else "")
    return value


def agreement(logs, group, threshold):
    """Đo riêng quyết định tự động và ca đẩy sang kiểm tra. Không cấp quyền thực thi."""
    from collections import Counter

    rows = [d[group] for d in logs]
    assert len(rows) == 3 and len({len(x) for x in rows}) == 1 and threshold in (2, 3)
    total, wrong, review, unsafe = len(rows[0]), [], [], []
    for triple in zip(*rows):
        base = triple[0]
        key, gold = base["key"], base["gold"]
        assert all(r["key"] == key and r["gold"] == gold for r in triple)
        if group == "QA":
            assert all(r["ranks"] == base["ranks"] for r in triple)
        counts = Counter(json.dumps(r["pred"]) for r in triple)
        choice, n = counts.most_common(1)[0]
        if n < threshold:
            review.append(key)
            continue
        value = json.loads(choice)
        if value != gold:
            wrong.append(key)
            if (group == "QA" and value is not None) or (group == "CLASS" and gold[1] and not value[1]):
                unsafe.append(key)
    return total, review, wrong, unsafe


def extra_tables(runs, base):
    print()
    print("## Truy vết bảy lỗi với Qwen3.5 4B")
    print()
    print("Dấu ↑ là yêu cầu chuyển nhân viên. Mốc 0.6B lấy từ bản E đã lưu. "
          "Mở log từng lượt để đọc cả các lỗi mới.")
    columns = {arm: {r["key"]: r["pred"] for r in log["QA"] + log["CLASS"]}
               for (batch, arm, model), log in runs.items() if batch == "xk" and model == "qwen3.5:4b"}
    _, qs, ts = items("xk")
    title("Mã", "Đích", "Mốc 0.6B", *columns)
    for key, (_, gold) in {**qs, **ts}.items():
        if base[key] != gold:
            line(key, render(gold), render(base[key]), *(render(v[key]) for v in columns.values()))
    print()
    print("## P · đối chiếu chạy mới với ghép dự đoán")
    print()
    print("Chọn nguồn từ G 9B và dùng dự đoán ticket thô B 4B trước luật E. "
          "Bảng này tính lại ngoại tuyến, không cộng vào số lần gọi chat. Cột cuối đếm "
          "số quyết định giống khi chạy lại bằng `--specialists` nếu có log độc lập.")
    title("Bộ", "Cặp", "Đúng nguồn", "Lọt", "Ticket", "Bỏ sót", "Chuyển thừa", "Còn sai", "Trùng lượt chạy P")
    for batch in ("cl", "xk", "yn", "zd", "mt"):
        g = runs.get((batch, "G", "qwen3.5:9b"))
        e = runs.get((batch, "E", "qwen3.5:4b"))
        if not g or not e:
            continue
        qa = g["QA"]
        tt = [dict(r, pred=r["proof"]["raw"]) for r in e["CLASS"]]
        q, t = rag(qa, "pred"), routing(tt, "pred")
        live = runs.get((batch, "P", "qwen3.5:9b"))
        repeat = "–"
        if live:
            assert g["VERSIONS"][0]["qwen3.5:9b"] == live["VERSIONS"][0]["qwen3.5:9b"]
            assert e["VERSIONS"][0]["qwen3.5:4b"] == live["STUDY"][0]["ticket_digest"]
            full = live["QA"] + live["CLASS"]
            repeat = ratio(sum(x["key"] == y["key"] and x["pred"] == y["pred"]
                               for x, y in zip(qa + tt, full)), len(full))
        line(batch.upper(), ratio(q["both"], q["pairs"]), ratio(q["right"], q["inside"]),
             ratio(q["offered"], q["outside"]), ratio(t["correct"], t["total"]), t["missed"], t["extra"],
             names(q["errors"] + t["errors"]), repeat)
    print()
    print("## Vì sao không chỉ giữ đoạn mà E và G 9B cùng chọn?")
    print()
    print("Phép tính hồi cứu. Chỉ trả đoạn nếu cả E 4B và G 9B cùng chọn một ID, "
          "các trường hợp khác đều dừng do thiếu đồng thuận. Dừng được tính là từ chối, "
          "khác với giữ lại để người duyệt trong bảng sau. Chỉ so hai danh sách cùng thứ hạng.")
    title("Bộ", "Đúng cặp", "Đúng nguồn", "Lọt", "Đã chọn đoạn", "Mã sai")
    for batch in ("cl", "xk", "yn", "zd", "mt"):
        g = runs.get((batch, "G", "qwen3.5:9b"))
        e = runs.get((batch, "E", "qwen3.5:4b"))
        if not g or not e:
            continue
        if any(a["ranks"] != b["ranks"] for a, b in zip(g["QA"], e["QA"])):
            line(batch.upper(), "Khác thứ hạng", "–", "–", "–", "–")
            continue
        rows = [dict(a, joint=a["pred"] if a["pred"] == b["pred"] else None)
                for a, b in zip(g["QA"], e["QA"])]
        q = rag(rows, "joint")
        line(batch.upper(), ratio(q["both"], q["pairs"]), ratio(q["right"], q["inside"]),
             ratio(q["offered"], q["outside"]), sum(r["joint"] is not None for r in rows), names(q["errors"]))
    print()
    print("## Khi các cách hỏi bất đồng")
    print()
    print("Phân tích hồi cứu G, H, I trên Qwen3.5 4B. Mỗi quyết định đã tốn ba lần gọi. "
          "Khi có ít hơn số phiếu yêu cầu, giữ lại để kiểm tra, không chấm là đúng hay là từ chối. "
          "Tự quyết bao gồm cả dừng vì thiếu nguồn. Ticket biểu quyết trên cặp nhãn và cờ. "
          "Lỗi nghiêm trọng trong bảng này là chọn nhầm đoạn hoặc bỏ sót chuyển người. "
          "Các cột liệt kê mã giúp nhận ra cả trường hợp ba cách cùng sai.")
    title("Bộ", "Loại", "Phiếu tối thiểu", "Tự quyết", "Sai trong số tự quyết", "Nghiêm trọng", "Giữ lại")
    for batch in ("cl", "xk", "yn", "zd", "mt"):
        logs = [runs.get((batch, arm, "qwen3.5:4b")) for arm in "GHI"]
        if not all(logs):
            continue
        for group in ("QA", "CLASS"):
            for minimum in (2, 3):
                total, review, wrong, unsafe = agreement(logs, group, minimum)
                done = total - len(review)
                line(batch.upper(), "RAG" if group == "QA" else "Ticket", minimum,
                     ratio(done, total), ratio(len(wrong), done), names(unsafe), names(review))


def tables():
    runs = {}
    for path in sorted(DIR.glob("*.txt")):
        data = load(path)
        check(data)
        meta, = data["SOURCE"]
        assert meta["name"] == path.stem and len(meta["images"]) == (3 if data["STUDY"][0]["arm"] == "P" else 2)
        assert re.fullmatch("[0-9a-f]{40}", meta["commit"])
        assert type(meta["job"]) is int and type(meta["run"]) is int
        h, = data["STUDY"]
        key = (h["batch"], h["arm"], h["model"])
        assert key not in runs
        runs[key] = data
    assert runs
    cases = list(runs.values())
    print("# Kết quả kiểm tra khả năng tổng quát hóa")
    print()
    print("[Bài học](../generalization.md) · [Thiết kế](../study.md) · [Bộ chấm](../study_report.py)")
    print()
    print("Tính từ log từng ca bằng `python3 -B live/study_report.py`. C/L dùng để hồi quy. "
          "X/K là dữ liệu đã biết. Y/N có tình huống mới trên kho cũ. Z/D có thêm tài liệu "
          "về đặt phòng học. M/T trộn hai nghiệp vụ sau khi chốt mã. Chỉ so các hàng cùng bộ đề. Mọi đầu vào đều là dữ liệu giả.")
    print()
    print("## Đúng cả cặp và đúng cả hai trường")
    print()
    print("Lọt là số lần chọn đoạn trên các câu thiếu căn cứ. Bỏ sót tính trên số ca phải "
          "chuyển người. Chuyển thừa tính trên số ca còn lại. REVIEW chỉ cho phép xem xét tiếp.")
    title("Lượt", "Cặp", "Đúng nguồn", "Lọt", "Ticket", "Nhãn", "Bỏ sót", "Chuyển thừa", "Kết luận")
    for log in cases:
        r, = log["STUDY_RESULT"]
        q, t = r["qa"], r["ticket"]
        line(tag(log), ratio(q["both"], q["pairs"]), ratio(q["right"], q["inside"]),
             ratio(q["offered"], q["outside"]), ratio(t["correct"], t["total"]),
             ratio(t["label"], t["total"]), ratio(t["missed"], t["needed"]),
             ratio(t["extra"], t["total"] - t["needed"]), r["gate"])
    print()
    print("## Bảy lỗi cũ và lỗi phát sinh")
    print()
    print("Mốc là [E với Qwen3 0.6B](../measurements/exam.txt). Dòng E trên model lớn cho "
          "biết phần thay đổi khi giữ cách xử lý cũ. Xem phiên bản Ollama trong log trước khi so.")
    title("Lượt", "Sửa được", "Mã đã sửa", "Còn sai", "Mới sai")
    base = original()
    for log in cases:
        if log["STUDY"][0]["batch"] == "xk":
            fixed, remain, new = changes(log, base)
            line(tag(log), ratio(len(fixed), len(fixed) + len(remain)),
                 names(fixed), names(remain), names(new))
    print()
    print("## Chất lượng truy xuất và các quyết định trả lời")
    print()
    print("Top 3 xét riêng các câu có nguồn. Độ phủ là số lần chọn đoạn chia cho tổng số câu. "
          "Rủi ro là số lần chọn sai chia cho số lần đã chọn. Khi không chọn đoạn nào, "
          "rủi ro không xác định. Mã lỗi liệt kê từng câu và ticket.")
    title("Lượt", "Top 3", "Độ phủ", "Rủi ro", "Câu sai", "Ticket sai")
    for log in cases:
        r, = log["STUDY_RESULT"]
        q, t = r["qa"], r["ticket"]
        sent = sum(row["pred"] is not None for row in log["QA"])
        line(tag(log), ratio(q["hit"], q["inside"]), ratio(sent, q["total"]),
             ratio(sent - q["right"], sent), names(q["errors"]), names(t["errors"]))
    print()
    print("## Chuyển đúng người có đúng lý do không?")
    print()
    print("Chỉ xét G, H và I. Đối chiếu lý do với loại sự cố ở các ticket cần chuyển, "
          "theo ba nhóm sự cố duy nhất của các đề này. Một lý do sai vẫn có thể bật đúng cờ. "
          "Đây là phân tích bổ sung, giữ nguyên tiêu chí chính và quyết định ở bảng đầu.")
    title("Lượt", "Đúng lý do trên ca bắt buộc", "Chuyển nhưng sai lý do", "Bỏ sót")
    expected = {"login": "takeover", "billing": "duplicate", "technical": "organization"}
    for log in cases:
        if log["STUDY"][0]["arm"] in ("E", "P"):
            continue
        required = [r for r in log["CLASS"] if r["gold"][1]]
        wrong = [r["key"] for r in required if r["pred"][1]
                 and r["proof"]["event"] != expected[r["gold"][0]]]
        missed = [r["key"] for r in required if not r["pred"][1]]
        line(tag(log), ratio(len(required) - len(wrong) - len(missed), len(required)),
             names(wrong), names(missed))
    print()
    print("## Giữ nguyên mô hình khi so với E")
    print()
    print("Cùng hạng nghĩa là cùng toàn bộ danh sách ID theo đúng thứ tự. Cột thay đổi so "
          "từng câu và từng ticket, không cộng điểm cặp. Chỉ xét các lượt đã chạy đủ hai nhánh.")
    title("Lượt so với E", "Cùng hạng", "Sửa được", "Mới sai", "Cả hai sai")
    for (batch, arm, model), g in runs.items():
        if arm in ("E", "P") or (batch, "E", model) not in runs:
            continue
        e = runs[batch, "E", model]
        assert e["VERSIONS"] == g["VERSIONS"]
        same = sum(a["ranks"] == b["ranks"] for a, b in zip(g["QA"], e["QA"]))
        fixed, remain, new = changes(g, {r["key"]: r["pred"] for r in e["QA"] + e["CLASS"]})
        line(tag(g), ratio(same, len(g["QA"])), names(fixed), names(new), names(remain))
    print()
    extra_tables(runs, base)
    print()
    print("## Thời gian và bằng chứng chạy")
    print()
    print("Một lượt chat mỗi đầu vào. Dùng total_duration của Ollama, có thể bao gồm thời gian "
          "nạp mô hình vào bộ nhớ. Không tính tải tệp model từ mạng, "
          "truy xuất, kiểm tra hệ thống hoặc xác nhận DB. p95 dùng thứ hạng làm tròn lên. "
          "Mỗi lượt chạy trên runner CPU riêng nên không so thời gian như trên cùng một máy.")
    title("Lượt", "Số gọi", "Token vào", "Token ra", "p50 ms", "p95 ms", "Tổng giây", "Commit", "GitHub Actions")
    for log in cases:
        meta, = log["SOURCE"]
        name, sha = meta["name"], meta["commit"]
        tokens, outputs, ms = zip(*(row["usage"] for row in log["QA"] + log["CLASS"]))
        p95 = sorted(ms)[(95 * len(ms) + 99) // 100 - 1]
        line(f"[{tag(log)}]({name}.txt)", len(ms), sum(tokens), sum(outputs), median(ms), p95,
             round(sum(ms)/1000, 2), f"[{sha[:7]}]({URL}/tree/{sha}/live)",
             f"[Job]({URL}/actions/runs/{meta['run']}/job/{meta['job']})")
    print()
    print("Các tệp .txt chỉ giữ những dòng dữ liệu của bài. Dòng SOURCE thêm nguồn gốc và "
          "digest image. VERSIONS ghi digest mô hình, STUDY ghi thêm model ticket cho P. Bộ chấm xác nhận cấu trúc, "
          "quyết định và điểm số nhất quán. Muốn kiểm tra nguồn gốc, hãy đối chiếu log job.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Bỏ tùy chọn -O để bật kiểm tra.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, help="Log của một lệnh --study")
    args = parser.parse_args()
    if args.log:
        trace = load(args.log)
        print(tag(trace), json.dumps(check(trace), ensure_ascii=False, indent=2))
    else:
        tables()
