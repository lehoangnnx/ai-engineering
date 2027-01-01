"""A real stdio tool, persisted human approval and a transactional refund ledger."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import secrets
import sys
import tempfile
from typing import TypedDict
import psycopg
from psycopg.conninfo import make_conninfo
from mcp import Client, StdioServerParameters
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command, interrupt
from decide import choose


class Claim(TypedDict):
    order: str
    rev: int
    amount: int
    status: str


async def read_order(dsn):
    params = StdioServerParameters(command=sys.executable, args=["-B",str(Path(__file__).with_name("order_tool.py"))],
                                  env={"ORDER_DSN":dsn})
    async with Client(params) as client:
        result = await client.call_tool("lookup", {"order":"R7"})
        assert not result.is_error and result.structured_content
        return result.structured_content


def run(out,db):
    secret = secrets.token_hex(16)
    with psycopg.connect(**db) as admin:
        admin.execute("""
            CREATE TABLE orders(id text PRIMARY KEY, rev integer, amount integer, eligible boolean);
            INSERT INTO orders VALUES ('R7',1,2400000,true);
            CREATE VIEW visible_order AS SELECT id,rev,amount FROM orders WHERE id='R7';
            CREATE TABLE refunds(id text PRIMARY KEY, rev integer, amount integer);
            CREATE TABLE outbox(id text PRIMARY KEY REFERENCES refunds(id));
        """)
        admin.execute("CREATE ROLE order_reader LOGIN PASSWORD '"+secret+"'")
        admin.execute("GRANT SELECT ON visible_order TO order_reader")
    dsn = make_conninfo(**{**db,"user":"order_reader","password":secret})
    intent = choose("Classify the customer request into refund or delivery.",
                    "Tôi muốn hoàn tiền cho đơn bị lỗi. Please refund my order.",["refund","delivery"])
    if intent != "refund":
        raise RuntimeError("Escalation required before entering refund workflow")
    # An independent operator confirms the case type. The classifier never authorizes a payment.
    def record(state):
        with psycopg.connect(**db) as conn:
            row = conn.execute("SELECT rev,amount,eligible FROM orders WHERE id=%s FOR UPDATE",
                               (state["order"],)).fetchone()
            if row != (state["rev"],state["amount"],True):
                return "stale"
            inserted = conn.execute("""INSERT INTO refunds VALUES (%s,%s,%s)
                       ON CONFLICT DO NOTHING RETURNING id""",
                       (state["order"],state["rev"],state["amount"])).fetchone()
            if not inserted:
                prior = conn.execute("SELECT rev,amount FROM refunds WHERE id=%s",(state["order"],)).fetchone()
                return "replay" if prior==row[:2] else "conflict"
            conn.execute("INSERT INTO outbox VALUES (%s)",(state["order"],))
            return "recorded"

    def lookup(state):
        data = asyncio.run(read_order(dsn))
        return {"amount":data["amount"],"rev":data["rev"]}

    def approve(state):
        payload = {k:state[k] for k in ("order","rev","amount")}
        answer = interrupt(payload)
        if answer != {"actor":"manager","approved":payload}:
            return {"status":"denied"}
        return {"status":record(state)}

    graph = StateGraph(Claim)
    graph.add_node("read",lookup)
    graph.add_node("review",approve)
    graph.add_edge(START,"read")
    graph.add_edge("read","review")
    graph.add_edge("review",END)
    events = []
    with tempfile.TemporaryDirectory() as tmp:
        file = str(Path(tmp)/"saved.db")
        for turn in ("stale","denied","ok"):
            cfg = {"configurable":{"thread_id":turn}}
            with SqliteSaver.from_conn_string(file) as saver:
                paused = graph.compile(checkpointer=saver).invoke({"order":"R7","status":"started"},cfg)
                payload = paused["__interrupt__"][0].value
            if turn=="stale":
                with psycopg.connect(**db) as conn:
                    conn.execute("UPDATE orders SET rev=2,amount=2150000 WHERE id='R7'")
            actor = "staff" if turn=="denied" else "manager"
            # Re-open the checkpoint file using a fresh compiled graph.
            with SqliteSaver.from_conn_string(file) as saver:
                result = graph.compile(checkpointer=saver).invoke(
                    Command(resume={"actor":actor,"approved":payload}),cfg)
                events.append(result["status"])
        assert events == ["stale","denied","recorded"],events
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert list(pool.map(record,[result,result]))==["replay","replay"]
    with psycopg.connect(**db) as conn:
        ledger = conn.execute("SELECT * FROM refunds").fetchall()
        assert ledger==[("R7",2,2150000)] and conn.execute("SELECT count(*) FROM outbox").fetchone()==(1,)
    return dict(intent=intent,operator_confirmed="refund",states=events,replays=2,ledger=ledger,outbox=1)
