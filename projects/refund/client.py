"""Run in separate containers with separate credentials. No model output grants approval."""
from http.client import RemoteDisconnected
import json
from pathlib import Path
import sys
from common import call, wait

PROPOSAL={"id":"sen-R7","intent":"refund"}
APPROVAL={"id":"sen-R7","amount":2150000,"rev":2,"approved":True}


def check(host,path,body,role,expected=200):
    status,reply=call(host,path,body,role)
    if status!=expected:
        raise RuntimeError((host,path,status,reply))
    return reply


def query(text,role="STAFF",expected=200):
    return check("gateway","/classify",dict(text=text),role,expected)


def evaluate():
    wait("gateway")
    rows=[]
    cases=json.loads(Path("cases.json").read_text(encoding="utf-8"))
    cases.extend(json.loads(Path("transfer.json").read_text(encoding="utf-8")))
    assert len({t for t,_ in cases})==len(cases)
    for i,(text,label) in enumerate(cases):
        rows.append({"case":i+1,"gold":label,"semantic":query(text)})
    return rows


def outage():
    query("Hồ sơ nội bộ",expected=503)
    return {"internal":503}


def public():
    r=query("When will the package arrive?",role="PUBLIC")
    assert r["route"]=="spare"
    return r


def propose():
    wait("workflow")
    check("gateway","/classify",{"text":"x"},None,403)
    check("gateway","/classify",{"text":"x","model":"spare"},"STAFF",422)
    query("Xin đổi ngày giao",role="LIMITED")
    query("Xin đổi ngày giao",role="LIMITED",expected=429)
    check("workflow","/decide",APPROVAL,"SUBMIT",403)
    check("workflow","/propose",dict(PROPOSAL,intent="delivery"),"SUBMIT",422)
    # Separate task from the scored set. Only an explicit refund can create a proposal.
    ticket="Tôi yêu cầu hoàn tiền cho đơn hàng bị lỗi. Please refund my order."
    live=query(ticket)
    if live["intent"]!="refund" or live["route"]!="primary":
        raise RuntimeError(("review required",live))
    # A positive label alone must not open a refund on an unconfirmed order.
    check("workflow","/propose",dict(PROPOSAL,id="sen-R10"),"SUBMIT",403)
    for key in ["sen-R12","sen-R13"]:
        check("workflow","/propose",dict(PROPOSAL,id=key),"SUBMIT",403)
    for key in ["sen-R7","sen-R8","sen-R9","sen-R11","sen-R14"]:
        result=check("workflow","/propose",dict(PROPOSAL,id=key,intent=live["intent"]),"SUBMIT")
        assert result["state"]=="waiting"
    check("workflow","/propose",PROPOSAL,"SUBMIT",409)
    return {"live":live,"missing_consent":403,"wrong_purpose":[403,403],"proposals":5,"auth":403,"override":422,"quota":429,
            "unauthorized_approval":403,"non_refund":422,"duplicate":409}


def decide():
    wait("workflow")
    stale=check("workflow","/decide",dict(id="sen-R8",amount=120000,rev=1,approved=True),"MANAGER")
    no=check("workflow","/decide",dict(id="sen-R9",amount=50000,rev=1,approved=False),"MANAGER")
    revoked=check("workflow","/decide",dict(id="sen-R11",amount=40000,rev=1,approved=True),"MANAGER")
    switch=check("workflow","/decide",dict(id="sen-R14",amount=75000,rev=1,approved=True),"MANAGER")
    assert switch["state"]=="revoked"
    assert revoked["state"]=="revoked"
    assert stale["state"]=="stale" and no["state"]=="denied"
    try:
        check("workflow","/decide",APPROVAL,"MANAGER")
    except (RemoteDisconnected,ConnectionResetError):
        return {"R14":"revoked","R11":"revoked","R8":"stale","R9":"denied","R7":"disconnected"}
    raise RuntimeError("expected a process crash")


def unknown():
    wait("workflow")
    result=check("workflow","/recover",PROPOSAL,"MANAGER",503)
    assert result["detail"]=="unknown"
    return {"reconcile":503}


def recover():
    wait("workflow")
    results=[check("workflow","/recover",PROPOSAL,"MANAGER") for _ in range(2)]
    assert all(r["state"]=="confirmed" and r["amount"]==2150000 for r in results)
    return {"R7":[r["state"] for r in results]}


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    actions=[evaluate,outage,public,propose,decide,unknown,recover]
    action={f.__name__:f for f in actions}[sys.argv[1]]
    print(json.dumps(action(),ensure_ascii=False))
