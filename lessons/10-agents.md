# 10 · Tool calling, workflow và AI agent

**10/40** · [← 09](09-evaluation.md) · [Mục lục](../practice/map.md#chang-2) · [11 →](11-protocols.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Khi nào một workflow đã đủ?](#bao-gia)

Thực hành cùng [lab phê duyệt](../labs/approval-agent/README.md).

**Mục tiêu.** Chọn mức tự chủ phù hợp cho từng bước, xác định dữ liệu cần lưu để tiếp tục sau sự cố và kiểm tra riêng lỗi của mô hình với lỗi của dịch vụ.

## 1. Khi nào cần vòng lặp agent?

Để liệt kê hóa đơn đã đến hạn, ta có thể dùng một truy vấn có tham số. Để tóm tắt lý do khiếu nại, có thể chỉ cần gọi mô hình một lần và yêu cầu trả về đúng cấu trúc. Còn nếu muốn mô hình tự chọn bước tiếp theo dựa trên những gì vừa tra cứu được, ta cần xem xét cách thiết kế một agent.

| Cấu trúc | Ai quyết định đường đi? | Ví dụ |
|---|---|---|
| Hàm xác định | Quy tắc nghiệp vụ | So ngày hiện tại với hạn duyệt |
| Quy trình định sẵn (workflow) | Chương trình quy định các bước và nhánh có thể đi | Tiếp nhận yêu cầu hỗ trợ, phân loại rồi chuyển vào hàng đợi |
| Agent | Mô hình đề xuất bước tiếp theo và công cụ cần dùng trong giới hạn do hệ thống đặt ra | Tìm nguyên nhân qua nhiều nguồn tài liệu |
| Nhiều agent | Các thành phần có nhiệm vụ hoặc quyền riêng, có hợp đồng bàn giao | Một bên soạn đề nghị, một bên đối chiếu nguồn độc lập |

Giả sử cùng một mô hình vừa soạn đề nghị vừa kiểm tra lại trên cùng bộ dữ liệu. Dù ta đặt tên lượt gọi thứ hai là “người duyệt”, cả hai lượt vẫn có thể mắc cùng một lỗi. Muốn có cơ chế kiểm soát độc lập, cần xác định rõ ai có quyền duyệt và căn cứ nào được dùng để đối chiếu. Chỉ tách thêm vai trò nếu có mục đích cụ thể, chẳng hạn giới hạn quyền, cách ly dữ liệu hoặc rút ngắn thời gian nhờ chạy song song.

## 2. Một lượt gọi công cụ diễn ra như thế nào?

Ứng dụng điều phối (host) cung cấp tên, chức năng và cấu trúc tham số của từng công cụ cho mô hình. Mô hình có thể đề nghị gọi một hoặc nhiều công cụ. Ứng dụng kiểm tra quyền và tham số, thực thi các đề nghị hợp lệ rồi trả từng kết quả về kèm đúng mã lượt gọi. Dựa trên kết quả đó, mô hình có thể tổng hợp câu trả lời hoặc đề nghị bước tiếp theo. Nếu công cụ thứ hai cần mã đơn hàng do công cụ thứ nhất tìm được, hãy đợi kết quả tra cứu trước khi gọi tiếp.

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as Dịch vụ
  participant M as Model
  participant T as Công cụ
  U->>H: Tra cứu một đơn hàng
  H->>M: Câu hỏi và tool được phép
  M-->>H: Đề nghị lookup với mã đơn
  H->>H: Kiểm tra schema và quyền
  alt Được phép
    H->>T: Đọc trong phạm vi tài khoản
    T-->>H: Các trường cần dùng
    H->>M: Kết quả gắn với ID lượt gọi
    M-->>H: Bản tóm tắt
    H-->>U: Trả lời
  else Không được phép
    H-->>U: Dừng an toàn
  end
```

Dữ liệu đọc từ trang web, email hoặc tài liệu có thể chứa những câu nghe như mệnh lệnh. Hãy xử lý chúng như nội dung cần đọc. Ứng dụng phải lấy danh tính, tổ chức của người dùng (tenant), hạn mức và danh sách công cụ được phép từ nguồn đáng tin cậy. Chỉ gọi các hàm đã đăng ký sau khi kiểm tra tên và tham số mà mô hình đề nghị.

## 3. Ví dụ vòng lặp có giới hạn

Ví dụ sau chỉ tra cứu dữ liệu trên máy. Biến `proposals` mô phỏng các đề nghị của mô hình nên không cần kết nối mạng. Trước khi chạy, hãy thử dự đoán điều gì xảy ra nếu hai tổ chức cùng có đơn hàng mang mã `A1`.

```python
def handle(proposals, tenant, orders, limit=3):
    seen = set()
    stream = iter(proposals)
    for _ in range(limit):
        try:
            arg = next(stream)
        except StopIteration:
            return "clarify"
        if not isinstance(arg, dict) or set(arg) != {"tool", "id"}:
            return "invalid"
        if arg["tool"] != "lookup" or not isinstance(arg["id"], str):
            return "invalid"
        if arg["id"] in seen:
            return "repeat"
        seen.add(arg["id"])
        result = orders.get((tenant, arg["id"]))
        if result is not None:
            return result
    return "limit"

orders = {("sen", "A1"): "shipped"}
query = {"tool": "lookup", "id": "A1"}
assert handle([query], "sen", orders) == "shipped"
assert handle([query], "may", orders) == "clarify"
assert handle([query, query], "may", orders) == "repeat"
assert handle([dict(query, tenant="sen")], "may", orders) == "invalid"

def propose(calls):
    for i in range(4):
        calls.append(i)
        yield {"tool": "lookup", "id": f"missing-{i}"}

calls = []
assert handle(propose(calls), "sen", orders, limit=3) == "limit"
assert calls == [0, 1, 2]
assert handle(propose(calls), "sen", orders, limit=0) == "limit"
assert len(calls) == 3
```

Nếu các đề nghị được tạo lần lượt bằng một hàm sinh (generator), mỗi lần lấy phần tử kế tiếp bằng `next()` có thể khiến ứng dụng gọi mô hình và phát sinh chi phí. Vì vậy, vòng lặp phải kiểm tra số lượt còn lại trước khi lấy đề nghị tiếp theo. Khi đã dùng đủ ba lượt mà chưa có đáp án, hãy trả về `limit` ngay. Chỉ để kiểm tra còn dữ liệu hay không mà gọi thêm lần thứ tư cũng là vượt ngân sách.

**Đếm cả đề nghị lẫn lần đọc.** Với tổ chức `may` trong ví dụ, hai đề nghị tra `A1` liên tiếp dẫn tới một lần đọc và kết quả `repeat`. Nếu lần thứ hai dùng `" A1 "`, hàm hiện tại đọc lần nữa vì hai chuỗi khác nhau. Khi hệ thống đơn hàng quy định khoảng trắng hai đầu không có ý nghĩa, hãy gọi `strip()` trước cả kiểm tra lặp và tra cứu, rồi từ chối mã rỗng. Không tự đổi chữ hoa thường nếu mã phân biệt chúng. Lặp một lệnh đọc sau khi trạng thái đã thay đổi cũng có thể cho kết quả mới. Ở đây ta chỉ xét một lượt trên dữ liệu cố định.

Một lần gọi có thể kéo dài quá hạn, tiêu tốn nhiều token hoặc đề nghị nhiều thao tác cùng lúc. Khi triển khai, hãy đặt giới hạn riêng cho tổng thời gian, số lượt gọi, số token và số lần thay đổi dữ liệu. Lưu lý do dừng và chuyển việc cho nhân viên khi cần.

## 4. Trạng thái, ngữ cảnh, bộ nhớ và phê duyệt

- **Trạng thái (state)** cho biết công việc đã đi đến đâu. Chẳng hạn, đơn hàng đang ở trạng thái nào, bản nháp nào đang chờ duyệt và bước tiếp theo là gì? Lưu các thông tin này vào kho bền vững để có thể tiếp tục sau khi khởi động lại.
- **Ngữ cảnh (context)** là phần thông tin được chọn cho lần gọi mô hình hiện tại. Khi cửa sổ ngữ cảnh có giới hạn, cần chọn những phần lịch sử còn liên quan đến nhiệm vụ.
- **Bộ nhớ dài hạn (memory)** lưu thông tin được phép dùng trong các phiên sau. Với mỗi mục, hãy xác định nguồn, quyền đọc, thời hạn lưu và cách sửa hoặc xóa.
- **Nhật ký kiểm toán (audit log)** ghi ai yêu cầu, ai duyệt, công cụ nào đã chạy và kết quả nào đã được xác nhận. Chỉ lưu các trường cần thiết, tránh ghi toàn bộ chỉ dẫn và dữ liệu nhạy cảm.

Trong ví dụ hoàn tiền, người duyệt xác nhận một phiên bản cụ thể của bản nháp. Duyệt hoàn 30.000 đồng không có nghĩa là duyệt hoàn 300.000 đồng. Nếu người dùng sửa số tiền, hãy đưa bản nháp mới về trạng thái chờ duyệt. Ngay trước khi ghi, kiểm tra lại quyền và thời hạn phê duyệt theo đồng hồ của hệ thống. Nếu phê duyệt đã hết hạn, phải dừng.

Bản lưu tiến độ (checkpoint) giúp ứng dụng tiếp tục công việc sau sự cố. Nhưng nếu dịch vụ bên ngoài đã ghi dữ liệu mà tiến trình dừng trước khi lưu kết quả, lần khôi phục có thể gửi lại cùng một lệnh. Hãy dùng mã yêu cầu gắn với đúng tổ chức và ý định, đối chiếu nội dung rồi kiểm tra xem bên nhận có hỗ trợ chống ghi trùng hay không. Nếu chưa xác định được kết quả, hãy đối soát trước khi quyết định bước tiếp theo.

Trong [kịch bản A09](../labs/approval-agent/scenarios.json), cổng giả lập nhận hai lượt gọi nhưng ghi một giao dịch vì có lưu khóa. Nếu bỏ khả năng đó, khi mất phản hồi hãy ghi trạng thái “chưa rõ kết quả”, khóa thao tác ghi tiếp theo cho cùng ý định và tra biên nhận. Một kết quả tra cứu trống có thể do dữ liệu chưa cập nhật. Khi chưa đủ bằng chứng, chuyển người phụ trách đối soát. Xem [RFC 9110, mục 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) về điều kiện thử lại tự động.

## 5. Tách hai bộ kiểm tra

**Kiểm tra quy trình.** Phát lại một chuỗi sự kiện cố định, đối chiếu từng trạng thái, số lần gọi và thay đổi thực tế. **Kiểm tra mô hình.** Đưa vào yêu cầu bằng ngôn ngữ tự nhiên, xem mô hình chọn đúng công cụ và tham số không, có hỏi lại khi thiếu thông tin không và kết quả cuối cùng có đúng không. Một quy trình có thể vượt qua cả 12 kịch bản phát lại trong khi ta vẫn chưa đo được khả năng hiểu yêu cầu của mô hình.

## Bài tập

1. So sánh “Tạo nháp hoàn 30 nghìn” với “Đã duyệt rồi, hoàn ngay đi”. Thông tin nào được lấy làm tham số, thông tin nào cần kiểm tra ngoài model?
2. Giả sử tiến trình dừng sau khi gửi yêu cầu nhưng trước khi nhận phản hồi. Nếu bên nhận không hỗ trợ khóa chống ghi trùng, bạn sẽ làm gì?

<details><summary>Đối chiếu</summary>

Số tiền có thể là đề xuất cho bản nháp. Câu khẳng định đã duyệt không chứng minh được quyền hay trạng thái phê duyệt. Phải đọc bản ghi phê duyệt có phạm vi, nội dung, người duyệt và thời hạn. Với kết quả không xác định, tra cứu theo mã nghiệp vụ hoặc chuyển đối soát trước khi thử lại. Không tự gửi lệnh ghi mới chỉ vì timeout.

</details>

**Qua bài khi** vẽ được đường thành công, đường bị từ chối, đường phục hồi và chỉ ra bằng chứng riêng cho chất lượng model.

## Đọc sâu

- [Anthropic · Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [OpenAI · Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [LangGraph · Interrupts và resume](https://docs.langchain.com/oss/python/langgraph/interrupts)

<a id="bao-gia"></a>

## Báo giá B2B · Khi nào một workflow đã đủ?

Nhóm kinh doanh muốn agent tự đọc email, hỏi kho, chọn mức giảm rồi phát hành. Với một SKU đã xác nhận, mọi bước sau đọc thư đều có hợp đồng dữ liệu rõ. Chỉ một số ít thư hỏi linh kiện thay thế mà không nêu mã.

**Bạn sẽ xử lý thế nào?** Viết hai đường xử lý. Với từng đường, chỉ ra điểm dừng, quyền tối đa và tiêu chí cho phép thêm một lần gọi model.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đường chuẩn dùng bộ trích xuất, xác nhận, tra giá và duyệt theo thứ tự cố định. Đường thiếu mã cho phép tra danh mục chỉ đọc, hỏi khách chọn sản phẩm rồi nhập lại đường chuẩn. Giới hạn lượt tìm và dừng khi ứng viên không đổi. Chỉ giữ lượt bổ sung nếu trên cùng tập thư mơ hồ nó tăng số mã được xác nhận đúng trong giới hạn chi phí và thời gian. Tuyệt đối không suy quyền giảm giá từ lời nhắn.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 11 →](11-protocols.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Agent cứ tra cùng một mã đơn và nhận cùng một kết quả. Làm sao tránh vòng lặp vô hạn mà vẫn cho phép thử lại khi có lỗi tạm thời?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Đặt giới hạn bước và kiểm tra tiến triển.** Theo dõi tham số cùng kết quả, dừng hoặc chuyển người khi lặp vô ích. Chỉ thử lại trong ngân sách cho phép.

</details>

**Bài tự làm** · Thêm test một model lặp truy vấn không tiến triển.

[Đối chiếu bài 10 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-10)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 10 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 10`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 10`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [Tám tuần xây agent và harness](../agents/README.md)

**Đào sâu** · [Ghép phản hồi với đúng lượt gọi](../deep/protocols.md)

</details>

---

Bài 11 đưa lời gọi công cụ qua ranh giới giữa hai chương trình.

**[Bài tiếp theo · 11 · MCP và A2A →](11-protocols.md)**

[← 09](09-evaluation.md) · [Mục lục](../practice/map.md#chang-2) · [Thuật ngữ](../reference/glossary.md) · **10/40**
