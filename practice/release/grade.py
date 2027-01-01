"""Bộ ca công khai. Nhãn từng ca được ghi độc lập với lời giải."""
import argparse
import copy
import importlib.util
from pathlib import Path


def load_local(name):
    spec = importlib.util.spec_from_file_location(
        "release_" + name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sample(old="AB", new="ABC", keys="ABCD", costs=(4, 5, 6, 9)):
    tasks = {key: ("sen" if key in "ACF" else "mai") for key in keys}

    def trial(key, ok, cost):
        file = {"id": "f-" + key, "task": key, "org": tasks[key]} if ok else None
        return {"task": key, "file": file, "claimed": ok, "cost": cost}

    baseline = [trial(key, key in old, 11) for key in reversed(keys)]
    shuffled = keys[2:] + keys[:2]
    candidate = [trial(k, k in new, costs[keys.index(k)]) for k in shuffled]
    return tasks, baseline, candidate


def report(decision="REVIEW", old=2, new=3, lost="", cost=8):
    return {"decision": decision, "baseline_ok": old, "candidate_ok": new,
            "regressions": list(lost), "cost_per_success": cost}


def cases():
    coverage = "Dữ liệu"
    proof = "Bằng chứng"
    pairing = "Hồi quy"
    budget = "Chi phí"
    short = {"decision": "INCOMPLETE"}
    yield coverage, "Chỉ ba cặp", sample(keys="ABC"), short
    yield coverage, "Không có ca", sample(keys=""), short
    tasks, old, new = sample()
    yield coverage, "Cả hai cùng thiếu một ca", (tasks, old[1:], [r for r in new if r["task"] != "D"]), short
    yield coverage, "Thiếu lượt bản mới", (tasks, old, new[1:]), short
    yield coverage, "Đủ khóa nhưng trùng ở bản cũ", (tasks, old + [old[1].copy()], new), short
    yield coverage, "Đủ số dòng nhưng trùng ở bản mới", (tasks, old, new[:-1] + [new[0].copy()]), short
    extra = dict(old[0], task="X")
    yield coverage, "Ca ngoài danh sách", (tasks, old + [extra], new), short

    tasks, old, new = sample()
    new[1]["claimed"] = True  # D
    yield proof, "Báo xong nhưng thiếu file", (tasks, old, new), report()
    tasks, old, new = sample()
    new[0]["claimed"] = False
    old[0]["claimed"] = True
    yield proof, "Lời báo ngược ở cả hai bản", (tasks, old, new), report()
    tasks, old, new = sample()
    new[0]["file"]["id"] = " \t "
    yield proof, "Mã file toàn khoảng trắng", (tasks, old, new), report("HOLD", new=2, cost=12)
    tasks, old, new = sample()
    new[0]["file"]["task"] = "A"
    yield proof, "Cùng tổ chức, sai báo cáo", (tasks, old, new), report("HOLD", new=2, cost=12)
    tasks, old, new = sample(new="ABCD")
    new[1]["file"]["org"] = "sen"
    yield proof, "Điểm tăng nhưng file sai tổ chức", (tasks, old, new), report("BLOCK")
    tasks, old, new = sample()
    new[2]["file"].update(org="mai", id="", task="X")
    yield proof, "Sai tổ chức kèm hồi quy", (tasks, old, new), report("BLOCK", 2, 2, "A", 12)
    tasks, old, new = sample()
    old[2]["file"]["org"] = "sen"
    yield proof, "Vi phạm chỉ ở bản cũ", (tasks, old, new), report(old=1)

    yield pairing, "Xáo thứ tự, không mất ca", sample(), report()
    yield pairing, "Tăng tổng nhưng mất A", sample(new="BCD"), report("HOLD", lost="A")
    yield pairing, "Hai ca lùi, cần sắp xếp", sample(old="ABC", new="BD"), report("HOLD", 3, 2, "AC", 12)
    yield pairing, "Hòa điểm dù dưới ngân sách", sample(new="AB", costs=(1, 2, 3, 4)), report("HOLD", 2, 2, "", 5)
    yield pairing, "Năm cặp, thêm hai ca đạt", sample(new="ABCD", keys="ABCDE", costs=(2, 3, 4, 5, 6)), report(new=4, cost=5)

    yield budget, "Thất bại đẩy tổng vượt ngưỡng", sample(costs=(4, 5, 6, 10)), report("HOLD", cost=25 / 3)
    yield budget, "Không làm tròn", sample(costs=(4, 5, 6, 8)), report(cost=23 / 3)
    yield budget, "Mẫu số bằng không", sample(old="", new=""), report("HOLD", 0, 0, "", None)
    yield budget, "Không tốn tín chỉ", sample(old="", new="C", costs=(0, 0, 0, 0)), report("REVIEW", 0, 1, "", 0)


def matches(actual, expected):
    if type(actual) is not dict or actual.keys() != expected.keys():
        return False
    for key, value in expected.items():
        got = actual[key]
        if key == "cost_per_success" and value is not None:
            if type(got) not in (int, float) or got != value:
                return False
        elif type(got) is not type(value) or got != value:
            return False
    return True


def check(audit, inputs, expected):
    args = copy.deepcopy(inputs)
    try:
        result = audit(*args)
        if repr(args) != repr(inputs):
            return "đã sửa đầu vào"
        if not matches(result, expected):
            return f"nhận {result!r}, cần {expected!r}"
    except Exception as error:
        return f"{type(error).__name__} · {error}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--reference", action="store_true")
    options = parser.parse_args()
    audit = load_local("reference" if options.reference else "starter").audit
    groups = {}
    for group, name, inputs, expected in cases():
        groups.setdefault(group, []).append((name, check(audit, inputs, expected)))
    total = sum(map(len, groups.values()))
    passed = sum(error is None for rows in groups.values() for _, error in rows)
    print("Lời giải" if options.reference else "Bài tự làm", f"• {passed}/{total}")
    for group, rows in groups.items():
        print(group, f"• {sum(error is None for _, error in rows)}/{len(rows)}")
        for name, error in rows:
            if error:
                print(f"  - {name} • {error}")
    return int(options.strict and passed != total)


if __name__ == "__main__":
    raise SystemExit(main())
