# A3 · Từ một đề nghị gọi tool đến một vòng lặp có thể kiểm tra

**23/40** · [← A2](02-context.md) · [Mục lục](../practice/map.md#chang-4) · [A4 →](04-retrieval.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Một tool tiện lợi đến mức nguy hiểm](#bao-gia)

**Cần biết** · [Tool calling](../lessons/10-agents.md), [MCP và A2A](../lessons/11-protocols.md).  
**Đầu ra** · Thiết kế một công cụ chỉ đọc, kiểm thử cả trường hợp phải từ chối và chạy một vòng lặp có phản hồi. Giải thích điều gì xảy ra khi mô hình cứ lặp lại một đề nghị sai.

## 1. Thiết kế từ góc nhìn người dùng công cụ

Với yêu cầu báo giá, một công cụ như `run_request(url, method, body)` cho phép mô hình tự chọn cả địa chỉ lẫn phương thức HTTP. Trong khi đó, `get_quote(team_id, extra_seats)` chỉ yêu cầu mô hình xác định nhóm và số chỗ cần thêm. Hãy mô tả rõ điểm khác nhau giữa công cụ báo giá và công cụ đặt mua.

| Thành phần | Hợp đồng ví dụ |
|---|---|
| Khi dùng | Người dùng muốn biết giá cho số chỗ tăng thêm. Không làm thay đổi số ghế |
| Tham số | `team_id` là ID được phép, `extra_seats` là số nguyên từ 1 đến 5, không phải tổng số ghế |
| Dữ liệu do hệ thống cung cấp | Danh tính, tổ chức, quyền đọc, đồng hồ, phiên bản bảng giá |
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

Ba loại mã dưới đây giải quyết ba vấn đề khác nhau.

- **Mã lượt gọi** giúp ghép câu trả lời của công cụ với đúng đề nghị của mô hình.
- **Mã lần chạy** nối các sự kiện của cùng một lần thực thi thành nhật ký có thể truy vết (trace).
- **Khóa nghiệp vụ** giúp dịch vụ nhận ra cùng một thao tác ghi khi phải gửi lại, kể cả sau khi đổi phiên. Nếu mỗi lần gọi mô hình tạo mã mới, dùng mã đó làm khóa nghiệp vụ có thể khiến cùng một yêu cầu được ghi hai lần.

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

Hàm trên mới tính giá tạm thời. Cần kiểm thử riêng `True` vì `bool` kế thừa `int` trong Python. Ví dụ chưa cấp mã báo giá, tính thuế, lưu thời hạn hay cho phép ghi.

## 3. Chọn ranh giới tích hợp

- Nếu các thành phần chạy trong cùng tiến trình và do một nhóm phát triển, hãy bắt đầu bằng hàm có kiểu dữ liệu rõ ràng. Khi đó ít lớp trung gian hơn và việc kiểm thử cũng đơn giản hơn.
- Khi nhiều host cần khám phá và gọi cùng năng lực, cân nhắc [MCP](https://modelcontextprotocol.io/docs/learn/architecture). Server công bố tool, client kết nối trong host. Quyền truy cập phải được kiểm tra khi sử dụng. Danh sách tool mô tả khả năng, không tự thay thế hệ thống phân quyền.
- Khi giao một nhiệm vụ có vòng đời riêng cho một agent khác, đọc [bài giao thức](../lessons/11-protocols.md). Chốt ai giữ trách nhiệm hoàn thành, kết quả gồm gì và ai hủy được việc. Tránh thêm giao thức chỉ vì muốn có thêm một tên công nghệ trong CV.

## 4. Tự quan sát vòng lặp chạy

```sh
python3 labs/migration-gate/demo.py
python3 labs/migration-gate/demo.py --interactive
```

Xem [hướng dẫn tương tác](../labs/migration-gate/README.md). Ở chế độ mặc định, xem quan sát thứ ba và dự đoán bước thứ tư. Mở [hàm run](../labs/migration-gate/gate.py) rồi tìm bốn trách nhiệm riêng biệt gồm chọn bước, xác thực, thực hiện và xác nhận kết quả. Bản phát lại dùng danh sách có sẵn. Ở chế độ Ollama, model nhận quan sát mới rồi mới quyết định.

**Dự đoán trước khi chạy.** So sánh ba lệnh sau từ gốc repo. Cả ba đều chủ ý trả mã thoát 1. Đọc `outcome`, `steps` và `proposal` để phân biệt nguyên nhân. Theo cách [đánh giá công cụ của Anthropic](https://www.anthropic.com/research/writing-tools-for-agents), nên ghi cả lỗi lẫn số lần gọi để thấy chi phí của quá trình sửa sai.

```sh
python3 labs/migration-gate/demo.py --budget 6
printf '%s\n' '{"action":"read","target":"billing","timeout_ms":0,"retries":0}' | python3 labs/migration-gate/demo.py --interactive
printf '%s\n' '{"action":"finish","target":"","timeout_ms":0,"retries":0}' | python3 labs/migration-gate/demo.py --interactive
```

<details>
<summary>Vì sao cả ba lần đều không có nháp?</summary>

Bản phát lại đã sửa đúng sau 6 lượt nhưng chưa kịp `finish`, nên kết thúc bằng `budget`. Đọc `billing` nằm ngoài phạm vi nên bị `denied` ngay lượt đầu. Kết thúc khi chưa sửa gì cho kết quả `incomplete`. Trong [hàm run](../labs/migration-gate/gate.py), lỗi `changed_attempt_count` lại cho phép sửa tiếp vì đề nghị đúng cấu trúc và nằm trong phạm vi.

</details>

<details>
<summary>Điều gì xảy ra nếu model lặp cùng một lệnh đọc?</summary>

Mỗi đề nghị đọc hợp lệ đều mất một lượt, kể cả khi chỉ trả lại dữ liệu đã biết. Đề nghị sai cấu trúc hoặc ngoài phạm vi khiến lab dừng ngay. Khi hết lượt, chương trình điều khiển trả `budget` và không chuyển bản nháp đi duyệt. Để phát hiện vòng lặp, hãy ghi tên công cụ, tham số đã chuẩn hóa và phiên bản trạng thái. Chỉ dừng nếu việc lặp lại không còn giúp tiến triển. Riêng khi theo dõi tác vụ đang chạy, ta có thể cần đọc nhiều lần, với khoảng chờ và thời hạn riêng.

</details>

**Qua bài khi** bạn viết được bốn kiểm thử cho đầu vào hợp lệ, sai kiểu, thiếu quyền và trường hợp phải dừng dù mô hình chưa chịu kết thúc. Chương trình điều khiển phải tự kiểm tra quyền và điều kiện hoàn thành.

<a id="bao-gia"></a>

## Báo giá B2B · Một tool tiện lợi đến mức nguy hiểm

Hàm `quote(email, org, discount, send)` cho model tự chọn tổ chức, tỷ lệ giảm và có gửi thư hay không. Khó phân biệt lần gọi thử với lệnh có hiệu lực.

**Bạn sẽ xử lý thế nào?** Tách giao diện thành các thao tác có quyền khác nhau. Định nghĩa kết quả khi thiếu số lượng và điều kiện để vòng lặp ngừng gọi lại.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Cho model đề nghị dòng hàng và tra danh mục chỉ đọc trong phạm vi phiên. Dịch vụ lập nháp trả `needs_quantity` hoặc `draft_id` kèm phiên bản. Khi thiếu số lượng, hỏi người mua rồi tạm dừng. Dịch vụ riêng nhận quyết định duyệt từ người có quyền và kiểm tra lại bản nháp. Giới hạn cả tổng lượt lẫn lần lặp cùng tham số. Ghi tên tool và mã kết quả để chẩn đoán, tránh lưu nguyên thư.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A4 →](04-retrieval.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một công cụ chỉ nhận số lượng nguyên từ 1 đến 5. Vì sao `isinstance(value, int)` và kiểm tra khoảng vẫn có thể cho `True` lọt qua trong Python?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**`bool` là lớp con của `int`.** Nếu hợp đồng chỉ nhận số nguyên thuần, dùng `type(value) is int` rồi kiểm tra khoảng.

</details>

**Bài tự làm** · Viết test cho dữ liệu ngoài phạm vi và giới hạn vòng lặp.

[Đối chiếu bài A3 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a3)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A3 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A3`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A3`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Khi hai yêu cầu trả lời theo thứ tự đảo ngược](../deep/protocols.md)

**Thực hành mở rộng** · [Chạy công cụ MCP qua stdio](../live/harness.md) rồi đặt ngân sách về 0 trước khi gọi. Dùng test để xác nhận không có lần gọi nào bị tính sau khi đã thực hiện.

[Chuyên đề Agent và harness](README.md)

</details>

---

A4 áp dụng vòng lặp có giới hạn vào việc tìm thêm bằng chứng cho câu trả lời.

**[Bài tiếp theo · A4 · Agentic RAG →](04-retrieval.md)**

[← A2](02-context.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **23/40**
