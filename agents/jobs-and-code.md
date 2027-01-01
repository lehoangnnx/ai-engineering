# Từ JD về agent đến bằng chứng trên GitHub

[Chuyên đề](README.md) · [Khảo sát 35 JD ban đầu](../research/README.md) · [Đồ án](capstone.md)

Đọc sáu tin dưới đây vào 01/01/2027 theo chủ đích tìm kỹ năng về agent, harness và đánh giá. Hai tin TP.HCM lấy từ ITviec, bốn tin quốc tế từ trang tuyển dụng công ty. Tin có thể hết hạn. Đây là **mẫu bổ sung** để thiết kế bài học, không gộp vào tần suất của 12 tin đã mã hóa trước đó. Cột cuối là đề xuất của giáo trình, không phải bài test nhà tuyển dụng giao.

## Sáu vai trò cùng nói về agent nhưng cần bằng chứng khác nhau

| Vị trí và nguồn | Trọng tâm trong mô tả công việc | Bài nên làm và cách chứng minh |
|---|---|---|
| [Accenture · Agentic AI Engineer](https://itviec.com/it-jobs/agentic-ai-engineer-accenture-1445) · TP.HCM | Từ 2 năm software engineering, Python, tích hợp công cụ và MCP, RAG, điều phối, cloud, theo dõi và đánh giá, giao tiếp tiếng Anh | A2–A4 và A6. Demo một câu đa nguồn đi sai, cho thấy cách chọn tool, quyền đọc, sửa lỗi và đo lại. Trình bày trade-off trong 90 giây bằng tiếng Anh |
| [TPIsoftware · Harness Engineer](https://itviec.com/viec-lam-it/harness-engineer-devops-golang-ai-llm-tpisoftware-co-ltd-5049) · TP.HCM | Từ 5 năm software/platform/DevOps. Java, Go tùy chọn, Docker, Kubernetes, Terraform, CI/CD, thiết kế sandbox, kiểm thử và người duyệt | A5, A7, A8. Demo cấu hình đúng kiểu nhưng sai hành vi. Kèm sơ đồ môi trường cô lập và quyền của runner. Có thể tự làm thêm runner trên hạ tầng thử nghiệm để chứng minh năng lực vận hành |
| [OpenAI · Software Engineer, API Agents](https://openai.com/careers/software-engineer-api-agents-san-francisco/) | Nền tảng backend dùng lại cho context, tìm kiếm, bộ nhớ, giao việc, danh tính và thực thi dài hạn | A2, A3, A5, A6. Cho hai workflow dùng chung dịch vụ kiểm quyền và khôi phục. Thử đổi quyền giữa lúc chờ duyệt |
| [OpenAI · AI Systems Engineer, Codex Agents](https://openai.com/careers/ai-systems-engineer-codex-agents-san-francisco/) | Vòng thực thi, phân biệt lỗi model, runtime, inference và sản phẩm. Thử thay thành phần, đo chi phí, latency và độ tin cậy | A4, A7, A8. Đóng băng model, thay riêng cách cấp context rồi thay verifier. Mô tả thí nghiệm nào còn thiếu nếu chưa đo hạ tầng model |
| [Anthropic · Staff+ Software Engineer, Multi-Agent Systems](https://job-boards.greenhouse.io/anthropic/jobs/5505465008) | Hệ phân tán, điều phối, bàn giao, quyền trên hạ tầng, quan sát, phản ứng sự cố và trách nhiệm vận hành | A5, A6, A8. Giả lập worker treo, kết quả muộn, lỗi lặp và giám sát con người. Một demo cục bộ chưa chứng minh kinh nghiệm chịu trách nhiệm hệ lớn |
| [Anthropic · Software Engineer, Model-to-Product Behavior Engineering](https://job-boards.greenhouse.io/anthropic/jobs/5487188008) | Chọn tác vụ cần đánh giá, kiểm định bộ dữ liệu và grader, diễn giải biến động, sửa hành vi và hỗ trợ quyết định ra mắt | A1, A4, A8. Công bố rubric, ví dụ hai người chấm bất đồng, dữ liệu có thể chia sẻ và báo cáo một bản tăng điểm nhưng bị hoãn |

**Đọc sâu một cặp.** Accenture cần người biến yêu cầu khách hàng thành luồng hoạt động, còn TPIsoftware cần cả hạ tầng để agent sửa và kiểm tra phần mềm. Hãy đọc mục bắt buộc trong JD. Chẳng hạn tên tin TPIsoftware chứa Golang nhưng phần yêu cầu nhấn Java, ghi Go tùy chọn. Nếu đã làm backend, thử hướng thứ nhất bằng quy trình đọc chính sách có nguồn và quản lý phê duyệt. Nếu đã có kinh nghiệm CI/CD, thử hướng thứ hai bằng bộ kiểm chứng migration. Chọn theo công việc muốn chịu trách nhiệm khi có sự cố.

## Đọc mã nguồn theo câu hỏi

Tham khảo thêm [22 repo nền tảng](../research/repositories.md). Với từng nguồn dưới đây, ghi lại commit bạn xem, tìm vị trí kiểm tra điều kiện và viết một test của riêng mình. Liên kết nhánh mặc định có thể thay đổi. Không cần chạy mã bên ngoài hoặc cấp token để làm bài đọc.

| Nguồn | Tìm gì? | Bài kiểm tra sau khi đọc |
|---|---|---|
| [OpenAI Symphony · SPEC](https://github.com/openai/symphony/blob/main/SPEC.md) | Theo một issue từ tracker đến workspace riêng và phiên agent | Nếu hai vòng lấy việc cùng thấy một issue thì ai giữ quyền nhận việc? Vẽ trạng thái và thử kết quả đến trễ |
| [OpenAI Agents SDK · agent patterns](https://github.com/openai/openai-agents-python/tree/main/examples/agent_patterns) | So `routing.py` với `human_in_the_loop.py` và mẫu giữ snapshot phía server | Ai sở hữu lượt sau handoff? Thử gửi quyết định duyệt hai lần, mô tả kiểm tra ở host |
| [Anthropic Quickstarts](https://github.com/anthropics/claude-quickstarts) | Thư mục `autonomous-coding`, đọc cùng [bài thử nghiệm tác vụ dài](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Vẽ hồ sơ khôi phục khi hết phiên, nêu điều cần chạy lại trước khi tin ghi chú |
| [LangChain Deep Agents](https://github.com/langchain-ai/deepagents) | Lập kế hoạch, thao tác file, thu gọn context và subagent | Bỏ từng khả năng, đo ảnh hưởng lên nhiệm vụ chỉ cần hai phép đọc. So với [interrupt trong LangGraph](https://docs.langchain.com/oss/python/langgraph/interrupts) |
| [Anthropic Skills](https://github.com/anthropics/skills) | Cách nhóm hướng dẫn, tài liệu và script | Viết hướng dẫn cho một migration, một ca đúng điều kiện kích hoạt và một ca không nên nạp. Kiểm tra quyền script riêng |
| [Sierra τ-bench](https://github.com/sierra-research/tau-bench) | Mô phỏng người dùng, quy định miền, công cụ và kết quả cuối | Tạo phiên người dùng đổi ý giữa lượt. Chấm lại qua dữ liệu cuối và phát hiện tác động bị cấm giữa chừng |

### Tự phỏng vấn

1. Khi nào bạn chuyển một tác vụ từ agent sang code xác định? Đưa một con số trước và sau.
2. Điều gì xảy ra nếu khách rút quyền sau khi model lập kế hoạch nhưng trước khi ghi? Nếu đã ghi rồi mới mất phản hồi thì sao?
3. Một model mạnh hơn tăng tỷ lệ giải đúng nhưng cần gấp đôi token. Chỉ số nào khiến bạn giữ bản cũ?
4. Nếu thành phần đánh giá đọc cùng một tài liệu sai với model tạo đáp án, bạn phát hiện bằng gì?

<details>
<summary>Người phỏng vấn có thể tìm bằng chứng nào?</summary>

Câu 1 cần điều kiện không đổi, đối chứng và chi phí. Câu 2 cần kiểm quyền tại điểm thực hiện, khóa, biên nhận và giới hạn của đối soát. Câu 3 nên tính chi phí trên việc giải quyết được, phút người theo dõi và các lỗi chặn phát hành. Câu 4 cần nguồn độc lập, bộ phản ví dụ hoặc kiểm tra trạng thái bên ngoài. Một câu trả lời tốt cũng nêu phần chưa được thử.

</details>
