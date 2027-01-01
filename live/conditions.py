"""Bộ kiểm tra điều kiện cho kho chính sách tiếng Việt nhỏ của lab.

Chỉ so sánh câu hỏi với đoạn nằm trong kết quả đã qua kiểm tra quyền.
Không dùng ID tài liệu, ID câu hỏi, thứ hạng vàng hoặc đáp án để ra quyết định.
"""
import re
import unicodedata


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def has(text, pattern):
    return re.search(r"(?<!\w)(?:" + pattern + r")(?!\w)", text) is not None


# Từ điển khái niệm do nhóm nghiệp vụ duyệt. Có cả giá trị chưa có trong kho.
# Mở rộng từ điển là thay đổi chính sách, phải chấm lại cả nhóm có đáp án.
FACETS = {
    "zone": {
        "inner": r"nội thành|nội đô|trong thành phố",
        "outer": r"ngoại thành|ngoại ô|ngoài thành phố",
        "remote": r"liên tỉnh|ngoại tỉnh|khác tỉnh|quốc tế|nước ngoài",
    },
    "channel": {
        "card": r"thẻ(?: ngân hàng| tín dụng| ghi nợ)?|visa|mastercard",
        "wallet": r"ví(?: điện tử)?|momo|zalopay",
        "cash": r"tiền mặt|cod",
        "bank": r"chuyển khoản|tài khoản ngân hàng",
    },
    "plan": {
        "basic": r"cơ bản|basic",
        "business": r"doanh nghiệp|enterprise|business",
        "pro": r"cao cấp|chuyên nghiệp|premium|pro|nâng cao",
        "free": r"miễn phí|dùng thử|free",
    },
    "item": {
        "keyboard": r"bàn phím|keyboard",
        "headset": r"tai nghe|headset",
        "mouse": r"chuột(?: máy tính)?",
        "display": r"màn hình",
    },
    "variant": {
        "custom": r"khắc(?: tên| chữ| logo)?|cá nhân hóa|in tên",
        "standard": r"tiêu chuẩn|bản thường|loại thường|không khắc",
    },
    "stage": {
        "before_delivery": r"trước khi giao(?: hàng)?|chưa giao|chưa được giao",
        "after_delivery": r"sau khi (?:đã )?giao(?: hàng)?|giao xong|đã giao|đã nhận hàng",
        "before_approval": r"trước khi (?:được )?duyệt|chưa (?:được )?duyệt",
        "approved": r"được duyệt|đã duyệt|duyệt xong|duyệt hoàn tiền rồi",
    },
    "format": {"pdf": r"pdf", "xml": r"xml", "excel": r"excel|xlsx|csv", "paper": r"bản giấy|hóa đơn giấy"},
    "currency": {"usd": r"usd|đô la|đô mỹ", "eur": r"euro|eur"},
    "purpose": {
        "guarantee": r"bảo hành", "insurance": r"bảo hiểm",
        "discount": r"mã ưu đãi|mã giảm giá", "fx": r"tỉ giá|tỷ giá",
    },
}


def attributes(text):
    text = normalize(text)
    tags = set()
    # Dạng phủ định dài phải được nhận trước từ nằm bên trong nó.
    if has(text, r"không khắc(?: tên)?"):
        tags.add(("variant", "standard"))
        text = re.sub(r"\bkhông khắc(?: tên)?\b", " ", text)
    if has(text, r"(?:trước khi|chưa) được duyệt"):
        tags.add(("stage", "before_approval"))
        text = re.sub(r"\b(?:trước khi|chưa) được duyệt\b", " ", text)
    for name, choices in FACETS.items():
        for value, pattern in choices.items():
            if has(text, pattern):
                tags.add((name, value))
    tags.update(("code", v) for v in re.findall(r"(?<!\w)e[0-9]+(?!\w)", text))
    return tags


def unsupported(query, evidence):
    """Trả tên chiều thiếu, không suy ra tài liệu bị cấm hay sai sự thật."""
    gaps = {k for k, _ in attributes(query) - attributes(evidence)}
    # Chỉ có một cửa hàng trong kết nối thử nghiệm. Không đổi tenant theo câu hỏi.
    if has(normalize(query), r"mây"):
        gaps.add("store")
    return sorted(gaps)


# Luật định tuyến ticket tách phân loại khỏi kiểm tra chuyển người.
CATEGORIES = {
    "billing": r"hóa đơn|thanh toán|thu phí|trừ tiền|trừ phí|trừ (?:vào )?thẻ|tính phí|hoàn tiền|giao dịch|sao kê|trừ (?:hai|2) lần|gia hạn",
    "login": r"đăng nhập|mật khẩu|mất quyền truy cập|xác thực|otp|tài khoản|đăng xuất",
    "technical": r"lỗi(?: \d+)?|treo|sập|không (?:tải|mở|xuất|lưu|đồng bộ) được|trắng trang|crash|báo 5\d\d",
    "other": r"sự kiện|hội thảo|workshop|hội nghị|tuyển dụng|tài liệu đào tạo|báo giá|đào tạo",
}


def classify_rules(text):
    """Bộ luật độc lập. Nhãn không chắc chắn để trống cho mô hình xử lý."""
    text = normalize(text)
    intents = {label for label, pattern in CATEGORIES.items() if has(text, pattern)}
    if "login" in intents and "technical" in intents and has(text, r"đăng nhập|mật khẩu|otp"):
        intents.remove("technical")
    billing = "billing" in intents
    repeated = (billing and has(text, r"hai lần|2 lần|lặp|trùng|hai giao dịch|hai khoản|lần thứ (?:2|hai)")
                and not has(text, r"không (?:bị )?(?:trừ|thu|tính phí) (?:hai|2) lần|không (?:bị )?trùng"))
    takeover = has(text, r"bị chiếm|bị hack|bị xâm nhập|người lạ|thiết bị lạ|đăng nhập lạ|đăng nhập trái phép|không phải (?:tôi|mình)|tự đổi mật khẩu|bị đổi (?:email|mật khẩu)")
    widespread = has(text, r"(?:cả|toàn|toàn bộ) (?:công ty|tổ chức|doanh nghiệp|nhóm|đội|văn phòng|nhân viên|workspace)|tất cả (?:các )?(?:nhân viên|thành viên)|mọi (?:nhân viên|thành viên)|không ai")
    incident = widespread and bool(intents & {"technical", "login"})
    if takeover:
        intents.add("login")
    reason = "duplicate" if repeated else "account" if takeover else "outage" if incident else None
    return next(iter(intents)) if len(intents) == 1 else None, reason


def route(text, suggested):
    """Nhãn không rõ dùng dự đoán. Luật rủi ro chỉ có thể nâng cờ chuyển người."""
    label, reason = classify_rules(text)
    return [label or suggested[0], bool(reason) or suggested[1]]
