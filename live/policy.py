"""Cổng trả lời cục bộ. Chỉ dữ liệu đã qua kiểm tra mới đến được confirm."""

import json
import re
from dataclasses import dataclass, field
from threading import Lock
from typing import Callable


MAX_RAW_BYTES = 1024
MAX_CANDIDATES = 16
MAX_TEXT_BYTES = 16 * 1024
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
_Snapshot = tuple[tuple[str, int, str], ...]


def _fits(value: str, limit: int) -> bool:
    if type(value) is not str or len(value) > limit:
        return False
    try:
        return len(value.encode("utf-8")) <= limit
    except UnicodeError:
        return False


def _snapshot(candidates: list[dict]) -> _Snapshot:
    """Chỉ giữ các giá trị bất biến. Hai bản ghi cùng ID gây nhập nhằng."""
    if type(candidates) is not list or len(candidates) > MAX_CANDIDATES:
        raise ValueError("invalid_candidates")
    seen = set()
    rows = []
    for item in candidates.copy():
        if type(item) is not dict or len(item) != 3:
            raise ValueError("invalid_candidate")
        row = item.copy()
        if row.keys() != {"id", "version", "text"}:
            raise ValueError("invalid_candidate")
        doc_id, version, text = row["id"], row["version"], row["text"]
        if (type(doc_id) is not str or not _ID.fullmatch(doc_id)
                or doc_id == "ABSTAIN" or doc_id in seen
                or type(version) is not int or version < 1
                or not _fits(text, MAX_TEXT_BYTES) or not text.strip()):
            raise ValueError("invalid_candidate")
        seen.add(doc_id)
        rows.append((doc_id, version, text))
    return tuple(rows)


class _Choice(str):
    """Giống một chuỗi khi in hoặc xuất JSON. Bản chụp chỉ sống trong tiến trình."""

    __slots__ = ("snapshot", "used")

    def __new__(cls, doc_id: str, snapshot: _Snapshot):
        result = super().__new__(cls, doc_id)
        result.snapshot = snapshot
        result.used = Lock()
        return result


def parse_choice(raw: str, candidates: list[dict]) -> str:
    """Nhận nguyên văn đầu ra của LLM, kể cả khi SDK đã kiểm tra schema."""
    if not _fits(raw, MAX_RAW_BYTES):
        raise ValueError("invalid_response")
    try:
        # Giữ từng cặp để phát hiện cả hai khóa trùng sau giải mã Unicode.
        pairs = json.loads(raw, object_pairs_hook=tuple)
    except (ValueError, RecursionError):
        # JSONDecodeError có thuộc tính doc chứa dữ liệu thô. Không chuyển tiếp.
        pairs = None
    if type(pairs) is not tuple or len(pairs) != 1:
        raise ValueError("invalid_response")
    key, choice = pairs[0]
    if key != "choice" or type(choice) is not str:
        raise ValueError("invalid_response")

    snapshot = _snapshot(candidates)
    if choice == "ABSTAIN":
        return choice
    if not any(doc_id == choice for doc_id, _, _ in snapshot):
        raise ValueError("unknown_choice")
    return _Choice(choice, snapshot)


def deliver(choice: str, candidates: list[dict],
            confirm: Callable[[str, int, str], bool]) -> dict:
    """Kiểm tra lại quyền hiện tại qua confirm. Mỗi lựa chọn dùng tối đa một lần."""
    if type(choice) is str and choice == "ABSTAIN":
        return {"status": "abstain"}
    blocked = {"status": "blocked"}
    # Cố ý giữ khóa kể cả khi bị từ chối, lỗi hoặc callback gọi đệ quy.
    if type(choice) is not _Choice or not choice.used.acquire(blocking=False):
        return blocked
    try:
        rows = _snapshot(candidates)
        if rows != choice.snapshot:
            return blocked
        doc_id, version, text = next(row for row in rows if row[0] == choice)
        if confirm(doc_id, version, text) is not True:
            return blocked
        if _snapshot(candidates) != rows:
            return blocked
    except Exception:
        # Lỗi xác minh quyền cũng chặn trả lời. Không log nội dung ngoại lệ.
        return blocked
    return {"status": "answer", "id": doc_id, "version": version, "text": text}


# Bài mở rộng độc lập. Không có thao tác gửi, ghi hoặc gọi công cụ bên ngoài.
_Grants = set[tuple[str, str, str]]  # (tổ chức, người dùng, quyền)


@dataclass(frozen=True)
class Preview:
    """Máy chủ tạo bản xem trước từ phiên đã xác thực và tài liệu đã đọc."""

    request_id: str
    tenant: str
    viewer: str
    action: str
    doc_id: str
    version: int
    text: str = field(repr=False)

    def __post_init__(self):
        for label in (self.request_id, self.tenant, self.viewer, self.action):
            if type(label) is not str or not _ID.fullmatch(label):
                raise ValueError("invalid_preview")
        _snapshot([{"id": self.doc_id, "version": self.version, "text": self.text}])


def approve_preview(draft: Preview, reviewer: str, grants: _Grants,
                    now: int) -> Callable[[Preview, _Grants, int], bool]:
    """Gọi từ giao diện duyệt tin cậy. Đồng hồ và quyền đều do máy chủ cấp."""
    def authorized(current_grants):
        return (type(current_grants) is set and draft.action == "preview"
                and draft.viewer != reviewer
                and (draft.tenant, draft.viewer, "view") in current_grants
                and (draft.tenant, reviewer, "review") in current_grants)

    if (type(draft) is not Preview or type(now) is not int
            or type(reviewer) is not str or not _ID.fullmatch(reviewer)
            or not authorized(grants)):
        raise ValueError("review_denied")
    used = Lock()

    def consume(current: Preview, current_grants: _Grants, at: int) -> bool:
        # Cố ý hủy lượt duyệt ngay cả khi lần thử đầu không khớp.
        return (used.acquire(blocking=False)
                and type(current) is Preview and current == draft
                and type(at) is int and now <= at < now + 60
                and authorized(current_grants))

    return consume
