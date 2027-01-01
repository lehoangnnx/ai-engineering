# P2 · Thực hành MCP qua stdio với hai tiến trình Python

**32/40** · [← P1](../protocols.md) · [Mục lục](../../practice/map.md#chang-5) · [R1 →](../retrieval.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Vì sao chạy tay được nhưng MCP client lại treo?](#bao-gia)

**Trong 40 phút**, bạn sẽ đọc dữ liệu thực sự đi qua stdin và stdout, phân biệt lỗi giao thức với lỗi công cụ và kiểm tra một đề nghị truy cập sai tổ chức. Chạy tại thư mục gốc với Python 3.9 trở lên. Không cần cài SDK, tải mô hình hoặc mở cổng mạng.

## 1. Dự đoán trước khi chạy

Máy chủ chỉ có quyền trong tổ chức `sen`. Dữ liệu giả có `ORD-7` thuộc `sen` đã gửi và `ORD-8` thuộc `may` đã thanh toán. Trong bài kiểm thử `test_missing_and_foreign_same_body`, một yêu cầu tự nhận tên client là `may`. Nó có được đọc đơn thứ hai không? Bảy yêu cầu trong demo dùng tên `course-reader`. Nếu bỏ trường `clientCapabilities` ở yêu cầu thứ sáu, máy chủ có thể lấy lại giá trị từ năm yêu cầu trước không?

```sh
python3 deep/mcp/demo.py
python3 deep/mcp/demo.py --wire
python3 -m unittest discover -s deep/mcp -v
```

[Client](demo.py) khởi chạy [máy chủ](server.py) cục bộ, gửi bảy yêu cầu riêng biệt dưới dạng **bảy dòng** rồi ghép phản hồi theo ID. Client đã biết trước phiên bản và tên công cụ. Nó gửi cả bảy dòng để kiểm tra từng trường hợp độc lập. Dòng khám phá đầu tiên chỉ dùng để quan sát, không dùng kết quả của nó để tạo sáu dòng tiếp theo. Cờ `--wire` in lại thông điệp đã giải mã, không giữ nguyên khoảng trắng của chuỗi gốc.

<details>
<summary>Mở kết quả đối chiếu</summary>

| ID | Yêu cầu | Kết quả cần thấy |
|---|---|---|
| 1 | Hỏi máy chủ hỗ trợ gì | `2026-07-28` và khả năng cung cấp công cụ |
| 2 | Liệt kê công cụ | Chỉ có `lookup_order` |
| 3 | Đọc ORD-7 | `ok` và `sent` |
| 4 | Đọc ORD-8 | `not_found` giống đơn không tồn tại trong phạm vi |
| 5 | Truyền thêm `tenant` | `isError` là true, demo in `tool_error` |
| 6 | Thiếu `clientCapabilities` | Lỗi JSON-RPC `-32602` |
| 7 | Đề nghị phiên bản giả định chưa hỗ trợ | `-32022` cùng danh sách phiên bản được hỗ trợ |

Trường `clientInfo` dùng để nhận diện phần mềm. Phạm vi tra cứu giả lập được ấn định ở máy chủ. Mỗi yêu cầu phải tự mang các trường bắt buộc theo [đặc tả 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic).

</details>

## 2. Tạo một lỗi có chủ đích

Trong bản sao riêng, thử từng thay đổi, chạy [bộ kiểm thử](test_mcp.py) rồi hoàn tác thay đổi trước khi thử điều tiếp theo.

1. Đổi `order_id` của yêu cầu 3 thành `7` dạng số. Dự đoán phản hồi nằm trong `error` hay `result`. Chạy `python3 deep/mcp/demo.py --wire` rồi xem hàm `lookup`. Lúc này `test_process` sẽ thất bại vì dữ liệu đã khác dự kiến.
2. Trong hàm `match`, thử thay kiểm tra kiểu ID bằng phép kiểm tra có trong bảng. Chạy `python3 -m unittest discover -s deep/mcp -k test_routing -v`. Vì sao Python có thể chấp nhận `True` thay cho `1`?
3. Thêm một dòng ghi chẩn đoán vào stdout của máy chủ ngay trước phản hồi đầu. Quan sát bộ đọc. Chuyển dòng đó sang stderr. Hai kênh có vai trò gì?

<details>
<summary>Kết quả cần giải thích</summary>

Giá trị 7 không thỏa schema của công cụ nên máy chủ trả `result.isError`. Phần bao JSON-RPC vẫn hợp lệ. Với số 1, biểu thức `True == 1` đúng và hai giá trị có cùng giá trị băm. Kiểm tra kiểu chính xác trước khi tra khóa. Ở bước ba, stdout có thêm một dòng không phải JSON khiến client không giải mã được. [Quy tắc stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) dành stderr cho thông báo chẩn đoán.

</details>

## 3. Tự mở rộng

Thêm công cụ chỉ đọc `lookup_delivery_window`. Đơn có thể đã gửi nhưng chưa có lịch giao. Trả hai trạng thái riêng cho trường hợp chưa có lịch và không tìm thấy đơn. Trước khi cài đặt, viết bốn test cho đơn hợp lệ có lịch, đơn hợp lệ chưa có lịch, đơn ngoài phạm vi và mã không đúng định dạng. Thêm một ca tên công cụ không xác định để kiểm tra lớp giao thức. Cập nhật test số công cụ tương ứng với hợp đồng mới.

**Tiêu chí qua bài** · Người khác có thể chạy lại từ bản sao sạch và giải thích từng mã. Tên client hay trường do mô hình đề xuất không đổi được phạm vi đọc. Máy chủ không trả ghi chú nội bộ và không tạo tác động ghi.

<a id="sdk"></a>

### Từ kiểm tra hàm tới SDK chính thức

Chọn mức thử theo điều mình muốn xác minh. Tất cả dùng dữ liệu giả của hai tổ chức.

| Mức | Cách thử | Bằng chứng còn thiếu |
|---|---|---|
| Hàm thuần | Chạy `python3 practice/solutions/run.py --topic 11`. Kiểm tra đối số được phép và tổ chức do ứng dụng gắn | Chưa có trao đổi JSON-RPC |
| Hai tiến trình | Dùng `--wire` với máy chủ gốc. Chạy tiếp `python3 practice/solutions/run.py --topic P2` trên bản mở rộng gồm hai công cụ | Chỉ kiểm tra tập con trong ví dụ |
| SDK trong cùng tiến trình | Đăng ký lại hàm qua decorator và dùng `Client(app)` | Chưa đi qua HTTP, phiên đăng nhập hay mạng thực |

Mức thứ ba là bài mở rộng cần mạng để cài gói. Từ thư mục gốc trên macOS hoặc Linux, dùng môi trường riêng bên ngoài repo. [Gói mcp 2.4.1](https://pypi.org/project/mcp/2.4.1/) dùng Python 3.11 trở lên. Ví dụ này dùng Python 3.12.

```sh
python3.12 -m venv ../mcp-course-env
../mcp-course-env/bin/python -m pip install "mcp==2.4.1"
../mcp-course-env/bin/python practice/solutions/sdk_trial.py
```

Đọc [mã thử SDK](../../practice/solutions/sdk_trial.py) cùng [hướng dẫn Client](https://py.sdk.modelcontextprotocol.io/client/) và [thương lượng phiên bản](https://py.sdk.modelcontextprotocol.io/protocol-versions/). Bản thử dùng chung hàm đăng ký với bài 11. Ghi lại phiên bản giao thức từ `client.protocol_version`. So kết quả tra đơn khác tổ chức với mã không tồn tại. Nếu SDK bỏ qua trường thừa, tổ chức cũng phải giữ nguyên. Ghi riêng việc trường bị bỏ qua hay bị từ chối.

**Điểm dễ nhầm.** Trong [ví dụ đặc tả](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), công cụ không xác định có thể dẫn tới lỗi giao thức. Máy chủ của P2 trả `-32602`. Tài liệu Python SDK cũng minh họa trường hợp server trả kết quả có `is_error=True`. Hãy xem cả trường `error` trên đường truyền và cách client biểu diễn lỗi. Trong bản thử SDK, chuỗi `"7"` hợp kiểu `str` nên có thể vào thân hàm và trả `status=invalid_input`. Ở bản stdio, công cụ kiểm tra mẫu mã và trả `isError`. So hợp đồng của từng bản trước khi so giá trị.

Xem [lỗi thực tế với kiểu trả về dict](../../live/harness.md) và [lệnh chạy client cùng server qua stdio](../../live/README.md). Phần cài gói tách khỏi kiểm thử ngoại tuyến. Nếu không tải được gói, ghi “chưa kiểm tra SDK”.

## 4. Điểm dừng của mô hình thực hành

Bài tập chỉ cài đặt một phần của MCP. Không có xác thực thật, bộ xác thực JSON Schema tổng quát, phân trang, luồng đăng ký, hỏi bổ sung, quản lý phiên bản cũ hay kiểm thử tương thích với mọi SDK. Phần nhận thông điệp giả định đầu vào cục bộ, nhỏ và tin cậy. Không dùng máy chủ này cho dữ liệu khách hàng.

Nếu chuyển sang dự án thật, dùng [SDK chính thức](https://github.com/modelcontextprotocol/python-sdk), ghi phiên bản SDK cùng đặc tả hỗ trợ và thử lại danh sách ca bằng một client độc lập phù hợp phiên bản. So cách triển khai với [bài thiết kế công cụ của Anthropic](https://www.anthropic.com/research/writing-tools-for-agents). Điểm đánh giá cuối vẫn là người dùng nhận thông tin đúng, trong phạm vi được phép và với chi phí hợp lý.

<a id="bao-gia"></a>

## Báo giá B2B · Vì sao chạy tay được nhưng MCP client lại treo?

Tool tra hàng chạy đúng trong terminal. Khi nối qua stdio, server in dòng “Loading catalog” trước phản hồi JSON-RPC. Sau đó client báo lỗi giải mã, còn nhóm nghi model gọi sai.

**Bạn sẽ xử lý thế nào?** Trong bản sao lab, chuyển một dòng chẩn đoán từ stderr sang stdout, quan sát lỗi rồi hoàn tác. Viết một kiểm thử không cần gọi model.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đọc từng dòng stdout như một thông điệp giao thức hợp lệ. Chỉ gửi log qua stderr và bảo đảm tiến trình cha có đọc kênh này khi dùng pipe. Hoàn tất khởi tạo, liệt kê tool, gọi một SKU đã biết rồi đóng trong thời hạn. Ghi mã thoát nếu server dừng. Phân biệt lỗi vận chuyển với một kết quả nghiệp vụ rỗng để tránh gọi model lặp lại.

</details>

[Thực hành xử lý đơn](../../projects/quotes/workshop.md) · [Dự án báo giá](../../projects/quotes/README.md) · [Tình huống R1 →](../retrieval.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Máy chủ ghi câu “đã khởi động” ra stdout trước phản hồi JSON-RPC. Vì sao phía client có thể báo lỗi dù dữ liệu nghiệp vụ đúng?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Client đọc stdout như luồng thông điệp.** Một dòng log tự do có thể làm hỏng quá trình đọc. Ghi log chẩn đoán sang stderr.

</details>

**Bài tự làm** · Phân biệt sai giao thức, sai tham số công cụ và không tìm thấy đơn.

[Đối chiếu bài P2 và xem các ca kiểm tra](../../practice/solutions/advanced.md#bai-p2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic P2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic P2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done P2`. [Cách học tiếp lần sau](../../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Bài 11](../../lessons/11-protocols.md)

[Sáu cặp bài chuyên sâu](../README.md)

</details>

---

Ở R1, công cụ đã trả dữ liệu đúng định dạng. Việc tiếp theo là chọn được tài liệu chứa ngoại lệ quan trọng.

**[Bài tiếp theo · R1 · BM25, vector và RRF →](../retrieval.md)**

[← P1](../protocols.md) · [Mục lục](../../practice/map.md#chang-5) · [Thuật ngữ](../../reference/glossary.md) · **32/40**
