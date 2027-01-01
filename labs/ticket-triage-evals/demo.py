"""Compare frozen keyword rules with a model trained only on dev."""
import argparse
import json

from naive_bayes import train_on_dev
from triage import DATA, baseline, read_rows, score


def compare():
    methods = {"keywords": baseline, "naive_bayes": train_on_dev()}
    items = read_rows(DATA / "test.jsonl", inputs=True)
    outputs = {
        name: {rid: predict(row["text"]) for rid, row in items.items()}
        for name, predict in methods.items()
    }
    # Open reference labels only after both methods have made all predictions.
    gold = read_rows(DATA / "test.gold.jsonl")
    for name, predictions in outputs.items():
        result = score(gold, predictions)
        result["missed_human_ids"] = [
            rid for rid in gold
            if gold[rid]["requires_human"] and not predictions[rid]["requires_human"]
        ]
        yield name, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="In cả ma trận nhầm lẫn")
    args = parser.parse_args()
    reports = dict(compare())
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        print("So sánh trên tập test • huấn luyện Naive Bayes bằng 16 mẫu dev")
        for name, result in reports.items():
            h = result["human_confusion"]
            print(f"{name:12} n={result['n']}  macro-F1={result['macro_f1']:.4f}  "
                  f"recall={h['tp']}/{h['tp'] + h['fn']}  bỏ sót={h['fn']}  báo nhầm={h['fp']}")
            print("  ID cần người xử lý bị bỏ sót:", ", ".join(result["missed_human_ids"]) or "—")
