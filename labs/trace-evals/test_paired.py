from fractions import Fraction as F
import unittest
from paired import HERE, distribution, evaluate, grouped, load, rank


class PairedTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.k, rows = load(HERE / "manifest.json", HERE / "traces.jsonl")
        self.reports, _, self.reasons = evaluate(self.cases, self.k, rows)

    def test_exact_case_resamples(self):
        gains = grouped(self.cases, self.k, self.reports, "case")
        hist = distribution(gains.values())
        self.assertEqual(sum(hist.values()), 3125)
        self.assertEqual(sum(n for x, n in hist.items() if x <= 0), 437)
        self.assertEqual(rank(hist, F(1, 40)), F(-2, 15))
        self.assertEqual(rank(hist, F(39, 40)), F(7, 15))
        self.assertEqual(sum(x*n for x, n in hist.items()) / 3125, F(1, 5))
        self.assertIn("leakage", self.reasons)

    def test_tenant_weights(self):
        gains = grouped(self.cases, self.k, self.reports, "tenant")
        self.assertEqual(gains, {"sen": F(2, 9), "may": F(1, 6)})
        self.assertEqual(sum(gains.values()) / len(gains), F(7, 36))

    def test_multiplicity_and_order(self):
        self.assertEqual(distribution([F(1), F(1), F(0)])[F(1)], 8)
        self.assertEqual(distribution([F(1), F(0)]), distribution([F(0), F(1)]))

    def test_bad_input(self):
        for xs in ([], [0] * 7):
            with self.assertRaises(ValueError):
                distribution(xs)
        for p in (0, 2):
            with self.assertRaises(ValueError):
                rank({0: 1}, p)
