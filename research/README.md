# Đọc yêu cầu tuyển dụng AI qua 35 JD

[Trang chủ](../README.md) · [Bảng dữ liệu 35 JD](jobs.csv) · [Kho học liệu GitHub](repositories.md) · [Chọn nhánh học](../paths/README.md)

**Mốc khảo sát 01/01/2027.** Mỗi tin là một ví dụ về công việc, không phải cam kết tin còn nhận hồ sơ. Bản dịch của cùng mã tuyển dụng chỉ tính một lần. Các vai trò khác nhau của cùng công ty được giữ riêng. Không dùng số liệu dưới đây để suy ra xác suất có việc, lương hoặc tỷ trọng toàn ngành.

**Mẫu chuyên sâu mới** · [6 JD về Agent và Harness Engineering](../agents/jobs-and-code.md) được phân tích riêng cùng 6 repo triển khai. [7 ca sản phẩm](../agents/field-cases.md) và [5 ca coding](../agents/coding-cases.md) giải thích các lỗi thực tế đằng sau những kỹ năng này.

## Cách đọc nhanh

- **Nếu đã làm backend**, đối chiếu #01 với #10 trước. GreenNode mô tả một vị trí có khoảng 70% công việc là xây nền tảng phần mềm và 30% liên quan tới AI/agent. JD khác của cùng công ty yêu cầu 4+ năm AI/ML cho senior. Đây là hai đường tuyển khác nhau.
- **Nếu chỉ có project cá nhân**, đọc #09 và #15. Hãy phân biệt bằng chứng sử dụng API cá nhân với mốc đã đưa tính năng tới người dùng thật. #04 và #06 đề nghị xem sản phẩm hoặc dự án.
- **Nếu thích làm sản phẩm**, so #17 với #28 và #30. Kỹ sư cần chứng minh chất lượng cùng tác động lên người dùng. Hướng data/eval cần rubric, chất lượng nhãn và khả năng thiết kế thực nghiệm.
- **Nếu thích hệ thống**, so #14, #20 và #33. Rollback một hệ thống AI, vận hành GPU và xây nền tảng chấm model dùng chung một phần kỹ năng nhưng cần ba bài kiểm tra khác nhau.
- **Khi ứng tuyển từ Việt Nam**, #03, #05 và #06 ghi rõ chấp nhận Việt Nam ở thời điểm quan sát. #31 remote nhưng cần ở Singapore. #18 cần xác nhận quốc gia và khung giờ. Đọc cả điều kiện học vấn, kinh nghiệm được tính và ngôn ngữ.
- **Nhánh nghiên cứu** như #34 cần kinh nghiệm nghiên cứu ML thực tế. Một demo trên dữ liệu nhỏ là bước đầu để đặt giả thuyết và luyện tái lập kết quả. Nó chưa cho thấy khả năng vận hành cụm GPU.

## Phương pháp

Tìm theo nhóm từ khóa AI Software Engineer, LLM, backend, applied, agent, retrieval, platform, data, ML, evaluation, research và risk. Ưu tiên JD do công ty đăng hoặc hệ thống tuyển dụng của họ. Có 12 tin mục tiêu chọn vì liên quan trực tiếp đến backend AI, ứng dụng LLM và agent ở Việt Nam. 10 tin đối chiếu ban đầu (#13–22) và 13 tin mở rộng (#23–35) giúp thấy ranh giới nghề nghiệp. **Chỉ 12 tin đầu được mã hóa kỹ năng** để không trộn các nhóm nghề khác nhau hoặc thay đổi mẫu giữa chừng. Không lấy mẫu ngẫu nhiên. Tần suất agent và RAG cao một phần do cách tìm tin.

R = yêu cầu rõ, L = một lựa chọn trong nhóm, V = nhiệm vụ hoặc phạm vi, + = ưu tiên, – = chưa thấy trong tin. Nếu cùng kỹ năng xuất hiện nhiều nơi, ưu tiên R, rồi L, rồi V, rồi +. Ví dụ, biết dùng MCP và từng triển khai MCP server production không phải cùng ngưỡng. Eval tính đánh giá đầu ra model, agent hoặc truy xuất, không tính kiểm thử ứng dụng chung. Mã hóa bằng đọc thủ công, có yếu tố phán đoán. CSV để trống phần kỹ năng ở tin đối chiếu.

| Kỹ năng | R | L | V | + | Có nhắc / 12 |
|---|---:|---:|---:|---:|---:|
| Python | 6 | 4 | 0 | 1 | 11/12 |
| Agent | 7 | 4 | 1 | 0 | 12/12 |
| RAG | 7 | 3 | 1 | 1 | 12/12 |
| Eval | 6 | 0 | 4 | 0 | 10/12 |
| Cost | 1 | 0 | 8 | 0 | 9/12 |
| Observability | 3 | 0 | 7 | 1 | 11/12 |
| MCP | 1 | 0 | 2 | 2 | 5/12 |
| Fine-tuning | 2 | 0 | 1 | 1 | 4/12 |

**Diễn giải.** Python là lựa chọn thuận tiện cho các bài thực hành. 6 JD yêu cầu rõ, 4 cho phép lựa chọn và 1 ưu tiên. Chỉ 2 yêu cầu rõ fine-tuning. Có thể học đánh giá, truy xuất và tích hợp trước khi đầu tư vào huấn luyện, trừ khi JD nhắm tới đòi hỏi kinh nghiệm huấn luyện ngay từ đầu.

| Mã | Công ty | Python | Agent | RAG | Eval | Cost | Observability | MCP | Fine-tuning |
|---|---|---|---|---|---|---|---|---|---|
| 01 | GreenNode | L | R | L | - | - | R | R | - |
| 02 | EPAM | R | R | R | R | V | V | - | - |
| 03 | Beyondsoft | R | L | R | V | V | R | - | V |
| 04 | SOZO | L | R | + | R | V | - | V | - |
| 05 | BJAK | + | L | L | R | R | V | - | - |
| 06 | VietAI | - | V | V | V | - | V | - | - |
| 07 | HomeNest Software | R | R | R | V | V | V | + | - |
| 08 | MB | L | R | R | - | V | + | - | - |
| 09 | MoMo | R | L | L | R | V | V | - | + |
| 10 | GreenNode | R | R | R | R | V | R | V | - |
| 11 | VIB | L | R | R | R | V | V | + | R |
| 12 | Zalopay | R | L | R | V | - | V | - | R |

## Từ tin tuyển dụng tới bằng chứng

Phần điều kiện và nhiệm vụ là diễn giải JD. Bài tập và chương gợi ý do người biên soạn đề xuất. Trong các bài tập, A là [phân loại ticket](../labs/ticket-triage-evals/README.md), B là [agent phê duyệt](../labs/approval-agent/README.md), C là [tìm chính sách](../labs/policy-rag-vi/README.md). Các tin đánh dấu “chỉ mục” được đọc qua nội dung đã lập chỉ mục của chính trang tuyển dụng. URL có thể hết hạn hoặc đổi nội dung.

## Mục tiêu

### 01 · GreenNode — Senior Software Engineer (Agentic Platform)

TP.HCM · [Nguồn JD](https://career.vng.com.vn/en/job-search/detail/6832-senior-software-engineer-greennode) · chỉ mục · Bài [10](../lessons/10-agents.md) · [11](../lessons/11-protocols.md) · [12](../lessons/12-services.md) · [18](../lessons/18-system-design.md)

Đòi hỏi bằng cử nhân trở lên. Coi trọng kinh nghiệm backend production hơn số năm. JD chia khoảng 70% platform và 30% AI. Java, Go hoặc Python, SQL và MongoDB, broker, REST, phân quyền, Docker, CI/CD, tracing. Hiểu vòng lặp agent, MCP và A2A. Đã viết MCP server, xây sandbox, vận hành Kubernetes và nói tiếng Anh là lợi thế.

**Bằng chứng gợi ý** · Dùng B để kể về cô lập tenant, lưu trạng thái, phục hồi và audit. Đối chiếu điều kiện bằng cấp trước khi nộp.

### 02 · EPAM — AI Engineer (LLM)

TP.HCM · Hybrid · [Nguồn JD](https://careers.epam.com/en/vacancy/ai-engineer-llm-blt4i4hdf4z0f1vvp3w_en) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [08](../lessons/08-retrieval.md) · [09](../lessons/09-evaluation.md) · [10](../lessons/10-agents.md) · [12](../lessons/12-services.md)

Không ghi số năm trong JD. Cần làm thực tế với Python async và FastAPI. Trợ lý ra quyết định bán lẻ. Tích hợp API model, LangChain hoặc LangGraph, tool có schema và xác nhận, checkpoint, RAG có nguồn và đánh giá được. Bảo vệ truy cập, giao tiếp với nghiệp vụ. Công việc đo mức độ bám nguồn, an toàn, độ trễ và chi phí. Không có danh sách ưu tiên riêng.

**Bằng chứng gợi ý** · Kết hợp B và C. Nêu ví dụ sản phẩm bán lẻ và chỉ ra hành vi khi mất kết nối giữa chừng.

### 03 · Beyondsoft — AI Engineer

Remote · VN / MY / JP · [Nguồn JD](https://jobs.ashbyhq.com/beyondsoft/7f7b9642-2a38-4526-9be6-cb5373290d36) · chỉ mục · Bài [08](../lessons/08-retrieval.md) · [10](../lessons/10-agents.md) · [12](../lessons/12-services.md) · [13](../lessons/13-mlops.md)

4+ năm SWE, backend hoặc AI/ML. Bằng liên quan hoặc kinh nghiệm tương đương. Cần nghe nói và viết tiếng Anh tốt. Python và API, distributed systems, DB, bảo mật, tích hợp LLM, RAG, cloud, Docker, K8s và CI/CD. Làm workflow, hybrid search, rerank, đánh giá và kiểm soát quyền. Rất ưu tiên tiếng Quan Thoại. LangGraph, Go, queue và LoRA là điểm cộng. Tiêu đề địa điểm ghi Kuala Lumpur, phần mô tả cho phép Việt Nam.

**Bằng chứng gợi ý** · Dùng B và C cùng một bản thiết kế triển khai cloud. Xác nhận lại đơn vị ký hợp đồng tại Việt Nam.

### 04 · SOZO — Applied AI Engineer (LLM / Agents)

TP.HCM · [Nguồn JD](https://careers.sozoplatform.com/en/jobs/applied-ai-engineer-llm-agents/) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [09](../lessons/09-evaluation.md) · [10](../lessons/10-agents.md) · [14](../lessons/14-observability.md)

Mid. 2+ năm lập trình, gồm ít nhất 1 năm đưa sản phẩm LLM vào sử dụng thật. Cao đẳng trở lên. Hạn ghi 31/01/2027. TypeScript hoặc Python, API, tool use, structured outputs, đánh giá và xử lý lỗi model. Làm agent nhiều bước, kiểm trích dẫn, replay, routing, quota và fallback. RAG, triển khai agent hoặc MCP server, kiến thức marketing là điểm cộng. Họ đề nghị gửi GitHub hay sản phẩm, kèm số đo nếu có.

**Bằng chứng gợi ý** · Gửi A hoặc B kèm ba lỗi thực tế của demo và cách sửa. Tách số năm ship LLM khỏi tổng thâm niên.

### 05 · BJAK — Applied AI Engineer – AI Finance Agent

Remote · Việt Nam · [Nguồn JD](https://jobs.ashbyhq.com/bjakcareer/51e8420b-bdc3-4ce2-996d-f4216e0e4ce8/) · chỉ mục · Bài [04](../lessons/04-ml.md) · [09](../lessons/09-evaluation.md) · [10](../lessons/10-agents.md) · [15](../lessons/15-safety.md)

Phải ở Việt Nam và giao tiếp tiếng Anh tốt. Không thấy mốc số năm hay bằng cấp. Nền tảng kỹ thuật phần mềm, tích hợp AI vào vận hành, hiểu eval, độ trễ, chi phí, riêng tư và fallback. Biết chọn giữa luật, mô hình và người duyệt. Ưu tiên Python/backend, fintech, bảo hiểm, hỗ trợ khách hàng hoặc CRM. Có bài thực hành.

**Bằng chứng gợi ý** · Dùng A và B. Thuyết trình bằng tiếng Anh khi nào hệ thống dừng để người phụ trách quyết định.

### 06 · VietAI — Applied AI Engineer — LLM & Agentic Systems

Remote · Việt Nam · [Nguồn JD](https://vietai.edu.vn/applied-ai-engineer-llm-agentic-systems/) · trang gốc · Bài [08](../lessons/08-retrieval.md) · [09](../lessons/09-evaluation.md) · [14](../lessons/14-observability.md) · [15](../lessons/15-safety.md)

Không ghi mốc số năm. Cập nhật 14/10/2026. Xây agent và RAG cho giáo dục, làm từ nguyên mẫu tới production. Thiết kế eval, observability và guardrails cùng nhóm sản phẩm và chuyên gia giáo dục. Tin ngắn, không nêu công nghệ bắt buộc riêng. Yêu cầu CV kèm dự án tiêu biểu.

**Bằng chứng gợi ý** · Đưa C lên đầu. Đổi 2–3 tài liệu mẫu sang nội quy khóa học nếu muốn làm bản riêng cho giáo dục.

### 07 · HomeNest Software — AI Engineer

TP.HCM · [Nguồn JD](https://homenest.com.vn/tuyen-dung/ai-engineer) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [08](../lessons/08-retrieval.md) · [10](../lessons/10-agents.md) · [12](../lessons/12-services.md)

Từ 1 năm AI/ML, GenAI hoặc SWE, đã trực tiếp xây ứng dụng LLM. Đọc tài liệu tiếng Anh. Hạn ghi 31/12/2027. Python, LLM API, RAG, vector search, tool calling, prompt, output có cấu trúc. REST, SQL, Git, Docker, CI/CD. Công việc gồm đánh giá và theo dõi hệ thống. MCP, multi-agent, hybrid search, rerank, dịch vụ cloud và kinh nghiệm observability là điểm cộng.

**Bằng chứng gợi ý** · A và C giải thích lựa chọn model bằng số liệu. B cho thấy cách kết nối quy trình doanh nghiệp.

### 08 · MB — AI Software Engineer (Backend & AI Agents)

Hà Nội · [Nguồn JD](https://careers.mbbank.com.vn/viec-lam/ai-software-engineer-python-go-c-c-backend-ai-agents-trung-tam-ai-khoi-cong-nghe-69b42be55d7ed2759681786a) · chỉ mục · Bài [08](../lessons/08-retrieval.md) · [10](../lessons/10-agents.md) · [12](../lessons/12-services.md) · [18](../lessons/18-system-design.md)

Yêu cầu tốt nghiệp đại học trở lên và có kinh nghiệm backend thực tế. Hạn ghi 08/01/2027, có thể kết thúc sớm. Microservices, REST/gRPC, PostgreSQL hoặc MongoDB, Git, Docker, Kubernetes. Ưu tiên Python, Go, C/C++. Kinh nghiệm agent, function calling, RAG, vector DB, memory và planning. Ưu tiên domain tài chính, guardrails, monitoring và tối ưu chi phí. Có hướng dẫn nộp theo mẫu riêng.

**Bằng chứng gợi ý** · JD mẫu rõ cho hướng backend AI. Dùng B, C và kiểm tra điều kiện học vấn, địa điểm.

### 09 · MoMo — AI Engineer I / AI Engineer II — Moni

TP.HCM · [Nguồn JD](https://momo.careers/jobs/ai-engineer-i-ai-engineer-ii-19418) · chỉ mục · Bài [06](../lessons/06-transformers.md) · [08](../lessons/08-retrieval.md) · [09](../lessons/09-evaluation.md) · [14](../lessons/14-observability.md)

I từ 0–2 năm, II từ 2–4 năm gồm ít nhất 1 năm ship AI cho người dùng. Chấp nhận nền tảng thực tế tương đương. Tiếng Anh đọc và viết. Python, transformer, tokenization, embedding, API, framework RAG hoặc agent. Cần tự kiểm chứng kết quả. Việc gồm eval hồi quy, rerank, tool calls, theo dõi token và xử lý dữ liệu nhạy cảm. Tuning có kết quả đo, đa phương thức, NLP tiếng Việt, nguồn mở hoặc viết kỹ thuật là điểm cộng.

**Bằng chứng gợi ý** · Dùng làm chuẩn đánh giá A và C. Cấp II cần có tính năng chạy thật. Hãy cân nhắc cấp bậc trước khi nộp.

### 10 · GreenNode — Senior AI Engineer

TP.HCM · [Nguồn JD](https://career.vng.com.vn/tim-kiem-viec-lam/chi-tiet/6880-ai-engineer-greennode-vi) · trang gốc · Bài [08](../lessons/08-retrieval.md) · [09](../lessons/09-evaluation.md) · [14](../lessons/14-observability.md) · [17](../lessons/17-inference.md)

Middle từ 2 năm, Senior 4+ năm AI/ML, trong đó 1–2 năm trực tiếp với LLM. Cần đọc paper tiếng Anh. Python, function calling, context, vector DB, BM25, hybrid, cross-encoder, API production và tracing. Thiết kế benchmark, đo độ bám nguồn, precision/recall, latency và chi phí. Cho phép tự xây agent. MCP thuộc nhóm chuẩn cần theo dõi. Biểu mẫu có chỗ điền GitHub.

**Bằng chứng gợi ý** · Nâng cấp C bằng reranker, phân tích lỗi và thử loại từng thành phần. Đối chiếu thâm niên AI riêng.

### 11 · VIB — Senior AI Engineer

TP.HCM · [Nguồn JD](https://careers.vib.com.vn/careers/job/35064) · trang gốc · Bài [08](../lessons/08-retrieval.md) · [10](../lessons/10-agents.md) · [15](../lessons/15-safety.md) · [16](../lessons/16-finetuning.md) · [17](../lessons/17-inference.md)

Đã đưa AI Platform hoặc Assistant vào vận hành. Không thấy mốc năm. Hạn ghi 31/01/2027. Python hoặc TypeScript, RAG, workflow phê duyệt, bảo mật, eval, cloud, CI/CD. Có kinh nghiệm SLM, LoRA/QLoRA, quantization và serving. MCP, multi-agent, quan sát LLM, routing, caching, kinh nghiệm ngân hàng là điểm cộng.

**Bằng chứng gợi ý** · B và C chỉ bao phủ một phần. Cần bổ sung thử nghiệm SLM và kinh nghiệm vận hành thật.

### 12 · Zalopay — AI Engineer

TP.HCM · [Nguồn JD](https://career.vng.com.vn/en/job-search/detail/6737-ai-engineer-zalopay) · chỉ mục · Bài [02](../lessons/02-data.md) · [04](../lessons/04-ml.md) · [10](../lessons/10-agents.md) · [16](../lessons/16-finetuning.md)

Cần kinh nghiệm AI/ML engineering, huấn luyện ML và fine-tune LLM. Không thấy mốc năm cụ thể. Python, xử lý và gán nhãn dữ liệu, backend API, ứng dụng LLM, hiểu RAG. Cần ít nhất một trong agent, search hay recommendation. Nhiệm vụ gồm đánh giá và người kiểm tra. Full-stack, fintech, monitoring, thí nghiệm A/B, mentoring là lợi thế.

**Bằng chứng gợi ý** · Nếu nhắm vị trí này, bổ sung dự án ML huấn luyện có baseline và tập kiểm tra riêng. Ba demo chưa đủ thay kinh nghiệm đó.

## Đối chiếu

### 13 · NewEra — AI Evaluation Engineer

TP.HCM · Tại văn phòng · [Nguồn JD](https://careers.newera.inc/careers/ai-evaluation-engineer) · trang gốc · Bài [03](../lessons/03-math.md) · [04](../lessons/04-ml.md) · [09](../lessons/09-evaluation.md) · [15](../lessons/15-safety.md)

Senior. 4+ năm SWE, QA automation, data science, ML hoặc applied AI, có thực hành test hoặc eval. Python, thống kê và lấy mẫu, dữ liệu gán nhãn, rubric, hồi quy, ngưỡng phát hành, phân loại lỗi và tiếng Anh. Hiệu chỉnh LLM judge bằng người chấm, so sánh cặp, đo RAG và CI/CD là điểm cộng.

**Bằng chứng gợi ý** · A và C. Cho hai người chấm độc lập một nhóm mẫu và công bố các ca bất đồng khi có người tham gia.

### 14 · NewEra — MLOps / AI Platform Engineer

TP.HCM · Tại văn phòng · [Nguồn JD](https://careers.newera.inc/careers/mlops-ai-platform-engineer) · trang gốc · Bài [12](../lessons/12-services.md) · [13](../lessons/13-mlops.md) · [14](../lessons/14-observability.md) · [17](../lessons/17-inference.md)

Senior. 5+ năm platform, DevOps/SRE, backend, ML hoặc tương đương. Cần tiếng Anh làm việc. Cloud, container, IaC, CI/CD, monitoring, incident response, model serving hoặc triển khai AI. Xây luồng versioning và rollback. Kubernetes, Terraform, registry, OpenTelemetry, vận hành GPU hoặc gateway là điểm cộng.

**Bằng chứng gợi ý** · Mở rộng B bằng một lần rollback có log, cách phát hiện và thời gian phục hồi.

### 15 · VNGGames — AI Engineer — Automation

TP.HCM · [Nguồn JD](https://career.vng.com.vn/job-search/detail/6684-ai-engineer-vnggames) · chỉ mục · Bài [01](../lessons/01-python.md) · [07](../lessons/07-llm-apis.md) · [10](../lessons/10-agents.md)

1–2 năm AI/ML và bằng chuyên ngành liên quan. Python, tích hợp LLM API, prompt, tự động hóa nội bộ, trợ lý lập trình. Chấp nhận project cá nhân làm bằng chứng thực hành API. Git, Agile và tìm hiểu thêm ML/NLP là điểm cộng.

**Bằng chứng gợi ý** · Dùng A để trình bày tự động phân loại việc. Không đánh đồng project cá nhân với số năm yêu cầu.

### 16 · Temus — Full Stack AI Engineer I Vietnam

Việt Nam · Nhóm Singapore · [Nguồn JD](https://job-boards.greenhouse.io/temus/jobs/5421659008) · trang gốc · Bài [01](../lessons/01-python.md) · [07](../lessons/07-llm-apis.md) · [12](../lessons/12-services.md) · [13](../lessons/13-mlops.md)

Ghi 3–7 năm kinh nghiệm liên quan, 3+ năm làm CI/CD, container, IaC và kiểm thử. Cần tiếng Anh. Chưa ghi rõ remote. Backend và JS framework, data model, GenAI trong sản phẩm, cloud/IAM, API, ứng dụng full-stack production và phối hợp khách hàng. Chứng chỉ cloud và kinh nghiệm trong các lĩnh vực quản lý chặt là điểm cộng.

**Bằng chứng gợi ý** · Thêm một màn hình xem và duyệt đề xuất cho B, kèm test đầu cuối và sơ đồ triển khai.

### 17 · Garena — AI Product Engineer

Singapore · [Nguồn JD](https://careers.garena.vn/global/careers/J02145135) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [09](../lessons/09-evaluation.md) · [10](../lessons/10-agents.md) · [18](../lessons/18-system-design.md)

3+ năm engineering, từng làm sản phẩm từ số 0 đến khi có người dùng. Sở hữu backend và chỉ số sản phẩm, queue, incident, eval và fallback. Biết so prompt với tuning, RAG với context dài và tự động hóa với duyệt tay. Cần phối hợp sản phẩm và nghiệp vụ. Dùng để tham khảo chuẩn quốc tế.

**Bằng chứng gợi ý** · Đo thời gian thao tác và số bước của cùng một tác vụ, nêu rõ thử nghiệm mô phỏng hay người thật.

### 18 · Bolt.new — Senior Applied AI Engineer

Remote · Cần xác nhận VN · [Nguồn JD](https://job-boards.greenhouse.io/stackblitz/jobs/4005254009) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [09](../lessons/09-evaluation.md) · [10](../lessons/10-agents.md) · [14](../lessons/14-observability.md)

Không yêu cầu bằng đại học. Đòi hỏi agent đã phục vụ hàng nghìn người dùng, tiếng Anh và khung 07–10 giờ Pacific. Coding agent dài hạn, nén context, routing, công cụ có giới hạn, eval harness, benchmark chất lượng, chi phí và độ trễ. ML, nguồn mở, khả năng đọc và triển khai paper là điểm cộng. Không mặc định nhận tại VN.

**Bằng chứng gợi ý** · Dùng làm chuẩn senior. Số người dùng hệ thống SaaS không tự động là người dùng agent.

### 19 · OpenAI — Forward Deployed Engineer

Singapore · Hybrid · [Nguồn JD](https://openai.com/careers/forward-deployed-engineer-singapore-singapore/) · trang gốc · Bài [09](../lessons/09-evaluation.md) · [12](../lessons/12-services.md) · [14](../lessons/14-observability.md) · [18](../lessons/18-system-design.md)

Kỳ vọng 5+ năm kỹ thuật có làm trực tiếp với khách hàng. Văn phòng 3 ngày/tuần, công tác khoảng 50%. Khảo sát nghiệp vụ, định phạm vi, viết full-stack, đưa LLM vào triển khai và đo adoption cùng hiệu quả quy trình. Có hỗ trợ chuyển nơi ở. JD dùng để đối chiếu vai trò hướng khách hàng.

**Bằng chứng gợi ý** · Kèm video B, một tài liệu bàn giao cho operator và kế hoạch đo mức sử dụng thật.

### 20 · MoMo — Senior AI Engineer, Inference

TP.HCM · [Nguồn JD](https://momo.careers/jobs/ai-agent-engineer-ii-16905) · trang gốc · Bài [12](../lessons/12-services.md) · [14](../lessons/14-observability.md) · [17](../lessons/17-inference.md)

4+ năm backend hoặc AI systems, bằng cử nhân chuyên ngành liên quan, thực chiến GPU inference. Python streaming API, scheduling, vLLM/SGLang/Triton, GPU, batching, KV cache, phân mảnh và vận hành phân tán. JD tách biệt theo chuyên môn serving. Chưa có căn cứ coi kinh nghiệm gọi API là đủ.

**Bằng chứng gợi ý** · Nhánh riêng. Đo time to first token, tokens/giây, bộ nhớ và p95 theo mức đồng thời trên phần cứng xác định.

### 21 · VNGGames — Senior Machine Learning Engineer (Production Focus)

TP.HCM · [Nguồn JD](https://career.vng.com.vn/tim-kiem-viec-lam/chi-tiet/6475-machine-learning-engineer-production-focus-vnggames-vi?isShowForm=1) · chỉ mục · Bài [02](../lessons/02-data.md) · [04](../lessons/04-ml.md) · [13](../lessons/13-mlops.md) · [14](../lessons/14-observability.md)

4+ năm vai trò tương tự, bằng liên quan hoặc tương đương. Thống kê, kiểm định, Python, SQL, thư viện ML, pipeline phân tán, retraining, drift và phục vụ dự đoán độ trễ thấp. Go là điểm cộng. Cần tự phụ trách một dự án.

**Bằng chứng gợi ý** · Nhánh riêng. Học chia dữ liệu theo thời gian, tránh rò rỉ đặc trưng và theo dõi drift.

### 22 · Nexlab — Intern AI Software Engineer

TP.HCM · Tại văn phòng · [Nguồn JD](https://www.nexlab.tech/jobs/intern-ai-software-engineer) · trang gốc · Bài [01](../lessons/01-python.md) · [07](../lessons/07-llm-apis.md) · [12](../lessons/12-services.md)

Đang học hoặc đã tốt nghiệp ngành liên quan. Đây là tin thực tập. Frontend JS/TS, framework web, phát triển dựa vào đặc tả, Git, Docker, CI/CD, AI API cơ bản và công cụ AI hỗ trợ lập trình. Backend, cloud, UI libraries và tài liệu quyết định kiến trúc là lợi thế.

**Bằng chứng gợi ý** · Ví dụ cho việc đọc phần trách nhiệm trước khi lọc bằng chức danh. Không dùng làm chuẩn senior.

## Mở rộng

### 23 · EPAM — AI Engineer — LLMOps

TP.HCM · Hybrid · [Nguồn JD](https://careers.epam.com/en/vacancy/ai-engineer-bltz90n8so95hn4sac9_en) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [09](../lessons/09-evaluation.md) · [13](../lessons/13-mlops.md) · [14](../lessons/14-observability.md)

Bằng liên quan hoặc kinh nghiệm tương đương. Python production, API, async, CI/CD. Multi-agent, quản trị độ mới và quyền nguồn dữ liệu. Thử prompt, RAG hay PEFT, đo offline lẫn online, theo dõi sự cố.

**Bằng chứng gợi ý** · So hai phiên bản chỉ khác một yếu tố. Chạy lại trên slice dữ liệu cũ và mới.

### 24 · Bosch Vietnam — R&D AI Engineer (focus AI Agent)

Việt Nam · [Nguồn JD](https://jobs.smartrecruiters.com/BoschGroup/744000116325994--r-d-ai-engineer) · trang gốc · Bài [04](../lessons/04-ml.md) · [05](../lessons/05-deep-learning.md) · [13](../lessons/13-mlops.md) · [19](../lessons/19-multimodal.md)

Từ 2 năm AI/ML, computer vision hoặc data science. Python, mô hình đã triển khai, kinh nghiệm thị giác máy tính. Kết hợp ML/DL, thị giác, NLP, ứng dụng LLM và MLOps, giao tiếp nhóm quốc tế.

**Bằng chứng gợi ý** · Lập báo cáo lỗi OCR theo loại ảnh, rồi đo tác động lên tác vụ sau OCR.

### 25 · WorldQuant — NLP Data Engineer

Hà Nội / TP.HCM · [Nguồn JD](https://job-boards.greenhouse.io/worldquant/jobs/4653495006) · trang gốc · Bài [02](../lessons/02-data.md) · [06](../lessons/06-transformers.md) · [07](../lessons/07-llm-apis.md) · [12](../lessons/12-services.md)

Bằng đại học liên quan, 3 năm viết Python cho phần mềm có khả năng mở rộng, Linux và data pipelines. Xử lý văn bản, vận hành pipeline suy luận và tách dữ liệu có cấu trúc bằng LLM.

**Bằng chứng gợi ý** · Phiên bản hóa bộ tài liệu, tách schema, giữ từng span bằng chứng và đo sai số từng trường.

### 26 · Temus — GCP Data Engineer I Vietnam (12 mths contract)

Việt Nam · [Nguồn JD](https://job-boards.greenhouse.io/temus/jobs/5191879008) · trang gốc · Bài [02](../lessons/02-data.md) · [12](../lessons/12-services.md) · [13](../lessons/13-mlops.md)

Ghi 3–7 năm liên quan và 3+ năm với serverless, CI/CD, container, IaC và kiểm thử. Python, SQL, ETL/ELT, mô hình dữ liệu, hệ sinh thái GCP và pipeline cho ML.

**Bằng chứng gợi ý** · Viết pipeline chạy lại cùng ngày không nhân bản hàng. Mô phỏng sự kiện tới trễ.

### 27 · NewEra — Senior Data Engineer

TP.HCM · [Nguồn JD](https://careers.newera.inc/careers/senior-data-engineer) · trang gốc · Bài [02](../lessons/02-data.md) · [13](../lessons/13-mlops.md) · [14](../lessons/14-observability.md)

5+ năm data engineering, backend/data platform hay liên quan. SQL và Python hoặc ngôn ngữ tương đương. Thiết kế warehouse/lakehouse, orchestration, xử lý phân tán, kiểm soát chất lượng, giám sát và khắc phục sự cố.

**Bằng chứng gợi ý** · Gắn lineage và watermark cho batch lỗi. Thử nạp lại từ phiên bản gốc.

### 28 · VietAI — AI Product Engineer — Education

Hà Nội · Hybrid · [Nguồn JD](https://vietai.edu.vn/ai-product-engineer-education/) · trang gốc · Bài [07](../lessons/07-llm-apis.md) · [09](../lessons/09-evaluation.md) · [15](../lessons/15-safety.md)

Mô tả ngắn, không nêu thâm niên. Yêu cầu CV và dự án tiêu biểu. Đưa LLM vào học tập, dùng phản hồi đo được, guardrails, eval và observability.

**Bằng chứng gợi ý** · So chất lượng gợi ý với tỷ lệ tự giải được một câu chuyển giao mới.

### 29 · NewEra — Head of Applied AI

TP.HCM · [Nguồn JD](https://careers.newera.inc/careers/head-of-applied-ai) · trang gốc · Bài [09](../lessons/09-evaluation.md) · [14](../lessons/14-observability.md) · [15](../lessons/15-safety.md) · [18](../lessons/18-system-design.md)

8+ năm ngành kỹ thuật liên quan và kinh nghiệm trực tiếp đưa giải pháp AI vào vận hành. Chọn bài toán theo giá trị và rủi ro, đặt chuẩn cho đánh giá, chi phí, độ ổn định, phối hợp nhóm.

**Bằng chứng gợi ý** · Trình bày quyết định đầu tư cho hai use case cùng ngân sách, nêu điều kiện dừng.

### 30 · Garena — AI Model Product Manager (Data & Evaluation)

Singapore · [Nguồn JD](https://careers.garena.vn/global/careers/J02223648) · trang gốc · Bài [02](../lessons/02-data.md) · [09](../lessons/09-evaluation.md) · [20](../lessons/20-research.md)

Cử nhân trở lên trong ngành liên quan. Python, hiểu SFT, preference alignment và RL. Tổ chức dữ liệu huấn luyện, quy trình gán nhãn, đánh giá tự động và bởi người, kiểm tra A/B.

**Bằng chứng gợi ý** · Thiết kế rubric và vòng xử lý bất đồng giữa hai người chấm.

### 31 · Arize AI — Forward Deployed Engineer, APJ

Singapore · Remote tại địa bàn · [Nguồn JD](https://job-boards.greenhouse.io/arizeai/jobs/5993317004) · trang gốc · Bài [09](../lessons/09-evaluation.md) · [12](../lessons/12-services.md) · [14](../lessons/14-observability.md) · [18](../lessons/18-system-design.md)

2–5 năm làm phần mềm, thành thạo ít nhất 2 trong Python, Java và TypeScript. Phải ở khu vực Singapore. MLOps hoặc ứng dụng GenAI production, cloud, container, làm trực tiếp với đội kỹ thuật khách hàng.

**Bằng chứng gợi ý** · Tạo playbook điều tra một ticket sai từ trace đến bản sửa và bàn giao cho khách.

### 32 · Glean — Machine Learning Engineer, Search Quality

California · Hybrid · [Nguồn JD](https://job-boards.greenhouse.io/gleanwork/jobs/4006735005) · trang gốc · Bài [04](../lessons/04-ml.md) · [08](../lessons/08-retrieval.md) · [09](../lessons/09-evaluation.md)

2+ năm làm ML, Applied AI hoặc SWE có trách nhiệm đáng kể về ML, kinh nghiệm hệ thống lớn liên quan. Tích hợp tìm kiếm và LLM, chất lượng search, recommendation hoặc NLP, kỹ năng lập trình.

**Bằng chứng gợi ý** · So BM25, dense và hybrid trên truy vấn tiếng Việt có nhiều tài liệu đúng.

### 33 · OpenAI — Software Engineer, Implicit Signals

San Francisco · [Nguồn JD](https://openai.com/careers/software-engineer-implicit-signals-san-francisco/) · trang gốc · Bài [09](../lessons/09-evaluation.md) · [12](../lessons/12-services.md) · [13](../lessons/13-mlops.md) · [14](../lessons/14-observability.md)

Kinh nghiệm hệ thống phân tán hoặc dịch vụ ở quy mô lớn. API, concurrency, caching và phục hồi lỗi. Xây nền tảng chạy classifier và evaluation qua các pipeline offline và online cho nhóm nghiên cứu.

**Bằng chứng gợi ý** · Làm hàng đợi chấm song song có giới hạn và tái chạy từng phiên bản dataset.

### 34 · Anthropic — Research Engineer, Machine Learning (Reinforcement Learning)

San Francisco / New York · [Nguồn JD](https://job-boards.greenhouse.io/anthropic/jobs/4613568008) · trang gốc · Bài [05](../lessons/05-deep-learning.md) · [06](../lessons/06-transformers.md) · [17](../lessons/17-inference.md) · [20](../lessons/20-research.md)

Python, lập trình đồng thời, framework ML và kinh nghiệm nghiên cứu ML trong ngành. Chấp nhận nền tảng tương đương bằng cấp nêu trong tin. Hệ thống training phân tán, môi trường RL, phương pháp đánh giá và tối ưu hiệu năng.

**Bằng chứng gợi ý** · Tái lập một kết quả nhỏ, chạy nhiều seed, lưu cấu hình và phân tích phương sai.

### 35 · Trust Bank — Model and AI Risk Management Lead

Singapore · [Nguồn JD](https://job-boards.greenhouse.io/trustbank/jobs/8244613003) · trang gốc · Bài [04](../lessons/04-ml.md) · [09](../lessons/09-evaluation.md) · [13](../lessons/13-mlops.md) · [15](../lessons/15-safety.md)

10+ năm trong rủi ro, thẩm định hoặc xây dựng mô hình tài chính/ngân hàng. Yêu cầu bằng định lượng liên quan. Quản lý danh mục mô hình, đánh giá độc lập, bias, công bằng, giải thích và giới hạn sử dụng AI.

**Bằng chứng gợi ý** · Viết model card có nhóm bị ảnh hưởng, giới hạn, người chịu trách nhiệm và cách xử lý khi vượt ngưỡng.
