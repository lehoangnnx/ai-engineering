"""Offline replay, interactive exercise or explicit local Ollama loop."""
import argparse
import json
from pathlib import Path
import sys
from http.client import HTTPException

from gate import SCHEMA, action, replay, run

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "local-llm"))
from chat import ChatError, local_transport, unique  # noqa: E402

SEQUENCE = [
    action("read", "guide"), action("read", "orders"),
    action("patch", "orders", 1250, 3), action("patch", "orders", 1250, 2),
    action("read", "notify"), action("patch", "notify", 80, 0),
    action("finish"),
]


def local(model, transport):
    def decide(state):
        data = {"model": model, "stream": False, "format": SCHEMA,
                "options": {"temperature": 0, "num_predict": 512},
                "messages": [
                    {"role": "system", "content": state["goal"] + json.dumps(SCHEMA)},
                    {"role": "user", "content": json.dumps(
                        {"remaining": state["remaining"], "history": state["history"]},
                        ensure_ascii=False)}]}
        try:
            envelope = json.loads(transport(data), object_pairs_hook=unique)
            if (not isinstance(envelope, dict) or "error" in envelope
                    or envelope.get("done") is not True or envelope.get("done_reason") == "length"):
                raise ValueError
            msg = envelope.get("message")
            if (not isinstance(msg, dict) or msg.get("role") != "assistant"
                    or not isinstance(msg.get("content"), str) or msg.get("tool_calls")):
                raise ValueError
            return json.loads(msg["content"], object_pairs_hook=unique)
        except (OSError, ChatError, HTTPException) as error:
            raise ValueError("transport") from error
    return decide


def interactive(state):
    if not state["history"]:
        print(state["goal"], json.dumps(SCHEMA, ensure_ascii=False), sep="\n")
    else:
        print(json.dumps(state["history"][-1], ensure_ascii=False))
    return json.loads(input(f'{state["remaining"]}> '), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--live", metavar="LOCAL_MODEL")
    modes.add_argument("--interactive", action="store_true")
    modes.add_argument("--trial", action="store_true", help="Replay the saved exercise")
    parser.add_argument("--budget", type=int, choices=range(1, 10), default=9)
    args = parser.parse_args()
    if args.live is not None:
        if not args.live.strip():
            parser.error("Missing local model")
        mode, decide = "OLLAMA", local(args.live, local_transport)
    elif args.interactive:
        mode, decide = "INTERACTIVE", interactive
    elif args.trial:
        actions = json.loads(Path(__file__).with_name("trial.json").read_text(encoding="utf-8"))
        mode, decide = "TRIAL REPLAY", replay(actions)
    else:
        mode, decide = "SCRIPTED REPLAY", replay(SEQUENCE)
    result = run(decide, args.budget)
    print(mode)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["outcome"] == "ready_for_review" else 1


if __name__ == "__main__":
    sys.exit(main())
