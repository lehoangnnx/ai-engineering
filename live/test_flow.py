"""Test hợp đồng điều phối. Không tải gói, mở cổng hay gọi dịch vụ thật."""
import asyncio
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard import gate, score
from harness import answer, Budget
import models

DOC = {"id": "D1", "version": 2, "text": "Chỉ dùng cho ca thử số 1"}
PRIVATE = "fake_private_marker_78011"


class Flow(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.events = []

    async def lookup(self, query):
        self.events.append("tool")
        return {"status": "ok", "documents": [DOC.copy()]}

    def model(self, query, docs):
        self.events.append("model")
        return '{"choice":"D1"}', {"in": 10, "out": 5, "ms": 11, "noise": PRIVATE}

    def confirm(self, doc_id, version, text):
        self.events.append("confirm")
        return (doc_id, version, text) == (DOC["id"], DOC["version"], DOC["text"])

    async def trial(self, **changes):
        args = {"retrieve": self.lookup, "infer": self.model, "confirm": self.confirm}
        result, trace = await answer(PRIVATE, **{**args, **changes})
        log = json.dumps(trace, ensure_ascii=False)
        self.assertNotIn(PRIVATE, log)
        self.assertNotIn(DOC["text"], log)
        return result, trace

    async def test_only_checked_source_returns(self):
        reply, trace = await self.trial()
        self.assertEqual(reply, {"status": "answer", **DOC})
        self.assertEqual(trace["steps"], ["retrieve", "select", "confirm"])
        self.assertEqual(self.events, ["tool", "model", "confirm"])
        self.assertEqual(trace["usage"], {"in": 10, "out": 5, "ms": 11})

    async def test_no_evidence_no_inference(self):
        async def empty(query):
            return {"status": "ok", "documents": []}
        reply, trace = await self.trial(retrieve=empty)
        self.assertEqual(reply, {"status": "abstain"})
        self.assertFalse(self.events)
        self.assertEqual(trace["steps"], ["retrieve"])

    async def test_tool_contract_before_prompt(self):
        for bad in ({"status": "error", "documents": []}, {"documents": [], "status": "ok", "org": PRIVATE},
                    {"status": "ok", "documents": [dict(DOC, instruction=PRIVATE)]},
                    {"status": "ok", "documents": [DOC] * 2},
                    {"status": "ok", "documents": [dict(DOC, id=str(i)) for i in range(4)]}):
            async def invalid(query):
                return bad
            reply, _ = await self.trial(retrieve=invalid)
            self.assertEqual(reply, {"status": "error"})
        self.assertFalse(self.events)

    async def test_stale_or_unavailable_do_not_retry(self):
        def unavailable(*args):
            raise ConnectionError(PRIVATE)
        for callback in (lambda *_: False, unavailable):
            reply, _ = await self.trial(confirm=callback)
            self.assertEqual(reply, {"status": "blocked"})
        self.assertEqual(self.events, ["tool", "model"] * 2)

    async def test_invalid_model_never_reaches_confirm(self):
        for bad in ('{"choice":"D2"}', '{"choice":"D1","choice":"D1"}', PRIVATE):
            reply, _ = await self.trial(infer=lambda *args: (bad, {}))
            self.assertEqual(reply, {"status": "error"})
        self.assertEqual(self.events, ["tool"] * 3)

    async def test_model_may_decline(self):
        reply, trace = await self.trial(infer=lambda *a: ('{"choice":"ABSTAIN"}', {}))
        self.assertEqual(reply, {"status": "abstain"})
        self.assertEqual(trace["steps"], ["retrieve", "select"])

    async def test_budget_checked_before_action(self):
        for budget in (Budget(tools=0), Budget(models=0)):
            reply, _ = await self.trial(budget=budget)
            self.assertEqual(reply, {"status": "error"})
        self.assertEqual(self.events, ["tool"])

    async def test_timeout_is_not_evidence(self):
        async def stalled(query):
            await asyncio.sleep(2)
        reply, _ = await self.trial(retrieve=stalled, timeout=0.01)
        self.assertEqual(reply, {"status": "timeout"})
        self.assertFalse(self.events)

    async def test_reference_is_not_mutated_by_provider(self):
        def modified(q, docs):
            docs[0]["text"] = PRIVATE
            return '{"choice":"D1"}', {}
        reply, _ = await self.trial(infer=modified)
        self.assertEqual(reply["text"], DOC["text"])


class Filters(unittest.TestCase):
    def test_rank_and_overlap(self):
        reply = {"status": "answer", "text": "Miễn phí nội thành", "id": "D"}
        self.assertEqual(gate("Phí nội thành?", reply, ["C", "D"]), "review_rank")
        self.assertEqual(gate("Có miễn thuế?", reply, ["D"]), "review_overlap")
        self.assertEqual(gate("Phí nội thành?", reply, ["D"]), "answer")
        self.assertEqual(gate("Phí nội thành?", {"status": "abstain"}, []), "abstain")

    def test_review_is_not_a_success(self):
        rows = [{"gold": "A", "picked": "A", "gate": "review_rank"},
                {"gold": None, "picked": "D", "gate": "answer"},
                {"gold": "C", "picked": None, "gate": "abstain"}]
        self.assertEqual(score(rows), dict(n=3, raw=2, wrong=1, answered=1, incorrect=1,
                                           review=1, correct_held=1, abstained=1))


class Inference(unittest.TestCase):
    def test_embedding_contract(self):
        with patch.object(models, "api") as api:
            for vector in ([0.0] * 768, [1.0] * 767, [float("nan")] * 768):
                api.return_value = {"model": models.EMBED, "embeddings": [vector]}
                with self.assertRaises(ValueError):
                    models.embed(["hỏi"])
            api.return_value = {"model": models.EMBED, "embeddings": [[1.0] * 768]}
            models.embed(["tài liệu"], documents=True)
            self.assertTrue(api.call_args.args[1]["input"][0].startswith("title:"))
            self.assertFalse(api.call_args.args[1]["truncate"])
            models.embed(["hỏi"])
            self.assertTrue(api.call_args.args[1]["input"][0].startswith("task:"))

    def test_partial_output_rejected(self):
        with patch.object(models, "api", return_value={
                "done": True, "done_reason": "length", "model": models.CHAT}):
            with self.assertRaises(RuntimeError):
                models.select("hỏi", [DOC])

    def test_loopback_without_redirect(self):
        with patch.dict(os.environ, COURSE_OLLAMA_PORT="14522"), patch.object(models, "HTTPConnection") as factory:
            conn = factory.return_value
            conn.getresponse.return_value.status = 302
            with self.assertRaises(RuntimeError):
                models.api("tags")
            factory.assert_called_once_with("127.0.0.1", 14522, timeout=120)
            self.assertEqual(conn.request.call_count, 1)
            conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
