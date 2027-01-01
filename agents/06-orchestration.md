# A6 · Một agent, nhiều agent hay workflow có nhánh?

[← Phục hồi](05-durability.md) · [Chuyên đề](README.md) · [Coding harness →](07-coding.md)

**Cần biết** · Công cụ, giới hạn quyền và trạng thái. **Đầu ra** · Vẽ phụ thuộc công việc, thiết kế bàn giao và chốt phép thử đủ công bằng để quyết định có thêm agent hay không.

## 1. Vẽ phụ thuộc trước khi chọn framework

Một nhân viên muốn biết liệu khách có thể tăng 3 chỗ vào đầu kỳ sau. Sau khi xác minh đúng tài khoản, việc đọc hợp đồng và kiểm tra dung lượng có thể độc lập. Báo giá phụ thuộc vào kết quả cả hai. Chốt giá và cấp chỗ phải nối tiếp. Đọc hai API song song có thể chỉ cần hai hàm bất đồng bộ.

```mermaid
flowchart TD
    I["Xác minh yêu cầu và phạm vi"] --> A["Đọc điều khoản"]
    I --> B["Kiểm tra dung lượng"]
    A --> J{"Đủ hai nguồn cùng phiên bản?"}
    B --> J
    J -->|Thiếu hoặc lệch| D["Làm mới hoặc hỏi người"]
    J -->|Đủ| Q["Tính báo giá"]
    Q --> H{"Duyệt đúng nội dung?"}
    H -->|Có| W["Thực thi và đối soát"]
    H -->|Không| X["Giữ nháp hoặc hủy"]
```

Khi nhánh điều khoản cần tìm qua nhiều tài liệu và diễn giải ngoại lệ, một agent chỉ đọc có thể đáng thử. Nhánh dung lượng vẫn là một truy vấn. Nếu điều khoản có biểu mẫu chuẩn, có thể bỏ cả agent đầu. Chỉ dùng nhiều tác nhân khi cần tách bối cảnh dài, chuyên môn hoặc công việc có thể phân rã và lợi ích vượt chi phí ghép kết quả.

| Mẫu | Ai giữ lượt điều khiển? | Khi dùng | Lỗi cần thử |
|---|---|---|---|
| Router theo quy tắc | Host chọn nhánh | Có trường phân loại đáng tin | Thiếu trường, nhãn lạ |
| Agent như công cụ | Agent chính gọi chuyên gia rồi nhận kết quả | Cần một đầu mối trả lời | Chuyên gia trả thiếu nguồn |
| Handoff | Chuyển trách nhiệm tác vụ cho tác nhân khác | Hàng đợi hoặc quy trình khác chủ | Chuyển vòng, mất ràng buộc |
| Fan-out, fan-in | Bộ điều phối tách việc rồi hợp nhất | Nhiều nguồn độc lập | Chậm một nhánh, mâu thuẫn, tính trùng |
| Người tạo và người đánh giá | Một bên đề xuất, bên kia đối chiếu tiêu chí | Có cách phân biệt chất lượng | Cùng model đồng ý cùng một lỗi |

## 2. Hợp đồng giữa các bước

Giao việc bằng dữ kiện tối thiểu. Bên nhận dùng quyền ngắn hạn do hệ thống cấp riêng. Một trường JSON tự xưng có quyền không tạo quyền thật.

```json
{
  "task_id": "case-18-contract",
  "parent_run": "run-18",
  "purpose": "read_contract_terms",
  "account_ref": "account-7",
  "snapshot": "v42",
  "read_budget": 2,
  "allowed_outputs": ["supported", "conflict", "unknown"]
}
```

Kết quả phải có ID nhiệm vụ, phiên bản thực sự đã đọc, trạng thái, tham chiếu bằng chứng và số lượt dùng. Bên ghép loại ID lạ, bản cũ, kết quả thiếu và kết quả trùng. Hai ý kiến giống nhau mà cùng trích một tài liệu là một nguồn. Không dùng số phiếu để giải quyết mâu thuẫn về quyền.

```python
def join(replies, expected, version):
    received = set()
    for task, rev, status, ref in replies:
        if task not in expected or task in received or rev != version:
            return "review"
        if status != "supported" or not ref:
            return "review"
        received.add(task)
    return "quote_only" if expected and received == expected else "review"

required = {"terms", "quota"}
a = ("terms", 42, "supported", "contract-1")
b = ("quota", 42, "supported", "quota-2")
assert join([b, a], required, 42) == "quote_only"
assert join([a, a], required, 42) == "review"
assert join([a], required, 42) == "review"
assert join([a, b], required, 43) == "review"
```

Ví dụ chỉ kiểm tra hình dạng và tính đầy đủ. Trong triển khai, host cần đọc được bản tham chiếu, kiểm tra truy cập, phạm vi và tính đúng đắn của kết luận. Nếu hai nguồn không dùng chung phiên bản, dùng mốc chụp nhất quán hoặc quy tắc độ mới riêng thay vì so hai số phiên bản không liên quan.

## 3. Tốc độ, ngân sách và chất lượng

Ví dụ hai nhánh mất 4 và 6 giây. Tuần tự mất 10 giây. Song song thêm tổng 1,5 giây điều phối và ghép, trường hợp lý tưởng là 7,5 giây. Nếu nhánh sau phải chờ ID từ nhánh trước, vẫn mất 11,5 giây. Cả hai nhánh đều tiêu tài nguyên, kể cả khi thời gian chờ giảm.

Trong [nghiên cứu của Google về 180 cấu hình](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/), phối hợp giúp một số bài phân rã được nhưng làm kém đi các bài tuần tự như PlanCraft trong thí nghiệm. Đối chiếu [Anthropic Research](field-cases.md) và [Meta](coding-cases.md). Một bên tìm nhiều hướng độc lập, bên kia cố định thứ tự và chỉ giao phần đặc thù. Không suy ra cần một số agent cố định.

### Bài thực nghiệm

1. Lập 6 nhiệm vụ cần so ba nguồn độc lập và 6 nhiệm vụ buộc đọc A để biết ID của B. Dành thêm ca chưa xem cho lần chấm cuối.
2. So một workflow, một agent và bộ điều phối có hai nhánh. Dùng cùng snapshot công cụ, phiên bản model và tổng ngân sách. Nếu 12 lượt đọc, có thể chia 5 + 5 và giữ 2 lượt đối soát. Tính cả chi phí điều phối và lượt hết hạn.
3. Ghi đúng kết quả, nguồn hợp lệ, số lần gọi trùng, thời gian thực, tổng chi phí, số lỗi ghép và số việc cần người xử lý. Không dùng thời gian giả lập thay cho latency đo được. Phân tích hai nhóm riêng.

<details>
<summary>Một nhánh hết hạn. Có nên dùng kết quả còn lại?</summary>

Nếu người dùng cần so sánh, có thể trả phần đã có, ghi rõ phạm vi thiếu và cho phép thử lại. Nếu hai nguồn là điều kiện bắt buộc để tính báo giá hoặc thay đổi tài khoản thì không được coi là đủ. Đặt deadline chung, hủy việc thừa, bỏ qua phản hồi đến muộn khi run đã kết thúc. Không cho phép nhánh con tự gia hạn ngân sách của cha.

</details>

**Qua bài khi** chỉ ra ít nhất một nhánh nên là hàm, một nhánh có thể cần agent và cách xử lý kết quả cũ khi quyền hoặc trạng thái đã đổi. [Đọc mã tham khảo](jobs-and-code.md) để so sánh routing và handoff.

**Kiểm tra sau bài** · Thiết kế cách ghép kết quả có nhánh trả sai phiên bản. [Tự ôn A6](../practice/README.md) với lệnh `python3 practice/study.py --topic A6 --quiz` từ gốc repo.
