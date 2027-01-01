"""Thí nghiệm tùy chọn cho Python 3.11+ và mcp 2.4.1, không dùng tài khoản thật."""
import asyncio
from importlib.metadata import PackageNotFoundError, version

from systems import register_order_tool

if __name__ == "__main__":
    try:
        installed = version("mcp")
    except PackageNotFoundError:
        raise SystemExit("Chưa có gói mcp. Xem deep/mcp/README.md, mục SDK.")
    if not __debug__ or installed != "2.4.1":
        raise SystemExit("Dùng mcp==2.4.1 trong môi trường riêng, bỏ cờ -O.")

    from mcp import Client
    from mcp.server import MCPServer

    app = MCPServer("Course")
    register_order_tool(app, "sen", {("sen", "ORD-7"): {"state": "sent"},
                                     ("may", "ORD-8"): {"state": "paid"}})

    async def probe():
        async with Client(app) as client:
            print(version("mcp"), "in-process", client.protocol_version)
            tools = (await client.list_tools()).tools
            assert [tool.name for tool in tools] == ["lookup_order"]
            assert tools[0].output_schema, "SDK không phát sinh output schema"
            rows = []
            for value in ("ORD-7", "ORD-8", "ORD-404", "7"):
                r = await client.call_tool("lookup_order", {"order_id": value})
                print(value, r.is_error, r.structured_content)
                assert not r.is_error
                rows.append(r.structured_content)
            assert rows[0] == {"status": "ok", "state": "sent"}
            assert rows[1] == rows[2] == {"status": "not_found"}
            assert rows[3] == {"status": "invalid_input"}
            # Quan sát chính sách xử lý trường thừa của SDK. Dù bỏ qua hay từ chối,
            # trường do phía gọi chèn vào cũng không được làm đổi phạm vi.
            r = await client.call_tool("lookup_order", {"order_id": "ORD-8", "tenant": "may"})
            print("extra", r.is_error, r.structured_content)
            assert r.is_error or r.structured_content == {"status": "not_found"}

    asyncio.run(probe())
