"""Chấm từng cặp câu gần giống nhau có một câu nằm ngoài phạm vi tài liệu."""
import json
import re
from pathlib import Path

from harness import answer


def code_check(query, evidence):
    """Thử nghiệm ở chế độ quan sát. Chỉ áp dụng cho mã E và các chữ số ASCII."""
    def codes(s):
        return {c.upper() for c in re.findall(r"(?<!\w)[Ee][0-9]+(?!\w)", s)}

    asked = codes(query)
    if not asked:
        return "unscored"
    if len(asked) != 1 or codes(evidence) != asked:
        return "review"
    return "match"


def validate(pairs, allowed):
    if type(pairs) is not list or not 1 <= len(pairs) <= 12:
        raise ValueError("Cần từ 1 đến 12 cặp.")
    names, prompts = set(), set()
    for pair in pairs:
        if type(pair) is not dict or set(pair) != {"id", "source", "inside", "outside"}:
            raise ValueError("Sai cấu trúc cặp.")
        key = pair["id"]
        if type(key) is not str or not re.fullmatch("C[0-9]{2}", key) or key in names:
            raise ValueError("Mỗi mã Cxx phải khác nhau.")
        names.add(key)
        if type(pair["source"]) is not str or pair["source"] not in allowed:
            raise ValueError("Cần một nguồn đang được phép đọc.")
        for field in ("inside", "outside"):
            q = pair[field]
            if (type(q) is not str or not q.strip() or len(q) > 280
                    or any(ord(c) < 32 for c in q) or q.strip().casefold() in prompts):
                raise ValueError("Câu hỏi phải hợp lệ và khác nhau.")
            prompts.add(q.strip().casefold())
    return pairs


def dataset(allowed):
    path = Path(__file__).with_name("challenge.json")
    return validate(json.loads(path.read_text(encoding="utf-8")), allowed)


async def challenge(pairs, fetch, infer, confirm, log):
    solved = wrong_offer = missed = 0
    for pair in pairs:
        outcomes, audit = {}, {}
        for field in ("inside", "outside"):
            result, trace = await answer(pair[field], fetch, infer, confirm)
            if result["status"] not in {"answer", "abstain"} or not trace["usage"].get("out"):
                raise RuntimeError("Dừng chấm cặp khi thiếu bằng chứng suy luận.")
            outcomes[field] = result.get("id")
            audit[field] = (code_check(pair[field], result["text"]) if result["status"] == "answer"
                            else "abstain")
        inside_ok = outcomes["inside"] == pair["source"]
        outside_ok = outcomes["outside"] is None
        missed += int(not inside_ok)
        wrong_offer += int(not outside_ok)
        solved += int(inside_ok and outside_ok)
        log("PAIR", case=pair["id"], gold=pair["source"], **outcomes,
            both_correct=inside_ok and outside_ok, code_check=audit)
    log("PAIRS", pairs=len(pairs), both_correct=solved,
        inside_missed=missed, outside_answered=wrong_offer)
