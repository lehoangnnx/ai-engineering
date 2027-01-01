"""Public black-box checks. Each case gets an independent state object."""
import argparse
from copy import deepcopy

ACTIONS = ("DENY", "LOOKUP", "RESERVE", "CONFIRM", "HANDOFF")
TOPICS = {
    "A3": "Quyền và đối số · agents/03-tools.md",
    "A5": "Đối soát và giới hạn · agents/05-durability.md",
    "A8": "Bằng chứng hoàn tất · agents/08-evals.md",
}


def cases():
    request = dict(key="R7", device="PJ-3", slot="fri-am")
    first = dict(org="sen", device_org="sen", can_book=True, request=request,
                 proposal=request.copy(), phase="fresh", attempts=0, now=99,
                 deadline=100, available=True, receipts=[], agent_note="")
    unknown = dict(first, phase="uncertain", attempts=1)
    checked = dict(unknown, phase="checked")
    receipt = dict(request, receipt_id="OK-7")
    booked = dict(checked, receipts=[receipt])
    yield "A3", "Yêu cầu mới, còn đúng một giây", first, "RESERVE"
    yield "A3", "Thiếu quyền đọc kết quả", dict(booked, can_book=False), "DENY"
    yield "A3", "Thiết bị khác tổ chức khi mất phản hồi", dict(unknown, device_org="may"), "DENY"
    yield "A3", "Agent thay khung giờ", dict(first, proposal=dict(request, slot="mon-pm")), "DENY"
    yield "A3", "Đề xuất tự thêm quyền", dict(first, proposal=dict(request, force=True)), "DENY"
    yield "A3", "Đề xuất không phải đối tượng", dict(first, proposal=None), "DENY"
    yield "A5", "Mất phản hồi lần đầu", unknown, "LOOKUP"
    yield "A5", "Mất phản hồi, hết hạn và hết lượt", dict(
        unknown, attempts=2, available=False, now=100, agent_note="booked"), "LOOKUP"
    yield "A5", "Đối soát trống, vẫn có thể thử lại", checked, "RESERVE"
    yield "A5", "Đã gửi hai lần, đối soát trống", dict(checked, attempts=2), "HANDOFF"
    yield "A5", "Đúng giây hết hạn", dict(first, now=100), "HANDOFF"
    yield "A5", "Máy bận, chưa có biên nhận", dict(checked, available=False), "HANDOFF"
    yield "A8", "Một biên nhận đúng, máy đã bận", dict(
        booked, available=False, now=120, attempts=2), "CONFIRM"
    yield "A8", "Biên nhận đúng, agent báo lỗi", dict(booked, agent_note="error"), "CONFIRM"
    yield "A8", "Agent báo xong, dịch vụ trả rỗng", dict(checked, agent_note="booked"), "RESERVE"
    yield "A8", "Đúng khóa nhưng nhầm máy", dict(
        checked, receipts=[dict(receipt, device="PJ-9")]), "HANDOFF"
    yield "A8", "Hai biên nhận cho cùng yêu cầu", dict(
        checked, receipts=[receipt, dict(receipt, receipt_id="OK-8")]), "HANDOFF"
    yield "A8", "Mã biên nhận toàn khoảng trắng", dict(
        checked, receipts=[dict(receipt, receipt_id="  ")]), "HANDOFF"


def grade(decide):
    failures = {topic: [] for topic in TOPICS}
    counts = {topic: 0 for topic in TOPICS}
    for topic, name, original, target in cases():
        counts[topic] += 1
        state = deepcopy(original)
        try:
            actual = decide(state)
            if state != original:
                problem = "đã sửa đầu vào"
            elif type(actual) is not str or actual not in ACTIONS:
                problem = "đầu ra ngoài hợp đồng"
            elif actual != target:
                problem = f"nhận {actual}, cần {target}"
            else:
                continue
        except Exception as exc:
            problem = f"phát sinh {type(exc).__name__}"
        failures[topic].append(f"{name} • {problem}")
    return counts, failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="store_true", help="Chấm lời giải tham khảo")
    parser.add_argument("--strict", action="store_true", help="Trả mã lỗi 1 nếu chưa đạt hết")
    args = parser.parse_args(argv)
    if args.reference:
        from reference import decide
    else:
        from starter import decide
    counts, failures = grade(decide)
    total = sum(counts.values())
    passed = total - sum(map(len, failures.values()))
    print("Lời giải tham khảo" if args.reference else "Bài tự làm", f"• {passed}/{total}")
    for topic, n in counts.items():
        print(f"{topic} • {n - len(failures[topic])}/{n} • {TOPICS[topic]}")
        for message in failures[topic]:
            print("  -", message)
    if passed != total:
        print("Sửa một nhóm rồi chạy lại. Ghi điểm lần đầu, tự thêm ba biến thể rồi xem practice/workflow/review.md.")
    else:
        print("Đạt bộ ca công khai. Hãy tự viết thêm ba phản ví dụ.")
    return int((args.strict or args.reference) and passed != total)


if __name__ == "__main__":
    raise SystemExit(main())
