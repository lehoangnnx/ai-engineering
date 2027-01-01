# A1 · Quyết định phần việc nên giao cho agent

[Chuyên đề](README.md) · [Tiếp theo → Context](02-context.md)

**Đầu vào** · Biết viết một hàm có test. Nếu chưa quen phân loại văn bản, xem [bài 04](../lessons/04-ml.md).  
**Đầu ra** · Một trang mô tả công việc, đối chứng rẻ nhất và điều kiện dừng. Có thể giải thích vì sao một bước được phép tự chọn hành động trong khi bước khác phải tuân theo code.

## 1. Theo dấu một yêu cầu thật thường gặp

“Chị cần thêm ba tài khoản cho đội kho từ tuần sau. Giá vẫn vậy chứ?”

Một cách triển khai tệ là ánh xạ “thêm ba” thành lệnh ghi ngay. Người nói có thể đang hỏi giá trước, chưa chỉ đúng workspace, chưa nêu ngày cụ thể hay chưa có quyền chi tiêu. Tách thành các quyết định có thể kiểm chứng.

| Câu hỏi | Ai giải? | Bằng chứng cần giữ |
|---|---|---|
| Người dùng đang hỏi giá, yêu cầu thực hiện hay cả hai? | Model đề xuất ý định và trường còn thiếu | Đoạn người dùng nêu nhu cầu, phần cần hỏi lại |
| Đội kho thuộc tổ chức nào? | Dịch vụ danh tính lọc theo phiên đăng nhập, hỏi lại nếu trùng tên | ID nội bộ đã xác thực |
| Giá theo kỳ nào? | Dịch vụ báo giá tính hiệu lực, thuế và đơn vị | Phiên bản và thời hạn báo giá |
| Có đủ điều kiện tăng số chỗ? | Hệ thống kiểm quyền và người có thẩm quyền xác nhận nội dung cụ thể | Đối tượng, số lượng, thời điểm và giá đã duyệt |
| Đã tăng chưa? | Đối chiếu biên nhận từ dịch vụ thực thi | Mã thao tác và trạng thái cuối |

Đích đầu tiên chỉ là **trả được báo giá có căn cứ hoặc hỏi đúng dữ kiện còn thiếu**. Chức năng ghi và hẹn ngày là phạm vi khác. Lab cấp chỗ ở tuần 5 xử lý ví dụ đơn giản hơn, tăng ngay với giá đã duyệt.

## 2. Dùng đúng thuật ngữ để thiết kế

**Model** nhận đầu vào rồi tạo đầu ra. **Tool** là giao diện có thể gọi, như đọc báo giá. **Workflow** có trình tự, nhánh và điểm dừng do chương trình định nghĩa. **Agent** trong chuyên đề là hệ thống cho phép model chọn hành động tiếp theo dựa vào quan sát, có thể lặp đến khi đủ bằng chứng. **Agentic** mô tả mức chủ động của từng phần. Một workflow có thể chứa một bước agent tìm hiểu ngoại lệ. Ranh giới này là quy ước dạy học, tên sản phẩm ngoài thị trường có thể rộng hơn.

**Harness** là lớp phần mềm bao quanh model để cung cấp context, chọn công cụ được thấy, thực thi có giới hạn, lưu tiến độ, kiểm tra kết quả và phản hồi. **Runtime** lo vòng đời chạy, lịch, lưu trạng thái và phục hồi. **Eval harness** dựng môi trường kiểm thử, chạy các ca rồi chấm kết quả. Ba khái niệm có thể dùng chung mã nhưng có trách nhiệm khác nhau.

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

190 phút còn phải bù chi phí API, hạ tầng và sai sót. Với cùng lượng việc, 52 lần làm lại đã khiến lợi ích thời gian âm. Lỗi cấp nhầm tổ chức chặn phát hành dù thời gian tiết kiệm cao.

## 4. Bài nộp

Chọn một việc bạn thực sự lặp lại. Quan sát tối thiểu một lượt từ đầu tới cuối. Ghi người dùng, tần suất, điểm đau, đầu vào tối thiểu, kết quả kiểm chứng được, điều bị cấm, đường lui và mức đầu tư chấp nhận được. Chạy bản thủ công hoặc rule trên 10 ca được phép sử dụng, gồm ba ca nên dừng. Đừng tự gán thời gian quan sát cho dữ liệu giả.

<details>
<summary>Đề mẫu và cách phản biện</summary>

“Đọc ticket rồi đóng mọi yêu cầu đã giải quyết” có hai vấn đề. Đóng ticket là tác động thật và văn bản cảm ơn có thể nằm giữa một hội thoại chưa xong. Thử bản nhỏ hơn, đưa 10 ticket vào hàng đợi đề nghị đóng, buộc kèm chứng cứ từ phản hồi cuối và trạng thái công việc. So với luật chỉ dựa vào trạng thái. Đo số đề nghị đóng sai, phút người duyệt và số ticket phải mở lại. Nếu luật đủ chính xác, giữ luật.

</details>

**Qua bài khi** một người khác có thể lấy cùng đầu vào, chấm được kết quả và biết khi nào bạn sẽ bỏ phương án dùng agent.

**Kiểm tra sau bài** · Đo một việc thật hoặc ghi rõ dữ kiện giả. Đề xuất điều kiện giữ bản thủ công. [Tự ôn A1](../practice/README.md) với lệnh `python3 practice/study.py --topic A1 --quiz` từ gốc repo.
