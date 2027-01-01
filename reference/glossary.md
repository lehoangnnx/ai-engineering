[← Mục lục](../README.md) · [Tự kiểm tra kiến thức](diagnostic.md)

# Thuật ngữ AI Engineering

Tìm nhanh bằng `Ctrl+F` hoặc `⌘F` với từ tiếng Anh. Mỗi nhóm xếp theo tên thuật ngữ và dẫn đến các bài có ví dụ chi tiết.

| Nhóm | Tra nhanh | Bài |
| --- | --- | --- |
| [Lập trình và dữ liệu](#python-and-data) | CLI, leakage, feature, label, split | 01–02 |
| [Toán và học máy](#math-and-machine-learning) | Baseline, cosine, F1, gradient, threshold | 03–04 |
| [Mạng nơ-ron và ngôn ngữ](#neural-networks-and-transformers) | Attention, embedding, logits, token | 05–06 |
| [Ứng dụng LLM và truy xuất](#llm-apps-and-retrieval) | BM25, RAG, RRF, schema | 07–08 |
| [Đánh giá và agent](#evaluation-and-agents) | Hit@k, MRR, tool calling, workflow | 09–10 |
| [Agent và harness](#agent-harness) | Agentic RAG, checkpoint, context engineering, harness, verifier | A1–A8 |
| [Giao thức và dịch vụ](#protocols-and-services) | A2A, async, idempotency, MCP | 11–12 |
| [Phát hành và vận hành](#mlops-and-observability) | Canary, drift, SLO, span | 13–14 |
| [Quyền và kiến trúc](#safety-and-system-design) | Approval, outbox, tenant | 15, 18 |
| [Tinh chỉnh và suy luận](#fine-tuning-and-inference) | KV cache, LoRA, SFT, TTFT | 16–17 |
| [Đa phương thức và nghiên cứu](#multimodal-and-alignment) | ASR, CER, DPO, OCR, RLHF | 19–20 |
| [Các nhánh chuyên sâu](#deep) | Bootstrap, CDC, GQA, HNSW, MCP, TPOT | M1–E2 |

<a id="python-and-data"></a>

## Python và dữ liệu

[01 · Python](../lessons/01-python.md) · [02 · Dữ liệu](../lessons/02-data.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| CLI · Command-line interface | Giao diện dòng lệnh. Ví dụ `python count_tickets.py --help`. |
| Commit | Bản ghi trong lịch sử Git chứa ảnh chụp nội dung đã chọn cùng thông tin tác giả và liên kết lịch sử. |
| Data leakage | Rò rỉ khi thông tin mà hệ thống đáng lẽ chưa được biết tham gia vào quá trình học hoặc chọn mô hình. Ví dụ dùng người đã xử lý để dự đoán lúc vừa nhận đơn. |
| Dev / validation set | Tập phát triển dùng để chọn prompt, ngưỡng hoặc cấu hình trước khi đánh giá cuối. |
| Feature | Đặc trưng đầu vào, như số lần xuất hiện một cụm từ trong tin đầu tiên. |
| Join | Phép nối các hàng từ nhiều bảng. Nối một yêu cầu với ba tin có thể tạo ba hàng. |
| Label | Nhãn đích cần dự đoán. Ví dụ `requires_human = 1`. |
| Split | Quy tắc chia dữ liệu. Chia theo khách khi muốn đo trên khách chưa từng gặp. |
| Test set | Tập dành cho đánh giá sau khi chốt cấu hình. Khi dùng lỗi test để chỉnh mô hình, cần tập mới cho kết luận độc lập. |
| Training set | Tập huấn luyện dùng để học tham số và các phép biến đổi phụ thuộc dữ liệu. |
| Type hint | Chú thích kiểu như `list[str]`. Muốn từ chối dữ liệu sai lúc chạy cần bước kiểm tra riêng. |
| Unit test | Kiểm thử một đơn vị hành vi. Ví dụ tin lặp từ khóa hai lần vẫn được đếm một lần. |
| Virtual environment | Môi trường Python với bộ gói riêng cho dự án, thường tạo bằng `venv`. |

<a id="math-and-machine-learning"></a>

## Toán và học máy

[03 · Toán](../lessons/03-math.md) · [04 · Học máy](../lessons/04-ml.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Accuracy | Số dự đoán đúng chia tổng số dự đoán. Luôn đoán âm có thể đạt 95% nếu chỉ 5% là dương. |
| Baseline | Mốc so sánh. Ví dụ bộ luật từ khóa chạy trên cùng tập với mô hình mới. |
| Calibration | Mức độ khớp giữa xác suất dự báo và tần suất quan sát. Trong nhóm được dự báo khoảng 70%, kỳ vọng khoảng 70% thực sự dương. |
| Conditional probability | Xác suất có điều kiện. Ví dụ tỷ lệ cần nhân viên **trong số** yêu cầu có cờ. |
| Cosine similarity | Tích vô hướng của hai vector khác 0 chia cho tích hai độ dài. Hai vector cùng hướng có cosine bằng 1. |
| Dot product | Tích vô hướng. Với hai vector (1, 2) và (3, 4), kết quả là 1 × 3 + 2 × 4 = 11. |
| F1 | Trung bình điều hòa của precision và recall. Có thể tính bằng `2TP / (2TP + FP + FN)` khi mẫu số dương. |
| False negative (FN) / false positive (FP) | FN là bỏ sót trường hợp dương. FP là báo động giả trên trường hợp âm. |
| Generalization | Khả năng duy trì chất lượng trên trường hợp mới phù hợp với mục tiêu sử dụng. |
| Gradient | Vector đạo hàm riêng. Mỗi thành phần cho biết độ nhạy cục bộ của hàm theo một tham số. |
| Gradient descent | Cập nhật tham số theo hướng ngược gradient để tìm cách giảm mất mát. |
| Learning rate | Hệ số điều chỉnh độ lớn bước cập nhật. Quá lớn có thể làm mất mát tăng. |
| Loss | Đại lượng dùng để tối ưu, ví dụ binary cross-entropy khi phân loại nhị phân. |
| Macro-F1 | Tính F1 từng lớp rồi lấy trung bình với trọng số bằng nhau giữa các lớp đã quy định. |
| Overfitting | Học quá khớp. Dấu hiệu thường gặp là mất mát train tiếp tục giảm trong khi dev tăng. |
| Precision | Trong số dự đoán dương, bao nhiêu là dương thật? Tính `TP / (TP + FP)`. |
| Recall | Trong số dương thật, bao nhiêu được phát hiện? Tính `TP / (TP + FN)`. |
| Threshold | Ngưỡng chuyển điểm dự đoán thành quyết định, ví dụ chuyển người khi điểm từ 0,6 trở lên. |
| True negative (TN) / true positive (TP) | TN là dự đoán âm đúng. TP là dự đoán dương đúng. |

Khi mẫu số bằng 0, ghi rõ quy ước chấm điểm hoặc báo không xác định. Trong truy xuất, recall còn được tính trên tập tài liệu liên quan, xem [Recall@k](#evaluation-and-agents).

<a id="neural-networks-and-transformers"></a>

## Mạng nơ-ron và Transformer

[05 · Mạng nơ-ron](../lessons/05-deep-learning.md) · [06 · Transformer](../lessons/06-transformers.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Activation function | Hàm kích hoạt. Ví dụ ReLU giữ số dương và đưa số âm về 0. |
| Attention | Cơ chế dùng độ khớp giữa truy vấn (query) và khóa (key) để tính trọng số tổng hợp các giá trị (value). |
| Backpropagation | Lan truyền ngược để tính gradient bằng quy tắc dây chuyền. Optimizer dùng gradient để cập nhật tham số. |
| Batch / mini-batch | Nhóm ví dụ xử lý cùng một lượt. Một lần cập nhật có thể dùng gradient tích lũy từ nhiều nhóm. |
| BPE · Byte-Pair Encoding | Cách học từ vựng bằng việc ghép lặp lại các cặp đơn vị liền kề thường xuất hiện. |
| Causal mask | Mặt nạ nhân quả chặn một vị trí nhìn các token tương lai trong self-attention tự hồi quy. |
| Embedding | Biểu diễn dạng vector của một đối tượng. Có thể tra vector token trong bảng hoặc dùng encoder tạo vector cho cả đoạn. |
| Epoch | Một lượt qua tập huấn luyện theo quy ước của thí nghiệm. |
| Greedy decoding | Chọn token có điểm cao nhất tại mỗi bước. Không bảo đảm cả chuỗi có xác suất cao nhất. |
| Logits | Điểm chưa chuẩn hóa trước sigmoid hoặc softmax. Ví dụ logits bằng nhau cho xác suất bằng nhau sau softmax. |
| Pretraining | Huấn luyện trước để học năng lực nền, chẳng hạn dự đoán token tiếp theo trên lượng lớn văn bản. |
| Softmax | Chuyển một dãy điểm thành các trọng số không âm có tổng bằng 1 bằng cách chuẩn hóa hàm mũ. |
| Temperature | Tham số chia logits trước softmax khi lấy mẫu. Giá trị dương thấp hơn thường làm phân phối tập trung hơn. |
| Tensor / shape | Mảng nhiều trục và kích thước mỗi trục. `[2, 4, 3]` có thể là hai câu, bốn vị trí, ba chiều biểu diễn. |
| Token / tokenizer | Đơn vị xử lý và bộ chuyển văn bản thành các đơn vị đó. Một từ tiếng Việt có thể chiếm nhiều token. |
| Top-p | Khi lấy mẫu, giữ những token có xác suất cao nhất cho đến khi tổng đạt ít nhất p rồi chuẩn hóa lại. |

<a id="llm-apps-and-retrieval"></a>

## Ứng dụng LLM và truy xuất

[07 · API và đầu ra](../lessons/07-llm-apis.md) · [08 · Truy xuất](../lessons/08-retrieval.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| BM25 | Phương pháp xếp hạng theo từ, xét độ hiếm, tần suất có bão hòa và độ dài tương đối của văn bản. |
| Chunk | Một đoạn lập chỉ mục. Ví dụ giữ điều kiện hoàn tiền và ngoại lệ trong cùng đoạn. |
| Context window | Số token tối đa mô hình có thể xử lý trong một ngữ cảnh. Khi lập ngân sách cần xét cả giới hạn sinh của API. |
| Cross-encoder | Mô hình đọc cùng lúc truy vấn và ứng viên để chấm độ liên quan của cặp. |
| Dense retrieval | Tìm kiếm qua vector đặc trưng dày đặc do encoder tạo ra. Hữu ích khi câu hỏi và tài liệu dùng từ khác nhau. |
| Few-shot prompting | Đưa vài ví dụ đầu vào và đầu ra vào prompt để minh họa nhiệm vụ. |
| Hybrid search | Kết hợp nhiều tín hiệu tìm kiếm như BM25 và dense retrieval. |
| LLM · Large language model | Mô hình ngôn ngữ lớn. Trong bài học, mô hình sinh dự đoán token tiếp theo từ ngữ cảnh. |
| RAG · Retrieval-augmented generation | Truy xuất thông tin bên ngoài, đưa bằng chứng vào ngữ cảnh rồi sinh câu trả lời. |
| Reranking | Chấm lại một danh sách ứng viên. Không lấy lại được đoạn bị loại ở bước tìm kiếm ban đầu. |
| RRF · Reciprocal rank fusion | Gộp danh sách bằng tổng điểm `1 / (c + hạng)` của từng nơi có kết quả đó, với hạng bắt đầu từ 1. |
| Schema | Mô tả cấu trúc hợp lệ, ví dụ nhãn phải thuộc bốn giá trị và cờ phải là boolean. |
| Structured output | Đầu ra tuân theo cấu trúc định trước. Đúng kiểu dữ liệu vẫn có thể sai nội dung. |

<a id="evaluation-and-agents"></a>

## Đánh giá và agent

[09 · Đánh giá](../lessons/09-evaluation.md) · [10 · Agent](../lessons/10-agents.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Abstention | Từ chối trả lời khi thiếu căn cứ theo tiêu chí định trước. Cần đo cả từ chối đúng và từ chối nhầm. |
| Agent | Hệ thống cho mô hình đề xuất bước tiếp theo dựa trên quan sát, trong phạm vi công cụ và ngân sách được cấp. |
| Gold label | Nhãn hoặc đáp án tham chiếu để chấm. Không đưa vào đầu vào của hệ thống đang được kiểm tra. |
| Hit@k | Tỷ lệ truy vấn có ít nhất một kết quả đúng trong k vị trí đầu, trên tập câu có đáp án theo quy ước bài học. |
| Memory | Dữ liệu được phép lưu và truy xuất qua nhiều phiên, có nguồn và thời hạn. |
| MRR · Mean reciprocal rank | Trung bình nghịch đảo hạng của kết quả đúng đầu tiên. Khi tính MRR@k, cho 0 nếu không tìm thấy trong k vị trí đầu. |
| Recall@k | Với mỗi truy vấn có đáp án, số tài liệu đúng khác nhau tìm thấy trong top k chia tổng số tài liệu đúng. |
| Rubric | Bộ tiêu chí chấm có thể áp dụng nhất quán, ví dụ đúng nguồn, đúng điều kiện, đủ ngoại lệ. |
| Side effect | Tác động làm thay đổi trạng thái bên ngoài như ghi một bút toán. |
| State | Trạng thái hiện tại để tiếp tục công việc, chẳng hạn bản nháp số 3 đang chờ duyệt. |
| Tool calling | Mô hình đề nghị tên công cụ và tham số. Ứng dụng kiểm tra, thực thi nếu hợp lệ và trả kết quả. |
| Workflow | Luồng có bước và nhánh do chương trình xác định. Một bước trong luồng có thể sử dụng mô hình. |

<a id="protocols-and-services"></a>

## Giao thức và dịch vụ

[11 · MCP và A2A](../lessons/11-protocols.md) · [12 · Dịch vụ AI](../lessons/12-services.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| A2A · Agent2Agent | Giao thức trao đổi công việc giữa các hệ thống agent, có thể theo dõi tiến trình và nhận kết quả. |
| Agent Card | Bản mô tả năng lực, địa chỉ và yêu cầu xác thực của agent. Cần kiểm tra độ tin cậy của nguồn cung cấp. |
| Async / await | Cơ chế cho phép tác vụ nhường thời gian thực thi khi chờ I/O. Đoạn tính CPU dài vẫn có thể chặn vòng lặp sự kiện. |
| Concurrency | Số tác vụ có thể đang được xử lý cùng thời điểm, kể cả tác vụ chờ. |
| Deadline | Mốc phải kết thúc công việc. Mỗi lần thử lại chỉ dùng phần thời gian còn lại. |
| Host | Ứng dụng điều phối, quản lý kết nối và quyết định có thực hiện đề nghị gọi công cụ hay không. |
| Idempotency | Lặp lại cùng ý định hợp lệ vẫn có tác động cuối như thực hiện một lần. Ví dụ dùng lại cùng khóa khi thử lại giao dịch. |
| MCP · Model Context Protocol | Giao thức để ứng dụng kết nối với nguồn công cụ, dữ liệu và mẫu prompt qua client và server. |
| Retry | Thử lại sau lỗi phù hợp, có giới hạn về số lượt và thời gian. |
| Streaming | Chuyển dần kết quả khi đang tạo. Một phần phản hồi chưa đủ để duyệt thao tác ghi. |
| Timeout | Bên gọi ngừng chờ vì hết thời gian. Thao tác phía bên kia vẫn có thể đã hoàn tất. |

<a id="mlops-and-observability"></a>

## Vận hành và giám sát

[13 · Phát hành](../lessons/13-mlops.md) · [14 · Quan sát](../lessons/14-observability.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Canary | Phát hành phiên bản mới cho một nhóm nhỏ người dùng thật trước khi mở rộng. |
| CI · Continuous integration | Tích hợp liên tục với kiểm tra tự động mỗi khi có thay đổi. |
| Drift | Thay đổi phân phối dữ liệu hoặc quan hệ giữa đầu vào và nhãn theo thời gian. |
| Error budget | Mức lỗi cho phép theo SLO. Mục tiêu 99% trên 10.000 yêu cầu cho phép tối đa 100 lần không đạt. |
| Log | Bản ghi sự kiện, chẳng hạn mã lý do từ chối một trích dẫn. |
| Manifest | Bản kê phiên bản ứng dụng, dữ liệu, mô hình, prompt, chỉ mục và bộ đánh giá của lần phát hành. |
| Metric | Số đo như số lỗi hoặc độ trễ để theo dõi xu hướng. |
| MLOps | Thực hành quản lý vòng đời dữ liệu, mô hình và phần mềm vận hành chúng. |
| Rollback | Quay lại bộ phiên bản hoạt động tốt trước đó, gồm cả chỉ mục tương thích nếu cần. |
| Shadow run | Chạy thử trên bản sao yêu cầu được phép sử dụng, chặn tác động ngoài và giữ kết quả phục vụ hiện tại. |
| SLI / SLO | Service level indicator là số đo mức phục vụ. Service level objective là mục tiêu cho số đo đó trong một khoảng thời gian. |
| Span / trace | Một span ghi một thao tác có thời lượng. Trace liên kết các thao tác của cùng hành trình, kể cả nhánh chạy song song. |

<a id="safety-and-system-design"></a>

## An toàn và thiết kế hệ thống

[15 · Giới hạn quyền](../lessons/15-safety.md) · [18 · Thiết kế hệ thống](../lessons/18-system-design.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Approval | Phê duyệt gắn với một hành động cụ thể. Đổi số tiền cần kiểm tra và duyệt lại. |
| Authorization | Kiểm tra chủ thể có quyền thực hiện thao tác trên tài nguyên cụ thể ở thời điểm hiện tại hay không. |
| Outbox | Bản ghi sự kiện chờ phát, được ghi cùng giao dịch với dữ liệu nghiệp vụ. Bên nhận vẫn cần xử lý thông điệp trùng. |
| Prompt injection | Rủi ro mô hình làm theo chỉ dẫn ngoài ý định của ứng dụng xuất hiện trong dữ liệu đầu vào. |
| Tenant | Tổ chức sử dụng chung nền tảng nhưng có phạm vi dữ liệu và quyền riêng. |
| Worker | Tiến trình nhận và xử lý tác vụ, chẳng hạn đọc hàng đợi để phân loại yêu cầu đã lưu. |

<a id="fine-tuning-and-inference"></a>

## Tinh chỉnh và suy luận

[16 · Fine-tuning](../lessons/16-finetuning.md) · [17 · Phục vụ mô hình](../lessons/17-inference.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Decode | Giai đoạn sinh tiếp từng token dựa trên phần đã có. |
| Inference | Chạy mô hình đã học để tạo dự đoán, như sinh câu trả lời từ prompt. |
| KV cache | Vùng lưu key và value của token đã xử lý trong các lớp attention để dùng lại khi sinh tiếp. |
| LoRA · Low-Rank Adaptation | Học cập nhật trọng số qua tích hai ma trận hạng thấp trong khi giữ cố định trọng số nền tương ứng. |
| Prefill | Giai đoạn xử lý các token của prompt để chuẩn bị cho việc sinh tiếp. |
| Quantization | Lượng tử hóa, biểu diễn giá trị bằng tập mức rời rạc nhỏ hơn. Cần đo lại chất lượng và hiệu năng sau khi đổi. |
| SFT · Supervised fine-tuning | Huấn luyện tiếp mô hình có sẵn bằng ví dụ đầu vào và câu trả lời mong muốn. |
| Throughput | Lượng công việc hoàn thành mỗi đơn vị thời gian, chẳng hạn tổng token đầu ra mỗi giây của máy chủ. |
| TTFT · Time to first token | Thời gian từ lúc gửi yêu cầu đến lúc nhận token đầu tiên. |

<a id="multimodal-and-alignment"></a>

## Đa phương thức và căn chỉnh mô hình

[19 · Đa phương thức](../lessons/19-multimodal.md) · [20 · Nghiên cứu](../lessons/20-research.md)

| Thuật ngữ | Nghĩa và ví dụ |
| --- | --- |
| Alignment | Nghiên cứu cách đưa hành vi mô hình gần hơn với mục tiêu và ràng buộc đã xác định. |
| ASR · Automatic speech recognition | Nhận dạng lời nói thành văn bản. Ví dụ chuyển một đoạn ghi âm thành bản chép lời. |
| CER / WER | Character error rate và word error rate. Tổng số phép thay, xóa, chèn tối thiểu chia độ dài tham chiếu, lần lượt ở cấp ký tự hoặc từ. |
| DPO · Direct Preference Optimization | Học trực tiếp từ cặp phản hồi được chọn và bị loại, so chênh lệch log xác suất với mô hình tham chiếu. |
| OCR · Optical character recognition | Nhận dạng ký tự từ hình ảnh. Đọc đúng chữ vẫn có thể chọn sai trường trên hóa đơn. |
| Policy | Trong học tăng cường, phân phối chọn hành động theo trạng thái. Với mô hình sinh, hành động có thể là chọn token tiếp theo. |
| RLHF · Reinforcement learning from human feedback | Học tăng cường từ phản hồi con người. Một cách làm là học hàm thưởng từ xếp hạng rồi tối ưu policy. |
| Vision-language model | Mô hình xử lý kết hợp hình ảnh và ngôn ngữ, ví dụ đọc ảnh tài liệu và trả lời một câu hỏi về ảnh. |

<a id="agent-harness"></a>

## Agent và harness

[Đọc chuyên đề](../agents/README.md) · [Thử tín hiệu đánh giá](../labs/trace-evals/README.md)

| Thuật ngữ | Cách hiểu khi làm việc |
|---|---|
| Agentic RAG | Thay đổi kế hoạch tìm nguồn theo những gì vừa quan sát. Có thể hỏi lại, tra tiếp hoặc dừng |
| Checkpoint | Trạng thái bền để khôi phục công việc. Chưa chứng minh thao tác ở dịch vụ khác đã hoàn tất |
| Compaction | Thu gọn ngữ cảnh, giữ ràng buộc, quyết định và tham chiếu có thể kiểm tra lại |
| Context engineering | Chọn dữ kiện, nguồn, quyền và thời điểm nạp cho từng lượt |
| Eval harness | Môi trường chạy ca thử, thu bằng chứng và chấm kết quả |
| Handoff | Bàn giao trách nhiệm cho tác nhân hoặc người khác với phạm vi và đầu ra rõ |
| Harness engineering | Thiết kế, cài đặt và đo phần mềm bao quanh model để agent nhận việc, hành động, kiểm tra và phục hồi trong giới hạn |
| Outcome | Trạng thái cuối có thể đối chiếu ở nguồn độc lập, chẳng hạn số chỗ sau giao dịch |
| Reconciliation | Kiểm tra lại kết quả chưa rõ bằng biên nhận và dữ liệu của hệ thống thực thi |
| Replay | Phát lại quan sát hoặc hành động đã ghi để kiểm tra một phần hệ thống, khác với để model chọn lại |
| Skill | Hướng dẫn công việc và tài nguyên có thể nạp theo nhu cầu. Quyền hành động thuộc về môi trường cấp |
| Verifier | Thành phần kiểm tra một điều kiện cụ thể, ví dụ tổng số lần gửi được giữ nguyên qua migration |

<a id="deep"></a>

## Các nhánh chuyên sâu

Mở liên kết ở cột cuối để xem ví dụ tính toán hoặc tình huống áp dụng. Những từ có nghĩa khác nhau theo sản phẩm được giải thích theo quy ước của bài tương ứng.

| Thuật ngữ | Nghĩa trong bài | Gặp ở đâu? |
|---|---|---|
| ANN · Approximate nearest neighbor | Tìm láng giềng gần đúng. Chấp nhận khả năng bỏ sót để giảm công tìm kiếm so với quét toàn bộ. | [R2](../deep/retrieval-lab.md) |
| Bootstrap | Lấy mẫu có hoàn lại từ dữ liệu đã quan sát và tính lại đại lượng quan tâm cho mỗi mẫu. | [E1](../deep/evidence.md) |
| CDC · Change data capture | Ghi nhận các thay đổi của dữ liệu để chuyển chúng tới hệ thống khác, chẳng hạn từ nhật ký giao dịch. | [W1](../deep/workflows.md) |
| Chunked prefill | Chia phần xử lý đầu vào dài thành nhiều lượt để xen kẽ các yêu cầu đang sinh token. | [I2](../deep/serving-lab.md) |
| Cross-encoder | Mô hình xử lý cùng lúc truy vấn và một đoạn văn để chấm mức liên quan của cặp đó. Thường dùng sau bước chọn ứng viên. | [R1](../deep/retrieval.md) |
| Goodput | Số yêu cầu đáp ứng các tiêu chí đã chốt trong một đơn vị thời gian. Phải nêu rõ tiêu chí. | [I2](../deep/serving-lab.md) |
| GQA · Grouped-query attention | Nhiều đầu truy vấn chia sẻ mỗi đầu khóa và giá trị, nhờ đó giảm dung lượng KV so với cách dùng một cặp đầu KV riêng cho từng đầu truy vấn. | [I1](../deep/serving.md) |
| HNSW | Cấu trúc đồ thị nhiều tầng dùng để tìm láng giềng gần đúng. Số ứng viên được xét và cách áp dụng bộ lọc có thể ảnh hưởng độ phủ. | [R2](../deep/retrieval-lab.md) |
| Inbox | Sổ theo dõi sự kiện bên nhận đã xử lý. Khi có thể, lưu mã sự kiện trong cùng giao dịch với tác động của nó. | [W2](../deep/workflows-lab.md) |
| JSON-RPC | Quy ước trao đổi lời gọi, phản hồi và thông báo bằng JSON. Mã của lời gọi giúp ghép đúng phản hồi. | [P1](../deep/protocols.md) |
| LLM-as-a-judge | Dùng mô hình ngôn ngữ để chấm đầu ra dựa trên tiêu chí đã định. Cần đo lỗi của giám khảo trên dữ liệu có nhãn đáng tin. | [E2](../deep/judges.md) |
| Namespace | Phạm vi dùng để tổ chức và tra cứu các bản ghi. Quyền đọc vẫn cần được kiểm tra riêng. | [M1](../deep/memory.md) |
| PagedAttention | Cách quản lý và đọc KV cache theo khối, cho phép các khối thuộc cùng chuỗi nằm ở những vùng nhớ rời nhau. | [I1](../deep/serving.md) |
| Paired difference | Chênh lệch của hai kết quả trên cùng đơn vị quan sát. Ví dụ, cùng một công việc được thử với hai phiên bản. | [E1](../deep/evidence.md) |
| Prefix caching | Dùng lại kết quả tính toán ở phần đầu trùng khớp của các chuỗi khi mô hình, cấu hình và quyền cho phép. | [I1](../deep/serving.md) |
| Stdio | Trong bài MCP, client giao tiếp với máy chủ qua đầu vào và đầu ra chuẩn của tiến trình con. Log chẩn đoán dùng stderr. | [P2](../deep/mcp/README.md) |
| Tombstone | Dấu xóa dùng để ngăn bản cập nhật cũ đưa dữ liệu đã xóa trở lại. Cần quy định thời điểm có thể dọn dấu này. | [M2](../deep/memory-lab.md) |
| TPOT · Time per output token | Trong bài, thời gian từ token đầu đến token cuối chia cho số khoảng giữa các token, với đầu ra dài ít nhất hai token. | [I2](../deep/serving-lab.md) |
