"""Ticket-scoped AI gateway. Only this service can reach the model network."""
import os
from roles import classify as legacy
from http.client import HTTPException as TransportError
from threading import Lock
from time import monotonic
from fastapi import FastAPI, Header, HTTPException
from pydantic import Field
from common import Strict, authorize, call, edge

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
ROUTES = {"primary":"qwen3:4b-instruct","spare":"qwen3:0.6b"}
TRIAGE=os.getenv("TRIAGE")=="v3"
if TRIAGE:
    from decision import PRIMARY, classify as triage
    ROUTES["primary"]=PRIMARY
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
        def infer(payload):
            with lock:
                if remaining[role] <= 0:
                    raise HTTPException(429,"attempt limit")
                remaining[role] -= 1
            status,data=call(host,"/api/chat",payload,port=11434)
            if status>=500:
                raise OSError("upstream failed")
            if status!=200:
                raise HTTPException(502,"incomplete")
            edge("gateway","model",host)
            return data
        model=ROUTES[host]
        start=monotonic()
        try:
            resolve=triage if TRIAGE and host=='primary' else legacy
            result=resolve(model,request.text,infer)
        except (OSError,TransportError):
            continue
        except (KeyError,ValueError,TypeError,AttributeError):
            raise HTTPException(502,"invalid output") from None
        return {**result,"route":host,"model":model,"ms":round(1000*(monotonic()-start))}
    raise HTTPException(503,"no permitted route")
