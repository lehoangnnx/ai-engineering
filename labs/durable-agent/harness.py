"""One local request, one worker. A trusted host supplies identity, time and faults."""
import json
import sqlite3
from contextlib import closing
from copy import deepcopy

from service import Rejected, SeatService, canonical

ACTORS = {"mai": ("sen", "operator"), "linh": ("sen", "reviewer"),
          "binh": ("may", "reviewer")}
MAX_STEPS, MAX_SENDS, TTL = 8, 2, 600
TERMINAL = {"done", "handoff", "waiting"}


class SimulatedCrash(Exception):
    pass


def replay(observation):
    """A deterministic stand-in for model output, with no connection or credentials."""
    phase = observation["phase"]
    action = {"new": "quote", "quoted": "ask_approval", "ready": "add_seats"}[phase]
    args = observation["request"] if phase == "new" else observation["quote"]
    return {"action": action, "args": args}


def permitted(state, proposal):
    """The host accepts only the action and exact arguments allowed by this state."""
    rule = {"new": ("quote", "request"), "quoted": ("ask_approval", "quote"),
            "ready": ("add_seats", "quote")}.get(state["phase"])
    if rule is None or not isinstance(proposal, dict) or set(proposal) != {"action", "args"}:
        return False
    action, field = rule
    try:
        return proposal["action"] == action and canonical(proposal["args"]) == canonical(state[field])
    except (TypeError, ValueError):
        return False


class Harness:
    def __init__(self, folder):
        self.path = folder / "checkpoints.sqlite3"
        self.service = SeatService(folder)

    def initialize(self, guarded=True, team="TEAM-1", delta=3):
        if self.path.exists() or self.service.path.exists():
            raise FileExistsError("Existing state")
        self.service.initialize()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE checkpoints(seq INTEGER PRIMARY KEY, event TEXT, state TEXT)")
        initial = dict(phase="new", requester="mai", request=dict(team=team, delta=delta),
                       guarded=guarded, steps=0, sends=0, quote=None, approval=None,
                       key=None, result=None, reason=None)
        return self.save(initial, "created")

    def connect(self):
        return sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw", uri=True)

    def save(self, state, event):
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO checkpoints(event,state) VALUES (?,?)", (event, canonical(state)))
        return state

    def load(self):
        with closing(self.connect()) as db:
            return json.loads(db.execute(
                "SELECT state FROM checkpoints ORDER BY seq DESC LIMIT 1").fetchone()[0])

    def trace(self):
        with closing(self.connect()) as db:
            return [row[0] for row in db.execute("SELECT event FROM checkpoints ORDER BY seq")]

    def approve(self, actor, reviewed, now):
        state = self.load()
        tenant = ACTORS[state["requester"]][0]
        if ACTORS.get(actor) != (tenant, "reviewer") or actor == state["requester"]:
            raise Rejected("forbidden")
        if state["phase"] != "waiting" or canonical(reviewed) != canonical(state["quote"]):
            raise Rejected("review_mismatch")
        state["approval"] = dict(actor=actor, args=deepcopy(reviewed), valid_until=now + TTL)
        state["phase"] = "ready"
        return self.save(state, "approved")

    def stop(self, state, reason):
        state.update(phase="handoff", reason=reason)
        return self.save(state, reason)

    def finish(self, state, receipt, event):
        state.update(phase="done", result=receipt)
        return self.save(state, event)

    def run(self, now, *, policy=replay, fault=None):
        if fault not in (None, "after_commit", "before_call"):
            raise ValueError("Unknown fault")
        state = self.load()
        tenant, role = ACTORS[state["requester"]]
        while state["phase"] not in TERMINAL:
            if state["steps"] >= MAX_STEPS:
                return self.stop(state, "step_limit")
            state["steps"] += 1
            try:
                if state["phase"] == "pending":
                    # A read is safe even when the old approval has just expired.
                    if state["guarded"]:
                        found = self.service.lookup(tenant, state["key"], state["quote"])
                        if found:
                            return self.finish(state, found, "reconciled")
                    state["phase"] = "ready"
                    self.save(state, "no_receipt" if state["guarded"] else "blind_retry")
                    continue

                observation = deepcopy({k: state[k] for k in ("phase", "request", "quote")})
                proposal = policy(observation)
                if role != "operator" or not permitted(state, proposal):
                    return self.stop(state, "proposal_rejected")
                if proposal["action"] == "quote":
                    state["quote"] = self.service.quote(tenant, **proposal["args"])
                    state["phase"] = "quoted"
                    self.save(state, "quote_observed")
                elif proposal["action"] == "ask_approval":
                    state["phase"] = "waiting"
                    self.save(state, "approval_requested")
                else:
                    approval = state["approval"]
                    if (not approval or ACTORS.get(approval["actor"]) != (tenant, "reviewer")
                            or canonical(approval["args"]) != canonical(proposal["args"])):
                        return self.stop(state, "approval_mismatch")
                    if now >= approval["valid_until"]:
                        return self.stop(state, "expired")
                    if state["sends"] >= MAX_SENDS:
                        return self.stop(state, "send_limit")
                    state["sends"] += 1
                    # One request per isolated demo database. Blind mode deliberately
                    # creates a new operation per attempt instead of reusing the first.
                    key = "request-1" if state["guarded"] else f"attempt-{state['sends']}"
                    state.update(phase="pending", key=key)
                    self.save(state, "intent_saved")
                    if fault == "before_call":
                        raise SimulatedCrash("before_call")
                    receipt = self.service.add(tenant, key, proposal["args"])
                    if fault == "after_commit":
                        raise SimulatedCrash("after_commit")
                    return self.finish(state, receipt, "receipt_saved")
            except Rejected as exc:
                return self.stop(state, str(exc))
        return state
