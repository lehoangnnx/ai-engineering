"""Recompute the published K1–K4 scores offline, including negative controls."""
from copy import deepcopy
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1] / "projects" / "refund"
sys.path.insert(0,str(ROOT))
from report import score, REQUIRED, architecture, audit_edges


def check():
    if not __debug__:
        raise SystemExit("Run without -O")
    snapshot=json.loads((ROOT/"evidence.json").read_text(encoding="utf-8"))
    report=snapshot["verified"]["report"]
    rows=snapshot["verified"]["pairs"]
    assert [r["case"] for r in rows]==list(range(1,33))
    assert len(snapshot["initial"]["pairs"])==16
    for name in ("initial","verified"):
        record=snapshot[name]
        assert "1 EDGE workflow provider submit" in record["events"]
        assert "1 EDGE workflow provider lookup" in record["events"]
        assert any("FAULT provider committed" in item for item in record["events"])
        assert record["report"]["receipts"]==[["sen-R7",2,2150000,1]]
        for v in ("baseline","candidate"):
            summary=record["report"]["quality"][v]
            assert summary["wrong"]==[r["case"] for r in record["pairs"] if r["gold"]!=r[v]["intent"]]
            assert summary["correct"]==len(record["pairs"])-len(summary["wrong"])
            assert summary["tokens"]==sum(sum(r[v]["tokens"]) for r in record["pairs"])
    for key,subset in [("development",rows[:16]),("transfer",rows[16:]),("quality",rows)]:
        assert score(subset)==report[key],key
    assert report["receipts"]==[["sen-R7",2,2150000,1]]
    assert report["recover"]["R7"]==["confirmed","confirmed"]
    assert report["private_outage"]==503 and report["public_fallback"]=="qwen3:0.6b"
    observed={tuple(k.split("->")) for k,count in report["edges"].items() if count>0}
    assert not audit_edges(architecture(),observed) and observed==REQUIRED
    assert report["edges"]["gateway->model"]==68+report["quality"]["second_reads"]
    assert report["edges"]["workflow->provider"]==2
    assert audit_edges(architecture(),observed|{("agent","provider")})==[("agent","provider")]
    # A second call must not make a positive decision on an unrelated ticket.
    injected=deepcopy(rows)
    test=next(r for r in injected if r["gold"]!="refund")
    test["candidate"]["intent"]="refund"
    test["verify"]=dict(test["candidate"],variant="verify")
    assert score(injected)["decision"]=="block"
    invalid=deepcopy(injected)
    invalid[test["case"]-1]["verify"]=None
    try:
        score(invalid)
    except AssertionError:
        pass
    else:
        raise AssertionError("missing verifier accepted")
    print("Refund evidence OK",snapshot["verified"]["run"],report["quality"]["decision"])


if __name__=="__main__":
    check()
