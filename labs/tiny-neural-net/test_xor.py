"""Chạy từ thư mục bài thực hành với python -m unittest -v."""

import importlib.util
import math
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("xor_demo", Path(__file__).with_name("demo.py"))
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class TinyNetworkTests(unittest.TestCase):
    def test_zero_parameters(self):
        params = [0.0] * 9
        self.assertEqual(demo.forward(params, 0, 1), (0, 0, 0, 0.5))
        self.assertAlmostEqual(demo.loss(params), math.log(2))

    def test_gradients(self):
        for seed in (7, 42, 123):
            with self.subTest(seed=seed):
                params = demo.initialize(seed)
                before = params.copy()
                errors = demo.gradient_errors(params)
                self.assertEqual(len(errors), 9)
                for name, error in errors.items():
                    self.assertLess(error, 1e-7, name)
                self.assertEqual(before, params)

    def test_training_fits_xor(self):
        initial = demo.initialize()
        learned = demo.train(initial)
        self.assertLess(demo.loss(learned), 0.01)
        for x1, x2, expected in demo.XOR:
            self.assertEqual(int(demo.forward(learned, x1, x2)[-1] >= 0.5), expected)
        self.assertEqual(initial, demo.initialize())

    def test_reproducible(self):
        self.assertEqual(demo.train(demo.initialize(13), 10),
                         demo.train(demo.initialize(13), 10))
        self.assertNotEqual(demo.initialize(13), demo.initialize(14))

    def test_extreme_logits(self):
        for bias in (-1000.0, 1000.0):
            params = [0.0] * 8 + [bias]
            self.assertTrue(math.isfinite(demo.loss(params)))
            self.assertTrue(all(map(math.isfinite, demo.backward(params))))

    def test_invalid_settings(self):
        params = demo.initialize()
        with self.assertRaises(ValueError):
            demo.gradient_errors(params, 0)
        with self.assertRaises(ValueError):
            demo.train(params, -1)
        with self.assertRaises(ValueError):
            demo.train(params, rate=float("nan"))


if __name__ == "__main__":
    unittest.main()
