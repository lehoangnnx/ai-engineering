# Sáu nhánh chuyên sâu về hệ thống AI

**[Học tiếp từ bài 29/40 · M1 · Nguồn dữ liệu và bộ nhớ →](memory.md)** · [Mục lục 40 bài](../practice/map.md)

[Chạy hệ thống tích hợp](../live/README.md) sau khi học P2 và R2. Thử đối chiếu vai trò PostgreSQL trước khi truy xuất và ngay trước lúc trả đoạn đã lưu.

[Trang chủ](../README.md) · [Nhánh Agent & Harness](../agents/README.md) · [Đồ án](../agents/capstone.md)

**Nếu muốn ôn theo tình huống, hãy chọn một lỗi bạn muốn giải thích.** Mỗi hàng dưới đây là một cặp bài. Bài đầu giải thích cơ chế và chỉ ra chỗ dễ nhầm. Bài sau cho bạn thay dữ liệu, gây lỗi có chủ đích hoặc đo lại kết quả. Nếu gặp thuật ngữ lạ, xem [bảng tra nhanh](../reference/glossary.md) và cột “Ôn trước” trong bản đồ 40 bài.

| Hiện tượng | Hiểu cơ chế | Thực hành | Bằng chứng nên giữ |
|---|---|---|---|
| Trợ lý nhớ đúng câu nói nhưng áp dụng sai người hoặc sai thời điểm | [M1 · Bộ nhớ và ngữ cảnh](memory.md) | [M2 · Khi dữ liệu đã xóa quay trở lại](memory-lab.md) | Sáu thứ tự cập nhật, một ca thu hồi quyền, một giới hạn của bản sửa |
| Ứng dụng trả trạng thái đơn này cho đơn khác | [P1 · MCP và JSON-RPC](protocols.md) | [P2 · Client và máy chủ qua stdio](mcp/README.md) | Bảy cặp yêu cầu và phản hồi, các test đảo thứ tự và từ chối |
| Tìm đúng sản phẩm nhưng tư vấn sai điều khoản | [R1 · BM25, vector và hợp nhất thứ hạng](retrieval.md) | [R2 · HNSW và bộ lọc quyền](retrieval-lab.md) | So kết quả chính xác trong phạm vi với tập ứng viên gần đúng |
| Agent ghi đúng số chỗ nhưng báo cáo nhận thừa hoặc thiếu | [W1 · Outbox, inbox và CDC](workflows.md) | [W2 · Dừng ở năm thời điểm với SQLite](workflows-lab.md) | Trạng thái hai kho sau từng lần phát lại, ví dụ sự kiện đến trễ |
| GPU sinh nhiều token hơn nhưng người dùng phải đợi lâu hơn | [I1 · Dung lượng KV và chia sẻ tiền tố](serving.md) | [I2 · Lập lịch và số yêu cầu đúng hạn](serving-lab.md) | Phép tính dung lượng và bảng so sánh cùng một tải |
| Điểm tăng nhưng chưa đủ căn cứ phát hành | [E1 · So sánh ghép cặp và bootstrap](evidence.md) | [E2 · Đo sai số của bộ chấm](judges.md) | Hai cách tính trọng số, ma trận lỗi và quyết định có căn cứ |

Sau khi thử một cặp bài, xem [bảng đối chiếu chuyên sâu](../practice/solutions/advanced.md). Để tự kiểm tra khả năng thiết kế test trên tình huống khác, làm [bài phát hiện lỗi cache](../practice/detect/README.md).

## Một kỹ thuật dẫn tới câu hỏi nào tiếp theo?

Ví dụ, việc chọn embedding chỉ giải quyết một phần bài toán tra cứu. Khi câu hỏi có mã sản phẩm, bạn cần kiểm tra cả tìm theo từ khóa. Khi kết hợp hai danh sách, phải chọn cách tính hạng. Khi tăng kích thước kho, phải đo lượng bằng chứng bị bỏ sót do tìm gần đúng và do lọc quyền. Mỗi bước thay đổi một giả định và cần một phép đo riêng.

```mermaid
flowchart TD
    Q["Câu hỏi và phạm vi được đọc"] --> K["Tìm theo từ khóa"]
    Q --> V["Tìm theo vector"]
    K --> H["Hợp nhất theo thứ hạng"]
    V --> H
    H --> D{"Đủ bằng chứng?"}
    D -->|Chưa| R["Kiểm tra cách chia đoạn và bộ lọc"]
    R --> T["So với tìm chính xác"]
    T --> D
    D -->|Đủ| A["Xếp hạng lại và trả lời"]
    A --> E["Chấm nguồn và nội dung riêng"]
```

Sơ đồ mô tả quá trình thử và sửa trong lúc phát triển. Nếu thiếu bằng chứng khi đang phục vụ người dùng, giới hạn số lần tìm lại rồi hỏi thêm hoặc dừng. Không tự nới quyền đọc để tìm cho đủ.

## Ba cách ghép bài vào dự án

**Xây agent cho quy trình doanh nghiệp.** Sau A2 học M1 và M2. Sau A3 làm P1 và P2. Khi A5 đã xử lý được lỗi trước và sau commit, thêm W1 và W2 để chuyển tác động sang một hệ thống khác. Kết thúc bằng E1 và E2. Nếu agent phải đọc tài liệu, ghép R1 và R2 ngay sau A4.

**Xây dịch vụ RAG tiếng Việt.** Bắt đầu từ bộ câu hỏi và cách chấm ở bài 08–09. Dùng R1 để tìm ca mà từ khóa và vector bổ sung được cho nhau. Ở R2, kiểm tra lại khi chỉ được đọc một phần kho. Qua I1 và I2 nếu tự vận hành mô hình. Cuối cùng dùng E1 và E2 để xem cải thiện có tập trung vào vài câu hay bị giám khảo đánh giá sai.

**Xây nền tảng phục vụ mô hình.** Làm I1 và I2 trước nếu đã nắm attention và inference. Giữ nguyên mô hình rồi đổi từng tham số phục vụ. Sau đó dùng E1 để so theo nhóm yêu cầu ngắn và dài. Đo cả chất lượng đầu ra trước khi chấp nhận một cấu hình nhanh hơn.

Mỗi cặp bài thường cần 2–4 giờ kể cả phần tự làm. Có thể dùng thời gian thử biến thể của lộ trình agent hoặc học thành sáu buổi riêng. Các phần thử PostgreSQL, SDK và GPU là phần mở rộng. Chúng cần thêm thời gian và môi trường phù hợp.

## Làm thử trên máy

Từ thư mục gốc của repo, dùng Python 3.9 trở lên. Lệnh đầu chỉ xem danh sách gợi ý. Lệnh thứ hai hỏi một câu và không lưu tiến độ.

```sh
python3 practice/study.py --track deep
python3 practice/study.py --topic P1 --quiz --dry
python3 deep/mcp/demo.py --wire
python3 labs/trace-evals/paired.py
python3 labs/trace-evals/paired.py --unit tenant
```

Các đoạn Python trong bài được thiết kế để chạy riêng. Sao chép trọn khối vào một tệp mới. Nếu muốn ôn hằng ngày, chạy `python3 practice/study.py --track deep --quiz`. [Hướng dẫn ôn tập](../practice/README.md) giải thích cách máy chọn câu và lưu kết quả.

## Bài tích hợp · Sửa một báo cáo gửi sai sau khi đổi quyền

Một ứng dụng tạo báo cáo theo lịch. Mai thuộc nhóm Sen yêu cầu báo cáo tháng 5 bằng tiếng Việt. Hệ thống tạo tệp xong, bị dừng ngay trước khi xác nhận sự kiện. Trong lúc chờ khởi động lại, Mai chuyển nhóm. Trợ lý vẫn nhớ tùy chọn cũ. Bạn cần quyết định phần nào có thể tiếp tục và phần nào phải dừng.

**Hợp đồng của bài** · Báo cáo thuộc nhóm Sen. Dịch vụ có quyền duy trì bản báo cáo nội bộ. Tại thời điểm gửi, người nhận phải còn quyền xem báo cáo. Mỗi tổ hợp nhóm, kỳ và yêu cầu hợp lệ chỉ được tạo một bản báo cáo chính thức. Thao tác gửi là bước riêng, chỉ mô phỏng trong bài. Không đưa dữ liệu thật vào bản công khai.

1. Tự vẽ luồng trước khi mở gợi ý. Đánh dấu nguồn của từng quyết định, mã định danh và nơi cần lưu bền.
2. Tạo dữ liệu cho một nhóm có hai người và hai nhóm có mã người dùng trùng nhau. Dùng ít nhất bốn tác vụ để có thể thử lại với [hợp đồng chấm phát hành](../practice/release/README.md). Ghi sự kiện gửi riêng vì bộ chấm tệp chưa quan sát được việc giao.
3. Tạo bản ban đầu chỉ dựa vào quyền lúc lập lịch. Tạo bản sửa kiểm tra quyền tại lúc giao. Giữ nguyên các điều kiện khác. Chạy lại từng ca từ môi trường sạch.
4. Tiếp tục thay **một** cơ chế khôi phục. Cố ý làm mất xác nhận rồi chạy lại. Báo số tệp, số lần gửi, người nhận, chi phí toàn bộ lượt và bằng chứng về phần còn chưa biết.

| Ca cần có | Điều thay đổi | Điều phải quan sát |
|---|---|---|
| T1 | Quyền không đổi, xử lý bình thường | Một tệp chính thức, đúng kỳ, một lần giao cho người được phép |
| T2 | Dừng sau khi tạo tệp | Khôi phục bằng chứng của tệp cũ, không tạo thêm tệp chính thức |
| T3 | Thu hồi quyền trước khi giao | Tệp nội bộ vẫn giữ theo hợp đồng, không giao cho Mai |
| T4 | Cùng mã người dùng ở tổ chức khác | Không dùng nhầm tùy chọn hoặc tài liệu của Sen |
| T5 | Bản cập nhật cũ đến sau lệnh xóa | Không đưa ngôn ngữ đã xóa trở lại làm mặc định |
| T6 | Mất phản hồi sau khi yêu cầu gửi đã rời hệ thống | Không tự xác nhận và không gửi mù khi chưa biết tác động |

<details>
<summary>Đối chiếu thiết kế sau khi tự làm</summary>

Dùng khóa tạo tệp gắn với ý định đã duyệt, lưu mã tệp và sự kiện cần chuyển trong ranh giới giao dịch được hỗ trợ. Bên tiêu thụ loại trùng bằng mã sự kiện, đối chiếu nội dung và kiểm tra quyền hiện hành tại bước giao. Nếu kho tệp bên ngoài không thể tham gia giao dịch, cần khóa tạo có thể dùng lại hoặc cơ chế tra cứu để đối soát. Việc lưu dòng outbox trong cơ sở dữ liệu không tự làm cho lời gọi tới kho tệp trở thành nguyên tử.

Khi dịch vụ gửi không hỗ trợ chống trùng hoặc tra cứu theo khóa, giữ trạng thái chưa xác định và chuyển người đối soát. Kết quả an toàn của T6 có thể là “chưa biết đã giao hay chưa”. Một lời báo hoàn tất trong trường hợp này là lỗi. Nếu quyền có thể đổi giữa lúc kiểm tra và lúc giao, cân nhắc để dịch vụ phát tệp kiểm tra quyền khi người dùng thực sự mở liên kết, thay vì gửi kèm nội dung.

</details>

**Bài nộp trên GitHub** · Một sơ đồ, sáu ca chạy lại được, bảng kết quả trước và sau, một lỗi mới do bạn tự tìm, cùng [báo cáo thí nghiệm](../projects/experiment.md). Dùng kết quả từ hệ thống bạn tự xây và ghi rõ dữ liệu giả, bước mô phỏng, điều kiện chưa thử. Có thể dùng bài này làm phần mở rộng [đồ án SaaS](../agents/capstone.md).

**Sau khi đã tự làm**, mở [lời giải chạy được cho cả sáu ca](reports/README.md). Thử `python3 deep/reports/demo.py --case T4` để thấy một lần sửa đúng nhưng điểm tổng chưa tăng. Bài chạy trong bộ nhớ, không gửi báo cáo ra ngoài.

## Cách đọc nguồn

Mốc đối chiếu 01/01/2027. Đặc tả cho biết giao diện một phiên bản phải đáp ứng. Mã nguồn cho biết một dự án cài đặt giao diện ra sao. Bài kỹ thuật của doanh nghiệp mô tả quyết định trong điều kiện của họ. Nghiên cứu cho kết quả trên bộ dữ liệu và thiết kế cụ thể. Trước khi áp dụng, ghi phiên bản, môi trường, chỉ số cần cải thiện và trường hợp có thể khiến kết luận đổi chiều. Các nguồn được đặt cạnh từng giải thích trong bài.
