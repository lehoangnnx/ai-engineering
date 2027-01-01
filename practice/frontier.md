[Thực hành](README.md) · [Tổng quan agent](../agents/README.md) · [Đánh giá hệ thống](../lessons/09-evaluation.md)

# Hai thí nghiệm về ngữ cảnh của agent

Một yêu cầu cần ba công cụ. Tìm được hai trong ba có thể vẫn vô ích. Một giao diện chỉ thay đổi hai chữ. Nếu cập nhật trên nhầm tab, agent có thể báo chính xác trạng thái của một đơn hàng khác.

Mục tiêu là **đo thông tin bị mất khi giảm lượng dữ liệu đưa vào ngữ cảnh**. Mỗi thí nghiệm kéo dài khoảng 90 phút. Các đoạn mã chạy độc lập bằng Python 3.9+ với thư viện chuẩn. Sao chép từng khối vào một tệp riêng và chạy bằng `python3 ten_tep.py`. Dữ liệu, phép xếp hạng và trình mô phỏng đều do giáo trình tạo. Không gọi API, chạy trình duyệt thật hay tái lập số liệu của bài báo.

## Đọc nguồn theo mức bằng chứng

Đối chiếu ngày **01/01/2027**. Các mốc bài báo dưới đây là ngày đăng bản thảo trên arXiv. Với tài liệu thay đổi theo thời gian, kiểm tra lại phiên bản trước khi dùng trong dự án.

| Nguồn | Trạng thái | Điều đáng kiểm tra trong code |
| --- | --- | --- |
| [OpenAI · Tool search](https://developers.openai.com/api/docs/guides/tools-tool-search) và [ví dụ SDK Python](https://github.com/openai/openai-agents-python/blob/main/examples/tools/tool_search.py) | Tài liệu API chính thức và ví dụ trên nhánh `main` có thể thay đổi | Xem `defer_loading` ở từng hàm và cách gom theo namespace. Với một hàm trì hoãn riêng lẻ, tên và mô tả vẫn hiện từ đầu. |
| [Anthropic · Ghi chú phát hành](https://platform.claude.com/docs/en/release-notes/overview) và [Programmatic tool calling](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling) | Ngày 17/02/2026, hãng thông báo tool search và programmatic tool calling không còn cần beta header. Kiểm tra model và nền tảng hỗ trợ trước khi tích hợp. | Kết quả trung gian có thể ở trong môi trường chạy code. Phần code trả ra vẫn có thể lớn hoặc sai. |
| [Plan or Retrieve First?](https://arxiv.org/abs/2610.19068) · 13/10/2026 | Nghiên cứu trên ToolBench, có [bản EMNLP Industry 2026](https://aclanthology.org/2026.emnlp-industry.19/) | Nhóm tác giả thấy lợi thế đổi chiều giữa truy vấn cần một API và nhiều API. Hãy tách hai nhóm khi đo. |
| [Completeness and Cost of Retrieval Structures](https://arxiv.org/abs/2610.41905) · 30/10/2026 | Bản thảo nghiên cứu trên AppWorld và MCP-Bench, kèm phân tích ToolRet | Đo đủ bộ công cụ cần thiết, cả chi phí lựa chọn và phụ thuộc giữa công cụ. |
| [A11yDetectBench](https://arxiv.org/abs/2611.35506) · 26/11/2026 | Bản thảo về kiểm tra khả năng tiếp cận, 686 định nghĩa tác vụ trên bốn ứng dụng WebArena | Cố định trạng thái trang, đối tượng, phạm vi kiểm tra và ca không có lỗi. Chưa có cơ sở suy rộng sang mọi website. |
| [Playwright CLI v0.1.26](https://github.com/microsoft/playwright-cli/releases/tag/v0.1.26) và [PR #44623](https://github.com/microsoft/playwright/pull/44623) · 10/12/2026 | Bản phát hành và thay đổi đã hợp nhất | Sau thao tác, phản hồi có thể ghi phiên bản snapshot và hiển thị phần thay đổi nhỏ. Đọc phần mô tả PR để biết khi nào phải mở snapshot đầy đủ. |
| [OpenAI Agents SDK Python v0.30.0](https://github.com/openai/openai-agents-python/releases/tag/v0.30.0) và [PR #6984](https://github.com/openai/openai-agents-python/pull/6984) · 24/12/2026 | Bản phát hành, sửa lỗi nén lịch sử phiên | Kiểm tra phần đuôi thực sự còn trong kho sau khi ghi. Hoãn nén nếu chưa xác nhận được dữ liệu mới. |

Một tính năng đã phát hành là bằng chứng về giao diện được cung cấp. Thử nghiệm trong bản thảo là bằng chứng trên bộ dữ liệu và cấu hình của tác giả. Hai bài thực hành dưới đây dùng các ý tưởng đó để kiểm tra giả thuyết trên dữ liệu riêng.

---

## Thí nghiệm 1 · Chọn đủ công cụ với ít ngữ cảnh

**Bài toán.** Trợ lý cửa hàng cần trả lời “tình trạng giao hàng và giá”. Nếu hai kết quả đầu đều thuộc nhóm giao hàng, agent không thể tra giá. Đổi thành tìm riêng từng phần có giúp ích? Liệu tách câu có làm mất tên của một công cụ ghép?

### Phân biệt ba quyết định trước khi đo · 10 phút

1. **Nạp định nghĩa lúc nào?** Nạp tất cả, hoặc trì hoãn schema đến lúc phát hiện công cụ phù hợp. Theo tài liệu OpenAI, hosted search tìm trong danh sách đã khai báo. Với client-executed search, ứng dụng nhận đề nghị tìm kiếm và trả danh sách phù hợp. Nếu danh sách phụ thuộc vào quyền từng người, lọc trước khi cung cấp kết quả và kiểm tra lại khi thực thi.
2. **Tìm bằng truy vấn nào?** Dùng nguyên câu hay tách thành các nhu cầu nhỏ hơn. Tìm theo từng nhu cầu có thể tăng số lượt tra. Trong bài của Zhang và cộng sự ngày 13/10, mô hình đề xuất chữ ký hàm giả định để tìm kiếm. Ví dụ bên dưới chỉ dùng một quy tắc tách từ để dễ nhìn lỗi.
3. **Giữ lại kết quả gì?** Khi đã chọn đúng công cụ, có thể tính tổng hoặc lọc dữ liệu ở phía chương trình. [Hướng dẫn quản lý ngữ cảnh của Anthropic](https://platform.claude.com/docs/en/agents-and-tools/tool-use/manage-tool-context) phân biệt trì hoãn định nghĩa, gọi công cụ bằng code, cache prompt và lược bỏ kết quả cũ. Cache giúp giảm phần chi phí có thể dùng lại nhưng không tự làm giảm số token hiện diện trong ngữ cảnh.

### Chạy bộ chọn · 25 phút

Kho có 56 định nghĩa giả lập. Công cụ `warranty` phụ trách chung “bảo hành và đổi trả”. Hai công cụ `care` và `change` chỉ phụ trách phần hẹp hơn. Mỗi câu có một **tập ID bắt buộc**. Thứ tự các ID trong tập không quan trọng.

- `all` đưa cả kho vào mỗi lần. Đây là trần về độ phủ, chưa đo khả năng mô hình chọn đúng.
- `direct` đếm số từ trùng với từng mô tả, xếp theo điểm giảm dần rồi tên tăng dần.
- `split` tách tại “ và ”, xếp hạng từng phần rồi lần lượt lấy một kết quả mỗi danh sách, loại ID trùng và cắt tại cùng giới hạn k.

Đoán trước kết quả câu 3 và câu 7. Chạy đoạn sau rồi đối chiếu.

```python
import json

catalog = {
    "care": "bảo hành điện tử",
    "change": "đổi trả hàng",
    "fee": "phí giao hàng",
    "eta": "thời gian giao hàng",
    "status": "tình trạng giao hàng",
    "price": "giá bán theo mã hàng",
    "stock": "tồn kho theo mã hàng",
    "store": "tồn kho cửa hàng",
    "invoice": "tra hóa đơn",
    "warranty": "bảo hành và đổi trả",
}
catalog.update({f"report_{i:02}": f"báo cáo tháng {i}" for i in range(46)})
tasks = [
    ("tình trạng giao hàng", {"status"}),
    ("tồn kho cửa hàng", {"store"}),
    ("tình trạng giao hàng và giá", {"status", "price"}),
    ("tình trạng giao hàng và tồn kho", {"status", "stock"}),
    ("phí giao hàng và hóa đơn", {"fee", "invoice"}),
    ("phí giao hàng và tồn kho và giá bán", {"fee", "stock", "price"}),
    ("bảo hành và đổi trả", {"warranty"}),
]

def rank(text):
    words = set(text.casefold().split())
    def score(name):
        return len(words & set(catalog[name].split()))
    return sorted(catalog, key=lambda name: (-score(name), name))

def load(text, mode, k):
    if mode == "all":
        return list(catalog), 0
    if mode == "direct":
        return rank(text)[:k], 1
    parts = text.split(" và ")
    orders = [rank(part) for part in parts]
    pool = [name for row in zip(*orders) for name in row]
    return list(dict.fromkeys(pool))[:k], len(parts)

def payload(names):
    specs = [{"name": n, "description": catalog[n],
              "parameters": {"type": "object", "properties": {"id": {"type": "string"}}}}
             for n in names]
    return len(json.dumps(specs, ensure_ascii=False, separators=(",", ":")).encode())

for k in (2, 3):
    for mode in ("all", "direct", "split"):
        hits = full = searches = size = 0
        missed = []
        for i, (question, gold) in enumerate(tasks, 1):
            names, count = load(question, mode, k)
            hits += bool(gold.intersection(names))
            full += gold.issubset(names)
            searches += count
            size += payload(names)
            if not gold.issubset(names):
                missed.append(i)
        print(k, mode, hits, full, searches, size, missed)
```

`hits` đếm câu có ít nhất một ID cần thiết. `full` đếm câu có **tất cả** ID cần thiết. Chia cho bảy để ra tỷ lệ. `searches` đếm lượt xếp hạng danh mục, không đếm số lần thực thi công cụ. `size` chỉ cộng số byte UTF-8 của các schema đầy đủ được nạp cho bảy câu độc lập. Không tính thông điệp điều khiển, mô tả đã hiện sẵn, cache, chi phí tạo truy vấn hay kết quả trả về.

<details>
<summary>Kết quả và cách tìm nguyên nhân</summary>

| k | Cách | Có ít nhất một | Đủ bộ | Lượt xếp hạng | Byte schema | Câu thiếu |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| Toàn bộ | all | 7/7 | 7/7 | 0 | 49.231 | Không |
| 2 | direct | 7/7 | 4/7 | 7 | 1.757 | 3, 5, 6 |
| 2 | split | 6/7 | 5/7 | 13 | 1.745 | 6, 7 |
| 3 | direct | 7/7 | 6/7 | 7 | 2.603 | 3 |
| 3 | split | 7/7 | 7/7 | 13 | 2.613 | Không |

Ở câu 3, `direct` chọn `status` và `eta` vì cùng có từ “giao hàng”. `split` giữ `status` và `price`. Ở câu 7, truy vấn nguyên câu đặt `warranty` lên đầu. Khi tách, hai công cụ hẹp hòa điểm với công cụ ghép ở từng nửa rồi thắng theo tên. Trang đầu của `split` bỏ mất công cụ đúng.

Câu 6 cần ba công cụ. Với k bằng 2, không bộ xếp hạng nào có thể đưa đủ ba ID vào cùng danh sách. Nếu hệ thống cho tìm lại sau một bước, hãy đo độ phủ tích lũy cùng số lượt đã dùng.

</details>

### Giữ cố định ngân sách · 20 phút

Chia kết quả thành câu cần một công cụ và câu cần nhiều công cụ. So `direct` với `split` khi k bằng 2. Sau đó chỉ tăng `direct` lên k bằng 3. Dưới trần 8 lượt xếp hạng và 3.000 byte schema cho cả bộ, chọn cấu hình nào trong bảng?

<details>
<summary>Đáp án và bẫy khi chọn</summary>

Ba câu đơn là 1, 2 và 7. Với k bằng 2, `direct` đủ 3/3 câu đơn và 1/4 câu nhiều công cụ. `split` đủ 2/3 câu đơn và 3/4 câu nhiều công cụ. Với trần đề bài, `direct` ở k bằng 3 đủ 6/7 và đáp ứng cả hai giới hạn. `split` tốn 13 lượt, còn `all` vượt trần dung lượng.

Đây là giới hạn của bài tập. Trong dịch vụ thật, thêm chi phí sinh kế hoạch, độ trễ tìm kiếm, số token thực tế và tỷ lệ hoàn tất công việc. Có thể có nhiều bộ công cụ thay thế hợp lệ. Khi đó, chấp nhận nếu ít nhất một bộ hợp lệ được bao phủ.

</details>

### Giữ kết quả trung gian bên ngoài prompt · 20 phút

Giả sử cần đếm số lô giao chậm và trả danh sách ID để nhân viên kiểm tra. Chạy đoạn độc lập sau. Hai phương án cùng gọi hàm đọc 100 lần. Điểm khác biệt duy nhất là dữ liệu nào đi tiếp đến mô hình.

```python
import json

def wire(data):
    return len(json.dumps(data, separators=(",", ":")).encode())

def shipment(i):
    return {"id": i, "late": i % 10 == 0, "items": 1 + i % 3}

records = [shipment(i) for i in range(1, 101)]
late_ids = [row["id"] for row in records if row["late"]]
summary = {"count": len(late_ids), "ids": late_ids}
print(len(records), summary, wire(records), wire(summary))
assert summary["count"] == 10 and late_ids[-1] == 100
```

<details>
<summary>Đáp án và giới hạn của phép đo</summary>

Có 10 lô chậm, ID từ 10 đến 100 cách nhau 10. Toàn bộ danh sách chiếm 3.283 byte, kết quả gọn còn 51 byte. Đây là số byte JSON trong Python. Không suy ra tỷ lệ giảm hóa đơn API từ hai số đó.

Nếu một lần đọc thất bại, phải báo số lô đã kiểm, lô thiếu và trạng thái chưa hoàn tất. Nếu người dùng hỏi nguyên nhân chậm, kết quả chỉ có ID và tổng là thiếu thông tin. Làm bài tập thêm bằng cách bỏ lô 40, để ý kết quả vẫn là JSON hợp lệ.

</details>

### Khi nào nên dừng ở giải pháp đơn giản? · 15 phút

Với vài công cụ ổn định và đường đi luôn biết trước, thử hàm nghiệp vụ hoặc danh sách ngắn. Chỉ thêm tìm kiếm khi lỗi hoặc chi phí thực sự đến từ kích thước danh mục. Với phép cộng, lọc hay nhóm đã xác định rõ, viết hàm cố định và kiểm thử trực tiếp. Nếu cho model sinh code, cần môi trường cô lập, giới hạn tài nguyên và kiểm tra quyền ở từng thao tác.

**Sản phẩm nộp** gồm bảng kết quả, hai câu khiến thứ hạng đảo chiều và một đề xuất giới hạn k. Ghi rõ liệu bạn chỉ đo độ phủ đầu vào hay đã kiểm tra cả tham số, thứ tự gọi và kết quả cuối.

---

## Thí nghiệm 2 · Agent trình duyệt dùng snapshot cũ có đáng tin?

**Bài toán.** Trợ lý theo dõi trạng thái lưu của hai đơn ở hai tab. Để giảm dữ liệu, ứng dụng chỉ gửi phần thay đổi sau mỗi hành động. Một bản cập nhật bị bỏ lỡ. Sau đó người dùng chuyển tab và hai tab tình cờ có cùng số phiên bản.

### Đọc thay đổi thật · 10 phút

[PR Playwright #44623](https://github.com/microsoft/playwright/pull/44623) mô tả việc theo dõi snapshot cho từng tab, đặt tên phiên bản và trả phần khác biệt nhỏ sau hành động. Thay đổi lớn có thể chỉ cho phiên bản mới và đường dẫn đến snapshot đầy đủ. Theo mô tả PR, định dạng `--json` và `--raw` giữ nguyên. Vì vậy không nên xây parser máy dựa vào giả định mọi kênh phản hồi đều chứa cùng một loại diff.

Ví dụ dưới dùng bản vá từ điển do giáo trình tự định nghĩa. Các số phiên bản, lỗi mất cập nhật và định dạng JSON này thuộc trình mô phỏng. Không có kết luận rằng Playwright gặp các lỗi giả lập đó.

### Chạy bốn cách xử lý · 25 phút

Bắt đầu từ A1. Nhận thay đổi từ A1 sang A2. Bỏ lỡ bản A3 rồi nhận thay đổi từ A3 sang A4. Cuối cùng nhận thay đổi của tab B từ B4 sang B5. Chỉ số lượng thay đổi trong các bản vá nhận được. Việc lưu thành công đã xảy ra ở bản A3 bị bỏ lỡ.

- `full` luôn đọc toàn cảnh mới.
- `blind` luôn ghép thay đổi vào bản đang nhớ.
- `revision` so số phiên bản trước khi ghép, đọc lại toàn cảnh khi lệch.
- `checked` đối chiếu cả tab và phiên bản gốc.

```python
import json

# oracle là giao diện giả lập. Đọc toàn cảnh có tính chi phí.
base = {f"row{i}": "đã lưu" for i in range(40)}
pages = {
    ("A", 1): dict(base, order="A7", status="draft", count=1),
    ("A", 2): dict(base, order="A7", status="draft", count=2),
    ("A", 3): dict(base, order="A7", status="saved", count=2),
    ("A", 4): dict(base, order="A7", status="saved", count=3),
    ("B", 4): dict(base, order="B8", status="draft", count=1),
    ("B", 5): dict(base, order="B8", status="draft", count=2),
}
# agent nhận A1, A2, A4, B5. Bỏ lỡ A3 và lần chuyển sang B4.
frames = [
    (("A", 1), ("A", 2), {"count": 2}),
    (("A", 3), ("A", 4), {"count": 3}),
    (("B", 4), ("B", 5), {"count": 2}),
]

def size(data):
    return len(json.dumps(data, ensure_ascii=False, sort_keys=True).encode())

def verdict(page):
    return page["order"], page["status"], page["count"]

for mode in ("full", "blind", "revision", "checked"):
    current = ("A", 1)
    cache = pages[current].copy()
    reads, total, failures = 1, size(cache), []
    for old, new, patch in frames:
        matches = current == old if mode == "checked" else current[1] == old[1]
        if mode == "full" or (mode != "blind" and not matches):
            cache = pages[new].copy()
            reads += 1
            total += size(cache)
        else:
            cache.update(patch)
            total += size(patch)
        current = new
        if verdict(cache) != verdict(pages[new]):  # chỉ bộ chấm xem trạng thái thật
            failures.append(new)
    print(mode, reads, total, failures)
```

Mỗi lần có thông báo, bộ chấm kiểm tra đồng thời mã đơn, trạng thái và số lượng. Tổng byte gồm phần thân snapshot hoặc patch được đọc, kể cả lần khởi tạo. Phần tiêu đề chỉ phiên bản được coi như đã có ở mọi chế độ và không tính. Phép đo này chưa bao gồm băng thông mạng hoặc chi phí truy cập DOM thực tế.

<details>
<summary>Kết quả và lời giải</summary>

| Cách | Lần đọc toàn cảnh | Byte nội dung | Trạng thái sai |
| --- | ---: | ---: | --- |
| full | 4 | 3.664 | Không |
| blind | 1 | 952 | A4, B5 |
| revision | 2 | 1.856 | B5 |
| checked | 3 | 2.760 | Không |

`blind` vẫn nghĩ A7 đang là bản nháp vì mất thông báo lưu ở A3. `revision` sửa được lỗi này bằng cách đọc lại A4, sau đó áp nhầm thay đổi B4 → B5 trên dữ liệu A4 vì cùng số 4. `checked` từ chối ghép khác tab và đọc toàn cảnh B5. Trong chuỗi cụ thể này, cách kiểm tra đủ điều kiện tiết kiệm được một lần đọc toàn cảnh.

</details>

### Kiểm tra điều gì khi giao diện nói “đã lưu”? · 20 phút

Tạo biến thể trong bộ nhớ. Thay `("B", 4)` bằng `("A", 4)` **chỉ ở trường phiên bản gốc của frame cuối**. Giữ đích đến là B5. Lúc này ngay cả `checked` cũng tin nhầm một bản vá có nguồn và đích khác tab. Viết thêm điều kiện rồi chạy lại.

<details>
<summary>Cách sửa và trường hợp còn thiếu</summary>

Trước khi ghép bản vá, kiểm tra `current == old and old[0] == new[0]`. Nếu vi phạm, đọc lại toàn cảnh của đúng tab đích từ nguồn đáng tin. Kết quả sau khi sửa là ba lần đọc toàn cảnh và không còn lỗi ở ba mốc.

Nếu một tab được tái sử dụng sau điều hướng, chỉ kiểm tra tab và số phiên bản có thể vẫn chưa đủ. Trong thiết kế riêng, thêm ID phiên hoặc tài liệu hiện tại nếu hệ thống cung cấp. Nếu không thể chứng minh bản nền hợp lệ, bỏ cache và xác nhận lại đối tượng.

</details>

Khi báo thành công cho người dùng, cần quan sát đúng đối tượng sau hành động. Với thao tác có hậu quả, kiểm tra trạng thái đã lưu từ nguồn nghiệp vụ đáng tin nếu có. Một dòng chữ trên giao diện chỉ cho biết điều đang được hiển thị.

### Từ trạng thái trang đến bộ nhớ phiên dài · 20 phút

[PR #6984 của OpenAI Agents SDK](https://github.com/openai/openai-agents-python/pull/6984) xử lý việc kho phiên có thể loại mục cũ sau khi ghi. Nếu chưa xác nhận được phần vừa ghi, bản sửa hoãn yêu cầu nén lịch sử. Hai hiện tượng dễ nhầm là **bị giới hạn số mục được đọc** và **dữ liệu thật sự bị loại khỏi kho**.

Giả sử trước khi ghi có `[m1, m2, m3]`, sau đó thêm `m4`. Dự đoán quyết định cho ba trường hợp.

| Quan sát | Câu hỏi |
| --- | --- |
| Kho xác nhận chỉ giữ `[m2, m3, m4]` | Có được đưa m1 từ cache cũ vào bản tóm tắt? |
| Đọc hai mục gần nhất thấy `[m3, m4]` | Có bằng chứng m1 và m2 đã bị xóa chưa? |
| Sau ghi vẫn đọc được `[m1, m2, m3]` | Có nên thay lịch sử bằng bản tóm tắt ngay? |

<details>
<summary>Lời giải</summary>

1. Không đưa m1 đã bị loại trở lại. Chỉ dùng phần còn được phép giữ.
2. Chưa đủ bằng chứng. Truy vấn giới hạn hai mục không nói kho còn bao nhiêu mục. Cần phân biệt phạm vi truy vấn với chính sách lưu trữ.
3. Hoãn nén và xác nhận lại phần đuôi bằng một lần đọc mới có giới hạn. Nếu không thể xác nhận, giữ nguyên dữ liệu đã có, đánh dấu cần đối soát và tránh thay thế bằng bản tóm tắt thiếu m4.

Cả hai bài toán đều cần xác định bản nền trước khi tổng hợp. Quy tắc kiểm tra cụ thể thuộc về từng hệ thống. Phiên bản snapshot của tab không thể thay thế định danh lịch sử phiên.

</details>

### Khi nào không nên dùng cập nhật từng phần? · 15 phút

Nếu snapshot nhỏ, giao diện thay đổi toàn bộ qua mỗi lần điều hướng hoặc không có định danh để đối chiếu, đọc lại toàn cảnh có thể đơn giản hơn. Nếu kiểm tra phụ thuộc vào vị trí, độ tương phản hoặc đường đi của bàn phím, cần quan sát qua kênh phù hợp và kiểm tra hành vi thực tế. Một cây văn bản rút gọn có thể thiếu bằng chứng.

**Sản phẩm nộp** gồm bảng bốn chiến lược, một ca lỗi tự tạo, điều kiện buộc đọc lại và phép đo xác nhận đúng đối tượng cuối. Nếu mở rộng sang trình duyệt, dùng ứng dụng thử nghiệm có thể đặt lại trạng thái, ghi phiên bản công cụ và kiểm tra cả ca có lỗi lẫn ca đã sửa. Ghi rõ phần nào là mô phỏng và phần nào đã chạy trên trình duyệt.
