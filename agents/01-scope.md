# A1 · Quyết định phần việc nên giao cho agent

**21/40** · [← 20](../lessons/20-research.md) · [Mục lục](../practice/map.md#chang-4) · [A2 →](02-context.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Có đáng xây trợ lý báo giá?](#bao-gia)

**Đầu vào** · Biết viết hàm và kiểm thử kết quả. Nếu chưa quen phân loại văn bản, xem [bài 04](../lessons/04-ml.md).  
**Đầu ra** · Viết một trang mô tả công việc, cách đơn giản nhất để làm mốc so sánh và điều kiện dừng. Giải thích bước nào có thể giao cho mô hình lựa chọn và bước nào phải do chương trình quyết định.

## 1. Phân tích một yêu cầu thường gặp

“Chị cần thêm ba tài khoản cho đội kho từ tuần sau. Giá vẫn vậy chứ?”

Nếu chỉ nghe thấy “thêm ba” rồi cấp ngay ba tài khoản, hệ thống có thể khiến khách phải trả tiền khi họ mới hỏi giá. Ta còn chưa biết chính xác nhóm nào cần thêm tài khoản, bắt đầu từ ngày nào và ai được phép duyệt chi. Hãy tách yêu cầu thành từng quyết định.

| Câu hỏi | Ai chịu trách nhiệm? | Bằng chứng cần giữ |
|---|---|---|
| Người dùng đang hỏi giá, yêu cầu thực hiện hay cả hai? | Model đề xuất ý định và trường còn thiếu | Đoạn người dùng nêu nhu cầu, phần cần hỏi lại |
| Đội kho thuộc tổ chức nào? | Dịch vụ danh tính lọc theo phiên đăng nhập, hỏi lại nếu trùng tên | ID nội bộ đã xác thực |
| Giá theo kỳ nào? | Dịch vụ báo giá tính hiệu lực, thuế và đơn vị | Phiên bản và thời hạn báo giá |
| Có đủ điều kiện tăng số chỗ? | Hệ thống kiểm quyền và người có thẩm quyền xác nhận nội dung cụ thể | Đối tượng, số lượng, thời điểm và giá đã duyệt |
| Đã tăng chưa? | Đối chiếu biên nhận từ dịch vụ thực thi | Mã thao tác và trạng thái cuối |

Mục tiêu đầu tiên là **đưa ra báo giá có căn cứ hoặc hỏi đúng thông tin còn thiếu**. Việc cấp thêm chỗ và hẹn ngày kích hoạt cần quy tắc riêng. Bài thực hành tuần 5 xét một tình huống đơn giản hơn. Khách muốn tăng số chỗ ngay và đã duyệt giá.

## 2. Dùng đúng thuật ngữ để thiết kế

**Model** nhận đầu vào rồi tạo đầu ra. **Tool** là giao diện có thể gọi, như đọc báo giá. **Workflow** có trình tự, nhánh và điểm dừng do chương trình định nghĩa. **Agent** trong chuyên đề là hệ thống cho phép model chọn hành động tiếp theo dựa vào quan sát, có thể lặp đến khi đủ bằng chứng. **Agentic** mô tả mức chủ động của từng phần. Một workflow có thể chứa một bước agent tìm hiểu ngoại lệ. Ranh giới này là quy ước dạy học, tên sản phẩm ngoài thị trường có thể rộng hơn.

**Harness** là lớp phần mềm bao quanh mô hình. Nó cung cấp ngữ cảnh, chọn những công cụ mô hình được phép thấy, giới hạn hành động, lưu tiến độ, kiểm tra kết quả và phản hồi cho mô hình. **Runtime** quản lý từng lần chạy, từ khâu lên lịch đến lưu trạng thái và khôi phục khi có lỗi. **Eval harness** dựng môi trường kiểm thử, chạy các ca rồi chấm kết quả. Ba thành phần có thể dùng chung mã nhưng đảm nhiệm những việc khác nhau.

```mermaid
flowchart TD
  Q["Một việc có đầu ra đo được"] --> R{"Có luật đủ rõ?"}
  R -->|Có| F["Hàm hoặc truy vấn"]
  R -->|Thiếu| S{"Cần ngôn ngữ ở một bước?"}
  S -->|Đúng| W["Workflow với một lần gọi model"]
  S -->|Cần quan sát thêm| T{"Bước tiếp theo có thể quy định trước?"}
  T -->|Có| V["Workflow có nhánh"]
  T -->|Khó dự đoán| A["Thử một agent có giới hạn"]
  A --> X{"Kết quả có thể kiểm tra?"}
  X -->|Có| P["So với đối chứng"]
  X -->|Chưa| D["Thu hẹp về gợi ý có người duyệt"]
```

Nếu một việc chưa có cách kiểm tra, hãy dừng trước khi giao quyền ghi, kể cả ở nhánh dùng code. Xem [Building effective agents](https://www.anthropic.com/research/building-effective-agents) và [ReAct](https://arxiv.org/abs/2210.03629) để phân biệt cấu trúc điều phối với nghiên cứu xen kẽ suy luận và hành động. Khi vận hành chỉ cần lưu hành động, kết quả quan sát, quy tắc áp dụng và bằng chứng quyết định. Không cần lưu suy nghĩ riêng của model.

## 3. Tính xem có đáng thử không

Giả định một tuần có 100 việc đủ điều kiện. Mỗi việc thủ công mất 6 phút. Với trợ lý, người kiểm tra tốn 2 phút mỗi việc. 20 việc phải làm thêm 6 phút, nhóm mất 90 phút bảo trì mỗi tuần. Giả định chất lượng ngang nhau và phần làm lại được cộng thêm.

```python
def minutes_saved(volume, escalations, upkeep):
    manual = 6 * volume
    assisted = 2 * volume + 6 * escalations + upkeep
    return manual - assisted

assert minutes_saved(100, 20, 90) == 190
assert minutes_saved(100, 52, 90) == -2
print("Phút tiết kiệm:", minutes_saved(100, 20, 90))
```

Nhóm tiết kiệm được 190 phút mỗi tuần. Để biết có đáng đầu tư, hãy so giá trị thời gian đó với chi phí API, hạ tầng và việc khắc phục sai sót. Nếu phải làm lại 52 lần, nhóm sẽ tốn nhiều hơn cách thủ công 2 phút. Chỉ một lần cấp chỗ nhầm tổ chức cũng đủ để dừng phát hành, dù tiết kiệm được bao nhiêu thời gian.

**Tìm ngưỡng trước khi chọn agent.** Với giả định trên, mỗi tuần còn `310 − 6 × số lượt làm lại` phút. Ở 51 lượt chỉ còn 4 phút. Nếu dùng một hàm đã xử lý đúng các yêu cầu có đủ trường, hãy đo riêng số yêu cầu mơ hồ còn lại. Thời gian tiết kiệm trên phần việc đó mới giúp quyết định có đáng thêm model hay không. Đây là cách áp dụng [khuyến nghị bắt đầu từ giải pháp đơn giản của Anthropic](https://www.anthropic.com/research/building-effective-agents).

## 4. Bài nộp

Chọn một việc thường làm và quan sát ít nhất một lượt từ đầu tới cuối. Ghi lại ai làm việc này, bao lâu một lần, vướng ở đâu, cần dữ liệu gì và làm sao biết đã xong. Xác định việc bị cấm, cách khôi phục nếu sai và mức đầu tư chấp nhận được. Làm thủ công hoặc dùng quy tắc cố định trên 10 tình huống được phép sử dụng, trong đó có ba tình huống cần dừng. Phân biệt thời gian đo được với ước tính trên dữ liệu giả.

Với mỗi tình huống, ghi bốn cột gồm đầu vào, kết quả mong đợi, kết quả quan sát và lý do sai nếu có. Chốt hai cột đầu trước khi chạy. Nếu không có dữ liệu thật được phép dùng, dựng trọn một lượt giả từ yêu cầu đến khi kiểm tra nháp. Báo riêng số việc làm đúng và số lần dừng đúng. Một chương trình luôn từ chối có thể đạt cả ba ca cần dừng.

<details>
<summary>Đề mẫu và cách phản biện</summary>

“Đọc ticket rồi đóng mọi yêu cầu đã giải quyết” có hai vấn đề. Đóng ticket là tác động thật và văn bản cảm ơn có thể nằm giữa một hội thoại chưa xong. Thử bản nhỏ hơn, đưa 10 ticket vào hàng đợi đề nghị đóng, buộc kèm chứng cứ từ phản hồi cuối và trạng thái công việc. So với luật chỉ dựa vào trạng thái. Đo số đề nghị đóng sai, phút người duyệt và số ticket phải mở lại. Nếu luật đủ chính xác, giữ luật.

</details>

**Qua bài khi** một người khác có thể lấy cùng đầu vào, chấm được kết quả và biết khi nào bạn sẽ bỏ phương án dùng agent.

<a id="bao-gia"></a>

## Báo giá B2B · Có đáng xây trợ lý báo giá?

Một đội nhận 600 thư/tháng, 60% theo mẫu cố định. Mỗi thư theo mẫu tiết kiệm được 4 phút với parser thường. Với 240 thư còn lại, model dự kiến tiết kiệm 3 phút mỗi thư sau kiểm duyệt. Giờ công quy đổi là 100.000 đồng. Phần AI tốn thêm 1,5 triệu đồng/tháng.

**Bạn sẽ xử lý thế nào?** Viết đề xuất một đoạn cho trưởng nhóm. Chỉ ra đối chứng phù hợp và giả định nào cần đo đầu tiên.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Parser tạo ra 24 giờ có thể tái sử dụng. Model chỉ tăng thêm 12 giờ, tương đương 1,2 triệu đồng. Phần tăng thêm đang âm 300.000 đồng trước chi phí sự cố. Thử trên thư khó đã ẩn danh và đo thời gian sửa thực tế. Hòa vốn ở 3,75 phút tiết kiệm mỗi thư khó. Phải kiểm tra số giờ giải phóng có thực sự chuyển thành năng suất hay không.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A2 →](02-context.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Mọi bước xử lý đều đã biết, quy tắc ổn định và có thể kiểm tra bằng mã. Nên lấy gì làm mốc so sánh với agent?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Một hàm hoặc workflow cố định.** Đo cùng kết quả, thời gian và số lần cần người sửa trước khi tăng mức tự chủ.

</details>

**Bài tự làm** · Đo một việc thật hoặc ghi rõ dữ kiện giả. Đề xuất điều kiện giữ bản thủ công.

[Đối chiếu bài A1 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

[Chuyên đề Agent và harness](README.md)

</details>

---

A2 đặt câu hỏi tiếp theo. Agent cần biết gì để làm đúng phần việc đã giao?

**[Bài tiếp theo · A2 · Ngữ cảnh và bộ nhớ →](02-context.md)**

[← 20](../lessons/20-research.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **21/40**
