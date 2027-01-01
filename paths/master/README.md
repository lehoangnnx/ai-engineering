# Bản đồ kiến thức AI Software Engineer

[40 bài nền tảng và ứng dụng](../../practice/map.md) · [Xem đề lập trình](../../projects/systems/README.md) · [Đối chiếu JD](../../research/industry.md)

**[Dự án chạy thật từ đầu đến cuối](../../projects/field/README.md)** · [Đọc kết quả và giới hạn](../../projects/field/results.md). Mỗi bài D có liên kết đến xưởng tích hợp ngay dưới tiêu đề.

**Đã làm backend?** Mở [D1](D1.md) ngay. Một linh kiện xuất hiện trong hai tài liệu. Bạn đọc được tài liệu đầu, đồng nghiệp đọc được cả hai. Trợ lý có được tiết lộ tên dây chuyền sản xuất cho bạn không? Ghi dự đoán, chạy kiểm tra, rồi học phần truy xuất ở [H3](H3.md) để giải thích kết quả.

**Mới học lập trình?** Bắt đầu ở [01](../../lessons/01-python.md). Học 01–06 trước H1, 07–12 trước D1 và D2. Khi đọc đến thuật ngữ chưa rõ, quay về bài ở cột giữa. H1–H6 nối kiến thức giữa các bài cũ, D1–D7 yêu cầu viết mã và đưa ra quyết định có thể kiểm tra.

```mermaid
flowchart TD
  A["Python, SQL và kiểm thử"] --> B["Dữ liệu và ML"]
  A --> C["API và giao dịch"]
  B --> D["Transformer và suy luận"]
  D --> E["Truy xuất và ngữ cảnh"]
  C --> F["Tool, quyền và trạng thái"]
  E --> G["Thực hành theo hệ thống"]
  F --> G
  G --> H{"Đã định vị được lỗi?"}
  H -->|Dữ liệu hoặc model| I["Sửa dữ liệu hoặc hậu huấn luyện"]
  H -->|Luồng xử lý| J["Sửa hợp đồng và harness"]
  I --> K["Đánh giá, vận hành và bảo mật"]
  J --> K
  K -->|Còn lỗi| G
```

## Cơ chế bên trong hệ thống AI

| Bài chuyên sâu | Nên học trước | Bằng chứng tự kiểm tra |
|---|---|---|
| [H1 · Toán, dữ liệu và cách gỡ lỗi mô hình](H1.md) | [Toán](../../lessons/03-math.md), [ML](../../lessons/04-ml.md), [mạng sâu](../../lessons/05-deep-learning.md) | Tìm rò rỉ nhãn và tính tổn thất |
| [H2 · Transformer, đa phương thức và chi phí suy luận](H2.md) | [Attention](../../lessons/06-transformers.md), [GPU](../../lessons/17-inference.md), [đa phương thức](../../lessons/19-multimodal.md) | Dự toán KV cache, thiết kế thử tải |
| [H3 · Context Engineering, tìm kiếm và GraphRAG](H3.md) | [RAG](../../lessons/08-retrieval.md), [R1](../../deep/retrieval.md), [R2](../../deep/retrieval-lab.md) | Khoanh lỗi từ trang tài liệu đến câu trả lời |
| [H4 · Agent, MCP, A2A và thiết kế harness](H4.md) | [Tool](../../agents/03-tools.md), [MCP](../../deep/mcp/README.md), [phục hồi](../../agents/05-durability.md) | Chứng minh một lần duyệt chỉ có hiệu lực cho một phiên bản |
| [H5 · Post-training và chất lượng dữ liệu](H5.md) | [SFT](../../lessons/16-finetuning.md), [alignment](../../lessons/20-research.md) | Thiết kế dữ liệu, chọn phương pháp và đối chứng |
| [H6 · Đánh giá, bảo mật và vận hành AI](H6.md) | [Evals](../../lessons/09-evaluation.md), [quan sát](../../lessons/14-observability.md), [quyền](../../lessons/15-safety.md) | Quyết định giữ hoặc mở tính năng |

## Bảy hệ thống trong doanh nghiệp

| Bài lập trình | Học sâu theo nhu cầu | Hợp đồng phải giữ |
|---|---|---|
| [D1 · Enterprise RAG với nguồn có phân quyền](D1.md) | [H3](H3.md), [H6](H6.md) | Mọi cạnh suy luận đều có bằng chứng được phép xem |
| [D2 · Agent xử lý hoàn tiền và phê duyệt](D2.md) | [H4](H4.md), [W2](../../deep/workflows-lab.md) | Quyền và bản duyệt còn hiệu lực khi ghi |
| [D3 · IDP · Đối soát hóa đơn sau OCR](D3.md) | [H2](H2.md), [H3](H3.md) | Đúng từng dòng và đúng tổng |
| [D4 · Text-to-SQL · Hỏi đúng chỉ số kinh doanh](D4.md) | [SQL](../../lessons/02-data.md), [H6](H6.md) | Cùng định nghĩa, đúng phạm vi, không đếm trùng |
| [D5 · Coding agent · Kiểm chứng một bản sửa](D5.md) | [A7](../../agents/07-coding.md), [H4](H4.md) | Đủ bằng chứng độc lập trước khi duyệt |
| [D6 · Voice agent · Xử lý ngắt lời và độ trễ](D6.md) | [H2](H2.md), [I2](../../deep/serving-lab.md) | Dừng phát đúng lượt |
| [D7 · Tìm kiếm và gợi ý sản phẩm](D7.md) | [H1](H1.md), [H3](H3.md) | Xếp hạng đúng trong tập sản phẩm đủ điều kiện |

## Kiến trúc AI trong doanh nghiệp

**[Dự án xuyên suốt K1–K4](../../projects/refund/README.md)** · [Xem kết quả và lỗi](../../projects/refund/results.md). Khi đã chạy xong bài nhỏ, mở dự án Docker Compose và kiểm chứng toàn bộ luồng trên cùng một hồ sơ.

[Báo cáo InfoQ 2026 và cách áp dụng vào 7 dự án](../../projects/architecture/README.md). Chạy cả bốn thí nghiệm bằng `python3 -B projects/architecture/workshop.py`. Thời lượng gợi ý khoảng 3 giờ 20 phút, chưa gồm phần tự mở rộng.

| Bài | Nên đọc trước | Kết quả cần bảo vệ |
|---|---|---|
| [K1 · AI Gateway và quyền sử dụng ngữ cảnh](K1.md) | [H3](H3.md), [D1](D1.md) | Chọn đúng nơi xử lý khi model nội bộ gặp sự cố |
| [K2 · Khôi phục giao dịch khi mất phản hồi](K2.md) | [D2](D2.md), [W2](../../deep/workflows-lab.md) | Đối soát khi tiến trình dừng sau khi bên nhận đã ghi |
| [K3 · Từ điểm eval đến quyết định phát hành](K3.md) | [D5](D5.md), [D6](D6.md), [D7](D7.md) | Phân biệt cải thiện chỉ số với cải thiện sản phẩm |
| [K4 · Đặc tả, CALM và kiểm soát thay đổi do agent tạo](K4.md) | [K1](K1.md), [K2](K2.md), [K3](K3.md) | Phát hiện đường gọi sai và viết ADR |

## Chọn thứ tự theo vị trí

- **AI Software Engineer thiên về sản phẩm** học D1 → D2 → D3 → D4 → H6. Dùng [dự án báo giá](../../projects/quotes/README.md) để nối các phần thành một quy trình có giao dịch và xử lý lỗi.
- **Agent và Developer Tools** học H4 → D5 → D2 → H6. Bàn giao một bản sửa mà người khác tái hiện được từ phiên sạch.
- **ML, tìm kiếm và gợi ý** học H1 → D7 → H3 → H5 → H6. Đưa ra số đo trên nhóm khách chưa từng xuất hiện trong tập huấn luyện.
- **Nền tảng suy luận và voice** học H2 → D6 → H6. So thời gian tới âm thanh đầu tiên, đuôi độ trễ và số lượt phục vụ thành công dưới tải.

**Mức cần biết.** Với mọi nhánh, tự làm được kiểm thử, phân quyền, xử lý lỗi và đo chất lượng. Với hệ thống đã chọn, đi sâu đến cách tổ chức dữ liệu, giao diện, chi phí và phục hồi. Các chủ đề như LATS, MoE, huấn luyện phân tán và diffusion dành cho lúc bài toán đòi hỏi. Bảy hệ thống là khung luyện tập, không phải một thống kê thị trường.

## Cách học để có bằng chứng

Trong mỗi buổi, chọn một câu hỏi có thể sai, ghi dự đoán, chạy đối chứng, chỉ thay một cơ chế rồi tìm phản ví dụ. Giữ lại cả lần sai. Tự chấm bằng [phiếu bảo vệ](../../projects/systems/README.md#bao-ve). Hai ngày sau, đổi một giả định về dữ liệu hoặc quyền rồi làm lại mà không nhìn lời giải.

**Đang có 40 bài cũ?** Mã, URL và trạng thái từng bài vẫn giữ nguyên. Website tính tiến độ trên cả 57 bài. Các lệnh ôn tập bằng `practice/study.py` vẫn dành cho bộ 40 bài. Dùng `projects/systems/grade.py` cho bảy bài D. Bốn bài K dùng [bộ kiểm tra kiến trúc](../../projects/architecture/test_workshop.py).
