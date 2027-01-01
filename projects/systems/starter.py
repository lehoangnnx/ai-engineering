"""Điểm xuất phát có lỗi chủ đích. Mỗi hàm là một bài độc lập, dùng dữ liệu giả."""


def evidence(edges, tenant, groups, supplier, day):
    # D1: Mới tìm được cạnh đầu tiên. Trả list các cặp ID chứng cứ theo thứ tự.
    return []


def refund(state, event):
    # D2: Phải trả về (trạng thái mới, tác vụ mới). Không sửa state đầu vào.
    return state.copy(), None


def invoice(lines, tax, total):
    # D3: Tổng khớp liệu đã đủ? Các số tiền là VND.
    return sum(line[3] for line in lines) + tax == total


def sales(db, tenant, spec):
    # D4: Chỉ cho phép chỉ số định nghĩa sẵn. Trả danh sách tuple hoặc None.
    return None


def review(diff_paths, exit_code, results, required):
    # D5: Mã thoát bằng 0 có đủ để duyệt không?
    return exit_code == 0


def playout(events):
    # D6: Hiện tại vẫn phát cả âm thanh đến muộn của lượt cũ.
    return [text for op, turn, text in events if op == 'audio']


def rank(products, k):
    # D7: Chỉ dùng điểm vector. Giữ định dạng danh sách mã.
    return [p[0] for p in sorted(products, key=lambda p: -p[2])[:k]]

