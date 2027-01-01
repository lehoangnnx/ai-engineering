# 02 · Dữ liệu và SQL cho một phép thử đáng tin

**02/40** · [← 01](01-python.md) · [Mục lục](../practice/map.md#chang-1) · [03 →](03-math.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Ngày nào quyết định giá bán?](#bao-gia)

Một yêu cầu hỗ trợ có thể gồm mười tin nhắn. Giả sử ta đưa chín tin đầu vào tập huấn luyện và tin cuối vào tập kiểm tra. Khi gặp tin cuối, mô hình có thể nhận ra cuộc hội thoại đã học. Nếu đạt điểm cao, liệu mô hình cũng xử lý tốt yêu cầu từ một cuộc hội thoại hoàn toàn mới?

## Mục tiêu

- Chọn một hàng dữ liệu tương ứng với một lần ra quyết định.
- Dùng SQL lọc, nối và tổng hợp dữ liệu mà không đếm trùng.
- Chia tập theo tình huống sử dụng, tìm dấu hiệu rò rỉ dữ liệu và bảo vệ tập kiểm tra.

## 1. Bắt đầu từ thời điểm dự đoán

Ngay khi nhận tin đầu tiên, hệ thống phải quyết định có chuyển yêu cầu cho nhân viên hay không. Mỗi yêu cầu tương ứng với một hàng dữ liệu, dù khách có gửi thêm bao nhiêu tin. Theo hướng dẫn nghiệp vụ, người đánh giá gán nhãn `requires_human` bằng 1 khi cần nhân viên hỗ trợ và bằng 0 khi khách có thể tự giải quyết. Nếu chưa thống nhất, hãy để trống nhãn và đưa yêu cầu vào danh sách cần xem lại.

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

Bảng `tickets` có một hàng cho mỗi yêu cầu, còn bảng `messages` có một hàng cho mỗi tin nhắn. Khóa ngoại `messages.ticket_id` cho biết tin nhắn thuộc yêu cầu nào. Trước khi chạy đoạn Python sau, thử đếm xem yêu cầu A sẽ xuất hiện mấy lần sau phép nối đầu tiên. Trong ví dụ này, SQLite lưu dữ liệu trong bộ nhớ.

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
# Đếm trực tiếp sau khi nối, lần này giữ cả D.
counts = db.execute("""
    SELECT COUNT(*), COUNT(m.message_id), COUNT(DISTINCT t.ticket_id)
    FROM tickets t LEFT JOIN messages m USING (ticket_id)
""").fetchone()
print(counts)
assert counts == (6, 5, 4)
db.close()
```

`WHERE` giữ các hàng thỏa điều kiện. Dấu `?` nhận giá trị qua tham số. Dấu phẩy trong `(cutoff,)` tạo tuple một phần tử. Các ngày dùng định dạng cố định `YYYY-MM-DD` nên so sánh chuỗi cho thứ tự ngày đúng trong ví dụ này. Với dữ liệu có giờ, cần thống nhất múi giờ và định dạng trước khi so sánh.

Yêu cầu A có ba tin nhắn nên nhãn 1 xuất hiện ba lần sau phép nối. B và C mỗi yêu cầu có một tin mang nhãn 0. Do đó, 60% là tỷ lệ **tin nhắn** thuộc các yêu cầu cần nhân viên hỗ trợ. Ở truy vấn sau, `GROUP BY` đếm số tin của từng yêu cầu trước khi nối bảng. `LEFT JOIN` giữ lại cả yêu cầu chưa có tin trong bảng phụ, còn `COALESCE` thay số lượng bị thiếu bằng 0. Tính theo **yêu cầu**, chỉ 1/3 cần nhân viên hỗ trợ. Tổng số tin giúp ta đối chiếu kết quả. Tại thời điểm nhận tin đầu tiên, hệ thống chưa biết khách sẽ gửi bao nhiêu tin nên không thể dùng tổng số tin để dự đoán.

**Hàng thứ sáu đến từ đâu?** Viết các cặp `(ticket_id, message_id)` sau phép nối cuối. A có ba cặp, B và C mỗi yêu cầu một cặp. D có `first_text` trong bảng chính nhưng chưa có bản ghi tương ứng ở bảng phụ. SQLite thêm hàng `(D, NULL)` để giữ D. [Ba phép đếm](https://www.sqlite.org/lang_aggfunc.html) lần lượt cho 6 hàng, 5 mã tin có giá trị và 4 yêu cầu khác nhau. Đổi riêng `COUNT(*)` thành `COUNT(DISTINCT t.ticket_id)` ở truy vấn đầu vẫn để A đóng góp **ba lần** vào `AVG`. Cần đưa cả dữ liệu tính trung bình về một hàng mỗi yêu cầu.

## 3. Chia tập theo câu hỏi triển khai

Tập huấn luyện (train) dùng để học tham số. Tập phát triển (dev hay validation) dùng để chọn mô hình, đặc trưng và ngưỡng. Tập kiểm tra (test) dùng để đánh giá cấu hình đã chốt. Không có tỷ lệ chia cố định phù hợp cho mọi dự án.

| Câu hỏi | Cách chia hợp lý | Điều cần xác nhận |
| --- | --- | --- |
| Yêu cầu độc lập từ cùng phân phối | Chia ngẫu nhiên, có thể phân tầng theo nhãn | Không có bản ghi lặp ở hai tập |
| Khách hàng chưa từng gặp | Đưa toàn bộ dữ liệu của mỗi khách vào cùng một tập | Không có mã khách hàng nào xuất hiện ở nhiều tập |
| Yêu cầu phát sinh tháng sau | Chia theo thời gian | Nhãn huấn luyện đã có trước ngày chốt |

Để đánh giá trên khách hàng mới trong tương lai, hãy chọn một mốc thời gian. Chỉ đưa vào tập kiểm tra những khách xuất hiện lần đầu sau mốc đó và ghi lại số mẫu bị loại. Nếu mục tiêu là dự đoán cho mọi yêu cầu tháng sau, kể cả của khách cũ, bạn có thể chia theo thời gian và để cùng một khách xuất hiện ở cả hai tập.

## 4. Rò rỉ dữ liệu có thể xảy ra trước khi học

Giả sử ta đo độ dài tin nhắn bằng số từ. Tập huấn luyện có hai tin dài 2 và 4 từ. Tập kiểm tra có một tin dài 60 từ. Để đưa trung bình của đặc trưng này trên tập huấn luyện về 0, ta trừ đi trung bình của hai tin đầu, tức là 3. Nếu tính trên cả ba tin, trung bình sẽ là 22. Khi ấy, ngay cả giá trị đưa vào mô hình cho tin đầu tiên cũng phụ thuộc vào dữ liệu kiểm tra.

Quy tắc tương tự áp dụng cho từ điển học từ dữ liệu, trọng số IDF, điền giá trị thiếu và chọn đặc trưng. Học phép biến đổi trên train rồi dùng nguyên trạng trên dev và test. Khi đánh giá chéo, thực hiện lại bước học riêng trong mỗi phần huấn luyện.

## Lỗi thường gặp

- `COUNT(*)` đếm tất cả hàng, còn `COUNT(requires_human)` bỏ qua nhãn `NULL`. Biến nhãn trống thành 0 tạo thêm ví dụ âm chưa được xác nhận.
- `AVG(DISTINCT requires_human)` chỉ giữ các **giá trị nhãn** khác nhau. Với cả 0 và 1, kết quả luôn là 0,5 dù tỷ lệ thật ra sao.
- Nếu xem lỗi trên tập kiểm tra sau mỗi lần sửa chỉ dẫn cho mô hình rồi tiếp tục chỉnh theo những lỗi đó, bạn đã dùng tập kiểm tra như tập phát triển. Lần đánh giá độc lập tiếp theo cần một tập dữ liệu mới.

## Bài tập

1. Trong bốn hàng trên, lấy các yêu cầu tháng Một để huấn luyện và các yêu cầu tháng Hai để kiểm tra. Kết quả có cho biết mô hình xử lý khách hàng mới tốt đến đâu không?
2. Trong truy vấn `good`, bỏ dòng `WHERE` và đối số `(cutoff,)` truyền vào `execute`. Tạm bỏ dòng `assert bad == ...` đang kiểm tra kết quả cũ. Dự đoán kết quả. Số nào dễ bị hiểu sai?

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Tập huấn luyện có hai khách hàng c1 và c2. Tập kiểm tra chỉ có c1, một khách đã xuất hiện trong tập huấn luyện. Nếu loại khách cũ, tập kiểm tra sẽ rỗng. Cần thu thập thêm dữ liệu trước khi công bố kết quả về khách mới.
2. Truy vấn trả về bốn yêu cầu, trung bình 1/3 và tổng năm tin. D không có tin trong bảng phụ nhưng vẫn hiện nhờ `LEFT JOIN`. `AVG` bỏ qua nhãn trống nên mẫu số là ba. Báo riêng độ phủ nhãn 3/4 và tỷ lệ chuyển người trong nhóm đã gán nhãn 1/3.

</details>

## Khi nào học tiếp?

Bạn đã sẵn sàng học tiếp khi mô tả được mỗi hàng đại diện cho điều gì, xác định được dữ liệu nào có sẵn lúc dự đoán và giải thích được mẫu số của từng tỷ lệ. Hãy thử giải thích cả lý do chọn cách chia tập trước khi xem điểm.

## Đọc thêm

- [Python · sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [SQLite · SELECT](https://www.sqlite.org/lang_select.html)
- [scikit-learn · Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)
- [scikit-learn · Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)

<a id="bao-gia"></a>

## Báo giá B2B · Ngày nào quyết định giá bán?

Đơn 120 hộp đến lúc 23:58 ngày 31/12/2026, được duyệt lúc 00:03 ngày 01/01/2027 theo giờ Việt Nam. Điều khoản quy định lấy ngày phát hành tại địa phương. S1 giảm 15% hết hiệu lực đầu năm, S3 giảm 10% bắt đầu cùng lúc. Đơn giá là 50.000 đồng.

**Bạn sẽ xử lý thế nào?** Viết truy vấn chọn phiên bản. Thử cả hai ngày, sau đó đề xuất cách trả lời khi tháng sau kế toán yêu cầu giải trình.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Dùng `start <= day AND day < end` sau khi xác định ngày theo múi giờ hợp đồng. Lọc cả tổ chức, mã, đơn vị và ngưỡng số lượng trước khi xếp bậc. Kết quả lần lượt là 5.100.000 và 5.400.000 đồng. Tránh `BETWEEN` vì lấy cả hai đầu. Lưu mã phiên bản bất biến, dữ liệu đã chốt, ngày tính và tổng tại lúc ghi. Truy vấn bảng giá hiện tại không tái dựng được lịch sử nếu ai đó sửa đè.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 03 →](03-math.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Ticket A có hai tin, B chưa có tin nào. Sau khi nối trái từ bảng ticket sang bảng tin nhắn, `COUNT(*)` và `COUNT(message.id)` có bằng nhau không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**3 và 2.** B đóng góp một hàng có mã tin nhắn là `NULL`. Muốn đếm ticket, hãy đếm các mã ticket phân biệt.

</details>

**Bài tự làm** · Tạo dữ liệu SQLite có ticket chưa có tin. So ba cách đếm và giải thích.

[Đối chiếu bài 02 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-02)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 02 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 02`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 02`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

---

Mỗi ticket giờ là một quan sát. Bài 03 sẽ biểu diễn các đặc trưng của nó bằng số.

**[Bài tiếp theo · 03 · Vector và gradient →](03-math.md)**

[← 01](01-python.md) · [Mục lục](../practice/map.md#chang-1) · [Thuật ngữ](../reference/glossary.md) · **02/40**
