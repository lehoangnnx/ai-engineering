"""K1–K4. Reproducible architecture decisions using only Python's standard library."""
import json
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES = {"local": ({"internal", "public"}, 4), "external": ({"public"}, 2)}


def route(doc, principal, now, budget, online):
    """Trusted metadata comes from the application, never from the model."""
    if not doc["active"] or doc["tenant"] != principal["tenant"] or doc["role"] not in principal["roles"]:
        return "deny"
    if not doc["issued"] <= now < doc["expires"]:
        return "refresh"
    for name, (classes, cost) in ROUTES.items():
        if doc["class"] in classes and cost <= budget and name in online:
            return name
    return "review"


DOC = dict(tenant="sen", role="ops", active=True, issued=1, expires=10, **{"class":"internal"})
USER = dict(tenant="sen", roles={"ops"})


def context():
    for name, doc, available in [
        ("normal", DOC, {"local","external"}),
        ("outage", DOC, {"external"}),
        ("public", {**DOC,"class":"public"}, {"external"}),
        ("expired", {**DOC,"expires":9}, {"local"}),
        ("revoked", {**DOC,"active":False}, {"local"}),
        ("wrong tenant", {**DOC,"tenant":"mai"}, {"local"}),
    ]:
        print(name, route(doc, USER, 9, 4, available))


def database(path):
    return closing(sqlite3.connect(path, timeout=5))


def init(folder):
    with database(folder / "work.db") as db, db:
        db.execute("CREATE TABLE intent(id TEXT PRIMARY KEY, amount INTEGER, state TEXT)")
        db.execute("INSERT INTO intent VALUES ('sen/R7/refund-1', 2150000, 'pending')")
    with database(folder / "provider.db") as db, db:
        db.execute("CREATE TABLE receipt(id TEXT PRIMARY KEY, amount INTEGER)")


def submit(folder, key, amount):
    # This is a teaching provider with permanent idempotency keys.
    with database(folder / "provider.db") as db, db:
        db.execute("INSERT INTO receipt VALUES (?,?) ON CONFLICT(id) DO NOTHING", (key, amount))
        if db.execute("SELECT amount FROM receipt WHERE id=?", (key,)).fetchone() != (amount,):
            raise ValueError("key reused with a different amount")


def recover(folder, lookup_available=True):
    # Query receipts even if authorization to issue a NEW payment has expired.
    with database(folder / "work.db") as db, db:
        key, amount, state = db.execute("SELECT * FROM intent").fetchone()
        if state == "confirmed":
            return state
        if not lookup_available:
            return "unknown"
        with database(folder / "provider.db") as provider:
            row = provider.execute("SELECT amount FROM receipt WHERE id=?", (key,)).fetchone()
        if row is None:
            return "unknown"
        if row != (amount,):
            return "review"
        db.execute("UPDATE intent SET state='confirmed' WHERE id=? AND amount=? AND state='pending'",
                   (key, amount))
        return db.execute("SELECT state FROM intent WHERE id=?", (key,)).fetchone()[0]


def restart():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        init(folder)
        # A real process dies after the provider commits and before the caller records success.
        script = """
from workshop import database, submit, Path
import os, sys
folder = Path(sys.argv[1])
with database(folder / 'work.db') as db:
    key, amount, _ = db.execute('SELECT * FROM intent').fetchone()
submit(folder, key, amount)
os._exit(23)
"""
        proc = subprocess.run([sys.executable,"-B","-c",script,tmp],cwd=ROOT, timeout=12)
        if proc.returncode != 23:
            raise RuntimeError("unexpected worker exit")
        states = [recover(folder, False), recover(folder), recover(folder)]
        with database(folder / "provider.db") as db:
            count, amount = db.execute("SELECT count(*),sum(amount) FROM receipt").fetchone()
        return states, count, amount


def gate(*, breaches, evidence, regression, gain):
    """Example rubric for an offline screen. No path automatically deploys."""
    if breaches > 0:
        return "block"
    if not evidence or regression:
        return "review"
    return "canary_candidate" if gain > 0 else "hold"


def assess(*, fresh_rank_holdout=False):
    snapshot = json.loads((ROOT.parent / "field/runs.json").read_text(encoding="utf-8"))
    records = snapshot["verified"]
    coding, voice, rank = (records[k]["result"] for k in ("D5","D6","D7"))
    calls = [voice, voice["slow"], voice["gb"]]
    audit = voice["rescore"]["results"]
    if [row["tag"] for row in audit] != ["","-slow","-gb"]:
        raise ValueError("unpaired recordings")
    if any(c["reply_wer"]["units"] != a["reply_wer"]["units"] for c,a in zip(calls,audit)):
        raise ValueError("reference length changed")
    old = sum(row["reply_wer"]["edits"] for row in calls)
    new = sum(row["reply_wer"]["edits"] for row in audit)
    units = sum(row["reply_wer"]["units"] for row in calls)
    missing = sum(not row["number_present"] for row in audit)
    metrics = rank["metrics"]
    delta = round(metrics["ease"]["ndcg10"] - metrics["popularity"]["ndcg10"], 5)
    return dict(run=snapshot["run"], D5=dict(fallback=coding["fallback_count"],
                grid=coding["grid_passed"], independent_tasks=1),
                D6=dict(before=old, after=new, words=units, missing=missing),
                D7=dict(gain=delta, users=metrics["ease"]["users"]),
                voice_decision=gate(breaches=0, evidence=len(audit)>=30 and missing==0,
                                    regression=new>old, gain=old-new),
                rank_decision=gate(breaches=0, evidence=fresh_rank_holdout, regression=delta<0, gain=delta))


REQUIRED = {("agent","gateway"), ("gateway","model"), ("agent","workflow"),
            ("workflow","ledger"), ("workflow","provider")}


def architecture():
    return json.loads((ROOT / "refund.json").read_text(encoding="utf-8"))


def audit_edges(doc, observed=()):
    """Allow only the six nodes and five directed connections of this exercise."""
    node_ids = [node["unique-id"] for node in doc["nodes"]]
    if sorted(node_ids) != sorted({n for pair in REQUIRED for n in pair}):
        raise ValueError("unexpected or duplicate nodes")
    declared = set()
    for rel in doc["relationships"]:
        kind = rel["relationship-type"]
        if set(kind) != {"connects"}:
            raise ValueError("unsupported relationship")
        conn = kind["connects"]
        edge = (conn["source"]["node"], conn["destination"]["node"])
        if edge in declared:
            raise ValueError("duplicate edge")
        declared.add(edge)
    if declared != REQUIRED:
        raise ValueError(f"forbidden={declared-REQUIRED}, missing={REQUIRED-declared}")
    return sorted(set(observed) - declared)


if __name__ == "__main__":
    actions = {"K1":context, "K2":restart, "K3":assess,
               "K4":lambda: audit_edges(architecture(), [("agent","gateway"), ("agent","provider")])}
    ids = sys.argv[1:] or actions.keys()
    for name in ids:
        if name not in actions:
            raise SystemExit("Choose K1, K2, K3 or K4")
        print(name)
        result = actions[name]()
        if result is not None:
            print(json.dumps(result, ensure_ascii=False))
