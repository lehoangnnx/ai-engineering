# AI Agents & Harness Engineering

**[Học tiếp từ bài 21/40 · A1 · Chọn mức tự chủ →](01-scope.md)** · [Mục lục 40 bài](../practice/map.md)

**Thử trên mô hình thật** · [Đo lúc nào agent cần tìm thêm](../live/harness.md), [kiểm tra quyền và chống phát lại](../live/security.md), [đọc lại từng ca](../live/results.md).

[Trang chủ](../README.md) · [Phiếu tự học](workbook.md) · [6 JD và 6 kho mã](jobs-and-code.md) · [Đồ án](capstone.md)

**Khách mua thêm 3 chỗ, từ 10 lên 13. Agent báo thành công. Dịch vụ lại ghi 16.** Nếu chỉ nhìn câu trả lời cuối, bạn sẽ bỏ qua lỗi quan trọng nhất của cả hệ thống. Trong chuyên đề này, bạn sẽ tìm nguyên nhân, thiết kế môi trường để agent tự phát hiện một số lỗi, chặn những hành động không hợp lệ và chứng minh kết quả bằng trạng thái thực tế.

Đây là nhánh chuyên sâu cho người biết lập trình. Chọn một tình huống trong [7 ca sản phẩm](field-cases.md) hoặc [5 ca kỹ thuật phần mềm](coding-cases.md) làm chủ đề xuyên suốt. Mỗi tuần hoàn thành một việc có thể đưa cho người khác kiểm tra.

**Trước khi học** · Từ gốc repo chạy `python3 practice/study.py --track agents --quiz` rồi đối chiếu [bản đồ kiến thức](../practice/map.md). Nếu đã có dự án, làm [bài xếp điểm đầu vào](workbook.md) bằng ví dụ từ dự án đó.

## Thử trong 15 phút

Từ thư mục gốc của [repo](../README.md), dùng Python 3.9 trở lên. Bốn lệnh mặc định chỉ chạy trên máy, không cần tài khoản dịch vụ AI.

```sh
python3 labs/durable-agent/demo.py
python3 labs/durable-agent/export_trace.py
python3 labs/agentic-rag/demo.py --show R11
python3 labs/trace-evals/demo.py
```

1. Hai cách cấp chỗ đều báo `done`. Ở dòng nào bắt đầu có khác biệt? [Xem biên nhận và mô phỏng tiến trình dừng](../labs/durable-agent/README.md).
2. R11 cần theo mã chính sách cũ. Một truy vấn dùng tên lại tìm được cả hai hồ sơ. Thử thêm `--budget 3` rồi so số lần đọc, số hồ sơ và độ đúng. [Đọc cách đặt đối chứng](04-retrieval.md).
3. Điểm tăng từ 8/15 lên 11/15 nhưng kết luận là `HOLD`. [Bốn sai phạm nào đáng chặn phát hành?](08-evals.md)

Kết quả 2/3 và 3/3 ở lệnh thứ hai đến từ việc chạy lại code với SQLite. Bảng 8/15 và 11/15 ở lệnh cuối đến từ một bộ trace tổng hợp khác. Các con số bài tập không mô tả hiệu suất của sản phẩm nào ngoài đời.

## Con đường 8 tuần

Dự kiến 6–8 giờ/tuần, thêm 12–18 giờ cho [đồ án](capstone.md) nếu làm đầy đủ. Người đã làm backend và biết đánh giá LLM có thể vào thẳng A1. Nếu mới bắt đầu, học [Python và SQL](../paths/README.md#full), [API](../lessons/07-llm-apis.md), [RAG](../lessons/08-retrieval.md), [eval](../lessons/09-evaluation.md) và [tool calling](../lessons/10-agents.md) trước. Đây là nhánh thay thế phần chuyên sâu của lộ trình tổng quát, không cần học hai lịch 8 tuần nối tiếp.

| Tuần | Câu hỏi của bài | Nghiên cứu cần đối chiếu | Sản phẩm cuối tuần |
|---|---|---|---|
| 1 · [A1 Phạm vi](01-scope.md) | Bước nào thật sự cần model tự quyết định? | Uber Finch và bài đo năng suất METR | 10 ca, luồng thủ công và tiêu chí bỏ phương án agent |
| 2 · [A2 Context](02-context.md) | Dữ kiện nào còn hiệu lực và có thẩm quyền? | OpenAI Data Agent, DoorDash, Shopify | So ba cách cấp dữ kiện, thêm ca người dùng đổi ý |
| 3 · [A3 Tool và vòng lặp](03-tools.md) · Ôn [11 MCP](../lessons/11-protocols.md) | Model muốn gọi tool, ai cho phép? | Stripe và Meta Data Access | Hợp đồng tool, kiểm tra quyền và điều kiện dừng |
| 4 · [A4 Agentic RAG](04-retrieval.md) | Thêm lượt tìm có đáng không? | Shopify và Uber | So năm cách, tìm một phản ví dụ làm đảo thứ hạng |
| 5 · [A5 Phục hồi](05-durability.md) · Ôn [12 Dịch vụ](../lessons/12-services.md) và [15 Quyền](../lessons/15-safety.md) | Đã ghi nhưng chưa có phản hồi thì sao? | AWS về retry, LangGraph về resume | Trace qua nhiều tiến trình và bằng chứng không ghi trùng |
| 6 · [A6 Điều phối](06-orchestration.md) | Việc nào có thể chia, khi nào nên giữ một agent? | Meta Thin Orchestrator, Anthropic Research, thí nghiệm Google | Đồ thị phụ thuộc, hợp đồng bàn giao và thí nghiệm cùng ngân sách |
| 7 · [A7 Coding harness](07-coding.md) | CI xanh mà vẫn sai nghiệp vụ thì sửa ở đâu? | OpenAI, Stripe, Spotify, Anthropic | Migration có verifier, phản ví dụ và hồ sơ chuyển phiên |
| 8 · [A8 Đánh giá](08-evals.md) · Ôn [14 Quan sát](../lessons/14-observability.md) | Có đủ bằng chứng để phát hành không? | Dropbox Dash, DoorDash, τ-bench | Báo cáo lỗi hồi quy, chi phí, kế hoạch dừng và rollback |

**Một tuần mẫu** · Dành 1 giờ đọc ca và tự dự đoán, 2 giờ tự cài trước khi xem đáp án, 2 giờ chạy lại và tạo trường hợp hỏng, 1 giờ viết báo cáo, thêm tối đa 2 giờ thử biến thể. Sau 7 ngày, giải lại một ca mới mà không đọc code cũ. Đánh dấu tiến độ trong [phiếu tự học](workbook.md) trên bản fork.

### Bốn lần đổi bài toán để kiểm tra mình đã hiểu tới đâu

- **Sau A4** · [Tìm đủ tool trong ngân sách và nhận biết snapshot cũ](../practice/frontier.md). Chọn một trong hai thí nghiệm nếu chỉ có 90 phút.
- **Sau A5** · Tự giải [bài đặt máy chiếu](../practice/workflow/README.md). Đánh dấu riêng các lỗi thiếu bằng chứng và ôn lại khi học A8.
- **Sau A7** · [Chuyển hành vi cũ thành bộ kiểm thử](../practice/december.md). Tìm thay đổi cho kết quả đúng kiểu nhưng sai giá trị. Đối chiếu với cách Shopify và Meta tổ chức phản hồi cho agent.
- **Bảy ngày sau A8** · [Tự chấm bản phát hành](../practice/release/README.md) trước khi xem lại ví dụ cũ. Sau đó viết quyết định có dẫn chứng trong [phiếu học](workbook.md).

## Học sâu khi đã làm xong ví dụ

- Sau A2 và A3, thử [xử lý ký ức đã bị xóa](../deep/memory-lab.md) và [đọc thông điệp MCP thật qua stdio](../deep/mcp/README.md).
- Sau A4 và A5, thử [truy xuất có bộ lọc](../deep/retrieval-lab.md) và [gây lỗi khi chuyển sự kiện giữa hai kho](../deep/workflows-lab.md).
- Sau A8, [đo độ bất định](../deep/evidence.md) và [kiểm tra bộ chấm](../deep/judges.md). Nếu tự phục vụ mô hình, thêm [bài tính bộ nhớ và thời gian phản hồi](../deep/serving.md).

Xem [lịch ghép sáu nhánh vào dự án](../deep/README.md). Các buổi đào sâu có thể học riêng sau tám tuần.

## Học theo công việc

| Bạn muốn làm gì? | Ưu tiên | Bài nộp nên công khai |
|---|---|---|
| Xây tính năng AI cho người dùng | A1, A2, A3, A4, A8 | [Agentic RAG](../labs/agentic-rag/README.md) có nguồn, dữ liệu mới và giải thích lúc nào phải hỏi lại |
| Xây nền tảng cho workflow | A3, A5, A6, A8 | [Khôi phục](../labs/durable-agent/README.md) nối với [bộ chấm độc lập](../labs/trace-evals/README.md) |
| Xây công cụ cho lập trình viên | A2, A3, A7, A8 | [Migration gate](../labs/migration-gate/README.md) cùng CLI tương tác, test hành vi, thử model cục bộ tùy chọn |
| Làm đánh giá và độ tin cậy | A1, A4, A5, A8 | Bộ ca giữ lại, chấm bằng trạng thái cuối, phân tích lỗi chặn và sai số của judge |

## Phân biệt điều có thể kiểm chứng

- [Các ca sản phẩm](field-cases.md) và [các ca coding](coding-cases.md) dẫn tới bài của chính nhóm xây dựng, có ghi phạm vi thí nghiệm, sản phẩm, hạn chế và câu hỏi tự giải. Chúng không tạo thành khảo sát đại diện.
- Các lab dùng nghiệp vụ giả lập và code chạy được. Vòng điều khiển theo luật hoặc phát lại giúp kiểm tra harness. Muốn đo khả năng model tự chọn bước, dùng [chế độ tương tác hoặc model cục bộ](../labs/migration-gate/README.md) rồi tạo thêm tình huống chưa thấy.
- Phần tự làm quan trọng nhất là thay một giả định, tìm một lỗi mới và đưa ra đối chứng. Không mô tả mã tham khảo hoặc số liệu của công ty khác như kinh nghiệm triển khai của cá nhân.

**Đích cuối** · [Đồ án vận hành SaaS](capstone.md) có 12 tình huống, thang tự chấm 100 điểm và kịch bản demo ba phút. [Đối chiếu yêu cầu việc làm](jobs-and-code.md) để chọn phần cần làm sâu.
