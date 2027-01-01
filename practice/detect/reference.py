# Giữ hai ca ban đầu để thấy giới hạn của phép thử quá hạn.
CASES = [
    ("Bản còn hạn", {}, "P2"),
    ("Đã quá hạn", {"now": 61}, None),
    ("Đổi tổ chức", {"org": "may"}, None),
    ("Vừa thu hồi quyền", {"can_read": False}, None),
    ("Đã xuất bản bản mới", {"version": 4}, None),
    ("Đúng lúc hết hạn", {"now": 60}, None),
    ("Mất danh sách bằng chứng", {"chunks": []}, None),
    ("Chỉ còn đoạn khác", {"chunks": ["P1"]}, None),
    ("Đoạn đúng ở vị trí thứ hai", {"chunks": ["P1", "P2"]}, "P2"),
]
