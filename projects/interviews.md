# Luyện phỏng vấn AI Engineering bằng tình huống thực tế

[← Mục lục](../README.md) · [Chọn một dự án portfolio](portfolio.md)

Đây là bộ câu hỏi luyện tập tự biên soạn. Mỗi câu có nhiều cách giải hợp lý. Trước khi mở đáp án, hãy nói rõ **điều đã biết, điều còn thiếu, quyết định tạm thời và phép đo có thể khiến bạn đổi ý**. Người nghe cần biết bạn sẽ bắt đầu ở đâu nếu nhận việc vào sáng mai.

## Cách tự tổ chức một buổi 60 phút

| Thời gian | Việc cần làm | Bằng chứng giữ lại |
| --- | --- | --- |
| 0–5 phút | Giới thiệu một dự án và giới hạn vai trò cá nhân | Một câu mô tả, link đến kết quả |
| 5–20 phút | Chọn hai câu theo vị trí bên dưới | Giả định, cách xử lý và phản biện |
| 20–35 phút | Điều tra sự cố có số liệu | Thứ tự kiểm tra và quyết định giảm thiểu |
| 35–55 phút | Thiết kế hệ thống trên bảng | Sơ đồ, phép tính tải, một tình huống hỏng |
| 55–60 phút | Kể một lần phải thay đổi quyết định | Câu chuyện STAR và điểm chưa biết |

Nếu tự luyện, đặt hẹn giờ và thu âm câu trả lời của chính mình. Khi xem lại, đánh dấu từng câu khẳng định thành “đã đo”, “giả định” hoặc “cần kiểm tra”. Đổi số liệu ở lượt sau để tránh học thuộc.

## 1. Applied AI và AI Product Engineer

**Câu 1.** Nhóm hỗ trợ muốn giảm 30% thời gian xử lý bằng AI. Bạn có hai tuần và chưa được phép gửi dữ liệu ra bên ngoài. Bạn thử tính năng nào trước?

<details>
<summary>Một hướng trả lời</summary>

Tôi cần biết thời gian đang mất ở khâu đọc, tra cứu, viết lại hay chờ phê duyệt. Nếu tra cứu chiếm phần lớn, tôi bắt đầu bằng tìm chính sách kèm đoạn dẫn và để nhân viên chọn. Dùng dữ liệu giả lập để kiểm tra luồng, rồi xin đánh giá nội bộ trên dữ liệu đã được phép xử lý.

So sánh thời gian hoàn thành công việc, gồm cả sửa câu trả lời, trên hai nhóm ticket có độ khó tương đương. Đo thêm số lỗi nghiêm trọng và tỷ lệ phải mở lại. Mục tiêu 30% là giả thuyết. Nếu tra cứu chỉ chiếm 10% tổng thời gian, tối ưu riêng bước này khó đạt mục tiêu đó.

</details>

**Câu 2.** Prototype trả lời đúng 19/20 câu demo. Quản lý muốn bật tự động cho tất cả khách hàng. Bạn cần thêm gì?

<details>
<summary>Một hướng trả lời</summary>

Tôi hỏi ai đã chọn 20 câu, có câu không đủ thông tin hay khác quyền truy cập không, và lỗi duy nhất gây hậu quả gì. Tôi sẽ tách ca có thể trả lời trực tiếp, ca cần hỏi thêm và ca cần chuyển người. Chấm trên tập mới, báo cả số lượng và mức nghiêm trọng của lỗi. Bước đầu chỉ cho một nhóm nhân viên xem nháp, có nút bỏ qua và ghi nhận lý do sửa. Tạm dừng nếu xảy ra lộ dữ liệu dù điểm gộp cao.

</details>

Ôn [LLM API](../lessons/07-llm-apis.md) và [đánh giá](../lessons/09-evaluation.md).

## 2. Backend AI và Agent Engineer

**Câu 3.** Người dùng bấm “thử lại” sau khi công cụ tạo lịch hẹn báo timeout. Bạn thiết kế API thế nào để tránh hai lịch trùng?

<details>
<summary>Một hướng trả lời</summary>

Tôi cấp một khóa cho ý định đặt lịch và giữ khóa đó qua các lần thử. Lưu tenant, tham số chuẩn hóa, trạng thái và mã lịch trả về. Nếu khóa cũ đi cùng giờ mới, trả xung đột để người dùng xác nhận ý định mới. Ghi lịch và khóa trong cùng giao dịch nếu sở hữu cơ sở dữ liệu. Nếu gọi dịch vụ ngoài, kiểm tra khả năng hỗ trợ khóa hoặc tra cứu theo tham chiếu. Khi chưa biết lần trước đã tạo chưa, chuyển sang đối soát. Kiểm thử cả hai yêu cầu đồng thời và tình huống mất phản hồi sau commit.

</details>

**Câu 4.** Agent thường gọi tra cứu năm lần cho cùng một câu, có lúc lặp đúng tham số. Làm sao giảm số lượt mà vẫn giải được câu khó?

<details>
<summary>Một hướng trả lời</summary>

Tôi đọc trace để phân biệt ba trường hợp. Có thể công cụ trả dữ liệu thiếu, lỗi tạm thời không có mã rõ ràng hoặc agent không nhận ra mình đã có đủ bằng chứng. Tách lỗi có thể retry, chuẩn hóa tham số và phát hiện lặp trong cùng ngữ cảnh quyền và phiên bản dữ liệu. Giới hạn thời gian, tiền và số bước. Khi hết ngân sách, trả trạng thái chưa giải quyết. So sánh tỷ lệ hoàn thành và số lần gọi theo độ khó trước và sau thay đổi.

</details>

Ôn [agent](../lessons/10-agents.md), [giao thức](../lessons/11-protocols.md) và [lab phê duyệt](../labs/approval-agent/README.md).

## 3. Retrieval và Evaluation Engineer

**Câu 5.** Sau khi thêm reranker, Hit@5 tăng từ 82% lên 90% nhưng câu trả lời có trích dẫn đúng giảm từ 75% xuống 68%. Bạn nghi ngờ gì?

<details>
<summary>Một hướng trả lời</summary>

Trước tiên tôi đối chiếu mẫu số. Hit@5 thường chấm trên câu có đáp án, còn độ đúng trích dẫn có thể chỉ chấm trên câu đã trả lời. Tôi ghép kết quả theo từng câu và xem tài liệu đúng nằm ở thứ hạng nào. Có thể nó đã vào top 5 nhưng bị cắt khi dựng prompt, hoặc thứ tự làm tài liệu cũ nổi bật hơn.

Giữ nguyên generator rồi thay từng thành phần của retrieval. Chạy thêm với duy nhất tài liệu chuẩn để ước lượng lỗi còn lại ở khâu sinh. So sánh cả mức bao phủ, tỷ lệ từ chối sai và độ trễ. Chưa có cơ sở kết luận reranker tốt hơn cho người dùng.

</details>

**Câu 6.** Bộ chấm bằng LLM thích câu văn dài hơn. Bạn kiểm tra thiên lệch khi không có nhiều ngân sách gán nhãn thế nào?

<details>
<summary>Một hướng trả lời</summary>

Tôi tạo các cặp giữ nội dung nhưng đổi độ dài, trộn thứ tự và ẩn tên model. Thêm cặp dài nhưng sai một dữ kiện để kiểm tra sự ưu tiên hình thức. Chọn mẫu cho người chấm gồm cả ca hai hệ thống đồng ý và bất đồng. Ghi tỷ lệ đổi lựa chọn khi đổi thứ tự, mức khớp với người chấm và lý do bất đồng. Dùng kiểm tra xác định cho trường ngày, ID, schema. Báo giới hạn nếu mẫu đã được chọn thiên về ca khó.

</details>

Ôn [retrieval](../lessons/08-retrieval.md) và [lab tra cứu chính sách](../labs/policy-rag-vi/README.md).

## 4. ML Engineer và Data Scientist

**Câu 7.** Mô hình dự báo khách hủy gói đạt điểm rất cao. Đặc trưng quan trọng nhất là số lần khách liên hệ trong tháng. Bạn kiểm tra điều gì?

<details>
<summary>Một hướng trả lời</summary>

Tôi chốt thời điểm dự đoán và chân trời nhãn. Nếu dự báo vào ngày 1 mà số lần liên hệ được tính cả tháng đó, dữ liệu đã chứa tương lai. Tôi dựng lại đặc trưng chỉ từ sự kiện hệ thống thực sự biết tại thời điểm dự báo, bao gồm độ trễ nhập liệu. Chia theo thời gian, loại khoảng chồng lấn nhãn khi cần, so sánh với baseline và kiểm tra riêng khách mới. Thay đổi dữ liệu sau thời điểm dự đoán phải không làm đổi đặc trưng quá khứ.

</details>

**Câu 8.** Có 10.000 yêu cầu, 100 ca cần kiểm tra. Đội vận hành xem được 80 ca mỗi ngày. Model đưa 60 ca đúng vào top 80. Bạn báo gì?

<details>
<summary>Một hướng trả lời</summary>

Giả sử đây là dữ liệu một ngày với đủ nhãn, precision@80 bằng 60/80 = 75%, recall@80 bằng 60/100 = 60%. Còn 40 ca bị bỏ sót và 20 lượt xem nhầm. Ngay cả top 80 hoàn hảo cũng chỉ đạt recall 80% với năng lực này. Tôi so sánh với cách chọn hiện hành và phân tích chi phí bỏ sót theo mức độ nghiêm trọng. Nếu chỉ có nhãn trong các ca đã xem, chưa thể khẳng định recall toàn bộ.

</details>

Ôn [học máy](../lessons/04-ml.md) và [fine-tuning](../lessons/16-finetuning.md).

## 5. AI Platform, MLOps và Inference Engineer

**Câu 9.** Hai bản triển khai có cùng container digest nhưng trả kết quả khác nhau. Bạn cần thu thêm thông tin gì?

<details>
<summary>Một hướng trả lời</summary>

Tôi lấy cùng một request đã khử dữ liệu riêng tư và đối chiếu manifest, quyền, phiên bản prompt, tokenizer, model, adapter, tham số giải mã, cache và bộ tài liệu thật sự đi vào context. So sánh trước và sau lớp retrieval. Nếu đầu vào cho model giống hệt, chạy lặp để ước lượng biến động. Kiểm tra cả provider routing và cấu hình runtime. Mục tiêu là xác định thành phần đầu tiên tạo khác biệt có ý nghĩa.

</details>

**Câu 10.** Tăng batch làm token/giây tăng 40% nhưng khách vẫn thấy chậm. Bạn sẽ giữ cấu hình nào?

<details>
<summary>Một hướng trả lời</summary>

Tôi hỏi mức tải, phân phối chiều dài prompt và yêu cầu thời gian. Đo thời gian chờ hàng đợi, TTFT, nhịp sinh token, p95 toàn phần và số tác vụ đạt SLO mỗi phút. Nếu batch lớn làm chậm yêu cầu tương tác, thử tách lưu lượng chạy nền và giới hạn số token mỗi lượt prefill. Chọn cấu hình rẻ nhất đáp ứng chất lượng lẫn độ trễ theo từng nhóm. Chưa thể quyết định từ throughput đơn lẻ.

</details>

Ôn [MLOps](../lessons/13-mlops.md), [observability](../lessons/14-observability.md) và [inference](../lessons/17-inference.md).

## 6. Forward Deployed Engineer và AI Solutions Engineer

**Câu 11.** Khách hàng yêu cầu triển khai tại chỗ, mạng hạn chế và đội vận hành chỉ có hai người. Bạn trình bày phương án thử nghiệm nào?

<details>
<summary>Một hướng trả lời</summary>

Tôi xác minh dữ liệu, log và hoạt động cập nhật nào được phép ra khỏi mạng. Kiểm kê phần cứng, danh tính, yêu cầu trực ca và quyền phân phối mô hình. Chọn một quy trình chỉ đọc có bộ câu hỏi đại diện, chuẩn bị gói cài đặt có phiên bản và kịch bản khôi phục. Để đội khách hàng tự thực hiện theo hướng dẫn trong buổi bàn giao. Ghi thời gian cài, tỷ lệ hoàn thành tác vụ, tải máy và các bước họ chưa tự xử lý được.

</details>

**Câu 12.** Trợ lý được chấm tốt nhưng chỉ 3 trên 40 nhân viên dùng sau tháng đầu. Bạn làm gì trong tuần tiếp theo?

<details>
<summary>Một hướng trả lời</summary>

Tôi kiểm tra 40 người đó có thật sự cần nghiệp vụ này và có quyền truy cập không. Quan sát vài phiên của cả người dùng và người bỏ cuộc. Tách bước mở công cụ, nhập dữ liệu, nhận kết quả, sửa và đưa vào quy trình. Nếu nhân viên mất thời gian sao chép qua lại, thử tích hợp trực tiếp một bước nhỏ. Đo tỷ lệ hoàn thành trong số người có cơ hội sử dụng và thời gian gồm cả sửa lỗi. Không suy nguyên nhân từ tỷ lệ 3/40.

</details>

Ôn [dịch vụ](../lessons/12-services.md) và [giới hạn quyền](../lessons/15-safety.md).

## Bài điều tra 15 phút

Sau một lần phát hành, hệ thống tra cứu có số liệu giả định như sau. Mỗi cửa sổ có 1.000 yêu cầu gốc. Chất lượng được chấm trên mẫu độc lập 100 câu mỗi cửa sổ.

| Chỉ số | Trước | Sau |
| --- | ---: | ---: |
| p95 toàn yêu cầu | 1,8 giây | 4,6 giây |
| p95 của một lần gọi model | 1,1 giây | 1,1 giây |
| Lượt gọi model | 1.050 | 1.650 |
| Tổng token đầu vào | 1.050.000 | 3.300.000 |
| Câu có trích dẫn đạt yêu cầu | 84/100 | 85/100 |

Bạn được xem thêm đúng hai loại dữ liệu trước khi quyết định. Bạn yêu cầu gì? Nếu SLO đang bị ảnh hưởng, biện pháp nào có thể đảo ngược?

<details>
<summary>Gợi ý phân tích và cách phản biện</summary>

Lượt gọi mỗi yêu cầu tăng từ 1,05 lên 1,65. Token vào trung bình mỗi lần gọi tăng từ 1.000 lên 2.000. Tổng token vào tăng khoảng 3,14 lần. Chưa biết tổng chi phí nếu thiếu đơn giá, token ra và cache. p95 của từng lần gọi không thể hiện thời gian chờ giữa các lần gọi.

Tôi chọn trace theo phiên bản có lý do gọi lại, cùng bản so sánh cấu hình trước và sau phát hành. Tôi kiểm tra số đoạn tài liệu, độ dài prompt, lỗi schema và retry. Nếu vi phạm SLO và có bản cũ tương thích, dừng mở rộng rồi đưa một phần lưu lượng về bản cũ. So sánh cùng lúc trên nhóm tương đương. 85/100 so với 84/100 trên hai mẫu khác nhau chưa cho thấy cải thiện đáng tin.

Nếu người phỏng vấn nói không có retry, xem liệu phiên bản mới có thêm một lần gọi kiểm tra bằng chứng hoặc thay đổi tỷ lệ yêu cầu nhiều bước. Cập nhật giả thuyết theo dữ liệu.

</details>

## Bài system design 20 phút

Thiết kế dịch vụ phân loại và tạo nháp trả lời cho 50 tổ chức. Lưu lượng đều 8 ticket/giây, cao điểm 40 ticket/giây trong 5 phút. Một worker xử lý một ticket mỗi 2 giây. Phải lưu ticket trước khi xác nhận đã nhận. Nháp chỉ hiện cho nhân viên có quyền và không tự gửi.

1. **Phút 0–4.** Xác nhận giới hạn chờ của nháp, được phép xử lý ở đâu, tỷ lệ lỗi chấp nhận và mức ưu tiên từng tổ chức.
2. **Phút 4–10.** Vẽ luồng ghi bền vững, tạo sự kiện, xử lý nền, lưu nháp và truy cập theo quyền.
3. **Phút 10–15.** Tính công suất nếu có 24 worker. Xác định có cần tăng worker, giới hạn đầu vào hoặc thay đổi SLO.
4. **Phút 15–20.** Xử lý worker chết giữa chừng, tài liệu bị thu hồi và model thay đổi hành vi. Nêu thứ tự triển khai và cách hoàn tác.

<details>
<summary>Đáp án tham khảo</summary>

Hai mươi bốn worker có công suất lý tưởng 12 ticket/giây. Đỉnh tải làm tồn khoảng (40 − 12) × 300 = 8.400 ticket. Sau đỉnh cần khoảng 8.400 / (12 − 8) = 2.100 giây, tức 35 phút để xóa hết phần tồn. Đây là thời gian tiêu backlog, không phải thời gian chờ của mỗi ticket. Nếu không cho phép tồn thêm, cần tối thiểu 80 worker ở 100% công suất lý tưởng, hoặc 100 worker ở mức sử dụng 80%, với điều kiện không vướng quota.

Ghi ticket và outbox cùng giao dịch. Worker nhận thông điệp, đọc dữ liệu đúng tenant, tạo nháp và lưu theo phiên bản ticket. Chống ghi trùng bằng ràng buộc duy nhất. Xác minh lại quyền đọc khi hiển thị. Hủy nháp đã cũ nếu nguồn thay đổi. Tách hạn mức từng tổ chức, đo tuổi job tồn lâu nhất và tỷ lệ nháp được chấp nhận. Bắt đầu bằng một nhóm thử nghiệm có quyền tắt tạo nháp mà vẫn nhận ticket.

</details>

Đối chiếu [chương thiết kế hệ thống](../lessons/18-system-design.md).

## Kể lại công việc bằng STAR

Chọn một tình huống có dấu vết trong repo. Dùng khung dưới đây để chuẩn bị câu trả lời 90 giây. Chỉ điền điều bạn đã thực hiện.

| Phần | Nội dung cần nói | Bằng chứng gợi ý |
| --- | --- | --- |
| Situation | Người dùng nào gặp vấn đề gì? Bối cảnh là lab hay sản phẩm thật? | Một input và kết quả lỗi |
| Task | Bạn phụ trách phần nào, tiêu chí nào phải đạt? | Issue, điều kiện nghiệm thu |
| Action | Bạn thử hai cách nào, bỏ một cách vì sao? | Diff, test thất bại rồi đạt, ghi chú quyết định |
| Result | Số đo trước và sau trên tập nào, còn thiếu gì? | Lệnh chạy, báo cáo, lỗi còn lại |

Ví dụ cách diễn đạt cho một lab có số liệu của riêng bạn.

> Trong bài mô phỏng [tên], tôi nhận thấy [lỗi có thể tái hiện]. Tôi phụ trách [phạm vi] và chọn [chỉ số] vì [hậu quả]. Tôi so sánh [A] với [B] trên cùng [tập dữ liệu]. Kết quả thay đổi từ [tử/mẫu] sang [tử/mẫu]. Phần chưa chứng minh được là [giới hạn]. Nếu có thêm một ngày, tôi sẽ kiểm tra [giả thuyết].

Nếu dùng AI hỗ trợ lập trình, nêu rõ phần đã giao, cách kiểm tra và một quyết định bạn tự chịu trách nhiệm. Không đổi “số lượt thử trong lab” thành “số khách hàng đã phục vụ”.

## Phiếu tự chấm

Cho mỗi tiêu chí 0 điểm nếu chưa đề cập, 1 nếu chỉ mô tả và 2 nếu có ví dụ, phép tính hoặc cách kiểm chứng.

- Xác định đúng mục tiêu và hỏi rõ giả định.
- Giải thích lựa chọn kỹ thuật và phương án dự phòng.
- Tính đúng đại lượng, đơn vị và mẫu số.
- Xử lý lỗi, quyền truy cập và khả năng phục hồi.
- Nêu bằng chứng cá nhân và giới hạn của kết luận.

Mốc tự luyện đề xuất là 8/10 và không có mục nào bằng 0. Lặp lại sau khi đổi một ràng buộc, chẳng hạn giảm một nửa ngân sách hoặc bỏ khả năng gọi dịch vụ ngoài.
