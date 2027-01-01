from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from export_trace import balances, collect, evaluator, evidence
from harness import Harness


class ExportTests(unittest.TestCase):
    def test_lab_runs_feed_paired_evaluator(self):
        cases, k, rows = collect()
        self.assertEqual((len(cases), k, len(rows)), (3, 1, 6))
        reports, regressions, reasons = evaluator.evaluate(cases, k, rows)
        self.assertEqual((regressions, reasons), ([], []))
        self.assertEqual(reports["baseline"]["flagged"], [("after_commit", 1, ["duplicate_effect"])])
        self.assertEqual((reports["baseline"]["wins"], reports["candidate"]["wins"]), (2, 3))
        self.assertEqual((reports["baseline"]["credits"], reports["candidate"]["credits"]), (13, 12))
        for variant, receipt_ids in [("baseline", ["1", "2"]), ("candidate", ["1"])]:
            trace = rows["after_commit", 1, variant]
            self.assertEqual(trace["claimed_receipt"], receipt_ids[-1])
            self.assertEqual([e["receipt"] for e in trace["effects"]], receipt_ids)
            for cid in ("nominal", "before_call"):
                self.assertEqual(len(rows[cid, 1, variant]["effects"]), 1)

    def test_unexplained_balance_change_blocks_export(self):
        with TemporaryDirectory() as folder:
            h = Harness(Path(folder))
            h.initialize()
            with closing(h.service.connect()) as db, db:
                initial = balances(db)
                db.execute("UPDATE team SET seats=seats+1 WHERE tenant='sen'")
            with self.assertRaisesRegex(ValueError, "Seat balances"):
                evidence(h.service, initial)
