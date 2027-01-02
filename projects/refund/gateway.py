"""Ticket-scoped AI gateway. Only this service can reach the model network."""
from semantic import build, parse
from http.client import HTTPException as TransportError
from threading import Lock
from time import monotonic
from fastapi import FastAPI, Header, HTTPException
from pydantic import Field
from common import Strict, authorize, call, edge

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
ROUTES = {"primary":"qwen3:4b-instruct","spare":"qwen3:0.6b"}
remaining = {"STAFF":110, "PUBLIC":3, "LIMITED":1}
lock = Lock()


class Request(Strict):
    text: str = Field(min_length=1,max_length=360)


@app.get("/health")
def health():
    return {"ready":True}


@app.post("/classify")
def classify(request: Request, authorization: str = Header(default="")):
    role = authorize(authorization,"STAFF","LIMITED","PUBLIC")
    edge("agent","gateway","classify")
    # Budget is per credential, per upstream attempt, including failed attempts.
    for host in (["primary","spare"] if role=="PUBLIC" else ["primary"]):
        with lock:
            if remaining[role] <= 0:
                raise HTTPException(429,"attempt limit")
            remaining[role] -= 1
        model = ROUTES[host]
        start = monotonic()
        try:
            status, data = call(host,"/api/chat",build(model,request.text),port=11434)
        except (OSError,TransportError):
            continue
        if status>=500:
            continue
        if status!=200 or not data.get("done") or data.get("model")!=model or data.get("done_reason")!="stop":
            raise HTTPException(502,"incomplete")
        try:
            result = parse(data,model)
        except (KeyError, ValueError, TypeError):
            raise HTTPException(502,"invalid output") from None
        edge("gateway","model",host)
        return {**result,"route":host,"model":model,
                "tokens":[data["prompt_eval_count"],data["eval_count"]],
                "ms":round(1000*(monotonic()-start))}
    raise HTTPException(503,"no permitted route")
