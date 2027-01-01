# R2 · Phòng thực hành · Bộ lọc đã đúng, vì sao vẫn thiếu tài liệu?

**34/40** · [← R1](retrieval.md) · [Mục lục](../practice/map.md#chang-5) · [W1 →](workflows.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Có đủ tài liệu mà chỉ trả về hai đoạn](#bao-gia)

**Thời lượng** · 90 phút với Python 3.9 trở lên. Phần PostgreSQL là bài mở rộng nếu đã có môi trường thử riêng. Hai chương trình Python dưới đây độc lập, chỉ dùng thư viện chuẩn. Lưu mỗi chương trình vào một tệp và chạy bằng `python3 ten_tep.py`.

Một khách của Sen muốn trả chiếc bàn phím có khắc tên. Trong [bài trước](retrieval.md), bộ tìm kiếm cần thu thập đoạn A về thời hạn và đoạn B về ngoại lệ để giải thích đầy đủ. Khi kho chỉ có bốn đoạn, tìm theo vector cho A, C, B trong ba vị trí đầu. Thêm dữ liệu của một cửa hàng khác, Sen bỗng chỉ còn thấy A. Có phải mô hình embedding đã kém đi?

## 1. Phân biệt quyền truy cập với cách tìm ứng viên · 15 phút

**Quyền truy cập** trả lời câu hỏi “Dịch vụ tìm kiếm được phép trả những dữ liệu nào cho người dùng này?”. Máy chủ lấy danh tính từ phiên đã xác thực. Điều kiện còn có thể gồm quyền trên tài liệu, phiên bản và ngày hiệu lực. Trong bài, mọi văn bản của Sen đều còn hiệu lực và người hỏi có quyền đọc toàn bộ kho của Sen.

**Kế hoạch thực thi** trả lời câu hỏi “Bên trong dịch vụ, hệ thống tìm đủ các đoạn hợp lệ bằng cách nào?”. Hệ thống có thể thu hẹp tập trước khi đo khoảng cách, xét điều kiện trong lúc đi qua đồ thị, hoặc xét thêm ứng viên nếu bộ lọc loại quá nhiều kết quả. Mọi đường đi đều phải giữ cùng giới hạn truy cập khi trả dữ liệu, kể cả mã tài liệu, đoạn trích, thông tin gỡ lỗi và dữ liệu gửi đi xếp hạng lại.

```mermaid
flowchart TD
    Q["Phiên, truy vấn và ngày mua"] --> P["Xác định phạm vi được đọc"]
    P --> S{"Số mục khớp có nhỏ?"}
    S -->|Có| E["So vector trên toàn bộ tập hợp lệ"]
    S -->|Không| G["Tìm gần đúng có điều kiện"]
    G --> R{"Đủ ứng viên hợp lệ?"}
    R -->|Thiếu và còn ngân sách| F["Mở rộng tìm kiếm"]
    F --> G
    R -->|Đủ hoặc hết ngân sách| V["Kiểm quyền lần cuối"]
    E --> V
    V --> T["Chuyển kết quả hoặc báo thiếu căn cứ"]
```

Trong thiết kế này, số lượng kết quả giúp phát hiện khi nào thiếu ứng viên. Trả đủ ba mục vẫn có thể sai cả ba. Nếu hai khách hàng bắt buộc phải cách ly cả hạ tầng chỉ mục, không dùng một đồ thị chung để thử tối ưu.

## 2. Lỗi xảy ra ngay cả khi tính mọi khoảng cách chính xác · 20 phút

Giữ nguyên bốn vector của Sen. X và Y là hai mã giả thuộc cửa hàng Mây. Chúng gần truy vấn hơn mọi vector của Sen. Tất cả phép tính sau diễn ra trong một dịch vụ giả lập chỉ giữ mã và tọa độ. Không có nội dung riêng tư hay kết nối ngoài.

**Dự đoán trước** · Cần xét bao nhiêu mục trong bảng xếp hạng chung mới lấy đủ ba đoạn của Sen? Tăng số mục trả về từ ba lên bốn trước khi lọc có giải quyết được không?

```python
from math import hypot

rows = {"A": ("sen", 3, 1), "B": ("sen", 1, 1), "C": ("sen", 2, 1),
        "D": ("sen", 1, 2), "X": ("may", 10, 1), "Y": ("may", 5, 1)}

def cosine(key):
    _, x, y = rows[key]
    return x / hypot(x, y)  # vector truy vấn là (1, 0)

def search(tenant, k, window=None):
    allowed = {key for key, row in rows.items() if row[0] == tenant}
    pool = allowed if window is None else rows.keys()
    ranked = sorted(pool, key=lambda key: (-cosine(key), key))
    return [key for key in ranked[:window] if key in allowed][:k]

target = search("sen", 3)
assert target == ["A", "C", "B"]
for width in (3, 4, 5):
    got = search("sen", 3, width)
    assert all(rows[key][0] == "sen" for key in got)
    print(width, got, len(set(got) & set(target)), len(target))

assert search("sen", 3, 3) == ["A"]
assert search("sen", 3, 4) == ["A", "C"]
assert search("sen", 3, 5) == target
assert search("may", 3) == ["X", "Y"]
assert search("unknown", 3) == []
```

<details>
<summary>Kết quả và căn nguyên</summary>

Thứ tự toàn kho là X, Y, A, C, B, D. Các cửa sổ có độ rộng 3, 4 và 5 lần lượt cho `[A]`, `[A,C]` và `[A,C,B]`. Hai kết quả đầu thiếu B vì cửa sổ quá ngắn. Cả hai vẫn tuân thủ phạm vi đọc. Không có mô hình mới, xấp xỉ số học hay thay đổi vector nào gây ra việc mất B.

Đây là ví dụ về cắt một danh sách cố định rồi lọc. Các công cụ thật có thể tự mở rộng hoặc đổi kế hoạch. Số 5 chỉ có ý nghĩa với bộ dữ liệu này. Nếu thêm 100 mục thuộc tổ chức khác ở đầu danh sách, tăng từ 3 lên 5 sẽ không còn tác dụng.

</details>

**Biến thể** · Đổi người hỏi thành Mây. Chỉ hai mục được phép, nên mục tiêu tìm chính xác có hai phần tử dù $k=3$. Đừng coi mục thứ ba không tồn tại là một lần bỏ sót. Với một tổ chức không có dữ liệu, báo riêng nhóm không có ứng viên, tránh chia cho 0.

## 3. Từ HNSW đến tìm kiếm trên đồ thị có điều kiện · 25 phút

Khi số vector tăng, tính khoảng cách tới toàn bộ tập hợp lệ có thể tốn quá nhiều thời gian. **ANN** (*approximate nearest neighbor*) tìm những vector gần nhất theo cách xấp xỉ. Một lựa chọn là [HNSW](https://arxiv.org/abs/1603.09320), tổ chức các vector thành đồ thị nhiều tầng.

1. **Lúc xây chỉ mục**, mỗi điểm được gán tầng cao nhất theo phân phối ngẫu nhiên. Tầng trên thưa, tầng thấp nhất chứa toàn bộ điểm. Hệ thống chọn và nối một số láng giềng để có đường đi giữa các vùng.
2. **Lúc tìm**, từ điểm vào ở tầng cao, đi về phía những điểm gần truy vấn hơn rồi đi xuống. Ở tầng dưới cùng, tìm rộng hơn bằng một tập ứng viên. Có thể bỏ lỡ điểm thuộc nhóm gần nhất do đường đi, cấu trúc đồ thị hoặc ngân sách tìm kiếm.
3. **Khi có bộ lọc**, hai nút hợp lệ có thể chỉ nối với nhau qua một nút không thỏa điều kiện. Loại bỏ mọi đường đi qua nút đó có thể làm một phần đồ thị không còn tiếp cận được.

[ACORN](https://arxiv.org/abs/2403.04871) nghiên cứu cách duyệt đồ thị theo điều kiện lọc. Trong [cách Qdrant triển khai](https://qdrant.tech/documentation/search-design/vector-search-filtering/), một lựa chọn là xét thêm láng giềng của nút bị loại. Cần đo chi phí truy vấn tăng thêm, nhất là khi kết hợp nhiều bộ lọc. Chương trình dưới đây chỉ mô phỏng **khả năng đi tới một nút** trên đồ thị nhỏ đã nối sẵn. Nó không dựng HNSW, không mô phỏng đầy đủ ACORN và không đo tốc độ của hai thuật toán.

```mermaid
flowchart TD
    A["A · thời hạn"] --- C["C · giao hàng"]
    C --- D["D · phí vận chuyển"]
    A --- X["X · bị lọc"]
    X --- B["B · ngoại lệ"]
    X --- Y["Y · bị lọc"]
```

**Tự dự đoán** · Bắt đầu ở A, chỉ mở rộng qua các nút hợp lệ. Có thể tìm đủ ba kết quả của Sen nhưng vẫn bỏ lỡ B không?

```python
from collections import deque

edges = {"A": "CX", "C": "AD", "D": "C", "X": "ABY", "B": "X", "Y": "X"}
allowed = set("ABCD")
exact_order = "XYACBD"  # thứ hạng đã tính theo cosine ở thí nghiệm trước
target = [key for key in exact_order if key in allowed][:3]
evidence = {"A", "B"}

def walk(bridge):
    queue, seen = deque("A"), {"A"}
    while queue:
        node = queue.popleft()
        for other in edges[node]:
            if other in allowed:
                candidates = [other]
            elif bridge:
                candidates = edges[other]  # chỉ xét danh sách nút kề
            else:
                candidates = []
            for key in candidates:
                if key in allowed and key not in seen:
                    seen.add(key)
                    queue.append(key)
    return [key for key in exact_order if key in seen][:3]

for bridge in (False, True):
    found = walk(bridge)
    assert set(found) <= allowed
    print(found, len(set(found) & set(target)), evidence.issubset(found))
assert walk(False) == ["A", "C", "D"]
assert walk(True) == ["A", "C", "B"]
```

<details>
<summary>Phân tích ba loại điểm thường bị lẫn</summary>

| Kết quả | Trùng với top 3 tìm chính xác | Có đủ căn cứ A, B? | Có mã ngoài quyền trong kết quả? |
|---|---:|---|---|
| A, C, D | 2/3 | Không | Không |
| A, C, B | 3/3 | Có | Không |

Ở lượt đầu, đi hết nhánh A, C, D mà không tới được B. Ở lượt sau, dịch vụ thấy X nối với B, đánh giá B sau khi kiểm tra phạm vi và bỏ qua Y. Hệ thống trả đủ ba mục ở cả hai lượt.

Muốn tạo phản ví dụ khác, thay `exact_order` thành `"XYACDB"` và viết lại kỳ vọng. Lúc đó top 3 chính xác của Sen là A, C, D. Cả hai chiến lược đều có thể trùng 3/3 với mốc chính xác nhưng vẫn thiếu B. Khi ấy cần kiểm tra biểu diễn, truy vấn hoặc độ sâu lấy ứng viên trước khi đầu tư thêm vào thuật toán duyệt đồ thị.

</details>

## 4. Chọn công nghệ từ nguyên nhân gây lỗi · 15 phút

| Quan sát từ truy vấn thực tế | Thử nghiệm tiếp theo | Đánh đổi cần đo |
|---|---|---|
| Chỉ vài trăm hàng hợp lệ giữa kho lớn | Lập chỉ mục trên cột lọc, đo chính xác trên tập còn lại | Thời gian lọc và số khoảng cách thực sự phải tính |
| Rất nhiều hàng hợp lệ, ANN hụt kết quả | Giữ nguyên vector và tăng độ rộng tìm của HNSW | Độ trùng với mốc chính xác, p95 và bộ nhớ |
| Điều kiện kết hợp làm mất đường đi | Thử cơ chế tìm có bộ lọc của hệ đang dùng, phân vùng nếu phù hợp | Số lượt duyệt, khả năng cập nhật, chi phí nhiều phân vùng |
| Tìm chính xác theo vector cũng bỏ lỡ B | Tra theo mã, thêm tiêu đề, đổi biểu diễn, gộp nhánh hoặc lấy thêm ứng viên | Độ phủ căn cứ, chi phí chấm lại, số token gửi đi |
| Có A và B nhưng trả lời sai | Cấp trực tiếp hai đoạn chuẩn, kiểm tra lệnh và logic xét ngoại lệ | Phần sai còn lại sau khi cố định truy xuất |

**Ba cách triển khai đáng so.** Mốc đối chiếu 01/01/2027. Kiểm tra phiên bản cài đặt trước khi áp dụng.

- [pgvector](https://github.com/pgvector/pgvector) hỗ trợ tìm chính xác, HNSW và IVFFlat. IVFFlat chia dữ liệu thành các danh sách và chỉ tìm trong một số danh sách gần truy vấn. Số danh sách được dò là `probes`. So với HNSW, nó thường tốn ít bộ nhớ và xây nhanh hơn theo tài liệu dự án. Cần dữ liệu đại diện để tạo các cụm. Với HNSW, `m` chi phối số liên kết, `ef_construction` chi phối độ rộng tìm khi xây và `ef_search` chi phối độ rộng tìm khi truy vấn. Ba tham số này có vai trò khác nhau, không có tham số nào đồng nghĩa với số kết quả cần trả.
- [Elasticsearch](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-knn-query) có `filter` trong truy vấn `knn`. Đọc [ca tối ưu của nhóm Elastic](https://www.elastic.co/search-labs/blog/knn-filter-post-filtering) để thấy vì sao hệ thống có thể thử lọc sau với điều kiện khớp nhiều mục, rồi quay lại lọc trong khi tìm nếu thiếu. Điều này khác thao tác ứng dụng tự lấy một danh sách ngắn và vứt các mục không khớp.
- [Qdrant](https://qdrant.tech/documentation/search-design/vector-search-filtering/) có thể dùng chỉ mục trên thuộc tính để ước lượng số điểm khớp và chọn chấm điểm trực tiếp hoặc tìm trên đồ thị. Hãy so kết quả với `exact: true` trên cùng bộ lọc, nhất là nhóm kết hợp nhiều điều kiện.

### Đọc một thay đổi phiên bản có ảnh hưởng tới kết quả

Theo [lịch sử pgvector](https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md), phiên bản 0.8.0 bổ sung cơ chế quét tiếp khi cần thêm ứng viên. Bản 1.0.0 ngày 08/12/2026 bật mặc định cơ chế này cho HNSW. Khi đọc hướng dẫn cũ, cần phân biệt “có hỗ trợ” với “đã bật”. Trong [hnswscan.c](https://github.com/pgvector/pgvector/blob/master/src/hnswscan.c), tìm `ResumeScanItems` và đường gọi hàm này. Khi chạm ngưỡng số mục quét hoặc bộ nhớ, cơ sở dữ liệu vẫn có thể trả về ít hơn $k$ kết quả.

**Câu hỏi** · Vì sao một dự án cùng câu SQL và cùng dữ liệu nhưng khác phiên bản có thể cần đo lại? Hãy ghi rõ mặc định nào đã đổi, phiên bản extension đang chạy, kế hoạch thật, số mục trả về và độ trễ. Không suy ra thuật toán thực sự được dùng chỉ từ việc có một chỉ mục trong cơ sở dữ liệu.

## 5. Bài nộp · Kết luận từ ba mẫu số · 15 phút

Dùng lại hai thí nghiệm Python. Tạo ba biến thể và ghi dự đoán trước khi chạy.

1. Thêm hai mục khác cửa hàng có cosine cao hơn A. Giữ độ rộng cửa sổ bằng 5. Kiểm tra thứ tự truy xuất và số kết quả hợp lệ.
2. Đổi thứ tự chuẩn để B rơi xuống vị trí thứ tư của Sen. Tách lỗi xếp hạng khỏi lỗi không đi tới được nút.
3. Thu hồi quyền đọc B sau khi xếp hạng nhưng trước khi trả nội dung. Viết test buộc loại B khỏi mọi đầu ra, kể cả khi dùng cache. Khi thiếu điều khoản ngoại lệ, không được hứa khách có thể trả hàng chỉ vì còn trong 14 ngày.

<details>
<summary>Mốc đối chiếu</summary>

1. Chẳng hạn thêm hai vector `(8,1)` và `(7,1)` thuộc Mây. Bốn mã khác tổ chức đứng trước A. Cửa sổ 5 chỉ còn A hợp lệ.
2. Với thứ tự chuẩn mới, cả hai cách duyệt trả A, C, D. Độ trùng tìm kiếm là 3/3 nhưng chỉ thấy 1/2 căn cứ. Thử lấy bốn ứng viên trước khi xếp hạng lại.
3. Hãy kiểm quyền bằng danh tính hiện tại tại nơi đọc, kể cả khi có dữ liệu cũ trong cache. Tập chuẩn theo quyền mới loại B. Đồng thời, nhãn nghiệp vụ chuyển sang “chưa đủ bằng chứng để giải thích”. Bài toán không yêu cầu tìm cách đọc đoạn đã bị thu hồi.

</details>

Trong [báo cáo thí nghiệm](../projects/experiment.md), tách ba phép đo sau.

- **Độ trùng ANN** · Số mã trong cả hai tập chia số mã của top $k$ chính xác sau lọc. Dùng cùng ảnh chụp dữ liệu, hàm khoảng cách và cách xử lý khi bằng điểm. Khi tập chuẩn rỗng, tách riêng.
- **Độ phủ bằng chứng** · Số ý bắt buộc có căn cứ chia số ý bắt buộc của câu có đáp án. Báo thêm tỷ lệ câu đủ toàn bộ ý. Nếu có nhiều nguồn thay thế, chỉ cần một nguồn hợp lệ cho mỗi ý.
- **Lỗi truy cập** · Số truy vấn trả ít nhất một mục ngoài quyền chia tổng số truy vấn đã kiểm tra. Một lần lộ dữ liệu đã đủ để dừng thử nghiệm và xử lý. Điểm 0 trên tập nhỏ không chứng minh an toàn trong mọi trường hợp.

**Qua bài khi** bạn tạo được một trường hợp trả đủ $k$ nhưng sai top $k$, một trường hợp đúng top $k$ nhưng thiếu căn cứ và một trường hợp buộc phải dừng vì quyền đã đổi.

### Đóng băng mốc so sánh ở lần đọc nào?

Giả sử lúc xếp hạng, Sen được phép xem A, B, C, D. Khi dựng câu trả lời, quyền xem B đã bị rút. Có hai phép kiểm khác nhau.

1. **Đo thuật toán.** Đóng băng cùng tập tài liệu được phép, cùng phiên bản vector và cùng thứ tự khi bằng điểm tại lúc xếp hạng. So mốc chính xác và kết quả gần đúng trên tập đó.
2. **Kiểm tra đầu ra.** Lấy lại quyền và phiên bản hiện hành trước khi trả. Bỏ đoạn B, mọi câu phụ thuộc vào B, trích dẫn và bản tóm tắt cũ có thể làm lộ B. Nếu không biết câu nào phụ thuộc vào đoạn nào, hủy cả câu trả lời đã lưu. Đánh giá lại xem câu hỏi còn đủ căn cứ để trả lời hay cần chuyển người.

Nếu mốc chuẩn được dựng sau khi rút quyền, còn bản thử được lấy trước đó, chênh lệch có thể do hai ảnh chụp khác nhau. Hãy ghi mã phiên bản ở cả hai lần. Với [pgvector](https://github.com/pgvector/pgvector#filtering), thêm phiên bản extension và kế hoạch thực thi. Nếu chỉ biết câu SQL và số hàng trả về, chưa đủ căn cứ quy lỗi cho HNSW.

Nếu đã tự giải được ba biến thể, hãy [viết ca kiểm thử để phát hiện lỗi trong bộ nhớ đệm](../practice/detect/README.md).

## Mở rộng · Đo trên PostgreSQL

Dùng một phiên PostgreSQL riêng cho bài tập, đã có extension `vector` và quyền tạo bảng tạm. Mẫu SQL tạo sáu hàng như thí nghiệm đầu, lập chỉ mục HNSW trên bảng tạm rồi hoàn tác toàn bộ giao dịch. Dừng và kết thúc giao dịch bằng `ROLLBACK` nếu có lỗi. Giá trị `sen` chỉ là hằng số cho dữ liệu giả. Với ứng dụng thật, tham số phải đến từ phiên có thẩm quyền. Xem thêm [chính sách bảo vệ hàng của PostgreSQL](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), nhất là trường hợp chủ bảng hoặc vai trò có quyền bỏ qua chính sách.

Đoạn SQL dưới đây lấy hai kết quả trên cùng một ảnh chụp dữ liệu. Chạy `python3.12 live/run.py --live --smoke` từ thư mục gốc để thực thi [bản SQL của bài](../live/r2.sql) trên PostgreSQL tạm. Xem dòng `R2` và [yêu cầu cài đặt](../live/README.md). Bộ kiểm tra ngoại tuyến so khớp hai bản SQL. Phiên này tạo bảng tạm bằng tài khoản dựng lab, tách biệt với kết nối chỉ đọc của agent. Mọi thay đổi thiết lập đều giới hạn trong giao dịch. Thêm `EXPLAIN (ANALYZE, BUFFERS)` trước từng câu truy vấn xếp hạng để kiểm tra kế hoạch, rồi chạy riêng câu truy vấn lấy ID.

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT extversion FROM pg_extension WHERE extname = 'vector';
CREATE TEMP TABLE policy_chunks (
    id text PRIMARY KEY,
    tenant_id text NOT NULL,
    embedding vector(2) NOT NULL
) ON COMMIT DROP;
INSERT INTO pg_temp.policy_chunks VALUES
    ('A','sen','[3,1]'), ('B','sen','[1,1]'), ('C','sen','[2,1]'),
    ('D','sen','[1,2]'), ('X','may','[10,1]'), ('Y','may','[5,1]');
CREATE INDEX ON pg_temp.policy_chunks USING hnsw (embedding vector_cosine_ops);
ANALYZE pg_temp.policy_chunks;

SELECT id, embedding <=> '[1,0]' AS distance
FROM pg_temp.policy_chunks
WHERE tenant_id = 'sen'
ORDER BY embedding <=> '[1,0]'
LIMIT 3;

SET LOCAL enable_indexscan = off;
SELECT id, embedding <=> '[1,0]' AS distance
FROM pg_temp.policy_chunks
WHERE tenant_id = 'sen'
ORDER BY embedding <=> '[1,0]'
LIMIT 3;
ROLLBACK;
```

Toán tử `<=>` trả khoảng cách cosine nên sắp tăng dần. [Lần chạy trên PostgreSQL](https://github.com/lehoangnnx/ai-engineering/actions/runs/53114198813/job/164474635917) trả A, C, B ở cả hai lượt. Với sáu hàng, truy vấn đầu cũng có thể quét tuần tự. Nếu cả hai đều tính chính xác, A, C, B là thứ tự mong đợi. Hãy báo “chưa so được HNSW” trong trường hợp đó. [Hướng dẫn đo recall của pgvector](https://github.com/pgvector/pgvector#monitoring) giải thích cách tạm tắt quét chỉ mục cho mốc chính xác. Luôn xác nhận bằng kế hoạch thực thi.

Khi có tập dữ liệu lớn hơn, chia nhóm theo tỷ lệ mục khớp bộ lọc. Đo cả truy vấn hiếm gặp và truy vấn phổ biến, lượt đầu và sau khi làm nóng, p50/p95, RAM, tốc độ cập nhật và chất lượng trên từng nhóm. Dùng các câu hỏi khác tập chỉnh tham số để chốt lựa chọn. Hai mô phỏng Python ở trên chưa đo hiệu năng của PostgreSQL, Elasticsearch hay Qdrant.

<a id="bao-gia"></a>

## Báo giá B2B · Có đủ tài liệu mà chỉ trả về hai đoạn

Trong kho thử có 100.000 đoạn, 1% thuộc Sen. Truy vấn gần đúng lấy 200 ứng viên rồi lọc. Màn hình yêu cầu 5 đoạn, thường chỉ nhận được 2.

**Bạn sẽ xử lý thế nào?** Ước lượng số đoạn còn lại nếu tổ chức độc lập với thứ hạng. Đề xuất cách đo để phân biệt mất kết quả do ANN với thiếu dữ liệu thật.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Kỳ vọng là 200 × 1% = 2, không bảo đảm từng truy vấn đều có hai. Chạy exact search trên cùng snapshot đã lọc và cùng vector truy vấn. Nếu exact có đủ 5, so Recall@5 và p95 khi tăng phạm vi duyệt hoặc bật iterative scan nếu phiên bản hỗ trợ. Nếu exact chỉ có 2, xem lại dữ liệu đầu vào. Không nới quyền để lấp đầy kết quả.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống W1 →](workflows.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Hệ thống trả đủ 3 kết quả được phép xem. Đã đủ để nói tìm kiếm gần đúng đạt Recall@3 bằng 100% so với tìm kiếm chính xác chưa?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa.** So các ID với top 3 tìm chính xác trong cùng phạm vi quyền. Có đủ ba kết quả vẫn có thể thiếu tài liệu gần nhất.

</details>

**Bài tự làm** · So kết quả sau lọc với tìm chính xác trong phạm vi được phép.

[Đối chiếu bài R2 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-r2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic R2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic R2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done R2`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Đánh giá hệ thống](../lessons/09-evaluation.md)

**Thực hành mở rộng** · [Từ mô phỏng sang PostgreSQL thật](../live/retrieval.md). Hãy đọc kế hoạch thực thi và xác nhận cơ sở dữ liệu đã dùng chỉ mục trước khi báo độ trùng HNSW.

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

Sau khi tìm được căn cứ cho một hành động, W1 xem cách ghi thay đổi và gửi sự kiện một cách nhất quán.

**[Bài tiếp theo · W1 · Giao dịch và outbox →](workflows.md)**

[← R1](retrieval.md) · [Mục lục](../practice/map.md#chang-5) · [Thuật ngữ](../reference/glossary.md) · **34/40**
