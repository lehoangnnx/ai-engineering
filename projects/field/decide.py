"""Never execute model-generated code, identifiers, permissions or SQL."""
import json
from models import complete


def choose(instruction, payload, choices):
    schema = {"type":"object","additionalProperties":False,"required":["choice"],
              "properties":{"choice":{"type":"string","enum":list(choices)}}}
    raw, usage = complete(instruction+" Return one choice as JSON. /no_think",payload,schema)
    obj = json.loads(raw)
    assert set(obj) == {"choice"} and obj["choice"] in choices
    print("MODEL",obj["choice"],usage)
    return obj["choice"]
