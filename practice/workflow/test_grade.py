"""Check rubric behavior without imposing any particular starter.py implementation."""
from contextlib import redirect_stdout
from io import StringIO
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from grade import ACTIONS, cases, grade, main
from reference import decide


class WorkflowTests(unittest.TestCase):
    def test_coverage_and_reference(self):
        counts, failures = grade(decide)
        self.assertEqual(counts, {"A3": 6, "A5": 6, "A8": 6})
        self.assertEqual({answer for _, _, _, answer in cases()}, set(ACTIONS))
        self.assertFalse(any(failures.values()))

    def test_no_constant_action_passes(self):
        for action in ACTIONS:
            with self.subTest(action=action):
                _, failures = grade(lambda _: action)
                self.assertTrue(any(failures.values()))

    def test_exception_and_invalid_output_are_local_failures(self):
        def broken(state):
            if state["phase"] == "uncertain":
                raise ValueError("example")
            if state["phase"] == "fresh":
                return {"decision": "RESERVE"}
            return decide(state)

        _, failures = grade(broken)
        self.assertTrue(any("ValueError" in m for m in failures["A5"]))
        self.assertTrue(any("ngoài hợp đồng" in m for m in failures["A3"]))
        self.assertEqual(failures["A8"], [])

    def test_mutation_is_rejected_and_isolated(self):
        def mutates(state):
            result = decide(state)
            state["request"].clear()
            return result

        counts, failures = grade(mutates)
        self.assertEqual({k: len(v) for k, v in failures.items()}, counts)
        self.assertFalse(any(grade(decide)[1].values()))

    def test_reviewed_payload_and_evidence_edge_cases(self):
        original = next(state for _, _, state, action in cases() if action == "CONFIRM")
        record = original["receipts"][0]
        for field in ("key", "slot", "device"):
            proposed = dict(original["request"], **{field: "different"})
            self.assertEqual(decide(dict(original, proposal=proposed)), "DENY")
            evidence = dict(record, **{field: "different"})
            self.assertEqual(decide(dict(original, receipts=[evidence])), "HANDOFF")
        for value in [None, True, 1, "", "\t "]:
            evidence = dict(record, receipt_id=value)
            self.assertEqual(decide(dict(original, receipts=[evidence])), "HANDOFF")

    def test_strict_and_learning_modes(self):
        sample = SimpleNamespace(decide=lambda _: "DENY")
        with patch.dict(sys.modules, {"starter": sample}), redirect_stdout(StringIO()):
            self.assertEqual(main([]), 0)
            self.assertEqual(main(["--strict"]), 1)
            self.assertEqual(main(["--reference"]), 0)
