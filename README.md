# AI Engineering · 57 bài học và thực hành bằng tiếng Việt

## [Mở website học AI Engineering](https://lehoangnnx.github.io/ai-engineering/)

Chọn **Bắt đầu học** ở lần đầu. Những lần sau, bấm **Học tiếp** để quay lại đoạn đang đọc trên cùng trình duyệt. Khi làm xong bài tập, chọn **Đánh dấu đã học xong**. Nếu đổi máy, dùng mục **Chuyển tiến độ** để tải và nhập tệp JSON.

**Đọc ngay trên GitHub** · [Bài 01 · Viết chương trình Python đầu tiên](lessons/01-python.md) · [Mục lục 40 bài](practice/map.md)

**[Bản đồ kiến thức AI Software Engineer](paths/master/README.md)** · [6 bài chuyên sâu](paths/master/H1.md) · [7 hệ thống doanh nghiệp](projects/systems/README.md)

**[Dự án K1–K4 · Hoàn tiền qua AI Gateway và LangGraph](projects/refund/README.md)** · [Thực hành phân biệt người trả và người nhận](projects/intent/README.md) · [Điều tra 16 lỗi và thử tính chi phí](projects/triage/README.md) · [So sánh 9B và 12B trên 224 câu](projects/triage/results.md). Chạy bản mới bằng `bash projects/refund/run.sh v3` từ thư mục gốc với Docker Compose.

**[Kiến trúc AI trong doanh nghiệp · 4 bài từ báo cáo InfoQ 2026](projects/architecture/README.md)** · [Học từ K1](paths/master/K1.md). Thử mất tuyến model, dừng tiến trình sau khi ghi, đánh giá thay đổi và kiểm tra kiến trúc bằng FINOS CALM.

Nếu đã quen Python và SQL, thử ngay [D1 · Nối hai nguồn thông tin khác quyền](paths/master/D1.md). Mỗi bài D có dữ liệu giả, một hàm cần viết và bộ kiểm tra chạy tại máy.

**[Chạy 7 dự án với công nghệ thật](projects/field/README.md)** · [Kết quả và lỗi đã gặp](projects/field/results.md) · [Chọn dự án trên GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/workflows/field.yml)

Bạn có thể bắt đầu với PDF và OCR ở D3, hoặc thử D1 với Neo4j, embedding và LLM. Mỗi dự án có một lệnh chạy độc lập. Các bài tập logic ban đầu vẫn dùng được khi không có mạng.

**Bạn đã biết lập trình?** [Bắt đầu dự án trợ lý báo giá B2B](projects/quotes/README.md). Tái hiện một báo giá hụt 300.000 đồng, sửa ba hàm, chạy thử khi mất kết nối và quyết định có nên triển khai. [40 tình huống theo bài](projects/quotes/cases.md) · [Từ JD và hệ thống doanh nghiệp đến bài tập](research/industry.md)

Một khách viết “hoàn tiền” hai lần trong cùng một tin. Nên đếm là một hay hai? Bạn sẽ viết chương trình đếm tin nhắn, kiểm tra bằng dữ liệu mẫu rồi dùng SQL để xử lý trường hợp một khách gửi nhiều tin.

## Nếu bạn học trực tiếp trên GitHub

1. Mở [bài 01](lessons/01-python.md). Thử trả lời câu hỏi đầu bài ngay trên GitHub. Nếu chỉ có 10 phút, bắt đầu từ đó.
2. Khi có máy tính, làm lần lượt các mục 1–4. Chạy chương trình, kiểm tra kết quả và tự thêm một ca kiểm thử. Bạn cần Python và Git. Phần này chưa cần API key, Docker hay GPU.
3. Đến **Trước khi sang bài tiếp theo**, tự trả lời rồi mở đáp án. Khi giải thích được kết quả bài làm, bấm **Bài tiếp theo**. Nếu dừng ở đây, hãy mở bài kế rồi lưu trang đó vào dấu trang của trình duyệt.

[Hướng dẫn lưu tiến độ trên máy](practice/map.md#tien-do) · [Tra thuật ngữ](reference/glossary.md)

## Bạn sẽ làm được gì sau mỗi chặng?

Học từ trên xuống. Sau bài 20 là A1, tức bài thứ 21. Các mã chữ giúp bạn tra lại bài khi đọc tài liệu và chạy lệnh.

| Thứ tự | Chặng | Việc bạn sẽ tự làm |
|---|---|---|
| 01–06 | [Python, dữ liệu và cách mô hình học](practice/map.md#chang-1) | Viết hàm đếm tin, huấn luyện mô hình phân loại và đo sai số |
| 07–12 | [Ứng dụng LLM, RAG và công cụ](practice/map.md#chang-2) | Kiểm tra câu trả lời, tìm nguồn và xử lý khi dịch vụ mất phản hồi |
| 13–20 | [Vận hành và cải tiến mô hình](practice/map.md#chang-3) | Đo chi phí, kiểm tra quyền, dự trù bộ nhớ và thiết kế thí nghiệm |
| 21–28 | [Agent và harness](practice/map.md#chang-4) | Giới hạn quyền của agent, phục hồi sau lỗi và phát hiện thao tác bị lặp |
| 29–34 | [Bộ nhớ, MCP và truy xuất](practice/map.md#chang-5) | Tái hiện lỗi dữ liệu cũ, chạy hai tiến trình và kiểm tra kết quả tìm kiếm |
| 35–40 | [Giao dịch, hiệu năng và đánh giá](practice/map.md#chang-6) | Thử gửi lại sự kiện, đo độ trễ và tìm lỗi bộ chấm bỏ lọt |
| 41–46 | [Cơ chế bên trong hệ thống AI](paths/master/README.md) | Chẩn đoán lỗi ML, chọn cách truy xuất, thiết kế harness và đánh giá |
| 47–53 | [Bảy hệ thống doanh nghiệp](projects/systems/README.md) | Viết bảy hàm, chạy 42 ca kiểm tra và bảo vệ một dự án |
| 54–57 | [Kiến trúc AI trong doanh nghiệp](projects/architecture/README.md) | Kiểm soát dữ liệu, đối soát giao dịch, xét phát hành và duyệt kiến trúc |

## Khi cần thực hành thêm

- [Thư viện lab, nghiên cứu và dự án](RESOURCES.md) gồm các ví dụ chạy ngoại tuyến, nguồn tham khảo và gợi ý làm portfolio.
- [Lab tích hợp với LLM thật](live/README.md) dùng MCP SDK, PostgreSQL và pgvector. Nên học xong bài P2 và R2 trước khi chạy.
- [Lịch học theo tuần và vai trò](paths/README.md) dành cho người muốn chọn một phần của khóa học.

[Cách thêm bài và cập nhật website](web/README.md)

## Phạm vi và cách tham gia

Đây là giáo trình tự học AI Engineering bằng tiếng Việt, tập trung vào kỹ năng đưa mô hình vào phần mềm. Các nhánh huấn luyện lớn, GPU và nghiên cứu cung cấp kiến thức, ví dụ tính toán và hướng thực nghiệm. Muốn làm chuyên sâu cần thực hành thêm trên dữ liệu và hạ tầng phù hợp. Đối chiếu API với phiên bản đang dùng trước khi áp dụng.

Tài liệu và dữ liệu minh họa được biên soạn với hỗ trợ của AI. Nguồn đọc sâu nằm cuối mỗi bài. Nếu thấy một phép tính sai hoặc ví dụ khó tái hiện, hãy [báo lỗi](https://github.com/lehoangnnx/ai-engineering/issues/new/choose) kèm phản ví dụ hoặc [đọc cách đóng góp](CONTRIBUTING.md). Không đăng dữ liệu riêng tư vào issue.

**Mốc biên soạn và khảo sát** · 01/01/2027
