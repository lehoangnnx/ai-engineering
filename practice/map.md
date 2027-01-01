# Bản đồ đầu vào và bài nộp cho 28 bài

[Phòng thực hành](README.md) · [Các lịch theo tuần](../paths/README.md) · [Nhánh agent](../agents/README.md)

Các mã bên trái là đường dẫn tới bài, cột giữa là kiến thức nên có. Đây là mốc tự kiểm. Nếu đã làm được bài nộp ở một hàng, có thể chuyển sang hàng phụ thuộc mà không cần học lại theo số thứ tự. Người đã đi làm có thể bắt đầu bằng một câu mới hoặc giải thích một lỗi trong dự án của mình.

Để ôn một hàng, chạy `python3 practice/study.py --topic A5 --quiz` từ gốc repo, thay A5 bằng mã tương ứng. Mỗi lần hiện một trong hai câu ngắn. Đúng vào hạn thì lần sau đổi câu, sai thì gặp lại câu đó. `--dry` không lưu tiến độ. Hãy tự giải thích trước khi xem đáp án. Chỉ chuyển mốc thực hành sau khi tự làm, đưa ra được một phản ví dụ và để người khác chạy lại.

| Bài | Ôn trước nếu cần | Bài tự làm để kiểm chứng |
|---|---|---|
| [01 · Từ một dòng Python đến chương trình có kiểm thử](../lessons/01-python.md) | Bắt đầu | Thêm test khoảng trắng, chữ hoa và ticket nhắc cùng từ hai lần. |
| [02 · Dữ liệu và SQL cho một phép thử đáng tin](../lessons/02-data.md) | [01](../lessons/01-python.md) | Tạo dữ liệu SQLite có ticket chưa có tin. So ba cách đếm và giải thích. |
| [03 · Toán để đọc một bước học của mô hình](../lessons/03-math.md) | [01](../lessons/01-python.md) | Tính tay một gradient rồi đối chiếu với sai phân ở hai điểm. |
| [04 · Huấn luyện, chọn ngưỡng và đánh giá mô hình đầu tiên](../lessons/04-ml.md) | [02](../lessons/02-data.md), [03](../lessons/03-math.md) | Thử hai ngưỡng rồi quyết định dựa vào chi phí bỏ sót và báo nhầm. |
| [05 · Mạng nơ-ron, kích thước tensor và lan truyền ngược](../lessons/05-deep-learning.md) | [03](../lessons/03-math.md), [04](../lessons/04-ml.md) | Tự kiểm một phần tử gradient của mạng XOR. |
| [06 · Transformer dự đoán token tiếp theo như thế nào?](../lessons/06-transformers.md) | [05](../lessons/05-deep-learning.md) | Vẽ mặt nạ cho một chuỗi có padding và chỉ ra ô bị chặn. |
| [07 · Từ một câu hỏi tới hợp đồng đầu ra](../lessons/07-llm-apis.md) | [01](../lessons/01-python.md), [token ở 06](../lessons/06-transformers.md#tokens) | Viết test chặn trường thừa, kiểu sai và đối tượng hợp kiểu ngoài phạm vi. |
| [08 · Retrieval và RAG có căn cứ](../lessons/08-retrieval.md) | [02](../lessons/02-data.md), [03](../lessons/03-math.md), [07](../lessons/07-llm-apis.md) | So truy vấn từ khóa và truy vấn theo ID khi tên tài liệu đổi. |
| [09 · Đánh giá AI và quyết định phát hành](../lessons/09-evaluation.md) | [04](../lessons/04-ml.md), [07](../lessons/07-llm-apis.md), [08](../lessons/08-retrieval.md) | Viết ba ca không đủ bằng chứng và chấm quyết định từ chối riêng. |
| [10 · Tool calling, workflow và AI agent](../lessons/10-agents.md) | [07](../lessons/07-llm-apis.md), [09](../lessons/09-evaluation.md) | Thêm test một model lặp truy vấn không tiến triển. |
| [11 · Tích hợp công cụ bằng MCP và giao việc qua A2A](../lessons/11-protocols.md) | [10](../lessons/10-agents.md) | Bọc hàm đọc và chứng minh tenant không do model truyền vào. |
| [12 · Từ script tới dịch vụ AI chịu được lỗi](../lessons/12-services.md) | [01](../lessons/01-python.md), [07](../lessons/07-llm-apis.md), [10](../lessons/10-agents.md) | Mô phỏng lỗi trước và sau commit trên cùng một đầu vào. |
| [13 · MLOps và phát hành một hệ thống AI](../lessons/13-mlops.md) | [09](../lessons/09-evaluation.md), [12](../lessons/12-services.md) | Lập manifest phiên bản, thử quay lại một bản đo đã biết. |
| [14 · Quan sát chất lượng, độ trễ và chi phí](../lessons/14-observability.md) | [09](../lessons/09-evaluation.md), [12](../lessons/12-services.md) | Thêm một lượt thất bại vào báo cáo, tính lại chi phí và p95. |
| [15 · Thiết kế AI có trách nhiệm và giới hạn quyền hành động](../lessons/15-safety.md) | [07](../lessons/07-llm-apis.md), [10](../lessons/10-agents.md) | Viết test cache sau khi đổi tổ chức và thu hồi quyền. |
| [16 · Khi nào nên fine-tune? Từ dữ liệu SFT đến LoRA](../lessons/16-finetuning.md) | [05](../lessons/05-deep-learning.md), [06](../lessons/06-transformers.md), [09](../lessons/09-evaluation.md) | So retrieval và SFT trên lỗi dữ kiện với lỗi định dạng. |
| [17 · Phục vụ mô hình và tính dung lượng GPU](../lessons/17-inference.md) | [06](../lessons/06-transformers.md), [12](../lessons/12-services.md) | Tính dung lượng ở hai mức đồng thời, tách trọng số khỏi KV. |
| [18 · Thiết kế hệ thống AI phục vụ nhiều tổ chức](../lessons/18-system-design.md) | [12](../lessons/12-services.md), [13](../lessons/13-mlops.md), [14](../lessons/14-observability.md), [15](../lessons/15-safety.md) | Vẽ luồng khi hàng đợi đầy và chính sách công bằng giữa các tổ chức. |
| [19 · Nhánh thực hành đa phương thức với ảnh, OCR và giọng nói](../lessons/19-multimodal.md) | [06](../lessons/06-transformers.md), [09](../lessons/09-evaluation.md) | Tạo mẫu tiếng Việt sai dấu và xem CER thay đổi sau chuẩn hóa. |
| [20 · Nhánh nghiên cứu về alignment và học từ phản hồi](../lessons/20-research.md) | [04](../lessons/04-ml.md), [06](../lessons/06-transformers.md), [09](../lessons/09-evaluation.md) | Đặt giả thuyết có thể bị bác bỏ, định trước nhãn, đối chứng và ngân sách. |
| [A1 · Quyết định phần việc nên giao cho agent](../agents/01-scope.md) | [10](../lessons/10-agents.md) | Đo một việc thật hoặc ghi rõ dữ kiện giả. Đề xuất điều kiện giữ bản thủ công. |
| [A2 · Prompt, context, bộ nhớ và kỹ năng nạp theo nhu cầu](../agents/02-context.md) | [07](../lessons/07-llm-apis.md), [A1](../agents/01-scope.md) | Cho người dùng đổi ý cuối phiên, kiểm tra bản tóm tắt không làm mất phủ định. |
| [A3 · Từ một đề nghị gọi tool đến một vòng lặp có thể kiểm tra](../agents/03-tools.md) | [11](../lessons/11-protocols.md), [A2](../agents/02-context.md) | Viết test cho dữ liệu ngoài phạm vi và giới hạn vòng lặp. |
| [A4 · Agentic RAG và cách chứng minh có cần thêm một lượt tìm kiếm](../agents/04-retrieval.md) | [08](../lessons/08-retrieval.md), [09](../lessons/09-evaluation.md), [A3](../agents/03-tools.md) | Đổi tên sản phẩm trong bộ giả rồi chỉ ra chiến lược nào đổi kết quả. |
| [A5 · Agent chạy dài, phê duyệt và phục hồi sau sự cố](../agents/05-durability.md) | [12](../lessons/12-services.md), [15](../lessons/15-safety.md), [A3](../agents/03-tools.md) | Giải bài máy chiếu, thử biên nhận cũ và quyền bị thu hồi. |
| [A6 · Một agent, nhiều agent hay workflow có nhánh?](../agents/06-orchestration.md) | [A4](../agents/04-retrieval.md), [A5](../agents/05-durability.md) | Thiết kế cách ghép kết quả có nhánh trả sai phiên bản. |
| [A7 · Thiết kế harness cho coding agent](../agents/07-coding.md) | [01](../lessons/01-python.md), [A3](../agents/03-tools.md) | Viết kiểm tra cho bản vá đúng kiểu nhưng đổi hành vi. |
| [A8 · Agent tốt hơn trên bảng điểm vẫn có thể chưa đủ điều kiện phát hành](../agents/08-evals.md) | [14](../lessons/14-observability.md), [A5](../agents/05-durability.md), [A7](../agents/07-coding.md) | Chỉ ra trace đủ chứng minh ghi trùng và phần chưa biết về nguyên nhân. |

## Bốn mốc để thử lại trên tình huống lạ

1. **Dữ liệu và mô hình** · Sau 01–06, thay đơn vị đếm, thay ngưỡng và thử trên nhóm chưa thấy. Đừng tối ưu theo tập chấm cuối.
2. **Ứng dụng và agent** · Sau 07–12 cùng A1–A4, so cách chọn nguồn và cách chọn công cụ trong [hai thí nghiệm](frontier.md).
3. **Hệ thống và vận hành** · Sau 13–15 cùng A5–A8, hoàn thành [bài máy chiếu](workflow/README.md), rồi đổi giả định về độ trễ đọc sau ghi. Bảy ngày sau, thử [đánh giá agent xuất báo cáo](release/README.md).
4. **Chuyên môn sâu** · Chọn 16–20 theo vị trí. Trình bày một quyết định phải từ bỏ hoặc đổi thiết kế vì dữ liệu, chi phí hoặc độ tin cậy. Xem [các ca sản phẩm](../agents/field-cases.md) và [bài đọc cuối 2026](december.md).
