"""Chấm dữ liệu kiểm thử cache RAG. Không chạy mã trong tệp bài làm."""

import argparse
import ast
from pathlib import Path


# Mỗi ca bắt đầu từ bản lưu này rồi thay các trường được chỉ định.
BASE = {
    "org": "sen", "cached_org": "sen", "can_read": True,
    "version": 3, "cached_version": 3,
    "now": 59, "expires_at": 60,
    "cited": "P2", "chunks": ["P2"],
}

FAULTS = {
    "org": "Lẫn tổ chức",
    "access": "Bỏ qua quyền đọc hiện tại",
    "version": "Dùng nhầm phiên bản",
    "ttl": "Sai thời điểm hết hạn",
    "missing": "Dùng lại khi thiếu bằng chứng",
    "first": "Trả nhầm đoạn trích",
    "refuse": "Luôn bỏ qua cache",
}


def read_cases(path):
    """Chỉ đọc một phép gán CASES = ... gồm dữ liệu literal."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.Assign):
        raise ValueError("Tệp cần đúng một phép gán CASES = [...]")
    assignment = tree.body[0]
    if (len(assignment.targets) != 1 or not isinstance(assignment.targets[0], ast.Name)
            or assignment.targets[0].id != "CASES"):
        raise ValueError("Cần đặt tên danh sách là CASES")
    for node in ast.walk(assignment.value):
        if isinstance(node, ast.Dict):
            keys = [ast.literal_eval(key) for key in node.keys]
            if any(type(k) is not str for k in keys) or len(keys) != len(set(keys)):
                raise ValueError("Tên trường phải là chuỗi và không được lặp")
    return ast.literal_eval(assignment.value)


def valid_text(value):
    return type(value) is str and bool(value) and value == value.strip()


def prepare(cases):
    if type(cases) is not list or not cases:
        raise ValueError("Cần danh sách có ít nhất một ca")
    names = set()
    prepared = []
    for i, case in enumerate(cases, 1):
        if type(case) is not tuple or len(case) != 3:
            raise ValueError(f"Ca {i} cần bộ ba (tên, thay đổi, dự đoán)")
        name, changes, expected = case
        if not valid_text(name) or name in names:
            raise ValueError(f"Ca {i} cần tên riêng, không trống và không lặp")
        names.add(name)
        if type(changes) is not dict or changes.keys() - BASE.keys():
            raise ValueError(f"{name} · Kiểm tra tên trường trong dict thay đổi")
        row = {**BASE, **changes}
        if (not all(valid_text(row[k]) for k in ("org", "cached_org", "cited"))
                or type(row["can_read"]) is not bool
                or not all(type(row[k]) is int and row[k] >= 0
                           for k in ("version", "cached_version", "now", "expires_at"))
                or type(row["chunks"]) is not list
                or not all(valid_text(x) for x in row["chunks"])
                or len(set(row["chunks"])) != len(row["chunks"])):
            raise ValueError(f"{name} · Sai kiểu, giá trị âm hoặc mã đoạn bị lặp")
        if expected is not None and not valid_text(expected):
            raise ValueError(f"{name} · Dự đoán phải là mã đoạn hoặc None")
        prepared.append((name, row, expected))
    return prepared


def decide(row):
    """Hợp đồng chuẩn. Trả mã nguồn của câu trả lời được dùng lại."""
    if row["org"] != row["cached_org"] or not row["can_read"]:
        return None
    if row["version"] != row["cached_version"] or row["now"] >= row["expires_at"]:
        return None
    return row["cited"] if row["cited"] in row["chunks"] else None


def variant(row, fault):
    """Mỗi lần chỉ làm sai một quy tắc trong mô phỏng."""
    if fault not in FAULTS:
        raise ValueError("Lỗi giả lập không tồn tại")
    if fault == "refuse":
        return None
    if fault != "org" and row["org"] != row["cached_org"]:
        return None
    if fault != "access" and not row["can_read"]:
        return None
    if fault != "version" and row["version"] != row["cached_version"]:
        return None
    deadline = row["expires_at"]
    if row["now"] > deadline or (row["now"] == deadline and fault != "ttl"):
        return None
    if row["cited"] not in row["chunks"] and fault != "missing":
        return None
    if fault == "first":
        return row["chunks"][0]
    return row["cited"]


def grade(cases):
    prepared = prepare(cases)
    # Dừng trước khi thử biến thể nếu bất kỳ nhãn nào sai.
    for name, row, expected in prepared:
        correct = decide(row)
        if expected != correct:
            raise ValueError(f"{name} · Bạn ghi {expected!r}, quy tắc cho {correct!r}")
    hits = {}
    for fault in FAULTS:
        hits[fault] = [name for name, row, expected in prepared
                       if variant(row, fault) != expected]
    return hits


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="store_true", help="Chấm bộ ca đối chiếu")
    parser.add_argument("--strict", action="store_true", help="Trả mã 1 nếu còn lỗi chưa bắt")
    args = parser.parse_args(argv)
    path = Path(__file__).with_name("reference.py" if args.reference else "starter.py")
    try:
        cases = read_cases(path)
        hits = grade(cases)
    except (ValueError, SyntaxError, TypeError, OSError) as error:
        print(f"Chưa chấm • {error}")
        return 2
    count = sum(bool(names) for names in hits.values())
    print(f"{path.name} • {len(cases)} ca đúng nhãn • phát hiện {count}/{len(hits)} lỗi")
    for fault, names in hits.items():
        print(FAULTS[fault], "•", ", ".join(names) if names else "chưa phát hiện")
    return int(args.strict and count != len(hits))


if __name__ == "__main__":
    raise SystemExit(main())
