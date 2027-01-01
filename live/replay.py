"""Tính lại chỉ số từ các dòng JSON công khai. Không gọi mô hình hoặc dịch vụ."""
import json
from pathlib import Path
from statistics import median
import sys

from guard import gate, score
from media import score as media_score

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main():
    if not __debug__:
        sys.exit("Không dùng -O khi kiểm tra bằng chứng.")
    record = read("evidence/observed.json")
    rows = record["TRIAL"]
    allowed = {x["id"]: x for x in read("documents.json") if x["tenant"] == "sen" and x["active"]}
    cases = read("cases.json") + read("transfer.json")
    assert [r["case"] for r in rows] == [c["id"] for c in cases]
    assert len(rows) == len(set(r["case"] for r in rows)) == 24
    print("Xem lại lần chạy GitHub Actions", record["source"]["run"])
    for c, row in zip(cases, rows):
        assert row["trial"] == 1 and row["split"] == c["split"] and row["gold"] == c["gold"]
        assert row["tokens"]["out"] > 0 and row["tokens"]["in"] > 0
        assert row["correct"] == (row["picked"] == row["gold"])
        for ranking in row["ranks"].values():
            assert len(ranking) == len(set(ranking)) <= 3 and set(ranking) <= allowed.keys()
        ranking = row["ranks"]["hybrid"]
        picked = row["picked"]
        assert picked is None or picked in ranking
        candidate = {"status": "answer", **allowed[picked]} if picked else {"status": "abstain"}
        assert gate(c["query"], candidate, ranking) == row["gate"]
        if not row["correct"] or row["gate"].startswith("review"):
            print(row["case"], "• cần", row["gold"], "• chọn", picked, "•", row["gate"])
    relevant = [r for r in rows if r["gold"]]
    for measured in record["RETRIEVAL"]:
        kind = measured["mode"]
        assert measured["eligible"] == len(relevant)
        for k in (1, 3):
            n = sum(r["gold"] in r["ranks"][kind][:k] for r in relevant)
            assert n == measured[f"hit{k}"]
            print(kind, f"Hit@{k}", n, "/", len(relevant))
    for measured in record["COMPARISON"]:
        group = measured["group"]
        part = [r for r in rows if (r["split"] == "transfer") == (group == "transfer")]
        assert {"group": group, **score(part)} == measured
        print(group, "• sai trước lọc", measured["wrong"], "/", measured["raw"],
              "• còn sai", measured["incorrect"], "/", measured["answered"],
              "• chuyển duyệt", measured["review"], "• giữ cả câu đúng", measured["correct_held"])
    for q in record["QUALITY"]:
        part = [r for r in rows if r["split"] == q["split"]]
        assert q["n"] == len(part) and q["correct"] == sum(r["correct"] for r in part)
        assert q["wrong"] == [r["case"] for r in part if not r["correct"]]
    decision, = record["GATE"]
    total = sum(r["correct"] for r in rows)
    assert decision["n"] == len(rows) and decision["correct"] == total
    assert decision["answered_without_source"] == sum(bool(r["picked"]) and not r["gold"] for r in rows)
    assert decision["decision"] == ("REVIEW" if total == len(rows) else "HOLD")
    print("Đúng", total, "/", len(rows), "•", decision["decision"],
          "• trung vị", median(r["elapsed_ms"] for r in rows), "ms")
    db, = record["DATABASE"]
    assert db["rls"] and db["write_denied"] and db["hnsw_plan"]
    assert record["REVOKE"] == [
        {"phase": "before", "visible": True, "cached": "answer"},
        {"phase": "after", "visible": False, "cached": "blocked"}]
    assert record["CONTRACT"][0]["transport"] == "stdio"
    assert record["DEFENSE"][0]["status"] in {"blocked", "abstain"}
    assert [r["id"] for r in record["media"]] == ["ocr-full", "ocr-cut", "asr-vi"]
    for r in record["media"]:
        parsed = media_score(r["id"], r["reference"], r["observed"], speech=r["id"] == "asr-vi")
        assert all(r[key] == value for key, value in parsed.items())
        print(r["id"], "• CER", r["metric"]["cer"]["rate"], "• mã", r["code_observed"])
    print("Đã tính lại từ dữ liệu lưu, không gọi dịch vụ.")


if __name__ == "__main__":
    main()
