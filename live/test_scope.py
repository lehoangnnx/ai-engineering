"""Các ca hồi quy hợp đồng giữa giao diện và agent."""
import unittest
from unittest.mock import AsyncMock, Mock
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scoped import scoped_answer, Context


class ScopeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.docs = [{"id": "P1", "version": 2, "text": "Thông thường"},
                     {"id": "P2", "version": 1, "text": "Có khắc tên"}]
        self.fetch = AsyncMock(return_value={"status": "ok", "documents": self.docs})
        self.infer = Mock(return_value=('{"choice":"P2"}', {}))
        self.confirm = Mock(return_value=True)

    async def ask(self, target):
        return await scoped_answer(target, "Tôi có trả được hàng?", self.fetch, self.infer, self.confirm)

    async def test_invalid_scope_skips_network(self):
        for target in (None, Context("may", "delivery", "local"), Context("sen", "return", "headphones")):
            result, steps = await self.ask(target)
            self.assertIn(result["status"], ("blocked", "clarify"))
            self.assertFalse(steps)
        self.fetch.assert_not_called()
        self.infer.assert_not_called()
        self.confirm.assert_not_called()

    async def test_filter_before_inference(self):
        result, _ = await self.ask(Context("sen", "return", "keyboard-engraved"))
        self.assertEqual(self.infer.call_args.args[1], self.docs[1:])
        self.assertEqual(result["id"], "P2")
        self.confirm.assert_called_once_with("P2", 1, "Có khắc tên")

    async def test_known_id_new_version_needs_metadata(self):
        self.docs[1]["version"] = 2
        result, _ = await self.ask(Context("sen", "return", "keyboard-engraved"))
        self.assertEqual(result["status"], "abstain")
        self.infer.assert_not_called()

    async def test_no_general_policy_as_fallback(self):
        result, _ = await self.ask(Context("sen", "return", "keyboard-standard"))
        self.assertEqual(result, {"status": "error"})
        self.confirm.assert_not_called()


if __name__ == "__main__":
    unittest.main()
