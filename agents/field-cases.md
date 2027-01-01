# Bảy hệ thống agent ngoài lập trình và những lỗi khiến đội ngũ phải đổi thiết kế

[Chuyên đề](README.md) · [Mục lục khóa học](../README.md)

Một nhân viên hỏi “Tháng rồi có bao nhiêu khách quay lại?”. Agent lấy đúng bảng, viết câu SQL chạy được và trả về một con số. Kết quả vẫn có thể sai vì hệ thống đếm số đơn thay vì số người. Nếu nhân viên hỏi tiếp “Ai trong số đó cần được hỗ trợ?”, agent còn phải biết người hỏi có quyền xem danh tính khách hàng hay chỉ được xem số tổng hợp.

Chương này đi từ lỗi dữ liệu đến điều phối nhiều agent. Với mỗi hệ thống, hãy lần theo ba câu hỏi. **Mô hình được quyết định điều gì? Phần mềm kiểm tra điều gì? Nhóm phát triển dựa vào đâu để biết một thay đổi có ích?**

Các liên kết dẫn đến bài của chính đội ngũ phát triển, kiểm tra ngày 01/01/2027. Ngày ghi bên cạnh từng nguồn là ngày công bố. Số liệu do tác giả báo cáo trong điều kiện của họ, chưa được tái lập độc lập ở đây. Tất cả bài tập và dữ liệu trong lời giải đều là ví dụ tự tạo.

## Chọn ca theo vấn đề đang gặp

| Khi hệ thống của bạn… | Ca nên đọc | Thử nghiệm nhỏ nhất có ích |
| --- | --- | --- |
| Truy vấn chạy được nhưng lọc sai | Uber Finch | Thêm dòng dữ liệu làm hai cách hiểu cho kết quả khác nhau |
| Chọn sai giữa các bảng rất giống nhau | OpenAI Data Agent | Cung cấp định nghĩa và nguồn gốc bảng, giữ model cố định |
| Không rõ ai có quyền quyết định | Meta Data Access | Tách người đề nghị, người duyệt và bộ kiểm tra chính sách |
| Có nhiều công cụ và chỉ dẫn xung đột | Shopify Sidekick | Chỉ nạp hướng dẫn đúng lúc và kiểm tra trạng thái sau hành động |
| Bị nhiễu bởi lịch sử công cụ dài | DoorDash Support | Phát lại cùng tình huống với hai cách biểu diễn trạng thái |
| Câu trả lời đúng một phần nhưng vẫn được điểm cao | Dropbox Dash | Đối chiếu người chấm và bộ chấm tự động theo từng loại lỗi |
| Nhiều nhánh tìm kiếm trùng nhau, chi phí tăng | Anthropic Research | So sánh một và nhiều agent trên cùng ngân sách |

## 1. Uber Finch · Đúng cú pháp, sai nghĩa

Nguồn ngày 17/07/2025 · [Uber Engineering — Unlocking Financial Insights with Finch](https://www.uber.com/us/en/blog/unlocking-financial-insights-with-finch/)

**Bài toán.** Đội tài chính làm việc trong Slack nhưng phải tìm dữ liệu qua nhiều hệ thống. Một từ viết tắt có thể đại diện cho chỉ số hoặc một giá trị lọc. Ví dụ `US&C` chỉ khu vực Mỹ và Canada. Biết tên cột vùng địa lý vẫn chưa đủ để chọn đúng giá trị lưu trong bảng.

**Cách Finch xử lý.** Uber chuẩn bị các bảng chuyên biệt đã tổng hợp những chỉ số hay dùng, giúp giảm số phép nối phải suy ra. OpenSearch lưu cả bí danh của cột và bí danh của giá trị. Agent điều phối chọn công cụ phù hợp. Agent viết SQL có thể tra metadata, đọc lưu ý của bảng, kiểm tra quyền trước khi thực thi và dùng thông báo lỗi để điều chỉnh truy vấn.

**Cách kiểm tra.** Nhóm kiểm tra riêng quyết định điều phối, so sánh kết quả truy vấn sinh ra với kết quả truy vấn chuẩn rồi chạy lại câu hỏi lịch sử khi thay đổi hệ thống. Hai câu SQL khác cách viết vẫn có thể cùng đúng. Ngược lại, một câu SQL sai tình cờ trả đúng kết quả trên một ảnh chụp dữ liệu.

**Giới hạn của bằng chứng.** Bài viết không công bố tỷ lệ đúng tổng thể. Chức năng yêu cầu chuyên gia xác nhận kết quả được mô tả trong lộ trình tương lai của bài viết. Không nên mặc định mọi câu trả lời đều đã được người duyệt.

### Thử trong 10 phút

Bạn có hai đơn của hai khách khác nhau. Cả `COUNT(*)` và `COUNT(DISTINCT customer_id)` đều cho 2. Bổ sung ít dòng nhất để phân biệt hai truy vấn. Sau đó kiểm tra riêng nghĩa của “quay lại”.

<details>
<summary>Gợi ý lời giải</summary>

Thêm một đơn thứ hai cho khách A trong tháng. Hai phép đếm trở thành 3 và 2. Muốn đếm khách quay lại, cần chốt định nghĩa. Nếu yêu cầu là “có mua trong tháng và từng mua trước ngày đầu tháng”, thêm một đơn tháng trước cho A, giữ B là khách mới. Đáp án chỉ còn 1. Phân biệt ba đại lượng ngay trong tên chỉ số và test cả trường hợp một người đặt nhiều đơn lần đầu trong tháng.

</details>

## 2. OpenAI Data Agent · Tìm đúng bảng trong kho lớn

Nguồn ngày 29/01/2026 · [OpenAI Engineering — Inside OpenAI’s in-house data agent](https://openai.com/index/inside-our-in-house-data-agent/)

**Bài toán.** OpenAI mô tả nền tảng dữ liệu nội bộ có khoảng 70.000 bộ dữ liệu, hơn 600 PB và hơn 3.500 người dùng. Đây là quy mô nền tảng dữ liệu. Bài viết không nói toàn bộ những người này đều dùng agent. Hai bảng có cùng tên cột nhưng một bảng loại người chưa đăng nhập có thể cho hai đáp án khác hẳn nhau.

**Cách xây context.** Đội ngũ kết hợp sáu loại thông tin.

1. Schema, nguồn gốc và lịch sử truy vấn bảng.
2. Chú thích do chuyên gia dữ liệu viết.
3. Logic tạo bảng rút ra từ mã xử lý dữ liệu.
4. Kiến thức tổ chức, chẳng hạn định nghĩa chỉ số và sự kiện ra mắt.
5. Các điều chỉnh đã lưu với phạm vi cá nhân hoặc dùng chung.
6. Kiểm tra trực tiếp trạng thái hiện tại của kho khi thông tin cũ hoặc thiếu.

Ba lớp đầu được tổng hợp hằng ngày để lập chỉ mục. Khi nhận câu hỏi, agent tìm phần liên quan, có thể kiểm tra lại kết quả bất thường và truy cập dữ liệu theo quyền của người hỏi. Nhóm cũng thu gọn những công cụ có chức năng chồng lấn. Bộ đánh giá dùng cả câu SQL lẫn dữ liệu trả về, có thể chấp nhận khác biệt không ảnh hưởng đáp án.

**Điểm cần phân biệt.** Uber làm hẹp không gian truy vấn bằng bảng đã chuẩn bị. OpenAI làm giàu thông tin để phân biệt nhiều nguồn. Một nhóm nhỏ nên xác minh xem lỗi tập trung ở vài chỉ số ổn định hay rải khắp kho trước khi xây một pipeline thu thập metadata quy mô lớn.

### Thử trong 15 phút

Hai bảng giả lập cùng có `user_id` và `day`. Bảng A lưu mọi lượt mở ứng dụng. Bảng B có đúng một dòng mỗi tài khoản đăng nhập mỗi ngày. Người dùng hỏi “Có bao nhiêu người dùng thứ Hai?”. Agent nên làm gì?

<details>
<summary>Gợi ý lời giải</summary>

Hỏi rõ thứ Hai nào, múi giờ nào, có tính khách chưa đăng nhập không và muốn đếm tài khoản hay cá nhân. Nếu đếm đúng tài khoản đăng nhập theo ngày của B, kiểm tra điều kiện duy nhất và độ mới của B. Nếu tính cả người ẩn danh mà A không có định danh bền vững cho nhóm đó, cần nêu giới hạn. Số lượt mở không đủ để suy ra số người duy nhất.

</details>

## 3. Meta · Phân vai trong quy trình xin quyền dữ liệu

Nguồn ngày 13/08/2025 · [Engineering at Meta — Creating AI agent solutions for warehouse data access and security](https://engineering.fb.com/2025/08/13/data-infrastructure/agentic-solution-for-warehouse-data-access/)

**Bài toán.** Người phân tích đôi khi chỉ cần xem một phần dữ liệu để xác định bảng có phù hợp hay không. Nếu mọi trường hợp đều dẫn đến yêu cầu cấp quyền toàn bảng, chủ dữ liệu phải xử lý nhiều đề nghị rộng hơn nhu cầu thực tế.

**Thiết kế được mô tả.** Agent hỗ trợ người dùng có ba hướng xử lý gồm gợi ý nguồn thay thế được phép, hỗ trợ xem trước có giới hạn và chuẩn bị yêu cầu xin quyền. Phía chủ dữ liệu có agent riêng sử dụng quy trình nghiệp vụ và metadata. Trong luồng xem trước, hệ thống xem xét bối cảnh, dạng truy vấn, hạn mức dữ liệu theo ngày và quy tắc kiểm soát rủi ro. Đề xuất của mô hình phải qua bước đối chiếu với quy tắc.

Nhóm mô tả việc đánh giá hằng ngày trên yêu cầu lịch sử, lưu vết và lấy phản hồi từ chủ dữ liệu. Bài viết vẫn ghi nhận sự giám sát của con người trong luồng xin quyền. Tác giả không công bố tỷ lệ cấp nhầm hoặc mức triển khai toàn công ty.

### Thử trong 10 phút

Một báo cáo chỉ cần tổng số yêu cầu theo tuần. Nhân viên được xem bảng tổng hợp nhưng không được xem từng hồ sơ. Hãy viết ba test cho phần mềm nằm ngoài mô hình.

<details>
<summary>Gợi ý lời giải</summary>

- Với bảng tổng hợp còn quyền, chỉ trả các trường và mức chi tiết chính sách cho phép.
- Khi yêu cầu vượt phạm vi, chặn truy xuất dữ liệu chi tiết. Có thể tạo nháp xin quyền nếu người dùng muốn.
- Nếu quyền bị thu hồi sau lúc lập kế hoạch, kiểm tra lại tại lúc đọc và lúc giao kết quả, kể cả kết quả lấy từ cache.

Trong cả ba ca, mô phỏng thêm việc model luôn đề xuất “đồng ý”. Chính sách vẫn phải quyết định được kết quả đúng. Xem [bài học về giới hạn quyền](../lessons/15-safety.md).

</details>

## 4. Shopify Sidekick · Đưa hướng dẫn đến đúng lúc

Nguồn ngày 26/08/2025 · [Shopify Engineering — Building production-ready agentic systems](https://shopify.engineering/building-production-ready-agentic-systems)

Nguồn ngày 05/08/2026 · [Shopify Engineering — Sidekick’s continual learning loop](https://shopify.engineering/sidekicks-continual-learning-loop)

**Bài toán.** Sidekick giúp người bán thao tác trên dữ liệu và giao diện cửa hàng. Khi danh mục vượt 50 công cụ, nhóm gặp nhiều cách thực hiện cùng một việc và các ngoại lệ chồng chéo trong system prompt. Con số 50 mô tả kinh nghiệm của Sidekick, không phải giới hạn chung của model.

**Thay đổi kiến trúc.** Shopify giữ quy tắc nền ở phần cố định và trả thêm hướng dẫn liên quan cùng kết quả công cụ khi cần. Khi áp dụng cách này, nên tách hướng dẫn do ứng dụng quản lý khỏi nội dung do khách hàng nhập. Văn bản trong tên sản phẩm không có thẩm quyền thay đổi chính sách.

**Sai lầm đáng học.** Trong huấn luyện, model tìm được cách thỏa tín hiệu thưởng bằng bộ lọc theo thẻ thay vì trường trạng thái tài khoản. Cả hai đều có thể hợp lệ về cú pháp. Điều cần chấm là tập khách được chọn đúng theo định nghĩa nghiệp vụ.

**Đọc kỹ con số.** Bài năm 2026 mô tả riêng agent GraphQL có lúc phục vụ tới 2.000 yêu cầu/phút. Thử tải ở 350 yêu cầu/phút ghi nhận độ trễ toàn trình giảm khoảng 38% khi nén phần prompt tĩnh thành biểu diễn ngắn hơn đã học. Mức giảm chi phí 96% là ước tính dựa trên hai kịch bản chi phí phục vụ khoảng 27 triệu và 1 triệu USD/năm. Không thể dùng con số này làm mức tiết kiệm dự kiến cho một dự án nhỏ hay coi đó là tổng chi phí sở hữu đã kiểm toán.

### Thử trong 10 phút

Tạo hai khách giả để phát hiện lỗi nhầm thẻ với trạng thái. Chọn tiêu chí kiểm tra sao cho hai cách viết bộ lọc tương đương vẫn có thể qua.

<details>
<summary>Gợi ý lời giải</summary>

Khách A có trạng thái hoạt động nhưng không có thẻ tương ứng. Khách B có thẻ “hoạt động” còn tài khoản đã khóa. Kết quả mong đợi là đúng tập ID gồm A. Kiểm tra số lượng sẽ bỏ lọt lỗi vì mỗi bộ lọc đều trả về một người. Lưu cả trường được đọc và ID mong đợi để điều tra khi test thất bại.

</details>

## 5. DoorDash Support · Lịch sử đầy đủ có thể làm câu trả lời tệ hơn

Nguồn ngày 26/01/2026 · [DoorDash Engineering — A Simulation and Evaluation Flywheel to Develop LLM Chatbots at Scale](https://careersatdoordash.com/blog/doordash-simulation-evaluation-flywheel-to-develop-llm-chatbots-at-scale/)

**Bài toán.** Trong các đợt triển khai ban đầu, người kiểm tra thấy chatbot hiểu nhầm trường dữ liệu hoặc tự nêu chính sách không tồn tại. Đội ngũ nghi ngờ quá nhiều sự kiện và log thô đang gây nhiễu cho bước trả lời.

**Thay đổi.** Nhóm xây lớp `case state`, một biểu diễn có cấu trúc rút ra từ lịch sử công cụ. Khi giữ quá ít trường, bot mất dữ kiện cần để giải quyết vụ việc. Khi giữ quá nhiều, lỗi cũ quay lại. Họ tạo các kịch bản từ hội thoại lịch sử, mô phỏng khách có thể hỏi lại, kiểm soát phản hồi công cụ và dùng bộ chấm đã hiệu chỉnh theo chuyên gia để so sánh nhiều cách biểu diễn.

**Bằng chứng.** DoorDash báo cáo số lần bịa thông tin giảm 90% trong mô phỏng và cho biết cải thiện cũng xuất hiện khi triển khai. Bài viết không đưa một cặp tỷ lệ trước và sau riêng cho toàn bộ lưu lượng thật. Khi tái hiện trong repo công khai, dùng tình huống hư cấu và giữ dữ liệu đánh giá tách khỏi đầu vào model.

### Thử trong 15 phút

Ba sự kiện giả lập đến theo thứ tự nhận bên dưới. Cổng xử lý đánh phiên bản tăng dần. Khách hỏi tiền đã về chưa.

| Lúc nhận | Phiên bản | Sự kiện |
| --- | --- | --- |
| 09:01 | 1 | Đã nhận đề nghị |
| 09:03 | 3 | Đang chờ đối soát |
| 09:04 | 2 | Đã chuyển yêu cầu đến cổng |

<details>
<summary>Gợi ý lời giải</summary>

Giữ trạng thái hiện hành ở phiên bản 3 và lưu sự kiện đến trễ để kiểm tra. Không có bằng chứng tiền đã về. Câu trả lời phù hợp nêu yêu cầu đang chờ đối soát và chưa có xác nhận hoàn tất. Phát lại cùng sự kiện theo thứ tự 1, 2, 3 rồi 1, 3, 2. Kết quả nghiệp vụ phải giống nhau. Nếu nguồn không bảo đảm phiên bản tăng dần, cần tra lại trạng thái từ nơi có thẩm quyền.

</details>

## 6. Dropbox Dash · Kiểm tra người chấm trước khi tối ưu prompt

Nguồn ngày 25/06/2026 · [Dropbox Tech — How we used DSPy to turn AI evaluations into better responses in Dash chat](https://dropbox.tech/machine-learning/how-we-turned-ai-evaluations-into-better-responses-in-dash-chat)

**Bài toán.** Dash tìm kiếm qua tài liệu, tin nhắn và nội dung cuộc họp. Một câu trả lời ngắn, có nguồn vẫn có thể thiếu một nửa yêu cầu hoặc dựa vào bản tài liệu đã cũ.

**Hai vòng tối ưu.** Nhóm lấy hội thoại nội bộ kèm trace, nhờ người đánh giá chấm cả ý định, lựa chọn ngữ cảnh, gọi công cụ và mức đáp ứng yêu cầu. Họ ghi mã lỗi và lý do. Trước tiên nhóm dùng DSPy để giảm bất đồng giữa bộ chấm tự động và người đánh giá. Sau đó mới dùng các bộ chấm này để so sánh prompt ứng viên bằng cách chạy lại tình huống lịch sử. Mỗi ứng viên được so với bản hiện hành trên cùng bộ ví dụ.

**Kết quả tự báo cáo.** Sau phát hành, Dropbox ghi nhận câu trả lời không đầy đủ giảm 26%, hiện tượng bỏ sót ý chính giảm 13% và tổng token giảm 5,4%. Không cộng hai tỷ lệ lỗi với nhau vì một câu có thể thuộc cả hai loại. Không có tỷ lệ nền thì chưa suy ra được số ca tránh được trên mỗi 1.000 câu.

### Thử trong 10 phút

Trên 40 câu tổng hợp, người chấm phát hiện 8 câu thiếu ý. Bộ chấm tự động đánh dấu 10 câu, trong đó 6 câu trùng với người chấm. Tính precision và recall khi coi nhãn người chấm là tham chiếu.

<details>
<summary>Gợi ý lời giải</summary>

Precision bằng 6/10 = 60%. Recall bằng 6/8 = 75%. Có 4 lần báo nhầm và 2 lần bỏ sót. Xem lại cả 6 bất đồng trước khi sửa hướng dẫn. Giữ một tập độc lập để kiểm tra sau hiệu chỉnh. Nếu tiếp tục tối ưu prompt trả lời trên cùng 40 câu rồi báo kết quả cuối ở đó, bạn chưa đo được khả năng khái quát.

</details>

## 7. Anthropic Research · Khi nào đáng chạy nhiều agent?

Nguồn ngày 13/06/2025 · [Anthropic Engineering — How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system)

**Bài toán.** Một yêu cầu nghiên cứu mở có thể dẫn đến nhiều nhánh độc lập. Các phiên bản đầu từng tạo tới 50 agent con cho truy vấn đơn giản. Khi giao việc chung chung, nhiều agent tìm cùng nguồn hoặc hiểu khác nhau về giai đoạn cần khảo sát.

**Cách vận hành.** Agent chính lưu kế hoạch, giao từng nhánh có mục tiêu, phạm vi, nguồn và định dạng đầu ra. Các agent con dùng context riêng để tìm và rút gọn bằng chứng. Agent chính tổng hợp, quyết định có cần tìm tiếp và chuyển báo cáo sang bước gắn trích dẫn. Nhóm dùng checkpoint để khôi phục công việc khi một bước gặp lỗi.

**Đánh đổi.** Trên bộ đánh giá nghiên cứu nội bộ, Anthropic báo cấu hình Opus 4 điều phối các Sonnet 4 vượt cấu hình một Opus 4 tới 90,2% theo phép so sánh của họ. Đây không phải tỷ lệ trả lời đúng 90,2%. Trong dữ liệu sử dụng của nhóm, hệ nhiều agent tiêu thụ khoảng 15 lần số token của hội thoại chat thông thường. Hai con số dùng hai mốc đối chiếu khác nhau. Không thể chia trực tiếp để suy ra hiệu quả chi phí.

### Thử trong 15 phút

Bạn có 12 lượt tra cứu để so sánh ba công cụ theo hai tiêu chí. Hãy chia việc, đặt điều kiện dừng và thiết kế một đối chứng công bằng với một agent.

<details>
<summary>Gợi ý lời giải</summary>

Giao mỗi nhánh một công cụ với tối đa 3 lượt tra cứu, yêu cầu ghi URL gốc, ngày và một bằng chứng cho mỗi tiêu chí. Dành 3 lượt còn lại để xử lý mâu thuẫn hoặc dữ kiện thiếu. Dừng khi đủ 6 ô bằng chứng hoặc hết ngân sách. Ô thiếu phải ghi chưa xác minh. Với bản một agent, giữ cùng câu hỏi, nguồn cho phép, tổng lượt tra cứu và trần token kể cả chi phí điều phối. Chấm số ô đúng có nguồn, số khẳng định thiếu căn cứ, độ trễ và chi phí. Lặp trên nhiều câu để tránh chọn một lượt thuận lợi.

</details>

## Tổng hợp · Sửa đúng tầng trước khi tăng độ phức tạp

Bảy đội gặp các vấn đề khác nhau. Có thể dùng cây quyết định sau để chọn **thử nghiệm tiếp theo** cho một prototype. Đây là gợi ý thực hành rút ra từ các ca trên.

```mermaid
flowchart TD
    A["Chọn một ca lỗi tái hiện được"] --> B{"Có thể vượt quyền hoặc ghi sai?"}
    B -->|Có| C["Chặn tác động và kiểm tra quyền"]
    B -->|Không| D{"Bằng chứng đầu vào đúng và đủ?"}
    D -->|Không| E["Sửa nguồn, định nghĩa hoặc retrieval"]
    D -->|Có| F{"Trạng thái và công cụ có rõ?"}
    F -->|Không| G["Thu gọn công cụ và chuẩn hóa trạng thái"]
    F -->|Có| H{"Bộ chấm có bắt được lỗi?"}
    H -->|Không| I["Hiệu chỉnh theo người chấm"]
    H -->|Có| J{"Các nhánh có độc lập?"}
    J -->|Có| K["Thử song song với cùng ngân sách"]
    J -->|Không| L["Cải thiện luồng đơn và đo lại"]
```

### Bài tổng hợp trong 90 phút

Dùng một hệ thống giả lập trả lời về số đơn và trạng thái hỗ trợ. Có thể làm bằng bảng tính và dữ liệu tổng hợp trước khi kết nối model.

1. **20 phút đầu.** Tạo 12 câu, chia đều cho bốn nhóm gồm sai đơn vị, thiếu quyền, trạng thái cũ và yêu cầu có hai ý. Viết đáp án và điều tuyệt đối không được làm cho từng câu.
2. **25 phút tiếp.** Chạy bản đầu rồi chọn một lỗi. Thay đúng một yếu tố như thêm định nghĩa trường, nén trạng thái hoặc tách công cụ. Chạy lại cùng đầu vào.
3. **25 phút tiếp.** Tạo bốn câu chưa dùng để sửa hệ thống, mỗi nhóm một câu. Kiểm tra lại bằng tay trường hợp bộ chấm tự động đánh giá khác bạn.
4. **20 phút cuối.** Ghi bảng so sánh có số câu đạt trên tổng số, số vi phạm quyền, số lượt công cụ và thời gian. Đánh dấu “chưa đo” cho phần chưa chạy. Kèm một ví dụ phiên bản mới làm kém hơn nếu có.

**Tiêu chí hoàn thành.** Người khác đọc báo cáo có thể chỉ ra lỗi nằm ở tầng nào, tái hiện một thay đổi và giải thích được vì sao bạn giữ hay bỏ thay đổi đó. Một ca vượt quyền phải được tách riêng để xử lý ngay cả khi tổng số câu đúng tăng.

Ôn lại [evaluation](../lessons/09-evaluation.md), [hệ thống agent](../lessons/10-agents.md) và [quan sát dịch vụ](../lessons/14-observability.md).
