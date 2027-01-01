# Lộ trình học từ nền tảng đến chuyên sâu

[Bản đồ 57 bài và 7 hệ thống doanh nghiệp](master/README.md) · [Thực hành có bộ chấm](../projects/systems/README.md)

**Đã làm xong các dự án D1–D7?** [Học kiến trúc vận hành K1–K4](../projects/architecture/README.md).

**[Bắt đầu khóa học · 01 · Python và kiểm thử →](../lessons/01-python.md)** · [Mục lục 40 bài](../practice/map.md)

[Trang chủ](../README.md) · [18 câu xếp điểm xuất phát](../reference/diagnostic.md) · [Tra thuật ngữ](../reference/glossary.md) · [Phân tích JD](../research/README.md)

Các lịch dưới đây chọn bài theo mục tiêu và có thể bỏ qua một số chủ đề. Nếu muốn học đủ 40 bài, cứ theo nút **Bài tiếp theo** trong mỗi bài học. Các tuần là ước lượng theo nhịp 8–10 giờ mỗi tuần. Người chưa từng viết code có thể dành thêm 2–4 tuần cho Python và công cụ dòng lệnh. Kết quả cần có là bài làm có thể giải thích và kiểm tra lại. Thời gian học không phải cam kết đạt một cấp bậc nghề nghiệp.

| Nền tảng | Lộ trình | Đích đến |
|---|---|---|
| Mới học lập trình, chưa học ML | [24 tuần](#full) | Viết chương trình, hiểu cách model học, đo và triển khai một ứng dụng có kiểm soát |
| Đã làm backend hoặc full-stack | [8 tuần](#swe) | Chứng minh năng lực tích hợp AI, đánh giá và xử lý sự cố |
| Muốn làm AI Agents, AI Platform hoặc Coding Harness | [8 tuần chuyên sâu](../agents/README.md) | Hành động có kiểm soát, phục hồi và chấm trạng thái cuối. [Tự xếp điểm](../agents/workbook.md) |
| Đã có RAG hoặc agent chạy thử | [4 tuần](#production) | Tìm lỗi, xây tiêu chí phát hành, quan sát, phục hồi và đối soát |
| Nhắm tới một vị trí cụ thể | [Ma trận chuyên môn](#roles) | Chọn đúng kiến thức và bằng chứng cho JD |

**Chọn một trong hai lịch 8 tuần.** Lịch tổng quát phù hợp nếu bạn đang bù ML, API và đo chất lượng. Nếu bạn đã đọc được JSON, viết test và có nền tảng backend, kiểm tra nhanh các bài [07](../lessons/07-llm-apis.md), [08](../lessons/08-retrieval.md), [09](../lessons/09-evaluation.md) và [10](../lessons/10-agents.md) rồi theo [nhánh agent](../agents/README.md). Có thể dùng hai tuần đầu lịch tổng quát để bù phần còn yếu.

[Bản đồ 40 bài](../practice/map.md) ghi nội dung cần biết trước và một bài nộp cho mỗi chủ đề. [Cách tự học](../practice/README.md) có bộ câu hỏi chạy trên máy và hai bài lập trình tự chấm. Lịch chuyên sâu dùng nhịp riêng 6–8 giờ mỗi tuần, ngoài thời gian làm đồ án.

**Nếu muốn đi sâu vào một công nghệ**, chọn [sáu nhánh có bài thực nghiệm](../deep/README.md). Mỗi nhánh nối một vấn đề đang gặp với kỹ thuật liên quan, điều kiện áp dụng và cách kiểm tra bằng dữ liệu. Chọn theo nhu cầu công việc, không cần học hết sáu nhánh trước khi bắt tay vào dự án.

## Quy trình một tuần

1. **Đọc và dự đoán khoảng 2 giờ.** Trước khi chạy ví dụ, viết ra kết quả kỳ vọng. Với công thức, thay một bộ số nhỏ.
2. **Tự cài đặt khoảng 4 giờ.** Dùng dữ liệu giả. Làm trước khi xem lời giải. Viết ít nhất một test dự kiến thất bại nếu bỏ cơ chế quan trọng.
3. **Đánh giá khoảng 2 giờ.** So baseline cùng dữ liệu, phân tích một ca sai, ghi lại giới hạn. Dùng [mẫu báo cáo](../projects/experiment.md).
4. **Ôn và trình bày khoảng 1 giờ.** Sau 1, 3 và 7 ngày, tự giải lại một phép tính hoặc vẽ lại luồng mà không nhìn bài. Viết bản tóm tắt 100 từ và tập nói 90 giây bằng tiếng Anh nếu hướng đến nhóm quốc tế.

<a id="full"></a>

## Lộ trình đầy đủ · 24 tuần

Mỗi hàng là một sản phẩm cần làm. Nếu chưa qua điều kiện bên phải, thử lại với một ví dụ khác trước khi học tiếp. Đánh dấu trong bản fork hoặc sao chép bảng sang sổ học cá nhân.

| Tuần | Nội dung và tài liệu | Điều kiện tự kiểm tra |
|---|---|---|
| 01 | [Python, CLI, Git](../lessons/01-python.md). Tạo một tệp đếm ticket | Chạy hai đầu vào Unicode tương đương, giải thích vì sao cần chuẩn hóa |
| 02 | [SQL và chất lượng dữ liệu](../lessons/02-data.md). Tự tạo bảng ticket | Tìm được lỗi đếm lặp do join và tách hội thoại không rò rỉ |
| 03 | [Vector, xác suất](../lessons/03-math.md). Tính cosine và xác suất có điều kiện | Giải thích vì sao đổi mẫu số sẽ đổi kết luận |
| 04 | [Gradient và tối ưu](../lessons/03-math.md). Viết một bước cập nhật | Dự đoán được chiều cập nhật khi đổi dấu gradient |
| 05 | [Machine learning](../lessons/04-ml.md). Tạo baseline và bảng nhầm lẫn | Tính tay precision, recall, F1 và giải thích đổi ngưỡng |
| 06 | [Phân loại ticket](../labs/ticket-triage-evals/README.md). Luật và Naive Bayes | Báo cả số bỏ sót lẫn chuyển nhầm. Không dùng test để học từ vựng |
| 07 | [Deep learning](../lessons/05-deep-learning.md). Forward, backward và shape | Tự tính tham số một lớp và so đạo hàm với sai phân |
| 08 | [Mạng XOR](../labs/tiny-neural-net/README.md). So hai seed | Chỉ ra trường hợp gradient đúng nhưng tối ưu chưa tốt |
| 09 | [Transformer](../lessons/06-transformers.md). Tính một hàng attention | Vẽ causal mask và giải thích vì sao không nhìn token tương lai |
| 10 | [API và output](../lessons/07-llm-apis.md). Viết schema và bộ xác thực | Bắt được kiểu sai, trường thừa và output hợp lệ nhưng sai nghĩa |
| 11 | [Model cục bộ](../labs/local-llm/README.md). Dùng fake trước, model thật tùy điều kiện | Phân biệt lỗi request, lỗi cấu trúc và lỗi phân loại |
| 12 | [Retrieval](../lessons/08-retrieval.md). BM25, dense, rerank và RRF | Tính chính xác hai thứ hạng và giải thích cách ghép |
| 13 | [Kho chính sách](../labs/policy-rag-vi/README.md). Chạy so sánh có và không ngưỡng | Không lọt dữ liệu khác tenant, lý giải vì sao vẫn có câu sai |
| 14 | [Evaluation](../lessons/09-evaluation.md). Viết rubric và chọn ngưỡng | Người khác có thể tính lại kết quả từ file dự đoán |
| 15 | [Agent và workflow](../lessons/10-agents.md). Tạo trạng thái dừng | Vẽ ca thiếu thông tin, hết ngân sách và mất phản hồi |
| 16 | [MCP và A2A](../lessons/11-protocols.md). Đặc tả một tool đọc | Tách quyền người dùng, tham số model và input không tin cậy |
| 17 | [Dịch vụ AI](../lessons/12-services.md) và [lab phê duyệt](../labs/approval-agent/README.md) | Chạy A09, chứng minh 2 lần gọi và 1 hiệu ứng, nêu giả định |
| 18 | [MLOps](../lessons/13-mlops.md). Version và rollback | Khôi phục cả model, prompt, cấu hình, policy lẫn index |
| 19 | [Observability](../lessons/14-observability.md). Viết báo cáo vận hành | Tính p95 và chi phí trên tác vụ thành công, kể cả retry |
| 20 | [An toàn](../lessons/15-safety.md). Viết bảng rủi ro và kiểm tra chặn | Mỗi rủi ro quan trọng có biện pháp, test và chủ trách nhiệm |
| 21 | [Fine-tuning](../lessons/16-finetuning.md) và [serving](../lessons/17-inference.md) | Tính số tham số LoRA, bộ nhớ KV và nêu khi nào chưa nên train |
| 22 | [System design](../lessons/18-system-design.md). Mô tả kiến trúc và failure modes | Thuyết trình 10 phút, tính tài nguyên và mô phỏng một sự cố |
| 23 | Chọn [đầu vào đa phương thức](../lessons/19-multimodal.md) hoặc [alignment và nghiên cứu](../lessons/20-research.md) | Có phép tính WER/CER hoặc kiểm tra loss, kèm giới hạn |
| 24 | [Dự án tích hợp](../labs/support-copilot/README.md) và [phỏng vấn](../projects/interviews.md) | Tự thêm tập kiểm tra, báo cáo lỗi, quay demo và bảo vệ thiết kế |

<a id="swe"></a>

## Lộ trình cho software engineer · 8 tuần

Điều kiện đầu vào là tự viết được API có test, query SQL, xử lý exception và đọc log. Dành một buổi bù cho phần còn yếu qua [bài tự kiểm tra](../reference/diagnostic.md). Không bỏ qua toán về xác suất và mẫu số nếu chưa diễn giải được confusion matrix.

| Tuần | Bài | Bài làm |
|---|---|---|
| 1 | [02](../lessons/02-data.md)–[04](../lessons/04-ml.md), [09](../lessons/09-evaluation.md) | [Chấm lại 40 ticket](../labs/ticket-triage-evals/README.md), tính chi phí sai và đổi tỷ trọng của hai loại lỗi |
| 2 | [06](../lessons/06-transformers.md)–[07](../lessons/07-llm-apis.md) | [Tạo adapter](../labs/local-llm/README.md), giữ lại bộ phản hồi để replay offline, so hai prompt trên dev nếu có model |
| 3 | [08](../lessons/08-retrieval.md)–[09](../lessons/09-evaluation.md) | [Truy xuất đúng tenant](../labs/policy-rag-vi/README.md) và thời điểm. So thay đổi tiêu chí từ chối trên tập mới |
| 4 | [10](../lessons/10-agents.md) và [15](../lessons/15-safety.md) | [Đọc A09](../labs/approval-agent/scenarios.json), dự đoán số lần gọi và số lần ghi. Vẽ luồng đề xuất, phê duyệt và kiểm quyền. Viết lại runner từ fixture trước khi đọc lời giải |
| 5 | [11](../lessons/11-protocols.md)–[12](../lessons/12-services.md) | Tạo tool đọc, [thử timeout](../labs/durable-agent/README.md), hết hạn duyệt, sai payload và bản ghi lặp |
| 6 | [13](../lessons/13-mlops.md)–[14](../lessons/14-observability.md) | [Tạo manifest đầy đủ](../labs/trace-evals/manifest.json), chọn SLO và tập dượt rollback sau một ca hồi quy |
| 7 | [17](../lessons/17-inference.md)–[18](../lessons/18-system-design.md) | Ước lượng tài nguyên cho hai mức tải, vẽ kiến trúc và dự tính chi phí mỗi tác vụ |
| 8 | [Dự án tích hợp](../labs/support-copilot/README.md) | Đổi đúng một thành phần, bổ sung ca chưa thấy, xuất báo cáo có số đo, demo 90 giây |

**Có thể nộp hồ sơ khi đã có bằng chứng.** Với backend AI, gắn API, xử lý trùng và phục hồi với một kinh nghiệm vận hành thật. Với Applied AI, bổ sung một thử nghiệm model thật nếu điều kiện cho phép. Đánh dấu rõ phần mô phỏng. Nếu chưa có kinh nghiệm production, tránh mô tả lab như hệ thống đã phục vụ khách hàng.

<a id="production"></a>

## Lộ trình nâng cấp một prototype · 4 tuần

1. **Đo lại.** Thu thập lỗi đã loại dữ liệu nhạy cảm, phân tầng theo loại tác vụ. Tạo bộ gold và ngưỡng dừng. Giữ tập đánh giá cuối tách biệt.
2. **Tách lỗi.** So model khi được đưa tài liệu đúng với pipeline tự tìm. Đo thêm lỗi quyền truy cập, lỗi tool và ngưỡng từ chối. Quyết định thành phần cần sửa.
3. **Diễn tập sự cố.** Mất phản hồi sau ghi, trùng message, quota cạn, policy hết hạn và model trả JSON sai. Ghi lại tín hiệu, giới hạn tác động và thao tác phục hồi.
4. **Quyết định phát hành.** So quality, cost, p95 và điều kiện an toàn. Viết kế hoạch rollout theo tỷ lệ nhỏ có khả năng rollback, tách chỉ số kiểm thử với tác động thực. Chỉ thực hiện trên môi trường được phép.

<a id="roles"></a>

## Ma trận chuyên môn

Số bài theo [mục lục 20 chương](../README.md). Số JD theo [bảng 35 vai trò](../research/README.md). Các cột là khuyến nghị học, không thay thế điều kiện cụ thể trong tin.

| Vai trò | Đọc kỹ | Mở rộng | Bằng chứng cho người phỏng vấn | JD tham khảo |
|---|---|---|---|---|
| AI Backend / Agent Platform | 01, 02, 07, 10–12, 15, 18 | MCP server, queue, isolated runtime | Trace phục hồi sau sự cố và test quyền | 01, 03, 08 |
| Applied AI / LLM Engineer | 04, 06–10, 14–15 | Reranker, guardrails và routing | So sánh prompt/model trên cùng tập và chi phí | 02, 04, 05, 07, 23 |
| AI Product / Full Stack | 07, 09–12, 15 | UX khi chờ, hủy, sửa sai, feedback | Tác vụ hoàn tất, thao tác tay tiết kiệm, chất lượng có kiểm tra | 16, 17, 28 |
| Data / NLP Engineer | 01–04, 06, 08, 13 | ETL, hợp đồng dữ liệu, lineage | Pipeline chạy lại không lặp, quy trình sửa dữ liệu trễ | 25–27 |
| ML Engineer / Search | 02–06, 08–09, 13 | Ranking, negative sampling, drift | Chênh lệch theo nhóm và chất lượng sau thay đổi dữ liệu | 10, 12, 21, 32 |
| Evaluation / AI Quality | 02–04, 08–10, 15 | Hiệu chỉnh người chấm và sai số | Rubric, thống kê bất đồng, cơ chế chặn phát hành | 13, 30, 33 |
| MLOps / Inference | 12–14, 16–18 | GPU profiling, registry và IaC | Kịch bản tải, tài nguyên, rollback và SLO | 14, 20 |
| Forward Deployed Engineer | 07–12, 14, 18 | Khảo sát và triển khai với khách | Bài bàn giao, xử lý sự cố, kế hoạch adoption | 19, 31 |
| Model risk / Governance | 02–04, 09, 13–15 | Kiểm định độc lập, domain cụ thể | Danh mục model, giới hạn, người chịu trách nhiệm và xử lý ngoại lệ | 35 |
| Research / Multimodal | 03–06, 16–17, 19–20 | Tái lập paper, nhiều seed, profiling | Mô tả thí nghiệm, đối chứng, ablation và giới hạn vật lý | 24, 34 |

## Thế nào là đã học được?

Tự chấm từng năng lực ở bốn mức. **0** chưa giải thích được. **1** làm theo ví dụ. **2** tự giải ca mới, viết test và giải thích lỗi. **3** đưa ra quyết định dưới ràng buộc, đo được tác động và bảo vệ được giới hạn. Đây là thước tự học. Khi cần chứng minh kinh nghiệm công việc, phải bổ sung bằng chứng từng chịu trách nhiệm vận hành thật.

- [ ] Tự chạy lại bằng một môi trường sạch và giải thích từng đầu ra.
- [ ] Viết một test mới phát hiện được lỗi nếu gỡ bỏ cơ chế bảo vệ.
- [ ] Đưa ra một ví dụ trong đó giải pháp đơn giản thắng.
- [ ] Phân biệt được kết quả thật, số minh họa, dữ liệu giả và giả thuyết chưa thử.
- [ ] Nhờ người khác tái lập một kết quả chỉ dựa trên README.

[Chọn dự án riêng](../projects/portfolio.md) · [Luyện phỏng vấn](../projects/interviews.md) · [Đối chiếu JD](../research/README.md)
