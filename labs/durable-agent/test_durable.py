import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo import experiment
from harness import Harness, SimulatedCrash, TTL, replay
from service import Rejected

DEMO = Path(__file__).resolve().with_name("demo.py")


class DurableTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.h = Harness(self.root)

    def approved(self):
        self.h.initialize()
        waiting = self.h.run(10)
        self.h.approve("linh", waiting["quote"], 20)
        return waiting["quote"]

    def summary(self):
        return self.h.service.summary("sen", "TEAM-1")

    def test_same_fault_different_recovery(self):
        for guarded, seats, writes in [(False, 16, 2), (True, 13, 1)]:
            folder = self.root / str(guarded)
            folder.mkdir()
            got = experiment(folder, guarded)
            self.assertEqual((got["phase"], got["seats"], got["effects"]), ("done", seats, writes))

    def test_resume_in_separate_processes(self):
        folder = self.root / "independent"
        def run(action):
            return subprocess.run([sys.executable, "-B", str(DEMO), "--state", str(folder),
                                   "--stage", action], check=True, capture_output=True,
                                  text=True, encoding="utf-8", timeout=10).stdout
        self.assertEqual(json.loads(run("request"))["phase"], "waiting")
        self.assertEqual(json.loads(run("approve"))["phase"], "ready")
        run("crash")
        pending = json.loads(run("status"))
        self.assertEqual(pending["phase"], "pending")
        self.assertIsNone(pending["receipt"])
        self.assertEqual(pending["service"], {"effects": 1, "seats": 13})
        recovered = json.loads(run("resume"))
        self.assertEqual(recovered["receipt"], {"receipt": 1, "seats_after": 13})
        self.assertEqual(recovered["trace"][-1], "reconciled")
        self.assertEqual(recovered, json.loads(run("resume")))

    def test_foreign_team_hidden(self):
        self.h.initialize(team="TEAM-2")
        self.assertEqual(self.h.run(10)["reason"], "not_found")
        self.assertEqual(self.summary()["effects"], 0)

    def test_approval_requires_right_actor_and_exact_arguments(self):
        self.h.initialize()
        quote = self.h.run(10)["quote"]
        self.assertEqual(self.h.run(11)["phase"], "waiting")
        for actor in ["mai", "binh", "unknown"]:
            with self.assertRaisesRegex(Rejected, "forbidden"):
                self.h.approve(actor, quote, 12)
        for changed in [dict(quote, delta=5), dict(quote, price_vnd=1), dict(quote, revision=True)]:
            with self.assertRaisesRegex(Rejected, "review_mismatch"):
                self.h.approve("linh", changed, 13)
        self.assertEqual(self.h.load()["phase"], "waiting")
        self.assertEqual(self.summary()["effects"], 0)

    def test_model_cannot_self_approve(self):
        self.h.initialize()
        proposal = lambda _: {"action": "approve", "actor": "linh", "args": {}}
        self.assertEqual(self.h.run(5, policy=proposal)["reason"], "proposal_rejected")
        self.assertEqual(self.summary()["effects"], 0)

    def test_mutating_observation_cannot_expand_grant(self):
        self.approved()
        def edited(obs):
            obs["quote"]["delta"] = 5
            return replay(obs)
        self.assertEqual(self.h.run(25, policy=edited)["reason"], "proposal_rejected")
        self.assertEqual(self.h.load()["quote"]["delta"], 3)
        self.assertEqual(self.summary()["effects"], 0)

    def test_service_rechecks_price_revision(self):
        self.approved()
        db = self.h.service.connect()
        try:
            with db:
                db.execute("UPDATE team SET revision=revision+1 WHERE tenant='sen'")
        finally:
            db.close()
        self.assertEqual(self.h.run(25)["reason"], "stale_quote")
        self.assertEqual(self.summary()["effects"], 0)

    def test_no_new_effect_at_expiry(self):
        self.approved()
        self.assertEqual(self.h.run(20 + TTL)["reason"], "expired")
        self.assertEqual(self.summary()["effects"], 0)

    def test_receipt_can_be_recovered_after_expiry(self):
        self.approved()
        with self.assertRaises(SimulatedCrash):
            self.h.run(21, fault="after_commit")
        self.assertEqual(Harness(self.root).run(20 + TTL)["phase"], "done")
        self.assertEqual(self.summary(), {"effects": 1, "seats": 13})

    def test_pre_dispatch_failure_can_be_retried(self):
        self.approved()
        with self.assertRaises(SimulatedCrash):
            self.h.run(21, fault="before_call")
        pending_key = self.h.load()["key"]
        self.assertEqual(self.summary()["effects"], 0)
        recovered = Harness(self.root).run(22)
        self.assertEqual((recovered["phase"], recovered["key"]), ("done", pending_key))
        self.assertEqual(self.summary()["effects"], 1)

    def test_send_limit_survives_restart(self):
        self.approved()
        for now in (21, 22):
            with self.assertRaises(SimulatedCrash):
                Harness(self.root).run(now, fault="before_call")
        self.assertEqual(Harness(self.root).run(23)["reason"], "send_limit")
        self.assertEqual(self.summary()["effects"], 0)

    def test_step_budget(self):
        self.h.initialize()
        with patch("harness.MAX_STEPS", 1):
            self.assertEqual(self.h.run(1)["reason"], "step_limit")
        self.assertEqual(self.h.run(2)["phase"], "handoff")

    def test_service_idempotency_and_conflicts(self):
        quote = self.approved()
        service = self.h.service
        receipt = service.add("sen", "r", quote)
        self.assertEqual(service.add("sen", "r", quote), receipt)
        with self.assertRaisesRegex(Rejected, "key_conflict"):
            service.add("sen", "r", dict(quote, delta=5))
        with self.assertRaisesRegex(Rejected, "forbidden"):
            service.add("may", "r", quote)
        self.assertEqual(self.summary(), {"effects": 1, "seats": 13})

    def test_receipt_failure_rolls_back_seat_change(self):
        quote = self.approved()
        db = self.h.service.connect()
        try:
            with db:
                db.execute("""CREATE TRIGGER injected BEFORE INSERT ON receipt
                              BEGIN SELECT RAISE(ABORT, 'injected'); END;""")
        finally:
            db.close()
        with self.assertRaises(sqlite3.IntegrityError):
            self.h.service.add("sen", "r", quote)
        self.assertEqual(self.summary(), {"effects": 0, "seats": 10})
