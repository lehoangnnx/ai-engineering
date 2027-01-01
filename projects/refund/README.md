# Một yêu cầu hoàn tiền đi qua K1–K4

[Học từ K1](../../paths/master/K1.md) · [Kết quả và lỗi đã đo](results.md) · [Chạy trên GitHub](https://github.com/lehoangnnx/ai-engineering/actions/workflows/refund.yml) · [Đọc mã nguồn](https://github.com/lehoangnnx/ai-engineering/tree/main/projects/refund)

Khách đã thanh toán, nhận hàng lỗi và muốn lấy lại tiền. Nếu model nhận sai ý định, ta có thể tạo một đề nghị không cần thiết. Nếu xử lý sai lần thử lại, ta có thể trả tiền hai lần. Dự án này tách hai rủi ro và dùng cùng một luồng để kiểm tra chúng.

**Mục tiêu.** Chứng minh một yêu cầu đã duyệt chỉ tạo một khoản hoàn sau khi tiến trình chết, một đơn bị thay đổi không được ghi, một yêu cầu bị từ chối không thể tự tiếp tục và việc sửa prompt phải qua đánh giá. Tất cả hồ sơ đều giả. Hai model chạy thật. Bên nhận là dịch vụ HTTP mô phỏng, sổ riêng trong SQLite. Không kết nối ngân hàng.

## Bắt đầu bằng một lệnh

Trên máy có Git, Bash, Python 3.11 trở lên và Docker Engine với Compose v2, chạy từ thư mục gốc. Lần đầu cần mạng và dung lượng cho hai model, image và lớp build. Môi trường kiểm chứng là Linux x86-64 trên GitHub Actions.

```bash
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
bash projects/refund/run.sh
```

Nếu đã có repo, chỉ cần chạy lệnh cuối từ bản đã cập nhật. [run.sh](run.sh) tự tạo tên dự án và khóa dùng một lần, build ứng dụng, tải model, chạy các ca rồi dọn container, volume và image ứng dụng của lượt này. Image nền và cache Docker có thể còn. Mỗi lần chạy chủ động tạo và hủy dữ liệu tạm. Không gắn volume thật vào bài tập. Kết quả lưu ở thư mục ghi sau dòng `Evidence`. Nếu máy mất điện, dùng đúng tên project đó để xác định tài nguyên còn sót.

**Dùng trên GitHub.** Mở [Refund live evaluation](https://github.com/lehoangnnx/ai-engineering/actions/workflows/refund.yml), chọn một lần chạy rồi mở job `integration`. Đọc các dòng `STEP`, `RESULT`, `PAIR` và `RELEASE`. Tải artifact `refund-evidence` khi đã đăng nhập, thời gian lưu cấu hình là 14 ngày. Muốn tự chạy từ trình duyệt, fork dự án, bật Actions và chọn Run workflow. Không cần khóa API thương mại. Để xem báo cáo sau khi artifact hết hạn, mở [số liệu đã lưu trong Git](evidence.json).

## Đọc luồng trước khi xem kết quả

```mermaid
flowchart TD
  A["Agent nhận ticket"] --> B["Gateway xác thực và chọn tuyến"]
  B --> C["Qwen3 qua Ollama"]
  C --> D{"Đề nghị hoàn mới?"}
  D -->|Chưa rõ| E["Chuyển nhân viên"]
  D -->|Có| F["Lưu đề nghị trong LangGraph"]
  F --> G{"Duyệt và kiểm tra phiên bản"}
  G -->|Từ chối hoặc cũ| H["Dừng"]
  G -->|Hợp lệ| I["Ghi pending vào PostgreSQL"]
  I --> J["Bên nhận lưu biên nhận"]
  J --> K["Dừng tiến trình"]
  K --> L{"Khôi phục và tra cứu"}
  L -->|Chưa rõ| M["Giữ pending"]
  M --> L
  L -->|Khớp| N["Xác nhận trong sổ"]
```

Đọc sơ đồ theo thứ tự xử lý. [Mô hình CALM](../architecture/refund.json) biểu diễn quyền gọi giữa thành phần. Kết quả model quay về qua gateway và agent. Model không kết nối trực tiếp tới workflow. Trong bài thử, một ticket riêng được dùng để khởi tạo ba biến thể R7, R8, R9. Đây là cách rẽ nhánh kịch bản kiểm thử, không phải ba khoản tiền của cùng một khách.

<a id="k1"></a>

## K1 · Gateway thật và hai máy chủ suy luận

Đọc [compose.yaml](compose.yaml), [gateway.py](gateway.py) và [client.py](client.py). Chương trình tải model qua container `preload` rồi thoát. Các dịch vụ chạy trên bốn mạng nội bộ, không công bố cổng ra máy chủ. Agent và bên nhận không cùng mạng. Vai trò có quyền đề xuất, quyền duyệt và quyền gọi bên nhận dùng khóa riêng. Chỉ gateway của ứng dụng được nối với mạng suy luận.

| Kiểm tra | Kết quả mong đợi | Ý nghĩa |
|---|---|---|
| Thiếu Bearer token | 403 | Không chuyển tiếp tới model |
| Ép model trong nội dung JSON | 422 | Client chỉ chọn phiên bản prompt có sẵn và cung cấp văn bản |
| Tài khoản thử đã hết hạn mức | 429 | Mỗi lần thử upstream tiêu thụ một lượt |
| Dừng Ollama chính, dữ liệu nội bộ | 503 | Chặn thay vì gửi qua tuyến khác |
| Cùng sự cố, kênh công khai | 200 với Qwen3 0.6B | Dự phòng bằng một máy chủ Ollama riêng |

Đây là gateway HTTP chuyên cho `POST /classify`, giới hạn đầu vào 360 ký tự và xác thực đầu ra theo ba nhãn. Không phải proxy dùng chung cho mọi API. [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) giới hạn cấu trúc đầu ra, còn nghĩa của nhãn phải được đo bằng dữ liệu. [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/) giải thích mạng riêng. Lab dùng HTTP trong mạng cách ly, token tạm và hạn mức trong bộ nhớ. Khi mở ra ngoài cần TLS, định danh dịch vụ, thu hồi quyền, hạn mức dùng chung và kiểm tra từng nguồn dữ liệu.

<a id="k2"></a>

## K2 · Checkpoint không thay cho biên nhận

Mở [flow.py](flow.py) cạnh [provider.py](provider.py). Workflow giữ một kết nối checkpointer trong mỗi lần thực thi và biên dịch lại đồ thị khi nhận lệnh mới. PostgreSQL chứa checkpoint và sổ ứng dụng. Bên nhận dùng một volume khác.

| Mốc | Bằng chứng | Điều cần kiểm tra |
|---|---|---|
| Khởi tạo | `propose.json` | Sai quyền duyệt, nhãn khác refund và đề nghị trùng đều bị từ chối |
| Restart với ba hồ sơ đang chờ | `decide.json` | R8 đổi giá và phiên bản sau khi đọc, R9 bị người duyệt từ chối |
| Bên nhận vừa commit R7 | `before.txt` và `receipt-before.json` | Worker thoát mã 23 trước khi xác nhận tại PostgreSQL |
| Dừng cả dịch vụ bên nhận | `unknown.txt` và `unknown.json` | 503, vẫn pending, không gửi thêm khoản mới |
| Bật lại và khôi phục hai lần | `after.txt` và `receipt-after.json` | Confirmed, một dòng, số lần POST lưu tại bên nhận bằng 1 |

Trong lần đầu, `interrupt` dừng ở bước chờ duyệt. Lần tiếp theo dùng `Command(resume=...)`. Nếu đã qua duyệt và chết ở bước thanh toán, lần khôi phục thực thi lại bước chưa xong với `invoke(None, ...)`. Dòng pending buộc dịch vụ chuyển sang tra biên nhận. Xem [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) và [PostgresSaver](https://pypi.org/project/langgraph-checkpoint-postgres/3.0.3/).

Khóa thao tác trong bài là ID đơn vì chỉ cho hoàn toàn phần một lần. Nếu hỗ trợ hoàn từng phần, cần ID yêu cầu riêng, khóa số dư và kiểm tra tổng đã hoàn. Người duyệt là chương trình kiểm thử có token riêng. Chưa có giao diện đăng nhập, chống tranh chấp nhiều replica hay lịch đối soát tự động. Kịch bản khởi động lại container có chủ đích, không kiểm chứng khôi phục sau khi mất toàn bộ máy chủ.

<a id="k3"></a>

## K3 · Đánh giá liên tục bằng LLM thật

Đọc [cases.json](cases.json) và [transfer.json](transfer.json). Mỗi dòng gồm câu hỏi tiếng Việt và nhãn mong đợi. Hai bộ có 16 câu mỗi bộ. Chỉ câu hỏi được gửi cho model. Xem hàm `evaluate` trong [client.py](client.py) và `score` trong [report.py](report.py).

- `baseline` yêu cầu phân loại ngắn.
- `candidate` giải thích rõ khi nào tạo một đề nghị hoàn mới, khi nào chuyển duyệt và khi nào xử lý giao hàng.
- `guarded` dùng kết quả candidate. Chỉ khi nó đề nghị hoàn, hệ thống mới gửi câu gốc cho cùng model với nhiệm vụ khác. Lần đọc thứ hai không thấy nhãn đầu hay đáp án. Nó chỉ có thể giữ đề nghị hoặc hạ xuống review.

Hai lượt dùng cùng model nên có thể cùng sai. Đây là đánh giá dự đoán từ model thật bằng nhãn chuẩn và kiểm tra xác định. Không nhờ LLM tự chấm. 32 câu được chấm cách ly khỏi tác vụ ghi. Một câu khác đi qua luồng đề nghị và phê duyệt.

**Quy tắc phát hành.** Cột guarded được so với baseline. Có một đề nghị hoàn nhầm là `block`. Nếu không có vi phạm nhưng dưới 30 ca hoặc có ca đúng cũ bị sai, kết quả là `review`. Nếu đủ bằng chứng mà số đúng không tăng thì `hold`. Còn lại là `canary_candidate`, chỉ cho phép đề xuất thử giới hạn. Đây là ngưỡng của bài tập. Hai bảng con chỉ có 16 ca mỗi bảng, nên đọc quyết định tổng riêng. Thí nghiệm [ghi nhận tác dụng ngược của bước đọc lại](results.md#eval). Giữ bước này trong mã chạy để học viên tái lập kết quả.

[Workflow](../../.github/workflows/refund.yml) chạy khi đẩy thay đổi liên quan lên main, mở hoặc cập nhật PR có tệp liên quan, hoặc chạy thủ công. Xem phần tổng kết của run. Mặc định CI kiểm tra tích hợp và báo quyết định riêng. Khi chạy thủ công, bật `require_candidate` để yêu cầu job thất bại nếu chưa đạt điều kiện thử giới hạn. Không tự thay model production hay kích hoạt thanh toán. Bài dùng tiêu chí minh họa, không tự thu thập phản hồi khách hàng.

<a id="k4"></a>

## K4 · So thiết kế với bằng chứng vận hành

`events.txt` ghi các sự kiện có cấu trúc. `report.py` ánh xạ hai máy model về một vai trò logic, đếm cạnh rồi đối chiếu với hợp đồng năm cạnh trong bài K4. `networks.txt` ghi image ID và thành viên mạng của các dịch vụ. Một network chung chỉ cho thấy khả năng liên lạc, chưa chứng minh có lời gọi. Một dòng log cũng chưa chứng minh mọi kết nối đều được quan sát.

```bash
# Thay tên thư mục bằng đường dẫn in sau Evidence
python3 -B projects/refund/report.py projects/refund/out/TEN_LUOT_CHAY
```

Khi chạy lại, dùng bản sao thư mục và đúng commit của lần đo. Lệnh ghi lại `report.json` theo môi trường hiện tại. Để đọc số liệu đã lưu mà không ghi đè, dùng `python3 -B scripts/refund_check.py`.

## Xử lý sự cố

| Dấu hiệu | Đọc gì đầu tiên? |
|---|---|
| Docker không chạy hoặc Compose thiếu | `docker info` và `docker compose version` |
| Không tải được model | Log preload và dung lượng ổ đĩa. Chưa có dòng PAIR thì chưa có bảng so sánh đầy đủ |
| Lượt dừng ở STEP propose | Kết quả phân loại và điều kiện tạo đề nghị. Không ép nhãn để chạy tiếp |
| R7 mất phản hồi | Kiểm tra mã thoát 23, pending và biên nhận trên cùng khóa. Không tạo ID mới |
| Báo block dù workflow xanh | Mở [phân tích từng ca](results.md#eval). Việc chạy hết hệ thống khác với việc đủ điều kiện phát hành |

[Quay về K1](../../paths/master/K1.md) · [Đọc kết quả](results.md) · [Bảo vệ thiết kế](../architecture/README.md#bao-ve)
