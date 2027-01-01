# M2 · Thực hành bộ nhớ khi các bản cập nhật đến sai thứ tự

**30/40** · [← M1](memory.md) · [Mục lục](../practice/map.md#chang-5) · [P1 →](protocols.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Dữ liệu đã xóa lại xuất hiện](#bao-gia)

**75 phút** · Bạn sẽ tái hiện một lỗi, sửa nó và tìm một giới hạn của chính bản sửa. Mỗi đoạn Python chạy độc lập. Lưu đoạn muốn thử vào tệp riêng rồi chạy với Python 3.9 trở lên. Không cần mô hình, dịch vụ đám mây hoặc cơ sở dữ liệu ngoài.

## 1. Một lần xóa không thành công như mong đợi

Một tiến trình nền lập chỉ mục tùy chọn ngôn ngữ. Ba thay đổi lần lượt là lưu tiếng Việt, đổi sang tiếng Anh rồi xóa. Mạng giao bản sửa tiếng Anh chậm hơn lệnh xóa. Dự đoán giá trị sau khi nhận lần lượt các phiên bản 1, 3 và 2.

```python
events = [(1, "vi"), (3, None), (2, "en")]
naive = {}
for revision, value in events:
    if value is None:
        naive.pop("language", None)
    else:
        naive["language"] = value
assert naive == {"language": "en"}
print(naive)
```

Xóa hẳn dòng đã làm mất cả thông tin rằng phiên bản 3 từng tồn tại. Sau đó bản sửa thứ 2 trông giống lần tạo mới. Chỉ chọn bản ghi có thời điểm nhận gần nhất cũng sai.

## 2. Thêm dấu xóa và thử mọi thứ tự

Ta dùng một **dấu xóa** (*tombstone*), tức giữ số phiên bản đã xóa và bỏ giá trị cũ. Quy tắc của bài áp dụng cho bản cập nhật mang **đầy đủ giá trị**, được một nguồn cấp số phiên bản tăng dần cho từng khóa. Mỗi bản có hiệu lực ngay khi nguồn ghi nhận. Nếu các sự kiện là “cộng thêm” hoặc có hiệu lực trong tương lai, cần thiết kế khác.

Đầu vào là các sự kiện đã được dịch vụ tin cậy xác nhận. Bộ nhớ không được tự lấy câu trả lời của mô hình làm sự kiện. Nếu sự kiện đến có cùng số phiên bản với bản **đang lưu** nhưng nội dung khác, hàm báo lỗi. Nó chỉ giữ phiên bản mới nhất. Khi đang giữ phiên bản 3, một bản 2 mâu thuẫn với bản 2 từng nhận sẽ bị loại vì cũ, không được phát hiện là xung đột. Trong hệ thống thật, cần cách ly khóa xung đột và đối soát với nguồn.

```python
from itertools import permutations

def apply(store, key, rev, value, expiry):
    previous = store.get(key)
    incoming = (rev, value, expiry)
    if previous is not None:
        if rev < previous[0]:
            return "stale"
        if rev == previous[0]:
            if incoming != previous:
                raise ValueError("conflict")
            return "duplicate"
    store[key] = incoming
    return "applied"

def choose(store, key, now, allowed, one_off=None):
    org, user, kind = key
    if (org, user, kind) not in allowed:
        return "DENY"
    if one_off is not None:
        return one_off
    row = store.get(key)
    if row is None or row[1] is None or now >= row[2]:
        return "ASK"
    return row[1]

key = ("sen", "u17", "sales_report")
other = ("may", "u17", "sales_report")
permission = {key}
events = [(1, "vi", 15), (2, "en", 80), (3, None, 90)]
for order in permutations(events):
    memory = {}
    for event in order:
        apply(memory, key, *event)
    assert memory[key] == (3, None, 90)
    assert choose(memory, key, 10, permission) == "ASK"

assert apply(memory, key, 3, None, 90) == "duplicate"
assert apply(memory, key, 1, "vi", 15) == "stale"
try:
    apply(memory, key, 3, "vi", 90)
except ValueError as error:
    assert str(error) == "conflict"
else:
    raise AssertionError("conflicting revision accepted")

# Dùng lại dữ liệu hợp lệ từ nguồn sau khi đối soát.
memory = {key: (3, None, 90)}
apply(memory, key, 4, "en", 120)
apply(memory, other, 1, "vi", 120)
assert choose(memory, key, 100, permission, one_off="vi") == "vi"
assert choose(memory, key, 100, permission) == "en"
assert choose(memory, key, 120, permission) == "ASK"
assert choose(memory, other, 100, permission) == "DENY"
assert choose(memory, key, 100, set(), one_off="vi") == "DENY"
print("All six delivery orders agree")
```

**Đọc từng quyết định** · Ở đây mỗi khóa chỉ lưu một trường ngôn ngữ. `allowed` là kết quả kiểm tra quyền hiện hành giả lập. `one_off` là lựa chọn đã xác nhận cho chính yêu cầu đang xử lý. Hàm ưu tiên quyền rồi mới xét ngoại lệ. Lần đọc tiếp theo không mang ngoại lệ vẫn nhận `en`. Tại mốc 120, trả `ASK` vì không có mặc định còn hạn.

## 3. Tự tìm lỗi mà sáu hoán vị chưa bao phủ

Dành 15 phút cho từng câu. Thử thay đúng một điều kiện để kết quả đổi. Không mở đáp án trước khi đã ghi dự đoán.

### A · Dọn kho sau 90 phút

Trong bộ dữ liệu thử mới, đặt thời hạn của bản 2 bằng 180 ngay từ đầu. Ghi bản 2 rồi ghi dấu xóa phiên bản 3. Ở phút 90, cho trình dọn dữ liệu bỏ cả dấu xóa. Phát lại nguyên bản 2, không đổi nội dung hay thời hạn. Bộ nhớ có biết nó từng nhận phiên bản 3 không? Gọi `choose` tại phút 100 để kiểm tra.

<details>
<summary>Đáp án A</summary>

Trong đoạn thứ hai, sau khi định nghĩa hàm, dùng kho trống, ghi `(2, "en", 180)`, rồi `(3, None, 90)`. Xóa hẳn dòng khỏi kho ở phút 90 và phát lại **đúng** sự kiện 2 ban đầu. Kết quả ở phút 100 trở thành `en`. Nếu dấu xóa còn đó, kết quả là `ASK`.

Tách thời hạn dùng giá trị khỏi thời gian cần nhớ phiên bản. Chỉ dọn dấu xóa khi có bằng chứng nguồn sẽ không phát bản cũ nữa, hoặc khi có thể hỏi lại phiên bản hiện hành từ nguồn. Không giữ nội dung cũ để chống phát lại. Nếu phải xóa cả định danh thì cần thiết kế việc vô hiệu hóa và xây lại chỉ mục theo chính sách dữ liệu cụ thể.

</details>

### B · Hai tiến trình cùng ghi

Hai tiến trình đều đọc phiên bản 4. Tiến trình thứ nhất định ghi 5, tiến trình thứ hai định ghi 6. Tiến trình thứ hai ghi xong trước. Việc kiểm tra bằng `if` trong Python có đủ khi kho được chia sẻ không?

<details>
<summary>Đáp án B</summary>

Không. Hai tiến trình đều đã qua bước đọc trước khi ghi. Nếu chỉ ghi đè, bản 5 có thể thay thế bản 6. Đưa điều kiện so phiên bản vào thao tác ghi nguyên tử trong kho hoặc dùng giao dịch phù hợp. Khi không ghi được, đọc lại để phân biệt bản cũ với trùng phiên bản khác nội dung. Bài [giao dịch và sự kiện](workflows.md) đi sâu hơn vào ranh giới này.

</details>

### C · Ngoại lệ bị truyền sang việc khác

Chương trình phía gọi vô tình dùng lại `one_off` từ báo cáo hôm qua. Hãy sửa hợp đồng để ngoại lệ gồm bốn trường `(request_id, scope_key, expires_at, value)`. Lần lượt đổi một trong ba trường đầu, giữ nguyên những trường còn lại rồi kiểm tra rằng chương trình không dùng nhầm ngoại lệ.

<details>
<summary>Đáp án C</summary>

Truyền mã yêu cầu hiện tại từ dịch vụ. So khóa, mã yêu cầu và khoảng hiệu lực trước khi dùng giá trị ngoại lệ. Nếu không khớp, tuyệt đối không dùng giá trị cũ. Tùy hợp đồng có thể yêu cầu xác nhận lại hoặc trở về mặc định còn hiệu lực. Việc ghi nhớ ngôn ngữ không cấp quyền gửi báo cáo. Cần kiểm tra lại quyền tại bước giao.

</details>

### D · Cùng đọc phiên bản 4 nhưng ghi khác thứ tự

Trước khi xem mã, ghi lại kết quả nếu hai bên chỉ so với số 4 đã đọc trong bộ nhớ. Bên có bản 6 ghi trước. Bên có bản 5 ghi sau. Cả hai đều cho rằng dữ liệu của mình mới hơn 4.

Thử dùng [UPSERT của SQLite](https://sqlite.org/lang_upsert.html) trên bảng `prefs(k TEXT PRIMARY KEY, rev INTEGER NOT NULL, val TEXT)`. Dùng khóa cố định trong ví dụ, thay ba dấu hỏi bằng tham số của trình điều khiển cơ sở dữ liệu.

```sql
INSERT INTO prefs(k, rev, val) VALUES (?, ?, ?)
ON CONFLICT(k) DO UPDATE SET rev = excluded.rev, val = excluded.val
WHERE excluded.rev > prefs.rev;
```

`excluded.rev` là phiên bản muốn ghi. `prefs.rev` là phiên bản trong bảng ở thời điểm kho xử lý câu lệnh. Khi không cập nhật dòng nào, đọc lại để phân biệt dữ liệu cũ, bản sao đúng và hai nội dung khác nhau cùng phiên bản. Không tự đặt phiên bản theo đồng hồ của từng máy.

**Tự kiểm.** Đặt `val` thành `NULL` tại phiên bản 6, đóng kết nối rồi thử ghi lại 5. Sau đó chỉ thay một điều kiện, xóa hẳn dòng 6 trước khi phát lại. Hãy chỉ ra lần nào câu `INSERT` không gặp xung đột. Nếu chính sách yêu cầu xóa cả khóa định danh, cần một cách chặn phát lại khác, chẳng hạn kiểm tra trạng thái hiện hành với nguồn trước khi tái tạo.

Bài đối chiếu mở hai kết nối và ấn định thứ tự ghi để tái hiện một lịch cụ thể. [SQLite tuần tự hóa các lần ghi](https://sqlite.org/isolation.html). Kết quả này chưa đo tranh chấp khóa hoặc độ trễ trên hệ phân tán.

## 4. Từ bài mô phỏng tới một dự án có thể kiểm chứng

Tạo bộ dữ liệu giả gồm cập nhật đến trễ, trùng lặp, đổi tổ chức, đổi ý trong cùng lượt, xóa và rút quyền. Giữ riêng các câu có cách diễn đạt mới. So ba cách lưu trên cùng dữ liệu, gồm ghi đè theo thứ tự đến, giữ phiên bản nhưng bỏ dấu xóa, và giữ phiên bản cùng dấu xóa. Đếm số lần dùng dữ liệu đã xóa, số lần hỏi lại không cần thiết và số lần trả kết quả đúng. Với lỗi vượt quyền, giữ nguyên ca lỗi và dừng thử nghiệm có tác động thật.

**Bài nộp** · Một bảng có đầu vào, dữ liệu được phép đọc, kết quả mong đợi, kết quả thực tế và test tái hiện. Ghi rõ phần nào đã kiểm tra bằng chương trình, phần nào còn là giả định về dịch vụ. Sáu hoán vị kiểm tra thứ tự nhận của ba sự kiện tuần tự trong một tiến trình. Chúng chưa kiểm tra tính nguyên tử khi ghi đồng thời hoặc việc xóa ở các bản sao khác.

<a id="bao-gia"></a>

## Báo giá B2B · Dữ liệu đã xóa lại xuất hiện

Hệ thống nhận lần lượt bản cập nhật 8, sự kiện xóa 10 rồi bản cập nhật 9 đến muộn. Sau lần đồng bộ kế tiếp, agent tìm thấy ghi chú khách đã yêu cầu xóa.

**Bạn sẽ xử lý thế nào?** Viết test đổi thứ tự ba sự kiện. Thiết kế cách ngăn dữ liệu xuất hiện lại trong chỉ mục tìm kiếm sau khi xóa bản chính.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Giữ dấu xóa tối thiểu ở phiên bản 10 theo khóa đối tượng, từ chối sự kiện cũ hơn hoặc trùng. Bản 9 không được tái tạo vector. Chặn đọc ngay tại lớp phục vụ và theo dõi xác nhận xóa từ các bản sao, cache, index. Chỉ dọn dấu xóa khi có cơ sở rằng luồng cũ không thể phát lại. Nếu nguồn không có số thứ tự đáng tin, phải đối soát lại với nguồn gốc.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống P1 →](protocols.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Bản số 7 xóa dữ liệu. Xóa luôn dấu xóa rồi mới nhận lại bản số 5. Nếu chỉ so với bản hiện có, điều gì có thể xảy ra?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Dữ liệu cũ có thể xuất hiện lại.** Cần giữ mốc phiên bản hoặc chứng minh rằng các bản cũ không thể đến muộn nữa trước khi dọn dấu xóa.

</details>

**Bài tự làm** · Tái hiện lỗi dữ liệu quay lại sau khi dọn dấu xóa quá sớm.

[Đối chiếu bài M2 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-m2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic M2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic M2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done M2`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Liên hệ với thứ tự sự kiện](workflows-lab.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

P1 chuyển sang một tình huống khác cũng dễ nhầm khi dữ liệu đến sai thứ tự. Đó là ghép phản hồi với lời gọi công cụ.

**[Bài tiếp theo · P1 · MCP và JSON-RPC →](protocols.md)**

[← M1](memory.md) · [Mục lục](../practice/map.md#chang-5) · [Thuật ngữ](../reference/glossary.md) · **30/40**
