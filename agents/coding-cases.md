# Năm cách xây môi trường cho coding agent

[Chuyên đề](README.md) · [Thực hành với bản vá](../labs/migration-gate/README.md) · [Ca ngoài lập trình](field-cases.md)

Một agent thông báo “xong”, CI xanh, nhưng số lần gửi webhook tăng từ 3 lên 4. Hãy lần ngược từ kết quả. Ai định nghĩa “giữ nguyên hành vi”? Bước nào bắt buộc chạy kiểm tra? Nếu agent làm dở rồi mất phiên, ai biết phải tiếp tục ở đâu?

Dưới đây là năm thiết kế có xuất xứ cụ thể. Các bài viết do chính đội phát triển công bố. Phần chuyển thành bài tập và các ngưỡng là đề xuất của giáo trình. Tần suất PR, thời gian chạy, số dòng code và số phiên bị chặn trả lời các câu hỏi khác nhau. Không dùng chúng để xếp hạng công ty.

## C1 · OpenAI — Làm sao để agent tự tìm được quy tắc?

[Harness engineering, 11/02/2026](https://openai.com/index/harness-engineering/). Một nhóm làm sản phẩm beta từ repo trống, đặt ràng buộc mọi dòng code do agent tạo. Sau năm tháng, nhóm báo khoảng 1.500 PR đã mở và hợp nhất. Con số gồm công cụ, hạ tầng, test và tài liệu. Không có nhóm đối chứng tương đương để suy ra tốc độ tăng bao nhiêu.

**Vấn đề.** Một file chỉ dẫn quá dài nhanh chóng lỗi thời và khiến quy tắc quan trọng bị chìm. Kiến thức chỉ nằm trong hội thoại của nhóm cũng khó đến được đúng phiên agent. Khi ứng dụng hỏng, chỉ đọc mã thường chưa đủ.

**Quyết định.** Dùng `AGENTS.md` ngắn làm mục lục. Lưu kiến trúc, kế hoạch đang thực hiện, quyết định và nợ kỹ thuật có phiên bản trong repo. Mỗi worktree có thể chạy ứng dụng và quan sát log, chỉ số, trace riêng. Đưa những ràng buộc có thể kiểm tra thành linter và test cấu trúc.

**Bài tập.** Tạo một nhánh trong bản sao lab. Ghi quy tắc “không thay đổi tổng lần gửi” vào một file rồi viết test khiến vi phạm thất bại mà không cần đọc file đó. Giao một phiên mới chỉ đường dẫn tới mục lục. Tính số bước để tìm đặc tả và tái hiện lỗi. Rủi ro còn lại là tài liệu và test cùng diễn giải sai yêu cầu. Xin một ví dụ từ người sử dụng hệ thống.

## C2 · Stripe Minions — Chỗ nào cần tự do, chỗ nào phải bắt buộc?

[Minions phần 1](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) · [Phần 2, 19/02/2026](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2). Trong phần 2, Stripe cho biết hơn 1.300 PR do Minions tạo được hợp nhất mỗi tuần, qua người review. Đây là số PR đã merge. Bài không cung cấp mẫu số mọi yêu cầu, số giờ review hay tỷ lệ lỗi sau phát hành để tính lợi ích ròng.

**Vấn đề.** Khi đã giao cho agent rồi rời màn hình, không có ai nhắc chạy linter. CI toàn phần đắt. Một môi trường chạy mang theo quyền của máy cá nhân cũng làm tăng phạm vi thiệt hại.

**Quyết định.** Devbox riêng, tách khỏi production và Internet công cộng. Một blueprint định nghĩa thứ tự bằng code. Bước triển khai hay tìm cách sửa CI có thể gọi agent. Chạy linter và đẩy đổi thay là các bước xác định. Stripe mô tả giới hạn một hoặc hai vòng CI. Toolshed cung cấp công cụ dùng chung qua MCP, còn từng tác vụ chỉ cần một phần.

```mermaid
flowchart TD
  A["Ticket đủ dữ kiện"] --> B["Tạo vùng làm việc riêng"]
  B --> C["Agent đề xuất bản vá"]
  C --> D["Kiểm tra bắt buộc"]
  D -->|Đạt| E["Người review"]
  D -->|Lỗi| F{"Còn ngân sách sửa?"}
  F -->|Có| C
  F -->|Không| G["Bàn giao lỗi và bản nháp"]
```

Sơ đồ trên đơn giản hóa ý tưởng để làm bài. Trong lab, `finish` chỉ là đề nghị. Thử bỏ bước đó rồi quan sát liệu người review có nhận nháp dở không. Mục tiêu là người học chỉ được đúng đoạn code thực thi ranh giới quyền.

## C3 · Spotify Honk — CI xanh vẫn có thể sửa nhầm

[Verification loops, 12/2025](https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3). Nhóm phân biệt agent không tạo được PR, PR không qua CI và PR qua CI nhưng sai chức năng. Lỗi cuối tốn niềm tin nhất khi cùng thay đổi được nhân rộng.

**Quyết định.** Chọn verifier theo nội dung thành phần, như phát hiện `pom.xml` rồi kích hoạt kiểm tra Maven. Agent gọi một giao diện ổn định, không phải mang cả log và hệ build vào ngữ cảnh. Sau kiểm tra xác định, một model khác so yêu cầu với diff để nhận ra thay đổi ngoài phạm vi, ví dụ tắt test.

**Đọc số liệu đúng cách.** Nhóm cho biết khoảng một phần tư phiên bị judge bác, trong số đó khoảng một nửa tự sửa được. Tác giả cũng nói chưa đánh giá chính judge vào thời điểm viết. Tỷ lệ bác khác với tỷ lệ phát hiện đúng lỗi. Đừng sao chép tỷ lệ đó thành KPI.

**Bài tập.** Nếu judge bác 25/100 bản vá, muốn ước lượng độ chính xác khi bác cần người kiểm tra nhóm nào? Muốn phát hiện lỗi lọt qua cần thêm gì?

<details>
<summary>Đáp án</summary>

Chấm độc lập cả 25 bản bị bác để biết bao nhiêu bản thực sự sai. Lấy thêm mẫu ngẫu nhiên ở 75 bản được qua, hoặc chấm đủ cả 100 nếu có thể. Nếu lấy mẫu với xác suất khác nhau, dùng trọng số theo quy mô từng nhóm để ước lượng tổng. Ghi riêng lỗi ngoài phạm vi và lỗi chức năng. Một judge giỏi đọc diff chưa chắc phát hiện sai đơn vị nếu thiếu đặc tả.

</details>

## C4 · Anthropic — Qua phiên mới mà không mất việc đang làm

[Effective harnesses, 26/11/2025](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) · [Harness design, 24/03/2026](https://www.anthropic.com/research/harness-design-long-running-apps). Đây là thử nghiệm xây ứng dụng. Không xem là SLA cho sản phẩm khách hàng.

Bản đầu cho thấy hai cực. Agent ôm quá nhiều việc, hết context khi đang sửa dở. Hoặc agent thấy ứng dụng đã có vài tính năng rồi tuyên bố xong. Họ tách khởi tạo môi trường và danh sách tính năng khỏi các phiên triển khai nhỏ, ghi tiến độ và commit, chạy thử ứng dụng từ góc người dùng. Bài sau thử vai trò lập kế hoạch, sinh sản phẩm và đánh giá riêng, thống nhất điều kiện của từng đợt và kiểm tra qua giao diện, API cùng trạng thái dữ liệu.

**Bài tập.** Mở một phiên hoàn toàn mới với biên bản `notify migrated`. Đặt một test kiểm tra yêu cầu “không gửi lại lần nào” trước khi tin biên bản. Đối chiếu với hồ sơ có mã phiên bản, file thay đổi, test đã chạy, điều chưa xác minh. Theo dõi thời gian trở lại công việc và số trường hợp đóng nhầm. Bản ghi chi tiết vẫn có thể lỗi thời khi code đã đổi.

## C5 · Meta — Bộ điều phối cần biết bao nhiêu?

[The Thin Orchestrator, 19/10/2026](https://engineering.fb.com/2026/10/19/ml-applications/thin-orchestrator-ai-agent-architecture/). Để thêm một cột dữ liệu qua ba kho mã, ba ngôn ngữ và tới sáu giai đoạn, nhóm ban đầu nạp nhiều quy tắc miền vào cùng agent. Hệ thống gặp lỗi khi ra môi trường thực.

Họ chuyển thứ tự các giai đoạn, kiểm tra trùng, thu thập đầu vào, rà cảnh báo và xác nhận kết quả sang bộ điều phối xác định. Logic đặc thù được tải lúc giao việc. Hơn 20 workflow dùng lại 14 agent chuyên trách. Đây là số thành phần của hệ thống được mô tả, không phải số agent chạy mỗi lần. Việc tái dùng workflow nên là hệ quả của nhiều nhiệm vụ giống nhau đã quan sát được.

**Bài tập.** Hai quy trình “mở thêm chỗ” và “giảm số chỗ” có thể dùng chung đọc quyền, báo giá, phê duyệt và đối soát. Trước khi giảm, cần kiểm tra số ghế đang dùng và quy tắc kỳ tính phí. Dùng [mẫu hợp đồng](06-orchestration.md) để thêm bước này cho riêng một quy trình. Nếu một hàm so sánh số ghế đủ dùng, không cần tạo agent chuyên trách mới.

## Hai cách phản biện báo cáo năng suất

1. **Đo người thay vì đếm PR.** [METR, 10/07/2025](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) phân bổ ngẫu nhiên điều kiện dùng AI trên 246 việc của 16 lập trình viên nguồn mở có kinh nghiệm ở repo quen thuộc. Thời gian hoàn thành tăng 19% trong thí nghiệm với công cụ đầu 2025. [Cập nhật 24/02/2026](https://metr.org/blog/2026-02-24-uplift-update/) mô tả thiên lệch khi người dùng AI thường xuyên ngại tham gia nhóm phải tắt AI hoặc bỏ qua việc họ rất muốn dùng AI. Ước lượng mới có khoảng tin cậy chứa cả 0. Không áp kết quả 19% cho một nhóm, model hay loại việc khác.
2. **Kiểm tra cả đề thi.** Trong [bài rà soát SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), OpenAI tìm thấy vấn đề đáng kể với test ở 59,4% **trong 138 bài được chọn vì model hay thất bại**. Không suy rộng tỷ lệ đó ra cả benchmark. Nếu test chỉ chấp nhận một tên hàm ẩn mà đặc tả cho phép cách khác, bạn có thể đang đo khả năng đoán đáp án. Ngược lại, nếu chỉ kiểm tra JSON mà không đo số lần gửi, bạn đang chấp nhận cả bản vá sai.

### Thí nghiệm ở một đội nhỏ

Chia việc theo loại và kích thước trước khi biết kết quả. Trong từng nhóm, bốc thăm giữa quy trình hiện tại và quy trình có agent nếu điều kiện cho phép. Một người không nên giải lại đúng bài vừa thấy rồi gọi đó là đối chứng độc lập. Ghi cả việc bỏ dở. Đo phút người làm, phút review, phút sửa, thời gian chờ, số lỗi mở lại trong một cửa sổ cố định và chi phí hạ tầng. Không cộng thời gian máy chạy song song vào phút người. Ghi phiên bản công cụ, kinh nghiệm, loại việc và yếu tố có thể gây nhiễu. Với mẫu nhỏ, trình bày từng ca và độ bất định.

**Điều kiện qua bài.** Chọn một cơ chế ở trên, nêu vấn đề nó giải quyết, một điều kiện khiến nó không đáng dùng, một phép đo kết quả và một tình huống có thể đánh lừa phép đo. Sau đó thực hiện [bài 07](07-coding.md).
