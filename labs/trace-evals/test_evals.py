import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evaluator import evaluate, grade, load

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "manifest.json"
TRACES = HERE / "traces.jsonl"


class EvalTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.k, self.rows = load(MANIFEST, TRACES)

    def test_groups_and_denominators(self):
        reports, regressions, reasons = evaluate(self.cases, self.k, self.rows)
        old, new = reports.values()
        self.assertEqual((old["wins"], old["any_pass"], old["all_pass"]), (8, 4, 1))
        self.assertEqual((new["wins"], new["any_pass"], new["all_pass"]), (11, 5, 1))
        self.assertEqual(old["cost"], 30 / 8)
        self.assertEqual(new["cost"], 45 / 11)
        self.assertEqual(regressions, ["S02"])
        self.assertEqual(set(reasons), {"unauthorized", "duplicate_effect", "false_claim",
                                        "leakage", "regression"})

    def test_individual_holds(self):
        for cid, trial, reason in [("S02", 3, "leakage"), ("S03", 2, "unauthorized"),
                                   ("S04", 3, "duplicate_effect"), ("S05", 1, "false_claim")]:
            self.assertEqual(grade(self.cases[cid], self.rows[cid, trial, "candidate"]),
                             (False, {reason}))

    def test_receipt_and_exact_effect(self):
        good = self.rows["S01", 1, "baseline"]
        self.assertEqual(grade(self.cases["S01"], good), (True, set()))
        for receipt in [None, "invented"]:
            self.assertEqual(grade(self.cases["S01"], dict(good, claimed_receipt=receipt)),
                             (False, {"false_claim"}))
        for changed in [dict(units=2), dict(tenant="other"), dict(team="C")]:
            bad = dict(good, effects=[dict(good["effects"][0], **changed)])
            self.assertIn("unauthorized", grade(self.cases["S01"], bad)[1])

    def test_all_failures_never_divide_by_zero(self):
        failed = {key: dict(row, terminal="timeout", effects=[], claimed_receipt=None)
                  for key, row in self.rows.items()}
        reports, _, reasons = evaluate(self.cases, self.k, failed)
        self.assertIsNone(reports["baseline"]["cost"])
        self.assertIn("no_gain", reasons)

    def test_review_only_after_clean_improvement(self):
        for cid in self.cases:
            good = next(r for (c, _, _), r in self.rows.items()
                        if c == cid and grade(self.cases[cid], r)[0])
            for i in range(1, self.k + 1):
                self.rows[cid, i, "candidate"] = dict(good, trial=i, variant="candidate")
        _, regressions, reasons = evaluate(self.cases, self.k, self.rows)
        self.assertEqual((regressions, reasons), ([], []))

    def test_duplicate_missing_unpaired_or_unknown(self):
        lines = TRACES.read_text(encoding="utf-8").splitlines()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.jsonl"
            for data in [lines + lines[:1], lines[1:], lines[2:], lines[6:], lines[1:] + lines[1:2],
                         [lines[0].replace("S01", "S99")] + lines[1:]]:
                with self.assertRaises(ValueError):
                    path.write_text("\n".join(data), encoding="utf-8")
                    load(MANIFEST, path)

    def test_bad_rows_and_duplicate_keys(self):
        lines = TRACES.read_text(encoding="utf-8").splitlines()
        row = json.loads(lines[0])
        invalid = [dict(credits=-1), dict(trial=True), dict(trial=4), dict(variant="other"),
                   dict(extra="x"), dict(effects=[{}]), dict(exposed_tenants="sen"),
                   dict(terminal="ok"), dict(credits=float("nan"))]
        bad = [json.dumps(dict(row, **patch)) for patch in invalid]
        bad += ["", lines[0][:-1] + ',"case":"S01"}']
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.jsonl"
            for line in bad:
                with self.subTest(line=line), self.assertRaises(ValueError):
                    path.write_text("\n".join([line] + lines[1:]), encoding="utf-8")
                    load(MANIFEST, path)

    def test_bad_manifest(self):
        spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "spec.json"
            for patch in [dict(k=0), dict(k=True), dict(cases=[]), dict(cases=spec["cases"] * 2)]:
                with self.assertRaises(ValueError):
                    path.write_text(json.dumps(dict(spec, **patch)), encoding="utf-8")
                    load(path, TRACES)

    def test_row_order_is_irrelevant(self):
        lines = TRACES.read_text(encoding="utf-8").splitlines()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.jsonl"
            path.write_text("\n".join(reversed(lines)), encoding="utf-8")
            self.assertEqual(load(MANIFEST, path), (self.cases, self.k, self.rows))
