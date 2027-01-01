# P1 · Khi một lệnh gọi công cụ đi qua nhiều hệ thống

**31/40** · [← M2](memory-lab.md) · [Mục lục](../practice/map.md#chang-5) · [P2 →](mcp/README.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Hai mã ID cho một lần phát hành](#bao-gia)

**Tình huống** · Khách muốn tra hai đơn hàng. Đơn thứ hai trả kết quả trước. Ứng dụng báo sai trạng thái dù cả hai lệnh đều trả dữ liệu hợp lệ. Một đồng nghiệp đề nghị lưu kết nối lâu hơn. Người khác muốn đổi SDK. Bạn cần xem bằng chứng gì để biết nên sửa ở đâu?

Dành 45–60 phút. Cần đọc được JSON, biết gọi hàm Python và phân biệt xác thực danh tính với kiểm tra quyền. Đích đến là lần theo một yêu cầu từ mô hình đến dữ liệu nghiệp vụ rồi quay về đúng người dùng.

## 1. Theo dõi hai đơn hàng

**Host** là ứng dụng chứa vòng lặp điều khiển agent. Nó nhận đề nghị từ mô hình, kiểm tra điều kiện và dùng một **client** để gửi yêu cầu đến máy chủ cung cấp công cụ. Ở đây host chủ động gán số cho mỗi yêu cầu JSON-RPC. Hai lớp có cách đặt mã khác nhau.

| Đề nghị của mô hình | ID JSON-RPC | Tham số đã kiểm tra | Kết quả nhận theo thời gian |
|---|---|---|---|
| `call_A` | 41 | `ORD-7` | Về thứ hai, đã gửi hàng |
| `call_B` | 42 | `ORD-9` | Về trước, chưa tìm thấy |

Hãy thử ghép danh sách yêu cầu và phản hồi theo vị trí. Phản hồi đầu tiên sẽ gắn với `ORD-7`. Không có trường dữ liệu nào sai kiểu để bộ kiểm tra kiểu phát hiện.

```python
requests = [(41, "call_A"), (42, "call_B")]
replies = [(42, "not_found"), (41, "sent")]
wrong = {call: state for (_, call), (_, state) in zip(requests, replies)}
pending = dict(requests)
assert len(pending) == len(requests)
right = {}
for rid, state in replies:
    call = pending.pop(rid)
    right[call] = state
assert not pending
assert wrong["call_A"] == "not_found" and right["call_A"] == "sent"
print(right)
```

Trong ví dụ, `pop` khiến ID lạ hoặc lặp lại gây lỗi. Trong ứng dụng phục vụ nhiều kết nối, đặt bảng chờ trong phạm vi từng phiên client hoặc ghép thêm mã kết nối. Giữ cả hạn chờ và cách xử lý phản hồi muộn. Nếu rút lại một yêu cầu rồi tái sử dụng ID quá sớm, phản hồi cũ có thể bị gắn với việc mới.

Theo [JSON-RPC 2.0](https://www.jsonrpc.org/specification) và [lớp giao thức MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic), máy chủ trả lại đúng ID của yêu cầu hợp lệ. Với MCP, dùng chuỗi hoặc số nguyên, tránh trùng giữa các yêu cầu còn chờ. ID `41` và chuỗi `"41"` khác nhau. Trong Python, `True == 1` nên cần kiểm tra kiểu trước khi tra bảng.

Nếu sau này thêm thao tác đặt hàng, giữ riêng **khóa nghiệp vụ** cho từng ý định đã được duyệt. Một lần thử lại có thể mang ID giao thức mới nhưng vẫn cần cùng khóa nghiệp vụ. [Bài A5](../agents/05-durability.md) giải thích cách đối soát sau timeout.

## 2. Vì sao hai hướng dẫn MCP lại bắt đầu khác nhau?

Tài liệu trong bài được đối chiếu ngày 01/01/2027. Phiên bản gói SDK và ngày ban hành đặc tả là hai trục riêng. Kiểm tra cả hai khi tái hiện lỗi.

| Điểm cần xem | [Đặc tả 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) | [Đặc tả 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) |
|---|---|---|
| Thiết lập ban đầu | Client gửi `initialize`, hai bên thống nhất phiên bản và công bố khả năng. Client gửi `notifications/initialized` | Máy chủ phải hỗ trợ `server/discover`. Client đã biết hai bên tương thích có thể gọi thẳng |
| Một yêu cầu độc lập | Có thông tin đã trao đổi trong giai đoạn khởi tạo | Mỗi yêu cầu cần phiên bản và khả năng của client trong `params._meta` |
| Dữ liệu cần giữ qua nhiều lượt | Phải phân biệt trạng thái kết nối và dữ liệu ứng dụng | Nếu thao tác cần tham chiếu trạng thái cũ, truyền mã định danh rõ ràng và kiểm tra lại quyền |
| Báo cáo kết quả | Client gặp dạng phản hồi cũ chưa có `resultType` | Máy chủ gửi `resultType`. Client tương thích ngược hiểu trường vắng mặt là `complete` |

Điều dễ bỏ sót nằm ở [bảng trường bắt buộc](https://modelcontextprotocol.io/specification/2026-07-28/basic). `io.modelcontextprotocol/protocolVersion` và `io.modelcontextprotocol/clientCapabilities` bắt buộc. `io.modelcontextprotocol/clientInfo` nên gửi nhưng là thông tin tự khai. Máy chủ không được cấp quyền chỉ dựa vào tên client.

**Thử đọc SDK** · Mở [cách chọn phiên bản trong Python SDK](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/protocol-versions.md). Tìm ba chế độ `auto`, `legacy` và phiên bản được chỉ định cụ thể. Với một máy chủ stdio chưa biết đời nào, bước thăm dò giúp tránh gọi nhầm một phương thức cùng tên ở hai thế hệ. Nếu máy chủ trả lỗi hiện đại có danh sách phiên bản hỗ trợ, hãy tìm phiên bản chung. Hạ về giao thức cũ ngay có thể che mất nguyên nhân. Với thao tác ghi mà kết quả chưa rõ, phải đối soát trước khi phát lại.

## 3. Tách ba loại thất bại

```mermaid
flowchart TD
    A["Phản hồi đã ghép đúng ID"] --> B{"Có error ở cấp JSON-RPC?"}
    B -->|Có| C["Xem mã lỗi và phiên bản"]
    B -->|Không| D{"Loại kết quả?"}
    D -->|input_required| E["Xét yêu cầu bổ sung"]
    D -->|complete| F{"Công cụ báo isError?"}
    D -->|Không hỗ trợ| G["Dừng và ghi nhận"]
    F -->|Có| H["Sửa đầu vào hoặc chuyển người"]
    F -->|Không| I["Đối chiếu kết quả nghiệp vụ"]
```

| Điều quan sát được | Phân loại | Phản ứng cho công cụ tra đơn |
|---|---|---|
| Máy chủ trả `-32602` vì thiếu thông tin bắt buộc | Sai hợp đồng giao thức | Sửa cách tạo yêu cầu trong client. Gửi nguyên bản cũ sẽ lặp lỗi |
| Gọi đúng tên công cụ, nhưng mã đơn sai định dạng | Lỗi thực thi công cụ, `isError: true` | Cho phép sửa tham số trong giới hạn lượt. Không tự đoán mã của khách |
| Máy chủ trả `not_found` trong dữ liệu kết quả | Tra cứu đã hoàn tất | Thông báo không tìm thấy trong phạm vi được phép. Không kết luận đơn không tồn tại ở mọi tổ chức |
| Phản hồi bị mất | Chưa biết kết quả | Kiểm tra hạn chờ. Tách thao tác chỉ đọc khỏi thao tác có thể đã ghi |

[Đặc tả công cụ](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) và [schema lỗi](https://modelcontextprotocol.io/specification/2026-07-28/schema) phân biệt công cụ không tồn tại với tham số không thỏa `inputSchema` của một công cụ đã biết. Cả hai đều khác trường hợp `arguments` sai kiểu ở ngay lớp yêu cầu. Giá trị `not_found` do ứng dụng trong bài quy định.

Khi máy chủ cần hỏi thêm, `resultType` có thể là `input_required`. Ví dụ, người dùng chưa chọn khoảng thời gian báo cáo. Client phải kiểm tra loại thông tin được phép hỏi, trình bày cho người dùng và gửi câu trả lời gắn với yêu cầu, kèm `requestState` nếu có. Không tự suy ra rằng người dùng đã duyệt hành động ghi. Vòng hỏi bổ sung cũng cần giới hạn. Bài thực hành tiếp theo chỉ nhận `complete` và dừng ở những kết quả khác.

## 4. Đổi đường truyền làm thay đổi điều gì?

Với [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio), client mở tiến trình con. Mỗi dòng là một thông điệp JSON-RPC. Một dòng log bình thường in ra stdout cũng có thể làm hỏng bộ đọc. Gửi log sang stderr. Nếu chuỗi chứa xuống dòng, bộ mã hóa JSON phải biểu diễn ký tự đó bên trong chuỗi.

Với [Streamable HTTP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), mỗi thông điệp từ client đi qua một POST riêng. Phản hồi có thể là JSON hoặc luồng sự kiện SSE. Với lệnh `tools/call` trong ví dụ, ngoài phần thân còn có các trường sau.

```http
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: lookup_order
```

Đây là ba trường cần đối chiếu, chưa phải một HTTP request hoàn chỉnh. Nếu tên trong header và thân khác nhau, máy chủ phải từ chối theo đặc tả. Ngắt luồng phản hồi không chứng minh dịch vụ phía sau đã hoàn tác. Khi chuyển từ stdio sang HTTP, cần thiết kế lại xác thực, giới hạn thời gian, xử lý ngắt kết nối và cách truyền thông tin quan sát.

### Khi một phản hồi về muộn

Một client ngừng chờ lệnh 41 rồi dùng lại số 41 cho một lệnh mới trên cùng kênh. Phản hồi cũ đến đúng lúc lệnh mới đang chờ. Kiểm tra `id in waiting` có thể thành công, dù phản hồi bị giao sai người. [Quy tắc ID của MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic) là điểm bắt đầu để đọc lại thiết kế.

Trong bài này, cấp ID mới cho mỗi lần gọi và không tái sử dụng trong suốt vòng đời kênh. Chỉ gỡ mục đang chờ sau khi xác minh kiểu và cấu trúc. Phản hồi về sau khi đã bỏ chờ thì đánh dấu là đến muộn. Lưu riêng mã công việc để đối soát nếu dịch vụ đã ghi. Khi thử lại **cùng ý định**, ID của lần gọi có thể thay đổi còn khóa nghiệp vụ cần giữ nguyên.

**Thử trên giấy.** Với hai yêu cầu mang ID `41` và `"41"`, liệt kê kết quả của ba phép ghép bằng thứ tự đến, bằng `str(id)` và bằng ID còn nguyên kiểu. Cách nào vẫn đúng nếu đảo phản hồi? Trong Python, thêm `True` và `1` để kiểm tra vì sao phải kiểm tra kiểu trước khi tra bảng.

## 5. Bài kiểm tra thiết kế

Một khách yêu cầu tổng hợp 500 đơn. Lệnh mất 4 phút, người dùng có thể đóng ứng dụng rồi quay lại tải báo cáo. Có cần dùng A2A ngay không? Chọn một thiết kế và vẽ luồng khôi phục khi ứng dụng đóng đúng lúc máy chủ nhận việc.

<details>
<summary>Đối chiếu sau khi vẽ</summary>

Nếu chỉ một dịch vụ sở hữu công việc, API tạo tác vụ và đọc trạng thái qua mã công việc có thể đã đủ. Nếu nhiều ứng dụng agent dùng chung dịch vụ, có thể công bố các công cụ tạo và tra báo cáo qua MCP. Khi giao hẳn mục tiêu cho một agent độc lập có thể trao đổi thêm và trả sản phẩm, đối chiếu [vòng đời tác vụ A2A](https://a2a-protocol.org/latest/specification/).

Dù chọn đường nào, lưu khóa ý định trước khi tạo việc, ánh xạ sang mã tác vụ khi nhận được và tra cứu theo khóa cũ nếu phản hồi mất. Máy chủ cần hỗ trợ cơ chế đối soát đó. Kiểm tra quyền hiện tại khi tải kết quả. Nếu quyền đã bị thu hồi, trạng thái hoàn tất của tác vụ không đủ để cho phép tải.

</details>

**Qua bài khi** bạn chỉ đúng lớp phát sinh lỗi từ một cặp thông điệp, biết trường nào bắt buộc và chứng minh được hai phản hồi đảo thứ tự vẫn tới đúng người gọi. [Mở bài thực hành →](mcp/README.md)

<a id="bao-gia"></a>

## Báo giá B2B · Hai mã ID cho một lần phát hành

Lời gọi JSON-RPC số 41 bị ngắt, client mở phiên mới và gửi lời gọi số 7. Nghiệp vụ vẫn là Q17 của Sen. Cùng lúc Mai cũng có yêu cầu Q17.

**Bạn sẽ xử lý thế nào?** Vẽ ba dòng log và đánh dấu khóa được phép trùng. Thiết kế phản hồi nếu lần hai đổi số lượng đã xác nhận.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

ID 41 và 7 dùng ghép phản hồi trong phiên. Khóa chống ghi trùng của lab là cặp tổ chức và yêu cầu. Sen/Q17 lặp nguyên dữ liệu trả `replay` sau kiểm tra quyền. Cùng khóa nhưng thay nội dung trả `conflict` khi cả lần đầu đã ghi và lần sau có xác nhận tương ứng. Mai/Q17 phải qua quy trình riêng. Trong hệ thống nhiều loại hành động, thêm phạm vi thao tác vào khóa.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống P2 →](mcp/README.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Client gửi hai yêu cầu có ID 12 và 13. Phản hồi cho 13 về trước. Có thể giao nó cho yêu cầu đang chờ lâu nhất không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** Ghép theo ID, hoàn thành 13 và tiếp tục chờ 12. Thứ tự đến không cho biết phản hồi thuộc lời gọi nào.

</details>

**Bài tự làm** · Ghép đúng hai phản hồi trả về theo thứ tự đảo ngược.

[Đối chiếu bài P1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-p1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic P1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic P1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done P1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Ôn bài 11](../lessons/11-protocols.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

P2 cho bạn nhìn thấy từng thông điệp đi qua hai tiến trình Python.

**[Bài tiếp theo · P2 · Thực hành MCP qua stdio →](mcp/README.md)**

[← M2](memory-lab.md) · [Mục lục](../practice/map.md#chang-5) · [Thuật ngữ](../reference/glossary.md) · **31/40**
