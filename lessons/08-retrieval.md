# 08 · Retrieval và RAG có căn cứ

**08/40** · [← 07](07-llm-apis.md) · [Mục lục](../practice/map.md#chang-2) · [09 →](09-evaluation.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Đúng mã trích dẫn đã đủ chưa?](#bao-gia)

Cần hiểu vector, chuỗi văn bản và tập dev/test.

**Mục tiêu.** Thiết kế bộ tìm kiếm có kiểm soát quyền truy cập, tự tính kết quả khi kết hợp nhiều cách tìm kiếm (hybrid search) và phân biệt ba lỗi dễ bị gộp chung thành “AI bịa”.

## 1. Từ lúc nhận tài liệu đến lúc trả lời câu hỏi

Khi khách hỏi về chính sách, hệ thống tra cứu tài liệu trong kho rồi cung cấp những đoạn liên quan cho mô hình để soạn câu trả lời. Đó là ý tưởng chính của RAG (retrieval-augmented generation). Bài báo RAG ban đầu mô tả một kiến trúc huấn luyện cụ thể. Trong thực tế, người ta còn dùng tên gọi này cho nhiều cách kết hợp truy xuất tài liệu với sinh câu trả lời.

```mermaid
flowchart TD
  A["Kho tài liệu"] --> B["Chuẩn hóa và chia đoạn"]
  B --> C["Lập chỉ mục cùng metadata"]
  D["Câu hỏi và quyền đã xác thực"] --> E["Giới hạn phạm vi"]
  C --> E
  E --> F["Tìm theo từ"]
  E --> G["Tìm theo vector"]
  F --> H["Gộp thứ hạng"]
  G --> H
  H --> I{"Đủ bằng chứng?"}
  I -->|Có| J["Trả lời kèm nguồn"]
  I -->|Thiếu| K["Hỏi lại hoặc từ chối"]
```

**Khi lập chỉ mục.** Gán mã ổn định cho tài liệu, phiên bản và từng đoạn. Lưu tiêu đề, mục chứa đoạn văn, ngày hiệu lực và phạm vi truy cập. Khi văn bản đổi, hãy loại bỏ hoặc đánh dấu hết hạn các đoạn cũ. Nếu chuyển sang bộ mã hóa (encoder) khác, cần quản lý phiên bản chỉ mục và tạo lại các vector tương ứng. Dù cùng số chiều, hai bộ mã hóa vẫn có thể tạo ra những không gian vector không tương thích.

**Khi nhận câu hỏi.** Xác định tổ chức và thời điểm từ nguồn đáng tin cậy. Chỉ cho phép các tài liệu đúng phạm vi truy cập đi tới mô hình, dịch vụ xếp hạng bên ngoài, nhật ký hoặc bộ nhớ đệm dùng chung. Kiểm tra lại quyền khi đọc. Nếu khóa bộ nhớ đệm chỉ chứa nội dung câu hỏi, hai tổ chức hỏi cùng một câu có thể nhận nhầm kết quả của nhau.

## 2. Chia đoạn và lập chỉ mục

Nếu quy định “hoàn trong 14 ngày” và ngoại lệ “trừ gói tùy chỉnh” nằm ở hai đoạn khác nhau, mô hình có thể chỉ thấy nửa đầu. Hãy bắt đầu bằng các đoạn trọn nghĩa, kèm tiêu đề và điều kiện áp dụng. Khi phát hiện thông tin thường bị cắt ở ranh giới giữa hai đoạn, thử cho các đoạn liền kề dùng chung một phần nội dung (overlap). Nếu phần trùng quá dài, những đoạn gần như giống nhau có thể chiếm hết các vị trí đầu (top-k).

Để so sánh hai cách chia đoạn, dùng cùng một bộ câu hỏi và ghi lại số đoạn tạo ra, tỷ lệ tìm đúng và số token đưa vào ngữ cảnh. Thử cả câu tiếng Việt có dấu, không dấu và cách gọi tắt. Chuẩn hóa Unicode về dạng NFC trước khi so sánh. Bỏ dấu có thể giúp tìm được nhiều kết quả hơn nhưng cũng khiến “ma”, “má” và “mã” trở nên khó phân biệt.

## 3. Ba kiểu tín hiệu

| Cách làm | Cơ chế | Điểm yếu cần thử |
|---|---|---|
| BM25 | Từ hiếm thường đóng góp nhiều điểm hơn. Điểm tăng chậm dần khi một từ lặp lại và có điều chỉnh theo độ dài đoạn | Câu dùng từ khác hẳn tài liệu, cách tách từ tiếng Việt |
| Dense retrieval | Bộ mã hóa biến câu hỏi và đoạn văn thành vector. Hệ thống so sánh chúng bằng thước đo phù hợp với mô hình | Mã sản phẩm, số, phủ định, cặp câu cùng chủ đề nhưng khác ý |
| Cross-encoder | Mô hình đọc đồng thời câu hỏi và một đoạn ứng viên để chấm lại mức độ phù hợp | Tốn thời gian khi có nhiều ứng viên, không thể chọn tài liệu đã bị loại ở bước trước |

Cosine của hai vector khác 0 bằng tích vô hướng chia cho tích hai độ dài. Với (1, 0) và (3, 4), cosine bằng 0,6. Thay (3, 4) bằng (30, 40) vẫn cho 0,6. Nếu mô hình dùng tích vô hướng (dot product), việc chuẩn hóa vector có thể làm thay đổi thứ tự kết quả. Trên tập nhỏ, hãy tính điểm cho mọi tài liệu trước. Khi thử chỉ mục gần đúng như HNSW, so sánh xem hai cách tìm kiếm có bao nhiêu kết quả chung trong top-k. Đo thêm độ trễ, bộ nhớ và chi phí cập nhật. Hai cách tìm kiếm có thể trả về cùng một danh sách nhưng người đọc vẫn thấy danh sách đó không phù hợp.

## 4. Gộp theo hạng bằng RRF

Điểm từ vựng và cosine có thang khác nhau. Reciprocal Rank Fusion cho tài liệu x một đóng góp `1 / (k + hạng)` từ mỗi danh sách chứa nó, hạng bắt đầu từ 1. Cộng điểm rồi sắp xếp giảm dần. Dùng k = 10 cho ví dụ nhỏ, chọn k trên dev khi triển khai.

```python
from collections import defaultdict

def rrf(rankings, k=10):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, doc in enumerate(dict.fromkeys(ranking), start=1):
            scores[doc] += 1 / (k + rank)
    return sorted(scores, key=lambda d: (-scores[d], d)), scores

order, scores = rrf([["A", "B", "C"], ["B", "D", "A"]])
assert order == ["B", "A", "D", "C"]
assert abs(scores["B"] - (1/12 + 1/11)) < 1e-9
print(order)
```

B đứng thứ hai khi tìm theo từ khóa và thứ nhất khi tìm theo vector. A lần lượt đứng thứ nhất và thứ ba. B có tổng điểm RRF cao hơn dù ta chưa biết điểm gốc. Tuy nhiên, nếu cả hai cách tìm kiếm đều xếp một đoạn không phù hợp ở thứ hạng cao, RRF vẫn có thể đưa đoạn đó lên đầu. Hãy lưu kết quả của từng cách tìm để truy nguyên lỗi.

**Từ “đúng” đang đếm gì?** Với danh sách `[D, C, A]` và hai tài liệu đúng `{A, C}`, hai vị trí đầu chứa một tài liệu đúng. Precision@2 là 1/2 vị trí, Recall@2 là 1/2 tài liệu cần tìm. Mở rộng lên ba vị trí thì precision thành 2/3, recall thành 2/2. Nếu không có tài liệu đúng trong phạm vi người hỏi, tách câu đó ra để chấm khả năng từ chối.

## 5. Từ tìm đúng tới trả lời đúng

Khi câu trả lời sai, hãy kiểm tra ba khả năng. Tài liệu có thể chưa được lập chỉ mục, đoạn cần thiết có thể bị xếp quá thấp hoặc mô hình có thể suy diễn vượt quá bằng chứng. Thử đưa thẳng đoạn chuẩn do người chấm chọn vào ngữ cảnh. Nếu lỗi biến mất, hãy xem lại cách tìm kiếm và chọn đoạn đưa vào mô hình. Nếu lỗi vẫn còn, kiểm tra tài liệu, nhãn, chỉ dẫn và bước sinh câu trả lời. Một trích dẫn có thật chưa chắc đã chứng minh được điều mô hình khẳng định.

Trong [lab chính sách](../labs/policy-rag-vi/README.md), có hai tài liệu cùng tên về bảng kê, một bên dùng CSV và bên kia dùng XLSX. Kiểm thử với cùng câu hỏi, đổi tổ chức trong danh tính tin cậy. Thử ngày cuối và đầu hai phiên bản chính sách liên tiếp.

**Dựng hai danh sách cho bài tập 3.** [RRF](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion) cần các danh sách đầu vào. Lab đã có BM25. Bạn có thể tạo danh sách thứ hai chỉ bằng tiêu đề, không cần tải mô hình.

1. Dùng tám câu trong [dev](../labs/policy-rag-vi/data/dev.jsonl). Đọc từng dòng JSON thành một đối tượng Python. Với mỗi câu, gọi `retrieve` trong [policy.py](../labs/policy-rag-vi/policy.py) lấy ba kết quả BM25 đầu nếu có. Lấy mã bằng `row[0]["doc_id"]`. Để xếp hạng tiêu đề, lọc **toàn bộ kho** bằng `visible` với đúng tổ chức và ngày của câu hỏi. Đổi `as_of` sang kiểu ngày bằng `date.fromisoformat` như trong hàm `retrieve`.
2. Tính `len(set(words(question)) & set(words(title)))` với hai chuỗi văn bản. Bỏ điểm 0, xếp giảm dần theo điểm, hòa thì lấy mã tăng dần, giữ tối đa ba kết quả. Gộp hai danh sách bằng hàm trên với `k=10`. Đừng so trực tiếp điểm RRF với ngưỡng BM25 của lab.
3. Cho cả hai cách trích nguyên văn đoạn hạng nhất khi có kết quả. Ghi mã trước và sau khi gộp rồi mới so với [nhãn dev](../labs/policy-rag-vi/data/dev.gold.jsonl). Đếm số câu tìm đúng ở hạng nhất và trong ba hạng đầu trên các câu có nguồn. Ghi riêng những câu cần từ chối.

## Tự làm

1. Khách hỏi “Mỗi tài khoản được tạo bao nhiêu khóa API?” Kho tài liệu chỉ nêu số lượt gọi mỗi phút cho từng khóa. Bạn sẽ trả lời thế nào?
2. Tài liệu đúng đứng ở hạng 12, nhưng bộ xếp hạng lại (reranker) chỉ nhận 10 kết quả đầu tiên. Bạn cần sửa bước nào trước?
3. So sánh BM25 với RRF trên cùng một bộ câu hỏi. Giữ nguyên tập tài liệu mà người dùng được phép đọc và cách sinh câu trả lời.

<details><summary>Đối chiếu</summary>

Câu đầu thiếu thông tin. Một đoạn cùng chủ đề API không cung cấp giới hạn số khóa. Với câu hai, tăng tập ứng viên hoặc sửa retrieval và đo chi phí trước khi tinh chỉnh reranker. Khi so sánh, báo cả số truy vấn cải thiện và số truy vấn tệ đi, đồng thời kiểm tra lại quyền trên tất cả kết quả.

</details>

**Qua bài khi** có thể lần theo một câu trả lời từ dữ liệu nguồn đến trích dẫn, tự tính RRF, và trình diễn một ca tìm thấy tài liệu liên quan nhưng phải từ chối.

## Đọc sâu

- [Lewis và cộng sự · RAG](https://arxiv.org/abs/2005.11401)
- [Apache Lucene · BM25Similarity](https://lucene.apache.org/core/9_12_1/core/org/apache/lucene/search/similarities/BM25Similarity.html)
- [Sentence Transformers · Retrieve & Re-Rank](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)
- [Elastic · RRF](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion)

<a id="bao-gia"></a>

## Báo giá B2B · Đúng mã trích dẫn đã đủ chưa?

Chạy `python3 projects/quotes/evidence.py`. Câu đầu có nhiều từ giống bảng S1 đã hết hạn. Câu hai chỉ hỏi “điều kiện bán buôn”. Cả hai cùng chỉ đến 120 hộp M8 đã xác nhận cho Sen.

**Bạn sẽ xử lý thế nào?** Ghi riêng số câu chọn đúng nguồn và số lần từ chối đúng. Xóa cụm “10%” khỏi nội dung S3, giữ khóa. Chỉ số nào không đổi dù câu trả lời mất căn cứ?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đếm từ chung đạt 2/6 và 0/2. Lọc hiệu lực và số lượng đạt 4/6 và 2/2. Tra theo bậc giá có thẩm quyền đạt 6/6 và 2/2. Phương án cuối vẫn trả S3 khi thay toàn bộ đoạn văn. Bổ sung kiểm tra mức giảm, đơn vị và ngưỡng có được đoạn trích hỗ trợ. Nếu không, giữ giá nội bộ và dừng phần giải thích gửi khách để đối soát tài liệu.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 09 →](09-evaluation.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Khách hỏi thời hạn đổi hàng. Đoạn được tìm thấy ghi “giao hàng trong 3 ngày”. Có thể trả lời 3 ngày không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa đủ bằng chứng.** Hai mốc thời gian đo hai việc khác nhau. Hãy tìm chính sách đổi hàng hoặc báo thiếu thông tin.

</details>

**Bài tự làm** · So truy vấn từ khóa và truy vấn theo ID khi tên tài liệu đổi.

[Đối chiếu bài 08 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-08)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 08 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 08`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 08`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [So năm cách truy xuất chính sách](../agents/04-retrieval.md)

**Đào sâu** · [Từ BM25 đến hợp nhất thứ hạng và xếp hạng lại](../deep/retrieval.md)

**Thực hành mở rộng** · [Chạy RAG trên pgvector](../live/retrieval.md). So vị trí P2 trong R02 với ID cuối mà LLM chọn. Nếu P2 đã đứng đầu thì cần thay đổi gì trước khi đổi embedding?

**Bài tập theo cặp** · [Giữ nguyên chủ đề và đổi một điều kiện](../live/improvement.md). Điều gì xảy ra với thứ hạng và quyết định trả lời khi đổi E317 thành E318?

**Khi đổi miền.** Đọc [ca báo hỏng máy chiếu](../live/study_lab.md) rồi xác định bước nào đã loại nguồn B6. Nếu chỉ đo Recall@3, bạn có phát hiện được lỗi này không? Chọn thêm một vế thiếu nguồn và giải thích vì sao vế đó cần một thước đo khác Recall@3.

</details>

---

Bài 09 tách điểm tìm đúng nguồn khỏi điểm trả lời đúng và biết từ chối.

**[Bài tiếp theo · 09 · Đánh giá ứng dụng AI →](09-evaluation.md)**

[← 07](07-llm-apis.md) · [Mục lục](../practice/map.md#chang-2) · [Thuật ngữ](../reference/glossary.md) · **08/40**
