"""Vòng hai. Ràng buộc hành động, đối tượng, đại lượng và mốc thời gian."""
import re
from conditions import classify_rules, has, normalize, unsupported


# Khái niệm được nêu trong câu cần có bằng chứng tương ứng trong nguồn.
# Đây là từ điển nhỏ theo nghiệp vụ, không phải bộ suy luận tiếng Việt tổng quát.
CONCEPTS = {
    "sync": r"đồng bộ|sync",
    "warehouse": r"kho|tồn kho",
    "contacts": r"danh bạ|liên hệ khách hàng",
    "refund": r"hoàn tiền|tiền hoàn|hoàn lại tiền|hoàn phí",
    "delivery": r"giao hàng|giao đơn|giao một đơn|vận chuyển|ship|giao nhận",
    "packaging": r"đóng gói|gói quà|bao bì",
    "fee": r"phí(?!m)|cước|giá cước",
    "rate": r"phần trăm|tỷ lệ|tỉ lệ",
    "support": r"hỗ trợ|tiếp nhận yêu cầu|nhận yêu cầu|bộ phận kỹ thuật",
    "resolution": r"giải quyết|khắc phục|hoàn tất xử lý|phản hồi|trả lời yêu cầu",
    "time_unit": r"phút|giây",
    "submitted": r"(?:gửi|tạo|nộp) (?:đề nghị|yêu cầu|đơn hoàn)",
    "invoice": r"hoá đơn|hóa đơn|invoice",
    "statement": r"đối soát|sao kê|bảng kê",
    "keyboard": r"bàn phím|keyboard",
    "writing": r"bút|sổ tay",
    "return": r"đổi trả|trả hàng|trả lại|đổi hàng",
    "address": r"địa chỉ|nơi nhận|điểm giao|chỗ nhận",
    "phone": r"điện thoại|số di động|sđt|số liên lạc",
    "email": r"email|thư điện tử",
    "cancel": r"hủy|huỷ",
    "recipient": r"tên người nhận|đổi người nhận",
    "receiving": r"ngày nhận hàng|khi nhận hàng|lúc nhận hàng",
    "purchased": r"ngày mua|ngày đặt|ngày thanh toán",
    "exception": r"lễ|tết|ngày nghỉ",
}


def concepts(text):
    s = normalize(text)
    return {name for name, pattern in CONCEPTS.items() if has(s, pattern)}


def gaps(query, passage):
    result = set(unsupported(query, passage))
    required = concepts(query)
    result.update(required - concepts(passage))
    # Nếu chưa nhận ra chủ đề nào, tránh suy ra rằng mọi điều kiện đã thỏa.
    if not required and not has(normalize(query), r"e[0-9]+|pdf|thẻ|gói cơ bản|nội thành"):
        result.add("unknown")
    return sorted(result)


def policy(text):
    """Phát hiện thêm phạm vi sự cố và hành động trái ý chủ tài khoản."""
    topic, risk = classify_rules(text)
    s = normalize(text)
    all_users = has(s, r"không (?:một )?ai|tất cả|toàn bộ|cả công ty|mọi người|toàn công ty")
    # Chỉ coi 'cả n' là toàn tổ chức khi cùng câu nêu tổng số người tương ứng.
    count = re.search(r"\b([1-9][0-9]*) (?:nhân viên|thành viên|người)\b", s)
    if count and has(s, r"cả " + count[1] + r" (?:người|nhân viên|thành viên)"):
        all_users = True
    broken = has(s, r"văng|treo|quay mãi|không phản hồi|bị đơ|sập|lỗi|không hoạt động|bị đứng|bị thoát|không truy cập được")
    if broken and all_users:
        topic = topic or "technical"
        risk = risk or "outage"
    changed = has(s, r"(?:đổi|thay|đặt lại|thay đổi) (?:mật khẩu|email|số điện thoại)|đăng nhập")
    disowned = has(s, r"không (?:hề )?(?:thực hiện|yêu cầu|làm|thao tác|cho phép|đăng nhập)|chưa từng|ngoài ý muốn|trái phép")
    if changed and disowned:
        topic = "login"
        risk = risk or "account"
    if topic is None and has(s, r"đại lý|hợp tác|hội nghị|đăng ký buổi|mở lớp|góp ý|giới thiệu sản phẩm|đề xuất"):
        topic = "other"
    return topic, risk


def route_again(text, suggested):
    label, risk = policy(text)
    return [label or suggested[0], bool(risk) or suggested[1]]
