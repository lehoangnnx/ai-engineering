"""Teaching subset of MCP 2026-07-28 over stdio. Synthetic data, read-only."""
import json
import re
import sys

VERSION = "2026-07-28"
NS = "io.modelcontextprotocol/"
IDENTITY = {"name": "course-orders", "version": "1.0.0"}
# Practice server has a fixed identity; the request cannot change its organization.
SCOPE = "sen"
ORDERS = {("sen", "ORD-7"): "sent", ("may", "ORD-8"): "paid"}
TOOL = {
    "name": "lookup_order",
    "description": "Tra trạng thái một đơn theo mã, chỉ trong tổ chức hiện tại.",
    "inputSchema": {
        "type": "object", "additionalProperties": False,
        "properties": {"order_id": {"type": "string", "pattern": "^ORD-[0-9]{1,10}$"}},
        "required": ["order_id"],
    },
}


def error(rid, code, message, data=None):
    body = {"code": code, "message": message}
    if data is not None:
        body["data"] = data
    return {"jsonrpc": "2.0", "id": rid, "error": body}


def done(rid, **values):
    result = {"resultType": "complete", "_meta": {NS + "serverInfo": IDENTITY}, **values}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def lookup(rid, args):
    value = args.get("order_id")
    if (set(args) != {"order_id"} or type(value) is not str
            or not re.fullmatch(r"ORD-[0-9]{1,10}", value)):
        return done(rid, isError=True, content=[
            {"type": "text", "text": "Chỉ nhập order_id theo dạng ORD-7."}])
    state = ORDERS.get((SCOPE, value))
    data = {"status": "not_found"} if state is None else {"status": "ok", "state": state}
    return done(rid, isError=False, structuredContent=data,
                content=[{"type": "text", "text": json.dumps(data)}])


def dispatch(msg):
    if (type(msg) is not dict or msg.get("jsonrpc") != "2.0"
            or type(msg.get("method")) is not str):
        return error(None, -32600, "Invalid Request")
    if "id" not in msg:
        return None  # Notifications do not receive responses.
    rid = msg["id"]
    if type(rid) not in (str, int):
        return error(None, -32600, "Invalid Request")
    method = msg["method"]
    params = msg.get("params")
    meta = params.get("_meta") if type(params) is dict else None
    if (type(meta) is not dict or type(meta.get(NS + "protocolVersion")) is not str
            or type(meta.get(NS + "clientCapabilities")) is not dict):
        return error(rid, -32602, "Invalid params")
    version = meta[NS + "protocolVersion"]
    if version != VERSION:
        return error(rid, -32022, "Unsupported protocol version",
                     {"supported": [VERSION], "requested": version})
    if method == "server/discover":
        return done(rid, supportedVersions=[VERSION], capabilities={"tools": {}})
    if method == "tools/list":
        if "cursor" in params:
            return error(rid, -32602, "Unexpected cursor")
        return done(rid, tools=[TOOL])
    if method == "tools/call":
        args = params.get("arguments", {})
        if params.get("name") != TOOL["name"] or type(args) is not dict:
            return error(rid, -32602, "Invalid params")
        return lookup(rid, args)
    return error(rid, -32601, "Method not found")


def serve():
    for line in sys.stdin.buffer:
        try:
            response = dispatch(json.loads(line.decode("utf-8")))
        except (ValueError, UnicodeError):
            response = error(None, -32700, "Parse error")
        if response is not None:
            print(json.dumps(response, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    serve()
