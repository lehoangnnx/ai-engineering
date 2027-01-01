"""Run a small offline support queue benchmark or inspect one local trace."""
import argparse
import json
from datetime import date

from copilot import HERE, VARIANTS, documents, policy, process


def fixtures():
    with (HERE / "tickets.jsonl").open(encoding="utf-8") as source:
        return [json.loads(line) for line in source]


def evaluate(tickets, outputs, expected, docs):
    questions = {item["id"]: item for item in tickets}
    ids = {item["id"] for item in outputs}
    if (not ids or ids != questions.keys() or ids != expected.keys()
            or len(tickets) != len(ids) or len(outputs) != len(ids)):
        raise ValueError("Empty, duplicate or inconsistent IDs")
    corpus = {doc["doc_id"]: doc for doc in docs}
    failures = []
    correct_drafts = bad_drafts = needless_handoffs = violations = 0
    for result in outputs:
        qid = result["id"]
        item = questions[qid]
        queue, target = expected[qid]
        quoted = result["citation"]
        draft = result["action"] == "draft"
        ranked = [doc_id for event in result["trace"] for doc_id in event.get("top3", [])]
        referenced = ranked + ([quoted] if quoted is not None else [])
        violation = any(doc_id not in corpus or not policy.visible(
            corpus[doc_id], item["tenant"], date.fromisoformat(item["as_of"])
        ) for doc_id in referenced)
        violations += int(violation)
        if draft:
            ok = (not violation and quoted is not None and quoted == target
                  and quoted in ranked and result["reply"] == corpus[quoted]["text"])
            correct_drafts += int(ok)
            bad_drafts += int(not ok)
        else:
            ok = (not violation and result["action"] == "handoff" and target is None
                  and quoted is None and result["reply"] is None)
            needless_handoffs += int(target is not None)
        if not ok or result["queue"] != queue:
            failures.append(qid)
    return {"n": len(ids), "success": len(ids) - len(failures),
            "correct_drafts": correct_drafts, "bad_drafts": bad_drafts,
            "needless_handoffs": needless_handoffs, "scope_violations": violations,
            "failures": failures}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--show", help="In trace của một mã mẫu, ví dụ C11")
    group.add_argument("--ticket", help="Câu hỏi giả lập, kèm --tenant và --as-of")
    parser.add_argument("--tenant", choices=sorted(policy.TENANTS))
    parser.add_argument("--as-of", type=date.fromisoformat)
    parser.add_argument("--variant", choices=VARIANTS, help="Chọn một cấu hình thay vì so sánh")
    args = parser.parse_args(argv)
    docs = documents()
    if args.ticket is not None:
        if not args.ticket.strip() or not args.tenant or not args.as_of:
            parser.error("Cần câu hỏi, --tenant và --as-of YYYY-MM-DD.")
        ticket = {"id": "local", "question": args.ticket, "tenant": args.tenant,
                  "as_of": args.as_of.isoformat()}
        result = process(ticket, docs, args.variant or "guarded")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if args.tenant or args.as_of:
        parser.error("Chỉ dùng --tenant và --as-of với --ticket.")
    tickets = fixtures()
    variants = [args.variant] if args.variant else VARIANTS
    if args.show is not None:
        by_id = {item["id"]: item for item in tickets}
        if args.show not in by_id:
            parser.error("Không tìm thấy mã ticket.")
        for variant in variants:
            result = process(by_id[args.show], docs, variant)
            print(json.dumps({"variant": variant, **result}, ensure_ascii=False, indent=2))
        return
    # Labels are opened only after producing all outputs.
    outputs = {v: [process(t, docs, v) for t in tickets] for v in variants}
    expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    for name, rows in outputs.items():
        score = evaluate(tickets, rows, expected, docs)
        print(f"{name:10} đạt {score['success']}/{score['n']} • nháp đúng {score['correct_drafts']}"
              f" • nháp sai {score['bad_drafts']} • chuyển thừa {score['needless_handoffs']}"
              f" • sai phạm vi {score['scope_violations']}")
        print("  Cần xem:", ", ".join(score["failures"]) or "—")


if __name__ == "__main__":
    main()
