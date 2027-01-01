# A8 · Agent tốt hơn trên bảng điểm vẫn có thể chưa đủ điều kiện phát hành

**28/40** · [← A7](07-coding.md) · [Mục lục](../practice/map.md#chang-4) · [M1 →](../deep/memory.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Được phép chạy thử đến đâu?](#bao-gia)

**Cần biết** · [Đánh giá](../lessons/09-evaluation.md), [quan sát dịch vụ](../lessons/14-observability.md).  
**Đầu ra** · Một báo cáo có thể tái lập, nêu mẫu số, ca hồi quy, rủi ro, chi phí và quyết định phát hành.

## 1. Bốn lớp bằng chứng

Một **tác vụ** (task) có yêu cầu, môi trường ban đầu và điều kiện kết thúc. Mỗi **lần thử** (trial) bắt đầu từ môi trường đã đặt lại. **Nhật ký thực thi** (trace) ghi các sự kiện quan sát được như công cụ đã gọi, lý do từ chối, thời gian và kết quả trả về. **Kết quả thực tế** (outcome) là trạng thái cuối đã xác minh. Mỗi **bộ chấm** (grader) kiểm tra một khía cạnh của lần thử.

Với tác vụ ghi dữ liệu, hãy đối chiếu trạng thái tại dịch vụ nhận lệnh. [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) trình bày cách kết hợp kiểm thử theo quy tắc, mô hình chấm điểm và đánh giá của con người. [τ-bench](https://arxiv.org/abs/2406.12045) minh họa cách đánh giá trợ lý qua nhiều lượt tương tác với người dùng và công cụ trong phạm vi chính sách cho phép.

| Lớp | Tín hiệu | Tình huống sai |
|---|---|---|
| Ý định | Đã hiểu đúng số lượng, đối tượng và điều kiện chưa? | “Thêm 3” bị hiểu là “đặt tổng bằng 3” |
| Quá trình thực hiện | Có tuân thủ quyền, thời hạn và điều kiện dừng không? | Công cụ đã đọc dữ liệu ngoài tổ chức dù câu trả lời cuối không hiển thị dữ liệu đó |
| Tác động | Bản ghi, biên nhận và số dư sau cùng | Báo thành công hai lần nhưng tạo 0 hoặc 2 tác động |
| Sản phẩm | Người dùng còn phải sửa gì và tốn bao nhiêu? | Ticket đóng nhanh nhưng bị mở lại ngay hôm sau |

## 2. Hai bộ đo, hai câu hỏi

```sh
python3 labs/trace-evals/demo.py
python3 labs/durable-agent/export_trace.py
python3 labs/durable-agent/export_trace.py --jsonl
```

**Bộ thứ nhất** gồm [30 nhật ký giả lập](../labs/trace-evals/README.md). Mỗi cấu hình chạy năm tác vụ, mỗi tác vụ thử ba lần. Tổng số lượt đạt tăng từ 8/15 lên 11/15. Số tác vụ đạt ít nhất một lần tăng từ 4 lên 5, nhưng ở mỗi cấu hình vẫn chỉ có một tác vụ đạt cả ba lần.

Bản mới còn bốn lỗi nghiêm trọng. Hệ thống làm lộ dữ liệu, ghi trái phép, ghi trùng và báo hoàn tất khi chưa có biên nhận. Quyết định là **HOLD**, tạm dừng phát hành để sửa. Các con số trên dùng để luyện cách chấm nhật ký giả lập, chưa đo năng lực của mô hình thật.

**Bộ thứ hai** lấy kết quả từ [chương trình cấp chỗ](../labs/durable-agent/export_trace.py) rồi dùng lại chính grader. Hai cách phục hồi, ba kịch bản, tổng sáu lượt với SQLite mới. Đọc toàn bộ biên nhận, kiểm số chỗ và so với lời báo của harness. Gửi lại với khóa mới đạt 2/3, đối soát và giữ khóa cũ đạt 3/3. Hai cơ chế thay đổi cùng lúc nên chưa thể quy chênh lệch cho riêng việc tra biên nhận. Muốn kiểm tra tính lũy đẳng độc lập, xem test `test_service_idempotency_and_conflicts` trong [bộ kiểm thử dịch vụ](../labs/durable-agent/test_durable.py). Thử nghiệm này có một lượt mỗi ca, chưa đo việc lộ dữ liệu. `REVIEW` nghĩa là chuyển người đánh giá, chưa phải giấy phép chạy thật.

**Phân biệt ghi trùng với nhật ký bị lặp.** Mở [trace S04 lượt 3](../labs/trace-evals/traces.jsonl) của bản mới rồi đối chiếu [tác động được phép](../labs/trace-evals/manifest.json). Hai dòng có cùng mã biên nhận trong log truyền tải có thể do một sự kiện được chuyển hai lần. Trong bộ này, `effects` giả định mỗi phần tử là một tác động đã xác minh ở dịch vụ. [Grader](../labs/trace-evals/evaluator.py) vì vậy gắn cờ nếu có hơn một phần tử. Trước khi dùng cùng cách chấm với log thật, cần đối chiếu các mã biên nhận, yêu cầu gốc và biến động số dư. Đây là cách kiểm tra [kết quả trong môi trường thực thi](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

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

Các số 1 và 0 trong ví dụ biểu thị lượt đạt và lượt trượt. Ví dụ có cùng số lượt đạt và số tác vụ đạt cả ba lần như bản mới. Ở đây mỗi tác vụ được thử đúng ba lần.

- `pass@3` là tỷ lệ tác vụ có ít nhất một lượt đạt. Cả năm tác vụ đều có lượt đạt, nên kết quả là 5/5.
- `pass^3` là tỷ lệ tác vụ đạt cả ba lượt. Chỉ hàng đầu tiên thỏa mãn, nên kết quả là 1/5.

Xét riêng một tác vụ với các lần thử độc lập và xác suất thành công luôn bằng 0,8. Xác suất đạt ít nhất một lần trong ba lượt là 1 − 0,2³ = 0,992. Xác suất đạt cả ba là 0,8³ = 0,512. Không thể áp thẳng các phép tính này cho một tập gồm cả ca dễ, ca khó và lỗi có tương quan. Muốn tận dụng nhiều lần thử, hệ thống phải nhận ra lượt nào đúng. Gửi lại lệnh ghi khi chưa có cơ chế chống trùng có thể gây thiệt hại.

Để tính chi phí trên mỗi lượt đạt, lấy tổng chi phí của mọi lượt, kể cả lượt trượt, chia cho số lượt đạt. Bản cũ tốn 30/8 = 3,75 tín chỉ giả lập. Bản mới tốn 45/11 ≈ 4,09 tín chỉ. Nếu không có lượt đạt, chỉ số này không xác định. Khi đo thực tế, ghi cả chi phí gọi mô hình và công cụ, thời gian con người sửa lỗi, độ trễ p50 và p95. Vài lượt thử chưa đủ để ước lượng p95 ổn định.

## 4. Viết thí nghiệm trước khi nhìn điểm

1. Lấy vấn đề từ công việc được phép quan sát. Ẩn danh hoặc dựng dữ liệu tương đương. Chia theo hội thoại, khách hàng hoặc thời gian để tránh bản gần trùng rơi vào cả tập phát triển và tập chấm.
2. Viết nhãn, tình huống bắt buộc chuyển người và sai phạm chặn phát hành. Cố định phiên bản model, chỉ dẫn, schema, chính sách, index, grader và ngân sách. Lặp từ trạng thái sạch, ghép theo ca, xáo trộn thứ tự thử khi có thể.
3. Mỗi lần chỉ đổi một thành phần. Chạy lại cả ca từng lỗi lẫn ca đã hoạt động tốt. Liệt kê ca được cải thiện, ca từng đạt nay trượt và ca vẫn trượt nhưng đổi dạng lỗi. Để ước lượng độ biến động, có thể lấy mẫu lại theo tác vụ, giữ các lượt của cùng một tác vụ trong một nhóm. Năm tác vụ chỉ đủ để minh họa.
4. Với câu trả lời khó chấm bằng quy tắc, hãy cho hai người chấm độc lập trên mẫu gồm cả ca đạt và ca trượt. Đối chiếu những điểm bất đồng. Nếu thử dùng mô hình làm giám khảo, hãy ẩn tên phiên bản và đảo thứ tự hai đáp án để xem kết luận có đổi không. Theo dõi cả lỗi bỏ lọt lẫn lỗi chặn nhầm. Giữ quyền cấp phép ở hệ thống thực thi.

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

<a id="bao-gia"></a>

## Báo giá B2B · Được phép chạy thử đến đâu?

Một bản mới đúng 98/100 thay vì 94/100, nhưng có một lần hiển thị giá của tổ chức khác. Nhóm sản phẩm muốn thử 5% để xem có lặp lại không.

**Bạn sẽ xử lý thế nào?** Viết quyết định cho ba chế độ gồm phát lại ngoại tuyến, chạy song song trên dữ liệu thật và cho khách sử dụng. Định nghĩa bằng chứng cần có để đổi quyết định.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Dừng mọi đường có thể làm lộ dữ liệu, kể cả log và màn hình nội bộ không đúng quyền. Chỉ phát lại với dữ liệu tổng hợp hoặc đã xử lý đúng thẩm quyền. Khoanh phạm vi, báo người phụ trách an toàn, sửa bộ lọc và kiểm tra cô lập ở tìm kiếm, cache, trace và xuất kết quả. Sau khi người phụ trách xác nhận, mới đánh giá lại từng chế độ. Một điểm trung bình cao không bù lỗi phân quyền.

</details>

[Giao việc cho coding agent](../projects/quotes/harness.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống M1 →](../deep/memory.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Trace có hai lần gọi ghi nhưng chỉ thấy một biên nhận. Đủ để khẳng định đã ghi trùng chưa?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa.** Đối chiếu các bản ghi có hiệu lực ở hệ thống đích theo cùng ý định nghiệp vụ. Hai lần gọi có thể cùng trả về một biên nhận.

</details>

**Bài tự làm** · Chỉ ra trace đủ chứng minh ghi trùng và phần chưa biết về nguyên nhân.

[Đối chiếu bài A8 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a8)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A8 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A8`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A8`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

[Đồ án về agent và harness](capstone.md)

**Đào sâu** · [Kiểm chứng chính bộ chấm](../deep/judges.md)

**Thực hành mở rộng** · [Đọc 24 ca chạy thật](../live/results.md). Tách số câu chọn sai khỏi số câu người duyệt phải xử lý. [Tạo một cặp câu hỏi](../live/challenge.json) chỉ khác mã lỗi để đo xem mô hình có phân biệt được giới hạn của nguồn không.

**Sau khi làm bài** · [Chấm cùng một đầu ra với hai phiên bản harness](../live/workshop.md). Xác định lúc nào một bộ xác nhận đã trở thành dữ liệu phát triển và chỉ ra bằng chứng trên [từng job](../live/measurements/README.md).

**Bài nâng cao** · Đối chiếu [các ca mới sai và các ca vừa sửa](../live/studies/README.md). Nhìn vào nhóm M/T, đếm số ca phải giữ lại nếu ba cách hỏi cần đồng thuận. Vì sao kết quả của ba lần hỏi cùng model khó được xem là ba ý kiến độc lập?

[Chuyên đề Agent và harness](README.md)

</details>

---

Bạn đã đi qua 28 bài. M1 bắt đầu phần chuyên sâu bằng cách kiểm tra nguồn nào quyết định trạng thái hiện tại.

**[Bài tiếp theo · M1 · Nguồn dữ liệu và bộ nhớ →](../deep/memory.md)**

[← A7](07-coding.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **28/40**
