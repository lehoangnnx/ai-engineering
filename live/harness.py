"""Ràng buộc lần gọi công cụ, ngân sách, quyết định và bằng chứng trước khi trả."""
import asyncio
from dataclasses import dataclass

from policy import parse_choice, deliver


@dataclass
class Budget:
    tools: int = 1
    models: int = 1

    def take(self, field):
        if field not in {"tools", "models"} or getattr(self, field) < 1:
            raise RuntimeError("budget_exhausted")
        setattr(self, field, getattr(self, field) - 1)


async def answer(query, retrieve, infer, confirm, budget=None, timeout=150):
    budget = budget or Budget()
    events = []
    candidates = []
    usage = {}

    async def step():
        nonlocal candidates, usage
        budget.take("tools")
        events.append("retrieve")
        payload = await retrieve(query)
        if (type(payload) is not dict or set(payload) != {"status", "documents"}
                or payload["status"] != "ok" or type(payload["documents"]) is not list
                or len(payload["documents"]) > 3):
            raise ValueError("unexpected_tool_payload")
        docs = payload["documents"]
        # Kiểm tra toàn bộ cấu trúc ngay trước khi chuyển cho mô hình.
        parse_choice('{"choice":"ABSTAIN"}', docs)
        if not docs:
            return {"status": "abstain"}
        candidates = [dict(x) for x in docs]
        budget.take("models")
        events.append("select")
        raw, usage = await asyncio.to_thread(infer, query, [dict(x) for x in candidates])
        decision = parse_choice(raw, candidates)

        def recheck(*args):
            events.append("confirm")
            return confirm(*args)

        result = await asyncio.to_thread(deliver, decision, candidates, recheck)
        return result

    try:
        result = await asyncio.wait_for(step(), timeout)
    except (TimeoutError, asyncio.TimeoutError):
        result = {"status": "timeout"}
    except Exception:
        result = {"status": "error"}
    # Không ghi prompt, nội dung ứng viên, chuỗi lỗi hoặc mật khẩu.
    trace = {"steps": events.copy(), "ids": [d["id"] for d in candidates],
             "status": result["status"], "choice": result.get("id"),
             "usage": {k: usage[k] for k in ("in", "out", "ms")
                       if type(usage) is dict and type(usage.get(k)) is int}}
    return result, trace
