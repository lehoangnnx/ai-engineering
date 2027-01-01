"""HTTP payment simulator, independent of workflow and its PostgreSQL instance."""
from contextlib import closing
import sqlite3
from fastapi import FastAPI, Header, HTTPException
from pydantic import Field
from common import Strict, authorize, edge

app = FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
DB = "/data/receipts.db"
with closing(sqlite3.connect(DB)) as db, db:
    db.execute("""CREATE TABLE IF NOT EXISTS paid(
        id TEXT PRIMARY KEY, rev INTEGER, amount INTEGER, calls INTEGER)""")


class Payment(Strict):
    id: str = Field(pattern=r"^sen-R[0-9]+$")
    rev: int = Field(ge=1)
    amount: int = Field(gt=0)


@app.get("/health")
def health():
    return {"ready":True}


@app.post("/payments")
def pay(tx: Payment, authorization: str = Header(default="")):
    authorize(authorization,"PAY")
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("""INSERT INTO paid VALUES(?,?,?,1)
                    ON CONFLICT(id) DO UPDATE SET calls=calls+1""",(tx.id,tx.rev,tx.amount))
        if db.execute("SELECT rev,amount FROM paid WHERE id=?",(tx.id,)).fetchone()!=(tx.rev,tx.amount):
            raise HTTPException(409,"different payment")
    edge("workflow","provider","submit")
    return tx.model_dump()


@app.get("/payments/{key}")
def lookup(key: str, authorization: str = Header(default="")):
    authorize(authorization,"PAY")
    with closing(sqlite3.connect(DB)) as db:
        row=db.execute("SELECT rev,amount FROM paid WHERE id=?",(key,)).fetchone()
    edge("workflow","provider","lookup")
    if not row:
        raise HTTPException(404,"unknown")
    return dict(id=key,rev=row[0],amount=row[1])
