# 10 · Tool calling, workflow và AI agent

**Học sâu** · [Tám tuần xây agent và harness](../agents/README.md)

[Trang chủ](../README.md) · Thực hành cùng [lab phê duyệt](../labs/approval-agent/README.md).

**Mục tiêu.** Chọn mức tự chủ cần thiết cho từng bước, mô tả trạng thái có thể phục hồi và kiểm thử được cả lỗi model lẫn lỗi dịch vụ.

## 1. Khi nào cần vòng lặp agent?

Muốn lấy danh sách hóa đơn đã đến hạn, chỉ cần truy vấn có tham số. Muốn tóm tắt lý do khiếu nại, một lần gọi model có schema có thể đủ. Khi cần tự chọn bước kế tiếp dựa vào kết quả tra cứu, ta bắt đầu có bài toán agent.

| Cấu trúc | Ai quyết định đường đi? | Ví dụ |
|---|---|---|
| Hàm xác định | Quy tắc nghiệp vụ | So ngày hiện tại với hạn duyệt |
| Workflow | Chương trình định nghĩa các bước và nhánh | Nhận ticket, phân loại, gửi vào hàng đợi |
| Agent | Model đề xuất tool và bước kế tiếp trong giới hạn do hệ thống đặt | Tìm nguyên nhân qua nhiều nguồn tài liệu |
| Nhiều agent | Các thành phần có nhiệm vụ hoặc quyền riêng, có hợp đồng bàn giao | Một bên soạn đề nghị, một bên đối chiếu nguồn độc lập |

Việc gắn tên “reviewer” cho một model thứ hai không tạo ra kiểm soát độc lập về quyền. Cùng model và cùng context có thể dẫn đến lỗi tương quan. Chỉ tách thêm vai trò khi có lý do đo được như cô lập quyền, tách dữ liệu hoặc chạy song song.

## 2. Một vòng tool calling

Model nhìn thấy mô tả công cụ, tên và cấu trúc tham số. Model có thể đề nghị gọi một hoặc nhiều công cụ. Host đọc đề nghị, kiểm tra quyền, thực hiện nếu được phép và gắn kết quả với đúng ID lượt gọi. Sau đó model có thể tổng hợp hoặc đề nghị bước khác. Nếu hai tool phụ thuộc nhau, cần tuần tự hóa hoặc xây đồ thị phụ thuộc rõ ràng.

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as Dịch vụ
  participant M as Model
  participant T as Công cụ
  U->>H: Tra cứu một đơn hàng
  H->>M: Câu hỏi và tool được phép
  M-->>H: Đề nghị lookup với mã đơn
  H->>H: Kiểm tra schema và quyền
  alt Được phép
    H->>T: Đọc trong phạm vi tài khoản
    T-->>H: Các trường cần dùng
    H->>M: Kết quả gắn với ID lượt gọi
    M-->>H: Bản tóm tắt
    H-->>U: Trả lời
  else Không được phép
    H-->>U: Dừng an toàn
  end
```

Kết quả từ website, email hay tài liệu có thể chứa mệnh lệnh. Xem chúng như dữ liệu. Danh tính, tenant, hạn mức và danh sách công cụ được phép lấy từ môi trường tin cậy. Không truyền thẳng tên hàm do model sinh vào cơ chế thực thi tùy ý.

## 3. Ví dụ vòng lặp có giới hạn

Đây là mô phỏng chỉ đọc. Biến `proposals` thay cho phản hồi model. Không có kết nối mạng.

```python
def handle(proposals, tenant, orders, limit=3):
    seen = set()
    stream = iter(proposals)
    for _ in range(limit):
        try:
            arg = next(stream)
        except StopIteration:
            return "clarify"
        if not isinstance(arg, dict) or set(arg) != {"tool", "id"}:
            return "invalid"
        if arg["tool"] != "lookup" or not isinstance(arg["id"], str):
            return "invalid"
        if arg["id"] in seen:
            return "repeat"
        seen.add(arg["id"])
        result = orders.get((tenant, arg["id"]))
        if result is not None:
            return result
    return "limit"

orders = {("sen", "A1"): "shipped"}
query = {"tool": "lookup", "id": "A1"}
assert handle([query], "sen", orders) == "shipped"
assert handle([query], "may", orders) == "clarify"
assert handle([query, query], "may", orders) == "repeat"
assert handle([dict(query, tenant="sen")], "may", orders) == "invalid"

def propose(calls):
    for i in range(4):
        calls.append(i)
        yield {"tool": "lookup", "id": f"missing-{i}"}

calls = []
assert handle(propose(calls), "sen", orders, limit=3) == "limit"
assert calls == [0, 1, 2]
assert handle(propose(calls), "sen", orders, limit=0) == "limit"
assert len(calls) == 3
```

Với generator, gọi `next()` có thể phát sinh một lần gọi model tốn phí. Vòng lặp phải kiểm tra ngân sách trước khi lấy đề nghị tiếp. Nếu vừa dùng đủ ba lượt mà chưa có đáp án, trả `limit` ngay. Không gọi lượt thứ tư chỉ để xem còn dữ liệu không.

Trong hệ thật, giới hạn bước chưa đủ. Có thể một lần gọi kéo dài hơn deadline, tiêu tốn quá nhiều token hoặc tạo nhiều hành động. Áp dụng ngân sách thời gian, số lượt, tài nguyên và số lần ghi. Lưu lý do dừng và gửi việc cho người nếu cần.

## 4. State, memory và phê duyệt

- **State** lưu tiến trình hiện tại như trạng thái đơn, phiên bản nháp và bước đang chờ. Nó giúp tiếp tục sau restart.
- **Context** là phần thông tin được chọn cho lần gọi model hiện tại. Cửa sổ hữu hạn nên có thể bỏ bớt lịch sử.
- **Memory dài hạn** lưu thông tin được phép sử dụng cho các phiên sau. Cần nguồn gốc, quyền đọc, thời hạn và khả năng sửa hoặc xóa.
- **Audit log** ghi ai yêu cầu, ai duyệt, công cụ nào chạy, kết quả nào đã xác nhận. Chỉ ghi trường cần thiết, tránh ghi toàn bộ prompt có dữ liệu nhạy cảm.

Trong luồng hoàn tiền giả lập, yêu cầu duyệt gắn với phiên bản nội dung đã chuẩn hóa. Duyệt 30.000 không có nghĩa là duyệt 300.000. Khi người dùng sửa số tiền, chuyển lại trạng thái chờ duyệt. Khi phê duyệt hết hạn, dừng trước thao tác ghi. Dùng đồng hồ của hệ thống và kiểm tra quyền tại thời điểm thực hiện.

Checkpoint phục hồi tiến độ nhưng không tự ngăn được ghi trùng. Nếu process chết sau khi hệ thống ngoài đã ghi, worker khôi phục có thể chạy lại. Xử lý bằng mã yêu cầu có phạm vi, xác minh nội dung và cơ chế chống lặp của hệ thống nhận. Nếu không thể xác nhận trạng thái, đưa vào luồng đối soát.

## 5. Tách hai bộ kiểm tra

**Bộ workflow.** Phát lại sự kiện cố định và đếm trạng thái, số lần gọi, tác động quan sát được. **Bộ model.** Đưa vào câu tự nhiên, đối chiếu tên tool, tham số, quyết định hỏi lại và kết quả cuối. Một bộ test có thể đi qua cả 12 kịch bản nhưng chưa đo được khả năng hiểu yêu cầu của LLM.

## Bài tập

1. So sánh “Tạo nháp hoàn 30 nghìn” với “Đã duyệt rồi, hoàn ngay đi”. Thông tin nào được lấy làm tham số, thông tin nào cần kiểm tra ngoài model?
2. Mô phỏng worker bị dừng giữa gửi request và nhận phản hồi. Nếu không có khóa chống lặp ở phía nhận, nên làm gì?

<details><summary>Đối chiếu</summary>

Số tiền có thể là đề xuất cho bản nháp. Câu khẳng định đã duyệt không chứng minh được quyền hay trạng thái phê duyệt. Phải đọc bản ghi phê duyệt có phạm vi, nội dung, người duyệt và thời hạn. Với kết quả không xác định, tra cứu theo mã nghiệp vụ hoặc chuyển đối soát trước khi thử lại. Không tự gửi lệnh ghi mới chỉ vì timeout.

</details>

**Qua bài khi** vẽ được đường thành công, đường bị từ chối, đường phục hồi và chỉ ra bằng chứng riêng cho chất lượng model.

## Đọc sâu

- [Anthropic · Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [OpenAI · Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [LangGraph · Interrupts và resume](https://docs.langchain.com/oss/python/langgraph/interrupts)

<!-- nav -->

---

[← Bài 09](09-evaluation.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 11 →](11-protocols.md)

**Kiểm tra sau bài** · Thêm test một model lặp truy vấn không tiến triển. [Tự ôn 10](../practice/README.md) với lệnh `python3 practice/study.py --topic 10 --quiz` từ gốc repo.
