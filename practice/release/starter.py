"""Ngày 7. Chỉ sửa hàm audit, có thể thêm hàm phụ trong tệp này."""


def audit(tasks, baseline, candidate):
    """Trả báo cáo theo README. Đoạn khởi đầu cố ý dùng tiêu chí chưa đủ."""
    old = sum(row["claimed"] for row in baseline)
    new = sum(row["claimed"] for row in candidate)
    return {
        "decision": "REVIEW" if new > old else "HOLD",
        "baseline_ok": old,
        "candidate_ok": new,
        "regressions": [],
        "cost_per_success": sum(row["cost"] for row in candidate) / new if new else None,
    }
