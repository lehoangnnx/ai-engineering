"""Đọc đề từ đĩa. Giữ nhãn trong bộ chấm, mỗi lần gọi chỉ có một đầu vào."""
from score import read, CASES
from general import LABELS


def items(batch):
    if batch == "cl":
        pairs, tickets = read("challenge.json"), list(CASES)
    else:
        folder = {"xk": "exam", "yn": "transfer_check", "zd": "rooms", "mt": "mixed"}[batch]
        pairs = read(folder + "/pairs.json")
        tickets = [(t["id"], t["text"], t["label"], t["human"]) for t in read(folder + "/tickets.json")]
    records = read("documents.json")
    if batch in ("zd", "mt"):
        records.extend(read("rooms/documents.json"))
    docs = {d["id"]: {k: d[k] for k in ("id", "version", "text")}
            for d in records if d["tenant"] == "sen" and d["active"]}
    assert len(docs) == (16 if batch in ("zd", "mt") else 8)
    questions = {}
    for p in pairs:
        assert p["source"] in docs
        questions[p["id"] + "+"] = (p["inside"], p["source"])
        questions[p["id"] + "-"] = (p["outside"], None)
    routes = {i: (t, [label, flag]) for i, t, label, flag in tickets}
    nq, nt = (8, 4) if batch == "cl" else (16, 12)
    assert len(questions) == 2 * len(pairs) == nq and len(routes) == len(tickets) == nt
    assert all(label in LABELS and type(flag) is bool for _, _, label, flag in tickets)
    data = [v[0].strip().casefold() for v in [*questions.values(), *routes.values()]]
    assert all(data) and len(data) == len(set(data))
    return docs, questions, routes
