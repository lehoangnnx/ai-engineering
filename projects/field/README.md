# Bảy dự án AI chạy từ đầu đến cuối

[Bản đồ 57 bài](../../paths/master/README.md) · [Bộ bài tập không cần mạng](../systems/README.md) · [Báo cáo chạy thật](results.md) · [GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/workflows/field.yml)

Nên bắt đầu với **D1** nếu đã làm backend, **D3** nếu mới học và muốn thấy ngay một kết quả có thể kiểm tra bằng mắt. Các dự án chạy độc lập. Mỗi bài D có hai mức. Mức đầu chỉ cần Python để luyện logic. Mức thứ hai dùng dịch vụ, mô hình hoặc công cụ thật trên máy Linux tạm. Luôn ghi rõ mức nào đã chạy khi đưa lên portfolio.

| Dự án và hướng dẫn | Luồng bạn sẽ kiểm tra | Đầu ra |
|---|---|---|
| [D1 · Hỏi đáp liên phòng ban](../../paths/master/D1.md#chay-that) | Câu tiếng Việt → EmbeddingGemma → Neo4j → Qwen → kiểm lại quyền | ID hai chứng cứ và kết quả sau thu hồi |
| [D2 · Hoàn tiền](../../paths/master/D2.md#chay-that) | Phân loại → MCP stdio → LangGraph → lưu checkpoint → duyệt → PostgreSQL | Sổ hoàn tiền và outbox sau khi thử lại |
| [D3 · Đọc hóa đơn](../../paths/master/D3.md#chay-that) | PDF → Poppler → Tesseract → Pydantic → SQLite | Ba tệp PDF, số đọc được và quyết định từng chứng từ |
| [D4 · Phân tích bán hàng](../../paths/master/D4.md#chay-that) | Câu hỏi → chỉ số có kiểu → SQL tham số hóa → PostgreSQL RLS → SVG | Truy vấn được phép, ca chuyển duyệt và biểu đồ |
| [D5 · Sửa lỗi phần mềm](../../paths/master/D5.md#chay-that) | Git → pytest đỏ → Qwen → kiểm tra AST → sửa file → pytest | Diff và nhật ký các lần thử |
| [D6 · Tổng đài thử nghiệm](../../paths/master/D6.md#chay-that) | Giọng tổng hợp → WebRTC → Whisper → xử lý lượt → TTS → WebRTC | Sáu tệp WAV đã nhận, transcript, số gói và độ trễ |
| [D7 · Tìm kiếm và gợi ý](../../paths/master/D7.md#chay-that) | PostgreSQL và pgvector cho sản phẩm tiếng Việt, MovieLens cho xếp hạng cá nhân | Top-k, Recall@10, NDCG@10, độ phủ và phân nhóm |

## Học liên tục qua bảy dự án

Nếu muốn xây hệ thống tự động hóa cho doanh nghiệp, hãy đi theo ba chặng. Sau mỗi chặng, thử giải thích cho đồng nghiệp xem lỗi nào hệ thống tự phát hiện được, lỗi nào vẫn cần người kiểm tra.

| Chặng | Thứ tự | Bài nộp để chuyển chặng |
|---|---|---|
| Kiểm chứng dữ liệu | D3 → D4 | Hai ví dụ trong đó dữ liệu đọc đúng nhưng phép tính nghiệp vụ có thể sai. Nộp ảnh, truy vấn và tổng kiểm tra bằng tay |
| Giới hạn quyền của agent | D1 → D2 → D5 | Vẽ nơi kiểm tra quyền đọc, nơi cho phép ghi và nơi quyết định bản sửa có thể được duyệt. Thử thu hồi quyền hoặc thay đổi dữ liệu ngay trước khi ghi |
| Đo trải nghiệm | D6 → D7 | Kèm kết quả gốc, một phương án thay đổi và phân tích nhóm nào được lợi, nhóm nào chưa có bằng chứng |

**Đồ án ghép D1, D2 và D3.** Một nhân viên nhận hóa đơn cùng yêu cầu hoàn tiền. Dùng lại các thành phần để thiết kế một luồng mới. Đây là bài tự làm, chưa có trong kết quả bảy job.

1. Tạo mã hồ sơ giả. Chỉ chuyển các trường đã xác thực cùng ID chứng từ. Dừng khi tổng dòng sai hoặc thiếu dữ liệu.
2. Tạo hai nguồn chính sách mẫu trong đồ thị. Mỗi nguồn phải đúng tổ chức, còn hiệu lực và người đang xử lý có quyền xem. Thiếu một nguồn thì chờ bổ sung.
3. Chụp lại phiên bản đơn, phiên bản chính sách và số tiền khi yêu cầu duyệt. Đọc lại ngay trước khi ghi. Nếu có thay đổi, hủy hiệu lực lần xác nhận cũ.
4. Thử một luồng hợp lệ, một lần thu hồi quyền, một chứng từ sai, một thay đổi giá trong lúc chờ và một lần gửi lại. Kết quả cuối phải có đúng một khoản hoàn cho yêu cầu hợp lệ, không có dòng nào do ba ca bị chặn và không phát sinh thêm tiền vì gửi lại. Chỉ dùng sổ thử nghiệm.

**[Dự án nối tiếp D2 · Hoàn tiền qua gateway, checkpoint và biên nhận HTTP](../refund/README.md)** · [Đối chiếu số liệu](../refund/results.md).

**Sau khi chạy D1–D7**, học [bốn bài về kiến trúc](../architecture/README.md) để thử sự cố và quyết định khi nào một thay đổi đủ điều kiện phát hành.

## Không cài gì trên máy

1. Mở [các lần chạy công khai](https://github.com/lehoangnnx/ai-engineering/actions/workflows/field.yml). Chọn một lần chạy rồi chọn job theo mã bài, chẳng hạn `field (D3)`.
2. Mở bước **Run isolated project**. Tìm dòng `FIELD`. Đọc trường `result` trước khi xem [phần phân tích](results.md). Dòng này do chương trình in sau khi hoàn tất. Một job thất bại trước đó có thể chỉ có traceback.
3. Để xem tệp, đăng nhập GitHub rồi mở phần Artifacts ở trang tổng kết của lần chạy. Chọn `report-D3` hoặc mã tương ứng. Artifact được cấu hình lưu 14 ngày. Các bản ghi JSON chọn lọc trong Git vẫn xem được sau thời hạn này.
4. Muốn tự sửa và chạy, fork repo, bật Actions trên fork nếu đang tắt, chọn **Seven applied AI projects → Run workflow** và chọn một bài. Dùng branch riêng. Kiểm tra hạn mức Actions của tài khoản trước khi chạy nhiều lượt. Workflow chỉ yêu cầu quyền đọc nội dung. Không cần secret hoặc API trả phí.

## Dựng lại trên máy Linux sạch

Môi trường đã dùng là Ubuntu 24.04 x86-64 với Python 3.12. Cần mạng để tải gói, Docker image, model và dữ liệu. Chỉ cài các gói hệ thống cần cho bài đã chọn. Ví dụ D3 và D6 không cần Docker.

```bash
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
sudo apt-get update
sudo apt-get install -y python3.12-venv git
# D3
sudo apt-get install -y tesseract-ocr tesseract-ocr-eng poppler-utils fonts-dejavu-core
# D6
sudo apt-get install -y espeak-ng
bash projects/field/run.sh D3
cat projects/field/out/D3.json
```

Với D1, D2, D4, D5 và D7 cần Docker Engine đang hoạt động, có quyền tạo container Linux tạm. Kiểm tra bằng `docker info` rồi thay D3 bằng mã cần học. D6 dùng Python 3.12 vì có `audioop` và tải hai model Whisper từ Hugging Face để đối chiếu kết quả. Nếu chỉ có điện thoại, hãy xem artifact và thử dự đoán kết quả. Terminal trong môi trường khác có thể cần thay cách cài đặt.

[run.sh](run.sh) tạo venv riêng, kiểm tra phụ thuộc, ghi phiên bản đã cài và dọn venv sau khi chạy. [launch.py](launch.py) dùng lại trình khởi tạo dịch vụ của [lab gốc](../../live/run.py). Docker dùng cổng ngẫu nhiên trên loopback. Container không gắn thư mục dữ liệu của bạn. Lúc thoát bình thường hoặc khi gặp ngoại lệ bên trong phiên, chương trình đóng và xóa các container vừa tạo. Docker có thể giữ lại image đã tải. Nếu máy mất điện hoặc tiến trình bị dừng cưỡng bức, kiểm tra container còn lại bằng đúng ID của lần chạy.

**Phân biệt dữ liệu.** D1–D6 dùng dữ liệu giả, gồm cả giọng nói do máy tạo. D7 tải trực tiếp [MovieLens 100K](https://grouplens.org/datasets/movielens/100k/) về bộ nhớ để nghiên cứu. Chỉ lưu kết quả tổng hợp, không phân phối lại tập phim hoặc lịch sử cá nhân. Xem [điều kiện sử dụng](https://files.grouplens.org/datasets/movielens/ml-100k/README) trước khi áp dụng ngoài nghiên cứu phi thương mại. Ví dụ sản phẩm tiếng Việt ở D7 là bộ riêng, không ghép danh tính với dữ liệu phim.

## Làm bài như một kỹ sư phụ trách hệ thống

**Lượt 1.** Lưu mã commit, báo cáo, digest của model, danh sách gói và một dự đoán mà bạn có thể kiểm tra. Thời gian toàn chương trình có thể gồm cả tải Docker image và model. Không dùng số đó làm độ trễ API.

**Lượt 2.** Chọn một lỗi nêu trong bài. Tạo ca mới ở một tệp thử riêng trước khi thay đổi thuật toán. Giữ nguyên bộ gốc để biết bản sửa làm hỏng điều gì. Khi thay đổi model, ghi cả giới hạn token, seed, phiên bản runtime và cấu hình máy.

**Lượt 3.** Nhờ người khác tạo một biến thể chưa xem. So cả kết quả đúng, chuyển duyệt sai, tác động ngoài ý muốn và chi phí. Ghi đủ bước để người khác chạy lại. Tách kết quả đo khỏi dự kiến khi triển khai thật.

| Triệu chứng | Cách khoanh vùng |
|---|---|
| Không dựng được venv | Kiểm tra `python3.12 --version` và gói venv của đúng phiên bản |
| Dừng ở bước Pull | Đọc tên model và thông báo tải. Chưa có suy luận thì chưa được ghi kết quả model |
| Neo4j hoặc PostgreSQL không sẵn sàng | Xác nhận Docker chạy, đủ RAM và dung lượng. Xem dòng IMAGE để biết digest thực tế |
| OCR thiếu trường | Mở PDF trong artifact và so tọa độ vùng đọc trước khi đổi quy tắc kiểm tra |
| WebRTC chờ lâu | Xem negotiated, connected, ASR và số gói. Xác định lỗi trước hay sau khi có khung âm thanh |
| Kết quả khác báo cáo | So commit, model digest, phiên bản phụ thuộc và snapshot. Ghi kết quả mới thay vì thay thế mốc cũ |

## Tiêu chuẩn nộp bài

Một README tốt cần nêu người dùng, số đo của cách cũ, dữ liệu nào là giả, sơ đồ ranh giới quyền, cách chạy, ca sai, bản sửa và giới hạn còn lại. Nộp thêm diff tối thiểu và báo cáo trước/sau đã bỏ dữ liệu nhạy cảm. Chỉ tự đánh dấu hoàn thành khi có thể giải thích vì sao một CI xanh vẫn có thể dẫn đến quyết định giữ tính năng ở chế độ thử.

[Phiếu bảo vệ 10 điểm](../systems/README.md#bao-ve) · [Đọc kết quả thực nghiệm](results.md) · [Vào bài D1](../../paths/master/D1.md#chay-that)
