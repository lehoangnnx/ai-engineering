# Năm dự án nhỏ để xây portfolio AI Engineering

[← Mục lục](../README.md) · [Luyện phỏng vấn](interviews.md)

Đây là năm đề bài để bạn tự xây, mỗi bài có thể đứng riêng thành một repo. Chọn bài gần công việc mục tiêu nhất. Nếu còn thời gian, mang bài đó tới một người dùng thử, quan sát một lỗi và viết lại quyết định kỹ thuật sau khi sửa.

Thời lượng là ước lượng cho một người đã biết lập trình và có sẵn môi trường. Mọi dữ liệu mẫu bên dưới đều hư cấu. Các ngưỡng là **tiêu chí đề xuất trước khi chạy**, chưa phải kết quả hay tiêu chuẩn tuyển dụng. Một thí nghiệm bác bỏ giả thuyết vẫn đáng công bố khi giải thích được nguyên nhân.

| Mức | Dự án | Thời lượng | Điều người xem có thể kiểm tra |
| --- | --- | ---: | --- |
| 1 · Data/ML | Dự báo lượt mượn sách | 4–6 giờ | Tách theo thời gian và chống rò rỉ dữ liệu |
| 2 · LLM automation | Tạo nháp công việc từ biên bản | 6–9 giờ | Trích xuất có bằng chứng, xử lý khi thiếu thông tin |
| 3 · Evals | Kiểm tra trợ lý đọc lịch lớp học | 6–10 giờ | Bộ chấm có phát hiện lỗi thật và tránh báo nhầm? |
| 4 · Infrastructure | Hàng đợi tạo mô tả ảnh | 8–12 giờ | Khôi phục sau lỗi và đo tải thực |
| 5 · Multimodal | Đối chiếu nhãn kiện hàng với lời đọc | 10–14 giờ | Định vị lỗi giữa OCR, ASR và bước quyết định |

## 1 · Dự báo lượt mượn sách ngày mai

**Câu hỏi.** Lúc đóng cửa, thư viện cần dự báo số lượt mượn ngày mai ở từng chi nhánh để bố trí nhân sự. Một phương pháp học từ lịch sử có cải thiện so với việc lấy đúng ngày đó tuần trước?

**Dữ liệu khởi đầu.** Tạo CSV gồm 3 chi nhánh × 98 ngày liên tục. Mỗi dòng gồm `day,branch,event_announced,loans`. Ví dụ `2026-04-04,A,1,29` nghĩa là ngày có sự kiện đã được báo trước và 29 lượt mượn. Chọn ngày bắt đầu cố định, dùng seed cho nhiễu, thay mức trung bình theo chi nhánh và thứ trong tuần. Cho một chi nhánh có thay đổi nhu cầu ở giai đoạn cuối. Ghi rõ sự kiện nào đã biết từ hôm trước.

**Cách làm.** Chia 70 ngày đầu để huấn luyện, 14 ngày để chọn đặc trưng, 14 ngày cuối để chấm. So sánh giá trị trễ 7 ngày với hồi quy dùng chi nhánh, thứ, sự kiện và trung bình 7 ngày đã qua. Chạy dự báo từng ngày. Chỉ sau khi dự đoán ngày đó mới cho phép số thực tế của nó tham gia lịch sử ngày kế tiếp.

**Nộp gì.** Trình tạo dữ liệu, script đánh giá theo thời gian, CSV dự đoán và một đồ thị sai số theo ngày. Đọc [dữ liệu](../lessons/02-data.md) và [machine learning](../lessons/04-ml.md).

**Tự chấm.** Đủ 42 dự đoán cuối kỳ cho mỗi phương pháp. Báo MAE gộp và từng chi nhánh. Mục tiêu thử nghiệm là giảm MAE gộp ít nhất 10% khi MAE baseline khác 0. Thay số lượt mượn từ ngày dự báo trở đi rồi chạy lại, dự đoán cho chính ngày đó phải giữ nguyên. Nếu chỉ thắng nhờ một chi nhánh, nói rõ điều này.

## 2 · Tạo nháp công việc từ biên bản

**Câu hỏi.** Có thể trích được việc đã cam kết mà không biến một gợi ý thành nhiệm vụ chính thức không?

**Dữ liệu khởi đầu.** Viết 30 đoạn biên bản ngắn, tách 10 đoạn phát triển và 20 đoạn kiểm tra khác chủ đề. Trong phần kiểm tra có 8 cam kết rõ, 6 việc thiếu người hoặc ngày, 6 đề xuất chưa chốt. Mỗi đoạn có nhiều nhất một việc. Dùng ngày tuyệt đối để giới hạn phạm vi lần đầu.

> An sẽ gửi bản vẽ trước ngày 2026-04-08. Có lẽ nên mời thêm một người xem.

Bản nháp cần chứa hành động gửi bản vẽ, người nhận việc An, hạn ghi nguyên nghĩa “trước ngày 2026-04-08” và đoạn bằng chứng khớp chính xác. Không tạo việc thứ hai.

**Cách làm.** Chuẩn bị bộ trích xuất theo luật rồi thêm adapter mô hình. Dùng ba trạng thái `draft`, `clarify` và `skip`. Kiểm tra trường thừa, kiểu dữ liệu, người nhận việc có xuất hiện trong nguồn và đoạn trích có thật. Đầu ra chỉ được lưu cục bộ. Phân biệt lỗi gọi mô hình với trường hợp không có cam kết.

**Nộp gì.** Schema, 3 ví dụ đầu vào/đầu ra, dự đoán của từng phương pháp và test cho ngày mơ hồ, phát biểu phủ định, phản hồi thiếu trường. Có thể tham khảo [LLM API](../lessons/07-llm-apis.md) và [lab model cục bộ](../labs/local-llm/README.md).

**Tự chấm.** Chấm đúng trạng thái trên cả 20 đoạn. Đếm số nháp đúng mọi trường trên 8 cam kết rõ và số nháp tạo sai trên 12 đoạn còn lại. Mục tiêu là ít nhất 7/8 và 0/12. Một chương trình luôn bỏ qua sẽ thất bại ở chỉ số đầu. Adapter giả lập chỉ chứng minh luồng xử lý.

## 3 · Kiểm tra chính bộ chấm của trợ lý đọc lịch

**Câu hỏi.** Khi trợ lý trả lời đúng giờ nhưng sai phòng, bộ chấm có phát hiện được không?

**Dữ liệu khởi đầu.** Tạo 10 buổi học có `session_id,course,date,start,room,revision`. Với mỗi buổi, lưu một bản cũ và một bản hiện hành. Chẳng hạn lớp “Gốm cơ bản” lúc 09:30 ngày 2026-05-09 chuyển từ B2 sang C4 ở bản 2. Tạo thêm 5 câu hỏi thiếu lớp hoặc ngày nên cần hỏi lại.

**Cách làm.** Trả kết quả dạng trường có cấu trúc để chấm chính xác trước khi thử câu tự do. Với mỗi buổi đã biết, tạo một kết quả đúng và bốn biến thể cố tình sai từng trường gồm ngày, giờ, phòng và bản trích dẫn. Với mỗi câu thiếu dữ liệu, chuẩn bị một phản hồi hỏi lại và một câu tự điền. Tổng cộng có 15 đầu ra hợp lệ và 45 đầu ra sai. Đổi cách viết giờ trong một số câu đúng để kiểm tra chuẩn hóa.

**Nộp gì.** Bộ dữ liệu, mã tạo biến thể, script chấm, bảng lỗi theo nguyên nhân và một báo cáo CI minh họa lỗi nào khiến kiểm thử thất bại. Đọc [đánh giá](../lessons/09-evaluation.md) và [MLOps](../lessons/13-mlops.md).

**Tự chấm.** Bộ chấm phải phát hiện 45/45 lỗi cấu trúc đã định nghĩa và không loại nhầm 15 câu đúng. Thêm năm trường hợp viết tay không qua trình tạo rồi báo kết quả riêng. Bộ chấm không được đọc loại biến thể, nhãn đúng/sai hay tên file chứa đáp án. Kết quả này đo khả năng bắt lỗi của bộ chấm, chưa đo chất lượng trợ lý.

## 4 · Hàng đợi tạo mô tả ảnh có thể phục hồi

**Câu hỏi.** Khi tiến trình dừng sau khi lưu mô tả nhưng trước khi báo đã xử lý, lần chạy sau có ghi thêm bản sao không?

**Dữ liệu khởi đầu.** Tạo 100 yêu cầu có `tenant,job_id,image_id,caption_version`. Hai tổ chức có thể dùng trùng `job_id`. Dùng hàm mô phỏng trả mô tả cố định, không cần ảnh thật. Cho 10 thông điệp được giao lại và 5 công việc gặp lỗi tạm thời ở lần đầu.

**Cách làm.** Bắt đầu bằng một cơ sở dữ liệu cục bộ lưu job và kết quả. Worker nhận việc có thời hạn, thử lại có giới hạn và ghi kết quả theo khóa duy nhất của tổ chức và job. Cố ý dừng worker ở một điểm xác định. Khi khởi động lại, kiểm tra bản ghi hiện có trước khi tiếp tục. Tách bài đo hiệu năng khỏi bài kiểm tra tính đúng.

**Nộp gì.** Sơ đồ trạng thái, kịch bản tái hiện sau khi dừng tiến trình, log đã rút gọn và bảng so sánh 1, 2, 4 worker. Đọc [dịch vụ](../lessons/12-services.md), [quan sát](../lessons/14-observability.md) và [system design](../lessons/18-system-design.md).

**Tự chấm.** Sau phục hồi có đúng 100 kết quả, không trùng khóa và không lẫn tenant. Báo riêng số lần gọi hàm, số lần thử lại, p95 thời gian chờ và tổng thời gian. Thêm một job luôn lỗi ở lượt kiểm tra riêng để xác minh cơ chế ngừng thử. Mô phỏng cục bộ chưa chứng minh một API ngoài chỉ thu phí một lần.

## 5 · Đối chiếu nhãn kiện hàng với lời đọc

**Câu hỏi.** Khi người đọc nói “A không tám” nhưng nhãn ghi `A80`, hệ thống nên giữ lại bằng chứng nào để nhân viên xử lý?

**Dữ liệu khởi đầu.** Tạo 24 nhãn chỉ có mã giả, không chứa địa chỉ. Tự thu âm phần đọc mã nếu có thể. Dùng 8 cặp để phát triển và 16 cặp đánh giá gồm 8 cặp khớp, 4 cặp mâu thuẫn và 4 cặp không đủ rõ. Giữ ảnh gốc và các biến thể của nó trong cùng tập. Chỉ công bố giọng thu khi có quyền chia sẻ.

**Cách làm.** Quy định cách đọc từng ký tự, ví dụ đọc số 0 là “không”. Gắn kết quả OCR với vùng ảnh và kết quả ASR với đoạn thời gian. Chuẩn hóa theo từ điển đã chốt. Khi thiếu bằng chứng hoặc hai nguồn bất đồng, chuyển kiểm tra thủ công. Nếu chỉ có chuỗi viết tay, gọi đúng phạm vi là thử nghiệm đối chiếu văn bản.

**Nộp gì.** Hướng dẫn thu dữ liệu, bảng lỗi theo từng nguồn, ảnh minh họa vùng chữ và một video ngắn cho ca bất đồng. Xem [đa phương thức](../lessons/19-multimodal.md) và [quyền riêng tư](../lessons/15-safety.md).

**Tự chấm.** Báo CER của OCR, WER của ASR và tỷ lệ mã khớp tuyệt đối. Mục tiêu là tự xác nhận đúng ít nhất 6/8 cặp rõ, không tự xác nhận 8 cặp mâu thuẫn hoặc mờ. Báo riêng lỗi đọc và lỗi ghép. Nếu hai nguồn cùng đọc sai một mã thì vẫn tính sai so với nhãn chuẩn.

## Trước khi công khai

- Tách bộ dự đoán khỏi bộ chấm. Không truyền nhãn chuẩn, tên tệp chứa đáp án hoặc ID có thể suy ra nhãn vào mô hình.
- Chốt phiên bản, tập chia và ngưỡng trước khi chấm. Ghi mọi ca timeout, lỗi parse và kết quả thiếu. Khi đã sửa theo lỗi test, tạo tập độc lập cho tuyên bố mới.
- Lưu kết quả gốc đủ để người khác tính lại số liệu. Với dữ liệu tổng hợp, mô tả quy tắc sinh và các trường hợp hệ thống chưa gặp.
- Chạy thử từ bản sao sạch. Kiểm tra quyền phân phối dữ liệu, mã và trọng số. Loại bỏ khóa API, thông tin cá nhân và tệp cấu hình riêng.
- Mở đầu README bằng một ví dụ tái hiện được trong vài phút. Đính kèm cách chạy, một kết quả tiêu cực và giới hạn của kết luận.

## Mẫu README cho dự án 2

Thay các ô trong ngoặc vuông bằng kết quả thực tế. Chỉ ghi lệnh và đường dẫn đã kiểm tra trong repo của bạn.

```markdown
# Biên bản thành nháp công việc

Dịch vụ đọc một đoạn tiếng Việt và trả về nháp, yêu cầu bổ sung
hoặc bỏ qua. Không có kết nối gửi việc ra ngoài.

## Dùng thử

- Môi trường và phiên bản đã kiểm tra [điền]
- Chạy bản mô phỏng không cần khóa [lệnh]
- Chạy kiểm thử [lệnh]
- Chạy mô hình thật [lệnh, hoặc ghi chưa thực hiện]

## Một trường hợp đáng xem

[Đầu vào giả lập] → [đầu ra thực tế] → [vì sao đúng hoặc sai]

## Kết quả

Tập kiểm tra gồm 20 đoạn tổng hợp, phiên bản [mã].
So sánh trên cùng dữ liệu, tính cả lỗi định dạng và timeout.

| Phương pháp | Đúng trạng thái /20 | Đúng mọi trường /8 | Tạo nháp sai /12 |
| --- | --- | --- | --- |
| Luật | [số] | [số] | [số] |
| Model và phiên bản | [số hoặc chưa đo] | [số hoặc chưa đo] | [số hoặc chưa đo] |

## Cách kiểm chứng

[Liên kết dự đoán] · [Bộ chấm] · [Cấu hình] · [Lỗi chưa khắc phục]

## Giới hạn

Mỗi đoạn chỉ có tối đa một cam kết. Chưa kiểm tra cuộc họp nhiều
người nói, ngày tương đối hoặc mức tiết kiệm thời gian của đội thật.
```
