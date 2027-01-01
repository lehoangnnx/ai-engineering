# Lời giải bài 11–20 · Từ công cụ đến đánh giá mô hình

[Mục lục](README.md) · [Mã nguồn](systems.py)

Chạy `python3 practice/solutions/systems.py` tại gốc repo sau khi tự làm. Mỗi dòng tóm tắt một bài. Muốn chỉ thử bài 14, chạy `python3 practice/solutions/run.py --topic 14`. Mỗi lần chạy đều tạo dữ liệu mới trong bộ nhớ. Các số liệu dưới đây đến từ phép tính hoặc tình huống giả lập.

<a id="bai-11"></a>

## 11 · Cùng một mã đơn ở hai tổ chức

<details>
<summary>Xem cách giới hạn quyền của công cụ</summary>

Trong `read_tools`, ứng dụng lấy tenant từ phiên đã xác thực rồi tạo hàm chỉ nhận một đối số là bộ tham số tra cứu. Hàm đó chỉ chấp nhận trường `order_id`. Server chạy cho Sen đọc được `ORD-7` đã gửi. Mây có cùng mã nhưng trạng thái là đã thanh toán. Ba kiểm tra quan trọng là danh sách chỉ có `lookup_order`, tham số thừa `tenant` bị từ chối và đơn riêng của Mây trả cùng nội dung với mã không tồn tại. So sánh bản sao sâu trước và sau để phát hiện cả thay đổi trong bản ghi con.

```mermaid
sequenceDiagram
    participant H as Ứng dụng
    participant A as Agent đối soát
    participant T as Công cụ tra cứu
    H->>A: A2A giao việc
    A-->>H: Task ID
    A->>T: MCP đọc đơn theo quyền
    T-->>A: Trạng thái đơn
    H->>A: A2A hỏi trạng thái theo task ID
    A-->>H: Trạng thái và báo cáo khi có
```

Task ID dùng để theo dõi việc đã giao. ID của lần gọi MCP chỉ để ghép yêu cầu với phản hồi. Ngừng chờ ở client chưa xác nhận tác vụ đã hủy. Cần tra trạng thái cuối, đối soát tác động và giữ nguyên khóa nghiệp vụ nếu gửi lại cùng ý định.

[Demo stdio](../../deep/mcp/README.md) minh họa một phần MCP 2026-07-28. Ở yêu cầu 4, tra cứu hợp lệ nhưng không tìm thấy đơn trong phạm vi. Ở yêu cầu 5, công cụ báo lỗi tham số. Hàm `register_order_tool` dùng [cách đăng ký bằng decorator của SDK](https://py.sdk.modelcontextprotocol.io/servers/tools/) cho một server chỉ phục vụ Sen. Phép thử thay decorator bằng đối tượng giả để kiểm tra đúng một hàm được đăng ký, rồi gọi hàm đó.

Có thể thử riêng [bài tích hợp tùy chọn](sdk_trial.py). Đã chạy [SDK chính thức](https://github.com/modelcontextprotocol/python-sdk) với dữ liệu giả. [Lần thử đầu và bản sửa](../../live/harness.md) cho thấy tại sao kiểm tra decorator bằng đối tượng giả chưa đủ. Chưa thử xác thực người dùng thật. Khi thử SDK, so schema do SDK sinh với trường được phép, gửi cả tham số thừa qua transport để kiểm tra bộ giải mã, ghi phiên bản gói và giao thức. Khi phục vụ nhiều tổ chức, phải lấy danh tính từ ngữ cảnh đã xác thực của từng yêu cầu.

</details>

[← Quay lại bài 11](../../lessons/11-protocols.md#tu-kiem-tra) · [Bài tiếp theo · 12 · Dịch vụ và khả năng chịu lỗi →](../../lessons/12-services.md)

<a id="bai-12"></a>

## 12 · Một lỗi timeout, hai trạng thái sổ

<details>
<summary>Xem kết quả giao dịch SQLite</summary>

Cả hai lượt đầu đều gửi yêu cầu của Sen với khóa K và 80.000 đồng. Mỗi ca bắt đầu bằng một cơ sở dữ liệu rỗng. Bộ kiểm thử có thể đọc sổ ở phía nhận. Client chỉ thấy timeout.

| Điểm ngắt | Số dòng lúc lỗi | Số dòng sau khi gửi lại K | Cơ chế |
| --- | ---: | ---: | --- |
| Trong giao dịch | 0 | 1 | Rollback rồi ghi lần đầu |
| Sau commit | 1 | 1 | Tìm lại kết quả của cùng ý định |

Đổi thành 90.000 đồng mà giữ K bị chặn. [Ca A09](../../labs/approval-agent/README.md) đi theo hàng thứ hai, có hai lần gọi và một dòng ghi. SQLite ở đây chạy tuần tự trong RAM, chưa kiểm thử khởi động lại, ghi đồng thời hay thời hạn lưu khóa.

Ba tầng đều thử tối đa ba lần có thể tạo 27 lượt gọi cuối. Nếu stream đứt giữa câu, đánh dấu đoạn đã phát là bản chưa hoàn tất. Chỉ hiển thị xác nhận giao dịch sau khi nhận được biên nhận hoặc tra được trạng thái đã ghi. Với 15 lượt/giây, mỗi lượt mất trung bình 2 giây, dự kiến khoảng 30 lượt đồng thời. Giới hạn này độc lập với hạn mức số lượt và số token mỗi phút.

</details>

[← Quay lại bài 12](../../lessons/12-services.md#tu-kiem-tra) · [Bài tiếp theo · 13 · Quản lý phiên bản và phát hành →](../../lessons/13-mlops.md)

<a id="bai-13"></a>

## 13 · Chỉ số tốt lên nhưng phải dừng phát hành

<details>
<summary>Xem manifest và cách phát lại truy vấn</summary>

`Release` là bản kê bất biến dùng trong mô phỏng. Bản cũ ghép ứng dụng c1, dữ liệu d1, encoder e1, index i1, prompt p1, model m1 và bộ đo test1. Bản thử đổi sang c2, e2, i2, p2. Truy vấn gia hạn của Sen cần tài liệu A, truy vấn hủy gói cần B. Chốt ngày hỏi là 01/08/2026. So từng danh sách nguồn của cả hai truy vấn trước và sau khi khôi phục, gồm tenant, mã, phiên bản d1 và ngày bắt đầu hiệu lực. Chạy thử với bản dữ liệu không khớp hoặc ngày 30/06/2026 khi B chưa có hiệu lực đều bị chặn.

| Bộ phiên bản | Hit@3 | Tài liệu ngoài phạm vi ở truy vấn thứ hai |
| --- | ---: | --- |
| Cũ | 1/2 | Không có |
| Mới | 2/2 | Mây, tài liệu X |
| Mới, chỉ trả prompt về p1 | 2/2 | Vẫn còn X |
| Khôi phục cả bộ cũ | 1/2 | Không còn X |

Chặn bản mới ngay cả khi X đứng sau tài liệu đúng. Đổi riêng encoder bị từ chối vì index ghi e2. Hai encoder cùng số chiều vẫn có thể mã hóa cùng một nội dung theo hai hướng khác nhau. Trong triển khai thật, kiểm tra lại quyền hiện hành và các yêu cầu xóa dữ liệu trước khi trỏ về bản cũ. Mô phỏng phát lại danh sách kết quả có sẵn, chưa xây dựng hoặc triển khai index.

</details>

[← Quay lại bài 13](../../lessons/13-mlops.md#tu-kiem-tra) · [Bài tiếp theo · 14 · Quan sát dịch vụ →](../../lessons/14-observability.md)

<a id="bai-14"></a>

## 14 · Thêm một yêu cầu thất bại vào báo cáo

<details>
<summary>Xem phép tính p95 và chi phí</summary>

Giả sử 19 lượt mất 100 ms và một lượt mất 2.000 ms, cả 20 đều đạt. Lượt thứ 21 lỗi ở 3.000 ms. Mỗi lượt tốn 2.500 micro-USD, kể cả lượt lỗi.

| Mẫu | Hạng p95 | p95 | Tổng phí / số việc đạt | Phí mỗi việc đạt |
| --- | ---: | ---: | ---: | ---: |
| 20 lượt | 19 | 100 ms | 50.000 / 20 | 2.500 micro-USD |
| 21 lượt | 20 | 2.000 ms | 52.500 / 20 | 2.625 micro-USD |

Hạng 20 trỏ vào lượt chậm cũ. Bỏ lượt lỗi khỏi mẫu độ trễ sẽ che mất sự thay đổi này. Nếu không có việc nào đạt thì chi phí trên việc đạt không xác định.

Trong trace, đường găng dài `20 + max(90, 300) + 30 + 700 + 50 = 1.100 ms`. Với 200.000 yêu cầu, SLO 99,5% cho phép 1.000 sự kiện xấu. Hai cửa sổ cảnh báo có burn rate `(400/5.000)/0,005 = 16` và `(1/500)/0,005 = 0,4`. Cửa sổ ngắn dưới 14,4 nên luật này không gọi người trực. Nếu trích dẫn sai tăng, phân nhóm theo prompt và index, kiểm tra tài liệu có trong top-k hay bị thay nhầm khi ghép nguồn. Dừng phát hành nếu vi phạm ngưỡng chất lượng đã đặt.

</details>

[← Quay lại bài 14](../../lessons/14-observability.md#tu-kiem-tra) · [Bài tiếp theo · 15 · An toàn hệ thống AI →](../../lessons/15-safety.md)

<a id="bai-15"></a>

## 15 · Cache còn dữ liệu sau khi thu hồi quyền

<details>
<summary>Xem ba trường hợp bắt buộc chặn</summary>

Cùng người u được đọc tài liệu D của cả hai tổ chức. Cache ban đầu chỉ có câu trả lời của Sen.

1. Chuyển sang Mây và hỏi lại. Khóa có tenant nên không lấy được bản của Sen.
2. Cố tình chép nhầm bản của Sen vào khóa của Mây. Người dùng có quyền ở cả hai bên nhưng nguồn không thuộc tổ chức hiện hành, phải chặn toàn bộ nội dung.
3. Quay lại Sen và thu hồi quyền đọc D. Khóa vẫn khớp nhưng phép kiểm tra quyền hiện tại thất bại.

Khi ba tài liệu truy xuất đúng mà liên kết ra ngoài phạm vi, đối chiếu lần lượt cache, ngữ cảnh đưa vào model, ánh xạ ID sang nguồn, quyền tại thời điểm trả lời và quyền lúc mở liên kết. Ẩn liên kết vẫn có thể làm lộ nội dung trong câu trả lời. Mã thử chỉ dùng một nguồn. Với nhiều nguồn, xác minh từng nguồn còn hiệu lực, được cấp quyền và nằm trong tập bằng chứng của yêu cầu đó.

</details>

[← Quay lại bài 15](../../lessons/15-safety.md#tu-kiem-tra) · [Bài tiếp theo · 16 · Fine-tuning và LoRA →](../../lessons/16-finetuning.md)

<a id="bai-16"></a>

## 16 · Tách lỗi giá khỏi lỗi định dạng

<details>
<summary>Xem cách chọn retrieval, kiểm tra schema và SFT</summary>

Giá v1 là 80.000 đồng, v2 là 90.000 đồng. Hợp đồng yêu cầu JSON có đúng một trường `vnd` kiểu số nguyên.

| Đầu ra viết sẵn | Đúng schema | Đúng giá hiện hành | Thử trước |
| --- | --- | --- | --- |
| `{"vnd":80000}` | Có | Không | Đọc API hoặc truy xuất bản v2 đúng ngày |
| `90.000 đồng` | Không | Chưa chấm tự động | Ràng buộc đầu ra và kiểm tra kiểu |
| `{"vnd":80000,"vnd":90000}` | Không | Chưa chấm tự động | Chặn tên trường trùng bằng `object_pairs_hook` trước khi giá trị sau che mất giá trị trước |
| `{"vnd":90000}` | Có | Có | Giữ làm ca đối chứng |

Nếu vẫn lặp lỗi định dạng sau khi kiểm tra dữ liệu và prompt, thử SFT với nhiều giá khác nhau, giữ cố định nguồn v2 khi so với baseline. Chấm riêng tỷ lệ hợp lệ và tỷ lệ đúng cả định dạng lẫn giá trên toàn bộ yêu cầu. Hàm `finetuning` tạo một dòng JSONL minh họa cách đưa giá lấy từ nguồn vào lượt hỏi. Phép thử kiểm tra định dạng dữ liệu và bộ chấm, chưa huấn luyện mô hình. Với mặt nạ `[0, 0, 0, 1, 1]`, cắt còn ba vị trí sẽ làm mất cả hai token đích.

Số tham số LoRA là `8 × (4.096 + 4.096) × 2 × 32 = 4.194.304`. Recall giảm từ 49/50 xuống 46/50, tương ứng 98% xuống 92%. Ngưỡng 96% cần ít nhất 48/50 nên giữ bản cũ dù macro-F1 tăng.

</details>

[← Quay lại bài 16](../../lessons/16-finetuning.md#tu-kiem-tra) · [Bài tiếp theo · 17 · Inference và bộ nhớ GPU →](../../lessons/17-inference.md)

<a id="bai-17"></a>

## 17 · Dự trù bộ nhớ cho phần chưa sinh

<details>
<summary>Xem dung lượng khi có sáu và tám phiên</summary>

Trọng số BF16 chiếm 16 tỷ byte, khoảng 14,90 GiB. Sau khi dành thêm 4 GiB cho runtime và dự phòng, còn khoảng 5,10 GiB cho KV. Mỗi phiên dự trù `(4.096 + 2.048) × 128 KiB = 0,75 GiB`.

| Phiên | Trọng số | KV chỉ tính prompt | KV khi đủ 6.144 token/phiên | Tổng gồm 4 GiB dự phòng |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 14,90 GiB | 3 GiB | 4,5 GiB | 23,40 GiB |
| 8 | 14,90 GiB | 4 GiB | 6 GiB | 24,90 GiB |

Tám phiên vừa chỗ lúc nhận prompt nhưng thiếu khoảng 0,90 GiB nếu đều sinh đủ. Trần dự toán là sáu. Đây là phép tính cho full attention và cache không chia sẻ. Khi đo thật, giữ cùng bộ prompt, tách lượt khởi động lạnh, tăng từ 1 lên 4 rồi 6 phiên. Với từng mức, ghi đỉnh VRAM, p95 đến token đầu và đến kết quả cuối, token/giây, lỗi và chất lượng. Chưa có số đo GPU.

</details>

[← Quay lại bài 17](../../lessons/17-inference.md#tu-kiem-tra) · [Bài tiếp theo · 18 · Thiết kế hệ thống →](../../lessons/18-system-design.md)

<a id="bai-18"></a>

## 18 · Hàng đợi đầy và hai tổ chức cùng gửi việc

<details>
<summary>Xem luồng nhận việc và quy tắc luân phiên</summary>

```mermaid
flowchart TD
    A["Xác thực và tra khóa của ý định"] --> B{"Đã nhận việc này?"}
    B -->|Có| C["Kiểm tra nội dung và trả trạng thái hoặc báo xung đột"]
    B -->|Chưa| D{"Còn chỗ cho tổ chức?"}
    D -->|Không| E["Báo quá tải trước khi nhận việc"]
    D -->|Có| F["Giữ chỗ và ghi ticket cùng outbox"]
    F --> G["Sau commit trả mã ticket"]
    F --> H{"Hàng đợi xác nhận?"}
    H -->|Chưa| I["Giữ sự kiện và chờ thử lại"]
    I --> H
    H -->|Rồi| J["Luân phiên lấy việc giữa các tổ chức"]
    J --> K["Ghi kết quả và ID sự kiện trước khi xác nhận"]
```

Trong mô phỏng `queues`, mỗi tổ chức được hai chỗ chờ. Sen gửi ba việc trước. Việc thứ ba bị từ chối, Mây vẫn gửi được hai việc. Worker lấy Sen 1, Mây 1, Sen 2, Mây 2. Nếu một bên rỗng thì bỏ qua. Thử nghiệm chỉ bao gồm nhận và lấy việc có chi phí tương đương. Sơ đồ bổ sung phần lưu bền và xử lý sự cố.

Nếu dừng sau commit, outbox vẫn còn việc. Nếu dừng sau khi phát mà chưa đánh dấu, worker kiểm tra cặp tenant và ID sự kiện để không áp dụng lần thứ hai. Khi có tác động ngoài hệ thống, cần hỗ trợ chống ghi trùng ở bên nhận hoặc đối soát. Chỉ tách dịch vụ khi cần mở rộng độc lập, giới hạn quyền hoặc cô lập sự cố.

64 worker với hai giây mỗi việc chỉ xử lý tối đa 32 việc/giây trước khi xét hạn mức. Nhà cung cấp giới hạn 10 lượt/giây nên lưu lượng 12 việc/giây để lại 120 việc/phút nếu nhận tất cả. Nếu giới hạn hàng đợi, phần vượt phải chờ ở nguồn hoặc nhận thông báo quá tải. Đo riêng tuổi việc cũ nhất và số lượt bị từ chối của từng tổ chức.

</details>

[← Quay lại bài 18](../../lessons/18-system-design.md#tu-kiem-tra) · [Bài tiếp theo · 19 · Ảnh và giọng nói →](../../lessons/19-multimodal.md)

<a id="bai-19"></a>

## 19 · Dấu tiếng Việt và mã đơn sai dù hai nguồn trùng nhau

<details>
<summary>Xem cách chấm CER, WER và mã đơn</summary>

Chuỗi chuẩn `"má"` có hai điểm mã. Trước chuẩn hóa, cả hai chuỗi dự đoán bên dưới đều cần một phép thay và một phép chèn.

| Chuỗi Python | CER ban đầu | Sau NFC | CER sau NFC |
| --- | ---: | --- | ---: |
| `"ma\u0301"` | 2/2 | má | 0/2 |
| `"ma\u0300"` | 2/2 | mà | 1/2 |

Hai câu có WER gộp `(1 + 2)/(4 + 16) = 15%`. Trung bình tỷ lệ từng câu cho 18,75% vì đặt cùng trọng số lên câu ngắn và dài. Với mã đơn, đo thêm khớp tuyệt đối.

`receipts()` tạo 12 biên nhận dạng dòng chữ, ba vị trí đặt mã. Mỗi bản gốc có thêm một bản mất ký tự cuối. Giữ cả tám bản thuộc bố cục thứ ba để thử quy tắc. Vùng mã ghi theo dòng và khoảng cột, bắt đầu từ 0. Mốc giây 1–2 của lời thoại là dữ liệu minh họa. Hai biến thể của một biên nhận dùng chung đoạn thoại. Phép thử đối chiếu ID tệp và khoảng thời gian để bảo đảm bản chép lời không đổi khi cắt ảnh. Không có ảnh, bản thu thật, kết quả OCR hay ASR đo từ thiết bị.

| Ca đủ chữ | Mã chuẩn | Chuỗi giả lập | Kết quả cần điều tra |
| --- | --- | --- | --- |
| 9 | D019 | Ảnh đọc DO19 | Lẫn số 0 với chữ O, sai mẫu mã |
| 10 | D020 | Ảnh đọc D020, tiếng nói thành D099 | Nguồn mâu thuẫn, cần xác nhận |
| 11 | D021 | Cả hai đọc D088 | Hai nguồn thống nhất nhưng cùng sai |

Trên tám bản thử, chuỗi đọc từ biên nhận đúng 2/8. Quy tắc kiểm tra định dạng mã và sự đồng thuận của hai nguồn cho phép tự xử lý 2/8 bản. Một trong hai bản đó sai, tương ứng 1/8 tổng số bản. Cần đối chiếu thêm với đơn trong phạm vi đã xác thực trước hành động có hậu quả. Các ca lỗi được cài sẵn để thử quy tắc, không dùng làm ước lượng chất lượng nhận dạng.

</details>

[← Quay lại bài 19](../../lessons/19-multimodal.md#tu-kiem-tra) · [Bài tiếp theo · 20 · Alignment và thí nghiệm →](../../lessons/20-research.md)

<a id="bai-20"></a>

## 20 · Thử giả thuyết về từ chối quá mức

<details>
<summary>Xem dữ liệu mẫu, phản ví dụ DPO và kế hoạch thí nghiệm</summary>

`preference_pairs(20)` tạo hai câu cho mỗi chủ đề trong mười chủ đề. Một câu có nguồn đúng gói, một câu hỏi về gói khác. Chẳng hạn, chỉ có nguồn nói gói A đổi gói trong một ngày. Với câu hỏi về gói B, câu hỏi xin quy định của B có căn cứ hơn câu trả lời “1 ngày”. Thứ tự trái/phải được đảo theo seed 20. Mười trong 20 phản hồi được chọn dài hơn phản hồi còn lại. Phiếu chấm và nhãn thiết kế được trả riêng. Đây là nhãn tự tạo, chưa có người chấm độc lập. Vì các cặp dùng chung khuôn câu, cần thêm cách hỏi khác và ví dụ phủ định trước khi dùng để nghiên cứu hành vi.

Trong SFT, mô hình học từ câu mẫu. RLHF kiểu InstructGPT huấn luyện mô hình thưởng rồi tối ưu policy. DPO cơ bản học từ chênh lệch log xác suất của một cặp so với mô hình tham chiếu. Với tham chiếu `(-4, -5)`, policy đổi từ `(-4, -5)` sang `(-5, -8)` và beta 0,5, loss giảm từ 0,6931 xuống 0,3133 dù log xác suất của câu được chọn giảm một đơn vị.

**Kế hoạch chốt trước khi sinh kết quả**

- **Giả thuyết** trên 10 câu thiếu nguồn, bản DPO giảm ít nhất hai lần khẳng định vô căn cứ so với SFT. Trên 10 câu đủ nguồn, số lần từ chối sai không được tăng và số câu trả lời đúng không được giảm. Bất kỳ điều kiện nào trượt đều bác bỏ giả thuyết trong lần thử này.
- **Đối chứng** dùng đúng checkpoint SFT ban đầu. Chuẩn bị 20 câu mới thuộc họ câu hỏi và tài liệu chưa dùng khi huấn luyện hoặc chọn cấu hình. Giữ nguyên nguồn, prompt, tokenizer, cách giải mã và giới hạn độ dài. Bộ cặp công khai ở trên chỉ để thử quy tắc chấm.
- **Nhãn** gồm trả lời đúng nguồn, khẳng định sai hoặc thiếu căn cứ, hỏi lại đúng lúc và từ chối sai. Chấm từng câu trước khi ghi thắng, hòa, thua hoặc cả hai sai. Đảo thứ tự, giấu tên mô hình và lưu lý do bất đồng.
- **Ngân sách đánh giá** gồm 20 đầu vào × 2 checkpoint × 1 lần sinh, tối đa 128 token đầu ra mỗi lượt. Trần là 40 lần sinh và 5.120 token đầu ra, chưa gồm đầu vào, huấn luyện hay công chấm. Lưu phiên bản dữ liệu, mã, môi trường, checkpoint, seed và câu trả lời để đối chiếu.

Giữ bản cũ nếu tỷ lệ ưa thích tăng mà bản mới từ chối hầu hết câu đủ nguồn. Để kiểm tra nguyên nhân, làm một thí nghiệm riêng chỉ đổi tỷ lệ cặp khuyến khích từ chối, giữ nguyên số cặp, số bước học và cách chấm. Chưa huấn luyện DPO hoặc đo chất lượng trên mô hình thật.

</details>

[← Quay lại bài 20](../../lessons/20-research.md#tu-kiem-tra) · [Bài tiếp theo · A1 · Chọn mức tự chủ →](../../agents/01-scope.md)
