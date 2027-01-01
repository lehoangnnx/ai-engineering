"""Compare crash recovery or step through an isolated simulation in separate processes."""
import argparse
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import time

from harness import Harness, SimulatedCrash
from service import Rejected


def experiment(folder, guarded):
    runner = Harness(folder)
    runner.initialize(guarded=guarded)
    waiting = runner.run(100)
    # Fixture emulates a trusted human approval outside the model policy.
    runner.approve("linh", waiting["quote"], now=110)
    try:
        runner.run(120, fault="after_commit")
    except SimulatedCrash:
        pass
    else:
        raise RuntimeError("Crash injection did not trigger")
    resumed = Harness(folder)
    result = resumed.run(130)
    counts = resumed.service.summary("sen", "TEAM-1")
    return {**counts, "phase": result["phase"], "sends": result["sends"], "trace": resumed.trace()}


def compare():
    for guarded in (False, True):
        with TemporaryDirectory() as folder:
            report = experiment(Path(folder), guarded)
            print("Đối soát" if guarded else "Gửi lại mù", "•", report["phase"],
                  f"• lượt chuẩn bị gửi {report['sends']} • lần tăng {report['effects']}",
                  f"• số chỗ 10 → {report['seats']}")
            print("  " + " → ".join(report["trace"]))


def stage(folder, action, now):
    if action == "request":
        folder.mkdir()
    elif not (folder / "checkpoints.sqlite3").is_file() or not (folder / "service.sqlite3").is_file():
        raise ValueError("Thiếu trạng thái. Hãy dùng request với một thư mục mới.")
    runner = Harness(folder)
    if action == "request":
        runner.initialize()
        runner.run(now)
    elif action == "approve":
        runner.approve("linh", runner.load()["quote"], now)
    elif action == "crash":
        if runner.load()["phase"] != "ready":
            raise ValueError("Chỉ mô phỏng sự cố sau khi đã duyệt.")
        try:
            runner.run(now, fault="after_commit")
        except SimulatedCrash:
            print("Giả lập thành công • dịch vụ đã ghi, harness chưa lưu biên nhận.")
    elif action == "resume":
        runner.run(now)
    state = runner.load()
    print(json.dumps({"phase": state["phase"], "quote": state["quote"],
                      "receipt": state["result"], "reason": state["reason"],
                      "service": runner.service.summary("sen", "TEAM-1"),
                      "trace": runner.trace()}, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, help="Thư mục riêng cho hai file SQLite")
    parser.add_argument("--stage", choices=["request", "approve", "crash", "status", "resume"])
    args = parser.parse_args()
    if args.state is None and args.stage is None:
        compare()
    elif args.state is None or args.stage is None:
        parser.error("Cần cả --state lẫn --stage.")
    else:
        try:
            stage(args.state, args.stage, int(time.time()))
        except (OSError, sqlite3.Error, ValueError, Rejected) as exc:
            parser.error(str(exc))


if __name__ == "__main__":
    main()
