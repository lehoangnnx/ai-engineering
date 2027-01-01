"""Một lần chạy cho một mô hình trên hạ tầng thật. Nhật ký chỉ ghi mã và số đo."""
import asyncio
from functools import partial
import json
import os
from pathlib import Path
import sys
from time import perf_counter

from mcp import Client, StdioServerParameters

from evaluate import retrieve, probe, log as write_event
from harness import answer
from models import CHAT, api, select
from prompts import ROUTE, SOURCE
from conditions import classify_rules, route, unsupported
from store import confirm
from revision import gaps as revised_gaps, route_again, policy
from reviewed import audit, assess, recommend
from sufficient import reason as infer_reason, supports

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "labs/local-llm"))
from chat import make_request, parse
from demo import CASES, baseline
from score import groups, rag, routing


def summarize(rows, semantic):
    for group, items in groups(rows).items():
        ticket = group in {"J", "L", "H", "K"}
        arms = ("rules", "a", "b", "c", "d", "e", "e_rules") if ticket else (
            "rules", "a", "b", "guarded_b", "c", "d", "e")
        for arm in (("f",) if semantic else arms):
            score = routing(items, arm) if ticket else rag(items, arm)
            write_event("SCORE", group=group, arm=arm, **score)


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def classify(text, guided):
    request = make_request(CHAT, text)
    request["options"].update(seed=17, num_ctx=2048, num_predict=80)
    if CHAT.startswith(("qwen3:", "qwen3.5:")) and not CHAT.endswith("-instruct"):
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


def tickets(phase, semantic, log):
    new = [] if phase == "regression" else read(phase + "/tickets.json")
    rows = ([] if phase == "exam" else CASES) + [(t["id"], t["text"], t["label"], t["human"]) for t in new]
    for key, text, label, human in rows:
        if semantic:
            result, trigger, usage = infer_reason(text)
            log("INTENT", key=key, gold=[label, human], f=result, trigger=trigger,
                uf=[usage[k] for k in ("in", "out", "ms")])
            continue
        a, ua = classify(text, False)
        b, ub = classify(text, True)
        rule = baseline(text)
        topic, reason = classify_rules(text)
        label_e, risk_e = assess(text)
        log("ROUTE", key=key, gold=[label, human], a=a, b=b, ua=ua, ub=ub,
            c=route(text, b), rules=[topic or "other", bool(reason)], reason=reason,
            simple=[rule["label"], rule["requires_human"]], d=route_again(text, b),
            e=recommend(text, b), e_rules=[label_e or "other", bool(risk_e)],
            revised_rules=[policy(text)[0] or "other", bool(policy(text)[1])])


async def choose(query, data, guided):
    async def cached(text):
        assert text == query
        return data
    infer = partial(select, instruction=SOURCE) if guided else select
    result, trace = await answer(query, cached, infer, confirm)
    if result["status"] not in ("answer", "abstain") or not trace["usage"].get("out"):
        raise RuntimeError("Không chấm khi lỗi kỹ thuật")
    return result, [trace["usage"][k] for k in ("in", "out", "ms")]


async def measure(key, query, gold, fetch, semantic, log):
    start = perf_counter()
    data = await fetch(query)
    ms = round((perf_counter() - start)*1000)
    ids = [d["id"] for d in data["documents"]]
    if semantic:
        async def first(text):
            assert text == query
            return {"status": data["status"], "documents": data["documents"][:1]}
        result, trace = await answer(query, first, supports, confirm)
        if result["status"] not in ("answer", "abstain") or not trace["usage"].get("out"):
            raise RuntimeError("Không chấm khi lỗi kỹ thuật")
        log("SINGLE", key=key, gold=gold, ranks=ids, f=result.get("id"),
            uf=[trace["usage"][k] for k in ("in", "out", "ms")], fetch_ms=ms)
        return
    a, ua = await choose(query, data, False)
    b, ub = await choose(query, data, True)
    gaps = {doc["id"]: unsupported(query, doc["text"]) for doc in data["documents"]}
    # C chỉ giữ hoặc loại đề xuất A theo các điều kiện xuất hiện trong đoạn.
    c = a.get("id")
    if c is not None and gaps[c]:
        c = None
    guarded_b = b.get("id")
    if guarded_b is not None and gaps[guarded_b]:
        guarded_b = None
    # Dùng cùng top 3 để đo giá trị của LLM so với một luật độc lập.
    rules = next((i for i in ids if not gaps[i]), None)
    detail = revised_gaps(query, a["text"]) if a.get("id") else []
    revised = None if detail else a.get("id")
    last_gaps = audit(query, a["text"]) if a.get("id") else []
    e = None if last_gaps else a.get("id")
    for pick in {c, guarded_b, rules, revised, e} - {None}:
        doc = next(d for d in data["documents"] if d["id"] == pick)
        if confirm(doc["id"], doc["version"], doc["text"]) is not True:
            raise RuntimeError("Không chấm khi nguồn hết hiệu lực")
    log("PICK", key=key, gold=gold, ranks=ids, a=a.get("id"), b=b.get("id"),
        ua=ua, ub=ub, fetch_ms=ms, c=c, guarded_b=guarded_b, rules=rules, gaps=gaps,
        d=revised, detail=detail, e=e, last_gaps=last_gaps)


async def main():
    if "COURSE_ADMIN_DSN" in os.environ or not __debug__:
        raise RuntimeError("Cần quyền đọc riêng và bật kiểm tra")
    allowed = {r["id"]: {k: r[k] for k in ("id", "version", "text")}
               for r in read("documents.json") if r["tenant"] == "sen" and r["active"]}
    params = StdioServerParameters(command=sys.executable, args=["-B", str(HERE / "mcp_server.py")],
                                   env={k: os.environ[k] for k in
                                        ("COURSE_READER_DSN", "COURSE_OLLAMA_PORT")})
    semantic = sys.argv[1] == "semantic"
    phase = "validation" if semantic else sys.argv[1]
    rows = {}

    def log(name, **kwargs):
        write_event(name, **kwargs)
        rows.setdefault(name, []).append(kwargs)

    assert phase in ("validation", "extension", "regression", "exam")
    log("ROUND", phase=phase, revision="F" if semantic else "E")
    tickets(phase, semantic, log)
    async with Client(params) as client:
        await probe(client, allowed)
        fetch = partial(retrieve, client, allowed)
        run = partial(measure, fetch=fetch, semantic=semantic, log=log)
        if phase == "validation":
            for case in read("cases.json") + read("transfer.json"):
                await run(case["id"], case["query"], case["gold"])
        extra = [] if phase == "regression" else read(phase + "/pairs.json")
        initial = [] if phase == "exam" else read("challenge.json")
        for pair in initial + extra:
            await run(pair["id"] + "+", pair["inside"], pair["source"])
            await run(pair["id"] + "-", pair["outside"], None)
    summarize(rows, semantic)
    log("COMPLETE", model=CHAT)


if __name__ == "__main__":
    asyncio.run(main())
