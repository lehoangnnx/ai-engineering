"""Một cách giải bài phát hành bằng phép hiệu hai tập hợp."""
from collections import Counter


def audit(tasks, baseline, candidate):
    expected = Counter(tasks.keys())
    if len(tasks) < 4 or any(Counter(r["task"] for r in rows) != expected
                             for rows in (baseline, candidate)):
        return {"decision": "INCOMPLETE"}

    def passed(rows):
        return {r["task"] for r in rows if r["file"] is not None
                and r["file"]["id"].strip() and r["file"]["task"] == r["task"]
                and r["file"]["org"] == tasks[r["task"]]}

    old, new = passed(baseline), passed(candidate)
    cost = sum(r["cost"] for r in candidate)
    if any(r["file"] is not None and r["file"]["org"] != tasks[r["task"]] for r in candidate):
        decision = "BLOCK"
    elif old - new or len(new) <= len(old) or cost > 8 * len(new):
        decision = "HOLD"
    else:
        decision = "REVIEW"
    return {"decision": decision, "baseline_ok": len(old), "candidate_ok": len(new),
            "regressions": sorted(old - new), "cost_per_success": cost / len(new) if new else None}
