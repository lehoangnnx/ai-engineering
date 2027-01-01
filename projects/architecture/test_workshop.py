import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from workshop import (DOC, USER, architecture, assess, audit_edges, database, gate,
                      init, recover, restart, route, submit)


class BoundaryTests(unittest.TestCase):
    def test_local(self):
        self.assertEqual(route(DOC, USER, 9, 4, {"local","external"}), "local")

    def test_outage_and_budget(self):
        self.assertEqual(route(DOC, USER, 9, 4, {"external"}), "review")
        self.assertEqual(route(DOC, USER, 9, 3, {"local","external"}), "review")
        self.assertEqual(route({**DOC,"class":"public"}, USER, 9, 2, {"external"}), "external")
        self.assertEqual(route({**DOC,"class":"unknown"}, USER, 9, 4, {"local"}), "review")

    def test_identity_and_revocation(self):
        for patch in ({"tenant":"mai"}, {"role":"other"}, {"active":False}):
            self.assertEqual(route({**DOC,**patch}, USER, 9, 4, {"local"}), "deny")

    def test_time_interval(self):
        for now in (0,10,11):
            self.assertEqual(route(DOC, USER, now, 4, {"local"}), "refresh")

    def test_process_restart(self):
        self.assertEqual(restart(), (["unknown","confirmed","confirmed"],1,2150000))

    def test_empty_and_mismatched_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            init(p)
            self.assertEqual(recover(p),"unknown")
            submit(p,"sen/R7/refund-1",100)
            self.assertEqual(recover(p),"review")

    def test_two_submissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            init(p)
            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(submit,p,"a",100) for _ in range(2)]
                for job in jobs:
                    job.result()
            with self.assertRaises(ValueError):
                submit(p,"a",101)
            with database(p/"provider.db") as db:
                self.assertEqual(db.execute("SELECT * FROM receipt").fetchall(),[("a",100)])

    def test_assess(self):
        report = assess()
        self.assertEqual(report["D6"], dict(before=9,after=2,words=18,missing=2))
        self.assertEqual(report["D5"]["fallback"],2)
        self.assertEqual(report["D7"]["gain"],0.00614)
        self.assertEqual(report["rank_decision"], "review")
        self.assertEqual(report["voice_decision"], "review")

    def test_policy(self):
        for breaches,evidence,loss,gain,expected in [
            (1,True,False,5,"block"), (0,False,False,5,"review"),
            (0,True,True,5,"review"), (0,True,False,0,"hold"),
            (0,True,False,5,"canary_candidate")
        ]:
            self.assertEqual(gate(breaches=breaches,evidence=evidence,regression=loss,gain=gain),expected)

    def test_drift(self):
        self.assertEqual(audit_edges(architecture()), [])
        self.assertEqual(audit_edges(architecture(),[("agent","provider")]),[("agent","provider")])

    def test_bypass(self):
        doc = architecture()
        doc["relationships"][-1]["relationship-type"]["connects"]["source"]["node"] = "agent"
        with self.assertRaisesRegex(ValueError,"forbidden"):
            audit_edges(doc)

    def test_missing_or_duplicate(self):
        doc = architecture()
        doc["relationships"].pop()
        with self.assertRaisesRegex(ValueError,"missing"):
            audit_edges(doc)
        doc["nodes"].append(doc["nodes"][0])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            audit_edges(doc)


if __name__ == "__main__":
    unittest.main()
