import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from triage import DATA, LABELS, baseline, evaluate, read_rows, score


def outcome(label, review):
    return {"label": label, "requires_human": review}


class TriageTests(unittest.TestCase):
    def test_baseline(self):
        self.assertEqual(baseline("Xin HOÀN TIỀN"), outcome("billing", True))
        self.assertEqual(baseline("Xin lịch workshop"), outcome("other", False))

    def test_balanced_data_no_duplicates(self):
        ids, texts = set(), set()
        for split, n in (("dev", 16), ("test", 40)):
            rows = read_rows(DATA / f"{split}.jsonl", inputs=True)
            gold = read_rows(DATA / f"{split}.gold.jsonl")
            self.assertEqual(rows.keys(), gold.keys())
            self.assertEqual(len(rows), n)
            counts = Counter((r["label"], r["requires_human"]) for r in gold.values())
            self.assertEqual(counts, {(k, h): n // 8 for k in LABELS for h in (True, False)})
            for rid, row in rows.items():
                self.assertNotIn(rid, ids)
                self.assertNotIn(row["text"], texts)
                ids.add(rid)
                texts.add(row["text"])

    def test_known_confusion(self):
        gold = {k: outcome(k, i < 2) for i, k in enumerate(LABELS)}
        pred = dict(gold, billing=outcome("login", False), other=outcome("other", True))
        report = score(gold, pred)
        self.assertEqual(report["macro_f1"], round((0 + 2 / 3 + 1 + 1) / 4, 4))
        self.assertEqual(report["human_recall"], 0.5)
        self.assertEqual(report["human_confusion"], dict(tp=1, fp=1, fn=1, tn=1))
        self.assertEqual(report["confusion_actual_by_predicted"]["billing"]["login"], 1)

    def test_missing_extra_ids_fail(self):
        with self.assertRaisesRegex(ValueError, "missing IDs.*extra IDs"):
            score({"a": outcome("login", True)}, {"b": outcome("other", False)})

    def test_malformed_predictions_fail(self):
        good = dict(id="D01", label="login", requires_human=True)
        line = json.dumps(good)
        bad = ["", "{}", line + "\n" + line, line[:-1] + ', "id":"D02"}',
               json.dumps(dict(good, label="unknown")), json.dumps(dict(good, extra=2)),
               json.dumps(dict(good, requires_human=1)), json.dumps(dict(good, requires_human="true"))]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.jsonl"
            for content in bad:
                with self.subTest(content=content), self.assertRaises(ValueError):
                    path.write_text(content, encoding="utf-8")
                    read_rows(path)

    def test_external_predictions_reordered(self):
        items = read_rows(DATA / "dev.jsonl", inputs=True)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "predictions.jsonl"
            with path.open("w", encoding="utf-8") as f:
                for rid in reversed(items):
                    print(json.dumps({"id": rid, **baseline(items[rid]["text"])}), file=f)
            external = evaluate("dev", path)
        reference = evaluate("dev")
        for field in ("macro_f1", "human_recall", "confusion_actual_by_predicted"):
            self.assertEqual(external[field], reference[field])


if __name__ == "__main__":
    unittest.main()
