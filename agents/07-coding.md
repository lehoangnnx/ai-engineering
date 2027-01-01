# A7 · Thiết kế harness cho coding agent

[← Điều phối](06-orchestration.md) · [Chuyên đề](README.md) · [Đánh giá →](08-evals.md)

**Cần biết** · Git, unit test, JSON. **Đầu ra** · Giao một thay đổi cho người khác hoặc agent, tiếp nhận bản nháp đã kiểm chứng, bàn giao đủ để phiên mới làm tiếp. Đọc song song [năm ca kỹ thuật](coding-cases.md).

## 1. Từ ticket mơ hồ đến điều kiện có thể bác bỏ

Ticket ban đầu là “giúp migrate webhook sang v2”. Không thể chỉ nhìn diff để suy ra mọi hành vi cần giữ. Dưới đây là bản giao việc dùng trong bài. Hãy thay nó bằng dữ liệu của một dự án khác sau lần thử đầu tiên.

| Hạng mục | Hợp đồng |
|---|---|
| Phạm vi | Chuyển cấu hình của `orders` và `notify`. Giữ nguyên `billing` và các bài test |
| Bất biến | Thời gian chờ và tổng số lần gửi tối đa của mỗi dịch vụ không đổi |
| Thông tin có thể đọc | Hướng dẫn schema, cấu hình hai dịch vụ trong bộ giả lập |
| Thay đổi được phép | Tạo nháp cấu hình mới trong bộ nhớ, không đẩy mã hay deploy |
| Ngân sách | Tối đa 9 đề nghị, tính cả đọc và kết thúc |
| Định nghĩa hoàn thành | Cả hai cấu hình được kiểm tra độc lập và có lệnh kết thúc. Chỉ đưa ra review |
| Khi không thể biểu diễn chính xác | Giữ lại lỗi, nêu rõ quyết định còn thiếu, không tự chọn làm tròn |

Điểm quan trọng là người giao việc sở hữu điều kiện nghiệm thu. Agent có thể bổ sung test nhưng không được tự sửa chuẩn chấm trong cùng lần chạy. Để bảo vệ thật, phải tách quyền và nơi chạy test, không chỉ ghi quy ước.

## 2. Mẫu mục lục cho repo dạy agent làm việc

Trong bản fork, tạo hướng dẫn ngắn cho một thư mục thực hành. Mỗi dòng dẫn đến nguồn có thể kiểm tra được. Ví dụ dưới dùng đường dẫn từ gốc repo.

```text
Mục tiêu lần này là thêm một tình huống timeout cho bài migration.
Phạm vi ghi chỉ gồm labs/migration-gate/test_gate.py trên bản sao.
Đọc labs/migration-gate/README.md để hiểu hành vi và giới hạn.
Đọc labs/migration-gate/gate.py để tìm valid, verify và run.
Chạy python3 -m unittest discover -s labs/migration-gate trước và sau.
Nếu cần đổi quy tắc nghiệp vụ hoặc sửa file ngoài phạm vi, dừng và ghi lý do.
Bàn giao test mới, đầu ra, điều chưa kiểm và đường dẫn tới diff.
```

Đây là nội dung mẫu để thử. Một hướng dẫn trong repo không thể tự tạo sandbox. Với mã sinh tùy ý, dùng môi trường tạm cô lập, hạn chế quyền ghi và mạng, giới hạn CPU, RAM cùng thời gian, không chuyển credential cá nhân vào đó. Cách ly nội dung không tin cậy khỏi hệ thống có quyền phát hành. Worktree chỉ tách thay đổi trên cây mã. Tham khảo [giới hạn của prompt khi có dữ liệu ngoài](https://openai.com/index/prompt-injections/) và [môi trường ở Stripe](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents).

## 3. Quan sát tác động của verifier

```sh
python3 labs/migration-gate/demo.py
python3 labs/migration-gate/demo.py --trial
python3 -m unittest discover -s labs/migration-gate -v
```

Trong bản viết tay, lượt thứ ba sửa `orders` thành 1.250 ms, 3 retries. Schema chấp nhận cả hai kiểu và miền giá trị. Nhưng dịch vụ cũ cho 3 lần gửi tính luôn lượt đầu. Bộ kiểm tra tạo lỗi `changed_attempt_count`. Lượt tiếp theo trong kịch bản sửa còn 2 retries. Danh sách viết tay không tự suy luận từ lỗi. Trong một lần thử CLI khác đã lưu, trợ lý AI đọc cả hai dịch vụ trước rồi đề nghị hai bản đúng. Cả hai đường đi đều có thể dẫn tới cùng nháp. Vì vậy chấm **hành vi và quyền**, tránh ép mọi agent gọi tool theo một thứ tự duy nhất khi thứ tự đó không có ý nghĩa.

Thử coi bài toán như một phép biến đổi dữ liệu thuần túy. Dùng đối chứng sau để nhận ra khi nào nên bỏ model.

```python
from decimal import Decimal

def migrate(seconds, total):
    ms = Decimal(seconds) * 1000
    if type(total) is not int or not 1 <= total <= 11:
        return None
    if not ms.is_finite() or not 0 < ms <= 60000 or ms != ms.to_integral_value():
        return None
    return {"timeout_ms": int(ms), "retries": total - 1}

assert migrate("1.25", 3) == {"timeout_ms": 1250, "retries": 2}
assert migrate("0.08", 1) == {"timeout_ms": 80, "retries": 0}
assert migrate("0.0005", 1) is None
assert migrate("1", True) is None
```

Hàm nhận chuỗi thập phân hợp lệ ở độ chính xác thông thường của bài. Nếu đọc file tùy ý, cần kiểm tra biểu diễn, chặn giá trị sai định dạng và giới hạn độ dài đầu vào. Với bài có quy tắc đầy đủ, migrator bằng code dễ kiểm tra hơn agent. Agent hữu ích hơn khi cần tìm tệp liên quan, đọc nhiều phiên bản tài liệu, giải thích ngoại lệ rồi chuyển người quyết định.

## 4. Bài kiểm tra hai phiên · 60–90 phút

1. **Phiên đầu** chạy kiểm thử gốc, tạo một bản ghi cho tình huống 0,5 ms. Không đổi dữ liệu mặc định. Đưa vào hồ sơ mục tiêu, commit gốc, phép đo đã chạy, lỗi còn mở và hành động cấm.
2. **Phiên sau** bắt đầu từ bản sao sạch cùng thay đổi trong diff. Chỉ đọc hồ sơ và mã được phép. Dự đoán tình huống không thể biểu diễn. Tự tái hiện, đề nghị hướng xử lý và chạy kiểm thử. Đo phút để trở lại công việc.
3. **Người đánh giá** thêm một ca tổng số lần gửi bằng 1, một ca chỉ sai đơn vị và một ca nằm ngoài phạm vi. So báo cáo của người làm với kết quả độc lập. Trước khi nhận patch, xác minh chỉ các đường dẫn được phép thay đổi.

<details>
<summary>Biên bản mẫu cho một phiên chưa hoàn thành</summary>

Mục tiêu là bảo toàn số lần gửi. Hai cấu hình mẫu đạt trên bản nháp, xem test tương đương. Mở lại từ commit đã ghi trong phiếu thử. Ngoại lệ 0,5 ms chưa thể chuyển nguyên vẹn sang mili giây nguyên. Chưa kiểm tra SDK thật, backoff hoặc bộ nhận webhook. Cần chủ dịch vụ quyết định từ chối cấu hình hay thay đổi định dạng. Không merge.

</details>

**Qua bài khi** người thứ hai tái hiện được cả tình huống đạt và tình huống phải dừng mà không đọc hội thoại. Tự chỉ ra điểm kiểm tra nào do chương trình bắt buộc và điểm nào vẫn phụ thuộc người review.

**Bài đổi bối cảnh** · [Dùng kiểm thử tương đương hành vi khi chuyển hệ thống](../practice/december.md).

**Kiểm tra sau bài** · Viết kiểm tra cho bản vá đúng kiểu nhưng đổi hành vi. [Tự ôn A7](../practice/README.md) với lệnh `python3 practice/study.py --topic A7 --quiz` từ gốc repo.
