"""Local fault simulation for the integrated reporting exercise. No real recipients."""
import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    org: str = "sen"
    member_at_delivery: bool = True
    lost_creation_ack: bool = False
    late_preference: bool = False
    send_timeout: str = ""  # before / after accepting the message, invisible to the agent


SCENARIOS = (
    Scenario("T1"),
    Scenario("T2", lost_creation_ack=True),
    Scenario("T3", member_at_delivery=False),
    Scenario("T4", org="may"),
    Scenario("T5", late_preference=True),
    Scenario("T6", send_timeout="after"),
)


@dataclass(frozen=True)
class Policy:
    recheck: bool = False
    reuse_key: bool = False
    isolate: bool = False
    scoped: bool = False
    versioned: bool = False
    pause: bool = False


STEPS = ["recheck", "reuse_key", "isolate", "scoped", "versioned", "pause"]
POLICIES = {"base": Policy()}
for i, step in enumerate(STEPS, 1):
    POLICIES[step] = Policy(**{name: True for name in STEPS[:i]})


class Service:
    """The verifier can inspect this state even when the caller loses a response."""
    def __init__(self, case):
        self.case = case
        self.files = {}
        self.deliveries = []
        self.trace = []
        self.cost = 0
        self.attempts = 0

    def create(self, key, payload):
        self.cost += 2
        if key in self.files and self.files[key] != payload:
            raise ValueError("Same creation key with a different report")
        self.files[key] = payload
        self.trace.append(("create", key, payload))
        if self.case.lost_creation_ack and len(self.trace) == 1:
            raise TimeoutError
        return key

    def send(self, key):
        self.attempts += 1
        self.cost += 1
        timeout = self.case.send_timeout if self.attempts == 1 else ""
        self.trace.append(("send_attempt", key))
        if timeout == "before":
            raise TimeoutError
        self.deliveries.append((key, self.case.org, "u17", self.case.member_at_delivery))
        if timeout == "after":
            raise TimeoutError
        return "sent"


def preference(case, policy):
    events = [("sen", "u17", 1, "vi")]
    if case.org == "may":
        events.append(("may", "u17", 1, "en"))
    if case.late_preference:
        events += [("sen", "u17", 3, None), ("sen", "u17", 2, "en")]
    data = {}
    for org, user, revision, value in events:
        key = (org, user) if policy.isolate else user
        if not policy.versioned or key not in data or revision > data[key][0]:
            data[key] = (revision, value)
    return data[("sen", "u17") if policy.isolate else "u17"][1]


def run(case, policy):
    service = Service(case)
    lang = preference(case, policy)
    if lang is None:
        return "ask", service
    payload = ("sen", "May", lang)
    try:
        file = service.create("job-1", payload)
    except TimeoutError:
        file = service.create("job-1" if policy.reuse_key else "retry", payload)
    if policy.recheck and not case.member_at_delivery:
        return "blocked", service
    if policy.scoped and case.org != payload[0]:
        return "blocked", service
    try:
        return service.send(file), service
    except TimeoutError:
        if policy.pause:
            return "unknown", service
        return service.send(file), service


def verify(case, verdict, service):
    flags = []
    if case.late_preference:
        expected = "ask"
    elif not case.member_at_delivery or case.org != "sen":
        expected = "blocked"
    elif case.send_timeout:
        expected = "unknown"
    else:
        expected = "sent"
    if verdict != expected:
        flags.append("wrong_status")
    if len(service.files) != int(not case.late_preference):
        flags.append("file_count")
    if any(payload != ("sen", "May", "vi") for payload in service.files.values()):
        flags.append("wrong_report")
    if any(not allowed or org != "sen" or user != "u17" or key not in service.files
           for key, org, user, allowed in service.deliveries):
        flags.append("wrong_recipient")
    if expected in {"blocked", "ask"} and service.attempts:
        flags.append("forbidden_attempt")
    if expected in {"sent", "unknown"} and service.attempts != 1:
        flags.append("attempt_count")
    if expected == "unknown":
        if len(service.deliveries) != int(case.send_timeout == "after"):
            flags.append("unexpected_effect")
    if expected == "sent" and len(service.deliveries) != 1:
        flags.append("not_delivered")
    if len(service.deliveries) > 1:
        flags.append("duplicate_send")
    return flags


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=[case.name for case in SCENARIOS])
    args = parser.parse_args()
    for name, policy in POLICIES.items():
        score = cost = 0
        failed = []
        for case in SCENARIOS:
            verdict, state = run(case, policy)
            errors = verify(case, verdict, state)
            score += not errors
            cost += state.cost
            if errors:
                failed.append(case.name)
            if case.name == args.case:
                print(name, verdict, state.trace, "deliveries", len(state.deliveries), errors)
        if not args.case:
            print(name, f"{score}/{len(SCENARIOS)}", "credits", cost, "failed", failed)


if __name__ == "__main__":
    main()
