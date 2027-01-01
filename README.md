# AI Engineering · Học bằng tiếng Việt

**Từ chương trình Python đầu tiên đến một dịch vụ AI biết dừng khi thiếu bằng chứng và phục hồi sau sự cố.** Bạn sẽ tự xây từng phần, tạo tình huống làm hệ thống thất bại và đo xem bản sửa có hiệu quả hay không.

[20 bài nền tảng và ứng dụng](paths/README.md) · [8 bài Agent & Harness](agents/README.md) · [12 bài chuyên sâu](deep/README.md) · [Bản đồ 40 bài](practice/map.md)

[Kiểm tra đầu vào](reference/diagnostic.md) · [Tra thuật ngữ](reference/glossary.md) · [35 JD](research/README.md) · [22 repo tham khảo](research/repositories.md)

## Từ bài học đến hệ thống chạy thật

[Chạy lab tích hợp](live/README.md) · [Đọc kết quả thực nghiệm](live/results.md) · [Xem GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/workflows/live.yml)

Một khách muốn trả bàn phím đã khắc tên. Trong một lần thử, hệ thống tìm đúng điều khoản ngoại lệ nhưng mô hình lại chọn quy định chung. Bạn sẽ tự lần theo câu hỏi qua [PostgreSQL và pgvector](live/retrieval.md), [MCP và harness](live/harness.md), rồi [kiểm tra quyền ngay trước khi trả lời](live/security.md). Bài riêng về [ảnh và giọng nói tiếng Việt](live/media.md) cho thấy vì sao không nên tự đoán mã đơn hàng.

Có Python 3.9 trở lên, chạy `python3 -B live/replay.py` để tính lại chỉ số từ dữ liệu đã đo. Có Python 3.12, Docker và mạng, dùng `python3.12 live/run.py --live` để tải mô hình và chạy từ đầu. Xem yêu cầu dung lượng trong hướng dẫn trước khi chạy.

**Thử cải tiến một trợ lý gặp lỗi.** Bắt đầu từ 0/4 cặp câu hỏi và 1/4 ticket. [Đọc quá trình sửa](live/improvement.md), [so kết quả giữa các mô hình](live/measurements/README.md) rồi [tự chạy một thí nghiệm](live/workshop.md). Có thể chấm lại ngoại tuyến bằng `python3 -B live/score.py --errors`. Để tải mô hình và chạy bốn cặp cùng bốn ticket, dùng `python3.12 live/run.py --live --compare qwen3:0.6b --regression`.

**Khi thay nghiệp vụ, hệ thống còn dùng được không?** [Điều tra bảy lỗi và thử mô hình lớn hơn](live/generalization.md), kiểm tra trên kho đặt phòng học, rồi [tự chạy thí nghiệm](live/study_lab.md). Xem [lỗi đã sửa và lỗi mới theo từng phiên bản](live/studies/README.md) hoặc chạy `python3 -B live/study_report.py` mà không cần mạng.

## Học từ đâu hôm nay?

Nếu đã làm phần mềm và muốn xây agent, hãy dành [90 phút đầu tiên](practice/README.md) để tái hiện một lỗi cấp quyền sử dụng trùng. Nếu mới học lập trình, bắt đầu với [01 · Python](lessons/01-python.md). Đã có sản phẩm chạy thử? Chọn [một trong sáu sự cố](deep/README.md) gần với vấn đề bạn đang gặp.

- **Tự kiểm tra từng bài** · [40 bài giải có thể chạy lại](practice/solutions/README.md). Hãy tự làm trước rồi so kết quả. Mỗi bài có một tình huống dễ làm sai và cách phát hiện.
- **Tự viết ca kiểm thử** · [Cache RAG có đang trả sai nguồn?](practice/detect/README.md) Viết dữ liệu để tìm bảy lỗi, từ nhầm tổ chức đến dùng lại đoạn vừa hết hạn.
- **Tự viết thuật toán** · [Đặt máy chiếu khi mất phản hồi](practice/workflow/README.md). Viết hàm ra quyết định và kiểm tra bằng 18 tình huống.
- **Tự đánh giá sau một tuần** · [Chấm bản phát hành agent xuất báo cáo](practice/release/README.md). Xem bạn có nhận ra rủi ro khi đổi bài toán.
- **Đọc và làm theo** · [Tìm công cụ và nén ngữ cảnh](practice/frontier.md) · [Học từ Shopify và Meta qua bài kiểm tra hành vi](practice/december.md).

## Chuyên đề · AI Agents & Harness Engineering

**Khách có 10 chỗ, mua thêm 3. Agent báo xong. Tại sao tài khoản lại có 16 chỗ?** Khi tiến trình dừng sau lúc dịch vụ đã ghi, gửi lại yêu cầu như một giao dịch mới sẽ cấp trùng. [Tự tái hiện sự cố](labs/durable-agent/README.md) và [chấm bằng biên nhận](labs/durable-agent/export_trace.py).

[**Bắt đầu lộ trình agent 8 tuần →**](agents/README.md) · [7 ca sản phẩm](agents/field-cases.md) · [5 ca coding](agents/coding-cases.md) · [6 JD chuyên sâu và mã tham khảo](agents/jobs-and-code.md) · [Đồ án](agents/capstone.md)

Khi nào một hàm Python đã đủ? Khi nào nên để mô hình chọn bước tiếp theo? Trong tám tuần, bạn sẽ thiết kế công cụ, chọn thông tin cần đưa vào ngữ cảnh, xử lý phê duyệt và phục hồi, rồi thử giao việc cho nhiều agent. Dùng [phiếu tự học](agents/workbook.md) để ghi lại quyết định cùng số liệu, kể cả khi phương án đơn giản hơn cho kết quả tốt hơn.

## Bắt đầu bằng một câu hỏi

Một khách hàng hỏi **“Mỗi tài khoản tạo được bao nhiêu khóa API?”** Hệ thống tìm thấy đúng tài liệu về API, trong đó ghi “120 yêu cầu mỗi phút cho mỗi khóa”. Trợ lý có nên trả lời 120?

<details>
<summary>Xem cách một AI engineer phân tích tình huống này</summary>

Không. Câu hỏi cần số khóa trên mỗi tài khoản, trong khi nguồn chỉ nói về số lượt gọi trên mỗi khóa theo thời gian. Hai con số có đơn vị khác nhau. Một hệ thống tốt cần nhận ra bằng chứng chưa đủ để trả lời.

Đây là ca T08 của [bài tìm kiếm chính sách](labs/policy-rag-vi/README.md). Trên bộ test nhỏ, tài liệu đúng xuất hiện trong top 3 cho cả 11 câu có đáp án. Bộ lọc chỉ từ chối đúng 2/5 câu thiếu thông tin. Hai phép đo này đánh giá hai năng lực khác nhau.

Tự thử bằng cách viết một câu hỏi mới cùng chủ đề nhưng khác đơn vị. Sau đó đọc [bài 08 về retrieval](lessons/08-retrieval.md) và [bài 09 về evaluation](lessons/09-evaluation.md).

</details>

## Chọn lộ trình phù hợp

| Bạn đang ở đâu? | Bắt đầu | Sản phẩm cuối |
|---|---|---|
| Mới học lập trình hoặc ML | [24 tuần từ căn bản](paths/README.md#full) · [Bài 01](lessons/01-python.md) | Tự huấn luyện mô hình nhỏ, viết test và ghép một trợ lý hỗ trợ khách hàng |
| Đã là software engineer | [8 tuần chuyển sang AI](paths/README.md#swe) · [Thử phân loại](labs/ticket-triage-evals/README.md) | Chứng minh chất lượng, kiểm soát hành động và độ tin cậy |
| Muốn xây AI Agent hoặc harness | [8 tuần học theo tình huống](agents/README.md) · [Thử vòng lặp](labs/migration-gate/README.md) | Giao việc có giới hạn, kiểm chứng hành động và phục hồi qua nhiều phiên |
| Đã có prototype | [4 tuần kiểm tra trước triển khai](paths/README.md#production) | Bộ hồi quy, báo cáo chất lượng, kế hoạch rollout và rollback |
| Đang chọn việc | [Ma trận 10 hướng](paths/README.md#roles) · [Nghiên cứu tuyển dụng](research/README.md) | Ghép yêu cầu cụ thể với một dự án và bằng chứng có thể kiểm tra |

## Chạy thử trong 5 phút

Dùng Git và Python 3.9 trở lên. Nên chọn một bản Python còn được hỗ trợ, chẳng hạn 3.12 hoặc 3.13. Mười demo mặc định dùng thư viện chuẩn và dữ liệu giả lập, không cần API key, GPU hay cài thêm gói. Có thể tải ZIP từ nút **Code** rồi mở terminal tại thư mục đã giải nén và bỏ qua hai lệnh đầu.

```bash
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
python3 labs/support-copilot/demo.py --show C11
python3 scripts/check.py
```

Trên Windows có thể thay `python3` bằng `py -3`. Lệnh cuối thực thi các ví dụ trong 20 bài chính, 8 bài về agent, 12 bài chuyên sâu và phần thực hành, kiểm tra đường dẫn nội bộ, bảng khảo sát, các lab và bộ chấm. CI dùng lời giải tham khảo. Chạy `grade.py --strict` ở từng bài tự làm để chấm code của bạn. Đọc mã trước khi chạy bản sao từ nguồn khác.

**Thử thay đổi đầu tiên.** Chạy lại với `--show C13`. Tại sao hệ thống chuyển cho người dù đã thấy đúng tài liệu? Thử xử lý cặp từ “project” và “dự án”, rồi đo xem việc đó có tạo nháp sai ở tình huống khác không.

## Bản đồ kiến thức

```mermaid
flowchart TD
    A["01–03 · Python, dữ liệu và toán"] --> B["04–06 · ML, mạng nơ-ron và Transformer"]
    B --> C["07–09 · Ứng dụng LLM, tìm kiếm và đánh giá"]
    C --> D["10–12 · Agent, giao thức và dịch vụ"]
    D --> J["A1–A8 · Agent và harness"]
    J --> K["Bộ nhớ, MCP và xử lý sự cố"]
    K --> I["Dự án tích hợp và portfolio"]
    C --> L["Truy xuất nâng cao và đánh giá"]
    L --> I
    D --> E["13–15 · Phát hành, quan sát và an toàn"]
    E --> F["16–17 · Tinh chỉnh và inference"]
    E --> G["18 · Thiết kế hệ thống"]
    B --> H["19–20 · Đa phương thức và nghiên cứu"]
    F --> M["Phục vụ mô hình và lập lịch"]
    M --> I
    G --> I
    H --> I
```

### I · Lập trình và cách mô hình học

| Bài | Câu hỏi chính |
|---|---|
| [01 · Python, CLI, Git và test](lessons/01-python.md) | Vì sao ba lần xuất hiện một cụm từ chỉ tương ứng hai ticket? |
| [02 · Dữ liệu và SQL](lessons/02-data.md) | Làm thế nào tránh đếm trùng và rò rỉ nhãn khi chia dữ liệu? |
| [03 · Toán ứng dụng](lessons/03-math.md) | Vector, xác suất và đạo hàm liên quan thế nào đến một lần dự đoán? |
| [04 · Machine learning](lessons/04-ml.md) | Làm sao học từ nhãn và chọn ngưỡng theo chi phí sai? |
| [05 · Deep learning](lessons/05-deep-learning.md) | Gradient đi qua các lớp như thế nào? |
| [06 · Transformer](lessons/06-transformers.md) | Từ token đến attention rồi đến phân phối cho token kế tiếp ra sao? |

### II · Xây tính năng AI

| Bài | Câu hỏi chính |
|---|---|
| [07 · LLM API và đầu ra có cấu trúc](lessons/07-llm-apis.md) | Vì sao JSON đúng schema vẫn có thể sai nghiệp vụ? |
| [08 · Retrieval, RAG và reranking](lessons/08-retrieval.md) | Làm sao kết hợp từ khóa với ngữ nghĩa mà vẫn tôn trọng quyền đọc? |
| [09 · Evaluation](lessons/09-evaluation.md) | Khi nào bản mới đủ tốt để phát hành? |
| [10 · Tool calling và agent](lessons/10-agents.md) | Bước nào có thể giao cho model, bước nào do chương trình quyết định? |
| [11 · MCP và A2A](lessons/11-protocols.md) | Khi nào cần giao thức tích hợp thay vì gọi trực tiếp một hàm? |
| [12 · API, async và khả năng chịu lỗi](lessons/12-services.md) | Xử lý thế nào nếu hệ thống đã ghi nhưng không nhận được phản hồi? |

### III · Vận hành và chuyên môn hóa

| Bài | Câu hỏi chính |
|---|---|
| [13 · MLOps](lessons/13-mlops.md) | Vì sao rollback code chưa chắc khôi phục được chất lượng? |
| [14 · Observability](lessons/14-observability.md) | Theo dõi chất lượng, phân vị độ trễ và chi phí mỗi tác vụ thế nào? |
| [15 · An toàn và trách nhiệm](lessons/15-safety.md) | Điều gì ngăn một đề nghị của model biến thành thao tác trái quyền? |
| [16 · Fine-tuning, SFT và LoRA](lessons/16-finetuning.md) | Lỗi nào đáng đầu tư huấn luyện lại? |
| [17 · Inference và GPU](lessons/17-inference.md) | Bộ nhớ tăng thế nào khi tăng context và số phiên đồng thời? |
| [18 · System design](lessons/18-system-design.md) | Tách tenant, hàng đợi, dịch vụ và đường ghi ở đâu? |
| [19 · Đa phương thức](lessons/19-multimodal.md) | Đo chất lượng OCR và nhận dạng giọng nói tiếng Việt ra sao? |
| [20 · Alignment và nghiên cứu](lessons/20-research.md) | Làm thế nào kiểm tra một giả thuyết học từ phản hồi? |

### IV · Chuyên sâu về agent

| Thiết kế | Thực thi | Kiểm chứng |
|---|---|---|
| [A1 · Chọn mức tự chủ](agents/01-scope.md) | [A3 · Tool và vòng lặp](agents/03-tools.md) | [A7 · Coding harness](agents/07-coding.md) |
| [A2 · Context và bộ nhớ](agents/02-context.md) | [A4 · Agentic RAG](agents/04-retrieval.md) | [A8 · Đánh giá và phát hành](agents/08-evals.md) |
| [A6 · Điều phối](agents/06-orchestration.md) | [A5 · Phục hồi sau lỗi](agents/05-durability.md) | [Đồ án và thang điểm](agents/capstone.md) |

### V · Từ cơ chế đến thí nghiệm

| Câu hỏi thực tế | Bài giải thích | Tự làm |
|---|---|---|
| Vì sao dữ liệu đã xóa lại xuất hiện? | [Bộ nhớ qua nhiều phiên](deep/memory.md) | [Thử 6 thứ tự cập nhật](deep/memory-lab.md) |
| Hai đơn hàng cùng lúc, phản hồi nào của ai? | [MCP và JSON-RPC](deep/protocols.md) | [Chạy hai tiến trình qua stdio](deep/mcp/README.md) |
| Tìm đúng sản phẩm nhưng thiếu ngoại lệ? | [BM25, vector và RRF](deep/retrieval.md) | [HNSW và bộ lọc](deep/retrieval-lab.md) |
| Ghi xong nhưng hệ thống kế tiếp chưa nhận? | [Outbox, inbox và CDC](deep/workflows.md) | [Gây lỗi tại 5 thời điểm](deep/workflows-lab.md) |
| Tăng tốc sinh token mà khách vẫn chờ lâu? | [KV cache và PagedAttention](deep/serving.md) | [Lập lịch và đo thời gian](deep/serving-lab.md) |
| Bảng điểm tốt hơn có đủ để phát hành? | [So sánh ghép cặp](deep/evidence.md) | [Phát hiện bộ chấm bỏ lọt lỗi](deep/judges.md) |

[Chọn nhánh và làm bài tích hợp về báo cáo gửi sai sau khi đổi quyền →](deep/README.md)

## Mười bài thực hành ngoại tuyến

Mỗi thư mục có đề bài, dữ liệu hoặc tình huống mẫu, mã tham khảo, kiểm thử và hướng mở rộng. Hãy thử tự giải trước khi xem phần triển khai.

| Lab | Việc cần chứng minh |
|---|---|
| [01 · Phân loại yêu cầu hỗ trợ](labs/ticket-triage-evals/README.md) | So từ khóa với Naive Bayes học từ 16 ví dụ. Đếm cả ca bỏ sót và báo nhầm trên 40 ca test |
| [02 · Tự huấn luyện mạng XOR](labs/tiny-neural-net/README.md) | Kiểm tra gradient và tìm hiểu vì sao hai seed có thể dẫn đến kết quả khác nhau |
| [03 · Gọi model cục bộ](labs/local-llm/README.md) | Tách kiểm thử HTTP giả lập khỏi lần chạy thật với Ollama tùy chọn |
| [04 · Tìm chính sách tiếng Việt](labs/policy-rag-vi/README.md) | Lọc tenant và ngày hiệu lực trước BM25. Chấm truy xuất, trích dẫn và từ chối riêng |
| [05 · Agent phê duyệt](labs/approval-agent/README.md) | Phát lại 12 kịch bản và 40 bước. Thử mất phản hồi sau ghi mà không tạo giao dịch trùng |
| [06 · Trợ lý hỗ trợ khách hàng](labs/support-copilot/README.md) | Kết nối phân loại, tìm nguồn, soạn nháp và chuyển người. So ba cấu hình trên 14 tình huống |
| [07 · Agentic RAG](labs/agentic-rag/README.md) | So năm cách tra cứu trên đơn hàng và chính sách đổi trả. Tách hiệu ứng của truy vấn và dừng sớm |
| [08 · Khôi phục sau mất phản hồi](labs/durable-agent/README.md) | Cấp chỗ SaaS, kiểm tra quyền và đối soát trên hai kho SQLite |
| [09 · Harness cho migration](labs/migration-gate/README.md) | Tìm bản vá đúng schema nhưng sai hành vi. Chạy CLI tương tác, phát lại hoặc dùng Ollama tùy chọn |
| [10 · Chấm bằng trace](labs/trace-evals/README.md) | So hai phiên bản qua 30 lượt giả lập. Tìm lỗi chặn phát hành dù điểm tăng |

Các bài mô phỏng không thực hiện thanh toán, gửi tin nhắn hoặc triển khai lên cloud. Kết quả trên tập mẫu cho biết code hành xử ra sao trong những ca đó. Muốn công bố chất lượng trên dữ liệu mới, cần một bộ đánh giá độc lập phù hợp với nhóm người dùng.

## Từ bài học đến portfolio

- [5 đề tài tự làm](projects/portfolio.md) · Chọn phạm vi có thể hoàn thành, tiêu chí chấp nhận và cách kiểm chứng.
- [Mẫu báo cáo thí nghiệm](projects/experiment.md) · Ghi lại giả thuyết, đối chứng, đánh đổi và quyết định.
- [Bài phỏng vấn theo vai trò](projects/interviews.md) · Luyện giải thích lỗi và bảo vệ thiết kế.
- [Phân tích 35 JD](research/README.md) · [Dữ liệu CSV](research/jobs.csv) · [22 kho mã tham khảo](research/repositories.md).

## Phạm vi và cách tham gia

Đây là giáo trình tự học AI Engineering bằng tiếng Việt, tập trung vào kỹ năng đưa mô hình vào phần mềm. Các nhánh huấn luyện lớn, GPU và nghiên cứu cung cấp kiến thức, ví dụ tính toán và hướng thực nghiệm. Muốn làm chuyên sâu cần thực hành thêm trên dữ liệu và hạ tầng phù hợp. Đối chiếu API với phiên bản đang dùng trước khi áp dụng.

Tài liệu và dữ liệu minh họa được biên soạn với hỗ trợ của AI. Nguồn đọc sâu nằm cuối mỗi bài. Nếu thấy một phép tính sai hoặc ví dụ khó tái hiện, hãy [báo lỗi](https://github.com/lehoangnnx/ai-engineering/issues/new/choose) kèm phản ví dụ hoặc [đọc cách đóng góp](CONTRIBUTING.md). Không đăng dữ liệu riêng tư vào issue.

**Mốc biên soạn và khảo sát** · 01/01/2027
