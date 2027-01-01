# Phòng thực hành AI Engineering với mô hình thật

[Trang chủ](../README.md) · [Kết quả đã đo](results.md) · [RAG và pgvector](retrieval.md) · [Harness và MCP](harness.md) · [Bảo mật agent](security.md) · [OCR và giọng nói](media.md)

**Khách muốn trả bàn phím đã khắc tên.** Máy tìm được cả quy định chung lẫn ngoại lệ. [Trong một lần thử](https://github.com/lehoangnnx/ai-engineering/actions/runs/53113823904/job/164473458005), mô hình chọn quy định chung và trả lời sai. Làm thế nào chứng minh lỗi nằm ở bước chọn đoạn, và nên xử lý thế nào trước khi trả lời khách?

Trong buổi này, bạn theo một câu hỏi qua PostgreSQL, máy chủ MCP, mô hình ngôn ngữ và bước kiểm tra cuối. Mỗi bước để lại bằng chứng riêng. Dữ liệu là tình huống bán hàng giả lập bằng tiếng Việt. Mô hình và cơ sở dữ liệu chạy thật trên máy thực hiện lệnh.

## Từ bảy lỗi đến câu hỏi về khả năng tổng quát hóa

Làm thế nào nhận ra một bộ lọc đã chặn cả nguồn đúng khi cửa hàng mở thêm dịch vụ? [Đọc tình huống](generalization.md) rồi [xem từng quyết định trong log](studies/README.md). Nếu mới bắt đầu, hãy chạy `python3 -B live/study_report.py`. [Hướng dẫn thực hành](study_lab.md) có thêm lựa chọn dùng mô hình 4B, 9B và quy trình tách mô hình theo tác vụ.

## Từ lỗi đầu tiên đến một lần kiểm tra trên câu mới

Mở [bài cải tiến RAG và phân loại ticket](improvement.md) nếu bạn đã thấy kết quả 0/4, 1/4. Bài có [bảng so sánh và log](measurements/README.md) cùng [hướng dẫn chạy từng mô hình](workshop.md). Luồng mặc định bên dưới giữ mốc cũ để đối chiếu. Dùng `--compare` để chạy cả mốc cũ lẫn bản sửa. Không có thay đổi nào tự gửi trả lời hoặc phân công ticket cho người thật.

```sh
python3 -B live/score.py --log live/measurements/qwen-small.txt --errors
python3.12 live/run.py --live --compare qwen3:0.6b --regression
```

Lệnh đầu không cần mạng. Lệnh thứ hai cần Docker, mạng và Python 3.12 như hướng dẫn bên dưới. Dùng [workflow so sánh](../.github/workflows/compare.yml) nếu muốn chạy trên GitHub.

## Chọn cách học

| Bạn đang có | Bắt đầu tại đây | Kết quả cần tự giải thích |
|---|---|---|
| Chỉ trình duyệt | [Mở lần chạy trên GitHub](https://github.com/lehoangnnx/ai-engineering/actions/workflows/live.yml) và [báo cáo](results.md) | Tại sao một lần chạy xanh vẫn có quyết định `HOLD`? |
| Python 3.9 trở lên | Chạy bộ kiểm thử và đọc lại lần đo đã lưu | Điều gì xảy ra khi công cụ trả sai kiểu, quyền đổi hoặc mô hình hết thời gian? |
| Docker và Python 3.12 | Dựng hệ thống tạm theo hướng dẫn dưới đây | So kết quả do chính máy bạn sinh với báo cáo trên GitHub |
| Ubuntu và CPU | [Thử đọc ảnh và giọng nói](media.md) | Vì sao đọc đúng phần còn nhìn thấy vẫn có thể dẫn tới chọn sai đơn? |

Học trước [07 · API mô hình](../lessons/07-llm-apis.md), [08 · Tìm kiếm](../lessons/08-retrieval.md), [11 · MCP](../lessons/11-protocols.md) và [15 · Bảo mật](../lessons/15-safety.md). Nếu đã quen backend, có thể bắt đầu bằng cách chạy thẳng rồi quay lại phần chưa giải thích được.

### Không cần mạng · 10 phút

Chạy từ thư mục gốc. Lệnh đầu kiểm tra các điều kiện mà ứng dụng phải bảo đảm dù mô hình trả lời thế nào. Lệnh thứ hai tính lại chỉ số từ dữ liệu lưu sẵn. Cả hai đều không gọi LLM.

```sh
python3 -B -m unittest discover -s live -v
python3 -B live/replay.py
```

### Chạy thật · Dành khoảng 30 phút cho lần đầu

Cần Docker Engine hoặc Docker Desktop đang chạy Linux containers, Python 3.12 có `venv` và mạng để tải gói, image và model. Môi trường đã thử là Ubuntu 24.04 x86-64 trên GitHub Actions. Với macOS có Docker Desktop, lệnh giống bên dưới. Chưa đo phiên bản đó trên Apple Silicon. Dùng CPU được, không cần GPU, tài khoản trả phí hay khóa API.

```sh
python3.12 live/run.py --live
```

Lệnh trên tải phần mềm từ PyPI, Docker Hub và kho mô hình Ollama. Hai model gồm Qwen3 0.6B và EmbeddingGemma 300M. Tổng dung lượng của hai mô hình vào khoảng 1 GB, ngoài các image của Docker và gói Python. Nên để dư vài GB cho việc tải và giải nén. Nếu chạy trên hạ tầng tính phí, thời gian CPU, lưu trữ và lưu lượng vẫn có chi phí. Không gửi câu hỏi tới dịch vụ sinh văn bản bên ngoài. Chỉ dùng dữ liệu giả công khai được đóng gói trong repo.

| Lệnh | Khi nào cần |
|---|---|
| `python3.12 live/run.py --live --smoke` | Xác nhận SDK trong cùng tiến trình, DB, chỉ mục HNSW, mô hình embedding và một lần suy luận. Chưa kiểm tra MCP qua stdio |
| `python3.12 live/run.py --live` | Chạy phân loại ticket, 24 câu RAG, sáu ca về phạm vi, [bốn cặp câu dễ nhầm](challenge.json), agent chọn bước tiếp theo và kiểm tra sau thu hồi |
| `python3.12 live/run.py --live --repeat 2` | Chạy hai lượt cho mỗi câu của luồng RAG cố định. Không nhân đôi bộ dữ liệu hay số người dùng độc lập |

**Tự thêm câu hỏi.** Sửa [challenge.json](challenge.json) trên bản sao của bạn rồi chạy `python3.12 live/run.py --live`. Dùng một cặp cùng chủ đề, chỉ thay một điều kiện như mã lỗi hoặc gói dịch vụ. Xem cách chấm tại [bài đánh giá](results.md). Giữ nguyên 24 câu gốc để có mốc so sánh.

Chỉ cần chọn một trong ba lệnh trên. Mỗi lần chạy tạo môi trường Python và hai container mới, tự chọn cổng trên `127.0.0.1` rồi dọn tài nguyên tạm khi thoát bình thường hoặc gặp lỗi được xử lý. Image Docker và bộ nhớ đệm pip có thể còn trên máy. Không dùng PostgreSQL hay Ollama đã có sẵn của bạn. Hai container không gắn thư mục làm việc trên máy chủ. Để tránh dùng nhầm môi trường, không tự chạy `seed.py` với chuỗi kết nối của cơ sở dữ liệu có thật.

Nếu tiến trình bị buộc dừng, dùng `docker ps -a --filter name=course-` và kiểm tra thời điểm tạo, tên, image trước khi dọn riêng container của lần chạy đó. Không dọn toàn bộ Docker. Khi thiếu dịch vụ hoặc hết thời gian, hãy giữ thông báo lỗi của bước đó. Không thay số liệu bằng kết quả của bộ test cục bộ.

## Theo một yêu cầu qua hệ thống

```mermaid
flowchart TD
    Q["Câu hỏi tiếng Việt"] --> H["Harness giới hạn số lần gọi"]
    H --> T["Công cụ retrieve qua MCP"]
    T --> V["Ollama tạo vector 768 chiều"]
    T --> L["Từ khóa tiếng Việt"]
    V --> DB["PostgreSQL và pgvector"]
    L --> DB
    DB --> R["Lọc theo quyền và gộp hạng"]
    R --> M["Qwen chọn mã đoạn"]
    M -->|ABSTAIN| N["Không trả đoạn"]
    M -->|Có mã| C{"Đúng đoạn, đúng phiên bản, còn quyền?"}
    C -->|Có| A["Trích nguyên văn có mã nguồn"]
    C -->|Không| X["Giữ lại để kiểm tra"]
    DB -.-> C
```

Đây là **RAG trích xuất**. LLM chọn một nguồn trong danh sách hoặc từ chối. Ứng dụng giữ quyền lấy nội dung từ nguồn, kiểm tra lại rồi mới trả. Thiết kế này giúp chấm sai nguồn rõ ràng. Nó chưa giải quyết câu hỏi cần tổng hợp nhiều nguồn, tự viết câu trả lời dài hay tạo trích dẫn ở cấp từng mệnh đề.

## Học theo bốn buổi

| Buổi | Việc tự làm | Bằng chứng để nộp |
|---|---|---|
| 1 · [RAG](retrieval.md) | Tách từ khóa, vector và RRF. So truy vấn chính xác với HNSW | Bảng thứ hạng, tử số và mẫu số. Chỉ ra một ca tìm đúng nhưng trả sai |
| 2 · [Harness](harness.md) | So luồng cố định với agent được chọn một lần tìm bổ sung | Một vết chạy có công cụ, giới hạn, thời gian và lý do dừng |
| 3 · [Bảo mật](security.md) | Đổi quyền sau truy xuất, thay nội dung đã duyệt, thử dùng lại quyết định | Test thất bại khi bỏ một lớp bảo vệ, sau đó chạy lại khi phục hồi lớp đó |
| 4 · [Đánh giá](results.md) | Đề xuất một thay đổi, khóa quy tắc rồi thử trên câu mới | So số câu sai còn lọt, câu đúng bị giữ lại, số chuyển người và thời gian |

Muốn mở rộng thành dự án GitHub, dùng [mẫu báo cáo thí nghiệm](../projects/experiment.md). Giữ riêng dữ liệu phát triển, trường hợp từng thất bại và tập đánh giá mới. Chỉ công bố dữ liệu bạn được phép chia sẻ.

## Tìm đúng bước nếu cài đặt lỗi

| Dấu hiệu | Bước cô lập |
|---|---|
| Không kết nối Docker | Kiểm tra `docker info` và cấu hình Docker đang dùng. Không cần mở cổng điều khiển Docker ra mạng |
| Không cài được gói Python | Kiểm tra `python3.12 --version`, môi trường mạng và [các phiên bản](requirements.txt). Dùng Linux x86-64 nếu nền tảng thiếu wheel |
| SDK khai báo thành công nhưng `structured_content` trống | Kiểm tra kiểu trả về trong [bài MCP](harness.md). Danh sách công cụ phải có `output_schema` |
| Dừng khi tải mô hình | Kiểm tra lưu lượng mạng và dung lượng Docker. Chạy lại bằng `--live --smoke` để tách lỗi tải khỏi lỗi điều phối |
| Chưa xác minh HNSW | Xem [hai kế hoạch truy vấn](retrieval.md). Có chỉ mục chưa chứng minh bộ lập kế hoạch đã dùng nó |
| Chạy thành công nhưng `GATE` là `HOLD` | Xem các dòng `TRIAL` và `QUALITY`. Đây là lỗi chất lượng cần phân tích, không phải lý do để sửa nhãn cho khớp |

[Workflow công khai](../.github/workflows/live.yml) dùng máy chạy tạm với quyền đọc nội dung repo. Bộ kiểm tra ngoại tuyến vẫn chạy độc lập qua [check.yml](../.github/workflows/check.yml).
