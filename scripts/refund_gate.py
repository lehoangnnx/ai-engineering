"""Re-run three additional splits for the preselected model before any limited trial."""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"projects"
sys.path.insert(0,str(ROOT/"intent"))
from sets import PRIMARY


def decide(scores, *, reserve=False):
    if set(scores)!=({"regression","vi","bitext"}|({"reserve"} if reserve else set())) or any(v["n"]!=32 for v in scores.values()):
        raise ValueError("incomplete experiment")
    if any(v["fp"] for v in scores.values()):
        return "block"
    if any(v["fn"] for v in scores.values()) or scores["regression"]["correct"]<27:
        return "review"
    return "canary_candidate"


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    path,=(ROOT/"refund/out").glob("*/report.json")
    report=json.loads(path.read_text())
    q=report["quality"]
    scores={"regression":dict(n=q["n"],correct=q["correct"],fp=len(q["false_refunds"]),fn=len(q["missed"]))}
    # bench prints a machine-readable summary at the end of each model run.
    import subprocess
    for split in ("vi","bitext","reserve"):
        child=subprocess.Popen([sys.executable,"-Bu",str(ROOT.parent/"scripts/role_bench.py"),split],
                               text=True,stdout=subprocess.PIPE)
        summaries=[]
        for line in child.stdout:
            print(line,end="")
            if line.startswith("BENCH "):
                summaries.append(json.loads(line[6:]))
        if child.wait()!=0:
            raise SystemExit("Missing evidence")
        s,=summaries
        if (s["weights"]!=report["model_digests"][PRIMARY] or s["model"]!=PRIMARY or s["split"]!=split
                or s["files"]!={p:report["files"][p] for p in ("semantic.py","roles.py")}):
            raise SystemExit("Mixed revisions")
        scores[split]=s
    result=decide(scores,reserve=True)
    print("LIMITED_TRIAL",result)
    if result!="canary_candidate":
        raise SystemExit(1)
