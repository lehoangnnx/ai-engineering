# Trợ lý báo giá B2B · Một email, hai mức giá

[40 tình huống theo bài](cases.md) · [Doanh nghiệp đang làm gì?](../../research/industry.md) · [Mục lục nền tảng](../../practice/map.md)

> Bỏ 12 hộp lần trước nhé. Chốt 120 hộp M8. Gửi giúp giá mới.

Bạn làm kỹ sư trong đội bán hàng cho doanh nghiệp. Nhân viên mở một thư yêu cầu báo giá (RFQ). Bản nháp ghi **5.100.000 đồng**. Kế toán tính **5.400.000 đồng**. Cả hai đều dựa vào tài liệu thật trong kho của công ty giả lập. Bạn có một buổi để tìm nguyên nhân và chỉ ra phần việc nào nên giao cho AI.

## Mười phút đầu

Nếu dùng điện thoại, mở [bảng giá trong mã nguồn](desk.py), đọc bốn dòng `RULES` rồi chọn S1, M2, S2 hoặc S3. Công ty đang bán là Sen. Ngày phát hành giả định là 08/01/2027. Giá chưa gồm thuế và vận chuyển. Chọn bậc cao nhất đủ điều kiện về số lượng.

Nếu có máy tính, dùng Python 3.9 trở lên. Nếu đã có repo, chuyển tới thư mục gốc của bản mới nhất và bỏ qua hai lệnh đầu. Không cần API key cho các lệnh này.

```sh
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
python3 -B projects/quotes/demo.py
python3 -B projects/quotes/grade.py --part parse
```

<details>
<summary>Kế toán đã tính thế nào? Vì sao chương trình còn báo timeout?</summary>

Tổng trước giảm là 120 × 50.000 = 6 triệu đồng. S1 giảm 15% nhưng đã hết hạn. M2 thuộc công ty Mai. S2 giảm 4% cho đơn nhỏ, còn S3 giảm 10% từ 100 hộp. Chọn S3 được 5,4 triệu. Truy vấn đầu tiên chỉ ưu tiên phần trăm giảm cao nhất của Sen cho M8 nên làm hụt 300.000 đồng.

Demo chủ động làm mất phản hồi sau khi lưu. So hai lần in bảng. Từ `replay` nghĩa là lần gọi sau nhận lại kết quả đã ghi. Chưa có email nào được gửi. Lệnh chấm dùng tệp để trống cho bạn làm, vì vậy xuất hiện ca trượt là đúng dự kiến.

</details>

**Xem một lần chạy thật.** [Vì sao Qwen3 0.6B chỉ đọc đúng 1/6 thư đủ dữ kiện?](retrieval.md#do-thu) Tự phát lại tám kết quả đã lưu và tìm một lỗi khi kết hợp model với bộ đọc theo mẫu.

## Lần theo một đơn từ đầu đến cuối

```mermaid
flowchart TD
  A["Thư yêu cầu"] --> B["Đề nghị dòng hàng"]
  B --> C{"Khớp xác nhận?"}
  C -->|Chưa| D["Hỏi lại người mua"]
  D --> A
  C -->|Có| E["Tra bảng giá theo tổ chức"]
  E --> F{"Có căn cứ và phê duyệt?"}
  F -->|Thiếu| G["Giữ bản nháp"]
  F -->|Có| H["Ghi báo giá và outbox"]
  H --> I["Đối soát sau lỗi"]
```

Sơ đồ mô tả quy trình đích. Trong bản thực hành, xác nhận và phê duyệt có sẵn trong dữ liệu. `issue` kiểm tra hợp đồng ghi. Phần kiểm tra câu trích dẫn được thực hành riêng. Bạn sẽ phải quyết định khi nào chỉ lưu nội bộ và khi nào được giải thích cho khách.

| Buổi | Bạn trực tiếp làm | Bằng chứng cần giữ |
|---|---|---|
| 1 · [Chốt đúng đơn](workshop.md) | Sửa ba hàm, thử thu hồi quyền, ngắt kết nối và gửi trùng | Diff, test thất bại trước khi sửa và dữ liệu sau khi chạy |
| 2 · [Tách lỗi đọc thư khỏi lỗi RAG](retrieval.md) | Chấm tám thư, so ba cách tìm nguồn, làm hỏng một trích dẫn | Bảng từng ca và một phản ví dụ mới |
| 3 · [Giao việc cho coding agent](harness.md) | Viết đặc tả, thay đổi dữ liệu chấm và bàn giao qua phiên mới | Nhiệm vụ, log, kết quả 128 phép thử và nhận xét độc lập |
| 4 · [Quyết định triển khai](release.md) | Tính lợi ích theo khách, dựng sự cố và lập kế hoạch quay lui | Một trang quyết định có điều kiện dừng |

**Nếu mới học Python**, làm [bài 01](../../lessons/01-python.md) và [bài 02](../../lessons/02-data.md), sau đó chỉ thử hai hàm đầu. **Nếu đã làm backend**, bắt đầu ở buổi 1, ghi lại điều gì khiến mình đoán sai trước khi đọc lời giải. **Nếu làm ML**, bắt đầu ở buổi 2 và bảo vệ phép đo trước người phụ trách kinh doanh.

## Có cần agent ngay từ đầu?

Hãy xin đội bán hàng phân loại một tuần yêu cầu theo kênh, số lần khách sửa, số dòng hàng và thời gian xử lý. Đo từ lúc mở thư đến khi có bản nháp đúng, bao gồm thời gian sửa lỗi. Với biểu mẫu cố định, thử parser trước. Với thư tự do, chỉ thêm model nếu giảm công sửa mà vẫn giữ được quyền kiểm soát. Với thư thiếu thông tin, thử cho hệ thống hỏi lại đúng một câu.

Để thấy tại sao khác biệt này ảnh hưởng đến ngân sách, [tính thử hiệu quả tăng thêm của AI](../../agents/01-scope.md#bao-gia). Tiếp theo, chọn một yêu cầu khác như đặt lịch kỹ thuật. Hãy tìm dữ kiện tương ứng với SKU, bậc giá, quyền duyệt và khóa chống ghi trùng. Nếu không tìm được, ghi rõ giả định nào của bài báo giá không còn đúng.

**Thử đổi nghiệp vụ.** [Sửa truy vấn tính trùng giá trị báo giá và trích cam kết từ cuộc họp](../../research/industry.md#chuyen-nganh). Bạn sẽ gặp lại hai câu hỏi quen thuộc. Đâu là đơn vị cần đếm? Ai đã thực sự xác nhận?

## Giới hạn và tiêu chuẩn hoàn thành

Sen, Mai, quy tắc, thư và số liệu vận hành đều được tạo cho khóa học. SQLite mô phỏng một dịch vụ duy nhất. Bộ bài không có kết nối CRM, xác thực người dùng, nhà cung cấp email, thuế hay đồng bộ tồn kho thật. Mẫu chỉ xử lý một dòng hàng. Kết quả chạy đúng trên dữ liệu này chưa chứng minh hệ thống dùng được với khách hàng.

Bạn hoàn thành khi một người khác có thể chạy lại từ đầu, làm hỏng một điều kiện quan trọng và nhìn thấy bộ chấm phát hiện lỗi. [Bắt tay vào buổi 1 →](workshop.md)
