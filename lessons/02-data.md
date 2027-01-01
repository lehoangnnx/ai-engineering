# 02 · Dữ liệu và SQL cho một phép thử đáng tin

[← Mục lục](../README.md)

Mỗi yêu cầu hỗ trợ có thể gồm mười tin nhắn. Nếu chín tin đầu vào tập học và tin cuối vào tập kiểm tra, mô hình có cơ hội nhận ra cuộc hội thoại cũ. Điểm số đo được khi ấy trả lời một câu hỏi khác với “mô hình có xử lý được yêu cầu mới không?”.

## Mục tiêu

- Chọn một hàng dữ liệu tương ứng với một lần ra quyết định.
- Dùng SQL lọc, nối và tổng hợp dữ liệu mà không đếm trùng.
- Chia tập theo tình huống sử dụng, tìm dấu hiệu rò rỉ dữ liệu và bảo vệ tập kiểm tra.

## 1. Bắt đầu từ thời điểm dự đoán

Giả sử hệ thống quyết định có chuyển yêu cầu cho nhân viên ngay khi nhận tin đầu tiên. Một quan sát là một yêu cầu. Nhãn `requires_human` bằng 1 khi người đánh giá xác định cần nhân viên theo hướng dẫn nghiệp vụ, bằng 0 khi có thể tự phục vụ. Nếu còn tranh cãi, để nhãn trống và đưa vào quy trình rà soát riêng.

| Trường | Ý nghĩa | Được đưa vào mô hình? |
| --- | --- | --- |
| `ticket_id` | Khóa chính, duy nhất cho từng yêu cầu | Dùng đối chiếu |
| `customer_id` | Khách có thể gửi nhiều yêu cầu | Dùng kiểm tra phân nhóm |
| `opened_at` | Thời điểm nhận tin đầu tiên | Có thể trích giờ nếu có căn cứ |
| `first_text` | Nội dung đã có khi quyết định | Có |
| `requires_human` | Nhãn do người đánh giá cung cấp | Chỉ làm mục tiêu học |
| `resolved_by` | Ai đã giải quyết sau đó | Không, thông tin tương lai |

**Đặc trưng** (feature) là dữ liệu đầu vào dùng để dự đoán. **Nhãn** (label) là điều ta muốn dự đoán. Trước khi huấn luyện, hãy thử dựng lại từng hàng chỉ bằng dữ liệu có ở thời điểm nhận yêu cầu. Cột nào buộc phải chờ tới lúc xử lý xong là dấu hiệu cần kiểm tra.

## 2. Một phép nối khiến tỷ lệ thay đổi

Bảng `tickets` có một hàng cho mỗi yêu cầu, bảng `messages` có một hàng cho mỗi tin. Khóa ngoại `messages.ticket_id` nối một tin về yêu cầu của nó. Chạy đoạn mã này trong Python. SQLite lưu toàn bộ ví dụ trong bộ nhớ.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE tickets (
    ticket_id TEXT PRIMARY KEY NOT NULL,
    customer_id TEXT NOT NULL,
    opened_at TEXT NOT NULL,
    first_text TEXT NOT NULL,
    requires_human INTEGER CHECK (requires_human IN (0, 1))
);
CREATE TABLE messages (
    message_id INTEGER PRIMARY KEY,
    ticket_id TEXT NOT NULL REFERENCES tickets(ticket_id)
);
""")
rows = [
    ("A", "c1", "2026-01-02", "Tôi bị trừ tiền hai lần", 1),
    ("B", "c2", "2026-01-04", "Đổi mật khẩu ở đâu?", 0),
    ("C", "c1", "2026-02-05", "Cảm ơn nhé", 0),
    ("D", "c3", "2026-03-01", "Xem giúp tôi", None),
]
db.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?, ?)", rows)
db.executemany("INSERT INTO messages VALUES (?, ?)",
               [(1, "A"), (2, "A"), (3, "A"), (4, "B"), (5, "C")])

cutoff = "2026-03-01"
bad = db.execute("""
    SELECT COUNT(*), AVG(requires_human)
    FROM tickets JOIN messages USING (ticket_id)
    WHERE opened_at < ? AND requires_human IS NOT NULL
""", (cutoff,)).fetchone()

good = db.execute("""
    WITH per_ticket AS (
        SELECT ticket_id, COUNT(*) AS n
        FROM messages GROUP BY ticket_id
    )
    SELECT COUNT(*), AVG(t.requires_human), SUM(COALESCE(p.n, 0))
    FROM tickets AS t LEFT JOIN per_ticket AS p USING (ticket_id)
    WHERE t.opened_at < ? AND t.requires_human IS NOT NULL
""", (cutoff,)).fetchone()

print(bad)   # (5, 0.6)
print(good)  # (3, 0.3333333333333333, 5)
assert bad == (5, 3/5) and good == (3, 1/3, 5)
db.close()
```

`WHERE` giữ các hàng thỏa điều kiện. Dấu `?` nhận giá trị qua tham số. Dấu phẩy trong `(cutoff,)` tạo tuple một phần tử. Các ngày dùng định dạng cố định `YYYY-MM-DD` nên so sánh chuỗi cho thứ tự ngày đúng trong ví dụ này. Với dữ liệu có giờ, cần thống nhất múi giờ và định dạng trước khi so sánh.

Phép nối đầu tạo ba hàng nhãn 1 từ A và hai hàng nhãn 0 từ B, C. Vì thế 60% là tỷ lệ tính theo **tin nhắn**. Truy vấn sau dùng `GROUP BY` đếm tin của từng yêu cầu trước khi nối. `LEFT JOIN` giữ cả yêu cầu chưa có tin trong bảng phụ, `COALESCE` đổi số tin thiếu thành 0. Tỷ lệ theo **yêu cầu** là 1/3. Tổng số tin dùng để đối soát, không đưa vào dự đoán sớm.

## 3. Chia tập theo câu hỏi triển khai

Tập huấn luyện (train) dùng để học tham số. Tập phát triển (dev hay validation) dùng để chọn mô hình, đặc trưng và ngưỡng. Tập kiểm tra (test) dùng để đánh giá cấu hình đã chốt. Không có tỷ lệ chia cố định phù hợp cho mọi dự án.

| Câu hỏi | Cách chia hợp lý | Điều cần xác nhận |
| --- | --- | --- |
| Yêu cầu độc lập từ cùng phân phối | Chia ngẫu nhiên, có thể phân tầng theo nhãn | Không có bản ghi lặp ở hai tập |
| Khách hàng chưa từng thấy | Giữ toàn bộ dữ liệu một khách trong một tập | Giao giữa các tập ID khách bằng rỗng |
| Yêu cầu phát sinh tháng sau | Chia theo thời gian | Nhãn huấn luyện đã có trước ngày chốt |

Nếu cần đánh giá trên khách mới trong tương lai, chốt mốc thời gian rồi giới hạn test ở khách xuất hiện lần đầu sau mốc đó. Ghi số mẫu bị loại. Nếu chỉ chia theo thời gian, một khách cũ có thể xuất hiện ở cả hai phía và điều này hợp lý cho bài toán dự báo lưu lượng thực tế.

## 4. Rò rỉ dữ liệu có thể xảy ra trước khi học

Giả sử độ dài tin trong train là 2 và 4, còn test có một tin dài 60. Trung bình đúng để tâm hóa đầu vào là 3. Nếu dùng tất cả các hàng, trung bình thành 22. Khi đó ngay cả biểu diễn của mẫu train đầu tiên cũng phụ thuộc vào dữ liệu test.

Quy tắc tương tự áp dụng cho từ điển học từ dữ liệu, trọng số IDF, điền giá trị thiếu và chọn đặc trưng. Học phép biến đổi trên train rồi dùng nguyên trạng trên dev và test. Khi đánh giá chéo, thực hiện lại bước học riêng trong mỗi phần huấn luyện.

## Lỗi thường gặp

- `COUNT(*)` đếm tất cả hàng, còn `COUNT(requires_human)` bỏ qua nhãn `NULL`. Biến nhãn trống thành 0 tạo thêm ví dụ âm chưa được xác nhận.
- `AVG(DISTINCT requires_human)` chỉ giữ các **giá trị nhãn** khác nhau. Với cả 0 và 1, kết quả luôn là 0,5 dù tỷ lệ thật ra sao.
- Xem test sau mỗi lần sửa prompt biến test thành tập phát triển. Khi đã dùng lỗi test để chỉnh hệ thống, cần một tập mới cho lần đánh giá độc lập tiếp theo.

## Bài tập

1. Trong bốn hàng trên, lấy tháng Một làm train và tháng Hai làm test. Có thể kết luận về khả năng xử lý khách mới không?
2. Bỏ bộ lọc ngày và nhãn trong truy vấn thứ hai. Dự đoán kết quả. Số nào dễ bị hiểu sai?

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Train chứa c1, c2. Test chỉ có c1 nên toàn bộ khách test đã xuất hiện. Nếu lọc theo khách mới, tập test rỗng. Cần thu thập thêm dữ liệu thay vì công bố điểm.
2. Truy vấn trả về bốn yêu cầu, trung bình 1/3 và tổng năm tin. D không có tin trong bảng phụ nhưng vẫn hiện nhờ `LEFT JOIN`. `AVG` bỏ qua nhãn trống nên mẫu số là ba. Báo riêng độ phủ nhãn 3/4 và tỷ lệ chuyển người trong nhóm đã gán nhãn 1/3.

</details>

## Khi nào học tiếp?

Bạn có thể viết một câu mô tả đơn vị quan sát, vẽ ranh giới dữ liệu có sẵn khi dự đoán, giải thích mẫu số của từng tỷ lệ và biện minh cho cách chia tập trước khi xem điểm.

## Đọc thêm

- [Python · sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [SQLite · SELECT](https://www.sqlite.org/lang_select.html)
- [scikit-learn · Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)
- [scikit-learn · Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)

<!-- nav -->

---

[← Bài 01](01-python.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 03 →](03-math.md)

**Kiểm tra sau bài** · Tạo dữ liệu SQLite có ticket chưa có tin. So ba cách đếm và giải thích. [Tự ôn 02](../practice/README.md) với lệnh `python3 practice/study.py --topic 02 --quiz` từ gốc repo.
