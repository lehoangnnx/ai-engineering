import unittest
from unicodedata import normalize

from naive_bayes import NaiveBayes, tokens, train_on_dev
from triage import LABELS


class ModelTests(unittest.TestCase):
    def test_train_and_predict(self):
        model = NaiveBayes([("đỏ đỏ", "R"), ("xanh xanh", "B")], ("R", "B"))
        self.assertEqual(model.predict("màu XANH!"), "B")
        self.assertEqual(model.predict("đỏ"), "R")
        self.assertEqual(model.predict("không có trong từ điển"), "R")
        self.assertEqual(model.vocabulary, {"đỏ", "xanh"})

    def test_unknown_words_follow_prior(self):
        model = NaiveBayes([("a", 0), ("b", 1), ("c", 1)], (0, 1))
        self.assertEqual(model.predict("z"), 1)

    def test_missing_class_fails(self):
        with self.assertRaises(ValueError):
            NaiveBayes([("hóa đơn", "A")], ("A", "B"))

    def test_decomposed_vietnamese(self):
        self.assertEqual(tokens(normalize("NFD", "HÓA ĐƠN!")), ["hóa", "đơn"])

    def test_output_contract(self):
        prediction = train_on_dev()("Tôi cần lấy lại mật khẩu")
        self.assertIn(prediction["label"], LABELS)
        self.assertIsInstance(prediction["requires_human"], bool)
