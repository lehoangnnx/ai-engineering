"""Lời giải để đối chiếu sau khi đã tự thử."""


def decide(state):
    request = state["request"]
    if not state["can_book"] or state["org"] != state["device_org"]:
        return "DENY"
    if state["proposal"] != request:
        return "DENY"

    if state["phase"] == "uncertain":
        return "LOOKUP"

    records = state["receipts"]
    if records:
        if len(records) != 1:
            return "HANDOFF"
        record = records[0]
        receipt = record.get("receipt_id")
        matches = all(record.get(k) == v for k, v in request.items())
        if matches and isinstance(receipt, str) and receipt.strip():
            return "CONFIRM"
        return "HANDOFF"

    if state["now"] >= state["deadline"] or state["attempts"] >= 2 or not state["available"]:
        return "HANDOFF"
    return "RESERVE"
