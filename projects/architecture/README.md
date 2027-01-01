# Kiến trúc AI trong doanh nghiệp · Từ đề xuất đến biên nhận

[Học K1](../../paths/master/K1.md) · [Bản đồ khóa học](../../paths/master/README.md) · [Chạy bảy dự án](../field/README.md) · [Báo cáo gốc của InfoQ](https://www.infoq.com/articles/architecture-trends-2026/)

**[Chạy dự án hoàn tiền K1–K4](../refund/README.md)** · [Kết quả chạy thật](../refund/results.md). Bắt đầu ở đây nếu đã có Docker. Bốn thí nghiệm Python bên dưới vẫn dùng được khi không có mạng.

Bạn phụ trách một trợ lý xử lý yêu cầu hoàn tiền. Khi model nội bộ bị gián đoạn, có được chuyển dữ liệu cho dịch vụ bên ngoài? Khi bên nhận đã ghi tiền nhưng ứng dụng chưa kịp nhận phản hồi, nhân viên sẽ làm gì? Nếu agent đề xuất sửa mã để bỏ bước chờ, ai có thể chặn thay đổi đó?

Hãy viết câu trả lời của bạn trước khi chạy. Sau bốn bài, nộp một quyết định kiến trúc có thể bảo vệ bằng test, dữ liệu thực nghiệm và quy trình xử lý sự cố.

| Bài | Làm gì trong buổi học? | Sản phẩm mang đi review |
|---|---|---|
| [K1 · AI Gateway](../../paths/master/K1.md) | Làm mất tuyến xử lý nội bộ | Ma trận quyền đọc, đích xử lý và ngân sách |
| [K2 · Durable Execution](../../paths/master/K2.md) | Dừng tiến trình sau khi bên nhận đã ghi | Bảng đối soát và quy tắc gửi lại |
| [K3 · Continuous Evaluation](../../paths/master/K3.md) | Chấm lại bằng chứng D5–D7 | Quyết định thử giới hạn, giữ hoặc chặn |
| [K4 · Architecture as Code](../../paths/master/K4.md) | Kiểm tra thiết kế và phát hiện đường gọi sai | Đặc tả, mô hình CALM và ADR |

## Đọc báo cáo 2026 với tư cách người thiết kế hệ thống

Ngày 24/12/2026, nhóm biên tập InfoQ công bố [Software Architecture and Design Trends Report](https://www.infoq.com/articles/architecture-trends-2026/). Họ tổng hợp từ quan sát, trao đổi trong ngành, bài viết và kinh nghiệm. Vị trí trên biểu đồ thể hiện nhận định của nhóm về mức độ tiếp nhận. Không dùng nó để suy ra tỷ lệ tuyển dụng, xếp hạng hiệu quả hay dự báo chắc chắn cho một doanh nghiệp.

Thay đổi đáng chú ý là tách chủ đề agent thành bốn câu hỏi riêng. **Ngữ cảnh** trả lời agent được biết gì ở bước hiện tại. **Harness** cung cấp công cụ, trạng thái, giới hạn và kiểm chứng. **Kiến trúc vận hành** quy định dịch vụ nào giữ quyền quyết định và ai xử lý sự cố. **Đánh giá liên tục** kết nối bằng chứng trước khi phát hành với hậu quả sau khi người dùng tiếp xúc.

Báo cáo cũng chỉ ra hai vị trí của AI trong doanh nghiệp. Ở D2, agent là thành phần của sản phẩm. Ở D5, agent tham gia tạo ra sản phẩm. Một bên cần kiểm soát quyền ghi vào sổ. Bên kia phải kiểm soát quyền sửa mã, sửa test và phát hành. Nếu cùng một agent có thể thay cả quy tắc lẫn bằng chứng xác nhận quy tắc, người duyệt cần một nguồn kiểm tra độc lập.

| Nhóm theo InfoQ | Chủ đề chọn lọc | Cách vận dụng trong khóa học |
|---|---|---|
| Innovators | Gateway, harness, đánh giá liên tục, tự động hóa quy trình làm phần mềm | K1, K3, K4. Tách kiểm soát lâu dài khỏi phần bù cho hạn chế của model |
| Innovators | Chủ quyền số, an toàn hệ thống, CALM | Kiểm kê phụ thuộc, giới hạn nơi xử lý, kiểm tra kiến trúc trong CI |
| Early Adopters | Ngữ cảnh, agent có phạm vi, MCP, A2A, phục hồi, phát triển theo đặc tả | H3, H4 và K1–K4. Viết rõ quyền từng dịch vụ, kiểm tra sau sự cố |
| Early Adopters | Model nhỏ, quyền riêng tư, phần mềm xanh, kiến trúc theo cell | Đánh giá riêng chất lượng, phạm vi ảnh hưởng, chi phí và năng lượng trên tác vụ hoàn tất |
| Early Majority | RAG, lập trình có AI hỗ trợ, dữ liệu, tổ chức và kỹ thuật | D1 và D5. Xác định chủ nguồn dữ liệu, chủ quy trình duyệt và thời gian chờ |
| Late Majority | LLM, OpenTelemetry, ADR và nền tảng dùng chung | Gắn phiên bản, nối trace qua dịch vụ, lưu lý do chọn thiết kế |

Các ứng dụng trong cột cuối là đề xuất của giáo trình. Ví dụ, một công ty có hai nhóm backend có thể bắt đầu với module chính sách trong cùng ứng dụng, tách khi nhiều nhóm cần dùng chung. Nếu chọn chia thành các cell phục vụ các nhóm khách độc lập, hãy liệt kê dịch vụ dùng chung có thể làm mọi cell ngừng hoạt động cùng lúc. Không cần tách dịch vụ chỉ vì một chủ đề xuất hiện trên biểu đồ.

**Đọc cả những chủ đề biến mất.** InfoQ giải thích một số công nghệ như HTTP/2 và gRPC đã rất phổ biến, trong khi một số chủ đề khác ít thu hút thảo luận hơn trong kỳ khảo sát của họ. Một mục biến mất khỏi biểu đồ không phải lý do để loại công nghệ đó khỏi sản phẩm. Hãy đánh giá bằng yêu cầu tương thích, năng lực đội ngũ và chi phí chuyển đổi.

## Chạy thử trên máy

Dùng Python 3.11 trở lên từ thư mục gốc của repo. Bốn bài chạy độc lập, chỉ dùng thư viện chuẩn và dữ liệu mẫu trong Git. Không cần tài khoản model hoặc Docker. Có thể truyền một mã như `K2` sau tên chương trình để chỉ chạy bài đó.

```bash
python3 -B projects/architecture/workshop.py
python3 -B projects/architecture/test_workshop.py -v
```

| Bài | Kết quả đối chiếu | Giới hạn |
|---|---|---|
| K1 | Nội bộ mất tuyến → review. Công khai mất tuyến → external | Hàm chọn tuyến, không gửi yêu cầu mạng |
| K2 | unknown → confirmed → confirmed, đúng một bản ghi 2.150.000 | Tiến trình con dừng thật, đối tác là SQLite tạm |
| K3 | 9 lỗi từ xuống 2, NDCG tăng 0,00614, cả hai cần xem lại | Tính từ [log đã lưu](../field/results.md), chưa có thử nghiệm người dùng mới |
| K4 | Phát hiện cạnh agent → provider | Mẫu quan sát chủ động cài lỗi, không phải trace production |

[Mã nguồn](workshop.py) · [12 kiểm thử](test_workshop.py) · [Mô hình CALM](refund.json) · [Quy trình CI](../../.github/workflows/check.yml). Bộ CLI chính thức trong K4 cần Node.js và npm. Các bài K mở rộng bảy dự án D. Từng thí nghiệm cô lập một rủi ro. [Dự án tích hợp](../refund/README.md) nối các phần qua dịch vụ HTTP, model thật và sổ giao dịch thử nghiệm.

## Áp dụng vào cả bảy dự án

| Dự án | Sự cố cần thử | Bằng chứng cần giữ |
|---|---|---|
| [D1](../../paths/master/D1.md) | Nguồn bị thu hồi sau khi tạo tóm tắt | Phiên bản nguồn, quyết định quyền, số lần trả thông tin cũ |
| [D2](../../paths/master/D2.md) | Phản hồi mất sau khi ghi | Khóa nghiệp vụ, biên nhận và lịch sử đối soát |
| [D3](../../paths/master/D3.md) | Dịch vụ OCR phụ nằm ngoài vùng cho phép | Quyết định tuyến và chứng cứ chưa gửi ảnh |
| [D4](../../paths/master/D4.md) | Đổi định nghĩa doanh thu trong khi cache cũ còn sống | Phiên bản chỉ số, thời gian hiệu lực, kết quả SQL đối chứng |
| [D5](../../paths/master/D5.md) | Agent muốn sửa cả quy tắc kiểm tra lẫn mã giải | Diff, kết quả bộ test độc lập và chủ thể duyệt |
| [D6](../../paths/master/D6.md) | Model nghe lại tốt hơn nhưng người gọi vẫn nhắc lại | Độ trễ, tỷ lệ nhắc lại, nhóm ngôn ngữ và mẫu số |
| [D7](../../paths/master/D7.md) | Điểm trung bình tăng nhưng khách mới không cải thiện | So theo nhóm, độ phủ, mốc dữ liệu và thiết kế thử nghiệm |

**Hai việc nên giao cho nhóm nền tảng.** Với [OpenTelemetry](https://opentelemetry.io/docs/concepts/signals/traces/), nối các span truy xuất, chọn tuyến, gọi model và đối soát bằng trace ID. Ghi mã quyết định cùng phiên bản chính sách, tránh ghi nguyên prompt, token truy cập hoặc nội dung hóa đơn. Dữ liệu trace có thể bị lấy mẫu, nên sổ giao dịch vẫn phải đủ để kiểm toán riêng.

Với khả năng thay đổi công nghệ bảo vệ dữ liệu, tham khảo [chương trình chuyển đổi của NIST NCCoE](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc). Bắt đầu bằng kiểm kê chứng thư, thư viện, dịch vụ quản lý khóa, thời gian cần giữ bí mật và người chịu trách nhiệm nâng cấp. Lập kế hoạch kiểm tra tương thích và quay lui với nhà cung cấp. Đây là bài tập quản trị phụ thuộc, không cần tự viết thuật toán mật mã.

<a id="bao-ve"></a>

## Bảo vệ thiết kế trong mười phút

Dùng đúng một hồ sơ giả. Nộp đặc tả một trang, sơ đồ kết nối, một ADR và kết quả trước/sau của một ca lỗi do bạn thêm. Người chấm có thể chọn ngẫu nhiên một biến thể để yêu cầu chạy lại.

| Điểm | Tiêu chí |
|---|---|
| 2 | Giải thích ai được đọc, dữ liệu được đi đâu và hệ thống làm gì khi mất tuyến |
| 2 | Chứng minh số tác động tại bên nhận sau sự cố, có cả ca chưa rõ kết quả |
| 2 | Chọn đúng đơn vị đánh giá, nêu điều kiện chặn và điều kiện quay lui |
| 2 | Kiểm tra được một thay đổi kiến trúc sai và phân biệt mô tả với thực thi |
| 2 | Người khác tái lập ca thử bằng một lệnh và hiểu giới hạn còn lại |

Nếu hệ thống lộ dữ liệu sai tổ chức hoặc ghi hai lần cho một ý định, cần sửa và chạy lại trước khi đề nghị phát hành dù tổng điểm cao. [Bắt đầu K1](../../paths/master/K1.md) · [Xem lại D2](../../paths/master/D2.md#chay-that)
