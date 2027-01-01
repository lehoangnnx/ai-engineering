"""Run paired trace evaluation on the bundled samples or a new manifest and JSONL."""
import argparse
from pathlib import Path

from evaluator import evaluate, load

HERE = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    parser.add_argument("--traces", type=Path, default=HERE / "traces.jsonl")
    args = parser.parse_args(argv)
    try:
        cases, k, rows = load(args.manifest, args.traces)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    reports, regressions, reasons = evaluate(cases, k, rows)
    n = len(cases)
    for name, report in reports.items():
        cost = "N/A" if report["cost"] is None else f"{report['cost']:.2f}"
        print(f"{name} • đạt {report['wins']}/{n*k} • pass@{k} {report['any_pass']}/{n}"
              f" • pass^{k} {report['all_pass']}/{n} • tổng {report['credits']} tín chỉ giả lập"
              f" • mỗi lượt đạt {cost}")
        for cid, trial, flags in report["flagged"]:
            print(f"  {cid} lần {trial} • {', '.join(flags)}")
    for cid in cases:
        old, new = (report["counts"][cid] for report in reports.values())
        print(f"{cid} • {old}/{k} → {new}/{k} " + ("[giảm]" if cid in regressions else ""))
    print("HOLD • " + ", ".join(reasons) if reasons else "REVIEW • chuyển sang đánh giá thủ công")


if __name__ == "__main__":
    main()
