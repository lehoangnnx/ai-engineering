# 15 · Thiết kế AI có trách nhiệm và giới hạn quyền hành động

[← Mục lục](../README.md)

**Mục tiêu.** Giới hạn quyền của mô hình, kiểm tra tác động của sai sót và thiết kế test cho thao tác bắt buộc có người phê duyệt.

Một khách hàng hỏi về giao dịch trùng. Trợ lý đọc thông tin đơn, đề xuất số tiền và tạo bản nháp để nhân viên xem. Điều gì còn bảo vệ khách hàng nếu mô hình đọc sai số tiền? Hãy thiết kế sao cho **một dự đoán sai có thể được sửa trước khi phát sinh tác động**.

Bài học dùng dữ liệu giả lập và chỉ minh họa kiểm tra nội bộ. Không có tài khoản, thông tin thanh toán hoặc giao dịch thật.

## 1. Lập mô hình mối đe dọa

Trước khi viết prompt, vẽ đường đi của dữ liệu. Đánh dấu nơi dữ liệu đổi chủ thể kiểm soát, ví dụ từ trình duyệt vào máy chủ hoặc từ kho tài liệu vào context của mô hình. Mỗi vị trí đó là một ranh giới cần xác định điều kiện tin cậy.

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

Xác định tài sản, sự cố có thể xảy ra, cơ chế ngăn ngừa và cách kiểm tra cơ chế đó. Mỗi hàng dưới đây có thể trở thành một test dùng bản ghi tổng hợp.

| Tài sản | Sự cố | Kiểm soát và phép thử |
| --- | --- | --- |
| Dữ liệu tổ chức | Tài liệu lọt vào context sai tenant | Lọc bằng quyền phía máy chủ trước truy xuất. Kiểm tra cả context và citation |
| Số tiền được duyệt | Bản nháp thay đổi sau khi duyệt | Đối chiếu bản chuẩn hóa. Thay số tiền phải buộc duyệt lại |
| Lịch sử xử lý | Một thao tác được ghi hai lần | Khóa idempotency và ràng buộc duy nhất. Phát lại một yêu cầu thử nghiệm |
| Riêng tư | Nội dung khách xuất hiện trong trace | Chỉ ghi trường cho phép. Kiểm tra nội dung đã xuất sang hệ thống log |

**Prompt injection** là rủi ro khi văn bản đưa vào khiến mô hình làm theo chỉ dẫn ngoài ý định của ứng dụng. Văn bản có thể đến từ người dùng, tài liệu truy xuất hoặc kết quả của công cụ. Đánh dấu nguồn và phân tách dữ liệu khỏi chỉ dẫn giúp mô hình hiểu nhiệm vụ. Quyết định cấp quyền luôn nằm ở thành phần có thể kiểm chứng độc lập.

## 2. Giới hạn quyền ở từng bước

- Dịch vụ xác thực cung cấp danh tính và tổ chức. Mô hình không được đặt `tenant_id`, vai trò hay trạng thái phê duyệt.
- Công cụ tra cứu chỉ có quyền đọc trường cần thiết trong phạm vi hiện tại. Trả cùng thông báo công khai cho đơn không tồn tại và đơn ngoài phạm vi.
- Công cụ lập nháp kiểm tra kiểu, miền giá trị, đơn vị và trường dư. Dùng số nguyên cho VND. Dữ liệu mơ hồ phải được hỏi lại.
- Người duyệt thấy đơn gốc, lý do, số tiền, tác động và thời hạn. Gắn duyệt với bản nháp cụ thể. Giữ quyền hủy trước thực thi.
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

Chất lượng trung bình có thể che khuất trải nghiệm của một nhóm. Giả sử trong số ticket thực sự cần hỗ trợ con người, hệ thống nhận ra 95/100 câu tiếng Việt có dấu và 15/20 câu không dấu. Recall gộp là 110/120, khoảng 91,7%. Nhóm không dấu đạt 75%, thấp hơn 20 điểm phần trăm. Mẫu chỉ có 20 trường hợp nên cần kiểm tra thêm bằng các cặp cùng ý nghĩa. Cung cấp cách yêu cầu nhân viên hỗ trợ cho mọi người ngay trong lúc điều tra.

## 5. Khi xảy ra sự cố

Dừng đường xử lý có rủi ro, giữ khả năng chuyển sang nhân viên. Lưu bằng chứng tối thiểu theo quyền đã cấp, khoanh vùng phiên bản và phạm vi tác động. Thông báo đầu mối chịu trách nhiệm theo quy trình nội bộ. Chỉ mở lại sau khi xác minh bản sửa bằng dữ liệu mô phỏng và có người chịu trách nhiệm theo dõi.

## Bài tập

Mọi kết quả trong top 3 đều đúng tenant. Một citation vẫn trỏ đến tài liệu của tổ chức khác. Nên kiểm tra ở đâu? Có đủ để chỉ bỏ citation khỏi giao diện không?

<details>
<summary>Xem lời giải</summary>

Kiểm tra khóa cache câu trả lời, bước ghép context, nguồn metadata và bộ kiểm tra citation. Xác nhận ID trích dẫn thuộc tập đã cấp quyền ở truy vấn hiện tại và còn hiệu lực. Khi kiểm tra thất bại, chặn cả câu trả lời vì phần văn bản có thể chứa thông tin từ nguồn sai. Dùng hai tổ chức giả lập có cùng câu hỏi để kiểm thử hồi quy.

</details>

**Đạt khi** bạn chỉ ra thành phần chịu trách nhiệm cho mỗi quyết định cấp quyền, có test từ chối ở biên và giải thích được khi nào phải chuyển cho con người.

## Đọc tiếp

- [NIST – AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [OWASP – Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [OWASP – Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)
- [OWASP – Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

<!-- nav -->

---

[← Bài 14](14-observability.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 16 →](16-finetuning.md)

**Kiểm tra sau bài** · Viết test cache sau khi đổi tổ chức và thu hồi quyền. [Tự ôn 15](../practice/README.md) với lệnh `python3 practice/study.py --topic 15 --quiz` từ gốc repo.
