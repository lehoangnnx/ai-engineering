# W2 · Thử dừng chương trình tại năm thời điểm trong một lần cấp chỗ

**36/40** · [← W1](workflows.md) · [Mục lục](../practice/map.md#chang-6) · [I1 →](serving.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Cùng một sự kiện được giao hai lần](#bao-gia)

**Thời lượng gợi ý 90–120 phút.** Hai đoạn Python chạy độc lập bằng thư viện chuẩn từ phiên bản 3.9. Không cần broker, tài khoản cloud hoặc mô hình AI. Bạn sẽ đo số chỗ ở nguồn, số bản sao trên kênh sự kiện và số chỗ trong báo cáo. Hãy dùng số liệu để xác định lỗi ở bên gửi hay bên nhận.

## 1. Vẽ ranh giới giao dịch trước khi sửa code

Chỉ có một tổ chức, một nhóm, một yêu cầu mua thêm 3 chỗ và một chức năng lập báo cáo. Số chỗ ban đầu là 10. Giả sử việc kiểm tra quyền và chống lặp lệnh mua đã được giải quyết ở [bài A5](../agents/05-durability.md). Trong thí nghiệm này, mỗi ca chỉ gọi `purchase` **một lần**. Mục đích là cô lập lỗi khi truyền kết quả giữa các hệ thống.

Ba tệp SQLite đóng ba vai trò. `source` lưu số chỗ thật và có thể lưu sự kiện cần gửi. `queue` mô phỏng nhật ký của kênh truyền. `report` lưu số chỗ hiển thị và có thể lưu mã đã xử lý. Mỗi giao dịch chỉ truy cập một cơ sở dữ liệu.

Trước khi xem phần `cases` trong mã, hãy dự đoán số chỗ trong báo cáo sau khi khôi phục.

| Điểm dừng | Chương trình vừa làm gì? | Câu hỏi |
|---|---|---|
| `before_source_commit` | Đã chạy câu lệnh SQL, giao dịch nguồn còn mở | Còn dòng outbox nào có thể gửi không? |
| `after_source_commit` | Đã lưu 13 chỗ nhưng chưa gửi | Không có outbox thì dựa vào đâu để biết cần gửi E8? |
| `after_publish` | Kênh đã lưu E8, nguồn vẫn đánh dấu chưa gửi | Có bao nhiêu bản sao trên kênh khi tiến trình chuyển tiếp chạy lại? |
| `inside_report` | Đã ghi mã vào inbox, chưa cộng vào báo cáo | Lần giao sau có bị bỏ qua nhầm không? |
| `after_report_commit` | Đã cộng chỗ, chưa xác nhận xử lý với kênh | Một bản ghi trên kênh có thể dẫn tới hai lượt xử lý không? |

## 2. Gây lỗi và đo kết quả

Lưu thành `outbox.py` rồi chạy `python3 outbox.py`. Mỗi dòng kết quả bắt đầu bằng số thứ tự ca. Năm số trong ngoặc lần lượt là **số chỗ thật, số bản ghi trên kênh, số lượt gọi bên nhận, số chỗ trên báo cáo, số mã trong inbox**.

Đọc hàm `run` trước để xem thứ tự gọi các hàm. `StopHere` mô phỏng việc bị ngắt đúng một lần. Chương trình đóng và mở lại kết nối giữa các giao dịch. Khi bị ngắt ở phía nhận, chương trình gọi lại với cùng sự kiện, tương ứng một lần giao lại vì chưa có xác nhận.

```python
from contextlib import contextmanager, closing
from pathlib import Path
import sqlite3
import tempfile


class StopHere(Exception):
    pass


@contextmanager
def transaction(path):
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            yield db
        except BaseException:
            db.execute("ROLLBACK")
            raise
        else:
            db.execute("COMMIT")


def initialize(root):
    source, queue, report = (root / name for name in ("source", "queue", "report"))
    with transaction(source) as db:
        db.execute("CREATE TABLE team(seats INTEGER NOT NULL)")
        db.execute("INSERT INTO team VALUES (10)")
        db.execute("CREATE TABLE outbox(id TEXT PRIMARY KEY NOT NULL, "
                   "delta INTEGER NOT NULL, sent INTEGER NOT NULL DEFAULT 0)")
    with transaction(queue) as db:
        db.execute("CREATE TABLE log(pos INTEGER PRIMARY KEY, id TEXT, delta INTEGER)")
    with transaction(report) as db:
        db.execute("CREATE TABLE summary(seats INTEGER NOT NULL)")
        db.execute("INSERT INTO summary VALUES (10)")
        db.execute("CREATE TABLE inbox(id TEXT PRIMARY KEY NOT NULL, delta INTEGER NOT NULL)")
    return source, queue, report


def purchase(source, use_outbox, stop):
    with transaction(source) as db:
        db.execute("UPDATE team SET seats = seats + 3")
        if use_outbox:
            db.execute("INSERT INTO outbox(id, delta) VALUES ('E8', 3)")
        if stop == "before_source_commit":
            raise StopHere
    if stop == "after_source_commit":
        raise StopHere


def send(queue, event):
    with transaction(queue) as db:
        db.execute("INSERT INTO log(id, delta) VALUES (?, ?)", event)


def relay(source, queue, stop=None):
    with transaction(source) as db:
        event = db.execute("SELECT id, delta FROM outbox WHERE sent = 0").fetchone()
    if event is None:
        return
    send(queue, event)
    if stop == "after_publish":
        raise StopHere
    with transaction(source) as db:
        db.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (event[0],))


def apply(report, event, dedupe, stop=None):
    event_id, delta = event
    with transaction(report) as db:
        if dedupe:
            prior = db.execute("SELECT delta FROM inbox WHERE id = ?", (event_id,)).fetchone()
            if prior is not None:
                if prior != (delta,):
                    raise ValueError("Cùng mã nhưng khác nội dung")
                return
            db.execute("INSERT INTO inbox VALUES (?, ?)", event)
            if stop == "inside_report":
                raise StopHere
        db.execute("UPDATE summary SET seats = seats + ?", (delta,))
    if stop == "after_report_commit":
        raise StopHere


def run(stop, use_outbox, dedupe):
    with tempfile.TemporaryDirectory() as folder:
        source, queue, report = initialize(Path(folder))
        try:
            purchase(source, use_outbox, stop)
            if not use_outbox:
                send(queue, ("E8", 3))
        except StopHere:
            pass  # Không chạy lại lệnh mua
        if use_outbox:
            try:
                relay(source, queue, stop)
            except StopHere:
                relay(source, queue)

        with transaction(queue) as db:
            events = db.execute("SELECT id, delta FROM log ORDER BY pos").fetchall()
        deliveries = 0
        for event in events:
            deliveries += 1
            try:
                apply(report, event, dedupe, stop)
            except StopHere:
                deliveries += 1
                apply(report, event, dedupe)

        with transaction(source) as db:
            actual = db.execute("SELECT seats FROM team").fetchone()[0]
        with transaction(report) as db:
            displayed = db.execute("SELECT seats FROM summary").fetchone()[0]
            seen = db.execute("SELECT COUNT(*) FROM inbox").fetchone()[0]
        return actual, len(events), deliveries, displayed, seen


cases = [
    # điểm dừng, có outbox, có inbox, kết quả mong đợi
    (None,                 False, False, (13, 1, 1, 13, 0)),
    ("before_source_commit", True, True, (10, 0, 0, 10, 0)),
    ("after_source_commit", False, False, (13, 0, 0, 10, 0)),
    ("after_source_commit", True,  False, (13, 1, 1, 13, 0)),
    ("after_publish",       True,  False, (13, 2, 2, 16, 0)),
    ("after_publish",       True,  True,  (13, 2, 2, 13, 1)),
    ("after_report_commit", True,  False, (13, 1, 2, 16, 0)),
    ("after_report_commit", True,  True,  (13, 1, 2, 13, 1)),
    ("inside_report",       True,  True,  (13, 1, 2, 13, 1)),
]
for i, (stop, outbox, inbox, expected) in enumerate(cases, 1):
    result = run(stop, outbox, inbox)
    print(i, result)
    assert result == expected, (i, result, expected)

# Cùng mã nhưng khác nội dung phải bị từ chối.
with tempfile.TemporaryDirectory() as folder:
    _, _, report = initialize(Path(folder))
    apply(report, ("E8", 3), True)
    try:
        apply(report, ("E8", 4), True)
    except ValueError as error:
        assert str(error) == "Cùng mã nhưng khác nội dung"
    else:
        raise AssertionError("Không phát hiện xung đột")
    with transaction(report) as db:
        assert db.execute("SELECT seats FROM summary").fetchone() == (13,)
        db.execute("DELETE FROM inbox")  # Giả sử hết thời hạn giữ mã
    apply(report, ("E8", 3), True)
    with transaction(report) as db:
        assert db.execute("SELECT seats FROM summary").fetchone() == (16,)
```

[SQLite mô tả `BEGIN IMMEDIATE`](https://www.sqlite.org/lang_transaction.html) là cách bắt đầu giao dịch ghi ngay lập tức. Vì thế, trong `apply`, thao tác tra mã rồi ghi mã diễn ra khi giao dịch đã có quyền ghi. Đổi sang hai câu lệnh độc lập ở chế độ tự động xác nhận sẽ làm mất tính chất này. Với nhiều bên ghi, SQLite có thể trả lỗi `SQLITE_BUSY`. Bài tập chỉ có một tiến trình xử lý tuần tự, chưa kiểm tra tranh chấp khóa.

### Đọc kết quả theo từng cặp đối chứng

<details>
<summary>Đối chiếu sau khi đã tự giải thích từng ca</summary>

| Ca | Chỉ thay điều gì? | Quan sát |
|---|---|---|
| 1 | Không gây lỗi | Hai bên cùng thấy 13, dù chưa có cơ chế khôi phục |
| 2 | Ngắt trước khi xác nhận giao dịch nguồn | Cả hai vẫn là 10. Không có E8 để gửi |
| 3 và 4 | Giữ nguyên lỗi sau khi nguồn đã ghi, chỉ bật outbox | Không có outbox, báo cáo dừng ở 10. Có outbox, tiến trình chuyển tiếp tìm được E8 và báo cáo lên 13 |
| 5 và 6 | Giữ nguyên lỗi sau khi kênh đã ghi, chỉ bật inbox | Cả hai có hai bản ghi trên kênh. Báo cáo lần lượt là 16 và 13 |
| 7 và 8 | Giữ nguyên lỗi sau khi báo cáo đã ghi, chỉ bật inbox | Cả hai chỉ có một bản ghi trên kênh nhưng bên nhận được gọi hai lần. Báo cáo lần lượt là 16 và 13 |
| 9 | Ngắt sau khi ghi inbox, trước khi cập nhật báo cáo | Lần đầu bị hủy toàn bộ. Lần sau áp dụng thành công, có một dòng inbox và 13 chỗ |

Ca 5 và ca 7 cùng hiển thị 16 nhưng có nguyên nhân khác nhau. Chỉ nhìn số lần hàm `apply` được gọi sẽ không phân biệt được chúng. Hãy đối chiếu cả vị trí trên kênh lẫn mã của từng sự kiện.

</details>

### Hai tình huống mà tăng số lần thử không giải quyết được

Đoạn cuối gửi lại E8 với số lượng 4 thay vì 3. Nếu chỉ bỏ qua mọi mã đã thấy, bên nhận sẽ che giấu lỗi từ nguồn. Ở đây hàm nêu lỗi để bên gọi có thể cách ly bản ghi và giữ bằng chứng. Bài chưa cài hàng đợi xử lý lỗi.

Sau đó đoạn mã xóa sổ đã xử lý trên **dữ liệu tạm** rồi phát lại E8 cũ. Kết quả 16 là lỗi cố tình tái hiện. Nếu đội vận hành có thể phát lại sự kiện trong 30 ngày nhưng hệ thống chỉ giữ mã 7 ngày, bản sao đến sau 8 ngày có thể làm sai báo cáo. Hãy tính cả thời gian nằm trong hàng đợi lỗi và các lần khôi phục từ bản sao lưu khi chọn thời hạn giữ mã. Nếu không thể đặt giới hạn phát lại, cân nhắc dựng lại báo cáo trong kho trống từ lịch sử đầy đủ rồi đối chiếu trước khi chuyển sang dùng.

**Giới hạn thực nghiệm.** Dữ liệu SQLite được ghi thật. Việc dừng, xác nhận và giao lại đều do chương trình mô phỏng. Ở ca 3, ta giả định không có quy trình khác quét dữ liệu nguồn để tái tạo sự kiện. Thí nghiệm không mô phỏng mất điện, tiến trình bị hệ điều hành chấm dứt, mạng phân vùng hay cơ chế bầu lại máy chủ của một broker cụ thể.

## 3. Khi nào thứ tự sự kiện làm thay đổi kết quả?

Đổi tình huống. Ở phiên bản 7, nhóm có 10 chỗ. Phiên bản 8 thêm 3 chỗ, thành 13. Phiên bản 9 bớt 2 chỗ, còn 11. Bên nhận lại thấy 9, 9, 8. Tình huống này có thể được dựng bằng cách trộn một đợt phát lại với dữ liệu đang đến. Không cần giả định Kafka tự đảo thứ tự trong cùng một phân vùng.

Hai hợp đồng có thể mang ý nghĩa khác nhau. **Ảnh chụp trạng thái** (*snapshot*) cho biết tổng tại một phiên bản. **Mức thay đổi** (*delta*) chỉ cho biết cần cộng hoặc trừ bao nhiêu. Trong mô phỏng, hai giá trị cùng nằm trong một dòng để tiện so sánh, nhưng mỗi cách xử lý chỉ dùng một trong hai.

- `snapshot` nhận tổng mới nhất và bỏ qua phiên bản cũ.
- `skip_gap` thấy số phiên bản cao hơn thì cộng mức thay đổi, kể cả khi còn thiếu phiên bản ở giữa.
- `unique` chỉ cộng một lần cho từng mã sự kiện. Trong ví dụ này, mỗi phiên bản ứng với đúng một mã.
- `buffer` giữ các thay đổi đến sớm và chỉ cộng khi đã đủ thứ tự liên tiếp.

Dự đoán cặp **(phiên bản, tổng số chỗ)** sau từng lượt. Lưu thành `ordering.py` và chạy `python3 ordering.py`.

```python
# Phiên bản 8 thêm 3 chỗ, phiên bản 9 bớt 2 chỗ.
# Mỗi bộ gồm (phiên bản, mức thay đổi, tổng sau thay đổi).
stream = [(9, -2, 11), (9, -2, 11), (8, 3, 13)]

def replay(mode):
    version, total, history = 7, 10, []
    waiting, seen = {}, set()
    for rev, delta, snapshot in stream:
        if mode == "snapshot":
            if rev > version:
                total, version = snapshot, rev
        elif mode == "skip_gap":
            if rev > version:
                total, version = total + delta, rev
        elif mode == "unique":
            if rev not in seen:
                seen.add(rev)
                total += delta
                version = max(version, rev)
        elif mode == "buffer":
            if rev > version:
                if rev in waiting and waiting[rev] != delta:
                    raise ValueError("Xung đột phiên bản đang chờ")
                waiting[rev] = delta
            while version + 1 in waiting:
                version += 1
                total += waiting.pop(version)
        history.append((version, total))
    return history, sorted(waiting)

assert replay("snapshot") == ([(9, 11), (9, 11), (9, 11)], [])
assert replay("skip_gap") == ([(9, 8), (9, 8), (9, 8)], [])
assert replay("buffer") == ([(7, 10), (7, 10), (9, 11)], [])
assert replay("unique") == ([(9, 8), (9, 8), (9, 11)], [])
for mode in ("snapshot", "skip_gap", "unique", "buffer"):
    print(mode, replay(mode))

stream = [(9, -2, 11)]
assert replay("buffer") == ([(7, 10)], [9])
```

<details>
<summary>Tại sao số phiên bản có thể đúng nhưng tổng lại sai?</summary>

`snapshot` đưa tổng về 11 ngay từ lần đầu. Cách này phù hợp khi một bản ghi mới chứa đầy đủ trạng thái cần hiển thị và bên nhận chỉ cần trạng thái mới nhất. Nó không đủ để tái tạo lịch sử của từng lần thay đổi.

`skip_gap` lấy 10 trừ 2 thành 8 rồi tự đánh dấu đã theo kịp phiên bản 9. Khi phiên bản 8 tới, nó bỏ luôn mức tăng 3. Chỉ theo dõi phiên bản mới nhất có thể khiến bảng giám sát báo đã đồng bộ trong khi dữ liệu vẫn sai.

`unique` cộng mỗi thay đổi đúng một lần nên cuối cùng cũng có 11. Phép cộng và trừ ở đây có thể đổi thứ tự khi chỉ quan tâm tổng cuối và nhận đủ sự kiện. Trong hai lượt đầu, nó báo 8. Phiên bản 9 ở đây chỉ là số lớn nhất đã thấy. Nếu mỗi lần cập nhật đều phải kiểm tra hạn mức, tính phí theo bậc hay phát thông báo khi chạm ngưỡng, thứ tự trung gian có thể làm thay đổi tác động.

`buffer` giữ tổng 10 trong hai lượt đầu. Khi nhận phiên bản 8, nó cộng 3 rồi trừ 2 và kết thúc ở 11. Nếu thiếu hẳn phiên bản 8, nó sẽ chờ. Cần đặt giới hạn thời gian, số sự kiện chờ và cách yêu cầu gửi bù hoặc lấy một ảnh chụp tin cậy.

</details>

Bài giả định mỗi phiên bản tương ứng đúng một thay đổi số chỗ. Nếu phiên bản 8 chỉ đổi tên nhóm và dịch vụ báo cáo không nhận sự kiện đổi tên, đợi đủ tất cả phiên bản của nhóm sẽ khiến báo cáo bị kẹt. Có thể dùng số thứ tự riêng cho luồng cấp chỗ, gửi cả thông báo khi số chỗ không đổi hoặc đồng bộ bằng tổng đã xác nhận. Bộ đệm trong ví dụ nằm trong RAM và chỉ kiểm tra xung đột ở các phiên bản đang chờ. Trước khi xác nhận với kênh truyền rằng đã tiếp nhận sự kiện, hệ thống thật cần lưu cả tiến độ lẫn dữ liệu chờ ở nơi có thể khôi phục sau sự cố.

### Vì sao kiểm tra trạng thái cuối có thể bỏ sót lỗi?

Thử bên nhận có hai thao tác, ghi dấu đã xem và cộng ba chỗ. Ở lần đầu, dừng ngay sau khi ghi dấu. Lần thứ hai, dừng sau khi giao dịch hoàn tất nhưng trước khi báo cho hàng đợi. Trong cả hai ca, đóng kết nối, mở lại rồi đọc **cả hai bảng** trước khi giao lại.

| Lúc dừng | Dấu E8 trong inbox | Tổng ở kho báo cáo | Sau khi giao lại đúng một lần |
|---|---:|---:|---:|
| Giữa giao dịch bị hủy | 0 | 10 | 13 |
| Sau khi xác nhận giao dịch, trước khi báo cho hàng đợi | 1 | 13 | 13 |
| Đã lưu riêng dấu E8 rồi dừng trước khi cộng | 1 | 10 | 10 nếu bên nhận bỏ qua E8 |

Trong hai ca đầu, tổng cuối đều đúng. Chỉ kiểm tra số 13 sẽ không phân biệt được công việc đã hoàn thành trước hay sau lần giao lại. [Amazon SQS Standard](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) là một ví dụ thực tế về việc thông điệp có thể được giao nhiều lần. Mô phỏng SQLite giúp kiểm tra cách xử lý phía ứng dụng.

**Áp dụng sang bài tiếp.** Với chuỗi thu hồi, cập nhật cũ, thu hồi lặp lại, trạng thái cuối có thể đúng ở cả phiên bản có lỗi. Đặt phép kiểm ngay sau từng sự kiện và xác định cửa sổ thời gian mà người dùng có thể đọc nhầm.

## 4. Bài nộp · Từ báo cáo chỗ ngồi sang chỉ mục tìm kiếm

Agent hỗ trợ tìm quy định. Dịch vụ tài liệu gửi phiên bản 8 cập nhật nội dung, sau đó phiên bản 9 thu hồi tài liệu. Bộ lập chỉ mục nhận 9 trước rồi mới nhận 8. Một người dùng vẫn còn câu trả lời đã lưu trong bộ nhớ đệm.

1. Mô tả lỗi nếu phiên bản 9 chỉ xóa tài liệu và quên luôn số phiên bản.
2. Viết test cho chuỗi 9, 8, 9 trên hai tổ chức có cùng mã tài liệu. Một tổ chức thu hồi, tổ chức kia vẫn dùng bình thường.
3. Chỉ ra bằng chứng cần kiểm trước khi agent trả đoạn văn đã lưu. Nếu chưa xác nhận được quyền đọc, hệ thống phải hành xử thế nào?

<details>
<summary>Tiêu chí tự kiểm</summary>

Giữ dấu thu hồi kèm phiên bản theo từng tổ chức và mã tài liệu, kể cả khi đã loại nội dung khỏi chỉ mục. Phiên bản 8 đến muộn không được khôi phục dữ liệu đã thu hồi ở phiên bản 9. Tổ chức còn lại phải tìm được tài liệu của mình. Đối chiếu quyền hiện hành và trạng thái thu hồi từ nguồn có thẩm quyền trước khi dùng kết quả đã lưu. Nếu chưa xác minh được thì tạm ngừng trả nội dung đó. Thêm test cho trường hợp dấu thu hồi hết hạn trước khi dữ liệu cũ được phát lại.

</details>

**Hoàn thành khi** bạn có thể đưa ra hai ca cùng sai một con số nhưng do hai nguyên nhân khác nhau, một ca phiên bản đúng mà dữ liệu sai và một test làm lộ lỗi hồi sinh tài liệu đã thu hồi. Ghi lại bằng [mẫu báo cáo thí nghiệm](../projects/experiment.md).

<a id="bao-gia"></a>

## Báo giá B2B · Cùng một sự kiện được giao hai lần

Một consumer nhận sự kiện E17. Sau khi cập nhật bảng báo cáo, nó chết trước khi báo đã nhận cho broker. Lần sau E17 quay lại và tổng doanh số dự kiến tăng gấp đôi.

**Bạn sẽ xử lý thế nào?** Thiết kế bảng inbox và một thử nghiệm dừng chương trình. Điều gì thay đổi nếu hiệu ứng là gửi email qua dịch vụ ngoài?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Trong một giao dịch, ghi khóa duy nhất theo consumer và ID sự kiện rồi chỉ cập nhật báo cáo nếu vừa chèn thành công. Commit trước khi xác nhận với broker. Dừng giữa hai bước và phát lại phải cho cùng số liệu. Gửi email nằm ngoài giao dịch này. Cần khóa chống trùng ở nhà cung cấp hoặc quy trình đối soát khi kết quả chưa biết. Đừng đánh dấu đã gửi chỉ vì đã ghi inbox.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống I1 →](serving.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Bên nhận đã cộng 3 chỗ vào 10 chỗ ban đầu rồi dừng trước khi xác nhận. Sự kiện được gửi lại. Hệ thống đúng cần giữ bao nhiêu chỗ?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**13 chỗ.** Đối chiếu ID sự kiện đã lưu cùng tác động trong một giao dịch. Lần nhận sau không được cộng thêm 3.

</details>

**Bài tự làm** · Gây lỗi giữa lúc bên nhận lưu kết quả và lúc xác nhận đã nhận.

[Đối chiếu bài W2 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-w2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic W2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic W2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done W2`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [A8 · Kiểm chứng kết quả](../agents/08-evals.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

I1 chuyển từ độ tin cậy sang tài nguyên phục vụ. Khi nhiều phiên cùng chạy, cần bao nhiêu bộ nhớ cho từng phiên?

**[Bài tiếp theo · I1 · KV cache và PagedAttention →](serving.md)**

[← W1](workflows.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **36/40**
