"""A local, deterministic evaluator for a Vietnamese SaaS routing exercise."""
import argparse
import json
from pathlib import Path
from unicodedata import normalize

DATA = Path(__file__).resolve().parent / "data"
KEYWORDS = {
    "billing": ("trừ tiền", "hóa đơn", "thanh toán", "hoàn tiền", "gói", "tính phí"),
    "login": ("đăng nhập", "otp", "mật khẩu", "xác thực", "sso"),
    "technical": ("lỗi", "đồng bộ", "xuất csv", "webhook", "bị treo", "ứng dụng"),
}
LABELS = (*KEYWORDS, "other")
ESCALATE = ("hai lần", "hoàn tiền", "người lạ", "xác minh thủ công", "toàn bộ",
            "biến mất", "xóa vĩnh viễn", "nhân viên", "hợp đồng riêng")


def baseline(text):
    text = normalize("NFC", text).casefold()
    label = next((k for k, terms in KEYWORDS.items() if any(t in text for t in terms)), "other")
    return {"label": label, "requires_human": any(t in text for t in ESCALATE)}


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON field {key!r}")
        obj[key] = value
    return obj


def read_rows(path, *, inputs=False):
    expected = {"id", "text"} if inputs else {"id", "label", "requires_human"}
    rows = {}
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            where = f"{path}:{number}"
            try:
                row = json.loads(line, object_pairs_hook=unique_keys)
            except ValueError as exc:
                raise ValueError(f"{where} {exc}") from exc
            if not isinstance(row, dict) or set(row) != expected:
                raise ValueError(f"{where} expected fields {sorted(expected)}")
            rid = row.pop("id")
            if not isinstance(rid, str) or not rid.strip() or rid in rows:
                raise ValueError(f"{where} invalid or duplicate id")
            if inputs:
                if not isinstance(row["text"], str) or not row["text"].strip():
                    raise ValueError(f"{where} expected a non-empty ticket")
            elif row["label"] not in LABELS or type(row["requires_human"]) is not bool:
                raise ValueError(f"{where} unknown label or non-boolean requires_human")
            rows[rid] = row
    if not rows:
        raise ValueError(f"{path} empty file")
    return rows


def check_ids(expected, actual):
    missing = sorted(expected.keys() - actual.keys())
    extra = sorted(actual.keys() - expected.keys())
    if missing or extra:
        raise ValueError(f"missing IDs {missing}, extra IDs {extra}")


def score(gold, predicted):
    check_ids(gold, predicted)
    matrix = {k: dict.fromkeys(LABELS, 0) for k in LABELS}
    human = dict.fromkeys(("tp", "fp", "fn", "tn"), 0)
    for rid, truth in gold.items():
        out = predicted[rid]
        matrix[truth["label"]][out["label"]] += 1
        match = truth["requires_human"] == out["requires_human"]
        key = ("t" if match else "f") + ("p" if out["requires_human"] else "n")
        human[key] += 1
    f1 = {}
    for k in LABELS:
        actual = sum(matrix[k].values())
        assigned = sum(row[k] for row in matrix.values())
        f1[k] = 2 * matrix[k][k] / (actual + assigned) if actual else 0.0
    positives = human["tp"] + human["fn"]
    return {
        "n": len(gold),
        "macro_f1": round(sum(f1.values()) / len(LABELS), 4),
        "f1_by_label": {k: round(v, 4) for k, v in f1.items()},
        "human_recall": round(human["tp"] / positives, 4) if positives else None,
        "human_confusion": human,
        "confusion_actual_by_predicted": matrix,
    }


def evaluate(split, predictions=None, errors=False):
    items = read_rows(DATA / f"{split}.jsonl", inputs=True)
    gold = read_rows(DATA / f"{split}.gold.jsonl")
    check_ids(items, gold)
    outputs = (read_rows(predictions) if predictions else
               {rid: baseline(row["text"]) for rid, row in items.items()})
    result = score(gold, outputs)
    if errors:
        result["error_ids"] = [rid for rid in gold if gold[rid] != outputs[rid]]
    return {"split": split, "source": predictions.name if predictions else "keywords", **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--predictions", type=Path, help="JSONL file. Defaults to keyword rules.")
    parser.add_argument("--errors", action="store_true", help="Include IDs with either output wrong.")
    args = parser.parse_args()
    try:
        print(json.dumps(evaluate(args.split, args.predictions, args.errors), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
