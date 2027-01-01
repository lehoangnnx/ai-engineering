[← Mục lục](../README.md) · [Tra thuật ngữ](glossary.md)

# Tự đánh giá · Nên bắt đầu từ bài nào?

Dành khoảng 30–45 phút nếu làm đủ 18 câu. Có thể chỉ làm nhóm liên quan đến công việc muốn thử. Với câu có mã, hãy viết dự đoán và lý do trước khi chạy. Mỗi đoạn Python chạy độc lập bằng thư viện chuẩn.

Nếu chỉ có 5 phút, dùng [bài ôn trên máy](../practice/README.md). Khi đã có kết quả, chọn một dòng trong [bản đồ kiến thức](../practice/map.md) và làm thử bài nộp trước khi bỏ qua chủ đề.

**Tự chấm từng câu** bằng 1 điểm khi đúng cả kết quả lẫn lập luận, 0,5 khi đúng một phần, 0 khi chưa biết hoặc chỉ đoán đúng. Mỗi nhóm có tối đa 3 điểm. Dùng điểm từng nhóm để chọn chỗ học. Một điểm cao về lập trình không bù cho lỗ hổng về quyền truy cập.

| Nhóm | Câu | Nếu đạt 0–1 điểm | Nếu đạt 1,5–2,5 điểm |
| --- | --- | --- | --- |
| A · Code và dữ liệu | 1–3 | [01 · Python](../lessons/01-python.md) | [02 · SQL và chia tập](../lessons/02-data.md) nếu sai câu 2 hoặc 3 |
| B · Mô hình và phép tính | 4–6 | [03 · Toán](../lessons/03-math.md) | Học lại phép tính sai ở bài 03–06 |
| C · Ứng dụng LLM | 7–9 | [07 · Đầu ra](../lessons/07-llm-apis.md) | [08 · RAG](../lessons/08-retrieval.md) hoặc [09 · Đánh giá](../lessons/09-evaluation.md) |
| D · Công cụ và hành động | 10–12 | [10 · Agent](../lessons/10-agents.md) | Đọc bài 11, 12 hoặc 15 theo tình huống sai |
| E · Vận hành | 13–15 | [13 · Phát hành](../lessons/13-mlops.md) | [14 · Quan sát](../lessons/14-observability.md) hoặc [18 · Thiết kế hệ thống](../lessons/18-system-design.md) |
| F · Nhánh chuyên sâu | 16–18 | Chọn nhánh cần dùng theo từng câu | Đọc phần gợi ý của đúng nhánh còn thiếu |

Nếu đạt 3/3 trong một nhóm, thử giải bài thực hành tương ứng trước khi đọc lý thuyết. Nếu sai một câu cụ thể, ưu tiên đường dẫn trong lời giải của câu đó. Các ngưỡng trên chỉ là gợi ý tự học. Bài này không đánh giá cấp bậc nghề nghiệp.

## A · Code và dữ liệu

### 1. Mỗi tin hay mỗi lần xuất hiện?

Hai dòng sau in gì? Giải thích vì sao. Khi nào hàm đếm thứ nhất phù hợp hơn?

```python
messages = ["Lỗi lỗi", "Không có gì", "LỖI"]
print(sum("lỗi" in t.casefold() for t in messages))
print(sum(t.casefold().count("lỗi") for t in messages))
```

<details>
<summary>Kiểm tra câu 1</summary>

Hai kết quả là 2 và 3. Dòng đầu cộng các giá trị boolean, mỗi tin khớp đóng góp một đơn vị. Dòng sau cộng số lần xuất hiện trong từng tin. Dùng cách đầu nếu cần biết có bao nhiêu tin nhắc đến lỗi. Cả hai chưa phân biệt được “không có lỗi” với một sự cố thực sự.

Ôn [01 · Python](../lessons/01-python.md).

</details>

### 2. Một bảng thống kê bỗng lệch

Có hai ticket. A cần người xử lý, có bốn tin. B tự phục vụ, có một tin. Dự đoán hai số bên dưới rồi mô tả cách tính đúng tỷ lệ **ticket** cần người nếu vẫn muốn biết số tin.

```sql
SELECT COUNT(*), AVG(t.requires_human)
FROM tickets AS t
JOIN messages AS m ON t.ticket_id = m.ticket_id;
```

Giả sử `requires_human` là 1 cho A, 0 cho B và mỗi tin có một hàng.

<details>
<summary>Kiểm tra câu 2</summary>

Năm hàng sau nối cho trung bình 4/5, tức 80%. Tỷ lệ theo ticket là 1/2, tức 50%. Gom `messages` theo `ticket_id` trước khi nối, rồi dùng `LEFT JOIN` để giữ cả ticket chưa có tin nếu có. Lấy trung bình trên các hàng ticket và cộng riêng số tin của từng nhóm.

Ôn [02 · Dữ liệu và SQL](../lessons/02-data.md).

</details>

### 3. Một bản viết lại giống hệt ý

Đội dữ liệu lấy 100 ticket gốc, viết lại mỗi ticket thành năm cách diễn đạt, trộn tất cả rồi chia ngẫu nhiên. Sau đó họ học từ điển từ cả ba tập. Nêu hai vấn đề và thứ tự sửa.

<details>
<summary>Kiểm tra câu 3</summary>

Các bản viết lại cùng nguồn có thể nằm ở cả train và test. Từ điển cũng đã nhìn thấy từ ở test. Hãy chia theo ID gốc trước khi sinh biến thể, giữ cả họ trong cùng một tập và chỉ học từ điển trên train. Nếu mục tiêu là khách mới, nhóm theo khách từ đầu. Đóng băng phép biến đổi trước khi áp dụng lên dev và test.

Ôn [02 · Chia tập](../lessons/02-data.md) và [16 · Chuẩn bị dữ liệu](../lessons/16-finetuning.md).

</details>

## B · Mô hình và phép tính

### 4. Đi theo gradient

Cho $L(w)=\tfrac12(3w-6)^2$. Bắt đầu tại $w=1$, tốc độ học 0,1. Đạo hàm, trọng số mới và loss mới là bao nhiêu?

<details>
<summary>Kiểm tra câu 4</summary>

Theo quy tắc dây chuyền, $L'(w)=3(3w-6)$. Ở điểm đầu, đạo hàm bằng $-9$. Bước gradient descent cho $w'=1-0.1(-9)=1.9$. Dự đoán mới 5,7 lệch mục tiêu 0,3, nên loss mới bằng 0,045. Loss đầu là 4,5. Nếu thu được 1,3 cho trọng số, hãy kiểm tra hệ số 3 khi lấy đạo hàm.

Ôn [03 · Đạo hàm và tối ưu](../lessons/03-math.md).

</details>

### 5. Cùng accuracy nhưng đánh đổi khác

Trên 100 ticket có 10 trường hợp cần người. A phát hiện đúng 8, chuyển nhầm 4. B phát hiện đúng 5, chuyển nhầm 1. Tính accuracy và recall của từng hệ thống. Chọn bản nào nếu một lần bỏ sót tốn 5 đơn vị và chuyển nhầm tốn 1?

<details>
<summary>Kiểm tra câu 5</summary>

A có 2 FN và 4 FP, B có 5 FN và 1 FP. Cả hai đều đoán đúng 94/100. Recall của A là 8/10, của B là 5/10. Chi phí A bằng 2 × 5 + 4 = 14, thấp hơn B với 5 × 5 + 1 = 26. Chọn A trong giả định đã cho. A chuyển 12 ticket, B chuyển 6, nên còn phải kiểm tra năng lực xử lý khi áp dụng.

Ôn [04 · Chọn ngưỡng và đánh giá](../lessons/04-ml.md).

</details>

### 6. Đọc một đầu attention

Một câu có bốn token. Mỗi token cho query và key ba chiều, value hai chiều. Ma trận điểm $QK^\top$ và đầu ra sau nhân với $V$ có kích thước nào? Ở token thứ hai, nếu hai khóa được phép có điểm bằng nhau, hai value lần lượt là (2, 0) và (0, 4), đầu ra là gì? Dùng mặt nạ nhân quả gồm cả vị trí hiện tại.

<details>
<summary>Kiểm tra câu 6</summary>

$QK^\top$ có kích thước $(4\times3)(3\times4)=4\times4$. Sau mask và softmax theo hàng, nhân với $V$ kích thước $4\times2$ cho đầu ra $4\times2$. Ở hàng thứ hai, chỉ hai vị trí đầu được phép. Hai điểm bằng nhau cho trọng số (0,5, 0,5, 0, 0), tức đầu ra (1, 2).

Ôn [05 · Tensor](../lessons/05-deep-learning.md) và [06 · Attention](../lessons/06-transformers.md). Có thể thử [lab mạng XOR](../labs/tiny-neural-net/README.md) nếu muốn luyện gradient.

</details>

## C · Ứng dụng LLM

### 7. JSON hợp lệ đã đủ chưa?

Hợp đồng yêu cầu `requires_human` có kiểu boolean. Đoạn sau in gì? Nếu giá trị được sửa thành boolean đúng kiểu, điều gì vẫn cần kiểm tra?

```python
import json

row = json.loads('{"label":"billing","requires_human":"false"}')
print(bool(row["requires_human"]))
print(isinstance(row["requires_human"], bool))
```

<details>
<summary>Kiểm tra câu 7</summary>

Kết quả là `True` rồi `False` vì chuỗi không rỗng có giá trị chân lý đúng nhưng không phải kiểu boolean. Bộ kiểm tra phải từ chối kiểu sai trước khi quyết định. Với boolean hợp lệ, vẫn kiểm tra nhãn có thuộc tập cho phép và quyết định có đúng chính sách xử lý tình huống hay không.

Ôn [07 · Cú pháp, schema và ngữ nghĩa](../lessons/07-llm-apis.md).

</details>

### 8. Tài liệu có điểm cao nhất thuộc tổ chức khác

Người dùng thuộc tổ chức A. Kho có ba nội dung phù hợp về chủ đề, gồm một quy định của B, một quy định của A đã hết hạn và một quy định chung còn hiệu lực. Hệ thống nên cho phép những tài liệu nào đến bộ chấm lại bên ngoài? Cache chỉ dùng câu hỏi làm khóa có vấn đề gì?

<details>
<summary>Kiểm tra câu 8</summary>

Chỉ quy định chung còn hiệu lực đủ điều kiện. Xác định tenant và thời điểm từ nguồn tin cậy, giới hạn tập ứng viên trước khi chuyển dữ liệu cho bên ngoài. Hai tổ chức có thể hỏi cùng câu nhưng có phạm vi truy cập khác nhau. Tách cache theo phạm vi quyền, phiên bản dữ liệu và thời điểm hiệu lực phù hợp, kiểm tra lại quyền khi phục vụ.

Ôn [08 · RAG](../lessons/08-retrieval.md) và [18 · Cô lập tenant](../lessons/18-system-design.md).

</details>

### 9. Đo retrieval và câu trả lời riêng

Bốn câu đều có một tài liệu đúng. Hạng tài liệu đúng lần lượt là 1, 2, 4 và không tìm thấy. Tính Hit@3, MRR@3. Có thể kết luận bao nhiêu câu được trả lời đúng không?

<details>
<summary>Kiểm tra câu 9</summary>

Hit@3 bằng 2/4 = 0,5. MRR@3 bằng (1 + 1/2 + 0 + 0) / 4 = 0,375. Tài liệu thứ tư trong danh sách bị cắt khỏi top 3. Cần chấm riêng câu trả lời và trích dẫn vì mô hình vẫn có thể dùng nhầm đoạn hoặc bỏ qua ngoại lệ ngay cả khi tài liệu đúng được tìm thấy.

Ôn [09 · Đánh giá](../lessons/09-evaluation.md).

</details>

## D · Công cụ và hành động

### 10. Hàm, MCP hay A2A?

Chọn cách tích hợp khởi đầu cho từng việc và giải thích. Một ứng dụng gọi hàm nội bộ tính ngày đến hạn. Ba ứng dụng muốn cùng khám phá và dùng bộ công cụ tra cứu. Một agent độc lập nhận việc đối soát, có thể hỏi thêm và trả báo cáo sau.

<details>
<summary>Kiểm tra câu 10</summary>

Hàm nội bộ đủ cho phép tính cố định. MCP hữu ích khi nhiều host muốn khám phá và gọi cùng bộ công cụ. A2A phù hợp với việc bàn giao mục tiêu có trạng thái và kết quả cho agent độc lập. Cả ba vẫn cần kiểm tra quyền tương ứng. Không cần agent tự chọn bước cho phép tính ngày cố định.

Ôn [10 · Workflow và agent](../lessons/10-agents.md) và [11 · Giao thức](../lessons/11-protocols.md).

</details>

### 11. Timeout khi ghi dữ liệu

Một cổng bên ngoài đã nhận đề nghị ghi nhưng client hết thời gian chờ. Có nên gửi lại ngay bằng một ID thao tác mới? Nếu cổng chưa hỗ trợ chống ghi trùng, nên xử lý thế nào?

<details>
<summary>Kiểm tra câu 11</summary>

Timeout chỉ cho biết client chưa nhận kết quả. Ghi nhận trạng thái chưa rõ, tra cứu hoặc đối soát theo định danh ban đầu. Nếu cổng có hợp đồng idempotency phù hợp, thử lại với đúng khóa và nội dung gốc trong thời hạn cho phép. Nếu không thể xác minh và không có bảo đảm chống ghi trùng, dừng tự động, chuyển đối soát thủ công. ID mới có thể tạo tác động thứ hai.

Ôn [12 · Dịch vụ chịu lỗi](../lessons/12-services.md) và [18 · Ghi ra ngoài](../lessons/18-system-design.md).

</details>

### 12. Bản nháp đã được duyệt

Nhân viên duyệt một bản nháp hoàn 90.000 đồng. Trước khi thực thi, bản nháp cùng ID đổi thành 900.000 đồng. Trạng thái vẫn là `approved`. Dịch vụ cần làm gì và kiểm tra ở đâu?

<details>
<summary>Kiểm tra câu 12</summary>

Chặn thao tác và yêu cầu duyệt lại nội dung đã thay đổi. Dịch vụ thực thi phải đối chiếu với bản đã duyệt lưu ở nguồn tin cậy, gồm phiên bản, tenant, đối tượng, số tiền và đơn vị. Kiểm tra lại quyền, trạng thái hiện tại và hạn duyệt ngay lúc ghi. Một ID cùng cờ duyệt chưa gắn phê duyệt với nội dung ban đầu.

Ôn [15 · Giới hạn quyền](../lessons/15-safety.md).

</details>

## E · Vận hành

### 13. Đã hoàn tác code mà chất lượng vẫn giảm

Một lần phát hành đổi ứng dụng, encoder và chỉ mục vector. Sau khi chỉ hoàn tác ứng dụng, tỷ lệ tìm đúng vẫn thấp. Nêu một nguyên nhân hợp lý và cách kiểm chứng.

<details>
<summary>Kiểm tra câu 13</summary>

Ứng dụng cũ có thể tạo vector truy vấn bằng encoder cũ trong khi index chứa vector mới. Số chiều bằng nhau chưa chứng minh hai không gian tương thích. Đối chiếu manifest với phiên bản thực tế trong trace, khôi phục bộ tương thích và chạy lại cùng nhóm truy vấn đã biết đáp án.

Ôn [13 · Phát hành và rollback](../lessons/13-mlops.md).

</details>

### 14. Cộng thời gian đúng cách

Kiểm tra quyền mất 20 ms. Hai nhánh tìm kiếm sau đó chạy đồng thời trong 100 ms và 280 ms. Phải chờ cả hai xong mới sinh câu trả lời trong 600 ms. Tổng thời gian là bao nhiêu? Tối ưu nhánh 100 ms còn 10 ms tiết kiệm được bao nhiêu nếu không có thay đổi khác?

<details>
<summary>Kiểm tra câu 14</summary>

Tổng thời gian là 20 + max(100, 280) + 600 = 900 ms. Nhánh 280 ms vẫn quyết định khi nào bước sinh bắt đầu nên giảm riêng nhánh ngắn chưa tiết kiệm thời gian toàn luồng. Dùng thời điểm bắt đầu và kết thúc của từng span để kiểm chứng.

Ôn [14 · Trace và độ trễ](../lessons/14-observability.md).

</details>

### 15. Sự kiện bị gửi hai lần

Ứng dụng ghi ticket và sự kiện outbox trong cùng một giao dịch. Tiến trình phát đã gửi thành công rồi dừng trước khi đánh dấu sự kiện đã gửi. Lúc khởi động lại có thể xảy ra gì? Worker nên lưu những gì cùng nhau?

<details>
<summary>Kiểm tra câu 15</summary>

Sự kiện có thể được phát lại. Worker cần nhận ra ID đã xử lý trong đúng phạm vi, dùng ràng buộc duy nhất phù hợp và ghi kết quả nghiệp vụ cùng dấu đã xử lý trong một giao dịch nội bộ. Xác nhận thông điệp sau khi commit. Nếu còn ghi qua dịch vụ ngoài, cần cơ chế riêng như ở câu 11.

Ôn [18 · Outbox và worker](../lessons/18-system-design.md).

</details>

## F · Nhánh chuyên sâu

### 16. Dữ kiện thay đổi và bộ nhớ suy luận

Giá gói đổi mỗi tuần, còn hành vi mong muốn là luôn trích đúng bảng giá đang hiệu lực. Can thiệp nào nên thử trước fine-tuning? Nếu KV cache chiếm 128 KiB mỗi token, bốn phiên cùng lưu 2.048 token thì phần cache này cần bao nhiêu GiB? Giả sử không chia sẻ dữ liệu giữa phiên.

<details>
<summary>Kiểm tra câu 16</summary>

Tra cứu bảng giá có phiên bản, kiểm tra thời gian hiệu lực và trích dẫn. Xem xét SFT sau khi đã tách lỗi nguồn dữ liệu khỏi lỗi hành vi lặp lại. Phần cache tốn 4 × 2.048 × 128 KiB = 1.048.576 KiB = 1 GiB. Còn phải cộng trọng số, bộ nhớ tạm và phần dự phòng khi ước lượng máy chủ.

Ôn [16 · Fine-tuning](../lessons/16-finetuning.md) và [17 · Phục vụ mô hình](../lessons/17-inference.md).

</details>

### 17. Một ký tự trên hóa đơn

Ảnh ghi `120000`, OCR đọc `12000`. Chỉ chấm chuỗi số này, CER bằng bao nhiêu? Nếu bộ trích xuất sao chép chính xác kết quả OCR, lỗi ban đầu ở bước nào? Nên đo thêm gì?

<details>
<summary>Kiểm tra câu 17</summary>

Cần một phép xóa trên sáu ký tự tham chiếu nên CER bằng 1/6, khoảng 16,7%. Sai lệch xuất hiện ở nhận dạng. Chấm thêm tỷ lệ khớp tuyệt đối của trường số tiền sau chuẩn hóa đơn vị và tỷ lệ chuyển người kiểm tra khi nguồn không khớp. Kết quả cuối thấp hơn giá trị gốc mười lần.

Ôn [19 · Đa phương thức](../lessons/19-multimodal.md).

</details>

### 18. Có cặp phản hồi, nên học theo cách nào?

Mỗi prompt có hai câu trả lời và người chấm đã chọn câu tốt hơn. Phương pháp nào trong SFT, RLHF kiểu InstructGPT và DPO cơ bản dùng trực tiếp cả cặp mà không cần huấn luyện một mô hình phần thưởng riêng? Nếu chênh lệch log xác suất giữa đáp án được chọn và bị loại bằng đúng chênh lệch của mô hình tham chiếu, loss DPO cơ bản cho cặp này bằng bao nhiêu?

<details>
<summary>Kiểm tra câu 18</summary>

DPO cơ bản dùng trực tiếp cặp sở thích. SFT có thể học từ câu được chọn nhưng khi đó bỏ qua tín hiệu so sánh với câu bị loại. RLHF kiểu InstructGPT dùng xếp hạng để học mô hình thưởng. Khi hai chênh lệch bằng nhau, hiệu bằng 0, sigmoid của 0 là 0,5. Loss bằng $-\ln(0.5)=\ln 2\approx0.693$. Kết quả này chưa cho biết câu trả lời có đúng dữ kiện hay không.

Ôn [20 · Học từ phản hồi](../lessons/20-research.md).

</details>

## Chuyển kết quả thành việc học

Chọn một câu sai có liên quan trực tiếp tới dự án định làm. Đọc phần được dẫn, tự tạo một ví dụ khác và viết một phép kiểm tra cho ví dụ đó. Quay lại câu cũ sau vài ngày, giải bằng lời của mình trước khi mở đáp án.
