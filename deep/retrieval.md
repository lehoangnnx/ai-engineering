# R1 · Vì sao tìm đúng sản phẩm mà vẫn tư vấn sai?

**33/40** · [← P2](mcp/README.md) · [Mục lục](../practice/map.md#chang-5) · [R2 →](retrieval-lab.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Khi hợp nhất hai bảng xếp hạng](#bao-gia)

**Dành 75–90 phút.** Bạn sẽ lần theo một câu hỏi từ lúc chia tài liệu thành đoạn đến lúc chọn bằng chứng cho câu trả lời. Sau bài này, bạn cần xác định được bước làm mất điều khoản quan trọng và viết một phép thử để kiểm chứng cách sửa.

## 1. Trước khi tìm kiếm, xác định điều phải chứng minh

Một khách của cửa hàng Sen hỏi *“Bàn phím tôi mua tuần trước có khắc tên. Giờ trả được không?”* Hệ thống đã xác minh đơn thuộc khách này, mua cách đây 7 ngày, có dịch vụ khắc tên. Đơn nằm trong nhóm hàng cá nhân hóa. Phiên bản chính sách áp dụng theo ngày mua. Đây là tình huống mới, giả lập để học tiếp từ [bài tra đơn](../labs/agentic-rag/README.md).

Kho đã lọc theo quyền và ngày hiệu lực còn bốn đoạn. Mã trong bảng chỉ để theo dõi thí nghiệm.

| Đoạn | Đề mục gốc | Phần văn bản đem tìm ở lần đầu |
|---|---|---|
| A | Thời hạn | Trả bàn phím trong 14 ngày |
| B | Bàn phím khắc tên | Hàng cá nhân hóa không được trả |
| C | Giao hàng | Bàn phím khắc tên giao sau 3 ngày |
| D | Vận chuyển | Phí trả bàn phím tính theo vùng |

**Tự dự đoán** · Nếu chỉ tìm cụm “trả bàn phím khắc tên”, đoạn nào dễ đứng đầu? Nếu chỉ được đưa hai đoạn vào ngữ cảnh, bạn sẽ chọn gì?

<details>
<summary>Xem quy ước chấm và câu trả lời mẫu</summary>

Cửa hàng yêu cầu nhân viên giải thích **cả thời hạn thông thường lẫn ngoại lệ**. Do đó tập bằng chứng cần có là `{A, B}`, ngoài dữ kiện đã xác thực trên đơn. Câu trả lời mẫu là “Bàn phím thông thường được trả trong 14 ngày. Đơn của anh có khắc tên nên thuộc nhóm hàng cá nhân hóa, không được trả theo quy định này.” Đoạn C rất khớp câu hỏi về mặt từ vựng, nhưng ba ngày là thời gian giao hàng.

Nếu nhiệm vụ chỉ là xác định điều khoản loại trừ cho đơn đã xác minh, riêng B có thể đủ. Phải chốt yêu cầu trước khi lập nhãn. Các phép đo bên dưới dùng yêu cầu giải thích đầy đủ.

</details>

**Chọn đường đi cho sản phẩm thật.** Nếu đơn đã có mã chính sách, phiên bản và cờ cá nhân hóa đáng tin cậy, hãy thử tra thẳng quy tắc theo mã. Tìm kiếm hữu ích khi cần tìm văn bản giải thích trong kho chưa được cấu trúc, khi chỉ có mô tả tự do hoặc khi cần phát hiện căn cứ còn thiếu. Không để điểm tương đồng tự quyết định quyền đổi trả.

## 2. Khi chia đoạn, điều gì biến mất?

Cắt ngay dưới đề mục khiến B mất cụm “bàn phím khắc tên”. Một cách sửa rẻ là lưu đường dẫn đề mục cùng đoạn và dùng nó khi lập chỉ mục. Giữ nguyên văn bản gốc để hiển thị và trích dẫn. Một đoạn nên truy ngược được về mã tài liệu, phiên bản, mục và vị trí trong nguồn.

| Cách chuẩn bị | Khi nào nên thử | Điều phải kiểm tra |
|---|---|---|
| Cắt theo mục và giữ tiêu đề | Chính sách, tài liệu API, hướng dẫn có cấu trúc | Tiêu đề có cùng phạm vi truy cập và phiên bản với nội dung không? |
| Chia cửa sổ có phần chồng lấn | Câu hoặc điều khoản bị cắt ngang | Có bao nhiêu vị trí trong nhóm đầu bị các đoạn gần như giống nhau chiếm chỗ? |
| Tìm đoạn nhỏ rồi đọc thêm mục cha | Ngoại lệ, chú thích hoặc tiêu đề cột nằm cách xa | Đọc thêm có vượt ngân sách hoặc đưa vào mục khác quyền không? |
| Sinh mô tả ngắn cho từng đoạn dựa vào tài liệu | Nhiều đại từ, tên viết tắt hoặc đoạn thiếu chủ ngữ | Mô tả sinh ra có gán sai thực thể, lộ dữ liệu hay làm sai trích dẫn không? |

Trong [thí nghiệm Contextual Retrieval của Anthropic](https://www.anthropic.com/research/contextual-retrieval), nhóm thêm ngữ cảnh riêng cho từng đoạn trước khi lập chỉ mục. Ở cấu hình họ trình bày, tỷ lệ bỏ sót tính bằng `1 − Recall@20` giảm từ 5,7% xuống 2,9% khi kết hợp embedding và BM25 có thêm ngữ cảnh. Chênh lệch là 2,8 điểm phần trăm, tương đương giảm khoảng 49% so với ban đầu. Với bước xếp hạng lại, tỷ lệ còn 1,9%. Đây là phép đo truy xuất trên dữ liệu của tác giả. Không thể từ đó kết luận trợ lý trả lời đúng hơn 49%.

**Bài tập thiết kế** · Giả sử bạn đổi cách chia khiến hai đoạn A, B nhập lại thành một đoạn. Nếu nhãn vẫn trỏ vào hai ID cũ thì điểm có thể về 0 dù người đọc đã nhận đủ cả hai điều khoản. Hãy gắn nhãn theo ý cần chứng minh và vị trí trong tài liệu gốc, rồi ánh xạ các đoạn của từng phiên bản về những ý đó. Đặt thêm trần số token vì hai đoạn dài có thể tốn gấp nhiều lần hai đoạn ngắn.

## 3. Tính tay một phần điểm BM25

Hãy đối chiếu với [hàm `bm25` của lab chính sách](../labs/policy-rag-vi/policy.py). Với một từ truy vấn $t$ và đoạn $d$, đặt $f$ là số lần từ xuất hiện trong đoạn, $n_t$ là số đoạn chứa từ đó, $N$ là tổng số đoạn. $L$ và $\bar L$ lần lượt là độ dài đoạn đang xét và độ dài trung bình. Dùng logarit tự nhiên.

$$
\mathrm{IDF}(t)=\ln\left(1+\frac{N-n_t+0.5}{n_t+0.5}\right)
$$

$$
s(t,d)=\mathrm{IDF}(t)\frac{f(k_1+1)}{f+k_1(1-b+bL/\bar L)}
$$

Cộng $s(t,d)$ của từng từ truy vấn, mỗi từ chỉ tính một lần, để có điểm của đoạn. Đây là biến thể dùng trong bài. Một hệ thống thật có thể dùng cách tách từ, chuẩn hóa độ dài, trọng số trường và quy ước thang điểm khác. Đọc [phân tích của Elastic](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables) và [mã nguồn BM25Similarity của Lucene](https://github.com/apache/lucene/blob/main/lucene/core/src/java/org/apache/lucene/search/similarities/BM25Similarity.java) khi cần đối chiếu điểm.

Trong phép thử dưới đây, mỗi cụm ký tự giữa hai khoảng trắng là một đơn vị. “Bàn phím” thành hai đơn vị. Ta giữ cả từ “không” để không bỏ mất dấu hiệu phủ định, dù bản thân BM25 vẫn không hiểu quan hệ phủ định.

- Chưa thêm tiêu đề, độ dài bốn đoạn là 6, 7, 8, 7. Trung bình bằng 7. “Khắc” có mặt ở một đoạn, nên IDF xấp xỉ 1,204. “Trả” có mặt ở ba đoạn, IDF xấp xỉ 0,357.
- Trong C, “khắc” chỉ xuất hiện một lần. Với $k_1=1{,}2$ và $b=0{,}75$, nếu giữ đủ chữ số của IDF, đóng góp xấp xỉ $\ln(10/3) \times 2{,}2 / (1 + 1{,}2 \times (0{,}25 + 0{,}75 \times 8/7))\approx 1{,}137$.
- Khi $L=\bar L$, hệ số nhân IDF lần lượt là 1 và 1,375 cho một và hai lần xuất hiện. Lặp từ gấp đôi không làm điểm gấp đôi. Đặt $b=0$ để bỏ hiệu chỉnh theo độ dài, giữ nguyên tác dụng bão hòa của tần suất.

**Trước khi chạy** · Chỉ thêm đề mục của B. Dự đoán điểm của C có thay đổi không, dù văn bản C giữ nguyên. Lưu từng khối Python vào một tệp riêng, rồi chạy bằng Python 3.9 trở lên.

```python
from collections import Counter
from math import log1p
from unicodedata import normalize

body = {
    "A": "trả bàn phím trong 14 ngày",
    "B": "hàng cá nhân hóa không được trả",
    "C": "bàn phím khắc tên giao sau 3 ngày",
    "D": "phí trả bàn phím tính theo vùng",
}
heading = {"B": "bàn phím khắc tên"}
query = "trả bàn phím khắc tên"

def terms(text):
    return normalize("NFC", text).casefold().split()

def bm25(extra):
    docs = {key: Counter(terms(extra.get(key, "") + " " + text))
            for key, text in body.items()}
    n = len(docs)
    sizes = {key: sum(row.values()) for key, row in docs.items()}
    avg = sum(sizes.values()) / n
    scores = dict.fromkeys(docs, 0.0)
    for term in sorted(set(terms(query))):
        df = sum(term in row for row in docs.values())
        idf = log1p((n - df + 0.5) / (df + 0.5))
        for key, row in docs.items():
            f = row[term]
            norm = 1.2 * (0.25 + 0.75 * sizes[key] / avg)
            scores[key] += idf * 2.2 * f / (f + norm)
    order = sorted(scores, key=lambda key: (-scores[key], key))
    return [(key, round(scores[key], 3)) for key in order]

print(bm25({}))
print(bm25(heading))
assert [key for key, _ in bm25({})] == ["C", "A", "D", "B"]
assert [key for key, _ in bm25(heading)] == ["B", "C", "A", "D"]
```

<details>
<summary>Kết quả, nguyên nhân và một hạn chế của phép thử</summary>

| Dữ liệu tìm kiếm | Hạng 1 | Hạng 2 | Hạng 3 | Hạng 4 |
|---|---|---|---|---|
| Chỉ phần thân | C · 2,949 | A · 1,136 | D · 1,070 | B · 0,357 |
| Thêm tiêu đề B | B · 1,694 | C · 1,597 | A · 0,632 | D · 0,598 |

“Khắc” và “tên” đã xuất hiện ở hai đoạn thay vì một. Độ dài trung bình tăng từ 7 lên 8. Điểm của tất cả các đoạn đều có thể đổi. Vì vậy cần đo lại cả ngưỡng từ chối sau khi xây lại chỉ mục.

B lên đầu, nhưng A rơi xuống hạng 3. Hai kết quả đầu vẫn thiếu một căn cứ. Bài thử cố ý chỉ bổ sung đề mục B để cô lập tác động. Trước khi triển khai, áp dụng quy tắc thống nhất cho cả kho, kể cả các đề mục không liên quan đến câu hỏi đang xét.

</details>

## 4. Từ một vector tới cả ma trận

**Bi-encoder.** Hai lượt mã hóa độc lập biến câu hỏi và đoạn văn thành các vector. Vì có thể tính trước vector cho tài liệu, lúc khách hỏi ta chỉ cần mã hóa truy vấn và tìm lân cận. [DPR](https://arxiv.org/abs/2004.04906) là một ví dụ dùng hai bộ mã hóa cho câu hỏi và đoạn văn. Cần dùng đúng cặp bộ mã hóa, tiền tố đầu vào và hàm so sánh theo hướng dẫn của từng mô hình.

**Tương tác muộn.** Thay vì thu cả đoạn thành một vector, [ColBERT](https://arxiv.org/abs/2004.12832) giữ các vector ở cấp token. Trong cách tính MaxSim, với mỗi token truy vấn, chọn độ tương đồng cao nhất trong số các token của đoạn rồi cộng lại. Ví dụ, một truy vấn có hai token với hai hàng điểm `[0.9, 0.1, 0.3]` và `[0.2, 0.4, 0.8]` sẽ cho tổng $0{,}9+0{,}8=1{,}7$. Hai cực đại có thể đến từ hai vị trí khác nhau. Đổi lại, hệ thống phải lưu và xử lý nhiều vector hơn. Xem [minh họa của nhóm ColBERT](https://github.com/stanford-futuredata/ColBERT). [BGE-M3](https://arxiv.org/abs/2402.03216) là ví dụ một mô hình hỗ trợ cả biểu diễn đặc, thưa và nhiều vector. Hãy đo riêng từng cách trên tiếng Việt và nhóm mã sản phẩm của bạn.

**Cross-encoder.** Mô hình đọc chung cặp câu hỏi và đoạn văn, cho phép hai phần tương tác trong quá trình mã hóa. Thử chấm lại một tập ứng viên nhỏ khi thấy A và B đã lọt vào danh sách nhưng thứ tự còn kém. Nếu B vắng mặt, xếp lại các mục còn lại không thể tạo ra B. [Sentence Transformers](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html) giải thích cách kết hợp hai giai đoạn.

## 5. Gộp hai danh sách có làm mất ngoại lệ?

Dùng một bộ vector **tự đặt** để cô lập thuật toán gộp. Truy vấn là $(1,0)$. Đoạn A có vector $(3,1)$ cho cosine $3/\sqrt{10}$, cao hơn C với $(2,1)$ cho $2/\sqrt{5}$. Thứ tự nhánh vector là A, C, B, D. Cố định nhánh này kể cả khi bổ sung đề mục ở nhánh từ khóa.

Gọi $w$ là số mục lấy từ **mỗi nhánh**, $c=10$ là hằng số RRF và $k=2$ là số mục **đưa vào ngữ cảnh**. Mỗi danh sách có một mục ở hạng $r$ đóng góp $1/(c+r)$ cho mục đó. Hạng bắt đầu từ 1. Đoạn vắng mặt đóng góp 0. Xem [tài liệu RRF của Elastic](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion) để đối chiếu với `rank_window_size` và `rank_constant`.

**Dự đoán** · Với BM25 đã thêm đề mục B, thay $w$ từ 2 thành 3 có giúp gì nếu vẫn chỉ trả về hai đoạn?

```python
from fractions import Fraction
from math import hypot

vectors = {"A": (3, 1), "B": (1, 1), "C": (2, 1), "D": (1, 2)}
cosine = {key: x / hypot(x, y) for key, (x, y) in vectors.items()}
dense = sorted(vectors, key=lambda key: (-cosine[key], key))
assert dense == list("ACBD")

def fuse(left, right, width):
    scores = {}
    for ranking in (left, right):
        for rank, key in enumerate(ranking[:width], 1):
            scores[key] = scores.get(key, 0) + Fraction(1, 10 + rank)
    return sorted(scores, key=lambda key: (-scores[key], key))

gold = {"A", "B"}
for text_order in ("CADB", "BCAD"):
    for w in (2, 3):
        top = fuse(text_order, dense, w)[:2]
        print(text_order, w, top, len(gold.intersection(top)), gold.issubset(top))

assert fuse("BCAD", dense, 2) == list("CAB")
assert fuse("BCAD", dense, 3) == list("ABC")
```

<details>
<summary>Đối chiếu bốn phép đo</summary>

| BM25 | w | Hai đoạn đầu sau gộp | Recall@2 | Đủ cả hai ý? |
|---|---:|---|---:|---|
| Thân | 2 | A, C | 1/2 | Chưa |
| Thân | 3 | A, C | 1/2 | Chưa |
| Thêm đề mục B | 2 | C, A | 1/2 | Chưa |
| Thêm đề mục B | 3 | A, B | 2/2 | Đủ |

Với `BCAD` và $w=2$, C nhận $2/12$, A và B mỗi đoạn nhận $1/11$. Khi hòa, mã đứng trước theo bảng chữ cái thắng. Nếu đổi tên B thành `0B`, cặp thắng sẽ thành C và 0B. Bạn vẫn thiếu một ý.

Với $w=3$, A và B cùng nhận $1/11 + 1/13 = 24/143$, nhỉnh hơn C với $2/12 = 1/6$. Thuật toán dùng phân số để dễ kiểm tra điểm bằng nhau. Điểm RRF không phải xác suất trả lời đúng.

</details>

**Kiểm tra xem có cần cả hai nhánh.** Riêng BM25 có tiêu đề ở độ sâu 3 cũng đã chứa cả A lẫn B. Nếu tập ứng viên ba đoạn giống nhau, thử cùng một bộ xếp hạng lại trên hai phương án. Tiết kiệm được một lần tìm vector có thể đáng giá hơn nếu chất lượng tương đương trên tập câu hỏi dành riêng để đánh giá. Một câu hỏi này chưa cho biết phương án nào tốt nhất.

### Hãy thử đổi tên tài liệu trước khi đổi mô hình

Ở độ sâu 2 với danh sách `BCAD` và `ACBD`, C có hai phiếu hạng 2. A và B mỗi đoạn có một phiếu hạng 1. Thử đổi thứ tự ưu tiên giữa A và B khi hòa. Bạn có giữ được cả hai ý với hai chỗ trống ban đầu không?

Ở độ sâu 3, điểm của A và B đều là $1/11 + 1/13$, còn C nhận $2/12$. Khoảng cách chỉ là $1/858$. Nếu cắt bỏ phần sau chữ số thập phân thứ hai trước khi sắp xếp, cả ba đều thành 0,16. Nếu **làm tròn tới số gần nhất**, cả ba thành 0,17. Hãy giữ điểm gốc khi xếp hạng và chỉ làm tròn ở giao diện.

**Thử thêm.** Ở độ sâu 3, đổi B thành Z nhưng giữ nguyên vị trí ở hai nhánh. So top 2 trước và sau khi làm tròn. Tách phần mã dùng để phá hòa khỏi phần định danh tài liệu rồi đổi ngược mã khi chấm. [PostgreSQL giải thích về LIMIT](https://www.postgresql.org/docs/current/queries-limit.html) và nhu cầu xác định thứ tự duy nhất. Phá hòa ổn định giúp chạy lại được. Thứ tự chữ cái vẫn chưa nói lên điều khoản nào quan trọng hơn.

## 6. Đọc code trước khi thay thư viện

Trong [ví dụ gộp RRF của pgvector-python](https://github.com/pgvector/pgvector-python/blob/master/examples/hybrid_search/rrf.py), tìm `FULL OUTER JOIN` và `COALESCE`. Vì sao một đoạn xuất hiện ở một nhánh vẫn được giữ lại? Xem tiếp [ví dụ dùng cross-encoder](https://github.com/pgvector/pgvector-python/blob/master/examples/hybrid_search/cross_encoder.py) để xác định thời điểm truy vấn hai nguồn và chấm lại.

<details>
<summary>Hai điểm cần đổi khi áp dụng vào bài này</summary>

Phép nối giữ các mã xuất hiện ở một hoặc cả hai phía. Đóng góp bị thiếu được thay bằng 0. Ví dụ SQL dùng `ts_rank_cd` của PostgreSQL với cấu hình tiếng Anh. Đó là một phép xếp hạng văn bản khác BM25 ở trên. Ngoài ra, `RANK()` có thể cấp cùng hạng cho các mục hòa điểm, trong khi đoạn Python sắp xếp theo mã và gán hạng riêng. Chốt cách xử lý khi bằng điểm trước khi so hai bản.

</details>

**Bài nộp.** Viết lại bốn phép đo cho một câu có hai đoạn cùng cần thiết. Tạo thêm một câu có mã sản phẩm và một câu hoàn toàn thiếu nguồn. Với mỗi câu, ghi mã tài liệu theo từng tầng, vị trí đầu tiên làm mất bằng chứng và một thay đổi có thể bác bỏ giả thuyết của bạn. Đừng tự cho câu thiếu nguồn điểm Recall bằng 1. Chấm khả năng từ chối riêng.

**Sang bài tiếp theo** · Nếu cơ sở dữ liệu chỉ trả về một trong hai đoạn cần thiết dù vector đúng, hãy kiểm tra [chỉ mục gần đúng và bộ lọc](retrieval-lab.md).

<a id="bao-gia"></a>

## Báo giá B2B · Khi hợp nhất hai bảng xếp hạng

Chỉ xét các tài liệu được phép xem. S3 đứng thứ 2 ở cả tìm theo từ và vector. S2 đứng thứ 1 ở tìm theo từ và thứ 8 ở vector. Dùng reciprocal rank fusion với hằng số 60.

**Bạn sẽ xử lý thế nào?** Tính điểm từng nguồn. Giả sử khách chỉ mua 99 hộp, có nên dùng tài liệu thắng để giải thích ưu đãi không?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

S3 đạt 2/62 ≈ 0,03226. S2 đạt 1/61 + 1/68 ≈ 0,03110. S3 thắng nhưng ngưỡng của nó là 100 hộp. Với 99 hộp phải dùng S2. Áp điều kiện hiệu lực khi sinh tập ứng viên, rồi mới hợp nhất các danh sách cùng miền. Khi đã có khóa phiên bản chính xác, ưu tiên truy xuất theo khóa và kiểm tra nội dung.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống R2 →](retrieval-lab.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một tài liệu đứng đầu tìm kiếm từ khóa nhưng vắng ở tìm kiếm vector. Tài liệu khác đứng thứ hai ở cả hai danh sách. Với RRF dùng hằng số 60, tài liệu nào thắng?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Tài liệu thứ hai.** Hai đóng góp cho tổng 2/62, lớn hơn 1/61. Một ngoại lệ chỉ khớp từ khóa có thể rơi khỏi vị trí đầu.

</details>

**Bài tự làm** · Tìm ca hợp nhất thứ hạng làm mất một ngoại lệ quan trọng.

[Đối chiếu bài R1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-r1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic R1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic R1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done R1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Ôn bài 08](../lessons/08-retrieval.md) · [Ôn A4](../agents/04-retrieval.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

R2 kiểm tra xem danh sách gần đúng có làm mất tài liệu ngay cả trước khi gộp hạng hay không.

**[Bài tiếp theo · R2 · Tìm kiếm gần đúng và bộ lọc →](retrieval-lab.md)**

[← P2](mcp/README.md) · [Mục lục](../practice/map.md#chang-5) · [Thuật ngữ](../reference/glossary.md) · **33/40**
