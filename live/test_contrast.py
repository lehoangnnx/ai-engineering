"""Kiểm tra cả lỗi tiện tay tính từ chối do dịch vụ hỏng thành câu đúng."""
import sys
from pathlib import Path
import unittest
from unittest.mock import Mock, AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import challenge, dataset, validate


class PairTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.rows = [{"id": "C01", "source": "P1", "inside": "A?", "outside": "B?"}]
        self.fetch = AsyncMock(return_value={"status": "ok", "documents": [
            {"id": "P1", "version": 2, "text": "A."}]})

    def test_real_dataset(self):
        import json
        docs = json.loads(Path(__file__).with_name("documents.json").read_text(encoding="utf-8"))
        allowed = {d["id"] for d in docs if d["tenant"] == "sen" and d["active"]}
        self.assertTrue(dataset(allowed))

    def test_bad_labels_and_repeated_questions(self):
        for change in ({"source": "M1"}, {"outside": " a? "}, {"id": "C-1"}, {"inside": "a\nb"}):
            with self.assertRaises(ValueError):
                validate([{**self.rows[0], **change}], {"P1"})

    async def test_one_side_is_not_a_pair(self):
        for second, expected in [("P1", 0), ("ABSTAIN", 1)]:
            log = Mock()
            model = Mock(side_effect=[('{"choice":"P1"}', {"out": 1}),
                                      ('{"choice":"' + second + '"}', {"out": 1})])
            await challenge(self.rows, self.fetch, model, lambda *_: True, log)
            log.assert_called_with("PAIRS", pairs=1, both_correct=expected,
                                   inside_missed=0, outside_answered=1-expected)

    async def test_outage_cannot_score_as_abstention(self):
        log = Mock()
        model = Mock(side_effect=[('{"choice":"P1"}', {"out": 1}), TimeoutError()])
        with self.assertRaises(RuntimeError):
            await challenge(self.rows, self.fetch, model, lambda *_: True, log)
        log.assert_not_called()


if __name__ == "__main__":
    unittest.main()
