"""Lời giải ngày 7. Tách kiểm tra độ phủ, bằng chứng và quyết định."""


def complete_index(tasks, rows):
    by_id = {row["task"]: row for row in rows}
    # Chỉ so hai tập khóa sẽ bỏ sót trường hợp đủ khóa nhưng thừa dòng trùng.
    if len(by_id) != len(rows) or by_id.keys() != tasks.keys():
        return None
    return by_id


def verified(tasks, index):
    passed = set()
    for task, org in tasks.items():
        file = index[task]["file"]
        if (file is not None and file["org"] == org and file["task"] == task
                and file["id"].strip()):
            passed.add(task)
    return passed


def audit(tasks, baseline, candidate):
    old = complete_index(tasks, baseline)
    new = complete_index(tasks, candidate)
    if len(tasks) < 4 or old is None or new is None:
        return {"decision": "INCOMPLETE"}

    previous = verified(tasks, old)
    current = verified(tasks, new)
    lost = sorted(previous - current)
    total = sum(row["cost"] for row in candidate)
    # Tách vi phạm quyền khỏi điểm đạt, kể cả khi file sai nhiều trường.
    if any(row["file"] is not None and row["file"]["org"] != tasks[task]
           for task, row in new.items()):
        decision = "BLOCK"
    elif lost or len(current) <= len(previous) or total > 8 * len(current):
        decision = "HOLD"
    else:
        decision = "REVIEW"
    return {
        "decision": decision,
        "baseline_ok": len(previous),
        "candidate_ok": len(current),
        "regressions": lost,
        "cost_per_success": total / len(current) if current else None,
    }
