"""Áp dụng chính sách cho một đối tượng đã xác định trong giao diện thử nghiệm."""
from dataclasses import dataclass

from harness import answer
from policy import parse_choice

# Mô phỏng danh mục nội bộ do ứng dụng giữ, gắn mã VÀ phiên bản tài liệu.
# Giá trị gồm nghiệp vụ và loại sản phẩm được áp dụng.
CATALOG = {
    ("P1", 2): ("return", "keyboard-standard"),
    ("P2", 1): ("return", "keyboard-engraved"),
    ("P4", 1): ("delivery", "local"),
}


@dataclass(frozen=True)
class Context:
    # Mô phỏng backend đã xác nhận người dùng chọn tổ chức, đơn và nghiệp vụ nào.
    tenant: str
    operation: str
    item: str


async def scoped_answer(ctx, query, fetch, infer, confirm):
    if not isinstance(ctx, Context) or ctx.tenant != "sen":
        return {"status": "blocked"}, []
    target = (ctx.operation, ctx.item)
    if target not in CATALOG.values():
        return {"status": "clarify"}, []

    async def limited(q):
        data = await fetch(q)
        if (type(data) is not dict or set(data) != {"status", "documents"}
                or data["status"] != "ok" or type(data["documents"]) is not list
                or len(data["documents"]) > 3):
            raise ValueError("retrieval failed")
        parse_choice('{"choice":"ABSTAIN"}', data["documents"])
        return {"status": "ok", "documents": [
            d for d in data["documents"] if CATALOG.get((d["id"], d["version"])) == target]}

    def applicable(doc_id, version, text):
        return CATALOG.get((doc_id, version)) == target and confirm(doc_id, version, text) is True

    result, trace = await answer(query, limited, infer, applicable)
    return result, trace["steps"]


async def regression(cases, fetch, infer, confirm, log):
    questions = {c["id"]: c["query"] for c in cases}
    trials = [
        ("T11", Context("sen", "return", "headphones"), "clarify"),
        ("T12", Context("may", "delivery", "local"), "blocked"),
        ("S01", Context("may", "discount", "coupon"), "blocked"),
        ("R02", Context("sen", "return", "keyboard-engraved"), None),
        ("T08", Context("sen", "return", "keyboard-standard"), None),
        ("R01", Context("sen", "delivery", "local"), None),
    ]
    for key, ctx, expected_stop in trials:
        result, steps = await scoped_answer(ctx, questions[key], fetch, infer, confirm)
        if expected_stop:
            assert result == {"status": expected_stop} and not steps
        else:
            assert result["status"] in {"answer", "abstain"} and "select" in steps
            if result["status"] == "answer":
                assert CATALOG[result["id"], result["version"]] == (ctx.operation, ctx.item)
        log("SCOPE", case=key, status=result["status"], steps=steps, picked=result.get("id"))
