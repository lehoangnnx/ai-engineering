# M1 · Tại sao agent nhớ đúng một câu mà vẫn làm sai?

**29/40** · [← A8](../agents/08-evals.md) · [Mục lục](../practice/map.md#chang-5) · [M2 →](memory-lab.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Nhớ đúng địa chỉ, gửi sai người](#bao-gia)

**60 phút** · Thứ hai, Mai nói “Các báo cáo sau cứ viết tiếng Việt nhé”. Thứ ba, Mai đổi ý “Từ nay dùng tiếng Anh cho nhóm Sen. Riêng bản gửi hôm nay cứ để tiếng Việt”. Thứ tư, Mai không còn trong nhóm Sen. Trợ lý tìm lại chính xác cả hai câu. Nó có thể viết báo cáo cho Mai vào thứ tư không?

Bài này dùng một trợ lý báo cáo xuyên suốt. Bạn sẽ lần lượt chọn nơi lưu, định nghĩa phạm vi, xử lý cập nhật đến trễ và kiểm tra quyền khi truy xuất. Đọc xong, hãy tự thiết kế được một ca mà tìm kiếm tốt hơn vẫn khiến kết quả sai.

## 1. Tách điều đã nói khỏi điều đang có hiệu lực

| Câu hỏi ứng dụng phải trả lời | Dữ liệu nên đọc | Khi nào có thể sai? |
|---|---|---|
| Mai đã nói gì hôm qua? | Sự kiện hội thoại được phép giữ, kèm thời điểm và nguồn | Bản tóm tắt bỏ mất chữ “riêng” |
| Lần tạo báo cáo đang ở bước nào? | Điểm khôi phục của lần chạy, thường gọi là checkpoint | Bản ghi dừng trước lúc máy chủ thực sự tạo tệp |
| Báo cáo sau này nên dùng ngôn ngữ nào? | Tùy chọn còn hiệu lực của đúng người và đúng nhóm | Hai nhóm cùng có người tên Mai |
| Ai được nhận báo cáo này ngay bây giờ? | Dịch vụ phân quyền tại thời điểm đọc và giao | Dữ liệu cũ còn ghi Mai là thành viên |
| Mô hình cần thấy gì ở lượt này? | Tập thông tin vừa đủ sau khi đã lọc quyền và kiểm tra hiệu lực | Nhồi cả lịch sử khiến ngoại lệ một lần thành quy tắc chung |

**Ngữ cảnh** là những gì được cung cấp cho lần suy luận hiện tại. **Bộ nhớ** là một cách lưu và tìm lại thông tin qua thời gian. **Trạng thái nghiệp vụ** do dịch vụ tương ứng quản lý. Một bản tóm tắt có thể giúp người dùng tiếp tục công việc. Nó không thể tự xác nhận lệnh đã ghi hay thay thế lần kiểm tra quyền mới.

Trong [LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence), checkpointer gắn với luồng làm việc qua `thread_id`, còn store có thể chia sẻ dữ liệu giữa nhiều luồng. Hãy đối chiếu [mã nguồn](https://github.com/langchain-ai/langgraph) với câu hỏi thiết kế này. Nếu hai cuộc trò chuyện của Mai dùng hai mã luồng, sở thích ngôn ngữ nào nên theo Mai? Nếu cùng một tài khoản đăng nhập đổi nhóm thì sở thích nào không được đi theo?

## 2. Chọn độ chi tiết của một bản ghi

Yêu cầu “ghi nhớ tùy chọn của Mai” thiếu ba thông tin. Mai ở nhóm nào, áp dụng cho loại báo cáo nào, và ngoại lệ kết thúc khi nào? Với dữ liệu có ít giá trị rõ ràng như ngôn ngữ, có thể bắt đầu bằng khóa chính và truy vấn chính xác. Tìm theo độ tương đồng hữu ích hơn cho các ghi chú dài có nhiều cách diễn đạt.

Một bản ghi ngôn ngữ mặc định cho nhóm Sen có thể trông như sau. Các số thời gian là mốc giả lập, tính bằng phút từ đầu thí nghiệm.

```json
{
  "org": "sen",
  "user": "u17",
  "kind": "sales_report",
  "field": "language",
  "value": "en",
  "effective_from": 20,
  "expires_at": 80,
  "revision": 4,
  "source_event": "evt-9"
}
```

- Khóa tra cứu là bộ `(org, user, kind, field)`. Máy chủ lấy danh tính và phạm vi từ phiên hợp lệ. Không dùng tên hiển thị làm khóa.
- `effective_from` và `expires_at` quy định khoảng hiệu lực nửa kín. Mốc 20 được dùng, mốc 80 đã hết hạn. `revision` do nơi sở hữu dữ liệu cấp cho từng khóa.
- `source_event` giúp tìm lại nguồn khi được phép. Nếu không còn quyền xem nguồn, không được dùng tham chiếu để vòng qua kiểm soát truy cập.
- “Riêng bản hôm nay” thuộc đúng mã yêu cầu tạo báo cáo. Khi mã đó kết thúc, đừng ghi ngoại lệ vào giá trị mặc định. Nếu người dùng chỉ nói “dùng tiếng Anh nhé” và phạm vi chưa rõ, hãy hỏi trước khi lưu cho tương lai.

### Hai trục thời gian

Giả sử lúc 10 giờ hệ thống nhận thông báo thay đổi có hiệu lực từ 9 giờ. Câu hỏi “quy tắc nào có hiệu lực lúc 9 giờ 30?” và “lúc 9 giờ 30 hệ thống đã biết quy tắc nào?” có thể cho hai câu trả lời khác nhau. Khi cần giải trình, lưu thời gian hiệu lực và thời gian hệ thống tiếp nhận riêng. Phiên bản tăng dần giúp nhận biết bản ghi đến trễ, nhưng không tự trả lời được cả hai câu hỏi lịch sử. Phần thực hành chỉ giải trạng thái hiện tại.

## 3. Từ một phát ngôn đến ngữ cảnh của phiên sau

```mermaid
flowchart TD
    Event["Lời người dùng"] --> Decide{"Phạm vi đã rõ?"}
    Decide -->|Chưa| Ask["Hỏi lại trước khi lưu"]
    Decide -->|Chỉ lần này| Task["Ngoại lệ theo mã việc"]
    Decide -->|Lâu dài| Merge["Kiểm tra phiên bản và nguồn"]
    Merge --> Store["Kho tùy chọn"]
    New["Yêu cầu mới"] --> Check{"Còn quyền?"}
    Check -->|Không| Stop["Dừng trước khi đọc"]
    Check -->|Có| Select["Đọc đúng phạm vi"]
    Task --> Select
    Store --> Select
    Select --> Context["Kiểm tra hiệu lực và dựng ngữ cảnh"]
```

Một cách triển khai là cập nhật trực tiếp khi người dùng bấm lưu. Cách khác là cho tiến trình nền đề xuất dữ kiện từ hội thoại rồi hợp nhất với kho sẵn có. Cách thứ hai giảm công việc trên đường phản hồi, nhưng sinh ra một khoảng thời gian khi giao diện đã nhận lời sửa mà chỉ mục tìm kiếm vẫn còn dữ liệu cũ.

**Bài học từ hệ thống thật**

- [OpenAI mô tả cơ chế tổng hợp ký ức](https://openai.com/index/chatgpt-memory-dreaming/) qua nhiều cuộc trò chuyện và nêu bài toán giữ thông tin mới, đúng và liên quan. Đọc phần đánh giá rồi tự đặt thêm một câu kiểm tra về ngoại lệ ngắn hạn. Cấu trúc bản ghi của bài này do giáo trình tự thiết kế.
- [Amazon Bedrock AgentCore Memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html) mô tả tách thông tin từ sự kiện và hợp nhất vào bộ nhớ dài hạn. [Tài liệu về namespace](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-organization.html) nhắc đến lỗi khi hai tên dùng chung tiền tố. Nếu dùng đường dẫn, `/actors/mai/` và `/actors/mai-an/` cần tách biệt. Giới hạn truy vấn theo tiền tố vẫn cần đi cùng kiểm tra quyền.
- [Tùy chọn STRICTLY_CONSISTENT của AWS](https://aws.amazon.com/about-aws/whats-new/2026/05/agentcore-memory-scmetadata/) giữ nguyên giá trị của khóa metadata được chỉ định và tách nhóm hợp nhất. Không được suy ra từ tên tính năng rằng mọi chỉ mục đều phản ánh lập tức tất cả thay đổi của người dùng.

### Khi tìm thấy một bản ghi, cần làm gì tiếp?

Giả sử công cụ tìm kiếm trả về ID của ghi chú và phiên bản nó đã lập chỉ mục. Chỉ lấy nội dung từ kho đã kiểm tra quyền. Nếu ID đã bị xóa hoặc phiên bản không còn khớp, loại kết quả cũ hoặc tra lại dữ liệu hiện hành theo quy tắc sản phẩm. Để hiểu rủi ro, tự chạy đoạn sau.

```python
hits = [("pref-1", 3, 0.99), ("pref-2", 1, 0.82), ("gone", 5, 0.80)]
# Kho hiện hành chỉ trả về dữ liệu thuộc phạm vi người đọc.
current = {"pref-1": (4, "en"), "pref-2": (1, "compact")}
usable = [current[key][1] for key, rev, _ in hits
          if key in current and current[key][0] == rev]
assert usable == ["compact"]
print(usable)
```

Kết quả ở đầu danh sách có độ tương đồng 0,99 nhưng đã lỗi thời. `compact` là sở thích về bố cục, chưa trả lời câu hỏi ngôn ngữ. Nếu cần chính xác trường `language` và biết khóa của nó, hãy đọc trực tiếp theo khóa. Với dữ liệu ít cấu trúc hơn, xem [tìm kiếm kết hợp và xếp hạng lại](retrieval.md).

### Quyền có thể đổi ngay trong lúc tạo tệp

Lúc 8 giờ, Mai còn trong nhóm. Hệ thống tra tùy chọn và bắt đầu kết xuất báo cáo. Lúc 8 giờ 01, quản trị viên rút quyền. Lúc 8 giờ 02, tệp mới sẵn sàng. Nếu dịch vụ gửi chỉ nhìn dòng “được phép” đã lưu khi nhận việc, nó sẽ gửi tệp cho người vừa mất quyền.

Hãy chia lần chạy thành ba bước. Mỗi bước chỉ chứng minh được một điều.

| Bước | Bằng chứng cần có | Khi thiếu bằng chứng |
|---|---|---|
| Chuẩn bị dữ liệu | Quyền đọc từng nguồn và phiên bản còn hiệu lực | Loại nguồn đó rồi xét lại khả năng trả lời |
| Khôi phục sau khi bị gián đoạn | Mã việc trùng với yêu cầu đã xác minh | Tách thành việc khác, không mang theo ngoại lệ |
| Giao tệp | Dịch vụ giao kiểm tra người nhận được phép nhận đúng tệp tại lúc thực hiện | Giữ lại, không đưa liên kết tải vào thông báo |

Kiểm tra ở máy khách rồi xếp hàng gửi vẫn để hở khoảng thời gian từ kiểm tra đến lúc gửi. Nếu dịch vụ không bảo đảm được điều kiện khi giao, có thể để tệp trong kho riêng và kiểm tra quyền mỗi lần tải. Thiết kế ấy cũng cần quy định cách thu hồi liên kết và dọn tệp chờ.

**Thử ngay.** Trong [mô phỏng giao báo cáo](reports/README.md), chạy `python3 deep/reports/demo.py`. Tìm lần đầu T3 biến mất khỏi danh sách lỗi. Đối chiếu T2 và T5. Bước kiểm tra quyền có giải quyết được mất phản hồi và cập nhật ngôn ngữ đến trễ không?

## 4. Đánh giá riêng từng bước

[LongMemEval](https://arxiv.org/abs/2410.10813) phân biệt trích xuất, suy luận qua nhiều phiên, thời gian, cập nhật kiến thức và biết khi nào cần từ chối. [LongMemEval-V2](https://arxiv.org/abs/2605.12493) mở rộng sang kinh nghiệm agent thu được khi thao tác trên môi trường web. [Mã và dữ liệu tham khảo](https://github.com/xiaowu0162/LongMemEval-V2) cho thấy cách tách việc tìm bằng chứng khỏi câu trả lời cuối.

Để biết cần sửa bước nào, hãy giữ câu hỏi và tiêu chí chấm cố định, lần lượt thay một nguồn đầu vào.

| Thử nghiệm | Dữ liệu cho bước trả lời | Nếu vẫn sai, kiểm tra gì? |
|---|---|---|
| Đối chứng | Chỉ yêu cầu hiện tại | Tác vụ có thật sự cần nhớ hay người dùng đã nói đủ? |
| Bằng chứng chuẩn | Tự chọn đúng dữ kiện còn hiệu lực, trong phạm vi được phép | Khả năng áp dụng ngoại lệ hoặc suy luận thời gian |
| Kho chuẩn, tìm tự động | Kho ghi chú đã được người kiểm tra, để chương trình tự tìm | Bộ lọc, truy vấn, xếp hạng, giới hạn số kết quả |
| Toàn quy trình | Tự trích, hợp nhất, tìm và trả lời | So từng ghi chú với nguồn và kiểm tra trình tự cập nhật |

Nếu bước trả lời sai ngay cả khi đã có bằng chứng chuẩn, tăng số đoạn tìm được chưa giải quyết nguyên nhân vừa quan sát. Một lần thử đúng cũng chưa đủ kết luận khi đầu ra có ngẫu nhiên.

<details>
<summary>Quay lại câu hỏi của Mai</summary>

Thứ ba, dùng tiếng Việt cho đúng bản có ngoại lệ, còn ngôn ngữ mặc định tương lai của nhóm Sen là tiếng Anh trong phạm vi đã xác nhận. Thứ tư, khi Mai đã mất quyền nhận báo cáo của nhóm, phải chặn trước khi đọc dữ liệu nhóm. Nếu có tác vụ đang chạy, kiểm tra lại quyền khi giao kết quả. Không cần đưa lịch sử ngôn ngữ vào ngữ cảnh để ra quyết định từ chối này.

</details>

[Tiếp theo · Khi một bản ghi đã xóa xuất hiện trở lại](memory-lab.md)

<a id="bao-gia"></a>

## Báo giá B2B · Nhớ đúng địa chỉ, gửi sai người

Bộ nhớ giữ địa chỉ mua hàng của quý trước. CRM vừa đổi đầu mối nhận báo giá. Người dùng chỉ gõ “gửi như lần trước”.

**Bạn sẽ xử lý thế nào?** Phân loại dữ kiện nào được dùng để cá nhân hóa và dữ kiện nào phải đọc lại. Viết test khi CRM không sẵn sàng.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Có thể dùng sở thích về ngôn ngữ nếu đúng phạm vi. Người nhận và quyền xem giá phải lấy từ hồ sơ hiện tại. Khi CRM lỗi, giữ nháp, hiển thị trạng thái chờ xác minh, không tự chọn email cũ. Khóa bộ nhớ cần chứa tổ chức và chủ thể. Lưu nguồn, phiên bản và hạn dùng để lý giải vì sao một ký ức không đủ cho hành động hôm nay.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống M2 →](memory-lab.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Cả nhóm nhận báo cáo bằng tiếng Anh. Hôm nay một người xin riêng bản tiếng Việt. Lần gửi cho cả nhóm ngày mai dùng ngôn ngữ nào?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Tiếng Anh**, nếu chưa có thay đổi nào khác. Yêu cầu tiếng Việt chỉ áp dụng cho một người và một lần gửi.

</details>

**Bài tự làm** · Phân biệt mặc định của nhóm với ngoại lệ trong một yêu cầu.

[Đối chiếu bài M1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-m1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic M1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic M1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done M1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [A2 về ngữ cảnh](../agents/02-context.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

M2 cho thấy vì sao một thông tin cũ đã bị xóa vẫn có thể xuất hiện trở lại.

**[Bài tiếp theo · M2 · Cập nhật đến trễ →](memory-lab.md)**

[← A8](../agents/08-evals.md) · [Mục lục](../practice/map.md#chang-5) · [Thuật ngữ](../reference/glossary.md) · **29/40**
