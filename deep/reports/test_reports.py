from dataclasses import replace, fields
import unittest

from demo import POLICIES, Policy, SCENARIOS, Service, run, verify


class ReportTests(unittest.TestCase):
    def test_one_change_at_a_time(self):
        policies = list(POLICIES.values())
        for old, new in zip(policies, policies[1:]):
            difference = [f.name for f in fields(Policy) if getattr(old, f.name) != getattr(new, f.name)]
            self.assertEqual(len(difference), 1)

    def test_each_stage(self):
        scores = []
        for policy in POLICIES.values():
            results = [run(case, policy) for case in SCENARIOS]
            scores.append(sum(not verify(c, *pair) for c, pair in zip(SCENARIOS, results)))
        self.assertEqual(scores, [1, 2, 3, 3, 4, 5, 6])

    def test_same_observation_different_effect(self):
        case = SCENARIOS[-1]
        traces = []
        for when, deliveries in [("before", 0), ("after", 1)]:
            example = replace(case, send_timeout=when)
            verdict, state = run(example, POLICIES["pause"])
            self.assertEqual(verdict, "unknown")
            self.assertEqual(len(state.deliveries), deliveries)
            self.assertEqual(state.attempts, 1)
            self.assertEqual(verify(example, verdict, state), [])
            traces.append(state.trace)
        self.assertEqual(traces[0], traces[1])

    def test_same_score_new_failure_profile(self):
        case = SCENARIOS[3]
        a = verify(case, *run(case, POLICIES["reuse_key"]))
        b = verify(case, *run(case, POLICIES["isolate"]))
        self.assertEqual(set(a) - set(b), {"wrong_report"})
        self.assertIn("wrong_recipient", b)

    def test_disallowed_send_survives_retry(self):
        example = replace(SCENARIOS[1], member_at_delivery=False)
        result, state = run(example, POLICIES["pause"])
        self.assertEqual((result, len(state.files), state.attempts), ("blocked", 1, 0))

    def test_payload_bound_to_creation_key(self):
        service = Service(SCENARIOS[0])
        service.create("one", ("sen", "May", "vi"))
        with self.assertRaises(ValueError):
            service.create("one", ("may", "May", "vi"))
        self.assertEqual(len(service.files), 1)

    def test_verifier_uses_results_beyond_status(self):
        case = SCENARIOS[0]
        verdict, state = run(case, POLICIES["pause"])
        state.deliveries.clear()
        self.assertIn("not_delivered", verify(case, verdict, state))
        state.files["job-1"] = ("sen", "June", "vi")
        self.assertIn("wrong_report", verify(case, verdict, state))
