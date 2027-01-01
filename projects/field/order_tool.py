"""A read-only MCP server. No administrator DSN is passed to this process."""
import os
import psycopg
from mcp.server import MCPServer

app = MCPServer("orders")


@app.tool()
def lookup(order: str) -> dict[str,int]:
    """Read a synthetic return request within the current reader's scope."""
    with psycopg.connect(os.environ["ORDER_DSN"]) as db:
        row = db.execute("SELECT rev,amount FROM visible_order WHERE id=%s",(order,)).fetchone()
    return {"rev":row[0],"amount":row[1]} if row else {}


if __name__ == "__main__":
    app.run()
