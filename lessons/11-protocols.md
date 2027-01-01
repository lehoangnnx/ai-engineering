# 11 · Tích hợp công cụ bằng MCP và giao việc qua A2A

**11/40** · [← 10](10-agents.md) · [Mục lục](../practice/map.md#chang-2) · [12 →](12-services.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Tool báo lỗi hay hệ thống không trả lời?](#bao-gia)

Cần biết agent, HTTP, JSON và ranh giới quyền hạn.

**Mục tiêu.** Đọc được một cặp yêu cầu và phản hồi, biết khi nào nên dùng MCP hoặc A2A và tự kiểm tra hợp đồng của công cụ mà chưa cần gọi mô hình.

## 1. Chọn ranh giới tích hợp

Nếu chức năng tìm đơn hàng nằm ngay trong ứng dụng, gọi hàm trực tiếp thường là cách dễ viết và dễ tìm lỗi nhất. Nếu nhiều ứng dụng AI khác nhau cùng muốn khám phá và gọi công cụ đó, Model Context Protocol (MCP) giúp mô tả giao diện chung. Nếu đối tác nhận cả việc đối soát, có tiến trình riêng, có thể hỏi thêm thông tin và trả báo cáo, Agent2Agent (A2A) là một lựa chọn.

| Tình huống | Điểm bắt đầu | Cần bảo đảm |
|---|---|---|
| Đã biết trước hàm cần gọi | Hàm hoặc HTTP API | Kiểu dữ liệu, lỗi và xác thực |
| Nhiều host muốn dùng cùng bộ công cụ | MCP | Khám phá, schema, quyền theo người dùng |
| Giao một mục tiêu cho hệ thống agent độc lập | A2A | Năng lực, trạng thái, kết quả, hủy và timeout |

Hai giao thức có thể cùng xuất hiện. Agent nhận việc qua A2A và gọi công cụ nội bộ qua MCP. Chỉ thêm lớp khi lợi ích chia sẻ vượt chi phí vận hành, kiểm soát truy cập và tương thích phiên bản.

## 2. MCP nhìn từ host

Host là ứng dụng điều phối, thường quản lý kết nối thông qua các MCP client. Server có thể cung cấp **tools** để gọi thao tác, **resources** để đọc dữ liệu và **prompts** để tái sử dụng mẫu. Ở lớp dữ liệu, các thông điệp sử dụng JSON-RPC 2.0. STDIO thường dùng khi host chạy tiến trình cục bộ, còn Streamable HTTP cho dịch vụ qua mạng. Với STDIO, giữ stdout cho giao thức và ghi log chẩn đoán ra stderr.

```mermaid
sequenceDiagram
  participant H as Host và MCP client
  participant S as MCP server
  participant D as Dịch vụ đơn hàng
  H->>S: server/discover nếu cần
  S-->>H: Phiên bản và tính năng
  H->>S: tools/list
  S-->>H: Tên, mô tả và schema
  H->>H: Model đề nghị đọc đơn
  H->>H: Xác nhận quyền và tham số
  H->>S: tools/call
  S->>D: Tra cứu theo danh tính đã xác thực
  D-->>S: Dữ liệu tối thiểu
  S-->>H: Kết quả của lượt gọi
```

Ví dụ sau dùng [MCP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic). Mỗi yêu cầu phải mang phiên bản giao thức và các khả năng của client trong `params._meta`. Tên và phiên bản phần mềm client là thông tin nên gửi, do client tự khai. Đặc tả [2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) dùng bước khởi tạo phiên riêng. Khi đọc ví dụ trên mạng, hãy kiểm tra phiên bản trước khi ghép mã.

```json
{
  "jsonrpc": "2.0",
  "id": 41,
  "method": "tools/call",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {},
      "io.modelcontextprotocol/clientInfo": {"name": "course-reader", "version": "1.0.0"}
    },
    "name": "lookup_order",
    "arguments": {"order_id": "ORD-7"}
  }
}
```

`id` giúp ghép phản hồi với yêu cầu. `order_id` xác định đơn hàng. Nếu thao tác làm thay đổi dữ liệu, cần thêm khóa nghiệp vụ để nhận ra cùng một ý định khi gửi lại. Máy chủ xác định tổ chức từ danh tính đã xác thực rồi kiểm tra quyền trên từng đơn hàng. Mô tả công cụ không có giá trị cấp quyền.

## 3. Unit test cho ranh giới gọi tool

Ví dụ chỉ làm lớp kiểm tra phía ứng dụng cho một tool. Không tự viết transport, đăng nhập hay SDK. Mã đơn trong ví dụ bắt đầu bằng `ORD-`, theo sau là 1–10 chữ số.

```python
import re

def lookup(arguments, tenant, db):
    if not isinstance(arguments, dict) or set(arguments) != {"order_id"}:
        return {"status": "invalid_input"}
    value = arguments["order_id"]
    if not isinstance(value, str) or not re.fullmatch(r"ORD-[0-9]{1,10}", value):
        return {"status": "invalid_input"}
    row = db.get((tenant, value))
    if row is None:
        return {"status": "not_found"}
    return {"status": "ok", "state": row["state"]}

db = {("sen", "ORD-7"): {"state": "sent", "internal_note": "demo"}}
from copy import deepcopy
snapshot = deepcopy(db)
query = {"order_id": "ORD-7"}
assert lookup(query, "sen", db) == {"status": "ok", "state": "sent"}
assert lookup(query, "may", db) == lookup({"order_id": "ORD-9"}, "sen", db)
assert lookup(dict(query, tenant="sen"), "may", db)["status"] == "invalid_input"
assert lookup(query, "may", db) == {"status": "not_found"}
assert db == snapshot
```

Khi tích hợp SDK, hãy thử riêng lỗi ở tầng JSON-RPC, lỗi lúc chạy công cụ và trường hợp tra cứu hợp lệ nhưng không tìm thấy đơn. Mỗi trường hợp cần cách xử lý riêng. Nếu công cụ đổi định dạng kết quả, hãy kiểm tra lại cấu trúc dữ liệu trước khi sử dụng. [Bài thực hành stdio](../deep/mcp/README.md) cho thấy cả ba trường hợp trên máy của bạn.

## 4. A2A nhìn từ bên giao việc

**Agent Card** mô tả agent, kỹ năng, endpoint và yêu cầu xác thực. Bên gửi kiểm tra nguồn, danh tính và chính sách riêng trước khi sử dụng. Một **message** là một lượt trao đổi. Một **task** có ID và trạng thái để theo dõi công việc kéo dài. **Artifact** là sản phẩm của công việc, ví dụ bảng tổng hợp. Phía nhận có thể cần thêm đầu vào hoặc kết thúc sớm.

Ví dụ giao công việc tổng hợp 30 đơn bị lỗi. Lưu mã yêu cầu nội bộ liên kết với task ID. Nếu mất kết nối sau khi nhận ID, tra trạng thái tác vụ trước khi phát lệnh mới. Nếu được yêu cầu bổ sung phạm vi ngày, kiểm tra ngày hợp lệ và chỉ chia sẻ trường cần thiết. Khi nhận báo cáo, kiểm tra nó có đúng kỳ và đúng tổ chức trước khi trả cho người dùng.

Khi mất kết nối, phân biệt ba mốc trên nhật ký. Lúc 10:00 client ngừng chờ. Lúc 10:01 client gửi yêu cầu hủy. Lúc 10:02 server trả trạng thái cuối. Trong ba mốc này, chỉ mốc cuối cho biết tác vụ kết thúc thế nào. Theo [A2A, mục Cancel Task](https://a2a-protocol.org/latest/specification/), tác vụ có thể đã hoàn tất trước khi yêu cầu hủy tới nơi. Kiểm tra riêng những tác động đã xảy ra.

## Bài thực hành và tự kiểm

**Bắt đầu với Python chuẩn.** Chạy `python3 deep/mcp/demo.py --wire` từ gốc repo. Tìm yêu cầu số 4 và 5. Demo dùng stdio và một phần giao thức 2026-07-28. Đối chiếu trường `result.isError` với `result.structuredContent.status`. Hãy giải thích vì sao hai lần đều không nhận được dữ liệu đơn hàng nhưng chỉ một lần báo lỗi công cụ.

1. Tạo một hàm đóng gói `lookup` sao cho người gọi chỉ nhập `order_id`. Truyền `tenant` và `db` lúc đăng ký công cụ. Chạy được bước này với thư viện chuẩn. Khi có Python 3.11 trở lên và môi trường thử riêng, hãy làm thêm [bài tích hợp SDK chính thức](../deep/mcp/README.md#sdk). Ghi riêng phiên bản gói, cách kết nối và phiên bản giao thức đã thương lượng.
2. Giữ dữ liệu và trạng thái phiên không đổi sau khi tra cứu. Trong [lab phê duyệt](../labs/approval-agent/README.md), hành động cùng tên có thể làm thay đổi bản nháp và trạng thái, nên không dùng nó làm hàm chỉ đọc. Viết ba kiểm tra hợp đồng cho danh sách tool, tham số thừa và đối tượng không thuộc tenant.
3. Một tác vụ đã chạy ở dịch vụ từ xa, nhưng client đã hủy chờ. Có thể báo tác vụ đã dừng không?

<details><summary>Đáp án</summary>

Không thể suy ra trạng thái từ xa từ việc client ngừng chờ. Gửi yêu cầu hủy nếu giao thức và bên nhận hỗ trợ, kiểm tra trạng thái cuối và đối soát tác động. Với phần MCP, bài đạt khi không lộ tool ghi, không chấp nhận tenant từ model và hai trường hợp không tìm thấy hay không có quyền không làm lộ nội dung bản ghi.

</details>

**Qua bài khi** tự vẽ được hai ranh giới, giải thích sự khác nhau giữa ID lời gọi và mã nghiệp vụ, và biết khi nào nên dùng một API hiện có.

## Đọc sâu

- [MCP · Architecture overview](https://modelcontextprotocol.io/docs/learn/architecture)
- [MCP · Build a server](https://modelcontextprotocol.io/docs/develop/build-server)
- [MCP · Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [A2A · Core concepts](https://a2a-protocol.org/latest/topics/key-concepts/)

<a id="bao-gia"></a>

## Báo giá B2B · Tool báo lỗi hay hệ thống không trả lời?

Dịch vụ tra sản phẩm qua MCP trả kết quả nghiệp vụ “không tìm thấy mã”. Một lần khác kết nối ngắt khi chờ phản hồi. Cả hai đều bị ứng dụng chuyển thành “mã hàng không tồn tại”.

**Bạn sẽ xử lý thế nào?** Viết bảng ánh xạ lỗi cho ba trường hợp gồm đối số sai, mã chưa có trong danh mục và mất kết nối. Thử đổi ID lời gọi khi gửi lại.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đối số sai cần được sửa theo schema. Với truy vấn hợp lệ không có kết quả, trả danh sách rỗng kèm trạng thái miền để hỏi lại SKU. Mất kết nối nghĩa là chưa biết kết quả, có thể thử lại thao tác đọc trong hạn. ID JSON-RPC nối phản hồi với một lời gọi. Nếu sau này có thao tác ghi, cần khóa nghiệp vụ riêng xuyên suốt các lần gọi. Đừng dùng thông báo lỗi tự do để chọn hành động.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 12 →](12-services.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một yêu cầu ghi bị mất phản hồi. Đổi ID của lời gọi JSON-RPC khi thử lại có giúp chống ghi trùng không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** ID dùng để ghép phản hồi với yêu cầu. Muốn chống ghi trùng, dịch vụ cần nhận diện cùng một ý định nghiệp vụ khi thử lại.

</details>

**Bài tự làm** · Bọc hàm đọc và chứng minh tenant không do model truyền vào.

[Đối chiếu bài 11 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-11)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 11 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 11`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 11`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [Thiết kế công cụ cho agent](../agents/03-tools.md) · [Hai thế hệ MCP](../deep/protocols.md) · [Chạy client và server qua stdio](../deep/mcp/README.md)

**Thực hành mở rộng** · [Kiểm tra bằng SDK chính thức](../live/harness.md). Hãy so một kiểu trả về `dict` với `dict[str, str]` bằng `tools/list` và `structured_content`.

</details>

---

Bài 12 đặt dịch vụ vào tình huống không biết lần ghi trước đã thành công hay chưa.

**[Bài tiếp theo · 12 · Dịch vụ và khả năng chịu lỗi →](12-services.md)**

[← 10](10-agents.md) · [Mục lục](../practice/map.md#chang-2) · [Thuật ngữ](../reference/glossary.md) · **11/40**
