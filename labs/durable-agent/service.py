"""Simulated SaaS service. A SQL transaction owns both the seat change and its receipt."""
import json
import sqlite3
from contextlib import closing


class Rejected(Exception):
    pass


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


class SeatService:
    def __init__(self, folder):
        self.path = folder / "service.sqlite3"

    def initialize(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript("""
                CREATE TABLE team(tenant TEXT, team TEXT, seats INTEGER,
                    revision INTEGER, price INTEGER, PRIMARY KEY (tenant, team));
                INSERT INTO team VALUES ('sen', 'TEAM-1', 10, 1, 70000);
                INSERT INTO team VALUES ('may', 'TEAM-2', 8, 1, 50000);
                CREATE TABLE receipt(id INTEGER PRIMARY KEY, tenant TEXT, op TEXT,
                    payload TEXT, seats_after INTEGER, UNIQUE(tenant, op));
            """)

    def connect(self):
        return sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw", uri=True)

    def quote(self, tenant, team, delta):
        if type(delta) is not int or not 1 <= delta <= 5:
            raise Rejected("invalid_quantity")
        with closing(self.connect()) as db:
            row = db.execute("SELECT revision,price FROM team WHERE tenant=? AND team=?",
                             (tenant, team)).fetchone()
        if row is None:
            raise Rejected("not_found")
        return dict(tenant=tenant, team=team, delta=delta, revision=row[0], price_vnd=row[1])

    @staticmethod
    def _lookup(db, tenant, key, data):
        row = db.execute("SELECT id,payload,seats_after FROM receipt WHERE tenant=? AND op=?",
                         (tenant, key)).fetchone()
        if row is None:
            return None
        if row[1] != canonical(data):
            raise Rejected("key_conflict")
        return {"receipt": row[0], "seats_after": row[2]}

    def lookup(self, tenant, key, data):
        with closing(self.connect()) as db:
            return self._lookup(db, tenant, key, data)

    def add(self, tenant, key, data):
        if data.get("tenant") != tenant or not key:
            raise Rejected("forbidden")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            previous = self._lookup(db, tenant, key, data)
            if previous:
                return previous
            if type(data["delta"]) is not int or not 1 <= data["delta"] <= 5:
                raise Rejected("invalid_quantity")
            updated = db.execute("""UPDATE team SET seats=seats+?
                WHERE tenant=? AND team=? AND revision=? AND price=?""",
                (data["delta"], tenant, data["team"], data["revision"], data["price_vnd"]))
            if updated.rowcount != 1:
                raise Rejected("stale_quote")
            seats = db.execute("SELECT seats FROM team WHERE tenant=? AND team=?",
                               (tenant, data["team"])).fetchone()[0]
            receipt = db.execute("""INSERT INTO receipt(tenant,op,payload,seats_after)
                                    VALUES(?,?,?,?)""", (tenant, key, canonical(data), seats))
            return {"receipt": receipt.lastrowid, "seats_after": seats}

    def summary(self, tenant, team):
        with closing(self.connect()) as db:
            seats = db.execute("SELECT seats FROM team WHERE tenant=? AND team=?",
                               (tenant, team)).fetchone()
            effects = db.execute("SELECT count(*) FROM receipt WHERE tenant=?", (tenant,)).fetchone()
            return {"seats": seats[0] if seats else None, "effects": effects[0]}
