"""Bộ lọc thử nghiệm. Không biết nhãn vàng, không cấp quyền và không tự thay nguồn."""
import re
import unicodedata

SKIP = set("là và thì khi có gì được cho bao nhiêu bao giờ này rồi như không đâu tôi làm ở bằng".split())


def terms(text):
    return set(re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())) - SKIP


def gate(question, result, ranking):
    if result["status"] != "answer":
        return result["status"]
    if not ranking or result["id"] != ranking[0]:
        return "review_rank"
    if len(terms(question) & terms(result["text"])) < 2:
        return "review_overlap"
    return "answer"


def score(rows):
    """Không cộng chuyển người vào số câu đúng. Tách chi phí giữ nhầm."""
    answered = [r for r in rows if r["picked"] is not None]
    kept = [r for r in answered if r["gate"] == "answer"]
    def good(row):
        return row["picked"] == row["gold"]
    return dict(n=len(rows), raw=len(answered), wrong=sum(not good(r) for r in answered),
                answered=len(kept), incorrect=sum(not good(r) for r in kept),
                review=len(answered)-len(kept),
                correct_held=sum(good(r) for r in answered if r["gate"] != "answer"),
                abstained=len(rows)-len(answered))
