"""Phân loại bằng B trước khi tạo DB. Chỉ ghi mã, dự đoán và số đo trong thư mục tạm."""
import json
import os
from pathlib import Path
import sys

from compare import classify
from models import CHAT, api
from study_spec import items


def main(batch, target):
    if CHAT != "qwen3.5:4b" or not __debug__ or any(k.endswith("_DSN") for k in os.environ):
        raise RuntimeError("Sai model hoặc tiến trình phân loại có quyền ngoài phạm vi")
    tags = {m["name"]: m["digest"] for m in api("tags")["models"]}
    _, _, tickets = items(batch)
    rows = {}
    for key, (text, _) in tickets.items():
        pred, usage = classify(text, True)
        rows[key] = {"pred": pred, "usage": usage, "proof": {"raw": pred}}
    data = {"model": CHAT, "digest": tags[CHAT], "batch": batch, "rows": rows}
    with Path(target).open("x", encoding="utf-8") as stream:
        json.dump(data, stream)


if __name__ == "__main__":
    main(*sys.argv[1:])
