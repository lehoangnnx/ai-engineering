"""Bản sửa sau khi xem lỗi của D. Chỉ dùng để hồi quy, không đổi số liệu cũ."""
import re

from conditions import has, normalize
from revision import gaps, policy


def audit(query, passage):
    """Giữ nguyên văn để trích. Chỉ chuẩn hóa bản dùng cho kiểm tra."""
    text = normalize(query)
    # Tên thiết bị xuất hiện như vị trí của thông báo, không phải hàng hóa.
    text = re.sub(r"\bmàn hình (?:hiện|hiển thị|báo)\b", "thông báo", text)
    missing = set(gaps(text, passage))
    basis = normalize(passage)
    # Kiểm tra mốc thời gian và vật mang thuộc tính. Không suy ngược ngày mua thành ngày nhận.
    if has(text, r"đặt mua|ngày đặt|từ khi mua|ngày mua") and not has(basis, r"ngày mua|ngày đặt"):
        missing.add("purchase_time")
    if has(text, r"hộp(?: đựng)?|vỏ hộp|bao bì") and not has(basis, r"hộp|bao bì"):
        missing.add("container")
    # Chỉ có cửa hàng Sen trong danh mục. Giới hạn này không cấp quyền truy cập.
    for store in re.findall(r"\bcửa hàng\s+(\w+)", text):
        if store != "sen":
            missing.add("store")
    return sorted(missing)


def assess(text):
    s = normalize(text)
    label, risk = policy(s)
    separate = has(s, r"(?:tháng|kỳ|đơn|hóa đơn|giao dịch|dịch vụ) khác nhau|mỗi (?:khoản|tháng) (?:ứng|tương ứng) với")
    dual = has(s, r"bị thu|bị trừ|thu tiền|tính phí") and has(s, r"cả (?:trên )?thẻ .+ (?:và|lẫn) thẻ")
    if separate and risk == "duplicate":
        risk = None
    if dual and not separate:
        label, risk = "billing", "duplicate"

    # Phân biệt nhu cầu tìm tài liệu với sự cố thực tế.
    learning = has(s, r"mẫu hướng dẫn|tài liệu|khóa học|hướng dẫn cách") and has(
        s, r"phòng tránh|nhận biết|phòng ngừa|cảnh giác")
    control = has(s, r"người lạ|thiết bị lạ|số lạ|máy lạ|trái phép|bị chiếm|bị hack")
    if learning and not control and risk is None:
        label = "other"
    if risk == "account" and has(s, r"không đăng nhập được") and not control and has(
            s, r"quên mật khẩu|gõ sai|nhập sai"):
        risk = None
    if control and has(s, r"đăng nhập|mất quyền truy cập|thay số|tài khoản"):
        label, risk = "login", "account"

    # Không lấy chính cụm “cả N người” làm tổng số của công ty.
    symptoms = has(s, r"lỗi|trắng trơn|treo|sập|văng|quay mãi|đơ|tự thoát|không truy cập được")
    if symptoms and label is None:
        label = "technical"
    total = re.search(r"\b(?:công ty|tổ chức|bên tôi|bên em|công ty em|công ty tôi) "
                      r"(?:chỉ )?có ([1-9][0-9]*|hai|ba|bốn) (?:nhân viên|người|thành viên)\b", s)
    everyone = has(s, r"(?:cả|toàn|toàn bộ) (?:công ty|tổ chức|doanh nghiệp)|"
                      r"tất cả (?:các )?phòng ban|không (?:một )?ai trong (?:công ty|tổ chức)")
    if total:
        everyone |= has(s, "cả " + total[1])
    limited = has(s, r"phòng khác|bộ phận khác|người khác|nhân viên khác|phòng kế toán|riêng tôi")
    if risk == "outage" and (limited or not everyone):
        risk = None
    if symptoms and everyone and not limited and risk is None:
        risk = "outage"
    return label, risk


def recommend(text, suggestion):
    topic, risk = assess(text)
    # Không tự tắt cờ cảnh báo đã có từ LLM.
    return [topic or suggestion[0], bool(risk) or suggestion[1]]
