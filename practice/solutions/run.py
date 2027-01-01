"""Chạy một hoặc tất cả bài đối chiếu, không thay đổi tiến độ học."""
import argparse
import csv
from importlib import import_module
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def group(key):
    if key.isdecimal():
        return "basics" if int(key) <= 10 else "systems"
    return "agents" if key.startswith("A") else "advanced"


def main():
    if not __debug__:
        raise SystemExit("Bỏ cờ -O để chạy các kiểm tra.")
    with (HERE.parent / "checkpoints.csv").open(encoding="utf-8", newline="") as bank:
        topics = [row["id"] for row in csv.DictReader(bank)]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", type=str.upper, choices=topics, metavar="MÃ",
                        help="Một mã bài như 03, A5 hoặc R1")
    args = parser.parse_args()
    if args.topic:
        key = args.topic
        result = import_module(group(key)).CASES[key]()
        print(f"{key} • {result}")
        print(f"Đối chiếu tại practice/solutions/{group(key)}.md#bai-{key.lower()}")
        return
    # Mỗi nhóm có thể dùng module cùng tên như demo, chạy trong tiến trình riêng.
    for name in ("basics", "systems", "agents", "advanced"):
        expected = [k for k in topics if group(k) == name]
        code = ("from " + name + " import CASES\n"
                "import sys\n"
                "assert set(CASES) == set(sys.argv[1:])\n"
                "for key in sys.argv[1:]: print(key, '•', CASES[key]())")
        subprocess.run([sys.executable, "-B", "-c", code, *expected], cwd=HERE,
                       check=True, timeout=60)
    print(f"Đã chạy {len(topics)} bài đối chiếu. Đây là kết quả của mã mẫu.")


if __name__ == "__main__":
    main()
