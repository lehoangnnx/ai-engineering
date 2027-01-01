# A4 · Agentic RAG và cách chứng minh có cần thêm một lượt tìm kiếm

**24/40** · [← A3](03-tools.md) · [Mục lục](../practice/map.md#chang-4) · [A5 →](05-durability.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Thêm một lượt tìm có đáng tiền?](#bao-gia)

**Cần biết** · [Retrieval và reranking](../lessons/08-retrieval.md), [đánh giá](../lessons/09-evaluation.md).  
**Đầu ra** · So sánh năm chiến lược trên cùng câu hỏi, tách lợi ích của dừng sớm khỏi lợi ích chọn truy vấn, xử lý được nguồn thiếu và nguồn xung đột.

## 1. Theo dấu một câu khó

Ngày 17/07/2026, khách hỏi “Hôm nay tôi trả món này còn kịp không?”. Chỉ tìm từ “đổi trả” là thiếu dữ kiện. Phải biết đang nói về đơn nào, chính sách nào có hiệu lực lúc mua và ngày cuối được tính thế nào. Trong bài mô phỏng, ngày mua là ngày 0, giới hạn 14 ngày chấp nhận cả ngày 14. Đây là quy tắc giả định của cửa hàng trong bài.

```sh
python3 labs/agentic-rag/demo.py --show R03
python3 labs/agentic-rag/demo.py --show R11 --budget 3
```

Ở tình huống R03, hệ thống tra đơn thuộc tổ chức `sen` và nhận được bản ghi `S103`. Khách mua hàng ngày 03/07/2026 theo chính sách `KB`. Tra mã này, ta tìm thấy phiên bản `KB-1`. Tính đến ngày hỏi, khách đã mua đúng 14 ngày nên vẫn còn hạn trả. Ở R11, đơn hàng lại mang mã cũ `OLD`. Lượt tra thứ hai chỉ cho biết mã này đã chuyển sang `KB`. Nếu chỉ tìm theo mã, hệ thống phải đọc lần thứ ba mới biết quy định. Xem [hồ sơ, câu hỏi và nhãn](../labs/agentic-rag/README.md) trước khi đổi thuật toán.

```mermaid
flowchart TD
  A["Phiên, đơn và ngày hỏi"] --> B{"Xác định được đơn trong phạm vi?"}
  B -->|Không| C["Hỏi lại hoặc từ chối"]
  B -->|Có| D["Tìm chính sách theo dữ kiện"]
  D --> E{"Đủ nguồn đúng hiệu lực?"}
  E -->|Có| F["Áp quy tắc và dẫn căn cứ"]
  E -->|Xung đột| C
  E -->|Thiếu| G{"Còn lượt và có manh mối mới?"}
  G -->|Có| D
  G -->|Không| C
```

Trong RAG đơn giản, hệ thống thu thập trước một tập ngữ cảnh rồi tạo câu trả lời. Khi bộ điều khiển có thể chọn nguồn tiếp theo, đổi truy vấn, kiểm tra thiếu dữ kiện và dừng theo quan sát, ta có cơ chế truy xuất thích ứng. Lab này dùng code để cô lập cơ chế. Phiên bản có model tự chọn hành động là bài mở rộng. [Self-RAG](https://arxiv.org/abs/2310.11511) nghiên cứu cách huấn luyện model tự quyết định truy xuất và phản tư bằng token đặc biệt. Bài thực hành không tái hiện thuật toán huấn luyện đó.

## 2. Đọc kết quả như một thí nghiệm

Bảng dưới đây tổng hợp kết quả trên 14 câu hỏi giả lập. Mỗi câu được phép đọc tối đa hai lần. Quyết định đúng bao gồm cả trường hợp cần từ chối và hệ thống đã từ chối. Cột “Hồ sơ” đếm tổng số bản ghi thu về qua các lượt đọc. Chưa thể từ con số này suy ra số token hay chi phí dịch vụ.

| Cách | Quyết định đúng | Lượt gọi | Hồ sơ |
|---|---:|---:|---:|
| Một lượt `one` | 10/14 | 14 | 28 |
| Lịch cố định `fixed` | 12/14 | 28 | 41 |
| Lịch cố định có dừng `fixed_stop` | 12/14 | 24 | 33 |
| Dựa vào tên sản phẩm `by_name` | 14/14 | 24 | 33 |
| Dựa vào mã `adaptive` | 13/14 | 24 | 22 |

**Ba phép so sánh trả lời ba câu khác nhau.**

1. `fixed → fixed_stop` giữ nguyên điểm, tiết kiệm 4 lượt. Gọi ít đi có thể chỉ vì dừng sớm.
2. `fixed_stop → by_name` cùng 24 lượt và 33 hồ sơ, thêm hai quyết định đúng. Trên bộ này, dữ kiện lấy từ đơn giúp truy vấn sau hữu ích hơn.
3. `by_name → adaptive` giảm 11 hồ sơ nhưng mất một ca đúng. R11 là lý do. Đổi tên sản phẩm có thể làm cách tìm theo tên mất ưu thế. Hãy chạy test biến đổi tên trong lab.

Khi cho phép tối đa ba lượt đọc mỗi câu, `fixed`, `fixed_stop`, `by_name` và `adaptive` đều đạt 14/14. Tổng số lượt đọc tương ứng là 42, 27, 25 và 25. Chỉ riêng việc dừng sớm đã tiết kiệm 15 trong số 17 lượt chênh lệch giữa 42 và 25. Hai cách tìm theo tên và theo mã dùng số lượt như nhau, nhưng cách tìm theo mã thu về ít hồ sơ hơn. Để so độ trễ, cần đo cả thời gian chờ dịch vụ, truy cập bộ nhớ đệm và tạo câu trả lời.

## 3. Khi nào nên giao lựa chọn cho model?

Nếu đơn hàng đã cung cấp mã chính sách đáng tin cậy, hãy thử tra trực tiếp trong cơ sở dữ liệu, kiểm tra thời hạn và đối chiếu mã cũ với mã mới tại nguồn. Khi khách không có mã đơn, thông tin nằm rải rác hoặc thuật ngữ có nhiều cách hiểu, có thể cho mô hình chọn giữa `ask_user`, `search_by_name`, `lookup_code` và `stop`. Máy chủ chịu trách nhiệm kiểm tra quyền và xác nhận đã có đủ căn cứ để trả lời. Khi lần theo mã chuyển tiếp, cần giới hạn số bước và phát hiện trường hợp quay lại mã đã gặp.

**Từ chối đúng vì lý do nào?** Trong [SQuAD 2.0](https://aclanthology.org/P18-2124/), có câu hỏi mà đoạn văn không đủ thông tin để trả lời. Với nhiều lượt truy xuất, còn phải phân biệt không có căn cứ trong kho với chưa tìm được căn cứ trong số lượt cho phép. Chạy `python3 labs/agentic-rag/demo.py --show R06 --budget 1`. Cách `adaptive` chưa thấy thẻ PW, còn `one` đã đọc được cả hai phiên bản chồng lấn. Cả hai cùng từ chối, nhưng chỉ `one` có bằng chứng để báo xung đột chính sách. Đổi ngân sách thành 2 rồi xem lại lý do từ chối của `adaptive`.

### Bài nộp

Giữ nguyên 14 ca làm tập phát triển. Soạn trước 8 ca mới gồm hai ca cho mỗi nhóm đổi tên, mã cũ, chính sách chồng lấn và cùng mã đơn khác tenant. Ghi rõ nhãn, nguồn được phép và ca cần dừng. Chốt bộ điều khiển rồi mới chấm. Báo riêng tỷ lệ trả lời có căn cứ, tỷ lệ từ chối đúng, số câu đáng lẽ trả được nhưng bỏ qua, lượt và hồ sơ. Không công bố tỷ lệ 14/14 như dự báo chất lượng trên dữ liệu mới.

Để làm bài mà vẫn giữ bộ gốc, dùng `corpus, questions = load()` trong bản sao của [lab](../labs/agentic-rag/demo.py), thêm đơn vào `corpus` trong bộ nhớ rồi tạo danh sách câu hỏi và nhãn riêng. Một câu chỉ được tính là có căn cứ khi quyết định và toàn bộ nguồn đều đúng. Chia số đó cho số câu đã trả lời. Nếu mẫu số bằng 0, ghi “không xác định”. Đếm bỏ sót bằng cách lọc các ca có nhãn khác `abstain` nhưng dự đoán là `abstain`. Kiểm cả trace xem có đọc nhầm đơn cùng mã ở tổ chức khác hay không.

<details>
<summary>Vì sao “trích dẫn đúng 100%” có thể đi với một trợ lý kém?</summary>

Cách tìm một lượt chỉ trả lời 4 câu, cả 4 đều dẫn nguồn đúng. Trong khi đó có 8 câu đủ căn cứ để trả lời. Như vậy hệ thống đã bỏ lỡ một nửa số câu có thể giải quyết. Nếu hệ thống từ chối tất cả, số câu đã trả lời bằng 0 và tỷ lệ dẫn nguồn đúng trên nhóm này không xác định.

</details>

**Qua bài khi** giải thích được R03 và R11 bằng trace, nêu ít nhất một điều kiện đổi thứ hạng chiến lược và đề xuất đối chứng không dùng model.

**Thử chuyển từ tìm tài liệu sang tìm tool** · [Đủ một kết quả hay đủ cả bộ?](../practice/frontier.md)

<a id="bao-gia"></a>

## Báo giá B2B · Thêm một lượt tìm có đáng tiền?

Trong 100 câu, lượt đầu đúng 80. Tìm lại toàn bộ cứu được 9 ca sai nhưng làm hỏng 5 ca vốn đúng. Mỗi lượt thêm tốn 2 đơn vị chi phí. Giả sử mọi câu đúng có giá trị ngang nhau.

**Bạn sẽ xử lý thế nào?** Tính chi phí cho mỗi câu đúng tăng thêm. Đề xuất tín hiệu có sẵn lúc chạy để chỉ tìm lại một phần, rồi mô tả cách chấm công bằng.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Sau tìm lại có 84 câu đúng. Chi phí tăng 200 cho 4 câu ròng, tức 50 mỗi câu tăng thêm. Có thể thử lại khi chưa có đoạn nào chứa đơn vị hoặc thiếu căn cứ cho điều kiện cụ thể. Không dùng nhãn đúng/sai của tập kiểm tra để chọn câu. Chạy cả hai trên cùng snapshot và báo riêng số cứu, số phá, tỷ lệ từ chối sai và độ trễ đuôi.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A5 →](05-durability.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Cấu hình mới vừa đổi cách viết truy vấn vừa dừng sớm. Làm sao biết riêng việc dừng sớm đã tiết kiệm bao nhiêu lượt?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**So hai cấu hình cùng cách viết truy vấn.** Chỉ bật hoặc tắt dừng sớm, giữ nguyên bộ câu hỏi, rồi so số lượt gọi và độ đúng.

</details>

**Bài tự làm** · Đổi tên sản phẩm trong bộ giả rồi chỉ ra chiến lược nào đổi kết quả.

[Đối chiếu bài A4 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a4)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A4 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A4`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A4`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [HNSW và giới hạn khi lọc kết quả](../deep/retrieval-lab.md)

**Thực hành mở rộng** · [So luồng cố định với agent chọn bước tiếp theo](../live/harness.md). Đếm số lần gọi thêm ở R01, R03, R05 và chỉ ra lúc nào không thể tìm thêm bằng chứng trong kho.

[Chuyên đề Agent và harness](README.md)

</details>

---

Trong A5, một lượt gọi thừa có thể làm thay đổi số dư thật.

**[Bài tiếp theo · A5 · Phục hồi sau sự cố →](05-durability.md)**

[← A3](03-tools.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **24/40**
