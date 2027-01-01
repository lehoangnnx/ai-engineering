"""Biến thể P2. Dùng chung phần kiểm tra giao thức của server gốc."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

path = Path(__file__).resolve().parents[2] / "deep/mcp/server.py"
spec = spec_from_file_location("orders", path)
server = module_from_spec(spec)
spec.loader.exec_module(server)
server.ORDERS[("sen", "ORD-9")] = "sent"
WINDOWS = {("sen", "ORD-7"): "2027-01-04"}
TOOL = dict(server.TOOL, name="lookup_delivery_window",
            description="Tra ngày giao dự kiến của một đơn trong tổ chức hiện tại.")


def dispatch(message):
    params = message.get("params") if isinstance(message, dict) else None
    if (isinstance(params, dict) and message.get("method") == "tools/call"
            and params.get("name") == TOOL["name"]):
        # Tái sử dụng xác thực đầu vào và tra cứu có kiểm tra phạm vi.
        lookup = dict(message, params=dict(params, name=server.TOOL["name"]))
        reply = server.dispatch(lookup)
        if reply is None or "error" in reply or reply["result"]["isError"]:
            return reply
        if reply["result"]["structuredContent"]["status"] == "not_found":
            return reply
        date = WINDOWS.get((server.SCOPE, params["arguments"]["order_id"]))
        result = {"status": "pending"} if date is None else {"status": "scheduled", "date": date}
        return server.done(message["id"], isError=False, structuredContent=result,
                           content=[{"type": "text", "text": json.dumps(result)}])
    reply = server.dispatch(message)
    if reply and "tools" in reply.get("result", {}):
        reply["result"]["tools"].append(TOOL)
    return reply


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        try:
            answer = dispatch(json.loads(line.decode("utf-8")))
        except (UnicodeError, ValueError):
            answer = server.error(None, -32700, "Parse error")
        if answer is not None:
            print(json.dumps(answer), flush=True)
