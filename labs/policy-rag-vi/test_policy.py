import math
import unittest
from datetime import date

from demo import evaluate, load, predict
from policy import DECLINE, answer, bm25, retrieve, visible, words


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.docs = load("policies", "doc_id")
        self.query = dict(id="Q", tenant="sen", as_of="2026-09-20", question="Tải bảng kê hóa đơn")

    def test_exact_date_boundaries(self):
        june, july = date(2026, 6, 30), date(2026, 7, 1)
        self.assertTrue(visible(self.docs["P02"], "may", june))
        self.assertFalse(visible(self.docs["P01"], "may", june))
        self.assertFalse(visible(self.docs["P02"], "may", july))
        self.assertTrue(visible(self.docs["P01"], "may", july))

    def test_hidden_text_never_ranked(self):
        base = retrieve(self.docs.values(), self.query)
        self.assertEqual(base[0][0]["doc_id"], "P06")
        self.assertNotIn("P07", [d["doc_id"] for d, _, _ in base])
        # Even corpus statistics must be independent of an inaccessible section.
        hidden = dict(self.docs["P07"], doc_id="OTHER", text="hóa đơn " * 300)
        self.assertEqual(base, retrieve([*self.docs.values(), hidden], self.query))
        may = retrieve(self.docs.values(), dict(self.query, tenant="may"))
        self.assertEqual(may[0][0]["doc_id"], "P07")

    def test_unknown_tenant_and_invalid_date(self):
        with self.assertRaises(ValueError):
            retrieve([], dict(self.query, tenant="unknown"))
        with self.assertRaises(ValueError):
            retrieve(self.docs.values(), dict(self.query, as_of="2026-02-31"))

    def test_decline_when_empty_or_below_threshold(self):
        for docs in [[], [(self.docs["P06"], 4.99, 1)], [(self.docs["P06"], 10, 0.1)]]:
            result = answer(self.query, docs)
            self.assertTrue(result["abstain"])
            self.assertIsNone(result["citation"])
            self.assertEqual(result["answer"], DECLINE)
        self.assertEqual(retrieve(self.docs.values(), dict(self.query, question="???")), [])

    def test_bm25_calculation_and_ties(self):
        docs = [dict(doc_id=i, title="hello", text="world") for i in ["B", "A"]]
        ranked = bm25(docs, set(words("HELLO")))
        self.assertEqual([row[0]["doc_id"] for row in ranked], ["A", "B"])
        self.assertAlmostEqual(ranked[0][1], math.log1p(0.5 / 2.5))

    def test_scorer_rejects_duplicate_queries(self):
        q = load("dev")
        out = list(predict(self.docs, q, True))
        out[1] = out[0]
        with self.assertRaises(ValueError):
            evaluate(self.docs, q, out, load("dev.gold"))

    def test_scorer_counts_ineligible_candidates_even_on_decline(self):
        out = dict(id="Q", top3=["P07"], answer=DECLINE, abstain=True, citation=None)
        scores, errors = evaluate(self.docs, {"Q": self.query}, [out], {"Q": {"gold_doc_id": None}})
        self.assertEqual(scores["vi phạm phạm vi"], (1, 1))
        self.assertEqual(errors, ["Q"])

    def test_data_integrity_and_scope(self):
        self.assertEqual(len(self.docs), 12)
        for split, n in [("dev", 8), ("test", 16)]:
            questions, gold = load(split), load(split + ".gold")
            self.assertEqual(len(questions), n)
            self.assertEqual(questions.keys(), gold.keys())
            for qid, question in questions.items():
                ref = gold[qid]["gold_doc_id"]
                if ref is not None:
                    self.assertTrue(visible(self.docs[ref], question["tenant"],
                                            date.fromisoformat(question["as_of"])))
            scores, _ = evaluate(self.docs, questions, list(predict(self.docs, questions, True)), gold)
            self.assertEqual(scores["vi phạm phạm vi"], (0, n))
