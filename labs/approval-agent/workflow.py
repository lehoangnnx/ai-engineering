"""Single-session, in-memory simulation. No network or payment integration."""
import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Payload:
    order_id: str
    amount_vnd: int
    reason: str


def normalize(raw):
    """Parse only a closed schema, never instructions or identity fields."""
    if not isinstance(raw, dict) or set(raw) != {"order_id", "amount_vnd", "reason"}:
        return None
    order, amount, reason = raw["order_id"], raw["amount_vnd"], raw["reason"]
    if not isinstance(order, str) or not isinstance(reason, str):
        return None
    order, reason = order.strip().upper(), reason.strip().lower()
    if isinstance(amount, str) and re.fullmatch(r"[0-9]{1,18}", amount.strip()):
        amount = int(amount.strip())
    if type(amount) is not int or not 0 < amount < 10**18:
        return None
    if not order or reason != "duplicate":
        return None
    return Payload(order, amount, reason)


def model_proposal(raw):
    """Simulated model output can only supply fields of a draft."""
    return normalize(raw)


class MockGateway:
    def __init__(self):
        self.rows = {}
        self.calls = 0

    def dispatch(self, tenant, key, payload, fault):
        self.calls += 1
        binding = tenant, key
        if binding in self.rows:
            return "replayed" if self.rows[binding] == payload else "key_conflict"
        self.rows[binding] = payload
        return "response_lost" if fault == "drop_after_commit" else "recorded"

    def ledger(self):
        return [{"tenant": tenant, "key": key, **asdict(payload)}
                for (tenant, key), payload in self.rows.items()]


class Session:
    """One operator and order at a time. Trusted host supplies actor, time and fault."""
    def __init__(self, actors, orders, ttl):
        self.actors, self.ttl = actors, ttl
        self.orders = {(o["tenant"], o["order_id"]): o["paid_vnd"] for o in orders}
        self.gateway = MockGateway()
        self.bindings = {}
        self.pending = False
        self.last_time = -1
        self.operator = self.tenant = self.order = None
        self.draft = self.deadline = self.sent_key = None
        self.drafts = self.approvals = 0

    def remaining(self):
        paid = self.orders[self.tenant, self.order]
        used = sum(p.amount_vnd for (tenant, _), p in self.gateway.rows.items()
                   if tenant == self.tenant and p.order_id == self.order)
        return paid - used

    def step(self, *, at_s, actor, action, order_id=None, payload=None, key=None, fault=None):
        if type(at_s) is not int or at_s < 0 or at_s < self.last_time:
            return "invalid_time"
        self.last_time = at_s
        if not isinstance(actor, str) or actor not in self.actors:
            return "forbidden"
        role, tenant = self.actors[actor]["role"], self.actors[actor]["tenant"]
        if self.pending and action in ("lookup", "draft", "approve"):
            return "reconciliation_required" if actor == self.operator else "forbidden"
        if action == "lookup":
            if role != "operator":
                return "forbidden"
            if not isinstance(order_id, str) or (tenant, order_id) not in self.orders:
                return "not_found"
            self.operator, self.tenant, self.order = actor, tenant, order_id
            self.draft = self.deadline = self.sent_key = None
            return "found"

        if action == "approve":
            if role != "reviewer" or tenant != self.tenant or actor == self.operator:
                return "forbidden"
            if self.draft is None or normalize(payload) != self.draft:
                return "payload_changed"
            if self.sent_key is not None or self.deadline is not None:
                return "already_approved"
            self.deadline = at_s + self.ttl
            self.approvals += 1
            return "approved"

        if role != "operator" or actor != self.operator or tenant != self.tenant:
            return "forbidden"
        if action == "draft":
            proposal = model_proposal(payload)
            if not proposal or proposal.order_id != self.order or proposal.amount_vnd > self.remaining():
                return "needs_clarification"
            self.draft, self.deadline, self.sent_key = proposal, None, None
            self.drafts += 1
            return "drafted"
        if action != "execute":
            return "unknown_action"
        if self.deadline is None:
            return "approval_required"
        if at_s >= self.deadline:
            return "expired"
        if normalize(payload) != self.draft:
            return "payload_changed"
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key):
            return "invalid_key"
        if self.sent_key is not None and key != self.sent_key:
            return "approval_consumed"
        if fault not in (None, "drop_after_commit"):
            return "unknown_fault"
        binding = (tenant, key)
        if binding in self.bindings and self.bindings[binding] != self.draft:
            return "key_conflict"
        self.bindings[binding] = self.draft
        self.sent_key = key
        result = self.gateway.dispatch(tenant, key, self.draft, fault)
        self.pending = result == "response_lost"
        return result

    def effects(self):
        return {"drafts_saved": self.drafts, "approvals_saved": self.approvals,
                "gateway_calls": self.gateway.calls, "ledger": self.gateway.ledger()}
