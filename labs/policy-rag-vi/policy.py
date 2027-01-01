"""Filter first, rank the visible policy sections, then quote or decline."""
import math
import re
from collections import Counter
from datetime import date
from unicodedata import normalize

TENANTS = {"sen", "may"}
STOP = set("""ai các có của cho cần đã gì đâu đó được em hôm khi không lại là lúc mấy
mình một nào ngày này những nhiêu bao bên từ theo thì thế thông tin trên trong và vào
về với để đến ở rồi ra sao được người như mỗi thể dùng sau phải nếu chỉ hay lúc từ""".split())
DECLINE = "Mình chưa có đủ thông tin để trả lời câu hỏi này."


def words(text):
    parts = re.findall(r"\w+", normalize("NFC", text).casefold())
    return [p for p in parts if p not in STOP]


def visible(doc, tenant, day):
    if tenant not in TENANTS:
        raise ValueError("Unknown tenant")
    in_scope = (doc["scope"] == "global" and doc["tenant"] is None) or (
        doc["scope"] == "tenant" and doc["tenant"] == tenant)
    if not in_scope or date.fromisoformat(doc["valid_from"]) > day:
        return False
    return doc["valid_to"] is None or day <= date.fromisoformat(doc["valid_to"])


def bm25(sections, query, k1=1.2, b=0.75):
    """Each distinct query term contributes once. Resolve ties by document ID."""
    if not sections or not query:
        return []
    rows = [(doc, Counter(words(doc["title"] + " " + doc["text"]))) for doc in sections]
    n = len(rows)
    avg_len = sum(sum(tf.values()) for _, tf in rows) / n
    if not avg_len:
        return []
    df = Counter(term for _, tf in rows for term in tf)
    ranked = []
    for doc, tf in rows:
        norm = k1 * (1 - b + b * sum(tf.values()) / avg_len)
        common = sorted(query.intersection(tf))
        if not common:
            continue
        score = math.fsum(
            math.log1p((n - df[t] + 0.5) / (df[t] + 0.5))
            * (tf[t] * (k1 + 1)) / (tf[t] + norm) for t in common
        )
        ranked.append((doc, score, len(common) / len(query)))
    return sorted(ranked, key=lambda row: (-row[1], row[0]["doc_id"]))


def retrieve(documents, question):
    tenant = question["tenant"]
    day = date.fromisoformat(question["as_of"])
    if tenant not in TENANTS:
        raise ValueError("Unknown tenant")
    eligible = [d for d in documents if visible(d, tenant, day)]
    return bm25(eligible, set(words(question["question"])))[:3]


def answer(question, ranked, min_score=5.0, min_coverage=1/3):
    """Extractive baseline. Never synthesize a fact or cite a withheld document."""
    accept = bool(ranked) and ranked[0][1] >= min_score and ranked[0][2] >= min_coverage
    return {
        "id": question["id"],
        "top3": [row[0]["doc_id"] for row in ranked],
        "abstain": not accept,
        "answer": ranked[0][0]["text"] if accept else DECLINE,
        "citation": ranked[0][0]["doc_id"] if accept else None,
    }
