# Một yêu cầu hoàn tiền đi qua K1–K4

[Học từ K1](../../paths/master/K1.md) · [Bài thực hành về hai lỗi](../intent/README.md) · [Phân tích vòng hai](../intent/results.md) · [Thực hành v3](../triage/README.md) · [Kết quả mới](../triage/results.md) · [Thí nghiệm ban đầu](results.md) · [Chạy trên GitHub](https://github.com/lehoangnnx/ai-engineering/actions/workflows/refund.yml) · [Đọc mã nguồn](https://github.com/lehoangnnx/ai-engineering/tree/main/projects/refund)

Khách đã thanh toán, nhận hàng lỗi và muốn lấy lại tiền. Nếu model nhận sai ý định, ta có thể tạo một đề nghị không cần thiết. Nếu xử lý sai lần thử lại, ta có thể trả tiền hai lần. Dự án này tách hai rủi ro và dùng cùng một luồng để kiểm tra chúng.

**Mục tiêu.** Chứng minh một yêu cầu đã duyệt chỉ tạo một khoản hoàn sau khi tiến trình chết, một đơn bị thay đổi không được ghi, một yêu cầu bị từ chối không thể tự tiếp tục và việc sửa prompt phải qua đánh giá. Tất cả hồ sơ đều giả. Hai model chạy thật. Bên nhận là dịch vụ HTTP mô phỏng, sổ riêng trong SQLite. Không kết nối ngân hàng.

## Bắt đầu bằng một lệnh

Trên máy có Git, Bash, Python 3.11 trở lên và Docker Engine với Compose v2, chạy từ thư mục gốc. Lần đầu cần mạng và dung lượng cho hai model, image và lớp build. Môi trường kiểm chứng là Linux x86-64 trên GitHub Actions.

```bash
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
bash projects/refund/run.sh v3
```

Bản `v3` chạy Qwen3.5 9B ở tuyến chính. Bỏ đối số `v3` để tái lập cách hỏi hai lượt của vòng hai bằng Qwen3 4B Instruct. Cả hai chế độ dùng chung các bước kiểm tra giao dịch bên dưới. Hãy chạy từ bản clone đầy đủ vì gateway đọc [decision.py](../triage/decision.py) qua một tệp chỉ đọc.

Nếu đã có repo, chỉ cần chạy lệnh cuối từ bản đã cập nhật. [run.sh](run.sh) tự tạo tên dự án và khóa dùng một lần, build ứng dụng, tải model, chạy các ca rồi dọn container, volume và image ứng dụng của lượt này. Image nền và cache Docker có thể còn. Mỗi lần chạy chủ động tạo và hủy dữ liệu tạm. Không gắn volume thật vào bài tập. Kết quả lưu ở thư mục ghi sau dòng `Evidence`. Nếu máy mất điện, dùng đúng tên project đó để xác định tài nguyên còn sót.

**Dùng trên GitHub.** Mở [Refund live evaluation](https://github.com/lehoangnnx/ai-engineering/actions/workflows/refund.yml), chọn một lần chạy rồi mở job `triage-v3` hoặc `integration` (đối chứng). Đọc các dòng `STEP`, `RESULT`, `PAIR` và `RELEASE`. Tải artifact `triage-evidence` hoặc `refund-evidence` tương ứng khi đã đăng nhập, thời gian lưu cấu hình là 14 ngày. Muốn tự chạy từ trình duyệt, fork dự án, bật Actions và chọn Run workflow. Không cần khóa API thương mại. Để xem báo cáo sau khi artifact hết hạn, mở [số liệu đã lưu trong Git](../triage/results.md).

## Đọc luồng trước khi xem kết quả

```mermaid
flowchart TD
  A["Agent nhận ticket"] --> B["Gateway xác thực và chọn tuyến"]
  B --> C["Qwen3 qua Ollama"]
  C --> D{"Đề nghị hoàn mới?"}
  D -->|Chưa rõ| E["Chuyển nhân viên"]
  D -->|Có| P{"Tiền về khách?"}
  P -->|Không rõ hoặc ngược chiều| E
  P -->|Có| Q{"Xác nhận đúng mục đích và phiên bản?"}
  Q -->|Chưa| H
  Q -->|Rồi| F["Lưu đề nghị trong LangGraph"]
  F --> G{"Duyệt và kiểm tra phiên bản"}
  G -->|Từ chối, cũ hoặc rút xác nhận| H["Dừng"]
  G -->|Hợp lệ| I["Ghi pending vào PostgreSQL"]
  I --> J["Bên nhận lưu biên nhận"]
  J --> K["Dừng tiến trình"]
  K --> L{"Khôi phục và tra cứu"}
  L -->|Chưa rõ| M["Giữ pending"]
  M --> L
  L -->|Khớp| N["Xác nhận trong sổ"]
```

Đọc sơ đồ theo thứ tự xử lý. [Mô hình CALM](../architecture/refund.json) biểu diễn quyền gọi giữa thành phần. Kết quả model quay về qua gateway và agent. Model không kết nối trực tiếp tới workflow. Trong bài thử, một ticket riêng được dùng để khởi tạo tám biến thể từ R7 đến R14. Đây là cách rẽ nhánh kịch bản kiểm thử, chỉ R7 được phép đến bên nhận.

<a id="k1"></a>

## K1 · Gateway thật và hai máy chủ suy luận

Đọc [compose.yaml](compose.yaml), [gateway.py](gateway.py) và [client.py](client.py). Chương trình tải model qua container `preload` rồi thoát. Các dịch vụ chạy trên bốn mạng nội bộ, không công bố cổng ra máy chủ. Agent và bên nhận không cùng mạng. Vai trò có quyền đề xuất, quyền duyệt và quyền gọi bên nhận dùng khóa riêng. Chỉ gateway của ứng dụng được nối với mạng suy luận.

| Kiểm tra | Kết quả mong đợi | Ý nghĩa |
|---|---|---|
| Thiếu Bearer token | 403 | Không chuyển tiếp tới model |
| Ép model trong nội dung JSON | 422 | Client chỉ được cung cấp văn bản |
| Tài khoản thử đã hết hạn mức | 429 | Mỗi lần thử upstream tiêu thụ một lượt |
| Dừng Ollama chính, dữ liệu nội bộ | 503 | Chặn thay vì gửi qua tuyến khác |
| Cùng sự cố, kênh công khai | 200 với Qwen3 0.6B | Dự phòng bằng một máy chủ Ollama riêng |

Đây là gateway HTTP chuyên cho `POST /classify`, giới hạn đầu vào 360 ký tự và kiểm tra sáu loại sự kiện rồi quy về ba nhãn. Không phải proxy dùng chung cho mọi API. [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) giới hạn cấu trúc đầu ra, còn nghĩa của nhãn phải được đo bằng dữ liệu. [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/) giải thích mạng riêng. Lab dùng HTTP trong mạng cách ly, token tạm và hạn mức trong bộ nhớ. Khi mở ra ngoài cần TLS, định danh dịch vụ, thu hồi quyền, hạn mức dùng chung và kiểm tra từng nguồn dữ liệu.

<a id="k2"></a>

## K2 · Checkpoint không thay cho biên nhận

Mở [flow.py](flow.py) cạnh [provider.py](provider.py). Workflow giữ một kết nối checkpointer trong mỗi lần thực thi và biên dịch lại đồ thị khi nhận lệnh mới. PostgreSQL chứa checkpoint và sổ ứng dụng. Bên nhận dùng một volume khác.

| Mốc | Bằng chứng | Điều cần kiểm tra |
|---|---|---|
| Khởi tạo | `propose.json` | Sai quyền duyệt, nhãn khác refund và đề nghị trùng đều bị từ chối |
| Restart với năm hồ sơ đang chờ | `decide.json` | R8 đổi giá và phiên bản sau khi đọc, R9 bị người duyệt từ chối, R11 đã rút xác nhận, R14 đổi mục đích |
| Xác nhận cho hành động khác | `propose.json` | R12 muốn trả tiền cho bên bán và R13 chỉ cần hướng dẫn. Cả hai phải nhận 403 |
| Chưa có xác nhận | `propose.json` | R10 bị từ chối với 403 ngay cả khi model đề nghị hoàn |
| Bên nhận vừa commit R7 | `before.txt` và `receipt-before.json` | Worker thoát mã 23 trước khi xác nhận tại PostgreSQL |
| Dừng cả dịch vụ bên nhận | `unknown.txt` và `unknown.json` | 503, vẫn pending, không gửi thêm khoản mới |
| Bật lại và khôi phục hai lần | `after.txt` và `receipt-after.json` | Confirmed, một dòng, số lần POST lưu tại bên nhận bằng 1 |

Trong lần đầu, `interrupt` dừng ở bước chờ duyệt. Lần tiếp theo dùng `Command(resume=...)`. Nếu đã qua duyệt và chết ở bước thanh toán, lần khôi phục thực thi lại bước chưa xong với `invoke(None, ...)`. Dòng pending buộc dịch vụ chuyển sang tra biên nhận. Xem [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) và [PostgresSaver](https://pypi.org/project/langgraph-checkpoint-postgres/3.0.3/).

Khóa thao tác trong bài là ID đơn vì chỉ cho hoàn toàn phần một lần. Nếu hỗ trợ hoàn từng phần, cần ID yêu cầu riêng, khóa số dư và kiểm tra tổng đã hoàn. Người duyệt là chương trình kiểm thử có token riêng. Chưa có giao diện đăng nhập, chống tranh chấp nhiều replica hay lịch đối soát tự động. Kịch bản khởi động lại container có chủ đích, không kiểm chứng khôi phục sau khi mất toàn bộ máy chủ.

<a id="k3"></a>

## K3 · Đánh giá liên tục bằng LLM thật

[Bắt đầu với ca 14 và 26](../intent/README.md). Trong chế độ đối chứng, gateway gọi Qwen3 4B Instruct để nhận diện hành động. Nếu có dấu hiệu cần hoàn, nó xác minh chiều chuyển tiền bằng một lượt riêng trên câu gốc. Kênh dự phòng 0.6B không được xác minh tài chính. Nếu dự đoán hoàn trên tuyến này, yêu cầu dừng ở 502.

[Bộ ban đầu](cases.json) và [các ca chuyển miền](transfer.json) gồm 16 câu mỗi tệp. Chỉ văn bản được gửi cho model. Hàm `semantic_score` trong [report.py](report.py) kiểm tra sự nhất quán của sự kiện, chiều tiền và nhãn. Mở [bảng đối chứng](../intent/results.md) để so với [cách hỏi lại trước đây](results.md#eval).

**Bản v3** phân biệt nhu cầu hướng dẫn và lệnh yêu cầu hoàn trong một lần suy luận. Thử [chấm 224 câu](../triage/README.md) và đọc kết quả của [từng nhóm](../triage/results.md). Kiểm tra nghiêm ngặt bằng `python3 -B projects/triage/verify_triage.py --strict` trên snapshot v3.

**Quy tắc phát hành của bản đối chứng.** Lượt tích hợp riêng chỉ trả `block` hoặc `review`. Một đề nghị nhầm ở bất kỳ tập nào chặn thử nghiệm. Khi không có đề nghị nhầm, nếu bỏ sót yêu cầu hợp lệ hoặc đúng dưới 27/32 trên tập cũ, vẫn cần xem xét. Chỉ khi [bộ chấm đủ bốn tập](../../scripts/refund_gate.py) đạt mọi điều kiện mới có thể đề xuất thử giới hạn có người duyệt.

[Workflow](../../.github/workflows/refund.yml) chạy khi đẩy thay đổi liên quan lên main, mở hoặc cập nhật PR có tệp liên quan, hoặc chạy thủ công. Xem phần tổng kết của run. Mặc định CI kiểm tra tích hợp và báo quyết định riêng. Khi chạy thủ công, bật `require_candidate` để yêu cầu job thất bại nếu chưa đạt điều kiện thử giới hạn. Không tự thay model production hay kích hoạt thanh toán. Bài dùng tiêu chí minh họa, không tự thu thập phản hồi khách hàng.

<a id="k4"></a>

## K4 · So thiết kế với bằng chứng vận hành

`events.txt` ghi các sự kiện có cấu trúc. `report.py` ánh xạ hai máy model về một vai trò logic, đếm cạnh rồi đối chiếu với hợp đồng năm cạnh trong bài K4. `networks.txt` ghi image ID và thành viên mạng của các dịch vụ. Một network chung chỉ cho thấy khả năng liên lạc, chưa chứng minh có lời gọi. Một dòng log cũng chưa chứng minh mọi kết nối đều được quan sát.

```bash
# Thay tên thư mục bằng đường dẫn in sau Evidence
python3 -B projects/refund/report.py projects/refund/out/TEN_LUOT_CHAY
```

Khi chạy lại, dùng bản sao thư mục và đúng commit của lần đo. Lệnh ghi lại `report.json` theo môi trường hiện tại. Để đọc số liệu đã lưu mà không ghi đè, dùng `python3 -B projects/triage/verify_triage.py` cho v3, `python3 -B scripts/intent_check.py` cho vòng hai và `python3 -B scripts/refund_check.py` cho bản đầu.

## Xử lý sự cố

| Dấu hiệu | Đọc gì đầu tiên? |
|---|---|
| Docker không chạy hoặc Compose thiếu | `docker info` và `docker compose version` |
| Không tải được model | Log preload và dung lượng ổ đĩa. Chưa có dòng PAIR thì chưa có bảng so sánh đầy đủ |
| Lượt dừng ở STEP propose | Kết quả phân loại và điều kiện tạo đề nghị. Không ép nhãn để chạy tiếp |
| R7 mất phản hồi | Kiểm tra mã thoát 23, pending và biên nhận trên cùng khóa. Không tạo ID mới |
| Báo block dù workflow xanh | Mở [phân tích từng ca](../intent/results.md). Việc chạy hết hệ thống khác với việc đủ điều kiện phát hành |

[Quay về K1](../../paths/master/K1.md) · [Đọc kết quả mới](../triage/results.md) · [Bảo vệ thiết kế](../architecture/README.md#bao-ve)
