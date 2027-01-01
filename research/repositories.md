# 22 kho mã học AI Engineering

[Trang chủ](../README.md) · [Lộ trình](../paths/README.md) · [Nghiên cứu tuyển dụng](README.md)

Đây là danh sách đã đọc và chọn theo **giá trị của bài thực hành** vào 01/01/2027. Không xếp hạng bằng sao hay số fork. Gợi ý ở cột cuối do người biên soạn đề xuất. Tài liệu ngoài repo có thể đổi phiên bản, cần tài khoản, máy mạnh hoặc dịch vụ tính phí. Repo này không phân phối lại giáo trình hay notebook gốc.

## Nên bắt đầu từ đâu?

- **Chưa học ML** · Microsoft ML for Beginners để luyện với dữ liệu thật, sau đó Dive into Deep Learning để nối toán với code.
- **Đã làm phần mềm** · LLM Zoomcamp để ghép sản phẩm, Made With ML để học thiết kế vòng đời và kiểm thử.
- **Muốn hiểu model** · micrograd trước, LLMs from Scratch sau. Chỉ sang bài Stanford khi đã quen tensor và PyTorch.
- **Muốn làm agent** · Microsoft AI Agents for Beginners, Python SDK của MCP và cookbook của provider phù hợp.
- **Muốn vận hành hệ thống** · MLOps Zoomcamp cùng vLLM. Xác định rõ mục tiêu triển khai ứng dụng hay tối ưu inference.

## Cách đọc một repo trong 90 phút

Dành 10 phút đọc README, giấy phép, yêu cầu phần cứng và phiên bản. Trong 20 phút tiếp theo lần theo một input từ entry point tới output. Dùng 30 phút để tái tạo một phần nhỏ bằng ví dụ riêng. Dùng 20 phút thay đổi đúng một yếu tố, cố tìm một ca thất bại. Cuối cùng viết trong 10 phút điều gì đã kiểm tra được và điều gì còn là giả thuyết.

## Nền tảng và cấu trúc mô hình

| Repo | Bài liên quan | Điểm nên xem | Việc tự làm |
|---|---|---|---|
| [microsoft/AI-For-Beginners](https://github.com/microsoft/AI-For-Beginners) | 01–06 | Chọn một bài AI có lab và quiz. Tự viết câu hỏi kiểm tra trước rồi so với bài cuối chương. | Thiết kế một thử thách 30 phút có điều kiện đạt. |
| [microsoft/ML-For-Beginners](https://github.com/microsoft/ML-For-Beginners) | 02–04 | Học hồi quy và phân loại với dữ liệu bảng trước khi dùng deep learning. Xem cách một dự án gắn với bài học. | So baseline, mô hình và phân tích lỗi trên cùng split. |
| [d2l-ai/d2l-en](https://github.com/d2l-ai/d2l-en) | 03–06 | Đối chiếu phần toán, đoạn code tensor và bài tập cuối mục. Chọn một framework thay vì cài tất cả. | Ghi kích thước trước và sau mỗi phép nhân trong mạng XOR. |
| [karpathy/micrograd](https://github.com/karpathy/micrograd) | 03, 05 | Đọc lớp Value và hàm backward. Vẽ đồ thị biểu thức dùng chung một biến hai lần. | Viết kiểm tra gradient bằng sai phân hữu hạn, nêu vì sao phải cộng dồn gradient. |
| [karpathy/build-nanogpt](https://github.com/karpathy/build-nanogpt) | 06, 17 | Theo dõi các thay đổi tuần tự của bài giảng xây GPT. Tách mục tiêu đúng thuật toán khỏi tối ưu tốc độ. | So hai cách xây attention mask trên tensor nhỏ. Ghi phần cứng nếu đo tốc độ. |
| [rasbt/LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch) | 06, 16 | Đi theo chương tokenizer, attention, pretraining và fine-tuning. Đọc một unit nhỏ trước khi thử tập lớn. | Giải thích phần tham số nào học trong lần tinh chỉnh, kèm sơ đồ shape. |
| [huggingface/course](https://github.com/huggingface/course) | 06, 16 | Đọc khóa học Hugging Face cùng mã nguồn chương. Thử một tokenizer cho hai câu tiếng Việt gần nghĩa. | Bảng token ID, token đặc biệt và giới hạn độ dài với model được ghi rõ. |
## Xây sản phẩm và vận hành

| Repo | Bài liên quan | Điểm nên xem | Việc tự làm |
|---|---|---|---|
| [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | 07, 10 | Chọn bài xây ứng dụng và function calling. Đọc prompt, API và xử lý lỗi như ba phần riêng. | Chạy cùng tác vụ với fake provider, sau đó dùng provider thật nếu có quyền và ngân sách. |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 10–11 | Tìm phần thiết kế tool, memory, orchestration và triển khai. Hỏi vì sao nhiệm vụ cần nhiều bước. | So một workflow cố định với vòng lặp agent có giới hạn trên cùng 10 yêu cầu. |
| [DataTalksClub/llm-zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp) | 08–09, 14 | Xem các module retrieval, eval, giám sát và yêu cầu dự án cuối khóa. Chọn tiêu chí trước khi xây UI. | Một báo cáo định lượng có query thất bại, phiên bản và lệnh tái lập. |
| [DataTalksClub/mlops-zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) | 13–14 | Theo vòng đời theo dõi thí nghiệm, orchestration, triển khai và monitoring. | Thiết kế quy trình rollback có cả model, index và schema dữ liệu. |
| [GokuMohandas/Made-With-ML](https://github.com/GokuMohandas/Made-With-ML) | 02, 13–15 | Theo một bài toán từ thiết kế tới thử nghiệm, kiểm thử và vận hành. Xem cách chia code theo trách nhiệm. | Viết test cho dữ liệu trước khi viết test cho model. |
## Prompt, retrieval và bộ ví dụ

| Repo | Bài liên quan | Điểm nên xem | Việc tự làm |
|---|---|---|---|
| [mlabonne/llm-course](https://github.com/mlabonne/llm-course) | 03–06, 16–17 | Đối chiếu các nhánh nền tảng, xây mô hình và ứng dụng. Xem như bản đồ chọn chủ đề. | Chọn hai mắt xích còn yếu, chỉ rõ tài liệu gốc và bài kiểm tra đầu ra cho từng phần. |
| [dair-ai/Prompt-Engineering-Guide](https://github.com/dair-ai/Prompt-Engineering-Guide) | 07, 09 | So một kỹ thuật prompt trên các ví dụ tương phản. Tách kết quả trình diễn và hiệu quả trên tập mới. | Đổi duy nhất ví dụ few-shot, lưu cả câu bị tệ đi. |
| [NirDiamant/RAG_Techniques](https://github.com/NirDiamant/RAG_Techniques) | 08–09 | Chọn một kỹ thuật xử lý query hoặc retrieval nâng cao và xác định lỗi nó nhắm tới. | Ablation trên cùng tập gold. Đo thêm token và độ trễ. |
| [langchain-ai/rag-from-scratch](https://github.com/langchain-ai/rag-from-scratch) | 08 | Học notebook theo thứ tự indexing, retrieval, generation rồi đến query transformation. | Thử một truy vấn viết lại làm mất mã sản phẩm và tìm cách bảo toàn mã. |
| [openai/openai-cookbook](https://github.com/openai/openai-cookbook) | 07, 09–10 | Đọc một recipe API cụ thể, kiểm tra lại endpoint, khả năng model và phiên bản theo tài liệu chính thức. | Đóng gói adapter có test cho refusal, timeout và dự đoán sai kiểu. |
| [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | 07, 09–10 | Đọc ví dụ tool use hoặc evaluation, nhận diện phần nào riêng theo provider. | Định nghĩa cùng hợp đồng đầu ra cho hai provider và kiểm bằng dữ liệu giả. |
## Giao thức, serving và đọc mã nghiên cứu

| Repo | Bài liên quan | Điểm nên xem | Việc tự làm |
|---|---|---|---|
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | 11 | So hướng dẫn server, client và ví dụ tối giản với đặc tả MCP. Kiểm tra nhánh và phiên bản SDK trước khi chạy. | Đưa lookup chỉ đọc ra một server thử nghiệm và kiểm quyền từng yêu cầu. |
| [vllm-project/vllm](https://github.com/vllm-project/vllm) | 17 | Đối chiếu kiến trúc serving và hướng dẫn benchmark. Không cần GPU để lập dự toán ban đầu. | Ước lượng KV cache, rồi so với phép đo nếu có phần cứng. Tách TTFT và tốc độ sinh. |
| [google-research/bert](https://github.com/google-research/bert) | 06 | Đọc mô hình encoder và mục tiêu masked language modeling như một ví dụ lịch sử. Code TensorFlow đời cũ có thể cần môi trường riêng. | Giải thích tại sao không dùng nguyên cách chấm token bị che cho decoder tự hồi quy. |
| [stanford-cs336/assignment1-basics](https://github.com/stanford-cs336/assignment1-basics) | 05–06, 20 | Đọc đề trước, sau đó xem test adapter. Đây là bài nâng cao, cần tự cài đặt thành phần được yêu cầu. | Viết lại một chức năng nhỏ rồi tự thiết kế test hình dạng và bất biến. Tuân thủ quy định học thuật của khóa. |

## Điều áp dụng vào bộ bài học này

Các khóa nhập môn của Microsoft chia bài thành đơn vị có mục tiêu và bài tự kiểm tra. micrograd cho thấy lợi ích của việc thu nhỏ một khái niệm để xem từng phép tính. Các khóa Zoomcamp nối thử nghiệm với dự án cuối. Ở đây, mỗi chương có câu hỏi để người học tự giải thích, lab chạy với dữ liệu giả lập, và [dự án tích hợp](../labs/support-copilot/README.md) so sánh các biến thể trên cùng đầu vào.

Khi tham khảo mã nguồn, đọc giấy phép ở đúng phiên bản dự định dùng. Ghi rõ đường dẫn, commit và phần đã thay đổi nếu được phép tái sử dụng. Ví dụ trong notebook có mục tiêu minh họa, vì vậy cần kiểm tra quyền truy cập, retry, chi phí và dữ liệu trước khi đưa vào dịch vụ thực tế.
