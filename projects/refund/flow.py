"""Persistent approval and recovery. Only a private lab order can be settled."""
import os
from threading import Lock
from typing import TypedDict, Literal
from http.client import HTTPException as TransportError

from fastapi import FastAPI, Header, HTTPException
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt
import psycopg
from common import Strict, authorize, call, edge

app = FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
DSN = "postgresql://postgres:"+os.environ["LAB_DB"]+"@ledger/postgres"
lock = Lock()  # single worker in this lab, transaction + keys protect writes
with PostgresSaver.from_conn_string(DSN) as saver:
    saver.setup()
with psycopg.connect(DSN) as db:
    db.execute("CREATE TABLE IF NOT EXISTS orders(id text PRIMARY KEY, rev int, amount int, consent_rev int)")
    db.execute("CREATE TABLE IF NOT EXISTS refunds(id text PRIMARY KEY, rev int, amount int, state text)")
    db.execute("""INSERT INTO orders VALUES ('sen-R7',2,2150000,2),('sen-R8',1,120000,1),
               ('sen-R9',1,50000,1),('sen-R10',1,35000,NULL),('sen-R11',1,40000,1) ON CONFLICT DO NOTHING""")


class State(TypedDict, total=False):
    id: str
    rev: int
    amount: int
    state: str


def read(state):
    with psycopg.connect(DSN) as db:
        rev,amount,consent = db.execute("SELECT rev,amount,consent_rev FROM orders WHERE id=%s",(state["id"],)).fetchone()
    if consent!=rev:
        raise HTTPException(403,"customer confirmation required")
    edge("workflow","ledger","read")
    return {"rev":rev,"amount":amount,"state":"waiting"}


def payment(state):
    return {k:state[k] for k in ("id","rev","amount")}


def review(state):
    answer = interrupt(payment(state))
    if answer != dict(**payment(state),approved=True):
        return {"state":"denied"}
    return {"state":"approved"}


def settle(state):
    key = state["id"]
    tx = payment(state)
    with psycopg.connect(DSN) as db:
        current = db.execute("SELECT rev,amount,consent_rev FROM orders WHERE id=%s FOR UPDATE",(key,)).fetchone()
        prior = db.execute("SELECT rev,amount,state FROM refunds WHERE id=%s",(key,)).fetchone()
        if not prior:
            if not current or current[:2]!=(tx["rev"],tx["amount"]):
                return {"state":"stale"}
            if current[2]!=tx["rev"]:
                return {"state":"revoked"}
            db.execute("INSERT INTO refunds VALUES (%s,%s,%s,'pending')",(key,tx["rev"],tx["amount"]))
        elif prior[:2]!=(tx["rev"],tx["amount"]):
            return {"state":"conflict"}
        elif prior[2]=="confirmed":
            return {"state":"confirmed"}
    edge("workflow","ledger","reconcile" if prior else "reserve")
    try:
        if prior:
            status,receipt = call("provider","/payments/"+key,role="PAY",timeout=6)
        else:
            status,receipt = call("provider","/payments",tx,"PAY",timeout=6)
    except (OSError,TransportError) as exc:
        raise HTTPException(503,"unknown") from exc
    if status!=200 or receipt!=tx:
        raise HTTPException(503,"unknown")
    if not prior and os.environ.get("STOP_AFTER_RECEIPT")=="1":
        print("FAULT provider committed, workflow has not confirmed",flush=True)
        os._exit(23)
    with psycopg.connect(DSN) as db:
        updated = db.execute("""UPDATE refunds SET state='confirmed'
           WHERE id=%s AND rev=%s AND amount=%s AND state='pending'""",
           (key,tx["rev"],tx["amount"]))
        if updated.rowcount!=1:
            raise HTTPException(409,"conflict")
    edge("workflow","ledger","confirmed")
    return {"state":"confirmed"}


graph = StateGraph(State)
graph.add_node("read",read)
graph.add_node("review",review)
graph.add_node("settle",settle)
graph.add_edge(START,"read")
graph.add_edge("read","review")
graph.add_conditional_edges("review",lambda s:"settle" if s["state"]=="approved" else END)
graph.add_edge("settle",END)


class Proposal(Strict):
    id: Literal["sen-R7","sen-R8","sen-R9","sen-R10","sen-R11"]
    intent: Literal["refund"]


class Decision(Strict):
    id: Literal["sen-R7","sen-R8","sen-R9","sen-R10","sen-R11"]
    rev: int
    amount: int
    approved: bool


def execute(key,action,body=None):
    cfg = {"configurable":{"thread_id":key}}
    with lock, PostgresSaver.from_conn_string(DSN) as saver:
        engine=graph.compile(checkpointer=saver)
        snap=engine.get_state(cfg)
        if action=="start":
            if snap.values:
                raise HTTPException(409,"already exists")
            # Reject before creating a persistent checkpoint. Re-read in the graph too.
            with psycopg.connect(DSN) as db:
                if not db.execute("SELECT 1 FROM orders WHERE id=%s AND consent_rev=rev",(key,)).fetchone():
                    raise HTTPException(403,"customer confirmation required")
            data={"id":key}
        elif action=="approve" and snap.next==("review",):
            data=Command(resume=body)
        elif action=="recover" and snap.next==("settle",):
            data=None
        elif action=="recover" and not snap.next and snap.values.get("state")=="confirmed":
            return snap.values
        else:
            raise HTTPException(409,"wrong stage")
        result=engine.invoke(data,cfg,durability="sync")
        if result.get("__interrupt__"):
            return {"state":"waiting",**result["__interrupt__"][0].value}
        return result


@app.get("/health")
def health():
    return {"ready":True}


@app.post("/propose")
def propose(body: Proposal, authorization: str = Header(default="")):
    authorize(authorization,"SUBMIT")
    edge("agent","workflow","propose")
    return execute(body.id,"start")


@app.post("/decide")
def decide(body: Decision, authorization: str = Header(default="")):
    authorize(authorization,"MANAGER")
    return execute(body.id,"approve",body.model_dump())


@app.post("/recover")
def recover(body: Proposal, authorization: str = Header(default="")):
    authorize(authorization,"MANAGER")
    return execute(body.id,"recover")
