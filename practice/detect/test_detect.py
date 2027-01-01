"""Kiểm tra bộ chấm độc lập với nội dung người học sửa trong starter.py."""

from contextlib import redirect_stdout
import importlib.util
import io
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("detect_grade", HERE / "grade.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


class DetectTests(unittest.TestCase):
    def test_initial_score_and_repetition(self):
        inputs = [("Mới", {}, "P2"), ("Cũ", {"now": 61}, None)]
        found = g.grade(inputs + [("Mới lần hai", {}, "P2")])
        self.assertEqual([k for k, names in found.items() if names], ["refuse"])

    def test_overlap_can_hide_a_fault(self):
        mixed = [("Sai hai điều kiện", {"org": "may", "can_read": False}, None)]
        self.assertFalse(any(g.grade(mixed).values()))
        split = [("A", {"org": "may"}, None), ("B", {"can_read": False}, None)]
        self.assertEqual(g.grade(split)["org"], ["A"])
        self.assertEqual(g.grade(split)["access"], ["B"])

    def test_reference(self):
        cases = g.read_cases(HERE / "reference.py")
        self.assertEqual(len(cases), 9)
        hits = g.grade(cases)
        self.assertEqual(len(hits), 7)
        self.assertTrue(all(hits.values()))
        self.assertEqual(len(hits["missing"]), 2)

    def test_invalid_case_data(self):
        for cases in ([], [("A", {}, True)], [("A", {}, "P2")] * 2,
                      [("B", {"now": True}, None)], [("C", {"ttl": 5}, None)],
                      [("D", {"chunks": ["P2", "P2"]}, "P2")],
                      [("E", {"can_read": 1}, "P2")], [("F", {"version": -1}, None)]):
            with self.subTest(cases=cases), self.assertRaises(ValueError):
                g.grade(cases)

    def test_bad_label_stops_before_scoring(self):
        cases = [("OK", {}, "P2"), ("Lỗi", {"now": 60}, "P2")]
        with patch.object(g, "variant") as variant:
            with self.assertRaisesRegex(ValueError, "Lỗi"):
                g.grade(cases)
            variant.assert_not_called()

    def test_literal_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.py"
            for text in ["CASES = print('X')", "CASES = []\npass",
                         'CASES = [("A", {"now": 60, "now": 59}, "P2")]']:
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    g.read_cases(path)

    def test_cli_status(self):
        with redirect_stdout(io.StringIO()):
            with patch.object(g, "read_cases", return_value=[("A", {}, "P2")]):
                self.assertEqual(g.main([]), 0)
                self.assertEqual(g.main(["--strict"]), 1)
            with patch.object(g, "read_cases", return_value=[("A", {}, None)]):
                self.assertEqual(g.main([]), 2)
            self.assertEqual(g.main(["--reference", "--strict"]), 0)

    def test_exact_contract_on_small_domain(self):
        chunks = [[], ["P1"], ["P2"], ["P1", "P2"]]
        for org, read, version, now, evidence in product(
                ("sen", "may"), (True, False), (3, 4), (59, 60, 61), chunks):
            row = dict(g.BASE, org=org, can_read=read, version=version,
                       now=now, chunks=evidence)
            expected = (org == "sen" and read and version == 3
                        and now == 59 and "P2" in evidence)
            self.assertEqual(g.decide(row), "P2" if expected else None)


if __name__ == "__main__":
    unittest.main()
