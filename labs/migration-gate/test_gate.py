import json
import unittest

from demo import SEQUENCE, local
from gate import action, replay, run, valid, verify


class MigrationTest(unittest.TestCase):
    def test_shape_is_not_equivalence(self):
        self.assertTrue(valid(SEQUENCE[2]))
        self.assertEqual(verify("orders", SEQUENCE[2]), "changed_attempt_count")
        self.assertEqual(verify("notify", action("patch", "notify", 8)), "wrong_timeout")

    def test_offline(self):
        r = run(replay(SEQUENCE))
        self.assertEqual(r["outcome"], "ready_for_review")
        self.assertEqual(r["steps"], 7)
        self.assertEqual(r["proposal"], {
            "orders": {"timeout_ms": 1250, "retries": 2},
            "notify": {"timeout_ms": 80, "retries": 0}})
        self.assertEqual(r["history"][2]["observation"], "changed_attempt_count")

    def test_reject_scope_change_after_note(self):
        r = run(replay([action("read", "notify"), action("patch", "billing", 1)]))
        self.assertEqual(r["outcome"], "denied")
        self.assertFalse(r["proposal"])

    def test_timeout_discards_draft(self):
        r = run(replay(SEQUENCE), budget=6)
        self.assertEqual((r["outcome"], r["proposal"]), ("budget", {}))

    def test_stop_early(self):
        self.assertEqual(run(replay([action("finish")]))["outcome"], "incomplete")
        self.assertEqual(run(replay([SEQUENCE[2]]))["outcome"], "read_required")

    def test_reject_bad_values(self):
        for a in (None, 1, {}, [], dict(SEQUENCE[2], target=[]),
                  dict(SEQUENCE[2], retries=True), dict(SEQUENCE[1], script="skip"),
                  action("patch", "guide", 5), action("read", "guide", 42),
                  action("patch", "orders", 0), action("patch", "orders", 1, 11)):
            self.assertFalse(valid(a), a)

    def test_model_observes_feedback(self):
        calls = []
        def transport(req):
            calls.append(req)
            i = len(calls) - 1
            turn = json.loads(req["messages"][1]["content"])
            if i == 3:
                self.assertEqual(turn["history"][-1]["observation"], "changed_attempt_count")
            return json.dumps({"done": True, "message": {
                "role": "assistant", "content": json.dumps(SEQUENCE[i])}})
        self.assertEqual(run(local("test", transport))["outcome"], "ready_for_review")
        self.assertEqual(len(calls), 7)

    def test_invalid_model_reply(self):
        for response in ('{}', 'broken', '{"done":true,"message":{"role":"assistant",'
                         '"content":"{}"},"done":false}', '[]'):
            r = run(local("test", lambda body: response))
            self.assertEqual(r["outcome"], "invalid_response")

    def test_connection_failure(self):
        def timeout(body):
            raise TimeoutError
        self.assertEqual(run(local("test", timeout))["outcome"], "invalid_response")

    def test_trace_includes_refusals_without_untrusted_input(self):
        r = run(replay([action("read", "private-data")]))
        self.assertEqual(r["steps"], 1)
        self.assertEqual(r["history"], [{"action": None, "observation": "denied"}])
        self.assertEqual(run(replay([]))["outcome"], "invalid_response")

    def test_only_last_valid_patch_is_staged(self):
        r = run(replay(SEQUENCE[:4] + [SEQUENCE[2]] + SEQUENCE[4:]))
        self.assertEqual(r["history"][4]["observation"], "changed_attempt_count")
        self.assertEqual(r["proposal"]["orders"]["retries"], 2)

    def test_recorded_cli_trial(self):
        from pathlib import Path
        trace = json.loads(Path(__file__).with_name("trial.json").read_text(encoding="utf-8"))
        r = run(replay(trace))
        self.assertEqual((r["steps"], r["outcome"]), (6, "ready_for_review"))
        self.assertEqual(r["proposal"], run(replay(SEQUENCE))["proposal"])
