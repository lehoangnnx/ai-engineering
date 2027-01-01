# 08 · Retrieval và RAG có căn cứ

**Học sâu** · [So năm cách truy xuất chính sách](../agents/04-retrieval.md)

[Trang chủ](../README.md) · Cần hiểu vector, chuỗi văn bản và tập dev/test.

**Mục tiêu.** Thiết kế bộ tìm kiếm có kiểm soát quyền truy cập, tự tính một ví dụ hybrid search và phân biệt ba lỗi hay bị gộp thành “AI bịa”.

## 1. Hai giai đoạn độc lập

Khi người dùng hỏi về chính sách, hệ thống tìm tài liệu ngoài tham số mô hình, sau đó dùng bằng chứng đó để trả lời. Bài báo RAG ban đầu mô tả một kiến trúc huấn luyện cụ thể. Trong ứng dụng, thuật ngữ còn được dùng rộng hơn cho chuỗi retrieval kết hợp generation.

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

**Pha lập chỉ mục.** Gán định danh bền vững cho tài liệu, phiên bản và từng đoạn. Lưu tiêu đề, mục cha, ngày hiệu lực và phạm vi truy cập. Khi văn bản đổi, loại bỏ hoặc đánh dấu hết hạn các đoạn cũ. Khi đổi encoder, theo dõi phiên bản index và lập lại embedding tương ứng. Hai encoder có cùng số chiều vẫn có thể tạo hai không gian không tương thích.

**Pha truy vấn.** Xác định tổ chức và thời điểm từ nguồn tin cậy. Giới hạn tài liệu ứng viên trước khi chúng đến model, reranker bên ngoài, log hoặc cache dùng chung. Kiểm tra lại quyền lúc đọc. Một cache chỉ dùng nội dung câu hỏi làm khóa có thể trả nhầm câu của tổ chức khác.

## 2. Chia đoạn và lập chỉ mục

Nếu quy định “hoàn trong 14 ngày” và “trừ gói tùy chỉnh” bị tách rời, model có thể chỉ thấy nửa đầu. Bắt đầu với đoạn có nghĩa hoàn chỉnh, gắn tiêu đề và điều khoản áp dụng. Chỉ thêm overlap khi đo được lỗi biên. Quá nhiều overlap làm các đoạn gần trùng nhau chiếm hết top-k.

Thử nghiệm nhỏ nên cố định bộ câu hỏi, đo số đoạn, tỷ lệ tìm đúng và token context ở hai cách chia. Dùng truy vấn tiếng Việt có dấu, không dấu và cách gọi tắt. Chuẩn hóa Unicode NFC. Xóa dấu có thể làm tăng số kết quả khớp nhưng cũng nhập nhằng “ma”, “má” và “mã”.

## 3. Ba kiểu tín hiệu

| Cách làm | Cơ chế | Điểm yếu cần thử |
|---|---|---|
| BM25 | Cộng đóng góp từ theo độ hiếm, tần suất bão hòa và độ dài tương đối của đoạn | Cách diễn đạt khác hẳn, tách từ tiếng Việt |
| Dense retrieval | Encoder biến câu hỏi và đoạn thành vector, so theo hàm tương đồng mà model được huấn luyện | Mã sản phẩm, số, phủ định, cặp câu cùng chủ đề nhưng sai ý |
| Cross-encoder | Đọc cùng lúc câu hỏi và một ứng viên để chấm lại cặp | Tốn thời gian trên tập lớn, không cứu được tài liệu đã rớt khỏi danh sách |

Cosine của hai vector khác 0 là tích vô hướng chia tích độ dài. Với (1, 0) và (3, 4), cosine bằng 0,6. Với (1, 0) và (30, 40) cũng bằng 0,6. Nếu model yêu cầu dot product, chuẩn hóa tùy tiện sẽ thay đổi thứ tự. Trên tập nhỏ hãy tính chính xác trước. Khi cần chỉ mục gần đúng như HNSW, so mức trùng top-k với tìm kiếm chính xác, đo thêm độ trễ, RAM và chi phí cập nhật. Mức trùng với exact search khác với mức đúng theo nhãn người chấm.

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

B đứng thứ hai ở tìm kiếm từ khóa và thứ nhất ở dense. A đứng thứ nhất và thứ ba. B thắng dù chưa biết điểm gốc. RRF cũng có thể đẩy một đoạn sai được cả hai bộ cùng thích lên đầu. Luôn lưu kết quả từng nhánh cho việc phân tích lỗi.

## 5. Từ tìm đúng tới trả lời đúng

Một câu có thể sai vì tài liệu chưa được lập chỉ mục, vì xếp hạng bỏ lỡ hoặc vì model suy luận vượt bằng chứng. Thử thay kết quả truy xuất bằng chính đoạn gold. Nếu lỗi biến mất, kiểm tra truy xuất hoặc đóng gói context. Nếu vẫn sai, kiểm tra văn bản, nhãn, prompt và bước sinh. Đừng đánh đồng trích dẫn có thật với trích dẫn đủ sức chứng minh câu trả lời.

Trong [lab chính sách](../labs/policy-rag-vi/README.md), có hai tài liệu cùng tên về bảng kê, một bên dùng CSV và bên kia dùng XLSX. Kiểm thử với cùng câu hỏi, đổi tổ chức trong danh tính tin cậy. Thử ngày cuối và đầu hai phiên bản chính sách liên tiếp.

## Tự làm

1. Đưa “có bao nhiêu khóa API trên một tài khoản?” vào kho chỉ ghi số request mỗi phút cho từng khóa. Nên trả lời gì?
2. Nếu tài liệu đúng ở hạng 12, reranker chỉ nhận top 10, sửa bước nào trước?
3. Tự viết A/B nhỏ so BM25 và RRF. Giữ nguyên tập tài liệu đủ quyền và bước sinh.

<details><summary>Đối chiếu</summary>

Câu đầu thiếu thông tin. Một đoạn cùng chủ đề API không cung cấp giới hạn số khóa. Với câu hai, tăng tập ứng viên hoặc sửa retrieval và đo chi phí trước khi tinh chỉnh reranker. Khi so sánh, báo cả số truy vấn cải thiện và số truy vấn tệ đi, đồng thời kiểm tra lại quyền trên tất cả kết quả.

</details>

**Qua bài khi** có thể lần theo một câu trả lời từ dữ liệu nguồn đến trích dẫn, tự tính RRF, và trình diễn một ca tìm thấy tài liệu liên quan nhưng phải từ chối.

## Đọc sâu

- [Lewis và cộng sự · RAG](https://arxiv.org/abs/2005.11401)
- [Apache Lucene · BM25Similarity](https://lucene.apache.org/core/9_12_1/core/org/apache/lucene/search/similarities/BM25Similarity.html)
- [Sentence Transformers · Retrieve & Re-Rank](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html)
- [Elastic · RRF](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion)

<!-- nav -->

---

[← Bài 07](07-llm-apis.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 09 →](09-evaluation.md)

**Kiểm tra sau bài** · So truy vấn từ khóa và truy vấn theo ID khi tên tài liệu đổi. [Tự ôn 08](../practice/README.md) với lệnh `python3 practice/study.py --topic 08 --quiz` từ gốc repo.
