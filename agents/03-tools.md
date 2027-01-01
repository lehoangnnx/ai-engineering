# A3 · Từ một đề nghị gọi tool đến một vòng lặp có thể kiểm tra

[← Context](02-context.md) · [Chuyên đề](README.md) · [Agentic RAG →](04-retrieval.md)

**Cần biết** · [Tool calling](../lessons/10-agents.md), [MCP và A2A](../lessons/11-protocols.md).  
**Đầu ra** · Thiết kế một công cụ chỉ đọc, viết test từ chối và chạy một vòng lặp có phản hồi. Giải thích điều gì sẽ xảy ra khi model luôn trả một đề nghị sai.

## 1. Thiết kế từ góc nhìn người dùng công cụ

`run_request(url, method, body)` cho phép quá nhiều quyết định mà đầu bài không cần. Một hàm hẹp hơn là `get_quote(team_id, extra_seats)`. Viết mô tả sao cho hai công cụ gần nhau vẫn phân biệt được.

| Thành phần | Hợp đồng ví dụ |
|---|---|
| Khi dùng | Người dùng muốn biết giá cho số chỗ tăng thêm. Không làm thay đổi số ghế |
| Tham số | `team_id` là ID được phép, `extra_seats` là số nguyên từ 1 đến 5, không phải tổng số ghế |
| Môi trường cấp | Danh tính, tenant, quyền đọc, đồng hồ, phiên bản bảng giá |
| Kết quả | `quote_id`, `revision`, đơn giá, đơn vị tiền, thời hạn, trạng thái. Không trả toàn bộ hồ sơ |
| Lỗi | Thiếu trường thì hỏi lại. Không tìm thấy trong phạm vi thì dừng. Hết hạn thì lấy lại báo giá. Timeout thì thử lại có giới hạn nếu còn thời gian |
| Hành vi bị cấm | Chuyển báo giá thành lệnh mua, tự thêm quyền hoặc nhận tổ chức do model gửi |

Tách mã lỗi có thể xử lý khỏi thông báo trình bày cho người dùng. Với tài nguyên không được phép, tránh để phản hồi tiết lộ nó tồn tại ở tổ chức khác. Xem [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents) để thiết kế tên, tham số, nội dung trả về và ca đánh giá công cụ.

## 2. Một lần đi qua vòng lặp

```mermaid
sequenceDiagram
  participant H as Host
  participant M as Model
  participant P as Kiểm quyền
  participant T as Dịch vụ
  H->>M: Mục tiêu, schema và ngân sách
  M-->>H: Đề nghị đọc báo giá
  H->>P: Danh tính đã xác thực và tham số
  alt Thuộc phạm vi
    P-->>H: Cho phép đọc
    H->>T: Yêu cầu giới hạn theo tổ chức
    T-->>H: Báo giá và phiên bản
    H->>M: Quan sát gắn đúng lượt
    M-->>H: Đề nghị hoàn thành
    H->>H: Đối chiếu số lượng và nguồn
  else Thiếu quyền
    P-->>H: Từ chối
    H->>H: Dừng và lưu lý do
  end
```

Có ít nhất ba mã dễ nhầm. ID lượt gọi giúp ghép đúng quan sát với đề nghị của model. ID lần chạy dùng nối trace. Khóa nghiệp vụ dùng nhận ra một thao tác ghi khi có retry, kể cả sau khi đổi phiên. Không dùng ID lượt gọi model thay cho khóa nghiệp vụ nếu mỗi lần thử tạo ID mới.

```python
def get_quote(args, session, prices):
    if type(args) is not dict or set(args) != {"team_id", "extra_seats"}:
        return "invalid"
    team, delta = args["team_id"], args["extra_seats"]
    if type(team) is not str or type(delta) is not int or not 1 <= delta <= 5:
        return "invalid"
    if team not in session["allowed"]:
        return "unavailable"
    price = prices.get((session["tenant"], team))
    if price is None:
        return "unavailable"
    return {"currency": "VND", "subtotal": price * delta}

s = {"tenant": "sen", "allowed": {"T1"}}
class ObservedPrices(dict):
    reads = 0

    def get(self, key):
        self.reads += 1
        return super().get(key)

p = ObservedPrices({("sen", "T1"): 70000, ("may", "T1"): 80000})
req = {"team_id": "T1", "extra_seats": 3}
assert get_quote(req, dict(s, allowed=set()), p) == "unavailable"
assert p.reads == 0
assert get_quote(req, s, p)["subtotal"] == 210000
assert get_quote(dict(req, extra_seats=True), s, p) == "invalid"
assert get_quote(dict(req, tenant="may"), s, p) == "invalid"
assert p.reads == 1
```

Đây chỉ là phần tính tạm. `True` là một trường hợp cần test riêng trong Python vì `bool` kế thừa `int`. Ví dụ chưa cấp ID báo giá, chưa tính thuế, chưa lưu thời hạn, chưa cho phép ghi.

## 3. Chọn ranh giới tích hợp

- Cùng tiến trình và cùng nhóm phát triển, bắt đầu bằng hàm có kiểu rõ. Kiểm thử dễ, lỗi ít tầng.
- Khi nhiều host cần khám phá và gọi cùng năng lực, cân nhắc [MCP](https://modelcontextprotocol.io/docs/learn/architecture). Server công bố tool, client kết nối trong host. Quyền truy cập phải được kiểm tra khi sử dụng. Danh sách tool mô tả khả năng, không tự thay thế hệ thống phân quyền.
- Khi giao một nhiệm vụ có vòng đời riêng cho một agent khác, đọc [bài giao thức](../lessons/11-protocols.md). Chốt ai giữ trách nhiệm hoàn thành, kết quả gồm gì và ai hủy được việc. Tránh thêm giao thức chỉ vì muốn có thêm một tên công nghệ trong CV.

## 4. Tự quan sát vòng lặp chạy

```sh
python3 labs/migration-gate/demo.py
python3 labs/migration-gate/demo.py --interactive
```

Xem [hướng dẫn tương tác](../labs/migration-gate/README.md). Ở chế độ mặc định, xem quan sát thứ ba và dự đoán bước thứ tư. Mở [hàm run](../labs/migration-gate/gate.py) rồi tìm bốn trách nhiệm riêng biệt gồm chọn bước, xác thực, thực hiện và xác nhận kết quả. Bản phát lại dùng danh sách có sẵn. Ở chế độ Ollama, model nhận quan sát mới rồi mới quyết định.

<details>
<summary>Điều gì xảy ra nếu model lặp cùng một lệnh đọc?</summary>

Mỗi lần vẫn tiêu một bước. Hết giới hạn, host trả `budget` và không phát hành đề nghị. Để dừng sớm, có thể ghi bộ ba công cụ, tham số chuẩn hóa và phiên bản trạng thái. Chỉ chặn lặp khi không có tiến triển. Kiểm tra trạng thái tác vụ đang chạy có thể cần đọc nhiều lần, phải có khoảng chờ và deadline riêng.

</details>

**Qua bài khi** thêm được test hợp lệ, test sai kiểu, test sai quyền và test buộc dừng dù model không hợp tác. Quyền và điều kiện hoàn thành phải nằm ở host.

**Kiểm tra sau bài** · Viết test cho dữ liệu ngoài phạm vi và giới hạn vòng lặp. [Tự ôn A3](../practice/README.md) với lệnh `python3 practice/study.py --topic A3 --quiz` từ gốc repo.
