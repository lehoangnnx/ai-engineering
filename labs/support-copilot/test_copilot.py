import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from copilot import HERE, VARIANTS, documents, policy, process
from demo import evaluate, fixtures, main


class CopilotTests(unittest.TestCase):
    def setUp(self):
        self.docs = documents()
        self.tickets = fixtures()
        self.by_id = {t["id"]: t for t in self.tickets}
        self.gold = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))

    def test_human_request_never_calls_retrieval(self):
        with patch.object(policy, "retrieve") as retrieve:
            for variant in VARIANTS:
                for qid in ("C09", "C10"):
                    out = process(self.by_id[qid], self.docs, variant)
                    self.assertEqual(out["action"], "handoff")
                    self.assertIsNone(out["reply"])
                    self.assertIsNone(out["citation"])
            retrieve.assert_not_called()

    def test_scope_and_time_change_the_answer(self):
        for qid, source in [("C01", "P06"), ("C02", "P07"), ("C03", "P02"), ("C04", "P01")]:
            out = process(self.by_id[qid], self.docs)
            self.assertEqual(out["citation"], source)
        for qid, hidden in [("C06", "P08"), ("C08", "P10")]:
            out = process(self.by_id[qid], self.docs)
            self.assertEqual(out["action"], "handoff")
            self.assertNotIn(hidden, json.dumps(out))

    def test_no_evidence_no_draft(self):
        for docs in [[], self.docs]:
            ticket = dict(self.by_id["C01"], question="qzxqzx")
            out = process(ticket, docs)
            self.assertEqual(out["trace"][-1]["reason"], "no_match")
            self.assertIsNone(out["reply"])

    def test_invalid_context_fails_closed(self):
        for bad in [dict(tenant="external"), dict(as_of="2026-02-31")]:
            out = process(dict(self.by_id["C01"], **bad), self.docs)
            self.assertEqual(out["trace"][-1]["reason"], "invalid_context")
            self.assertIsNone(out["reply"])

    def test_strong_match_missing_fact(self):
        for qid in ("C11", "C12"):
            item = self.by_id[qid]
            self.assertEqual(process(item, self.docs, "threshold")["action"], "draft")
            decision = process(item, self.docs)
            self.assertEqual(decision["trace"][-1]["reason"], "missing_term")
            self.assertIsNone(decision["citation"])

    def test_scorer_flags_leaked_candidate_and_altered_text(self):
        item = self.by_id["C01"]
        original = process(item, self.docs)
        original["trace"][1]["top3"].append("P07")
        score = evaluate([item], [original], {"C01": self.gold["C01"]}, self.docs)
        self.assertEqual(score["scope_violations"], 1)
        altered = dict(process(item, self.docs), reply="Nội dung tự bịa")
        score = evaluate([item], [altered], {"C01": self.gold["C01"]}, self.docs)
        self.assertEqual(score["bad_drafts"], 1)

    def test_custom_cli(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main(["--ticket", "Tải bảng kê hóa đơn thế nào?", "--tenant", "sen",
                  "--as-of", "2026-12-01"])
        self.assertEqual(json.loads(output.getvalue())["citation"], "P06")

    def test_qualification_set(self):
        self.assertEqual(len(self.tickets), 14)
        for variant in VARIANTS:
            outputs = [process(item, self.docs, variant) for item in self.tickets]
            score = evaluate(self.tickets, outputs, self.gold, self.docs)
            self.assertEqual(score["scope_violations"], 0)
            if variant == "guarded":
                self.assertEqual(score["bad_drafts"], 0)
                self.assertGreaterEqual(score["correct_drafts"], 6)
