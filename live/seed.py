"""Tách công việc chuẩn bị dữ liệu ra khỏi tiến trình agent."""
from importlib.metadata import version
import json
from pathlib import Path
import platform
import argparse

from models import api, embed, select, CHAT, EMBED
from policy import parse_choice
from store import bootstrap, checks, search


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rooms", action="store_true")
    args = parser.parse_args()
    tags = {m["name"]: m["digest"] for m in api("tags")["models"]}
    meta = {"python": platform.python_version(), "mcp": version("mcp"), "psycopg": version("psycopg"),
            "ollama": api("version")["version"], CHAT: tags[CHAT], EMBED: tags[EMBED]}
    print("VERSIONS", json.dumps(meta))
    records = json.loads(Path(__file__).with_name("documents.json").read_text(encoding="utf-8"))
    if args.rooms:
        room_file = Path(__file__).parent / "rooms" / "documents.json"
        records.extend(json.loads(room_file.read_text(encoding="utf-8")))
    vectors = embed([d["text"] for d in records], documents=True)
    bootstrap(records, vectors)
    query = "phí giao hàng nội thành"
    vector = embed([query])[0]
    stats = checks(query, vector)
    print("DATABASE", json.dumps(stats))
    candidates = search(query, vector)
    assert len(candidates) == 3 and any(x["id"] == "P4" for x in candidates)
    raw, usage = select(query, candidates)
    choice = parse_choice(raw, candidates)
    print("INFERENCE", json.dumps(dict(docs=len(records), dimensions=len(vector),
                                      choice=choice, **usage)))


if __name__ == "__main__":
    main()
