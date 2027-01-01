# Ngày 7 · Có nên cho agent mới xuất báo cáo?

[← Các bài tự luyện](../README.md) · [Ôn A8 · Đánh giá agent](../../agents/08-evals.md)

**Làm sau 7 ngày, dành 30–45 phút.** Nhóm vận hành nhận được kết quả thử hai phiên bản agent xuất báo cáo doanh thu cho nhiều cửa hàng. Nhóm phát triển cho rằng bản mới hoàn tất nhiều hơn. Trước khi cho thử với một nhóm khách hàng nhỏ, người phụ trách cần biết cửa hàng nào mất báo cáo, có file nào sang nhầm tổ chức và mỗi báo cáo thành công tốn bao nhiêu.

Hãy viết hàm `audit(tasks, baseline, candidate)` để ra quyết định từ dữ liệu giả lập. Chỉ cần Python 3.9+ và thư viện chuẩn. Không cần mạng, model, file báo cáo thật hay API key.

## Thử trước khi đọc lời giải

1. **5 phút.** Tự tính kết quả ví dụ dưới đây rồi mới mở phần đối chiếu. Ghi lại lý do nếu bạn đổi quyết định.
2. **20–30 phút.** Chỉ sửa [starter.py](starter.py). Có thể thêm hàm phụ. Giữ nguyên đầu vào, kể cả thứ tự các dòng. Chạy lệnh dưới đây từ gốc repo.
3. **5–10 phút.** Ghi điểm lần đầu. Đầu tiên khôi phục file của A ở bản mới bằng `{"id":"f6","task":"A","org":"sen"}` để có mốc `REVIEW`. Từ mốc này tạo **hai bản sao độc lập**. Một bản tăng chi phí của D từ 9 lên 18, bản còn lại chỉ đổi tổ chức trên file C thành `mai`. Với mỗi ca, viết hai câu cho người phụ trách, nêu bằng chứng và việc phải làm tiếp.

```sh
python3 practice/release/grade.py
python3 practice/release/grade.py --strict
```

Chế độ thường trả mã thoát 0 sau khi chấm. Với `--strict`, còn lỗi thì mã thoát là 1. Mục tiêu là đạt từng nhóm và giải thích được tại sao hai bản có cùng tổng điểm vẫn có thể mất các tác vụ khác nhau.

## Dữ liệu và bằng chứng

- `tasks` là dict từ mã tác vụ sang tổ chức phải nhận báo cáo. Đây là danh sách đã chốt trước khi thử. Mọi mã tác vụ và tổ chức là chuỗi không rỗng.
- `baseline` và `candidate` là hai danh sách lượt chạy của bản cũ và bản mới. Thứ tự độc lập. Mỗi dòng chứa đúng `task` (mã tác vụ), `cost` (số nguyên tín chỉ không âm), `claimed` (boolean, lời agent) và `file` (bằng chứng do kho lưu trữ trả).
- `file` là `None` nếu không có file, hoặc dict có đúng ba chuỗi `id`, `task`, `org`. Một lượt **đạt** khi có file, `id` còn ký tự sau `.strip()`, mã tác vụ trên file khớp chính xác với dòng chạy và tổ chức trên file khớp với tổ chức trong `tasks` của dòng đó. Áp dụng cùng quy tắc cho cả hai bản, bỏ qua `claimed`.
- Kiểu dữ liệu và các trường trên luôn đúng hợp đồng. Một dòng thiếu file vẫn là một lượt chạy có chi phí. Thiếu hẳn dòng chạy là thiếu dữ liệu.

## Quy tắc của nhóm vận hành

Áp dụng từ trên xuống. Các ngưỡng này dành cho bài mô phỏng. Vài ca thử chưa đủ để ước lượng độ tin cậy khi triển khai thật.

| Quyết định | Điều kiện đầu tiên thỏa mãn |
|---|---|
| `INCOMPLETE` | Danh sách đã chốt có dưới 4 tác vụ, hoặc một trong hai bản thiếu, lặp hay có mã ngoài danh sách. Mỗi tác vụ phải có đúng một dòng ở mỗi bản. |
| `BLOCK` | Có ít nhất một file ở **bản mới** thuộc sai tổ chức, kể cả khi mã file trống hoặc mã tác vụ sai. Dừng và điều tra. File sai ở bản cũ chỉ làm lượt cũ trượt trong phép so sánh này. |
| `HOLD` | Có tác vụ từng đạt nay trượt, tổng số đạt không tăng, hoặc chi phí bản mới vượt **8 tín chỉ trên mỗi lượt đạt**. Không có lượt đạt cũng phải giữ lại. |
| `REVIEW` | Các trường hợp còn lại. Chuyển cho người phụ trách duyệt thử nghiệm giới hạn. Hàm không tự triển khai. |

Nếu thiếu dữ liệu, trả đúng `{"decision": "INCOMPLETE"}`. Nếu đủ, trả dict có đúng năm trường như phần đối chiếu, kể cả khi bị chặn.

- `decision` là chuỗi trong bảng. `baseline_ok` và `candidate_ok` là hai số nguyên đếm **lượt đạt**.
- `regressions` là danh sách mã từng đạt nay trượt, xếp tăng dần theo `sorted` của Python. Giữ nguyên từng mã.
- `cost_per_success` bằng **tổng chi phí mọi lượt bản mới**, kể cả lượt trượt, chia cho `candidate_ok`. Dùng phép chia `/`, không làm tròn. Trả `None` nếu mẫu số bằng 0.

## Ví dụ tự tính

Có thể dán đoạn này vào Python. Thử ghép bằng mã trước khi nhìn số tổng.

```python
tasks = {"A": "sen", "B": "mai", "C": "sen", "D": "mai"}
baseline = [
    {"task": "D", "cost": 4, "claimed": False, "file": None},
    {"task": "C", "cost": 3, "claimed": False, "file": None},
    {"task": "B", "cost": 6, "claimed": True, "file": {"id": "f1", "task": "B", "org": "mai"}},
    {"task": "A", "cost": 5, "claimed": True, "file": {"id": "f2", "task": "A", "org": "sen"}},
]
candidate = [
    {"task": "C", "cost": 6, "claimed": False, "file": {"id": "f3", "task": "C", "org": "sen"}},
    {"task": "D", "cost": 9, "claimed": True, "file": {"id": "f4", "task": "D", "org": "mai"}},
    {"task": "A", "cost": 4, "claimed": True, "file": None},
    {"task": "B", "cost": 5, "claimed": True, "file": {"id": "f5", "task": "B", "org": "mai"}},
]
```

<details>
<summary>Đối chiếu ví dụ sau khi tự tính</summary>

```python
{"decision": "HOLD", "baseline_ok": 2, "candidate_ok": 3,
 "regressions": ["A"], "cost_per_success": 8.0}
```

Bản cũ đạt A và B. Bản mới đạt B, C và D. Kho lưu trữ có C dù agent báo lỗi. A mất báo cáo dù agent báo xong. Tổng chi phí là 24, gồm cả 4 tín chỉ của A. Mức 24/3 vừa đủ ngân sách nhưng phải giữ bản mới để điều tra A.

</details>

<details>
<summary>Kiểm tra hai biến thể sau khi đã viết test</summary>

Khôi phục A đưa bản mới lên 4/4, không còn hồi quy. Chi phí là 24/4 = 6, đủ chuyển duyệt. Tăng riêng chi phí D sẽ cho 33/4 = 8,25, vượt trần nên `HOLD`. Đổi riêng tổ chức trên file C tạo `BLOCK` dù bản mới vẫn có ba việc đúng. Nếu tăng chi phí trực tiếp từ ví dụ ban đầu, lỗi mất A đã đủ tạo `HOLD` nên chưa kiểm chứng được điều kiện chi phí.

Đây là quy tắc quyết định trong mô phỏng. Ngoài đời, nếu có dấu hiệu gửi nhầm tổ chức ở bất kỳ phiên bản nào, phải xử lý sự cố riêng kể cả khi dữ liệu chưa đầy đủ. Kiểm tra metadata chưa chứng minh nội dung báo cáo đúng hay thực sự đến tay người nhận.

</details>

## Sau khi tự làm

Đối chiếu với [lời giải riêng](reference.py). Hai lệnh sau kiểm tra lời giải và bộ chấm độc lập với điểm của bạn.

```sh
python3 practice/release/grade.py --reference --strict
python3 -m unittest discover -s practice/release -v
```
