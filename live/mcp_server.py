"""Tiến trình con chỉ đọc của bài RAG. stdout dành riêng cho MCP."""
import os
from typing import Literal, Any
from mcp.server import MCPServer

from models import embed
from store import search

app = MCPServer("sen-catalog")


@app.tool()
def retrieve(query: str, mode: Literal["hybrid", "lexical"] = "hybrid") -> dict[str, Any]:
    """Tìm tối đa ba đoạn chính sách theo câu hỏi, trong phạm vi đã xác thực."""
    if not query.strip() or len(query) > 280 or any(ord(c) < 32 for c in query):
        return {"status": "invalid", "documents": []}
    vector = embed([query])[0] if mode == "hybrid" else []
    return {"status": "ok", "documents": search(query, vector, 3, mode)}


if __name__ == "__main__":
    if "COURSE_ADMIN_DSN" in os.environ:
        raise SystemExit("Không được chuyển tài khoản quản trị cho máy chủ MCP")
    app.run()
