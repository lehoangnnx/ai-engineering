"""Kiểm thử đơn vị và kiểm thử hành vi trên kho dữ liệu giả lập."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("agentic_rag_demo", Path(__file__).with_name("demo.py"))
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class AgenticRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.corpus, questions = demo.load()
        self.q = {row["id"]: row for row in questions}
        self.gold = json.loads(demo.read("gold.json"))
        self.assertEqual(len(self.q), len(questions))
        self.assertEqual(set(self.q), set(self.gold))

    def execute(self, key, mode="adaptive", budget=2):
        return demo.run(self.corpus, self.q[key], mode, budget)

    def test_revision_selected_by_purchase_date(self):
        first, second = [self.execute(k)[0] for k in ("R01", "R02")]
        self.assertEqual((first.decision, first.citations), ("eligible", ("S101", "AU-1")))
        self.assertEqual((second.decision, second.citations), ("late", ("S102", "AU-2")))

    def test_last_allowed_day(self):
        self.assertEqual(self.execute("R03")[0].decision, "eligible")
        self.assertEqual(self.execute("R04")[0].decision, "late")

    def test_second_query_changes_with_observation(self):
        # Cùng số đơn và câu hỏi. Đơn của mỗi tenant có mã chính sách riêng.
        a = self.execute("R03")[1]
        b = self.execute("R12")[1]
        self.assertEqual(a[0][0], b[0][0])
        self.assertEqual(a[1][0], ("code", "KB", 0))
        self.assertEqual(b[1][0], ("code", "CM", 0))
        for key in ("R03", "R12"):
            fixed = self.execute(key, "fixed")[1]
            self.assertEqual(fixed[1][0], ("policies", "đổi trả " + self.q[key]["question"], 0))

    def test_no_other_tenant_in_trace_or_sources(self):
        for mode in demo.MODES:
            for key, forbidden in [("R03", "M103"), ("R12", "S103"), ("R08", "M107")]:
                result, trace, _ = self.execute(key, mode, 3)
                self.assertNotIn(forbidden, repr(trace))
                self.assertNotIn(forbidden, result.citations)
            self.assertEqual(self.execute("R08", mode)[0].decision, "abstain")

    def test_conflict_gap_and_invalid_dates(self):
        for key, clue in [("R06", "2 phiên bản"), ("R07", "Thiếu ngày"),
                          ("R10", "0 phiên bản"), ("R14", "sớm hơn")]:
            result = self.execute(key)[0]
            self.assertEqual(result.decision, "abstain")
            self.assertIn(clue, result.explanation)
            self.assertFalse(result.citations)

    def test_direct_exclusion_stops_early(self):
        result, trace, stop = self.execute("R05", budget=5)
        self.assertEqual((result.decision, len(trace), stop), ("excluded", 1, "đủ căn cứ"))

    def test_missing_code_stops_no_progress(self):
        result, trace, stop = self.execute("R09", budget=5)
        self.assertEqual((result.decision, len(trace), stop), ("abstain", 2, "tra mã không thấy"))

    def test_redirect_budget(self):
        result, trace, stop = self.execute("R11")
        self.assertEqual((result.decision, len(trace), stop), ("abstain", 2, "hết ngân sách"))
        extended, trace, _ = self.execute("R11", budget=3)
        self.assertEqual(extended.citations, ("S110", "OLD", "KB-1"))
        self.assertEqual(len(trace), 3)

    def test_redirect_cycle_stops(self):
        redirect = next(d for d in self.corpus if d["id"] == "OLD")
        redirect["target"] = "OLD"
        result, trace, _ = self.execute("R11", budget=5)
        self.assertEqual((result.decision, len(trace)), ("abstain", 2))
        self.assertIn("vòng", result.explanation)

    def test_does_not_use_gold_or_query_id_for_action(self):
        question = dict(self.q["R03"])
        question.pop("id")
        policy = next(d for d in self.corpus if d["id"] == "KB")
        policy["versions"][0]["days"] = 13
        answer, _, _ = demo.run(self.corpus, question, "adaptive")
        self.assertEqual(answer.decision, "late")

    def test_budget_invariants(self):
        for mode in demo.MODES:
            for k in self.q:
                for budget in range(1, 6):
                    _, trace, _ = self.execute(k, mode, budget)
                    self.assertLessEqual(len(trace), budget)
                    self.assertTrue(all(len(hits) <= demo.PAGE_SIZE for _, hits, _ in trace))
        for invalid in (0, 6):
            with self.assertRaises(ValueError):
                self.execute("R03", budget=invalid)

    def test_decision_and_sources_are_graded_separately(self):
        bad_source = demo.Result("eligible", "Còn hạn", ("S103", "AU-1"))
        score = demo.score({"R03": (bad_source, [], "")}, self.gold)
        self.assertEqual((score["correct"], score["cited"], score["misses"]), (1, 0, ["R03"]))

    def test_fixed_stop_only_shortens_the_original_plan(self):
        for key in self.q:
            static, trace, _ = self.execute(key, "fixed", 3)
            early, short, _ = self.execute(key, "fixed_stop", 3)
            self.assertEqual(trace[:len(short)], short)
            self.assertEqual(static, early)
        self.assertEqual(len(self.execute("R05", "fixed_stop")[1]), 1)

    def test_name_search_can_resolve_two_references_at_once(self):
        answer, trace, _ = self.execute("R11", "by_name")
        self.assertEqual(trace[1][0], ("policies", "đổi trả Bàn phím cơ", 0))
        self.assertEqual(answer.citations, ("S110", "OLD", "KB-1"))
        self.assertEqual(self.execute("R11", "adaptive")[0].decision, "abstain")

    def test_name_mismatch_can_reverse_the_comparison(self):
        order = next(d for d in self.corpus if d["id"] == "S103")
        order["name"] = "Mẫu thử KX"
        self.assertEqual(self.execute("R03", "by_name")[0].decision, "abstain")
        self.assertEqual(self.execute("R03", "adaptive")[0].decision, "eligible")

    def test_empty_page_stops_lexical_search(self):
        for mode in ("fixed_stop", "by_name"):
            result, trace, reason = self.execute("R09", mode, 5)
            self.assertEqual(result.decision, "abstain")
            self.assertEqual(trace[-1][1], [])
            self.assertEqual(reason, "không còn kết quả")

    def test_original_benchmark(self):
        expected = {
            2: {"one": (10, 14, 28), "fixed": (12, 28, 41),
                "fixed_stop": (12, 24, 33), "by_name": (14, 24, 33),
                "adaptive": (13, 24, 22)},
            3: {"one": (10, 14, 28), "fixed": (14, 42, 69),
                "fixed_stop": (14, 27, 39), "by_name": (14, 25, 35),
                "adaptive": (14, 25, 23)},
        }
        for budget, modes in expected.items():
            self.assertEqual(set(modes), set(demo.MODES))
            for mode, row in modes.items():
                with self.subTest(mode=mode, budget=budget):
                    runs = {key: self.execute(key, mode, budget) for key in self.q}
                    s = demo.score(runs, self.gold)
                    self.assertEqual((s["correct"], s["calls"], s["docs"]), row)
                    self.assertEqual(s["cited"], s["answered"])
                    self.assertEqual(s["abstained_ok"], 6)


if __name__ == "__main__":
    unittest.main()
