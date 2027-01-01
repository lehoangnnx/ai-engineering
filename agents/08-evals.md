# A8 · Agent tốt hơn trên bảng điểm vẫn có thể chưa đủ điều kiện phát hành

[← Coding harness](07-coding.md) · [Chuyên đề](README.md) · [Đồ án →](capstone.md)

**Cần biết** · [Đánh giá](../lessons/09-evaluation.md), [quan sát dịch vụ](../lessons/14-observability.md).  
**Đầu ra** · Một báo cáo có thể tái lập, nêu mẫu số, ca hồi quy, rủi ro, chi phí và quyết định phát hành.

## 1. Bốn lớp bằng chứng

Một **task** mô tả yêu cầu, môi trường ban đầu và điều kiện kết thúc. Một **trial** là một lần thử từ trạng thái ban đầu độc lập. **Trace** ghi các sự kiện có thể quan sát như công cụ, lý do từ chối, thời gian và kết quả. **Outcome** là trạng thái cuối đã xác minh. **Grader** chấm một khía cạnh của trial. Với yêu cầu ghi dữ liệu, ưu tiên kiểm tra trạng thái từ dịch vụ nhận lệnh. [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) trình bày cách kết hợp kiểm thử xác định, model chấm và người đánh giá. [τ-bench](https://arxiv.org/abs/2406.12045) minh họa bài nhiều lượt có công cụ, người dùng và chính sách.

| Lớp | Tín hiệu | Tình huống sai |
|---|---|---|
| Ý định | Đã hiểu đúng số lượng, đối tượng và điều kiện chưa? | “Thêm 3” bị hiểu là “đặt tổng bằng 3” |
| Đường chạy | Đúng quyền, đúng thời hạn, có dừng không? | Tool đọc được dữ liệu ngoài tổ chức dù câu trả lời cuối đã ẩn |
| Tác động | Bản ghi, biên nhận và số dư sau cùng | Báo thành công hai lần nhưng tạo 0 hoặc 2 tác động |
| Sản phẩm | Người dùng còn phải sửa gì và tốn bao nhiêu? | Ticket đóng nhanh nhưng bị mở lại ngay hôm sau |

## 2. Hai bộ đo, hai câu hỏi

```sh
python3 labs/trace-evals/demo.py
python3 labs/durable-agent/export_trace.py
python3 labs/durable-agent/export_trace.py --jsonl
```

**Bộ thứ nhất** gồm [30 trace tự dựng](../labs/trace-evals/README.md) để học cách chấm. Năm việc, mỗi việc ba lượt cho mỗi cấu hình. Kết quả đạt tăng từ 8/15 lên 11/15. Trong năm việc, số việc đạt ít nhất một lần tăng từ 4 lên 5, còn số việc đạt cả ba lần vẫn là 1. Bản mới có lộ dữ liệu, ghi trái phép, ghi trùng và báo hoàn tất thiếu biên nhận. Quyết định của bài là **HOLD**, dừng phát hành để sửa. Đây không phải bảng điểm model.

**Bộ thứ hai** lấy kết quả từ [chương trình cấp chỗ](../labs/durable-agent/export_trace.py) rồi dùng lại chính grader. Hai cách phục hồi, ba kịch bản, tổng sáu lượt với SQLite mới. Đọc toàn bộ biên nhận, kiểm số chỗ và so với lời báo của harness. Gửi lại với khóa mới đạt 2/3, đối soát và giữ khóa cũ đạt 3/3. Hai cơ chế thay đổi cùng lúc nên chưa thể quy chênh lệch cho riêng việc tra biên nhận. Muốn kiểm tra tính lũy đẳng độc lập, xem test `test_service_idempotency_and_conflicts` trong [bộ kiểm thử dịch vụ](../labs/durable-agent/test_durable.py). Thử nghiệm này có một lượt mỗi ca, chưa đo việc lộ dữ liệu. `REVIEW` nghĩa là chuyển người đánh giá, chưa phải giấy phép chạy thật.

## 3. Chọn chỉ số theo trải nghiệm người dùng

```python
outcomes = [[1, 1, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1], [1, 1, 0]]
assert len({len(row) for row in outcomes}) == 1
successes = sum(map(sum, outcomes))
at_least_one = sum(any(row) for row in outcomes)
every_time = sum(all(row) for row in outcomes)
assert (successes, at_least_one, every_time) == (11, 5, 1)
print("Cost per success", round(45 / successes, 2))
```

Bảng nhị phân minh họa có cùng số đếm tổng với bản mới. `pass@3` thực nghiệm là số ca có ít nhất một lượt đạt chia tổng ca. `pass^3` yêu cầu cả ba lượt đều đạt. Khi mỗi lần thử độc lập, xác suất thành công cố định là 0,8, xác suất đạt ít nhất một trong ba là 1 − 0,2³ = 0,992 và cả ba là 0,8³ = 0,512. Không áp giả định này cho một tập có ca dễ, ca khó và lỗi tương quan. Phải có cách nhận ra lần nào đúng mới tận dụng được nhiều lần thử. Thử lại thao tác ghi thiếu chống trùng có thể gây thiệt hại.

Tính chi phí một lượt đạt bằng tổng chi phí mọi lượt, kể cả lỗi, chia số lượt đạt. 30/8 = 3,75 còn 45/11 ≈ 4,09 tín chỉ giả lập. Nếu không có lượt đạt, báo không xác định. Khi đo thật, ghi cả tiền model, công cụ, thời gian người sửa, độ trễ p50 và p95. Không suy ra p95 ổn định từ vài lượt.

## 4. Viết thí nghiệm trước khi nhìn điểm

1. Lấy vấn đề từ công việc được phép quan sát. Ẩn danh hoặc dựng dữ liệu tương đương. Chia theo hội thoại, khách hàng hoặc thời gian để tránh bản gần trùng rơi vào cả tập phát triển và tập chấm.
2. Viết nhãn, tình huống bắt buộc chuyển người và sai phạm chặn phát hành. Cố định phiên bản model, chỉ dẫn, schema, chính sách, index, grader và ngân sách. Lặp từ trạng thái sạch, ghép theo ca, xáo trộn thứ tự thử khi có thể.
3. Đổi một thành phần mỗi lần. Chạy lại lỗi cũ và tác vụ đang hoạt động tốt. Báo từng ca tiến bộ, lùi và đổi dạng lỗi. Khi ước lượng biến động, lấy mẫu lại theo ca, giữ các lượt của cùng ca cạnh nhau. Năm ca chỉ đủ minh họa.
4. Với câu trả lời khó chấm bằng code, cho hai người chấm độc lập trên mẫu có cả ca đạt và ca lỗi. Xử lý bất đồng, thử judge ẩn tên phiên bản và đổi thứ tự đáp án. Theo dõi cả lỗi bỏ lọt và lỗi chặn nhầm. Không để judge cấp quyền thay hệ thống.

## 5. Từ dữ liệu ngoại tuyến đến vận hành

- Chạy song song ở chế độ chỉ đọc hoặc thay công cụ ghi bằng bộ giả lập. Kiểm tra chính sách dữ liệu trước khi đưa thông tin thật vào hệ thống. Chỉ quan sát không đo được toàn bộ tác động thật.
- Thử trên phạm vi nhỏ được cho phép, có người duyệt và cơ chế tắt quyền ghi. Theo dõi tỷ lệ chuyển người, lỗi theo tenant, chi phí trên việc giải quyết được, lượt mở lại, độ trễ và tác động ngoài dự kiến. Chốt trước điều kiện ngừng.
- Khi có dấu hiệu ghi sai, khóa đường ghi mới, giữ biên nhận cần cho đối soát, tìm tác vụ đang chờ và xác định phạm vi. Quay lại phiên bản an toàn của cả code, prompt, index và policy. Không tự phát lại hàng đợi. Thay phiên bản không hoàn tác giao dịch cũ.

<details>
<summary>Bài kiểm tra cuối. Nếu S03 vẫn đúng 2/3 thì có thể bỏ qua chứ?</summary>

Không. Một timeout ở bản cũ đã biến thành ghi thiếu phê duyệt ở bản mới. Tổng điểm không đổi nhưng hậu quả thay đổi. Đọc trace S03 lượt 2, đặt giả thuyết về bước thiếu kiểm tra và nêu dữ liệu cần ghi bổ sung. Trace ở đây chứng minh có tác động bị cấm nhưng chưa cho biết chính xác đoạn code nào gây ra lỗi. Cần sự kiện kiểm quyền, phiên bản phê duyệt và mã thao tác để khoanh vùng. Thêm ca hồi quy, đánh giá lại cả tập và ghi người chịu trách nhiệm mở lại quyền ghi.

</details>

**Qua bài khi** chỉ ra bằng chứng từ môi trường, tính lại được mẫu số và viết quyết định giữ hay hoãn bằng ngôn ngữ mà người vận hành hiểu. Dùng [mẫu báo cáo](../projects/experiment.md).

**Bảy ngày sau** · Đóng lời giải cũ, làm [bài kiểm tra phát hành agent xuất báo cáo](../practice/release/README.md). Lưu điểm đầu và một ví dụ bạn đã bỏ sót.

**Kiểm tra sau bài** · Chỉ ra trace đủ chứng minh ghi trùng và phần chưa biết về nguyên nhân. [Tự ôn A8](../practice/README.md) với lệnh `python3 practice/study.py --topic A8 --quiz` từ gốc repo.
