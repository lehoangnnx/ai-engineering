"""Launch only disposable loopback services and record measured output."""
from contextlib import ExitStack
from pathlib import Path
import importlib
import json
import os
import secrets
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "live"))
from run import container, pull_chat, PG, OLLAMA


def main(name):
    if name not in {f"D{i}" for i in range(1, 8)} or not __debug__:
        raise ValueError(name)
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    config = {}
    if name in {"D1", "D2", "D4", "D5", "D7"}:
        os.environ["COURSE_CHAT_MODEL"] = "qwen3:1.7b"
    start = time.monotonic()
    with ExitStack() as stack:
        if name in {"D2", "D4", "D7"}:
            password = secrets.token_hex(18)
            _, port = stack.enter_context(container(
                PG, 5432, {"POSTGRES_PASSWORD":password},
                ["pg_isready","-h","127.0.0.1","-U","postgres"]))
            config["db"] = dict(host="127.0.0.1", port=port, user="postgres",
                                dbname="postgres", password=password, connect_timeout=10)
        if name == "D1":
            password = secrets.token_hex(18)
            _, port = stack.enter_context(container(
                "neo4j:5.26-community", 7687,
                {"NEO4J_AUTH":"neo4j/"+password,
                 "NEO4J_server_memory_heap_initial__size":"256m",
                 "NEO4J_server_memory_heap_max__size":"512m",
                 "NEO4J_server_memory_pagecache_size":"128m"},
                ["bash","-c","echo > /dev/tcp/127.0.0.1/7687"]))
            config["neo"] = (port,password)
        versions = {}
        if name in {"D1", "D2", "D4", "D5", "D7"}:
            cid, port = stack.enter_context(container(
                OLLAMA,11434,{"OLLAMA_NUM_PARALLEL":"1"},["ollama","list"]))
            os.environ["COURSE_OLLAMA_PORT"] = str(port)
            from models import CHAT, EMBED, api
            if name != "D7":
                pull_chat(cid, CHAT)
            if name in {"D1", "D7"}:
                pull_chat(cid, EMBED)
            versions = {m["name"]:m["digest"] for m in api("tags")["models"]}
            print("MODELS", versions)
        data = importlib.import_module(name).run(out, **config)
    report = dict(project=name, revision=os.environ.get("GITHUB_SHA","local"),
                  model_digests=versions, elapsed_s=round(time.monotonic()-start,2), result=data)
    (out / (name+".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print("FIELD",json.dumps(report,ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
