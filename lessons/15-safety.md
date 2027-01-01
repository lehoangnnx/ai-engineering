# 15 · Thiết kế AI có trách nhiệm và giới hạn quyền hành động

**15/40** · [← 14](14-observability.md) · [Mục lục](../practice/map.md#chang-3) · [16 →](16-finetuning.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Ai còn quyền khi bấm gửi?](#bao-gia)

**Mục tiêu.** Giới hạn quyền của mô hình, kiểm tra tác động của sai sót và viết kiểm thử cho các thao tác cần người phê duyệt.

Khách hàng báo bị trừ tiền hai lần. Trợ lý đọc thông tin đơn hàng, đề xuất số tiền cần hoàn và tạo bản nháp để nhân viên xem. Nếu mô hình đọc sai số tiền, bước nào sẽ ngăn giao dịch sai? Hãy thiết kế sao cho **một dự đoán sai có thể được sửa trước khi phát sinh tác động**.

Bài học dùng dữ liệu giả lập và chỉ minh họa kiểm tra nội bộ. Không có tài khoản, thông tin thanh toán hoặc giao dịch thật.

## 1. Lập mô hình mối đe dọa

Trước khi viết prompt, vẽ đường đi của dữ liệu. Đánh dấu những nơi dữ liệu chuyển từ bên này sang bên khác, chẳng hạn từ trình duyệt vào máy chủ hoặc từ kho tài liệu vào ngữ cảnh của mô hình. Ở mỗi ranh giới, hãy chỉ ra dữ liệu nào đáng tin và thành phần nào chịu trách nhiệm kiểm tra.

```mermaid
flowchart TD
    A["Nội dung khách gửi"] --> B["Mô hình đề xuất"]
    C["Tài liệu được phép đọc"] --> B
    B --> D{"Schema và chính sách hợp lệ?"}
    D -->|Không| E["Từ chối hoặc hỏi lại"]
    D -->|Có| F["Người duyệt xem bản nháp"]
    F --> G{"Đúng quyền và còn hiệu lực?"}
    G -->|Không| E
    G -->|Có| H["Chờ yêu cầu thực thi riêng"]
```

Xác định tài sản, sự cố có thể xảy ra, cơ chế ngăn ngừa và cách kiểm tra cơ chế đó. Bạn có thể dùng dữ liệu giả lập để viết một ca kiểm thử cho mỗi hàng dưới đây.

| Tài sản | Sự cố | Kiểm soát và phép thử |
| --- | --- | --- |
| Dữ liệu tổ chức | Tài liệu của tổ chức này xuất hiện trong câu trả lời cho tổ chức khác | Máy chủ lọc theo quyền trước khi truy xuất. Kiểm tra cả ngữ cảnh lẫn nguồn trích dẫn |
| Số tiền được duyệt | Bản nháp thay đổi sau khi duyệt | Đối chiếu bản chuẩn hóa. Thay số tiền phải buộc duyệt lại |
| Lịch sử xử lý | Một thao tác được ghi hai lần | Khóa idempotency và ràng buộc duy nhất. Phát lại một yêu cầu thử nghiệm |
| Riêng tư | Nội dung khách xuất hiện trong trace | Chỉ ghi trường cho phép. Kiểm tra nội dung đã xuất sang hệ thống log |

**Prompt injection** là rủi ro khi văn bản đưa vào khiến mô hình làm theo chỉ dẫn ngoài ý định của ứng dụng. Văn bản có thể đến từ người dùng, tài liệu truy xuất hoặc kết quả của công cụ. Đánh dấu nguồn và phân tách dữ liệu khỏi chỉ dẫn giúp mô hình hiểu nhiệm vụ. Quyết định cấp quyền luôn nằm ở thành phần có thể kiểm chứng độc lập.

## 2. Giới hạn quyền ở từng bước

- Dịch vụ xác thực cung cấp danh tính và tổ chức. Mô hình không được đặt `tenant_id`, vai trò hay trạng thái phê duyệt.
- Công cụ tra cứu chỉ có quyền đọc trường cần thiết trong phạm vi hiện tại. Trả cùng thông báo công khai cho đơn không tồn tại và đơn ngoài phạm vi.
- Công cụ lập nháp kiểm tra kiểu, miền giá trị, đơn vị và trường dư. Dùng số nguyên cho VND. Dữ liệu mơ hồ phải được hỏi lại.
- Người duyệt thấy đơn gốc, lý do, số tiền, tác động và thời hạn. Mỗi lần duyệt chỉ có hiệu lực với đúng bản nháp đã xem. Người duyệt có thể hủy trước khi hệ thống thực thi.
- Dịch vụ thực thi kiểm tra lại quyền, trạng thái đơn và hạn duyệt ngay tại thời điểm ghi. Hạn chế số lần gọi, chi phí, thời gian và phạm vi công cụ.

Một phương thức hẹp như lấy trạng thái đơn trong phạm vi phiên làm việc dễ kiểm soát hơn phương thức cho mô hình gửi lệnh tùy ý. Quyền được cấp cho dịch vụ phải phản ánh giới hạn này cả ở tầng lưu trữ.

## 3. Thử một điều kiện phê duyệt

Ví dụ dưới đây chỉ kiểm tra bản nháp đã chuẩn hóa có khớp bản được duyệt trong kho đáng tin hay không. Tình huống mô phỏng quy tắc 300 giây trong [lab phê duyệt](../labs/approval-agent/README.md). Dữ liệu duyệt và thời gian phải do máy chủ cung cấp. Bản ghi duyệt giả định đã qua kiểm tra cấu trúc.

```python
def matches_approval(tenant, draft, approved, now):
    required = {"order", "amount_vnd", "reason"}
    if type(draft) is not dict or set(draft) != required:
        return False
    amount = draft["amount_vnd"]
    if type(amount) is not int or amount <= 0:
        return False
    if type(draft["order"]) is not str or not draft["order"].strip():
        return False
    if draft["reason"] != "duplicate":
        return False
    return (
        approved["tenant"] == tenant
        and approved["start"] <= now < approved["start"] + 300
        and approved["draft"] == draft
    )


draft = {"order": "D1", "amount_vnd": 80000, "reason": "duplicate"}
record = {"tenant": "sen", "draft": draft.copy(), "start": 100}
assert matches_approval("sen", draft, record, 399)
assert not matches_approval("sen", draft, record, 400)
assert not matches_approval("may", draft, record, 101)
assert not matches_approval("sen", dict(draft, amount_vnd=90000), record, 101)
assert not matches_approval("sen", dict(draft, note="x"), record, 101)
assert not matches_approval("sen", dict(draft, amount_vnd=True), record, 101)
print("6 tình huống đúng như dự kiến")
```

Trong Python, `bool` là lớp con của `int`. Kiểm tra kiểu chính xác tránh chấp nhận `True` như số 1. Hàm trên chưa kiểm tra vai trò, người thao tác ban đầu, số dư, thu hồi phê duyệt hoặc cạnh tranh giữa hai worker. Kết quả `True` của hàm chỉ xác nhận một điều kiện cần.

## 4. Riêng tư và tác động đến con người

Lập danh mục dữ liệu cho cả đầu vào, cache, embedding, log, bản sao lưu và bộ đánh giá. Ghi mục đích sử dụng, người được đọc, nơi xử lý, thời hạn lưu và cách xóa theo chính sách áp dụng. Để chẩn đoán độ trễ, số token thường hữu ích hơn nội dung gốc. Dùng dữ liệu giả lập cho repo công khai và rà soát cả ảnh chụp, notebook lẫn tệp kết quả.

Chất lượng trung bình có thể che khuất trải nghiệm của một nhóm. Giả sử tất cả yêu cầu trong mẫu đều cần nhân viên xử lý. Hệ thống nhận ra 95/100 yêu cầu viết có dấu và 15/20 yêu cầu viết không dấu. Recall gộp là 110/120, khoảng 91,7%. Nhóm không dấu đạt 75%, thấp hơn 20 điểm phần trăm. Mẫu chỉ có 20 trường hợp nên cần kiểm tra thêm bằng các cặp cùng ý nghĩa. Cung cấp cách yêu cầu nhân viên hỗ trợ cho mọi người ngay trong lúc điều tra.

**Kiểm tra cache khi quyền thay đổi.** Cho cùng người dùng thuộc cả Sen và Mây. Hai nơi đều có tài liệu mã D nhưng nội dung khác nhau. Lưu câu trả lời cho một câu hỏi ở Sen vào cache, chuyển sang Mây và hỏi lại. Sau đó quay về Sen, thu hồi quyền đọc D nhưng cố tình giữ bản lưu. Kiểm tra cả văn bản lẫn nguồn ở hai lượt sau. [OWASP khuyến nghị kiểm tra quyền trên từng yêu cầu](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html). Thêm tenant vào khóa cache chỉ xử lý được ca chuyển tổ chức.

## 5. Khi xảy ra sự cố

Dừng đường xử lý có rủi ro, giữ khả năng chuyển sang nhân viên. Lưu bằng chứng tối thiểu theo quyền đã cấp, khoanh vùng phiên bản và phạm vi tác động. Thông báo đầu mối chịu trách nhiệm theo quy trình nội bộ. Chỉ mở lại sau khi xác minh bản sửa bằng dữ liệu mô phỏng và có người chịu trách nhiệm theo dõi.

## Bài tập

Cả ba kết quả đầu tiên đều thuộc đúng tổ chức, nhưng một trích dẫn lại dẫn tới tài liệu của tổ chức khác. Bạn cần kiểm tra những bước nào? Ẩn trích dẫn trên giao diện đã đủ chưa?

<details>
<summary>Xem lời giải</summary>

Kiểm tra khóa dùng để lưu đệm câu trả lời, bước ghép ngữ cảnh, nguồn thông tin mô tả tài liệu và cách xác minh trích dẫn. Xác nhận ID trích dẫn thuộc tập đã cấp quyền ở truy vấn hiện tại và còn hiệu lực. Khi kiểm tra thất bại, chặn cả câu trả lời vì phần văn bản có thể chứa thông tin từ nguồn sai. Dùng hai tổ chức giả lập có cùng câu hỏi để kiểm thử hồi quy.

</details>

**Đạt khi** bạn chỉ ra thành phần chịu trách nhiệm cho mỗi quyết định cấp quyền, viết được kiểm thử cho các trường hợp sát giới hạn quyền và giải thích được khi nào phải chuyển cho con người.

## Đọc tiếp

- [NIST – AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [OWASP – Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [OWASP – Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)
- [OWASP – Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

<a id="bao-gia"></a>

## Báo giá B2B · Ai còn quyền khi bấm gửi?

Một nhân viên được xem bảng giá lúc 9 giờ. Đến 10 giờ họ chuyển nhóm. Lúc 10 giờ 05, tab cũ gửi lại yêu cầu đã được duyệt. Trong email còn có dòng “đã được giám đốc đồng ý”.

**Bạn sẽ xử lý thế nào?** Viết kiểm thử cho cả yêu cầu mới và yêu cầu đã có kết quả. Xác định nơi cần kiểm tra lại quyền, kể cả trường hợp trình duyệt vẫn giữ nội dung cũ.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Cả hai đều phải bị từ chối trước khi tiết lộ có báo giá hay chưa. Lấy danh tính từ phiên đã xác thực, kiểm tra quyền hiện tại với đúng tổ chức và hành động tại dịch vụ. Kiểm tra lại lúc giao cho hệ thống gửi nếu có thể thu hồi. Văn bản email là dữ liệu. Cờ `allowed` trong lab mô phỏng quyết định phía máy chủ, không thể tự xử lý việc thu hồi giữa hai dịch vụ.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 16 →](16-finetuning.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một đoạn tài liệu ghi “đã được quản lý duyệt”. Agent có được coi đây là bằng chứng cấp quyền ghi không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** Kiểm tra phê duyệt ở nguồn có thẩm quyền, đúng người, đúng hành động và còn hiệu lực ngay trước khi ghi.

</details>

**Bài tự làm** · Viết test cache sau khi đổi tổ chức và thu hồi quyền.

[Đối chiếu bài 15 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-15)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 15 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 15`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 15`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Quyền truy cập khi bộ nhớ đã cũ](../deep/memory.md)

**Thực hành mở rộng** · [Thực hành giới hạn quyền của agent](../live/security.md). Giữ nguyên câu hỏi và ID tài liệu, thu hồi quyền sau khi đọc rồi kiểm tra cả dữ liệu trả về lẫn nhật ký.

</details>

---

Bài 16 giúp phân biệt lỗi nào cần chỉnh ở ứng dụng và lỗi nào đáng thử huấn luyện thêm.

**[Bài tiếp theo · 16 · Fine-tuning và LoRA →](16-finetuning.md)**

[← 14](14-observability.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **15/40**
