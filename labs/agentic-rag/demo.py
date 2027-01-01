"""So sánh truy xuất cố định và thích ứng cho câu hỏi về hạn đổi trả."""
import argparse
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
MODES = ("one", "fixed", "fixed_stop", "by_name", "adaptive")
PAGE_SIZE = 2


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def load():
    return json.loads(read("corpus.json")), [
        json.loads(line) for line in read("queries.jsonl").splitlines()
    ]


def words(text):
    return set(re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold()))


def retrieve(corpus, q, action):
    """Cổng đọc duy nhất. tenant và number đến từ ứng dụng đã xác thực."""
    kind, value, page = action
    allowed = [doc for doc in corpus if doc["kind"] != "order" or
               (doc["tenant"] == q["tenant"] and doc["number"] == q["number"])]
    if kind == "order":
        return [d for d in allowed if d["kind"] == "order"][:PAGE_SIZE]
    policies = [d for d in allowed if d["kind"] != "order"]
    if kind == "code":
        return [d for d in policies if d["id"] == value][:PAGE_SIZE]
    if kind not in ("all", "policies"):
        raise ValueError("Kiểu tìm kiếm không hợp lệ")

    # Jaccard trên tập từ tiêu đề. Hòa điểm thì ưu tiên ID nhỏ theo từ điển.
    targets = policies if kind == "policies" else allowed
    tokens = words(value)
    ranked = []
    for doc in targets:
        title = doc["name"]
        if doc["kind"] == "order":
            title = f"Đơn {doc['number']} {title}"
        fields = words(title)
        overlap = len(tokens & fields)
        if overlap:
            ranked.append((overlap / len(tokens | fields), doc))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return [doc for _, doc in ranked[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]]


@dataclass(frozen=True)
class Result:
    decision: str
    explanation: str
    citations: tuple = ()
    missing_code: str = ""


def assess(seen, as_of):
    """Chỉ suy luận trên tài liệu đã lấy. Không được đọc kho hoặc đáp án."""
    orders = [d for d in seen.values() if d["kind"] == "order"]
    if len(orders) != 1:
        return Result("abstain", "Chưa xác minh được đúng một đơn hàng.")
    order = orders[0]
    if not order["bought"]:
        return Result("abstain", "Thiếu ngày mua.")
    bought = date.fromisoformat(order["bought"])
    elapsed = (date.fromisoformat(as_of) - bought).days
    if elapsed < 0:
        return Result("abstain", "Ngày hỏi sớm hơn ngày mua.")
    refs = [order["id"]]
    if order.get("no_return"):
        return Result("excluded", "Đơn ghi rõ không nhận đổi trả.", tuple(refs))

    # Theo chuỗi tham chiếu có sẵn. Chỉ planner mới có quyền gọi tìm kiếm.
    code = order["code"]
    while True:
        if code in refs:
            return Result("abstain", "Các mã chính sách tham chiếu vòng.")
        if code not in seen:
            return Result("abstain", f"Thiếu hồ sơ chính sách {code}.", missing_code=code)
        card = seen[code]
        if card["kind"] != "redirect":
            break
        refs.append(code)
        code = card["target"]

    versions = [v for v in card["versions"]
                if date.fromisoformat(v["start"]) <= bought
                and (not v["end"] or bought <= date.fromisoformat(v["end"]))]
    if len(versions) != 1:
        return Result("abstain", f"Có {len(versions)} phiên bản hiệu lực ngày {bought}.")
    rule = versions[0]
    days = rule["days"]
    eligible = elapsed <= days
    decision = "eligible" if eligible else "late"
    conclusion = "Còn hạn" if eligible else "Quá hạn"
    reason = f"{conclusion}. Mua ngày {bought}, đã qua {elapsed} ngày, giới hạn {days} ngày."
    return Result(decision, reason, tuple(refs + [rule["id"]]))


def describe(doc):
    if doc["kind"] == "order":
        return f"{doc['id']} mua={doc['bought']} mã={doc.get('code', 'không đổi trả')}"
    if doc["kind"] == "redirect":
        return f"{doc['id']} → {doc['target']}"
    return doc["id"] + " [" + ", ".join(v["id"] for v in doc["versions"]) + "]"


def run(corpus, q, mode, budget=2):
    """Giữ cố định cách xét bằng chứng. Thay truy vấn và điều kiện dừng."""
    if mode not in MODES or not 1 <= budget <= 5:
        raise ValueError("Cần chiến lược hợp lệ và ngân sách từ 1 đến 5")
    seen, trace = {}, []
    action = (("all", q["number"] + " " + q["question"], 0)
              if mode == "one" else ("order", q["number"], 0))

    for step in range(budget):
        hits = retrieve(corpus, q, action)
        seen.update((d["id"], d) for d in hits)
        result = assess(seen, q["as_of"])
        trace.append((action, [describe(d) for d in hits], result.explanation))
        if mode == "one":
            return result, trace, "hết kế hoạch"

        # Ba cách dùng cùng điều kiện dừng. fixed luôn đọc hết kế hoạch.
        if mode != "fixed":
            if not result.missing_code:
                stop = "không đủ căn cứ" if result.decision == "abstain" else "đủ căn cứ"
                return result, trace, stop
            if not hits:
                stop = "tra mã không thấy" if mode == "adaptive" else "không còn kết quả"
                return result, trace, stop

        # Sau lần đọc đơn (step=0), truy vấn văn bản bắt đầu ở trang 0.
        if mode == "adaptive":
            action = ("code", result.missing_code, 0)
        elif mode == "by_name":
            order = next(d for d in seen.values() if d["kind"] == "order")
            action = ("policies", "đổi trả " + order["name"], step)
        else:
            action = ("policies", "đổi trả " + q["question"], step)

    return result, trace, "hết kế hoạch" if mode == "fixed" else "hết ngân sách"


def score(runs, gold):
    """Chấm quyết định độc lập với tập ID trích dẫn của các câu đã trả lời."""
    answered = correct = cited = abstained_ok = needed = calls = docs = 0
    misses = []
    for key, (result, trace, _) in runs.items():
        expected, sources = gold[key]
        correct += result.decision == expected
        calls += len(trace)
        docs += sum(len(hits) for _, hits, _ in trace)
        needed += expected == "abstain"
        if result.decision == "abstain":
            abstained_ok += expected == "abstain"
        else:
            answered += 1
            cited += bool(sources) and set(result.citations) == set(sources)
        if result.decision != expected or set(result.citations) != set(sources):
            misses.append(key)
    return {"correct": correct, "total": len(runs), "answered": answered,
            "cited": cited, "abstained_ok": abstained_ok, "needed": needed,
            "calls": calls, "docs": docs, "misses": misses}


def main():
    corpus, questions = load()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, choices=range(1, 6), default=2,
                        help="Trần số lần truy xuất cho mỗi câu")
    parser.add_argument("--show", choices=[q["id"] for q in questions],
                        help="Xem từng bước của một câu, vẫn chấm cả bộ")
    args = parser.parse_args()
    all_runs = {mode: {q["id"]: run(corpus, q, mode, args.budget)
                       for q in questions} for mode in MODES}
    gold = json.loads(read("gold.json"))  # Chỉ đọc sau khi đã tạo mọi dự đoán.
    print("Cách       Quyết định   Đúng nguồn   Từ chối đúng   Lượt gọi   Hồ sơ   Ca sai")
    for mode, runs in all_runs.items():
        s = score(runs, gold)
        citations = f"{s['cited']}/{s['answered']}" if s["answered"] else "N/A"
        print(f"{mode:<10} {s['correct']:>2}/{s['total']:<9} {citations:<12} "
              f"{s['abstained_ok']}/{s['needed']:<12} {s['calls']:<10} {s['docs']:<7} "
              f"{', '.join(s['misses']) or '—'}")
    if args.show:
        q = next(q for q in questions if q["id"] == args.show)
        print(f"\n{q['id']} · {q['tenant']} · {q['number']} · {q['as_of']} · {q['question']}")
        for mode in MODES:
            result, trace, stop = all_runs[mode][args.show]
            print(f"\n{mode}")
            for i, ((kind, query, page), hits, observation) in enumerate(trace, 1):
                print(f"  {i}. {kind}({query!r}, trang {page+1}) → {', '.join(hits) or '∅'}")
                print(f"     {observation}")
            print(f"  {result.decision} · nguồn {', '.join(result.citations) or '—'} · {stop}")


if __name__ == "__main__":
    main()
