"""Một model, một tập, một phương pháp. Không ghi câu hỏi hoặc toàn văn nguồn."""
import asyncio
import json
from pathlib import Path
import os
import sys
from time import perf_counter

from mcp import Client, StdioServerParameters
from compare import classify
from evaluate import HERE, log, probe, retrieve
import general
import counterfactual
import joint

from harness import answer
from models import CHAT, select
from reviewed import audit, recommend
from score import rag, routing, decision, unique
from store import confirm
from study_spec import items

METHOD = {"G": general, "H": counterfactual, "I": joint}


async def pick(query, payload, arm):
    proof = {}

    async def fetched(text):
        assert query == text
        return payload

    def infer(text, docs):
        raw, info = (METHOD[arm].select_source if arm in METHOD else select)(text, docs)
        if arm in METHOD:
            proof.update(best=info["best"], coverage=info["coverage"])
        return raw, info

    result, trace = await answer(query, fetched, infer, confirm)
    if result["status"] not in ("answer", "abstain") or not trace["usage"].get("out"):
        raise RuntimeError("Lỗi kỹ thuật khi chọn hoặc xác minh")
    selected = result.get("id")
    if arm == "E":
        proof["raw"] = selected
        if selected and audit(query, result["text"]):
            selected = None
    usage = [trace["usage"][k] for k in ("in", "out", "ms")]
    return dict(pred=selected, proof=proof, usage=usage)


def route(text, arm):
    if arm == "E":
        raw, usage = classify(text, True)
        return dict(pred=recommend(text, raw), proof={"raw": raw}, usage=usage)
    out, event, usage = METHOD[arm].route_ticket(text)
    return dict(pred=out, proof={"event": event}, usage=[usage[k] for k in ("in", "out", "ms")])


async def main(batch, arm, handoff=None):
    if not __debug__ or "COURSE_ADMIN_DSN" in os.environ or arm not in ("E", "G", "H", "I", "P"):
        raise RuntimeError("Kiểm tra chế độ và quyền đọc")
    docs, questions, tickets = items(batch)
    meta = {}
    if arm == "P":
        assert CHAT == "qwen3.5:9b" and handoff
        packet = json.loads(Path(handoff).read_text(encoding="utf-8"), object_pairs_hook=unique)
        assert packet["batch"] == batch and packet["model"] == "qwen3.5:4b"
        assert list(packet["rows"]) == list(tickets)
        meta = dict(ticket_model=packet["model"], ticket_digest=packet["digest"])
    log("STUDY", model=CHAT, batch=batch, arm=arm, **meta)
    tq, tt = [], []
    for key, (text, gold) in tickets.items():
        output = packet["rows"][key] if arm == "P" else route(text, arm)
        record = dict(key=key, gold=gold, **output)
        log("CLASS", **record)
        tt.append(record)
    params = StdioServerParameters(command=sys.executable, args=["-B", str(HERE / "mcp_server.py")],
                                   env={k: os.environ[k] for k in
                                        ("COURSE_READER_DSN", "COURSE_OLLAMA_PORT")})
    async with Client(params) as client:
        await probe(client, docs)
        for key, (query, gold) in questions.items():
            start = perf_counter()
            payload = await retrieve(client, docs, query)
            ms = round((perf_counter() - start)*1000)
            result = await pick(query, payload, "G" if arm == "P" else arm)
            record = dict(key=key, gold=gold, ranks=[d["id"] for d in payload["documents"]],
                          fetch_ms=ms, **result)
            log("QA", **record)
            tq.append(record)
    q, t = rag(tq, "pred"), routing(tt, "pred")
    log("STUDY_RESULT", qa=q, ticket=t, gate=decision(q, t))
    log("COMPLETE", model=CHAT)


if __name__ == "__main__":
    asyncio.run(main(*sys.argv[1:]))
