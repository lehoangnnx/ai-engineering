# 18 · Thiết kế hệ thống AI phục vụ nhiều tổ chức

**18/40** · [← 17](17-inference.md) · [Mục lục](../practice/map.md#chang-3) · [19 →](19-multimodal.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Một khách tải 10.000 tệp, ai phải đợi?](#bao-gia)

**Mục tiêu.** Thiết kế luồng xử lý có thể phục hồi khi thông điệp lặp, tách dữ liệu giữa các tổ chức và dự toán công suất.

Một nền tảng hỗ trợ khách hàng cần phân loại yêu cầu (ticket), tra cứu chính sách và đề xuất hoàn tiền. Cả ba chức năng dùng chung hệ thống xác thực, dữ liệu và mô hình. Tuy nhiên, thời gian chờ chấp nhận được và hậu quả khi xử lý sai rất khác nhau. Hãy kết hợp ba bài thực hành thành một phương án mà bạn có thể bảo vệ trong buổi phỏng vấn thiết kế hệ thống.

## 1. Bắt đầu bằng những điều phải luôn đúng

**Tenant** là một tổ chức sử dụng nền tảng. Thiết kế phải đảm bảo nhân viên chỉ truy cập dữ liệu trong phạm vi được cấp, tài liệu trích dẫn còn hiệu lực và mỗi yêu cầu hoàn tiền hợp lệ chỉ tạo một bút toán. Mô hình có thể đề xuất nhưng không thể tự cấp quyền.

Giả sử người dùng cần nhận mã ticket ngay sau khi hệ thống lưu bền vững. Việc phân loại có thể chờ. Câu hỏi tra cứu cần phản hồi nhanh hoặc báo chưa đủ bằng chứng. Với thao tác ghi quan trọng, người dùng chấp nhận chờ để biết chắc kết quả. Đây là căn cứ tách đường xử lý đồng bộ và bất đồng bộ.

```mermaid
flowchart TD
    A["Ứng dụng"] --> B["API và kiểm tra quyền"]
    B --> C["Tra cứu theo quyền và ngày"]
    C --> D["Cổng gọi mô hình"]
    B --> E["Cơ sở dữ liệu và outbox"]
    E --> F["Bộ chuyển sự kiện"]
    F --> G["Hàng đợi"]
    G --> H["Worker phân loại"]
    H --> D
    H --> E
    B --> I["Phê duyệt và thực thi"]
    I --> E
    I --> J["Cổng giao dịch giả lập"]
```

Mỗi ô trong sơ đồ mô tả một nhiệm vụ. Một nhóm nhỏ có thể bắt đầu với một ứng dụng chia thành các mô-đun, một tiến trình xử lý nền (worker) và một cơ sở dữ liệu quan hệ. Chỉ tách thành dịch vụ riêng khi cần mở rộng độc lập, phân tách quyền hoặc hạn chế phạm vi ảnh hưởng của sự cố.

## 2. Lưu ticket và phát sự kiện

Nếu lưu ticket thành công nhưng gửi thông điệp thất bại, ticket sẽ không được phân loại. Nếu gửi trước khi cơ sở dữ liệu xác nhận giao dịch (commit), worker có thể nhận mã ticket khi chưa đọc được bản ghi tương ứng. **Transactional outbox** xử lý khoảng trống giữa hai lần ghi.

1. Trong cùng giao dịch cơ sở dữ liệu, ghi ticket và một bản ghi outbox có ID sự kiện duy nhất, loại, phiên bản và tham chiếu đến ticket.
2. Sau commit, API trả mã ticket. Một tiến trình khác đọc outbox, phát thông điệp và đánh dấu đã gửi sau khi hàng đợi xác nhận.
3. Worker đọc lại trạng thái hiện tại theo tenant, tính nhãn, ghi kết quả và ID sự kiện đã xử lý trong cùng giao dịch. Sau đó xác nhận thông điệp.

Nếu tiến trình dừng sau khi gửi nhưng trước khi đánh dấu, thông điệp có thể xuất hiện lần nữa. Cần ràng buộc duy nhất trên cặp tenant và ID sự kiện. Dùng phiên bản ticket để tránh ghi kết quả cũ đè lên bản chỉnh sửa mới. Việc gọi mô hình có thể lặp và tốn tiền dù dữ liệu cuối không bị ghi trùng.

## 3. Trường hợp khó hơn khi ghi ra ngoài

Trong [lab phê duyệt](../labs/approval-agent/README.md), tình huống A09 mô phỏng cổng đã ghi sổ nhưng mất phản hồi. Khi hết thời gian chờ, bên gọi vẫn chưa biết thao tác đã thành công hay chưa. Lúc này cần khóa idempotency ổn định gắn với một ý định đã được xác thực.

Ví dụ dưới đây là mô phỏng tuần tự trong bộ nhớ của **phía nhận**. Mọi kiểm tra quyền và chuẩn hóa đã được giả định hoàn thành.

```python
class MockLedger:
    def __init__(self):
        self.rows = {}

    def record(self, tenant, key, order, amount, reason, lose_reply=False):
        identity = (tenant, key)
        payload = (order, amount, reason)
        if identity in self.rows:
            original, receipt = self.rows[identity]
            if payload != original:
                raise ValueError("Cùng khóa nhưng nội dung khác")
            return receipt
        receipt = len(self.rows) + 1
        self.rows[identity] = (payload, receipt)
        if lose_reply:
            raise TimeoutError("Chưa nhận được phản hồi")
        return receipt


ledger = MockLedger()
request = ("sen", "req-1", "D1", 80000, "duplicate")
try:
    ledger.record(*request, lose_reply=True)
except TimeoutError:
    assert ledger.record(*request) == 1
assert len(ledger.rows) == 1
try:
    ledger.record("sen", "req-1", "D1", 90000, "duplicate")
except ValueError:
    pass
else:
    raise AssertionError("Phải từ chối nội dung thay đổi")
assert ledger.record("may", "req-1", "D2", 80000, "duplicate") == 2
print(len(ledger.rows))
```

Trong hệ thống thật, lưu khóa và kết quả bền vững, cập nhật nguyên tử với tác động ở phía nhận và giữ đủ lâu cho cửa sổ retry. Khi cổng ngoài không hỗ trợ chống trùng, chuyển sang đối soát hoặc kiểm tra trạng thái theo mã tham chiếu. Một khóa trong cơ sở dữ liệu phía gọi không tự đảm bảo tính duy nhất ở hệ thống khác.

## 4. Cô lập tenant qua mọi tầng

Lấy tenant từ ngữ cảnh đã xác thực. Giới hạn truy vấn bằng quyền hiện hành, dùng chính sách theo hàng ở cơ sở dữ liệu như lớp bổ sung. Kiểm tra với đúng vai trò ứng dụng vì chủ sở hữu bảng và vai trò đặc quyền có thể bỏ qua chính sách. Khi dùng connection pool, tránh để ngữ cảnh của phiên trước tồn tại sang phiên sau.

Trong [lab chính sách](../labs/policy-rag-vi/README.md), cần lọc trước khi xếp hạng. Cache còn phải phân biệt phạm vi quyền, ngày tra cứu và phiên bản tài liệu. Khi thay đổi quyền, vô hiệu hóa kết quả cũ. Worker chạy muộn phải xác nhận lại quyền trước hành động nhạy cảm. Áp hạn mức theo tổ chức để một đợt nhập dữ liệu lớn không chiếm hết công suất.

**Hàng đợi đầy vào lúc nào?** Trước khi nhận việc mới, có thể giới hạn số việc chưa hoàn tất của mỗi tổ chức. Kiểm tra và giữ chỗ trong cùng giao dịch để hai yêu cầu đồng thời không cùng lấy chỗ cuối. Sau khi đã lưu ticket và outbox, nếu hàng đợi từ chối nhận, giữ sự kiện để phát lại. Theo dõi cả tuổi của bản ghi outbox chưa phát lẫn thời gian chờ trong hàng đợi.

Luân phiên lấy một việc từ mỗi tổ chức đang chờ là một cách thử với các việc có chi phí gần nhau. Nếu một bên gửi toàn tệp dài, so thêm số token và thời gian chờ mỗi bên. [Amazon SQS fair queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-fair-queues.html) ưu tiên nhóm ít chiếm công suất khi có tranh chấp. Cơ chế này không áp hạn mức cứng cho từng tổ chức.

## 5. Tính số worker

Giả sử mỗi công việc mất trung bình 2 giây. Mỗi worker chỉ xử lý một việc tại một thời điểm. Nếu cứ mỗi giây lại có 12 việc mới, trung bình sẽ có 12 × 2 = 24 worker bận. Để duy trì mức sử dụng 75%, ta cần 24 / 0,75 = 32 worker. Nếu kết quả không nguyên thì làm tròn lên.

Nếu trong 60 giây có 25 việc mới mỗi giây, 32 worker vẫn chỉ xử lý được khoảng 16 việc mỗi giây. Hàng đợi tăng thêm (25 − 16) × 60 = 540 việc. Khi lưu lượng trở về 12 việc mỗi giây, hệ thống xử lý thêm được 4 việc tồn mỗi giây. Cần khoảng 540 / 4 = 135 giây để giải quyết phần tồn.

Ước tính này chưa xét việc thử lại hoặc hạn mức của nhà cung cấp. Hãy đo thời gian chờ của công việc cũ nhất, số việc tồn và tỷ lệ lỗi. Giới hạn số lần thử lại, thêm khoảng trễ ngẫu nhiên và chuyển những việc liên tục gặp lỗi sang hàng đợi riêng để điều tra.

## Bài tập

Nhà cung cấp chỉ cho 10 lần gọi mỗi giây. Mỗi job cần một lần gọi. Tăng lên 64 worker có giải quyết được lưu lượng đều 12 job/giây không?

<details>
<summary>Xem lời giải</summary>

Công suất hữu dụng vẫn không vượt 10 job/giây. Hàng đợi tăng ít nhất 120 job/phút nếu không giảm tải. Cân nhắc phân loại cục bộ các trường hợp đủ rõ đã qua đánh giá, xin tăng hạn mức hoặc giới hạn đầu vào. Theo dõi tác động đến chất lượng và thời gian chờ từng tenant.

</details>

**Đạt khi** bạn mô tả được hậu quả của sự cố ở từng điểm commit, phân biệt chống ghi trùng nội bộ và bên ngoài, ước lượng công suất và nêu điều kiện cần để tách dịch vụ.

## Đọc tiếp

- [AWS – Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html)
- [AWS Builders’ Library – Idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [PostgreSQL – Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Azure Architecture Center – Queue-Based Load Leveling](https://learn.microsoft.com/en-us/azure/architecture/patterns/queue-based-load-leveling)

<a id="bao-gia"></a>

## Báo giá B2B · Một khách tải 10.000 tệp, ai phải đợi?

Một worker xử lý đều 5 yêu cầu mỗi giây. Ngay sau khi A nhập 10.000 tệp, B gửi một email cần phản hồi trong 30 giây. Hàng đợi FIFO chung xử lý trọn lô A trước.

**Bạn sẽ xử lý thế nào?** Ước lượng thời gian B phải chờ. Thiết kế chính sách chia tải và phép thử chứng minh đơn lẻ vẫn được phục vụ khi có lô lớn.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

B chờ khoảng 2.000 giây. Tách luồng tương tác khỏi nhập lô, dành ít nhất một lượt mỗi giây cho tương tác khi có yêu cầu. Giới hạn số việc đang chạy theo tổ chức và cho luồng lô mượn phần dư. Phát lại tải xen kẽ, đo tuổi việc cũ nhất mỗi luồng cùng p95 theo khách. Nếu một tệp đơn lẻ giữ worker quá lâu, cần giới hạn thời gian hoặc tách worker.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 19 →](19-multimodal.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một khách gửi 1.000 việc trước khi khách khác gửi một việc. Hàng đợi FIFO chung có bảo đảm khách thứ hai được phục vụ sớm không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** Có thể tách hàng đợi theo khách và luân phiên cấp lượt, kết hợp giới hạn tải để kiểm soát thời gian chờ.

</details>

**Bài tự làm** · Vẽ luồng khi hàng đợi đầy và chính sách công bằng giữa các tổ chức.

[Đối chiếu bài 18 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-18)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 18 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 18`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 18`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [Chọn kiến trúc điều phối](../agents/06-orchestration.md)

**Đào sâu** · [Đối soát sau khi nhận sự kiện sai thứ tự](../deep/workflows-lab.md)

</details>

---

Bài 19 thêm hai loại đầu vào có thể làm thay đổi cả chi phí và cách chấm kết quả.

**[Bài tiếp theo · 19 · Ảnh và giọng nói →](19-multimodal.md)**

[← 17](17-inference.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **18/40**
