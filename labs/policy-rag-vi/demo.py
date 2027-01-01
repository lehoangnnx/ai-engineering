"""Evaluate BM25 with and without the refusal rule. JSONL predictions on request."""
import argparse
from datetime import date
import json
from pathlib import Path

from policy import DECLINE, answer, retrieve, visible

DATA = Path(__file__).resolve().parent / "data"


def load(name, key="id"):
    result = {}
    with (DATA / (name + ".jsonl")).open(encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            if row[key] in result:
                raise ValueError(f"Duplicate {key}")
            result[row[key]] = row
    return result


def predict(docs, questions, gated):
    for item in questions.values():
        ranking = retrieve(docs.values(), item)
        yield answer(item, ranking) if gated else answer(item, ranking, 0, 0)


def evaluate(docs, questions, predictions, gold):
    if questions.keys() != gold.keys() or len(predictions) != len(questions):
        raise ValueError("Inconsistent input or output IDs")
    seen = set()
    supported = hits = declines = good_declines = cited = violations = 0
    errors = []
    for result in predictions:
        qid = result["id"]
        if qid in seen or qid not in questions:
            raise ValueError("Duplicate or unknown ID")
        seen.add(qid)
        question = questions[qid]
        target = gold[qid]["gold_doc_id"]
        top = result["top3"]
        citation = result["citation"]
        declined = result["abstain"]
        if (len(top) > 3 or len(set(top)) != len(top) or type(declined) is not bool
                or (declined and (citation is not None or result["answer"] != DECLINE))
                or (not declined and citation not in top)):
            raise ValueError(f"Bad prediction for {qid}")
        invalid = any(doc_id not in docs or
                      not visible(docs[doc_id], question["tenant"], date.fromisoformat(question["as_of"]))
                      for doc_id in top)
        supported += int(target is not None)
        violations += int(invalid)
        hits += int(target is not None and target in top and not invalid)
        declines += int(declined)
        correct_decline = declined and target is None and not invalid
        good_declines += int(correct_decline)
        correct_doc = (not invalid and not declined and target is not None and citation == target
                       and result["answer"] == docs[target]["text"])
        cited += int(correct_doc)
        if not (correct_decline or correct_doc):
            errors.append(qid)
    n = len(questions)
    return {"Hit@3": (hits, supported), "trích đúng / đã trả lời": (cited, n - declines),
            "trích đúng / có nguồn": (cited, supported), "recall từ chối": (good_declines, n - supported),
            "precision từ chối": (good_declines, declines), "vi phạm phạm vi": (violations, n)}, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--jsonl", action="store_true", help="Chỉ in dự đoán của bản có ngưỡng")
    args = parser.parse_args()
    docs = load("policies", "doc_id")
    questions = load(args.split)
    gated = list(predict(docs, questions, True))
    if args.jsonl:
        for result in gated:
            print(json.dumps(result, ensure_ascii=False))
        return
    ungated = list(predict(docs, questions, False))
    gold = load(args.split + ".gold")
    for name, outputs in [("BM25", ungated), ("BM25 + ngưỡng", gated)]:
        print(f"{name} • {args.split} • {len(outputs)} câu")
        scores, errors = evaluate(docs, questions, outputs, gold)
        for label, (num, den) in scores.items():
            print(" ", label, f"{num}/{den}" if den else "N/A")
        print("  Câu sai hoặc bỏ lỡ:", ", ".join(errors) or "—")


if __name__ == "__main__":
    main()
