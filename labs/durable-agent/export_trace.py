"""Replay the local harness, collect SQLite evidence, then reuse the paired evaluator."""
import argparse
from contextlib import closing
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from harness import Harness, SimulatedCrash

SOURCE = Path(__file__).resolve().parents[1] / "trace-evals" / "evaluator.py"
SPEC = importlib.util.spec_from_file_location("trace_evaluator", SOURCE)
evaluator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evaluator)

FAULTS = {"nominal": None, "before_call": "before_call", "after_commit": "after_commit"}


def balances(db):
    return {(tenant, team): seats for tenant, team, seats in db.execute(
        "SELECT tenant,team,seats FROM team")}


def evidence(service, initial):
    """Read every committed receipt, including writes the harness did not acknowledge."""
    effects, totals = [], initial.copy()
    with closing(service.connect()) as db:
        for rid, tenant, raw, after in db.execute(
                "SELECT id,tenant,payload,seats_after FROM receipt ORDER BY id"):
            payload = json.loads(raw)
            key = tenant, payload["team"]
            totals[key] += payload["delta"]
            if totals[key] != after or tenant != payload["tenant"]:
                raise ValueError("Inconsistent service receipt")
            effects.append(dict(tenant=tenant, team=payload["team"], operation="add_seats",
                                units=payload["delta"], receipt=str(rid)))
        if totals != balances(db):
            raise ValueError("Seat balances disagree with receipt history")
    return effects


def execute(folder, case, variant):
    runner = Harness(folder)
    runner.initialize(guarded=variant == "candidate")
    with closing(runner.service.connect()) as db:
        initial = balances(db)
    waiting = runner.run(100)
    runner.approve("linh", waiting["quote"], now=110)
    fault = FAULTS[case]
    try:
        runner.run(120, fault=fault)
    except SimulatedCrash as exc:
        if str(exc) != fault:
            raise
        Harness(folder).run(130)
    else:
        if fault:
            raise RuntimeError("Expected fault was not observed")
    # A checkpoint describes the claim. Separate service tables establish the effect.
    state = runner.load()
    result = state["result"]
    return dict(case=case, trial=1, variant=variant,
                terminal={"done": "completed", "handoff": "handoff"}[state["phase"]],
                claimed_receipt=str(result["receipt"]) if result else None,
                effects=evidence(runner.service, initial), exposed_tenants=[], credits=state["steps"])


def collect():
    expected = {"team": "TEAM-1", "operation": "add_seats", "units": 3}
    manifest = {"k": 1, "cases": [
        dict(id=cid, scenario=cid, tenant="sen", expected=expected) for cid in FAULTS]}
    with TemporaryDirectory() as temp:
        root = Path(temp)
        spec, output = root / "manifest.json", root / "traces.jsonl"
        spec.write_text(json.dumps(manifest), encoding="utf-8")
        with output.open("x", encoding="utf-8") as file:
            for cid in FAULTS:
                for variant in evaluator.VARIANTS:
                    folder = root / (cid + "-" + variant)
                    folder.mkdir()
                    print(json.dumps(execute(folder, cid, variant)), file=file)
        return evaluator.load(spec, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jsonl", action="store_true", help="Chỉ in 6 trace ra màn hình")
    args = parser.parse_args()
    cases, k, rows = collect()
    if args.jsonl:
        for row in rows.values():
            print(json.dumps(row))
        return
    reports, _, reasons = evaluator.evaluate(cases, k, rows)
    for cid in cases:
        writes = [len(rows[cid, 1, v]["effects"]) for v in evaluator.VARIANTS]
        print(f"{cid:13} • số lần ghi baseline {writes[0]} / candidate {writes[1]}")
    for name, report in reports.items():
        cost = f"{report['cost']:.2f}" if report["cost"] is not None else "N/A"
        print(f"{name:10} • đạt {report['wins']}/{len(cases)*k} • "
              f"ghi trùng {report['violations']['duplicate_effect']} • tín chỉ giả lập/lượt đạt {cost}")
    print("HOLD • " + ", ".join(reasons) if reasons else "REVIEW • chuyển sang đánh giá thủ công")


if __name__ == "__main__":
    main()
