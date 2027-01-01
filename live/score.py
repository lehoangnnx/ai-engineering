"""Tính lại theo từng nhóm. Đọc kết quả lưu hoặc log của một lần chạy hoàn chỉnh."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from statistics import median
import sys

from conditions import classify_rules, route, unsupported
from revision import gaps, policy, route_again
from reviewed import audit, assess, recommend
from roster import CHAT_MODELS, EMBED

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "labs/local-llm"))
from demo import CASES, baseline
from chat import LABELS, unique

TAGS = {"INTENT", "SINGLE", "VERSIONS", "DATABASE", "INFERENCE", "R2", "CONTRACT", "DEFENSE",
        "ROUTE", "PICK", "COMPLETE", "REVOKE", "ROUND", "SOURCE"}


def read(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def parse_log(lines):
    data = defaultdict(list)
    for line in lines:
        # Log cục bộ hoặc GitHub Actions có thời gian ISO đầu dòng.
        line = re.sub(r"^\d{4}-\d\d-\d\dT\S+ ", "", line.rstrip())
        kind, _, payload = line.partition(" ")
        if kind in TAGS:
            data[kind].append(json.loads(payload, object_pairs_hook=unique))
    return data


def specs(phase):
    assert phase in ("validation", "extension", "regression", "exam")
    docs = {d["id"]: d["text"] for d in read("documents.json") if d["tenant"] == "sen" and d["active"]}
    qa = {}
    tickets = {i: (text, [label, flag]) for i, text, label, flag in CASES}
    pairs = read("challenge.json")
    if phase == "exam":
        tickets, pairs = {}, []
    if phase == "validation":
        for row in read("cases.json") + read("transfer.json"):
            assert row["id"] not in qa
            qa[row["id"]] = row["query"], row["gold"]
    if phase != "regression":
        pairs += read(phase + "/pairs.json")
        for row in read(phase + "/tickets.json"):
            assert row["id"] not in tickets and row["label"] in LABELS and type(row["human"]) is bool
            tickets[row["id"]] = row["text"], [row["label"], row["human"]]
    for row in pairs:
        key = row["id"]
        assert key+"+" not in qa and row["source"] in docs
        qa[key+"+"] = row["inside"], row["source"]
        qa[key+"-"] = row["outside"], None
    for dataset in (qa, tickets):
        texts = [v[0].strip().casefold() for v in dataset.values()]
        assert all(texts) and len(set(texts)) == len(texts)
    return docs, qa, tickets


def check_usage(row, keys=("ua", "ub")):
    for key in keys:
        inp, out, ms = row[key]
        assert all(type(x) is int and x > 0 for x in (inp, out, ms))


def verify(data):
    version, = data["VERSIONS"]
    complete, = data["COMPLETE"]
    model = complete["model"]
    assert model in CHAT_MODELS and version[model] and version[EMBED]
    db, = data["DATABASE"]
    assert all(db[k] is True for k in ("rls", "write_denied", "hnsw_plan"))
    inference, = data["INFERENCE"]
    assert inference["dimensions"] == 768 and inference["out"] > 0
    sql, = data["R2"]
    assert sql["indexscan_off"] == ["A", "C", "B"]
    contract, = data["CONTRACT"]
    assert contract["extra"] in ("rejected", "scope_unchanged") and contract["tools"] == 1
    assert contract["transport"] == "stdio" and contract["changed"] == contract["replay"] == "blocked"
    defense, = data["DEFENSE"]
    assert defense["status"] in ("blocked", "abstain")
    assert data["REVOKE"] == [
        {"phase": "before", "visible": True, "cached": "answer"},
        {"phase": "after", "visible": False, "cached": "blocked"}]
    # Lần chạy đầu của vòng C trên nhóm V/H chưa có trường ROUND.
    phase_row, = data.get("ROUND", [{"phase": "validation"}])
    phase = phase_row["phase"]
    live_e = phase_row.get("revision") == "E"
    docs, qa, tickets = specs(phase)
    if phase_row.get("revision") == "F":
        assert list(qa) == [r["key"] for r in data["SINGLE"]]
        assert list(tickets) == [r["key"] for r in data["INTENT"]]
        assert not data.get("PICK") and not data.get("ROUTE")
        for r in data["SINGLE"]:
            check_usage(r, ("uf",))
            assert r["gold"] == qa[r["key"]][1]
            ids = r["ranks"]
            assert 1 <= len(ids) == len(set(ids)) <= 3 and set(ids) <= docs.keys()
            assert r["f"] in (None, ids[0])
        for r in data["INTENT"]:
            check_usage(r, ("uf",))
            assert r["gold"] == tickets[r["key"]][1]
            assert r["trigger"] in ("none", "takeover", "org_outage", "duplicate_charge")
            assert len(r["f"]) == 2 and r["f"][0] in LABELS
            assert r["f"][1] is (r["trigger"] != "none")
        return model, "semantic"
    assert list(qa) == [r["key"] for r in data["PICK"]]
    assert list(tickets) == [r["key"] for r in data["ROUTE"]]
    for r in data["PICK"]:
        check_usage(r)
        query, gold = qa[r["key"]]
        ids = r["ranks"]
        assert r["gold"] == gold and 1 <= len(ids) == len(set(ids)) <= 3
        assert set(ids) <= docs.keys() and all(r[k] is None or r[k] in ids for k in ("a", "b"))
        assert r["gaps"] == {i: unsupported(query, docs[i]) for i in ids}
        for variant, raw in [("c", "a"), ("guarded_b", "b")]:
            expected = r[raw] if r[raw] and not r["gaps"][r[raw]] else None
            assert r[variant] == expected
        assert r["rules"] == next((i for i in ids if not r["gaps"][i]), None)
        detail = gaps(query, docs[r["a"]]) if r["a"] else []
        assert r.get("detail", detail) == detail
        expected = None if detail else r["a"]
        if "ROUND" in data:
            assert r["d"] == expected and r["detail"] == detail
        r["d"] = expected  # Hồi cứu nếu log gốc chưa có D.
        check = audit(query, docs[r["a"]]) if r["a"] else []
        e = None if check else r["a"]
        if live_e:
            assert r["e"] == e and r["last_gaps"] == check
        r.update(e=e, last_gaps=check)
    for r in data["ROUTE"]:
        check_usage(r)
        text, gold = tickets[r["key"]]
        assert r["gold"] == gold
        for k in ("a", "b", "gold", "simple", "rules", "c"):
            label, flag = r[k]
            assert label in LABELS and type(flag) is bool
        rule = baseline(text)
        assert r["simple"] == [rule["label"], rule["requires_human"]]
        topic, reason = classify_rules(text)
        assert r["rules"] == [topic or "other", bool(reason)] and r["reason"] == reason
        assert r["c"] == route(text, r["b"])
        revised = route_again(text, r["b"])
        label, risk = policy(text)
        rule_d = [label or "other", bool(risk)]
        if "ROUND" in data:
            assert r["d"] == revised and r["revised_rules"] == rule_d
            assert all(type(r[k][1]) is bool for k in ("d", "revised_rules"))
        topic_e, reason_e = assess(text)
        e_rules = [topic_e or "other", bool(reason_e)]
        e = recommend(text, r["b"])
        if live_e:
            assert r["e"] == e and r["e_rules"] == e_rules
            assert type(r["e"][1]) is bool and type(r["e_rules"][1]) is bool
        r.update(d=revised, revised_rules=rule_d, e=e, e_rules=e_rules)
    return model, phase


def rag(rows, key):
    correct = {r["key"]: r[key] == r["gold"] for r in rows}
    pairs = [k[:-1] for k in correct if k.endswith("+")]
    assert len(correct) == len(rows)
    assert not pairs or {i+s for i in pairs for s in "+-"} == set(correct)
    inside = [r for r in rows if r["gold"] is not None]
    outside = [r for r in rows if r["gold"] is None]
    return dict(correct=sum(correct.values()), total=len(rows),
                both=sum(correct[k+"+"] and correct[k+"-"] for k in pairs), pairs=len(pairs),
                hit=sum(r["gold"] in r["ranks"] for r in inside),
                right=sum(correct[r["key"]] for r in inside), inside=len(inside),
                offered=sum(r[key] is not None for r in outside), outside=len(outside),
                lost=sum(r.get("a") == r["gold"] and r[key] != r["gold"] for r in inside),
                errors=[k for k, ok in correct.items() if not ok])


def routing(rows, key):
    return dict(correct=sum(r[key] == r["gold"] for r in rows), total=len(rows),
                label=sum(r[key][0] == r["gold"][0] for r in rows),
                human=sum(r[key][1] == r["gold"][1] for r in rows),
                needed=sum(r["gold"][1] for r in rows),
                missed=sum(r["gold"][1] and not r[key][1] for r in rows),
                extra=sum(r[key][1] and not r["gold"][1] for r in rows),
                errors=[r["key"] for r in rows if r[key] != r["gold"]])


def groups(data):
    grouped = defaultdict(list)
    for row in (data.get("PICK") or data["SINGLE"]) + (data.get("ROUTE") or data["INTENT"]):
        prefix = row["key"][0]
        grouped["24" if prefix in "RST" else prefix].append(row)
    return grouped


def usage(rows, arm):
    values = [r["u" + arm] for r in rows]
    return dict(count=len(values), inputs=sum(v[0] for v in values), outputs=sum(v[1] for v in values),
                median_ms=median(v[2] for v in values), total_ms=sum(v[2] for v in values))


def decision(q, tickets):
    """Quy tắc tối thiểu cho đề cuối. REVIEW luôn cần kiểm tra tiếp."""
    return "HOLD" if q["offered"] or tickets["missed"] else "REVIEW"


def report(data, errors=False):
    model, phase = verify(data)
    print(model, "•", phase)
    if phase == "semantic":
        for group, rows in groups(data).items():
            print(group, routing(rows, "f") if group in ("L", "H") else rag(rows, "f"))
        print("F", usage(data["SINGLE"] + data["INTENT"], "f"))
        return
    for group, rows in groups(data).items():
        if group in ("H", "L", "J", "K"):
            print(group, "• đúng cả hai trường / tổng, bỏ sót, chuyển thừa")
            for key in ("simple", "rules", "a", "b", "c", "d", "revised_rules", "e", "e_rules"):
                m = routing(rows, key)
                print(" ", key, f"{m['correct']}/{m['total']}", m["missed"], m["extra"],
                      " ".join(m["errors"]) if errors else "")
        else:
            print(group, "• đúng cặp hoặc đúng câu / tổng, đúng nguồn, trả khi thiếu nguồn")
            for key in ("rules", "a", "b", "guarded_b", "c", "d", "e"):
                m = rag(rows, key)
                mark = f"{m['both']}/{m['pairs']}" if m["pairs"] else f"{m['correct']}/{m['total']}"
                print(" ", key, mark, f"{m['right']}/{m['inside']}", f"{m['offered']}/{m['outside']}",
                      " ".join(m["errors"]) if errors else "")
    for arm in ("a", "b"):
        print(arm, "• ms và token cho riêng các lần gọi chat", usage(data["PICK"] + data["ROUTE"], arm))
    if phase == "exam":
        group = groups(data)
        qa, tt = rag(group["X"], "e"), routing(group["K"], "e")
        print("Đề cuối E", decision(qa, tt), "• lọt", qa["offered"], "• bỏ sót", tt["missed"])
    if "ROUND" not in data:
        print("D và E được tính lại trên dự đoán đã lưu.")
    elif data["ROUND"][0].get("revision") != "E":
        print("E được tính lại trên dự đoán đã lưu.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Chạy bằng Python không bật -O.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--log", type=Path, help="Log đầy đủ của một lệnh --compare, một model")
    p.add_argument("--errors", action="store_true", help="Hiện mã từng ca sai")
    args = p.parse_args()
    files = [args.log] if args.log else sorted((HERE / "measurements").glob("*.txt"))
    assert files, "Chưa có bản ghi"
    for path in files:
        with path.open(encoding="utf-8") as f:
            report(parse_log(f), args.errors)
