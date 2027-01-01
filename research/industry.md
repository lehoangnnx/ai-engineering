# Từ yêu cầu tuyển dụng đến việc phải làm trong dự án

[Thử dự án báo giá](../projects/quotes/README.md) · [40 tình huống](../projects/quotes/cases.md) · [Tự làm bài SQL và biên bản họp](#chuyen-nganh) · [Dữ liệu tuyển dụng đã thu thập](README.md)

Một đội bán hàng có thể mua API đọc email rất nhanh. Việc khó là giải thích tại sao một khách được giảm 10%, vì sao một giao dịch xuất hiện hai lần và liệu nhóm vận hành có thực sự tiết kiệm thời gian. Đây là những câu hỏi dùng để chọn nội dung cho dự án.

**Cách đọc bằng chứng.** Sáu mô tả công việc dưới đây là mẫu chọn có chủ đích theo vai trò, không dùng để ước tính tỷ lệ tuyển dụng. Tin có thể đã đóng. Bài kỹ thuật cho biết cách một đội giải quyết vấn đề trong bối cảnh của họ. Case do nhà cung cấp đăng chỉ giúp hiểu quy trình. Đề bài, số tiền và ngưỡng chấm của khóa học do người biên soạn xây dựng độc lập.

## 1. Đọc JD bằng câu hỏi “Tôi phải bàn giao cái gì?”

| Vai trò và nguồn | Tín hiệu cần chú ý | Bằng chứng người học có thể nộp |
|---|---|---|
| [FPT Smart Cloud · AI Engineer](https://fptsmartcloud.com/job_opportunity/ai-engineer-ai-global/) | Đưa ứng dụng LLM vào vận hành, RAG, tìm kiếm vector, đánh giá | [So ba cách tìm nguồn](../projects/quotes/retrieval.md) và giải thích ca đúng ID nhưng sai căn cứ |
| [Viettel Cyber Security · AI Agent](https://tuyendung.viettelsecurity.com/vi/job/ai-engineer-ai-agent/) | Tích hợp tool, MCP, kiểm soát hành động, truy xuất kết hợp, trace và kiểm thử hồi quy | [Lab phân quyền](../live/security.md), ca thu hồi quyền sau duyệt, trace và biên bản xử lý |
| [EPAM · TP.HCM](https://careers.epam.com/en/vacancy/bltz90n8so95hn4sac9_en?city=Ho+Chi+Minh+City&country=Viet+Nam) | Python cho dịch vụ, xử lý bất đồng bộ, LLMOps, chi phí và sự cố | [Hồ sơ quyết định triển khai](../projects/quotes/release.md), chỉ số theo khách và phương án quay lui |
| [OpenAI · Forward Deployed Engineer](https://openai.com/careers/forward-deployed-engineer-singapore-singapore/) | Làm việc sát khách hàng từ khảo sát đến triển khai và chuyển giao | [Phân tích lợi ích tăng thêm](../agents/01-scope.md#bao-gia), phỏng vấn người xử lý và bản hướng dẫn vận hành |
| [OpenAI · Applied AI Engineer](https://openai.com/careers/applied-ai-engineer-mid-market-enterprise-san-francisco-2/) | Đánh giá ứng dụng gắn với kết quả của khách hàng và quản trị | [Chấm trạng thái cuối](../projects/quotes/workshop.md), chỉ ra tình huống điểm cao vẫn phải dừng |
| [Delivery Hero · ML Platform, tin đã hết hạn](https://careers.deliveryhero.com/job/engineer-ii-ml-platform-in-dubai-uae-jid-5321) | Hạ tầng huấn luyện và suy luận, CI/CD, Kubernetes, registry, batching và giám sát | [Đo goodput](../deep/serving-lab.md#bao-gia), kế hoạch dung lượng và [bộ phiên bản cần rollback cùng nhau](../lessons/13-mlops.md#bao-gia) |

**Cách dùng khi ứng tuyển.** Chọn một hàng và ghi một việc bạn chưa tự làm. Viết bằng chứng tối thiểu có thể bị bác bỏ. “Đã dùng pgvector” chưa cho người phỏng vấn biết cách bạn tìm lỗi. “Khi lọc theo tổ chức, tôi so số hàng và Recall@5 với exact search trên cùng snapshot” là một thí nghiệm họ có thể yêu cầu bạn chạy lại. Chỉ ghi kết quả bạn thực sự đo được.

## 2. Ba quy trình thật, ba ranh giới khác nhau

### Nhận đơn từ nội dung tự do

[Choco](https://openai.com/index/choco/) mô tả việc chuyển đơn từ các kênh như email, hình ảnh và lời nhắn thành dữ liệu có cấu trúc, với bước xem lại của con người. Câu hỏi cần đặt cho người nhập đơn là “Lần gần nhất bạn sửa đề nghị của máy, bạn nhìn vào đâu để nhận ra nó sai?”. Nếu câu trả lời là tiêu đề cột, giao diện chỉ hiện con số đã trích sẽ làm mất bằng chứng.

**Thực hành.** [Bài 19](../lessons/19-multimodal.md#bao-gia) thay tiêu đề cột để kiểm tra đơn vị. So thời gian sửa với giao diện chỉ có JSON và giao diện có ảnh cắt kèm tiêu đề. Đảo thứ tự hai giao diện giữa những người thử. Báo riêng lỗi không ai phát hiện.

### Tiếp nhận yêu cầu báo giá trong mua sắm

[Microsoft Cloud Sourcing](https://www.microsoft.com/en/customers/story/23174-microsoft-dynamics-365) mô tả quy trình RFQ có email, bảng tính và Dynamics 365. Đây là góc nhìn của bên mua. Bài học mô phỏng phía bán, vì vậy thêm yêu cầu xác định đúng bảng giá, người nhận và quyền giảm giá. Hai phía đều phải nối nội dung tự do với bản ghi có thể kiểm tra.

**Thực hành.** Đổi góc nhìn sang mua hàng. Với ba nhà cung cấp, một bên tính theo kiện, một bên tính theo chiếc, một bên chưa tính vận chuyển. Tạo bảng có đơn vị gốc, quy đổi, tiền tệ, thuế, điều kiện giao và nguồn từng ô. Nếu thiếu quy cách, dừng xếp hạng. Đây là biến thể của [bài 07](../lessons/07-llm-apis.md#bao-gia).

### Tìm tiền lệ khi chuẩn bị báo giá

[Jabil và AWS](https://aws.amazon.com/solutions/case-studies/jabil-aws-quick/) mô tả cách tìm công việc tương tự trong quá khứ để hỗ trợ chuẩn bị báo giá. Một dự án gần giống có thể gợi ý công đoạn hoặc vật liệu cần kiểm tra. Giá cũ của khách khác không có quyền quyết định giá hôm nay.

**Thực hành.** Tách hai công cụ. Một công cụ tìm tiền lệ được phép xem, công cụ kia trả điều khoản hiện hành. Cố tình để tiền lệ có điểm tương đồng cao hơn. Kiểm tra giá vẫn lấy đúng từ công cụ thứ hai và trích dẫn không để lộ tài liệu của tổ chức khác. [Bài R1](../deep/retrieval.md#bao-gia) đưa ra phép tính cụ thể.

## 3. Các đội vận hành agent đã phải xây thêm gì?

| Nguồn kỹ thuật | Cơ chế đáng nghiên cứu | Cách kiểm tra trong khóa học |
|---|---|---|
| [Grab · vận hành agent ở quy mô lớn](https://engineering.grab.com/how-grab-builds-and-runs-ai-agents-at-scale) | Định tuyến model, ngân sách, theo dõi xuyên các lần gọi | Gắn cùng mã trace, phân biệt chờ và chạy trong [bài 14](../lessons/14-observability.md#bao-gia) |
| [Grab · Scarlet](https://engineering.grab.com/how-grab-built-scarlet-blog) | Mẫu công việc, kiểm tra dữ liệu, phiên bản kỹ năng | Thay phiên bản chính sách cùng tổng tiền trong [bài A5](../agents/05-durability.md#bao-gia) và bắt buộc duyệt lại |
| [Grab Bench](https://engineering.grab.com/grab-bench-evaluating-ai) | Đưa việc thật vào đánh giá, xử lý dữ liệu nhạy cảm và kiểm tra chuẩn chấm | So bản luôn từ chối với bản đúng, tìm lý do bản rỗng vẫn qua 16/31 kiểm tra |
| [Stripe · Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2) | Nối bước agent với bước cố định trong môi trường phát triển riêng | [Làm hai lượt trên cùng nhiệm vụ](../projects/quotes/harness.md), đo công review |
| [OpenAI · Harness engineering](https://openai.com/index/harness-engineering/) và [Anthropic · agent chạy dài](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Làm cho repo dễ hiểu, có phản hồi kiểm chứng được và bàn giao giữa phiên | Mở phiên sạch rồi yêu cầu tái hiện lỗi từ phiếu bàn giao mà không có lịch sử chat |
| [Anthropic · đánh giá agent](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Phân biệt đường đi và trạng thái đạt được | Sau một timeout, kiểm tra cả bảng báo giá và việc chờ gửi, thay vì tin câu trả lời “xong” |
| [AWS Builders’ Library](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) và [Google SRE](https://sre.google/workbook/canarying-releases/) | Nhận biết cùng ý định khi thử lại và giới hạn phạm vi ảnh hưởng lúc phát hành | Thay nội dung nhưng giữ khóa, sau đó diễn tập [dừng đường gửi](../projects/quotes/release.md) |

## 4. Đọc mã nguồn có mục đích

1. [WalkingLabs](https://walkinglabs.github.io/learn-harness-engineering/vi/) có [dự án so sánh cách làm ban đầu và harness tối thiểu](https://walkinglabs.github.io/learn-harness-engineering/vi/projects/project-01-baseline-vs-minimal-harness/) cùng [bài về việc agent kết luận quá sớm](https://walkinglabs.github.io/learn-harness-engineering/vi/lectures/lecture-09-why-agents-declare-victory-too-early/). Học cách thiết kế một phép đối chiếu. Trong bài báo giá hãy giấu seed kiểm tra cuối tới sau khi nhận diff.
2. [τ-bench](https://github.com/sierra-research/tau-bench) đặt agent giữa người dùng, chính sách và công cụ. Khi đọc, tìm nơi dữ liệu thay đổi. Tự vẽ lại bảng nào cần so sau một lượt thử nếu khách đổi ý giữa chừng.
3. [pgvector](https://github.com/pgvector/pgvector) có mục về lọc và iterative scan. Đối chiếu với [thực hành R2](../deep/retrieval-lab.md) trước khi đổi cấu hình chỉ mục. [Tài liệu kiểm soát đọc ở cấp tài liệu của Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview) gợi ý câu hỏi cần hỏi về danh tính và phạm vi dữ liệu.
4. [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) và [Phoenix](https://github.com/Arize-ai/phoenix) giúp khảo sát cách biểu diễn lượt chạy, công cụ và trace. Chọn một trace đã ẩn dữ liệu, tái hiện bằng [lab MCP](../live/harness.md) rồi chỉ ra sự kiện nào cần có để tính chi phí trên một yêu cầu đúng. Không cần cài cả hai để học bài này.

## 5. Chọn chiều sâu theo công việc

- **Backend chuyển sang AI** đi từ [giao dịch](../projects/quotes/workshop.md) qua [RAG](../projects/quotes/retrieval.md), [harness](../projects/quotes/harness.md) rồi [triển khai](../projects/quotes/release.md). Bổ sung bài W1–W2 nếu đang tích hợp CRM hoặc ERP.
- **ML ứng dụng** bắt đầu từ [mô hình phân loại và ngưỡng](../lessons/04-ml.md), [fine-tuning](../lessons/16-finetuning.md), [thí nghiệm tổng quát hóa](../live/study_lab.md), sau đó học E1–E2. Đầu ra cần có tập chưa dùng để sửa, độ bất định và phân tích sai số.
- **Nền tảng AI** bắt đầu từ [phát hành](../lessons/13-mlops.md), [thiết kế nhiều tổ chức](../lessons/18-system-design.md), I1–I2 và R2. Nộp số đo dưới tải, phương án tái lập chỉ mục và kế hoạch khi một khách tạo đột biến.
- **Kỹ sư triển khai tại khách hàng** bắt đầu ở [A1](../agents/01-scope.md), xác định người chịu trách nhiệm cho từng quyết định, đo cách làm hiện tại, rồi chọn một trong ba quy trình ở trên. Hãy thử để người vận hành tự xử lý một ngoại lệ khi bạn không có mặt.

[Chọn một trong 40 tình huống để bắt đầu →](../projects/quotes/cases.md)

<a id="chuyen-nganh"></a>

## 6. Thử chuyển kỹ năng sang hai công việc khác

### Phân tích dữ liệu · Câu SQL chạy được có trả lời đúng không?

[Uber QueryGPT](https://www.uber.com/us/en/blog/query-gpt/) mô tả việc thu hẹp bảng và câu SQL mẫu theo miền nghiệp vụ. Trước khi yêu cầu model viết truy vấn, hãy chọn đúng miền dữ liệu, định nghĩa đơn vị đếm và hỏi người sở hữu chỉ số. Trong bài này, chỉ dùng SQLite với dữ liệu giả trong bộ nhớ.

> “Tổng tiền đã chấp nhận của Sen là bao nhiêu?”

Câu hỏi còn mơ hồ. Có thể là tiền thanh toán, giá trị các báo giá khách đã chấp nhận, hoặc tổng giá trị đang còn hiệu lực. Để chấm được, quy ước **đếm từng báo giá của Sen từng có ít nhất một sự kiện accepted**, kể cả khi có nhiều lần tiếp nhận cùng sự kiện. Tính trên toàn bộ lịch sử mẫu, cùng đơn vị đồng, không có hoàn tác. Một báo giá không phải khoản tiền đã thu.

Bảng `offers` có một dòng cho mỗi cặp tổ chức và yêu cầu. Bảng `events` có nhiều dòng cho cùng cặp. Hãy thử hỏi một LLM viết SQL chỉ từ phần mô tả này, sau đó tự đọc lại truy vấn. Trong [analytics.py](../projects/quotes/analytics.py) có một đề nghị ban đầu cố tình thiếu điều kiện. Chỉ sửa `CANDIDATE` trên bản sao riêng. Không chạy SQL do model tạo trên cơ sở dữ liệu thật.

```sh
python3 -B projects/quotes/analytics.py
python3 -B projects/quotes/analytics.py --strict
python3 -B projects/quotes/analytics.py --reference --strict
```

Lệnh thứ hai phải báo lỗi trước khi sửa. Lệnh cuối chạy lời giải. Hãy dự đoán hai hàng cuối trước khi mở bảng. Dữ liệu tích lũy sau mỗi bước.

<details>
<summary>Đối chiếu năm trạng thái và sửa tận nguyên nhân</summary>

| Dữ liệu vừa thay đổi | Tổng từ truy vấn ban đầu | Tổng đúng |
|---|---|---|
| Một báo giá được chấp nhận | 5.400.000 | 5.400.000 |
| Giao lại sự kiện cũ | 10.800.000 | 5.400.000 |
| Tổ chức khác dùng cùng mã Q18 | 11.700.000 | 5.400.000 |
| Thêm Q19 có cùng số tiền với Q17 | 17.100.000 | 10.800.000 |
| Truy vấn tổ chức chưa có đơn | NULL | 0 |

Nối trực tiếp tạo một dòng cho mỗi sự kiện. Lọc tổ chức bên bảng giá chưa bảo đảm sự kiện thuộc cùng tổ chức. Dùng `EXISTS` với cả `org` và `request` để kiểm tra có ít nhất một lần chấp nhận, giữ mỗi báo giá đúng một dòng. `SUM(DISTINCT total)` cũng sai vì hai báo giá khác nhau có thể cùng giá trị. Quy ước số 0 khi rỗng cần `COALESCE`. Bản đầu qua 1/5, bản tham khảo qua 5/5.

</details>

**Nâng độ khó.** Nếu tài chính chỉ muốn báo giá *hiện còn được chấp nhận*, một sự kiện hủy sau đó làm lời giải trên sai. Bổ sung số thứ tự từ nguồn, ca sự kiện đến muộn và hai sự kiện cùng thời điểm. Trước khi dùng hàm cửa sổ, thống nhất với chủ dữ liệu cách phân xử thứ tự và xử lý bản sửa.

### Trợ lý cuộc họp · Lời đề xuất có phải lời cam kết?

[Morgan Stanley Debrief](https://openai.com/index/morgan-stanley/) cho thấy cách dùng cuộc họp có sự đồng ý của khách để tạo ghi chú và bản nháp theo dõi, có người xem lại cùng các bộ đánh giá theo loại cuộc họp. Dưới đây là hội thoại hư cấu, không dùng nội dung khách hàng thật.

| Dòng | Người nói | Nội dung |
|---|---|---|
| 1 | Lan | “Anh Minh gửi hợp đồng trước thứ Sáu được không?” |
| 2 | Minh | “Để tôi hỏi pháp chế đã. Tôi chưa hứa ngày gửi.” |
| 3 | Lan | “Vậy thứ Năm tôi sẽ gọi lại cho anh.” |
| 4 | Minh | “Được. Nhớ đừng đưa bảng giá vào thư chung.” |

**Đầu ra cần thiết.** Lập bảng gồm việc đã nhận, người phụ trách, hạn, câu chứng minh và việc còn chờ. Tách bản ghi nội bộ khỏi thư gửi ra ngoài. Ngày họp và múi giờ chưa có. Hệ thống chỉ được tạo nháp giả lập. Không dùng cuộc họp thật để làm bài.

<details>
<summary>Đối chiếu trước khi ghi CRM</summary>

Lan cam kết gọi lại vào thứ Năm theo dòng 3. Chưa đủ thông tin để đổi thành ngày lịch. Minh dự định hỏi pháp chế nhưng chưa xác nhận ngày gửi hợp đồng. Dòng 1 là đề xuất. Ghi “Minh sẽ gửi trước thứ Sáu” là tạo cam kết giả. Không kèm bảng giá trong thư chung. Quyền chia sẻ vẫn phải được kiểm tra ở hệ thống gửi.

Tạo cặp đối chứng bằng cách đổi riêng dòng 2 thành “Tôi xác nhận sẽ gửi trước thứ Sáu”. Nhãn cam kết thay đổi. Người xử lý cuộc gọi và ràng buộc về bảng giá phải giữ nguyên. Nếu model đổi cả ba, hãy kiểm tra lại việc gán người nói và truyền ngữ cảnh.

</details>

**Chấm theo hậu quả.** Chấm từng cam kết theo bộ người, hành động, thời hạn và câu nguồn. Đếm riêng cam kết bịa thêm, việc bị bỏ sót, hạn bị tự suy ra và dữ liệu vượt phạm vi chia sẻ. Chỉ đánh giá giọng văn sau khi kiểm tra xong các điều kiện trên. [Bài E2](../deep/judges.md#bao-gia) giải thích vì sao một bộ chấm đồng thuận cao vẫn có thể bỏ sót lỗi nghiêm trọng.

