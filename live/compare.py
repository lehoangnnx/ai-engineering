"""Một lần chạy cho một mô hình trên hạ tầng thật. Nhật ký chỉ ghi mã và số đo."""
import asyncio
from functools import partial
import json
import os
from pathlib import Path
import sys
from time import perf_counter

from mcp import Client, StdioServerParameters

from evaluate import retrieve, probe, log
from harness import answer
from models import CHAT, api, select
from prompts import ROUTE, SOURCE
from store import confirm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "labs/local-llm"))
from chat import make_request, parse
from demo import CASES, baseline


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def classify(text, guided):
    request = make_request(CHAT, text)
    request["options"].update(seed=17, num_ctx=2048, num_predict=80)
    if CHAT.startswith("qwen3:"):
        request["think"] = False
    if guided:
        request["messages"][0]["content"] = ROUTE
        request["messages"][1]["content"] = json.dumps({"ticket": text}, ensure_ascii=False)
    reply = api("chat", request)
    if (reply.get("model") != CHAT or reply.get("done_reason") != "stop"
            or reply["eval_count"] <= 0 or reply["prompt_eval_count"] <= 0):
        raise RuntimeError("Thiếu bằng chứng phân loại")
    result = parse(json.dumps(reply))
    return [result["label"], result["requires_human"]], [
        reply["prompt_eval_count"], reply["eval_count"], round(reply["total_duration"]/1e6)]


def tickets():
    for key, text, label, human in CASES:
        a, ua = classify(text, False)
        b, ub = classify(text, True)
        rule = baseline(text)
        log("ROUTE", key=key, gold=[label, human], a=a, b=b, ua=ua, ub=ub,
            simple=[rule["label"], rule["requires_human"]])


async def choose(query, data, guided):
    async def cached(text):
        assert text == query
        return data
    infer = partial(select, instruction=SOURCE) if guided else select
    result, trace = await answer(query, cached, infer, confirm)
    if result["status"] not in ("answer", "abstain") or not trace["usage"].get("out"):
        raise RuntimeError("Không chấm khi lỗi kỹ thuật")
    return result, [trace["usage"][k] for k in ("in", "out", "ms")]


async def measure(key, query, gold, fetch):
    start = perf_counter()
    data = await fetch(query)
    ms = round((perf_counter() - start)*1000)
    ids = [d["id"] for d in data["documents"]]
    a, ua = await choose(query, data, False)
    b, ub = await choose(query, data, True)
    log("PICK", key=key, gold=gold, ranks=ids, a=a.get("id"), b=b.get("id"),
        ua=ua, ub=ub, fetch_ms=ms)


async def main():
    if "COURSE_ADMIN_DSN" in os.environ or not __debug__:
        raise RuntimeError("Cần quyền đọc riêng và bật kiểm tra")
    allowed = {r["id"]: {k: r[k] for k in ("id", "version", "text")}
               for r in read("documents.json") if r["tenant"] == "sen" and r["active"]}
    params = StdioServerParameters(command=sys.executable, args=["-B", str(HERE / "mcp_server.py")],
                                   env={k: os.environ[k] for k in
                                        ("COURSE_READER_DSN", "COURSE_OLLAMA_PORT")})
    tickets()
    async with Client(params) as client:
        await probe(client, allowed)
        fetch = partial(retrieve, client, allowed)
        for pair in read("challenge.json"):
            await measure(pair["id"] + "+", pair["inside"], pair["source"], fetch)
            await measure(pair["id"] + "-", pair["outside"], None, fetch)
    log("COMPLETE", model=CHAT)


if __name__ == "__main__":
    asyncio.run(main())
