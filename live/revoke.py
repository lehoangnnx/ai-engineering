"""Kiểm tra một bản đã lưu sau khi kho tạm thu hồi tài liệu P4."""
import json
import os
from pathlib import Path
import sys

from policy import parse_choice, deliver
from store import confirm, search


def main():
    if "COURSE_ADMIN_DSN" in os.environ or not __debug__:
        raise RuntimeError("Phải kiểm tra bằng quyền đọc")
    records = json.loads(Path(__file__).with_name("documents.json").read_text(encoding="utf-8"))
    ref = next(r for r in records if r["id"] == "P4" and r["tenant"] == "sen" and r["active"])
    snapshot = [{k: ref[k] for k in ("id", "version", "text")}]
    rows = search("phí giao hàng nội thành", [], mode="lexical")
    # Cố định quyết định cũ để chỉ thay trạng thái trong DB.
    decision = parse_choice('{"choice":"P4"}', snapshot)
    reply = deliver(decision, snapshot, confirm)
    visible = snapshot[0] in rows
    mode = sys.argv[1]
    expected = {"before": (True, "answer"), "after": (False, "blocked")}[mode]
    assert (visible, reply["status"]) == expected
    print("REVOKE", json.dumps({"phase": mode, "visible": visible, "cached": reply["status"]}))


if __name__ == "__main__":
    main()
