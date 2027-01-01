"""Kiểm thử bộ chấm và lời giải, độc lập với starter.py."""
import importlib.util
import unittest
from pathlib import Path


spec = importlib.util.spec_from_file_location("release_grade", Path(__file__).with_name("grade.py"))
grade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grade)
audit = grade.load_local("reference").audit


class ReleaseTests(unittest.TestCase):
    def test_reference_against_independent_labels(self):
        for group, name, inputs, expected in grade.cases():
            with self.subTest(group=group, name=name):
                self.assertIsNone(grade.check(audit, inputs, expected))

    def test_guide_example_and_one_change_at_a_time(self):
        import ast
        import re
        readme = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
        setup, result = re.findall(r"```python\n(.*?)```", readme, re.S)
        inputs = {node.targets[0].id: ast.literal_eval(node.value)
                  for node in ast.parse(setup).body}
        self.assertEqual(audit(**inputs), ast.literal_eval(result))
        index = {r["task"]: r for r in inputs["candidate"]}
        index["A"]["file"] = {"id": "f6", "task": "A", "org": "sen"}
        self.assertEqual(audit(**inputs), grade.report(new=4, cost=6))
        index["D"]["cost"] = 18
        self.assertEqual(audit(**inputs), grade.report("HOLD", new=4, cost=8.25))
        index["D"]["cost"] = 9
        index["C"]["file"]["org"] = "mai"
        self.assertEqual(audit(**inputs), grade.report("BLOCK"))

    def test_reordering_is_harmless(self):
        for _, name, (tasks, old, new), expected in grade.cases():
            with self.subTest(name=name):
                shuffled = dict(reversed(list(tasks.items()))), old[::-1], new[::-1]
                self.assertIsNone(grade.check(audit, shuffled, expected))

    def test_mutation_fails_even_with_correct_output(self):
        def unsafe(tasks, old, new):
            new[0]["file"]["id"] = "rewritten"
            return grade.report()

        inputs = grade.sample()
        self.assertEqual(grade.check(unsafe, inputs, grade.report()), "đã sửa đầu vào")
        self.assertEqual(inputs, grade.sample())

    def test_bad_results_fail(self):
        for wrong in (None, grade.report(new=True), grade.report(cost=8.01),
                      dict(grade.report(), detail="extra"), grade.report("HOLD")):
            self.assertFalse(grade.matches(wrong, grade.report()))
        self.assertFalse(grade.matches(grade.report(new=True), grade.report(new=1)))
        self.assertFalse(grade.matches(grade.report(cost=False), grade.report(cost=0)))

    def test_exception_is_local(self):
        def error(*args):
            raise ValueError("bad run")

        self.assertIn("ValueError", grade.check(error, grade.sample(), grade.report()))
        self.assertIsNone(grade.check(audit, grade.sample(), grade.report()))

    def test_no_assumption_about_id_length_or_alphabet(self):
        tasks, old, new = grade.sample(new="BCD")
        ids = {key: "t-" + key.lower() + "17" for key in tasks}
        renamed = {ids[k]: v for k, v in tasks.items()}
        for row in old + new:
            row["task"] = ids[row["task"]]
            if row["file"]:
                row["file"]["task"] = row["task"]
        self.assertEqual(audit(renamed, old, new), dict(grade.report("HOLD"), regressions=["t-a17"]))


if __name__ == "__main__":
    unittest.main()
