# A7 · Thiết kế harness cho coding agent

**27/40** · [← A6](06-orchestration.md) · [Mục lục](../practice/map.md#chang-4) · [A8 →](08-evals.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Agent nộp bản sửa với toàn bộ test xanh](#bao-gia)

**Cần biết** · Git, kiểm thử đơn vị (unit test), JSON. **Đầu ra** · Giao việc cho lập trình viên hoặc agent, kiểm tra bản sửa và bàn giao đủ thông tin để người khác tiếp tục trong phiên mới. Đọc song song [năm ca kỹ thuật](coding-cases.md).

## 1. Từ ticket mơ hồ đến điều kiện có thể bác bỏ

Yêu cầu ban đầu chỉ có một câu “Hãy chuyển webhook sang phiên bản 2”. Nếu chỉ xem phần mã thay đổi, bạn khó biết hành vi nào cần giữ nguyên. Hãy bổ sung các điều kiện dưới đây trước khi giao việc. Sau lần thử đầu, viết lại bảng cho một dự án khác.

| Hạng mục | Hợp đồng |
|---|---|
| Phạm vi | Chuyển cấu hình của `orders` và `notify`. Giữ nguyên `billing` và các bài test |
| Hành vi cần giữ | Thời gian chờ và tổng số lần gửi tối đa của mỗi dịch vụ không đổi |
| Thông tin có thể đọc | Hướng dẫn schema, cấu hình hai dịch vụ trong bộ giả lập |
| Thay đổi được phép | Tạo bản nháp cấu hình mới trong bộ nhớ, không đẩy mã lên kho hoặc triển khai |
| Ngân sách | Tối đa 9 đề nghị, tính cả đọc và kết thúc |
| Điều kiện hoàn thành | Kiểm tra độc lập cả hai cấu hình và nhận lệnh kết thúc. Sau đó chỉ chuyển bản nháp cho người duyệt |
| Khi không thể biểu diễn chính xác | Giữ lại lỗi, nêu rõ quyết định còn thiếu, không tự chọn làm tròn |

Người giao việc xác định tiêu chí nghiệm thu. Agent có thể bổ sung kiểm thử nhưng không được tự sửa chuẩn chấm trong cùng lần chạy. Để thực thi quy tắc này, hãy tách nơi chạy bộ chấm khỏi môi trường làm việc của agent và giới hạn quyền ghi của agent.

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

Trong kịch bản viết sẵn, đến lượt thứ ba, agent đề nghị đổi `orders` thành 1.250 ms và 3 lần thử lại. Cả hai giá trị đều đúng kiểu và nằm trong giới hạn cho phép. Vấn đề nằm ở cách đếm. Dịch vụ cũ cho gửi tối đa 3 lần, tính cả lần đầu. Cấu hình mới cho gửi 1 lần đầu và thử lại 3 lần, tức là 4 lần.

Bộ kiểm tra báo `changed_attempt_count`. Lượt tiếp theo đã được lập trình sẵn để sửa thành 2 lần thử lại. Khi thử riêng qua giao diện dòng lệnh (CLI), một trợ lý AI đọc cả hai cấu hình trước khi đề nghị hai bản sửa đúng. Hai trình tự khác nhau vẫn có thể cho cùng một bản nháp. Hãy chấm **hành vi và quyền thực thi**. Chỉ yêu cầu thứ tự gọi công cụ cụ thể khi nghiệp vụ thực sự phụ thuộc vào thứ tự đó.

Thử coi bài toán như một phép biến đổi dữ liệu thuần túy. Dùng đối chứng sau để nhận ra khi nào nên bỏ model.

```python
from decimal import Decimal
import re

def migrate(seconds, total):
    if type(total) is not int or not 1 <= total <= 11:
        return None
    if type(seconds) is not str or len(seconds) > 64:
        return None
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", seconds):
        return None
    numerator, denominator = Decimal(seconds).as_integer_ratio()
    ms, remainder = divmod(numerator * 1000, denominator)
    if remainder or not 0 < ms <= 60000:
        return None
    return {"timeout_ms": ms, "retries": total - 1}

assert migrate("1.25", 3) == {"timeout_ms": 1250, "retries": 2}
assert migrate("0.08", 1) == {"timeout_ms": 80, "retries": 0}
assert migrate("0.0005", 1) is None
assert migrate("1", True) is None
assert migrate("1." + "0" * 28 + "1", 1) is None
assert migrate("1e5", 1) is None
assert migrate("60", 11) == {"timeout_ms": 60000, "retries": 10}
```

Vì sao dùng phép chia lấy dư? Với độ chính xác mặc định, phép nhân `Decimal("1." + "0" * 28 + "1") * 1000` có thể làm tròn thành đúng 1.000 trước khi ta kiểm tra phần lẻ. [Decimal.as_integer_ratio()](https://docs.python.org/3/library/decimal.html#decimal.Decimal.as_integer_ratio) chuyển số thành phân số chính xác. Phép chia số nguyên còn dư nghĩa là không thể giữ nguyên timeout. Hàm trên chỉ nhận chuỗi thập phân thông thường dài tối đa 64 ký tự, không nhận dạng số mũ. Đây là giới hạn của ví dụ. Bộ kiểm tra trong lab chỉ dùng các giá trị mẫu ngắn. Nếu đã biết đầy đủ quy tắc chuyển đổi, viết một hàm chuyên dụng sẽ dễ kiểm thử hơn. Agent hữu ích khi cần tìm các tệp liên quan, đối chiếu nhiều phiên bản tài liệu và giải thích ngoại lệ cho người quyết định.

## 4. Bài kiểm tra hai phiên · 60–90 phút

1. **Phiên đầu** chạy kiểm thử gốc, tạo một bản ghi cho tình huống 0,5 ms. Không đổi dữ liệu mặc định. Đưa vào hồ sơ mục tiêu, commit gốc, phép đo đã chạy, lỗi còn mở và hành động cấm.
2. **Phiên sau** bắt đầu từ bản sao sạch, sau đó áp dụng phần thay đổi đã bàn giao. Chỉ đọc hồ sơ và mã được phép. Dự đoán trường hợp không thể chuyển đổi chính xác. Tự tái hiện lỗi, đề nghị cách xử lý và chạy kiểm thử. Ghi lại mất bao nhiêu phút để tiếp tục công việc.
3. **Người đánh giá** thêm một ca tổng số lần gửi bằng 1, một ca chỉ sai đơn vị và một ca nằm ngoài phạm vi. So báo cáo của người làm với kết quả độc lập. Trước khi nhận patch, xác minh chỉ các đường dẫn được phép thay đổi.

<details>
<summary>Biên bản mẫu cho một phiên chưa hoàn thành</summary>

Mục tiêu là bảo toàn số lần gửi. Hai cấu hình mẫu đạt trên bản nháp, xem test tương đương. Mở lại từ commit đã ghi trong phiếu thử. Ngoại lệ 0,5 ms chưa thể chuyển nguyên vẹn sang mili giây nguyên. Chưa kiểm tra SDK thật, backoff hoặc bộ nhận webhook. Cần chủ dịch vụ quyết định từ chối cấu hình hay thay đổi định dạng. Không merge.

</details>

**Qua bài khi** người thứ hai tái hiện được cả tình huống đạt và tình huống phải dừng mà không đọc hội thoại. Tự chỉ ra điểm kiểm tra nào do chương trình bắt buộc và điểm nào vẫn phụ thuộc người review.

**Bài đổi bối cảnh** · [Dùng kiểm thử tương đương hành vi khi chuyển hệ thống](../practice/december.md).

<a id="bao-gia"></a>

## Báo giá B2B · Agent nộp bản sửa với toàn bộ test xanh

Yêu cầu mới là xử lý đơn vị chiếc cho mã Z4. Agent chọn đúng chính sách nhưng luôn gán tổng tiền 354 đồng cho Z4 khi có giá. Ca Z4 hợp lệ duy nhất trong bộ chấm ban đầu tình cờ có đúng tổng tiền này. Ca hai bậc trùng nhau vẫn trả về kết quả từ chối như trước.

**Bạn sẽ xử lý thế nào?** Viết hai ca phản chứng trước khi gửi lại nhiệm vụ. Chỉ ra tệp agent được sửa, bằng chứng bắt buộc và việc cần người khác chấm độc lập.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Giữ chính sách 101 đồng, giảm 50%, đổi số lượng từ 7 sang 9 thì phải được 455 đồng. Đổi mã thành Y2 và tạo chính sách tương đương thì 7 chiếc vẫn phải ra 354 đồng. Chỉ cho sửa `starter.py`. Người đánh giá chạy test trên dữ liệu mới và xem diff. Nếu agent sửa cả chuẩn chấm, tín hiệu xanh không còn độc lập. Thử quy trình bàn giao trong xưởng harness.

</details>

[Giao việc cho coding agent](../projects/quotes/harness.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A8 →](08-evals.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Bản vá vẫn qua kiểm tra kiểu nhưng đổi “5 lần thử tổng cộng” thành “thử lại 5 lần”. Test nào bắt được lỗi?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Giả lập dịch vụ luôn lỗi tạm thời và đếm số lần gọi.** Kỳ vọng 5 lần gồm lần đầu. Bản vá sai có thể gọi tới 6 lần.

</details>

**Bài tự làm** · Viết kiểm tra cho bản vá đúng kiểu nhưng đổi hành vi.

[Đối chiếu bài A7 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a7)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A7 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A7`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A7`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Kiểm thử ranh giới giữa client và máy chủ](../deep/mcp/README.md)

[Chuyên đề Agent và harness](README.md)

</details>

---

A8 đưa ca hồi quy này vào quyết định có nên phát hành phiên bản mới.

**[Bài tiếp theo · A8 · Đánh giá và phát hành agent →](08-evals.md)**

[← A6](06-orchestration.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **27/40**
