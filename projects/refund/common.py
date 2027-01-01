import json
import os
import time
from http.client import HTTPConnection
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict


class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


def authorize(token, *roles):
    for role in roles:
        if token and os.environ.get(role) and token == "Bearer " + os.environ[role]:
            return role
    raise HTTPException(403, "forbidden")


def call(host, path, payload=None, role=None, port=8080, timeout=90):
    headers = {"Content-Type":"application/json"}
    if role:
        headers["Authorization"] = "Bearer " + os.environ[role]
    conn = HTTPConnection(host, port, timeout=timeout)
    try:
        data = None if payload is None else json.dumps(payload,ensure_ascii=False).encode()
        conn.request("GET" if data is None else "POST", path, data, headers)
        resp = conn.getresponse()
        body = resp.read(1024*1024+1)
        if len(body)>1024*1024:
            raise ValueError("oversized response")
        return resp.status, json.loads(body)
    finally:
        conn.close()


def wait(host, path="/health", port=8080):
    for _ in range(65):
        try:
            if call(host,path,port=port,timeout=2)[0]==200:
                return
        except OSError:
            pass
        time.sleep(1)
    raise TimeoutError(host)


def edge(source, target, operation):
    print("EDGE", source, target, operation, flush=True)
