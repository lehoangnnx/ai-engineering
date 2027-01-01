"""Replay scripted actions and check statuses and actual mock side effects."""
import json
from pathlib import Path

from workflow import Session

FIXTURES = Path(__file__).with_name("scenarios.json")


def replay(config, case):
    session = Session(config["actors"], config["orders"], config["approval_ttl_s"])
    results = []
    for step in case["steps"]:
        event = {k: v for k, v in step.items() if k != "expect"}
        results.append(session.step(**event))
    return results, session.effects()


def main():
    config = json.loads(FIXTURES.read_text(encoding="utf-8"))
    failed = 0
    total = 0
    for case in config["cases"]:
        results, effects = replay(config, case)
        total += len(results)
        expected = [step["expect"] for step in case["steps"]]
        ok = results == expected and effects == case["expected"]
        failed += int(not ok)
        print(case["id"], "PASS" if ok else "FAIL", " → ".join(results),
              f"| gọi mock={effects['gateway_calls']}, ghi={len(effects['ledger'])}")
        if not ok:
            print("Mong đợi:", expected, case["expected"], "\nGhi nhận:", effects)
    count = len(config["cases"])
    print(f"{count - failed}/{count} kịch bản đạt, {total} bước")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
