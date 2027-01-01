# A6 · Một agent, nhiều agent hay workflow có nhánh?

**26/40** · [← A5](05-durability.md) · [Mục lục](../practice/map.md#chang-4) · [A7 →](07-coding.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Hai nhánh đúng nhưng bản ghép sai](#bao-gia)

**Cần biết** · Công cụ, giới hạn quyền và trạng thái. **Đầu ra** · Vẽ sơ đồ cho thấy bước nào phụ thuộc vào bước nào, xác định cách bàn giao và thiết kế phép so sánh để quyết định có cần thêm agent hay không.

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

Nếu phải tra nhiều tài liệu và diễn giải ngoại lệ trong hợp đồng, bạn có thể thử giao phần này cho một agent chỉ được đọc. Việc kiểm tra dung lượng vẫn chỉ cần một truy vấn. Nếu điều khoản đã có cấu trúc rõ ràng, ngay cả bước đọc hợp đồng cũng có thể dùng quy tắc cố định. Khi cân nhắc nhiều agent, hãy tính cả chi phí chia việc, chuyển ngữ cảnh và ghép kết quả.

| Cách tổ chức | Ai điều phối? | Khi dùng | Lỗi cần thử |
|---|---|---|---|
| Router theo quy tắc | Host chọn nhánh | Có trường phân loại đáng tin | Thiếu trường, nhãn lạ |
| Agent như công cụ | Agent chính gọi chuyên gia rồi nhận kết quả | Cần một đầu mối trả lời | Chuyên gia trả thiếu nguồn |
| Handoff | Chuyển trách nhiệm tác vụ cho tác nhân khác | Hàng đợi hoặc quy trình khác chủ | Chuyển vòng, mất ràng buộc |
| Fan-out, fan-in | Bộ điều phối tách việc rồi hợp nhất | Nhiều nguồn độc lập | Chậm một nhánh, mâu thuẫn, tính trùng |
| Tạo và đánh giá | Một bên đề xuất, bên kia đối chiếu với tiêu chí | Có tiêu chí đánh giá rõ ràng | Cả hai bên cùng bỏ qua một lỗi vì dùng chung mô hình |

## 2. Hợp đồng giữa các bước

Khi giao việc, chỉ gửi những dữ kiện cần thiết. Bên nhận dùng quyền có thời hạn do hệ thống cấp riêng. Một trường JSON do agent gửi, chẳng hạn `admin: true`, không thể tự cấp quyền quản trị.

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

Ví dụ chỉ kiểm tra cấu trúc dữ liệu và xem đã nhận đủ kết quả hay chưa. Khi triển khai, chương trình điều phối còn cần kiểm tra quyền đọc, mở đúng tài liệu tham chiếu và xác minh kết luận. Nếu hai nguồn đánh số phiên bản độc lập, đừng so trực tiếp hai con số đó. Hãy dùng cùng mốc chụp dữ liệu hoặc quy định riêng mức độ cập nhật cần thiết cho từng nguồn.

## 3. Tốc độ, ngân sách và chất lượng

Ví dụ hai nhánh mất 4 và 6 giây. Tuần tự mất 10 giây. Song song thêm tổng 1,5 giây điều phối và ghép, trường hợp lý tưởng là 7,5 giây. Nếu nhánh sau phải chờ ID từ nhánh trước, vẫn mất 11,5 giây. Cả hai nhánh đều tiêu tài nguyên, kể cả khi thời gian chờ giảm.

Trong [nghiên cứu của Google về 180 cấu hình](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/), phối hợp giúp một số bài phân rã được nhưng làm kém đi các bài tuần tự như PlanCraft trong thí nghiệm. Đối chiếu [Anthropic Research](field-cases.md) và [Meta](coding-cases.md). Một bên tìm nhiều hướng độc lập, bên kia cố định thứ tự và chỉ giao phần đặc thù. Không suy ra cần một số agent cố định.

Khi trích kết quả, ghi phiên bản nghiên cứu. [Bản đầu](https://arxiv.org/abs/2512.08296v1) và bài giới thiệu trên dùng 180 cấu hình, 4 bộ thử. [Bản thứ ba](https://arxiv.org/abs/2512.08296v3) báo cáo 260 cấu hình, 6 bộ thử. Các số đếm mô tả phạm vi thí nghiệm của từng bản.

### Bài thực nghiệm

1. Lập 6 nhiệm vụ cần so ba nguồn độc lập và 6 nhiệm vụ buộc đọc A để biết ID của B. Dành thêm ca chưa xem cho lần chấm cuối.
2. So một workflow, một agent và bộ điều phối có hai nhánh. Dùng cùng snapshot công cụ, phiên bản model và tổng ngân sách. Nếu 12 lượt đọc, có thể chia 5 + 5 và giữ 2 lượt đối soát. Tính cả chi phí điều phối và lượt hết hạn.
3. Với từng nhóm nhiệm vụ, ghi số kết quả đúng, nguồn hợp lệ, số lần gọi trùng, độ trễ đo được, tổng chi phí, lỗi khi ghép và số việc cần người xử lý. Ghi rõ nếu thời gian chỉ là số liệu mô phỏng.

**Thêm một đối chứng khi phát hiện chênh lệch.** Nếu một agent biết thử lại khi gặp phiên bản cũ còn workflow thì không, hãy cho workflow đọc lại đúng một lần rồi so tiếp. Nếu chênh lệch biến mất, bạn vừa tìm ra một quy tắc hữu ích. Tương tự, thử hai hàm chạy song song trước khi quy thời gian tiết kiệm được cho hai agent. Tách số lần gọi lại cùng truy vấn khỏi số phản hồi trùng ID. Có thể một lần gọi trả hai phản hồi, hoặc hai lần đọc cần thiết mới lấy được phiên bản đúng.

<details>
<summary>Một nhánh hết hạn. Có nên dùng kết quả còn lại?</summary>

Nếu người dùng cần so sánh, có thể trả phần đã có, ghi rõ phạm vi thiếu và cho phép thử lại. Nếu hai nguồn là điều kiện bắt buộc để tính báo giá hoặc thay đổi tài khoản thì không được coi là đủ. Đặt deadline chung, hủy việc thừa, bỏ qua phản hồi đến muộn khi run đã kết thúc. Không cho phép nhánh con tự gia hạn ngân sách của cha.

</details>

**Qua bài khi** chỉ ra ít nhất một nhánh nên là hàm, một nhánh có thể cần agent và cách xử lý kết quả cũ khi quyền hoặc trạng thái đã đổi. [Đọc mã tham khảo](jobs-and-code.md) để so sánh routing và handoff.

<a id="bao-gia"></a>

## Báo giá B2B · Hai nhánh đúng nhưng bản ghép sai

Tra tồn kho và tính giá cùng chạy. Kết quả kho nói “đủ 12 hộp” theo bản sửa 3. Nhánh giá trả 5.400.000 đồng cho 120 hộp theo bản sửa 4. Cả hai dịch vụ đều trả thành công.

**Bạn sẽ xử lý thế nào?** Đề xuất điều kiện ghép và quyết định nên chạy lại bước nào. Thử đổi thứ tự kết quả và một lần để nhánh kho im lặng.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Mỗi kết quả mang tổ chức, ID, phiên bản yêu cầu, mã, số lượng, đơn vị và thời điểm đọc. Chỉ ghép với bản hiện hành và trong thời hạn sử dụng. Chạy lại kho cho bản 4 nếu giá còn hợp lệ. Quá hạn thì báo chưa xác nhận kho. Nếu muốn hứa chắc ngày giao, cần giữ chỗ có thời hạn. Một lần đọc tồn kho không khóa được hàng.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A7 →](07-coding.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Hai nhánh đều báo xong nhưng dùng hai phiên bản chính sách khác nhau. Có thể ghép ngay kết quả không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa.** Kiểm tra phiên bản mà công việc yêu cầu. Chạy lại nhánh lệch phiên bản hoặc chuyển người xử lý nếu không xác định được bản đúng.

</details>

**Bài tự làm** · Thiết kế cách ghép kết quả có nhánh trả sai phiên bản.

[Đối chiếu bài A6 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a6)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A6 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A6`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A6`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Đo độ nhạy với cách chọn công việc](../deep/evidence.md)

[Chuyên đề Agent và harness](README.md)

</details>

---

A7 áp dụng cách kiểm tra đầu ra này cho agent sửa mã.

**[Bài tiếp theo · A7 · Harness cho coding agent →](07-coding.md)**

[← A5](05-durability.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **26/40**
