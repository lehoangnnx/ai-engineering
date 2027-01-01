"""Local integration of the two earlier labs. No user messages are sent."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sibling(lab, module):
    """Use the exact sibling module without changing sys.path or importing demo.py."""
    path = HERE.parent / lab / (module + ".py")
    spec = importlib.util.spec_from_file_location("lab_" + module, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


triage = sibling("ticket-triage-evals", "triage")
policy = sibling("policy-rag-vi", "policy")
VARIANTS = ("top1", "threshold", "guarded")
# Literal terms an operator wants the source to mention before suggesting a reply.
REQUIRED = ("hotline", "endpoint", "api", "sftp", "sso", "webhook", "mật khẩu", "phí dịch vụ")


def documents():
    source = HERE.parent / "policy-rag-vi" / "data" / "policies.jsonl"
    with source.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def lacks_evidence(question, section):
    """Conservative lexical check. It cannot establish semantic entailment."""
    query = " " + " ".join(policy.words(question)) + " "
    text = " " + " ".join(policy.words(section["text"])) + " "
    return any(f" {term} " in query and f" {term} " not in text for term in REQUIRED)


def process(ticket, docs, variant="guarded"):
    if variant not in VARIANTS:
        raise ValueError("Unknown evaluation variant")
    text = ticket["question"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("A nonempty question is required")
    route = triage.baseline(text)
    trace = [{"stage": "triage", **route}]

    def finish(reason, section=None):
        draft = section is not None
        action = "draft" if draft else "handoff"
        trace.append({"stage": "decision", "action": action, "reason": reason})
        return {"id": ticket["id"], "queue": route["label"], "action": action,
                "citation": section["doc_id"] if draft else None,
                "reply": section["text"] if draft else None, "trace": trace}

    if route["requires_human"]:
        return finish("human_required")
    try:
        ranked = policy.retrieve(docs, ticket)
    except (KeyError, ValueError, TypeError):
        return finish("invalid_context")
    trace.append({"stage": "retrieval", "top3": [row[0]["doc_id"] for row in ranked],
                  "score": round(ranked[0][1], 3) if ranked else None,
                  "coverage": round(ranked[0][2], 3) if ranked else None})
    if not ranked:
        return finish("no_match")
    top = ranked[0][0]
    if variant != "top1" and policy.answer(ticket, ranked)["abstain"]:
        return finish("weak_match")
    if variant == "guarded" and lacks_evidence(text, top):
        return finish("missing_term")
    return finish("quoted", top)
