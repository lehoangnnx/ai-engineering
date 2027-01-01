from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
import tempfile
import unittest

import learn
import study


class ProgressTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "runs" / "learn-v1.txt"

    def cli(self, *args):
        with redirect_stdout(StringIO()) as out:
            learn.main(args, self.path)
        return out.getvalue()

    def test_visit_does_not_write_or_depend_on_quiz(self):
        self.assertIn("0/40", self.cli())
        self.assertIn("lessons/01-python.md", self.cli())
        self.assertFalse(self.path.parent.exists())
        study.record(self.path.parent / "study-v1.jsonl", date.today(), "01", 1, True)
        self.assertIn("0/40", self.cli())
        self.assertFalse(self.path.exists())

    def test_first_gap_and_idempotent_updates(self):
        self.assertIn("Học tiếp bài 01", self.cli("--done", "a1"))
        self.assertIn("1/40", self.cli("--done", "A1"))
        self.assertIn("lessons/02-data.md", self.cli("--done", "01"))
        self.assertEqual(self.path.read_text(), "01\nA1\n")
        self.assertIn("Học tiếp bài 01", self.cli("--undo", "01"))
        self.assertIn("1/40", self.cli("--undo", "01"))

    def test_entire_path_and_final_exercise(self):
        output = self.cli()
        for key, card in study.load_cards().items():
            self.assertIn(learn.GITHUB + study.lesson(key), output)
            self.assertIn(card["task"], output)
            output = self.cli("--done", key)
        self.assertIn("40/40", output)
        self.assertIn("practice/release/README.md", output)
        self.assertIn("deep/mcp/README.md", self.cli("--undo", "P2"))

    def test_invalid_input_preserves_history(self):
        self.cli("--done", "01")
        with redirect_stderr(StringIO()):
            for args in (("--done", "XX"), ("--undo", ""), ("--done", "02", "--undo", "01")):
                with self.assertRaises(SystemExit):
                    self.cli(*args)
            self.assertEqual(self.path.read_text(), "01\n")
            self.path.write_text("01\nXX\n")
            with self.assertRaises(SystemExit):
                self.cli("--done", "02")
            self.assertEqual(self.path.read_text(), "01\nXX\n")
