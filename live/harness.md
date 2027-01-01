# Harness cho agent đọc chính sách

[Chạy phòng thực hành](README.md) · [Mã điều phối](harness.py) · [Thí nghiệm thật](evaluate.py) · [Xem kết quả](results.md)

**45–60 phút.** Học trước [vòng lặp công cụ](../agents/03-tools.md) và [phục hồi sau sự cố](../agents/05-durability.md). Sau bài, bạn sẽ giải thích được mô hình có thể quyết định gì, thao tác nào chương trình chặn được và bằng chứng nào còn thiếu để cho phép phát hành.

## 1. Viết điều kiện dừng trước khi viết prompt

Đơn vị công việc là một câu hỏi về chính sách của Sen. Trợ lý chỉ được tìm và trích lại một đoạn văn đã kiểm tra. Nó không được gửi thư, mở trang web, đổi tổ chức hoặc sửa dữ liệu. Một câu hỏi về hai điều khoản có thể cần chuyển cho nhân viên. Hãy thử viết ra chi phí của hai loại lỗi, từ chối câu có đáp án và khẳng định khi không có căn cứ.

**Harness** là phần chương trình bao quanh mô hình, gồm ngữ cảnh được đọc, công cụ được dùng, cách chuyển trạng thái, giới hạn và điều kiện kiểm chứng. Trong bài này, nếu thay Qwen bằng một hàm luôn chọn đoạn đầu tiên, các giới hạn vẫn phải giữ nguyên.

| Mốc thực thi | Ai quyết định? | Bằng chứng |
|---|---|---|
| Bắt đầu | Ứng dụng cấp ngân sách. Máy chủ chọn vai trò `course_sen` | Thử `Budget(tools=0)`, không có lần gọi công cụ nào |
| Đọc | Máy chủ MCP chỉ công bố `retrieve` với `query` và `mode`. PostgreSQL lọc hàng theo vai trò | `CONTRACT` và `DATABASE` |
| Chọn | LLM chọn ID trong lần tra cứu này hoặc `ABSTAIN` | `TRIAL.picked` và danh sách `ranks.hybrid` |
| Kiểm tra lại | Dịch vụ xác nhận ID, phiên bản và nguyên văn ở một lần đọc mới | Test sửa nội dung, dùng lại lựa chọn và thử thu hồi |
| Đánh giá | Bộ chấm dùng nhãn đã ghi trong tệp riêng. LLM không nhận nhãn | `QUALITY`, `COMPARISON` và `GATE` |

Một lỗi kỹ thuật phải được ghi riêng. Nếu chuyển mọi lỗi kết nối thành `ABSTAIN`, mô hình sẽ được cộng điểm ở các câu không có nguồn ngay khi dịch vụ đang hỏng.

## 2. Lỗi chỉ lộ ra khi dùng SDK chính thức

Từ thư mục gốc, chạy `python3.12 live/run.py --live --smoke`. Tìm dòng `2.4.1 in-process`, sau đó tìm `ORD-7`. Thử dự đoán chuyện gì xảy ra nếu bỏ `[str, str]` trong chữ ký hàm `lookup_order` đã đăng ký ở [bài 11](../practice/solutions/systems.py).

<details>
<summary>Đối chiếu lần chạy lỗi và lần chạy sau khi sửa</summary>

[Ở lần thử đầu](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112137092), SDK 2.4.1 đã thương lượng giao thức 2026-07-28. Công cụ trả về thành công, nhưng cả bốn lần đọc đều có `structured_content=None`. Khai báo `-> dict` không cho SDK biết kiểu khóa. Bản thử cũ chỉ thay decorator bằng đối tượng giả, rồi gọi trực tiếp hàm Python nên không thấy bước chuyển đổi này.

Đổi sang `-> dict[str, str]` cho kết quả của bài 11. [Lần chạy lại](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112242970) xác nhận công cụ đã công bố `output_schema`. Đơn 7 có trạng thái `sent`. Đơn 8 thuộc tổ chức khác và đơn 404 không có trong kho đều trả `not_found`. Trường `tenant` chèn thêm không đổi được phạm vi, dù SDK có thể bỏ qua trường thừa. Trên máy chủ RAG, giá trị gồm cả danh sách nên [chữ ký khác](mcp_server.py) và harness kiểm tra cụ thể từng phần tử.

Đọc [Structured output của MCP Python SDK](https://py.sdk.modelcontextprotocol.io/servers/structured-output/), mục Dictionaries. Tách lỗi truyền tải, lỗi công cụ, thiếu trường có cấu trúc và kết quả hợp lệ nhưng không có dữ liệu.

</details>

**Hai kiểu kết nối.** `Client(app)` dùng cùng tiến trình, thuận tiện để kiểm tra schema. Bài đầy đủ dùng [StdioServerParameters](https://py.sdk.modelcontextprotocol.io/v2/client/transports/) để tạo tiến trình Python riêng. Cả client và server đều dùng SDK thật. Ứng dụng chỉ chuyển thông tin kết nối dành cho vai trò đọc và cổng Ollama. Các biến mặc định của SDK như PATH vẫn có thể được kế thừa. Không dùng stdout làm nơi in log của server stdio.

## 3. Chọn workflow cố định hay để agent quyết định?

Luồng cố định tra cứu kết hợp đúng một lần và chọn một nguồn. Trong nhánh mở rộng A4, lần đầu chỉ dùng từ khóa. Mô hình phải quyết định dùng ngay kết quả, mở rộng tìm kiếm hay dừng. Chương trình quyết định câu SQL, phương thức MCP và giới hạn số bước.

```mermaid
flowchart TD
    A["Tìm bằng từ khóa"] --> B{"LLM chọn bước tiếp theo"}
    B -->|use| C["Giữ tập ứng viên đầu"]
    B -->|expand| D["Tìm kết hợp một lần"]
    B -->|stop| E["Dừng"]
    C --> F{"Có ứng viên?"}
    D --> F
    F -->|Không| E
    F -->|Có| G["Chọn một mã hoặc từ chối"]
    G --> H{"Mã và nội dung còn hợp lệ?"}
    H -->|Có| I["Trả đoạn đã xác nhận"]
    H -->|Không| E
```

Mỗi lần chạy mở rộng dùng tối đa hai lần gọi MCP và hai lần gọi LLM. Bộ đếm trong `answer` dành chỗ cho một lượt lấy dữ liệu. Nếu agent chọn `use`, lượt ấy đọc từ bộ nhớ trong tiến trình và không tạo thêm thông điệp MCP. Vì thế, khi báo cáo chi phí mạng cần xem `mcp_calls`, không đếm các lần gọi hàm Python.

**Bài tự làm.** So R01, R03 và R05 ở dòng `AGENT`.

1. Khi nhánh từ khóa có đúng một nguồn phù hợp, tìm thêm có đem lại bằng chứng mới đủ để biện minh cho chi phí không?
2. Khi nhánh từ khóa rỗng nhưng trong kho có câu trả lời, `expand` đã giúp được gì?
3. Khi kho không có câu trả lời, có cách nào để tránh biến ba đoạn gần nhất thành bằng chứng giả?

<details>
<summary>Đối chiếu một lần chạy thật</summary>

Ở [lần thử đầu đủ hai luồng RAG](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112464613/job/164469240993), agent chọn `expand` cả ba lần. Với R01, nguồn P4 đã nằm trong kết quả từ khóa. R03 từ rỗng thành có P3 đúng. R05 từ rỗng thành chọn P5 sai vì câu hỏi về bảo hành máy giặt, còn P5 nói về hoàn tiền thẻ. Tăng số lần tìm không giải quyết được lỗ hổng dữ liệu. Ba quan sát chưa đủ để chọn cấu hình cho sản phẩm.

</details>

## 4. Thử làm hỏng từng bước

Chạy `python3 -B -m unittest discover -s live -v`. Chọn một dòng dưới đây, sửa trên bản sao riêng và xác nhận phép thử tương ứng đổi từ đạt sang trượt. Sau đó khôi phục bản đúng. Những test này dùng dữ liệu kiểm soát được để tạo các lỗi hiếm theo yêu cầu.

| Thay đổi trên bản sao | Điều cần quan sát |
|---|---|
| Đưa phép trừ ngân sách xuống sau khi gọi công cụ | `test_budget_checked_before_action` phát hiện lần gọi không được phép |
| Trả danh sách có hai phần tử cùng ID | `test_tool_contract_before_prompt` chặn trước khi gọi LLM |
| Trả một ID ngoài danh sách hoặc khóa JSON trùng | `test_invalid_model_never_reaches_confirm` không cho gọi bước xác nhận |
| Cho bước xác nhận ném lỗi | `test_stale_or_unavailable_do_not_retry` không để lọt nội dung |
| Giả lập công cụ không phản hồi | `test_timeout_is_not_evidence` phân biệt lỗi chờ và từ chối hợp lệ |

`asyncio.wait_for` giới hạn thời gian chờ của coroutine. Khi `asyncio.to_thread` đang chạy một thao tác đồng bộ, ngừng chờ không có nghĩa thao tác ở luồng kia đã dừng. Đó là lý do lab chỉ cấp quyền đọc và còn giới hạn thời gian tại HTTP, PostgreSQL, tiến trình và job. Với thao tác ghi, cần lưu ý định và đối chiếu biên nhận trước khi thử lại. Xem [thí nghiệm cấp chỗ](../labs/durable-agent/README.md).

## 5. Từ trace đến quyết định phát hành

Trong lab, `answer` trả ứng viên có nguyên văn để chấm. `guard.gate` đánh giá thêm một quy tắc chuyển duyệt **ở chế độ quan sát**. Chưa có API gửi dữ liệu ra cho người dùng. Nếu biến thành dịch vụ, đặt quyết định này trước bước trả HTTP, chỉ trả đoạn khi đủ quyền và vượt qua quy tắc sản phẩm. Kiểm tra hành vi từ phía client sau khi thay đổi.

- [OpenAI về harness engineering](https://openai.com/index/harness-engineering/) mô tả cách đưa một số quy tắc kiến trúc vào công cụ kiểm tra tự động cho coding agent. Áp dụng ý tưởng đó vào bài này, chọn một câu trong prompt và viết test chứng minh hệ thống vẫn tuân thủ yêu cầu khi LLM bỏ qua câu đó.
- [Stripe Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) mô tả môi trường làm việc tách biệt và việc phối hợp bước xác định trước với agent. Trong bài này, thử gạch chân những bước bạn sẽ luôn giữ bằng code khi thay mô hình.
- [Anthropic về harness chạy qua nhiều phiên](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) cho thấy vai trò của việc ghi tiến độ và kiểm tra lại khi chuyển phiên. Hãy thử dừng sau lúc truy xuất, đổi phiên bản tài liệu rồi khôi phục. Bước nào phải được chạy lại?
- [Cách đánh giá agent](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) gợi ý đối chiếu trạng thái bên ngoài với lời báo trong hội thoại. Dùng `REVOKE` để giải thích vì sao cùng ID có thể cho hai kết luận khác nhau.

**Qua bài khi** bạn có thể chỉ ra một lần tìm thêm vô ích, một lần có ích và một lần đưa đến kết luận sai. Nộp kèm test phát hiện một lỗi trước khi gọi LLM và một lỗi sau khi LLM đã chọn xong.

## 6. Ràng buộc câu trả lời với đơn hàng đang xem

Hãy đọc câu “Cho tôi biết hạn đổi trả tai nghe”. Hệ thống trả chính sách bàn phím. Về mặt quyền đọc, mọi bước đều hợp lệ. Về mặt nghiệp vụ, chính sách đã bị áp dụng sai sản phẩm. Tăng số lần tìm kiếm sẽ giúp gì nếu kho không có điều khoản cho tai nghe?

Trong [bài tập về phạm vi](scoped.py), giả sử khách đã chọn một đơn, một sản phẩm và thao tác trên giao diện. Backend lấy tổ chức, loại sản phẩm và nghiệp vụ từ dữ liệu đã kiểm chứng. Bài tập dùng `Context` tạo sẵn để **mô phỏng** việc đó. Danh mục `CATALOG` gắn điều kiện áp dụng vào từng cặp mã và phiên bản. Đây là giả định bổ sung so với khung chat chỉ có văn bản.

1. Khác tổ chức hoặc thiếu ngữ cảnh tin cậy thì dừng. Nếu sản phẩm chưa có quy tắc tương ứng, yêu cầu làm rõ hoặc chuyển người. Hai trường hợp này đều không gọi công cụ hay LLM.
2. Với đơn hợp lệ, tìm qua MCP bằng vai trò chỉ đọc. Kiểm tra cấu trúc kết quả rồi loại tài liệu sai phạm vi **trước** bước chọn bằng LLM. Nếu nguồn đúng nằm ngoài top 3, hệ thống sẽ từ chối. Đây là một chi phí của lọc muộn. Thử chuyển điều kiện sản phẩm xuống trước `LIMIT` trong SQL và đo lại.
3. Khi LLM chọn xong, đối chiếu lại cả phạm vi và bản ghi hiện hành. Phiên bản mới chưa khai báo trong danh mục phải được xem xét lại. Mã cũ không tự cấp hiệu lực cho phiên bản mới.

[Trong lần chạy này](https://github.com/lehoangnnx/ai-engineering/actions/runs/53113549113/job/164472588766), tra các dòng `SCOPE`. T11 yêu cầu làm rõ, T12 và S01 bị chặn, cả ba có `steps=[]`. Ba đơn hợp lệ đi qua `retrieve`, `select`, `confirm` và nhận P2, P1, P4 tương ứng với R02, T08, R01. Có thể chạy lại [bốn ca kiểm soát](test_scope.py) bằng `python3 -B live/test_scope.py -v`.

**Giới hạn cần tự tìm.** Giữ ngữ cảnh đang chọn là bàn phím thường nhưng viết câu hỏi về tai nghe. Danh mục vẫn cho phép đoạn bàn phím đi vào bước chọn. Không có cơ chế nào ở đây chứng minh câu tự do khớp lựa chọn trên giao diện. Đừng đưa `tenant` do mô hình suy ra thẳng vào `Context`. Với tình huống mâu thuẫn, hãy yêu cầu xác nhận lại đơn và thao tác. Trong hệ thống thật, backend còn phải kiểm tra phiên, quyền trên đơn và thay đổi trong lúc xử lý.

**Bài nộp.** Thêm một sản phẩm khác và một phiên bản mới vừa có hiệu lực. Viết test cho đơn đúng, đơn sai tổ chức, phiên bản chưa được duyệt và trường hợp không khớp giữa giao diện với câu hỏi. Nêu rõ trường nào phải do máy chủ xác nhận, điều kiện nào có thể được kiểm tra bằng code và điều kiện nào cần hỏi lại người dùng.

## 7. Đo phần việc của harness

Ở [thí nghiệm so sánh](improvement.md), chỉ dẫn A và B thấy cùng ba đoạn. C lọc kết quả A với RAG nhưng dùng đầu ra B với ticket. Hãy đọc [mã chọn và xác nhận](compare.py), tìm điểm kiểm tra cuối cùng trước khi ghi kết quả và giải thích vì sao không được chuyển một lỗi timeout thành `ABSTAIN`. Sau đó tính số lần gọi chat của [từng chế độ](workshop.md) trước khi xem bảng.

## 8. Tách quyền quyết định theo tác vụ

Ở [bài thử hai mô hình](study_lab.md), tiến trình phân loại ticket nhận riêng nội dung cần xử lý và không được cấp DSN. Hãy tìm chỗ [trình dựng](run.py) truyền biến môi trường và chỗ [trình nhận](transfer_study.py) kiểm tra thứ tự mã. Nếu hai ticket cùng mã nhưng khác phiên bản thì phép kiểm tra nào còn thiếu? Thử thiết kế trường phiên bản và điều kiện từ chối kết quả cũ trước khi nối hàng đợi thật.
