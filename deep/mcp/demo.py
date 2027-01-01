"""Client for the exercise. Send one request per line to a local child process."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

VERSION = "2026-07-28"
NS = "io.modelcontextprotocol/"


def request(rid, method, **params):
    meta = {NS + "protocolVersion": VERSION, NS + "clientCapabilities": {},
            NS + "clientInfo": {"name": "course-reader", "version": "1.0.0"}}
    return {"jsonrpc": "2.0", "id": rid, "method": method, "params": {"_meta": meta, **params}}


def call(rid, **arguments):
    return request(rid, "tools/call", name="lookup_order", arguments=arguments)


def match(messages, replies):
    waiting = {}
    for msg in messages:
        if "id" not in msg:
            continue
        key = msg["id"]
        if type(key) not in (int, str) or key in waiting:
            raise ValueError("Invalid or duplicate request ID")
        waiting[key] = msg
    result = {}
    for reply in replies:
        if type(reply) is not dict or reply.get("jsonrpc") != "2.0":
            raise ValueError("Bad response envelope")
        key = reply.get("id")
        if type(key) not in (str, int) or key not in waiting:
            raise ValueError("Unknown or duplicate response ID")
        if ("error" in reply) == ("result" in reply):
            raise ValueError("Expected either result or error")
        if "result" in reply:
            body = reply["result"]
            if type(body) is not dict or body.get("resultType", "complete") != "complete":
                raise ValueError("Exercise supports completed results only")
        result[key] = reply
        del waiting[key]
    if waiting:
        raise ValueError("Missing response")
    return result


def exchange(messages, show=False):
    wire = "".join(json.dumps(m) + "\n" for m in messages)
    child = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("server.py"))],
                           input=wire, capture_output=True, encoding="utf-8", timeout=8, check=True)
    replies = [json.loads(s) for s in child.stdout.splitlines()]
    if show:
        for msg in messages:
            print("→", json.dumps(msg, ensure_ascii=False))
        for reply in replies:
            print("←", json.dumps(reply, ensure_ascii=False))
    return match(messages, replies)


def examples():
    wrong = call(6, order_id="ORD-7")
    del wrong["params"]["_meta"][NS + "clientCapabilities"]
    other = request(7, "server/discover")
    other["params"]["_meta"][NS + "protocolVersion"] = "2099-01-01"
    return [request(1, "server/discover"), request(2, "tools/list"),
            call(3, order_id="ORD-7"), call(4, order_id="ORD-8"),
            call(5, order_id="ORD-7", tenant="may"), wrong, other]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--wire", action="store_true", help="In từng thông điệp JSON-RPC")
    replies = exchange(examples(), parser.parse_args().wire)
    for key in sorted(replies):
        reply = replies[key]
        if "error" in reply:
            detail = f"JSON-RPC {reply['error']['code']}"
        else:
            r = reply["result"]
            if "supportedVersions" in r:
                detail = r["supportedVersions"][0]
            elif "tools" in r:
                detail = r["tools"][0]["name"]
            elif r.get("isError"):
                detail = "tool_error"
            else:
                detail = r["structuredContent"]
        print(key, detail)


if __name__ == "__main__":
    main()
