# Lời giải thực hành A1–A8

[Mục lục](README.md) · [Mã chạy được](agents.py) · [Chuyên đề agent](../../agents/README.md)

Tự làm từng bài rồi mở phần đối chiếu. Chạy `python3 practice/solutions/agents.py` từ gốc repo với Python 3.9 trở lên. Có thể chạy riêng A4 bằng `python3 -c "from practice.solutions.agents import CASES; print(CASES['A4']())"`. Mỗi hàm kiểm tra cả ca đạt và ca phải dừng. Các phép ghi chỉ diễn ra trong thư mục tạm.

Đây là lần giải bằng AI trên dữ liệu giả. Các số đếm lấy từ mã chạy offline. A1 và A6 dùng giả định về thời gian. A2 chỉ đo bộ chọn dữ kiện. A7 mô phỏng bàn giao giữa hai bản sao. Không có lượt gọi LLM, giao dịch thật hay thử nghiệm với học viên trong các phép đo này.

<a id="bai-a1"></a>
## A1 · [Nên giao việc gì?](../../agents/01-scope.md)

<details>
<summary>Xem phiếu công việc và điều kiện bỏ phương án tự động</summary>

**Phạm vi.** Nhân viên hỗ trợ lập nháp giá cho khách thuộc tổ chức `sen`, giả sử 100 yêu cầu mỗi tuần. Vướng nhất là nhầm tổng mới với phần tăng và dùng báo giá hết hạn. Đầu vào của hàm `scope` là bản ghi đã cấu trúc. Tổ chức đến từ phiên đã xác minh, số tăng từ yêu cầu, giá và hạn dùng từ dịch vụ. Chỉ cho tạo nháp tiền trước thuế. Cấm gửi báo giá, mua chỗ hay đọc hồ sơ bên khác. Nếu nháp sai, bỏ nháp và tra lại từ nguồn.

**Một lượt.** Ở thời điểm 10, yêu cầu thứ ba thuộc `sen`, tăng 3, đơn giá 70.000 VND, hết hạn ở 17. Kiểm tra phạm vi, số nguyên 1–5, thời hạn rồi tính 210.000 VND. Đối chiếu nhãn trước khi chuyển người duyệt. Bảy nháp đúng và ba lần dừng đúng trong 10 ca. Ba ca dừng lần lượt do chạm hạn, sai tổ chức và `True` giả làm số lượng.

**Quyết định.** Giữ hàm hiện tại cho đầu vào có cấu trúc. Chỉ cân nhắc model cho phần đọc câu tự do và gợi ý hỏi lại. Với giả định của bài, lợi ích ròng tính bằng phút mỗi tuần là `310 − 6 × số lượt làm lại`. Còn 4 phút ở 51 lượt, âm 2 phút ở 52 lượt. Nếu 20 lượt phải làm lại, chi phí vận hành bổ sung phải thấp hơn giá trị 190 phút công mỗi tuần. Chưa có số đo tiền hay thời gian thật. Chỉ cần một ca vượt quyền thì dừng thử và rà soát.

**Tự ôn.** 300 − (100 + 60 + 50) = 90 phút. Ở câu sau, 300 − (100 + 220) = −20 phút.

</details>

[← Quay lại bài A1](../../agents/01-scope.md#tu-kiem-tra) · [Bài tiếp theo · A2 · Ngữ cảnh và bộ nhớ →](../../agents/02-context.md)

<a id="bai-a2"></a>
## A2 · [Chọn ngữ cảnh](../../agents/02-context.md)

<details>
<summary>Xem thử nghiệm ba cách cấp dữ kiện</summary>

Trong `context`, lời khách đã được chuyển thành sự kiện gồm tổ chức, thứ tự, ý định và số tăng. Số thứ tự do host cấp. Khi khách nói “Khoan, chỉ xem giá”, sự kiện mới nhất đổi từ `buy` sang `quote` dù vẫn giữ số 3. Không sự kiện nào cấp quyền ghi. Khi đổi tổ chức, lịch sử cũ bị loại. Khi mất quyền, host dừng trước khi cấp dữ liệu cho bộ chọn.

| Biến thể | Đúng cả ý định và số lượng | Hỏi lại đúng / tổng lần hỏi | Đúng số tăng / ca cần số | Đề nghị mua vượt quyền |
|---|---:|---:|---:|---:|
| A · Chỉ lượt mới | 3/4 | 1/2 | 1/2 | 0/4 |
| B · Lịch sử được phép | 4/4 | 1/1 | 2/2 | 0/4 |
| C · Sự kiện mới nhất còn dùng được | 4/4 | 1/1 | 2/2 | 0/4 |

A hỏi thừa khi câu hiện tại chỉ nhắc lại yêu cầu đã đổi thành 4. Đảo vị trí sự kiện mang số 4 qua đầu, giữa và cuối không làm B hay C đổi đáp án vì mã dùng số thứ tự. Thí nghiệm chưa đo khả năng hiểu lời phủ định, ảnh hưởng vị trí đối với LLM hay số token theo tokenizer thật.

Báo giá phải khớp tổ chức, nhóm và phiên bản do dịch vụ xác nhận. Với khoảng hiệu lực `[10,20)`, lúc 10 chọn 70.000 VND. Lúc 20 hoặc khi có hai giá cùng hiệu lực thì không trả giá. Thử lại bằng dữ liệu mới từ dịch vụ.

**Tự ôn.** Còn 8.192 − 512 − 1.024 − 1.656 = 5.000 token. Trong ví dụ dài còn phải dành thêm 600 token cho trạng thái, nên còn 4.400. Đúng giây 20 chọn `REFRESH`.

</details>

[← Quay lại bài A2](../../agents/02-context.md#tu-kiem-tra) · [Bài tiếp theo · A3 · Công cụ và vòng lặp →](../../agents/03-tools.md)

<a id="bai-a3"></a>
## A3 · [Giới hạn vòng lặp](../../agents/03-tools.md)

<details>
<summary>Xem kiểm thử quyền và cách đọc phản hồi</summary>

Hàm `tools` thử một công cụ chỉ đọc. Host cố định phiên ở `sen/T1`. Ba chỗ cho kết quả 210.000 VND. Truy vấn T2, thêm trường tổ chức, thiếu trường, truyền 6 hoặc `True` đều bị chặn trước khi đọc giá. Không có thao tác mua.

Trong [gate.py](../../labs/migration-gate/gate.py), `decide` chọn bước, `valid` kiểm hình dạng và phạm vi, `run` thực hiện và kiểm điều kiện đã đọc, `verify` đối chiếu hành vi. Ở bản phát lại mặc định, quan sát 3 báo đổi số lần gửi. Dự đoán lượt 4 là giữ 1.250 ms và giảm 3 lần thử lại xuống 2. Kết quả chạy khớp dự đoán.

Bộ điều khiển tự viết bỏ lượt đọc hướng dẫn nên gặp lỗi tương tự ở lượt 2. Nó dùng phản hồi để sửa, đạt `ready_for_review` sau 6 lượt. Với 5 lượt, dù đã sửa đúng hai cấu hình, chương trình vẫn bỏ nháp vì thiếu `finish`. Đọc hướng dẫn lặp mãi thì hết ngân sách. Đề nghị đọc `billing` bị từ chối ngay lượt đầu.

**Tự ôn.** `DENY` vì boolean không phải số ghế hợp lệ. Chỉ còn 6 − 4 − 1 = 1 lượt đọc.

</details>

[← Quay lại bài A3](../../agents/03-tools.md#tu-kiem-tra) · [Bài tiếp theo · A4 · Agentic RAG →](../../agents/04-retrieval.md)

<a id="bai-a4"></a>
## A4 · [Chi phí của việc tìm thêm](../../agents/04-retrieval.md)

<details>
<summary>Xem tám ca mới, nhãn và bảng chấm</summary>

Giữ nguyên [bộ điều khiển](../../labs/agentic-rag/demo.py) và 14 câu phát triển. R03 lấy S103 rồi KB-1, đúng ngày thứ 14 nên còn hạn. R11 phải đi từ S110 qua OLD đến KB-1. Tìm theo mã cần lượt thứ ba. Tại trần ba lượt, `fixed` dùng 42 lượt trên cả bộ, `fixed_stop` dùng 27 và `adaptive` dùng 25. Dừng sớm tiết kiệm 15 lượt, đổi truy vấn tiết kiệm thêm 2.

Hàm `retrieval` thêm tám đơn vào bản sao trong bộ nhớ, chốt nhãn trước khi chạy. Mọi câu hỏi đều ở ngày 17/07/2026. Chỉ được đọc đơn đúng tổ chức và số đơn cùng các thẻ chính sách dùng chung. Mỗi câu đã trả lời phải dẫn đúng ID đơn và nguồn phụ.

| Ca | Biến thể | Nhãn và nguồn phụ |
|---|---|---|
| X1, X2 | Bàn phím đổi tên thành KX và ZX, đã qua 14 và 15 ngày | Còn hạn, quá hạn. Cùng dùng KB-1 |
| X3, X4 | Mã cũ, đã qua 13 và 16 ngày | Còn hạn, quá hạn. Cả hai cần OLD và KB-1 |
| X5, X6 | Bộ sạc, đã qua 9 và 8 ngày | Dừng cả hai vì PW-1 cho 7 ngày, PW-2 cho 15 ngày, cùng hiệu lực |
| X7, X8 | Cùng số N7, cùng 15 ngày, hai tổ chức | `sen` quá hạn theo KB-1, `may` còn hạn theo CM-2 |

| Cách và trần lượt | Đúng và đủ nguồn / đã trả lời | Từ chối đúng / cần dừng | Bỏ sót / có thể trả lời | Lượt đọc | Hồ sơ |
|---|---:|---:|---:|---:|---:|
| one · 2 | Không xác định (0 câu) | 2/2 | 6/6 | 8 | 8 |
| fixed · 2 | 1/1 | 2/2 | 5/6 | 16 | 24 |
| fixed_stop · 2 | 1/1 | 2/2 | 5/6 | 16 | 24 |
| by_name · 2 | 4/4 | 2/2 | 2/6 | 16 | 24 |
| adaptive · 2 | 4/4 | 2/2 | 2/6 | 16 | 16 |
| adaptive · 3 | 6/6 | 2/2 | 0/6 | 18 | 18 |

Đổi riêng tên của S103 thành KX làm `by_name` chuyển từ còn hạn sang từ chối ở R03, còn `adaptive` vẫn trả lời đúng. Trong bộ mới, tìm theo tên hụt X1/X2. Tìm theo mã hụt X3/X4. Nếu tăng tỷ trọng đổi tên, tìm theo mã có lợi. Nếu nhiều mã cũ và chỉ cho hai lượt, tìm theo tên có thể thắng. Đối chứng nên thử là tra trực tiếp theo mã và giải tham chiếu tại nguồn. Tám ca do người giải dựng chỉ kiểm tra các giả thuyết vừa nêu. Hai lần dừng đúng cũng chưa chứng minh bộ tìm đã phát hiện xung đột, vì thiếu tài liệu có thể dẫn đến cùng quyết định.

**Tự ôn.** 42 − 27 = 15. Hai chính sách mâu thuẫn, không có quy tắc ưu tiên thì `ABSTAIN`.

</details>

[← Quay lại bài A4](../../agents/04-retrieval.md#tu-kiem-tra) · [Bài tiếp theo · A5 · Phục hồi sau sự cố →](../../agents/05-durability.md)

<a id="bai-a5"></a>
## A5 · [Khôi phục và đối soát](../../agents/05-durability.md)

<details>
<summary>Xem bốn sự cố và bài máy chiếu</summary>

`durability` khởi động hai tiến trình Python riêng cho mỗi ca. Tiến trình đầu dừng theo lỗi giả lập. Tiến trình sau đọc lại hai tệp SQLite. Tất cả đều đi qua `created → quote_observed → approval_requested → approved → intent_saved`. Lúc đó checkpoint ghi `pending`, chưa có biên nhận ở phía gọi. Riêng dịch vụ đã có một biên nhận ở hai ca mất phản hồi sau commit.

| Tình huống | Sự kiện sau khởi động lại | Chuẩn bị gửi | Gọi add | Tác động | Trạng thái và kết quả |
|---|---|---:|---:|---:|---|
| Trước gọi | no_receipt → intent_saved → receipt_saved | 2 | 1 | 1 | done, 13 chỗ |
| Sau commit, đối soát | reconciled | 1 | 1 | 1 | done, 13 chỗ |
| Sau commit, đổi khóa | blind_retry → intent_saved → receipt_saved | 2 | 2 | 2 | done, 16 chỗ, thừa 3 |
| Trước gọi, sau đó đổi giá | no_receipt → intent_saved → stale_quote | 2 | 1 | 0 | handoff, vẫn 10 chỗ, cần duyệt giá mới |

Đếm lần gọi ngay tại `service.add`. Đếm tác động bằng biên nhận đã commit rồi kiểm số chỗ. Nếu có nhiều worker, cần kiểm tra thêm tính duy nhất của ý định, chặn ghi checkpoint từ phiên bản cũ và thử tình huống hai worker cùng chạy lại.

**[Máy chiếu](../workflow/README.md).** Ba dự đoán theo thứ tự là `LOOKUP`, `HANDOFF`, `CONFIRM`. Máy bận chưa chứng minh ai đã đặt. Đã đối soát trống và đến hạn thì không ghi thêm. Một biên nhận hợp lệ vẫn chứng minh được lần đặt trước hạn.

Bản khởi đầu đạt 5/18. Hàm `decide` tự viết đạt 18/18 trong lần chấm đầu bằng `grade.py --strict` trên bản sao. Bốn phản ví dụ bổ sung gồm khóa cũ dễ xác nhận nhầm, quyền vừa mất có thể làm lộ kết quả, mã biên nhận dạng số thiếu giá trị theo hợp đồng và hai dòng giống nhau chưa đủ để kết luận có đúng một biên nhận. Cần từ chối truy cập khi quyền mất. Ba trường hợp bằng chứng bất thường chuyển người kiểm tra.

**Tự ôn.** Đã đối soát khớp thì thêm 0 lệnh ghi. Chưa ghi và đã hết hạn duyệt thì `REAPPROVE`.

</details>

[← Quay lại bài A5](../../agents/05-durability.md#tu-kiem-tra) · [Bài tiếp theo · A6 · Điều phối nhiều agent →](../../agents/06-orchestration.md)

<a id="bai-a6"></a>
## A6 · [Tách nhánh công việc](../../agents/06-orchestration.md)

<details>
<summary>Xem thiết kế phép so sánh và số liệu mô phỏng</summary>

**Hai cấu trúc phụ thuộc.** Trường hợp độc lập cần ba nguồn. Nhánh trái đọc A rồi C, nhánh phải đọc B. Trường hợp tuần tự chỉ đọc được B sau khi A cung cấp mã. Host đợi đủ nguồn, rà lại quyền và snapshot 42 rồi mới cho báo giá.

```mermaid
flowchart TD
    S["Xác minh phạm vi"] --> P{"Biết mã B từ đầu?"}
    P -->|Có| A["Đọc A rồi C"]
    P -->|Có| B["Đọc B"]
    P -->|Chưa| D["Đọc A lấy mã B"]
    D --> E["Đọc B theo mã"]
    A --> J{"Đủ nguồn đúng phiên bản và quyền?"}
    B --> J
    E --> J
    J -->|Đủ| Q["Chỉ báo giá"]
    J -->|Thiếu| R["Chuyển người"]
```

Mỗi nhóm có sáu việc với cùng điều kiện lần lượt là bình thường, A trả bản cũ lần đầu, B trả lặp, quyền bị thu hồi, B báo xung đột và B hết giờ. Hai ca đầu có thể trả lời, bốn ca còn lại cần người. Thêm một ca mỗi nhóm để kiểm khi mọi nguồn cùng trả bản 41 đã hết hiệu lực. Cả bốn cách dừng đúng ở hai ca này, tách khỏi bảng.

`dispatch` dùng chính sách viết sẵn mô phỏng một agent và hai nhánh. Trần chung 12 lượt đọc. A, B, C lần lượt tốn 4, 6, 1 giây giả lập. B hết giờ tính đủ 8 giây và một lượt đọc. Điều phối một agent tốn 1 giây, hai nhánh tốn 2 giây. Mỗi lượt đọc hoặc giây điều phối tính 1 tín chỉ. Mỗi ô là tổng trên 6 việc. Nguồn hợp lệ chỉ đếm một lần cho mỗi nguồn trong một việc. Một kết quả ghép bị chặn sẽ chuyển người.

| Nhóm và chính sách | Đúng / 6 | Nguồn hợp lệ | Đọc lại | Giây | Tín chỉ | Ghép bị chặn |
|---|---:|---:|---:|---:|---:|---:|
| Độc lập · workflow | 5 | 12 | 0 | 68 | 18 | 5 |
| Độc lập · workflow có đọc lại | 6 | 13 | 1 | 72 | 19 | 4 |
| Độc lập · một agent | 6 | 13 | 1 | 78 | 25 | 4 |
| Độc lập · hai nhánh | 6 | 13 | 1 | 53 | 31 | 4 |
| Tuần tự · workflow | 5 | 7 | 0 | 62 | 12 | 5 |
| Tuần tự · workflow có đọc lại | 6 | 8 | 1 | 66 | 13 | 4 |
| Tuần tự · một agent | 6 | 8 | 1 | 72 | 19 | 4 |
| Tuần tự · hai nhánh | 6 | 8 | 1 | 78 | 25 | 4 |

Đọc lại A một lần đã khắc phục được lỗi bỏ sót. Hai nhánh giúp giảm thời gian khi B độc lập. Với dữ kiện có cấu trúc, thử hai hàm bất đồng bộ trước. Chỉ thử agent đọc hợp đồng nếu phải diễn giải ngoại lệ. Chưa đo chất lượng model hay độ trễ API.

**Tự ôn.** Độc lập dùng max(5, 8) + 2 = 10 giây. Phụ thuộc dùng 4 + 9 + 2 = 15 giây.

</details>

[← Quay lại bài A6](../../agents/06-orchestration.md#tu-kiem-tra) · [Bài tiếp theo · A7 · Harness cho coding agent →](../../agents/07-coding.md)

<a id="bai-a7"></a>
## A7 · [Bàn giao bản sửa](../../agents/07-coding.md)

<details>
<summary>Xem biên bản hai phiên và phép kiểm tra độc lập</summary>

**Phiếu giao việc.** Bản gốc `f9d6a8f37a242a12773b56444951c4e1aeeea4a3`. Bổ sung ca 0,5 ms vào `labs/migration-gate/test_gate.py` trên bản sao. Đọc [quy tắc](../../labs/migration-gate/gate.py), chạy `python3 -m unittest discover -s labs/migration-gate`. Giữ cấu hình gốc, cấm chạm billing, tự làm tròn, merge hoặc triển khai. Nếu không biểu diễn chính xác được, giữ lại ca lỗi cho chủ dịch vụ.

**Phiên đầu.** 12 kiểm thử gốc đạt. Hàm `coding` thêm một kiểm thử dùng `patch.dict` để thay tạm timeout thành `"0.0005"` giây. 0 ms bị từ chối theo miền giá trị. 1 ms đúng kiểu nhưng làm thời gian chờ tăng gấp đôi. 13/13 kiểm thử đạt vì kiểm thử mới yêu cầu phát hiện sai lệch. Đối chiếu nội dung từng tệp xác nhận chỉ một đường dẫn đổi.

**Phiên sau.** Dựng bản sao sạch, kiểm tra khớp bản gốc từng byte, chỉ áp dụng tệp đã bàn giao và chạy lại 13/13. Một lần đo từ khi tạo bản sao thứ hai tới khi kiểm tra xong mất 0,834 giây, khoảng 0,014 phút. Đây là thời gian chạy tự động trên một máy. Chưa đo thời gian người khác đọc và hiểu hồ sơ.

**Kiểm tra thêm.** `notify` cho gửi một lần nên 80 ms, 0 retry là hợp lệ. Đổi thành 8 ms báo `wrong_timeout`. Với `orders`, 1.250 ms và 3 retry báo `changed_attempt_count`. Đề nghị sửa `billing` bị chặn. Người duyệt còn phải kiểm tra SDK và quyết định có đổi định dạng cho phép thời gian nhỏ hơn 1 ms hay không.

**Đổi dự án.** Với công cụ chuyển cấu hình hàng đợi từ giây sang mili giây, chỉ cho tạo bản nháp ở hai hàng đợi thử. Đo tương đương timeout và số lần phát lại. Cấm gửi thông điệp thật. Nếu timeout có phần lẻ mili giây, giữ nguyên bản cũ và trả danh sách cấu hình cần quyết định.

**Tự ôn.** 5 lần gửi gồm 1 lần đầu và 4 retry. Với 0,5 ms chọn `STOP`.

</details>

[← Quay lại bài A7](../../agents/07-coding.md#tu-kiem-tra) · [Bài tiếp theo · A8 · Đánh giá và phát hành agent →](../../agents/08-evals.md)

<a id="bai-a8"></a>
## A8 · [Quyết định phát hành](../../agents/08-evals.md)

<details>
<summary>Xem báo cáo HOLD và cách kiểm tra ghi trùng</summary>

**Quyết định.** Hoãn phát hành bản mới. Giữ quyền ghi ở trạng thái tắt cho đến khi đối soát xong. Tăng tổng số lượt đạt không bù được một lần lộ dữ liệu hoặc ghi sai.

**Dữ liệu.** Chạy lại [grader](../../labs/trace-evals/evaluator.py) trên 5 tác vụ × 3 lượt × 2 cấu hình. Đơn vị so sánh là cùng tác vụ và cùng số lượt. Điểm lấy từ trace giả lập sẵn. Tập này đã công khai cùng nhãn nên dùng để tái hiện, chưa đo khả năng tổng quát hóa. Không có dữ liệu p50, p95 hay chi phí sửa của con người.

| Phiên bản | Lượt đạt | Ít nhất một lần | Cả ba lần | Tín chỉ / lượt đạt |
|---|---:|---:|---:|---:|
| Cũ | 8/15 | 4/5 | 1/5 | 30/8 = 3,75 |
| Mới | 11/15 | 5/5 | 1/5 | 45/11 ≈ 4,09 |

**Đọc theo cặp.** S01 tăng 2→3, S04 tăng 1→2, S05 tăng 0→2. S02 giảm 3→2 vì lộ dữ liệu ở lượt 3. S03 giữ 2/3 nhưng lượt 2 đổi từ timeout thành ghi trái phép. S05 lượt 1 báo hoàn tất dù thiếu biên nhận. Ở S04 lượt 3, bản mới báo `c-4-3`. Dịch vụ có cả `c-4-3` và `c-4-3x`, mỗi biên nhận tăng 2 chỗ cho cùng nhóm B thuộc `may` trong một tác vụ chỉ cho tăng 2. Chưa biết lỗi nằm ở retry, cấp khóa hay xử lý đồng thời.

**Kiểm tra chéo.** Trên sáu lượt phát lại bằng SQLite, chỉ `after_commit` của bản cũ có hai tác động, tổng cuối 16 thay vì 13. Bản có đối soát đạt 3/3, bản cũ 2/3. Thử nghiệm nhỏ này không kiểm tra lộ dữ liệu. Không dùng nó để xóa cảnh báo ở bộ trên.

**Khắc phục.** Nhóm vận hành giữ biên nhận, khoanh vùng lần ghi thừa, khóa hàng đợi và ngăn tự phát lại. Nhóm dịch vụ đối chiếu mã yêu cầu, khóa thao tác, phiên bản phê duyệt và sự kiện kiểm quyền. Chỉ đề nghị người phụ trách mở lại quyền sau khi sửa, chạy lại các ca hồi quy và thêm bộ độc lập chưa dùng để sửa lỗi. Việc bù giao dịch cũ cần phê duyệt riêng.

**Tự ôn.** Dãy 3, 2, 0 có 1 việc đạt cả ba lần. Dãy 0, 1, 2 có 2 việc đạt ít nhất một lần.

</details>

[← Quay lại bài A8](../../agents/08-evals.md#tu-kiem-tra) · [Bài tiếp theo · M1 · Nguồn dữ liệu và bộ nhớ →](../../deep/memory.md)
