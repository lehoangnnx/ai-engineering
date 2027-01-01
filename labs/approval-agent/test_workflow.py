import json
import unittest

from demo import FIXTURES, replay
from workflow import Session, model_proposal


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.cases = {c["id"]: c for c in self.data["cases"]}
        self.s = Session(self.data["actors"], self.data["orders"], 300)
        self.p = dict(order_id="ORD-7", amount_vnd=30000, reason="duplicate")

    def operator(self, action, **kwargs):
        return self.s.step(action=action, actor="linh", at_s=kwargs.pop("at_s", 1), **kwargs)

    def approved(self, amount=30000):
        self.p["amount_vnd"] = amount
        self.assertEqual(self.operator("lookup", order_id="ORD-7"), "found")
        self.assertEqual(self.operator("draft", payload=self.p), "drafted")
        self.assertEqual(self.s.step(at_s=1, actor="an", action="approve", payload=self.p), "approved")

    def test_all_scenarios(self):
        self.assertEqual(len(self.cases), 12)
        for case in self.cases.values():
            with self.subTest(case=case["id"]):
                statuses, effects = replay(self.data, case)
                self.assertEqual(statuses, [s["expect"] for s in case["steps"]])
                self.assertEqual(effects, case["expected"])

    def test_missing_and_foreign_are_indistinguishable(self):
        self.assertEqual(replay(self.data, self.cases["A07"]), replay(self.data, self.cases["A08"]))

    def test_untrusted_proposals(self):
        for bad in [True, 0, 1.5, "30k", "3,000", -1, "٣", None, "1" * 5000]:
            self.assertIsNone(model_proposal(dict(self.p, amount_vnd=bad)))
        self.assertIsNone(model_proposal(dict(self.p, actor="an", action="approve")))
        self.assertIsNone(model_proposal(dict(self.p, reason="other")))

    def test_overdraft_and_wrong_order(self):
        self.operator("lookup", order_id="ORD-7")
        for p in [dict(self.p, amount_vnd=120001), dict(self.p, order_id="ORD-8")]:
            self.assertEqual(self.operator("draft", payload=p), "needs_clarification")
        self.assertEqual(self.s.drafts, 0)

    def test_no_dispatch_without_authority(self):
        self.approved()
        self.assertEqual(self.operator("dispatch"), "unknown_action")
        self.assertEqual(self.operator("execute", key="", payload=self.p), "invalid_key")
        self.assertEqual(self.s.step(at_s=1, actor="an", action="execute",
                                     payload=self.p, key="k"), "forbidden")
        self.assertEqual(self.operator("execute", at_s=0, key="k", payload=self.p), "invalid_time")
        self.assertEqual(self.s.gateway.calls, 0)

    def test_single_authorization_and_lost_receipt(self):
        self.approved(120000)
        self.assertEqual(self.operator("execute", key="a", payload=self.p, fault="drop_after_commit"),
                         "response_lost")
        self.assertEqual(self.operator("execute", key="b", payload=self.p), "approval_consumed")
        self.assertEqual(self.operator("execute", key="a", payload=self.p), "replayed")
        self.assertEqual(len(self.s.gateway.ledger()), 1)
        self.assertEqual(self.operator("draft", payload=self.p), "needs_clarification")

    def test_new_draft_invalidates_old_approval(self):
        self.approved()
        self.assertEqual(self.operator("draft", payload=self.p), "drafted")
        self.assertEqual(self.operator("execute", key="k", payload=self.p), "approval_required")
        self.assertEqual(self.s.gateway.calls, 0)

    def test_lost_reply_prevents_accidental_second_draft(self):
        self.approved()
        self.operator("execute", key="a", payload=self.p, fault="drop_after_commit")
        self.assertEqual(self.operator("lookup", order_id="ORD-7"), "reconciliation_required")
        self.assertEqual(self.operator("draft", payload=self.p), "reconciliation_required")
        self.assertEqual(self.operator("execute", key="a", payload=self.p), "replayed")
        self.assertEqual(self.operator("draft", payload=self.p), "drafted")
        self.assertEqual(len(self.s.gateway.ledger()), 1)

    def test_last_valid_second(self):
        self.approved()
        self.assertEqual(self.operator("execute", at_s=300, key="k", payload=self.p), "recorded")
