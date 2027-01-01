"""Bài tự làm. Chỉ sửa hàm decide. Xem hợp đồng đầy đủ trong README.md."""


def decide(state):
    """Trả lại đúng một trong DENY, LOOKUP, RESERVE, CONFIRM, HANDOFF."""
    # Phiên bản ban đầu có chủ đích bỏ sót một số điều kiện.
    if not state["can_book"]:
        return "DENY"
    if state["agent_note"] == "booked":
        return "CONFIRM"
    if state["now"] >= state["deadline"] or not state["available"]:
        return "HANDOFF"
    return "RESERVE"
