from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import study


class RecallTests(unittest.TestCase):
    def test_bank(self):
        cards = study.load_cards()
        self.assertEqual(len(cards), 28)
        for key, row in cards.items():
            self.assertTrue((study.ROOT / study.lesson(key)).is_file())
            self.assertEqual(len(row), 8)
            self.assertTrue(all(row.values()))
            self.assertNotEqual(row["q1"], row["q2"])
            for i in (1, 2):
                self.assertTrue(study.check(row, i, row[f"a{i}"]))
                self.assertFalse(study.check(row, i, "?"))

    def test_input_variants(self):
        self.assertEqual(study.normalize(" KHÔNG "), "khong")
        cards = study.load_cards()
        self.assertTrue(study.check(cards["04"], 1, "80 %"))
        self.assertFalse(study.check(cards["04"], 1, "80%%"))
        self.assertFalse(study.check(cards["05"], 1, "15%"))
        self.assertFalse(study.check(cards["A3"], 1, "DENY%"))
        self.assertNotEqual(study.normalize("-20"), "20")

    def test_early_retry_never_accelerates(self):
        t = date(2027, 1, 1)
        events = [(t, 1, True), (t, 2, True)]
        self.assertEqual(study.progress(events), (1, t + timedelta(days=1), 2))
        events.append((t + timedelta(days=1), 2, True))
        self.assertEqual(study.progress(events), (2, t + timedelta(days=4), 1))

    def test_failure_then_review(self):
        t = date(2027, 1, 1)
        history = {"A3": [(t, 1, False)], "A1": [(t, 1, True)]}
        self.assertEqual(study.schedule(study.AGENTS, history, t)[0][0], "A2")
        queue, _ = study.schedule(study.AGENTS, history, t + timedelta(days=1))
        self.assertEqual(queue[:3], ["A1", "A3", "A2"])
        self.assertEqual(study.progress(history["A3"])[2], 1)

    def test_cli_does_not_save_answers(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            log = Path(tmp) / "test.jsonl"
            with patch("builtins.input", return_value="test-only-text"):
                study.main(["--quiz", "--topic", "A5", "--dry"], log)
                self.assertFalse(log.exists())
                study.main(["--quiz", "--topic", "A5"], log)
            self.assertNotIn("test-only-text", log.read_text())
            self.assertFalse(study.previous(log, date.today())["A5"][0][2])
            log.write_text("not json")
            with self.assertRaises(ValueError):
                study.previous(log, date.today())
