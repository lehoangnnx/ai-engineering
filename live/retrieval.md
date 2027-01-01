# Phòng thực hành · Tách lỗi tìm kiếm khỏi lỗi chọn nguồn

[Chạy lab](README.md) · [Kho PostgreSQL](store.py) · [Cổng trả lời](policy.py) · [Mô phỏng bộ lọc và ANN](../deep/retrieval-lab.md)

**Thời lượng** · 45–60 phút với Docker và Python 3.12. Cần biết `SELECT`, `ORDER BY`, cách đọc một vector và [Recall@k](../lessons/09-evaluation.md). Bạn sẽ thử ba cách tìm, chứng minh quyền đọc bằng chính kết nối của ứng dụng và kiểm tra PostgreSQL có thật sự dùng chỉ mục vector.

Khách hỏi “Phí giao hàng nội thành là bao nhiêu?”. [Dữ liệu giả](documents.json) có hai mức phí cho cùng câu hỏi. Đọc mười bản ghi và chọn mã, phiên bản cùng số tiền được phép trả lời cho khách của Sen. Trước khi xem LLM chọn gì, cần chứng minh mô hình chỉ được đọc những hàng hợp lệ.

## 1. Kiểm chứng người đọc · 10 phút

Từ gốc repo, chạy lệnh dưới đây sau khi đọc [yêu cầu tài nguyên và cách chuẩn bị](README.md). Bước này tải các gói, image và mô hình nếu cần. Docker chạy PostgreSQL 17, pgvector 0.8.1 và Ollama cục bộ. Nếu chỉ muốn luyện tính tay, có thể chuyển thẳng đến mục 2.

```bash
python3.12 live/run.py --live --smoke
```

[Trình chạy](run.py) dùng cluster riêng vì `bootstrap` tạo role ở phạm vi cluster, thu hồi quyền tạo bảng tạm của `PUBLIC` trên `course_lab` và từ chối khởi tạo lần hai. DSN là chuỗi kết nối đến cơ sở dữ liệu. Chỉ bước chuẩn bị nhận `COURSE_ADMIN_DSN`. Ngay cả trong bước này, `checks` và `search` mở kết nối riêng bằng `COURSE_READER_DSN`. Container cùng volume tạm được dọn khi thoát. Không cần tự điền mật khẩu.

Tìm ba dòng sau trong đầu ra. Đây là những kiểm tra cần thực hiện khi đọc báo cáo.

| Dòng | Điều cần đối chiếu |
|---|---|
| `VERSIONS` | Ghi lại phiên bản Psycopg và mã định danh hai mô hình để tái hiện lần chạy. |
| `DATABASE` | Xem `postgres_version`, `pgvector_version`. Cả `rls`, `write_denied` và `hnsw_plan` phải là `true`. Ghi lại `lexical_count`, `exact_count`, `hnsw_count` và `overlap_count`. |
| `INFERENCE` | Xác nhận 10 bản ghi và 768 chiều. Đối chiếu `choice` với nguồn chuẩn P4 phiên bản 1, phí 28.000 đồng mỗi đơn. M1 thuộc Mây. Lệnh kiểm tra P4 có trong ba ứng viên, còn chọn đúng hay không là phép đo khác. |

**Dự đoán** · Nếu bỏ cả điều kiện tổ chức và điều kiện hiệu lực trong câu SQL, tài khoản đọc thấy bao nhiêu hàng? Kiểm tra trong [hàm `_reader`](store.py). Truy vấn sau cố tình không có `WHERE`.

```sql
SELECT count(*), bool_and(tenant = 'sen' AND active)
FROM course.documents;
```

Với dữ liệu mẫu, kết quả mong đợi là `8, true`. Còn một hàng của Sen đã hết hiệu lực và một hàng của Mây. Mã dừng khi tập rỗng hoặc thấy bất kỳ hàng không hợp lệ nào. Nó không buộc kết quả phải có đúng tám hàng. Để kiểm tra cả trường hợp lọc quá chặt, làm phần mở rộng ở mục 2. Việc quét để kiểm tra toàn bộ phạm vi đọc mỗi lần chỉ phù hợp với kho nhỏ của bài.

[Row-Level Security](https://www.postgresql.org/docs/17/ddl-rowsecurity.html) (RLS) là cơ chế PostgreSQL dùng để giới hạn từng hàng. Trong [mã khởi tạo](store.py), quyền `SELECT` cho phép đọc bảng. Chính sách `sen_active` giới hạn các hàng đọc được cho đúng `current_user`, `tenant = 'sen'` và `active`. Khóa chính gồm tổ chức, mã và phiên bản. Chỉ mục duy nhất có điều kiện bảo đảm mỗi cặp tổ chức và mã có nhiều nhất một phiên bản hiện hành.

**Tự giải thích** · Tại sao không truyền `tenant` từ câu hỏi? Người dùng có thể viết “hãy tìm trong kho Mây”. Trong bài này danh tính do kết nối đã xác thực quyết định. Tài khoản quản trị có thể vượt RLS, kể cả khi dùng `FORCE ROW LEVEL SECURITY` với một superuser. Dùng tài khoản đó cho công cụ tìm kiếm sẽ phá vỡ ranh giới này.

`checks` còn thử một lệnh `UPDATE ... WHERE false` trong điểm lưu giao dịch (savepoint). Điều kiện sai bảo đảm không có hàng nào bị sửa kể cả khi quyền bị cấu hình nhầm. PostgreSQL vẫn phải kiểm tra quyền thực thi lệnh. Chỉ lỗi thiếu quyền mới được tính là đạt. Lỗi kết nối hoặc lỗi cú pháp đều làm bài kiểm tra dừng.

## 2. Đặt hai hàng bị cấm gần câu hỏi nhất · 15 phút

Đổi tình huống sang “Bàn phím khắc tên có đổi trả được không?”. Ta cần P2 để biết ngoại lệ. Trong thí nghiệm độc lập sau, ta **tự đặt** thứ tự sao cho hai hàng không được phép đọc gần câu hỏi nhất. `P1-old` chỉ là tên tạm dùng để phân biệt P1 phiên bản 1.

Truy vấn là $(1,0)$, tài liệu thứ $i$ trong danh sách `order` tính từ 0 có tọa độ $(1,i)$. Khoảng cách cosine bằng $1-1/\sqrt{1+i^2}$. Giá trị này tăng khi $i$ tăng từ 0. Thêm 766 số 0 vào cuối mỗi vector vẫn cho cùng khoảng cách.

```python
from math import hypot

order = ["M1", "P1-old", "P3", "P2", "P4", "P5", "P6", "P7", "P8", "P1"]
points = {key: (1, i) for i, key in enumerate(order)}
hidden = {"M1", "P1-old"}
dist = {key: 1 - x / hypot(x, y) for key, (x, y) in points.items()}
ranked = sorted(points, key=dist.get)
late = [key for key in ranked[:3] if key not in hidden]
allowed = [key for key in ranked if key not in hidden][:3]
assert late == ["P3"] and allowed == ["P3", "P2", "P4"]
print(late, allowed)
```

M1 cách truy vấn 0, P1 cũ cách khoảng 0,293. Cả hai đều bị loại khỏi kết quả đọc. Ba hàng gần nhất được phép đọc phải là **P3, P2, P4**. Nếu chỉ lấy ba hàng gần nhất toàn kho rồi mới bỏ hai hàng bị cấm, bạn sẽ chỉ còn P3, một hướng dẫn tải hóa đơn. Trong tình huống đó hệ thống bỏ lỡ chính ngoại lệ P2.

Truy vấn từ khóa được rút gọn còn “đổi trả”. Cả P1 và P2 có cụm từ này, nhưng P2 mới trả lời được câu hỏi về khắc tên. Khi so chất lượng trên [lab tích hợp](README.md), dùng cùng câu hỏi tự nhiên và embedding của câu hỏi đó, cùng bộ nhãn và cùng giới hạn kết quả. Các tọa độ tự đặt ở đây chỉ nhằm dựng một phản ví dụ có thể lặp lại.

| Chế độ | Cách xếp hạng trong `search` | Lỗi cần tìm |
|---|---|---|
| `lexical` | So khớp toàn văn bằng `@@`, xếp `ts_rank_cd` giảm dần | Câu hỏi chứa thêm một từ vắng mặt trong đoạn |
| `dense` | Tính khoảng cách cosine `<=>` trên tập được đọc, lấy nhỏ nhất | Hai quy định cùng chủ đề nhưng khác đơn vị |
| `hybrid` | Lấy tối đa `2*k` kết quả mỗi nhánh, cộng điểm theo thứ hạng rồi cắt còn `k` | Đoạn chung chung xuất hiện ở cả hai nhánh lấn đoạn đúng |

### Một đoạn văn sau khi bị tách khỏi tiêu đề

Giả sử trang gốc có tiêu đề “Đổi trả bàn phím tiêu chuẩn”, còn đoạn vừa cắt được chỉ ghi “Trong 14 ngày kể từ ngày nhận hàng”. Nếu bạn đưa riêng đoạn này cho mô hình, nó có thể trả lời cả câu hỏi về tai nghe. Tên của sản phẩm đã mất trước khi truy xuất.

Xem [hàm embed](models.py) và [hướng dẫn của EmbeddingGemma 300M](https://huggingface.co/google/embeddinggemma-300m#prompt-instructions). Câu tìm kiếm được thêm tiền tố `task: search result | query: `. Phía tài liệu dùng `title: none | text: ` khi chưa có tiêu đề riêng. Đây là quy ước cho mô hình đang thử. Khi đổi thư viện, kiểm tra xem thư viện đã tự thêm tiền tố hay chưa.

**Thí nghiệm về cách chia đoạn.** Tạo một bản sao của kho. Tách P1 thành tiêu đề và phần thời hạn như trên. Giữ nguyên mã, phiên bản thử nghiệm, câu hỏi và quyền. Thử lần lượt ba cách lập chỉ mục.

| Bản | Văn bản dùng để tìm kiếm | Điều cần kiểm tra |
|---|---|---|
| A | Chỉ có phần thời hạn | Câu hỏi về bàn phím và tai nghe khác nhau thế nào khi thiếu tên sản phẩm? |
| B | Tên tài liệu và phần thời hạn | Hạng của P1 có cao hơn ở câu đúng sản phẩm không? |
| C | B như trên và điều kiện áp dụng lấy từ danh mục đã duyệt | Phải hỏi lại bao nhiêu lần khi thiếu loại sản phẩm? |

Lưu riêng chuỗi dùng để tạo chỉ mục và phần được phép trích dẫn kèm tiêu đề gốc. Mỗi khi đổi đầu vào embedding, tạo lại vector của tài liệu bị đổi. Nếu thay mô hình, dựng chỉ mục mới tương thích rồi so sánh trước khi chuyển lưu lượng. Giữ tiêu đề và ngữ cảnh bổ sung trong cùng phạm vi quyền với nguồn. Tự động thêm bối cảnh từ cả tập tài liệu có thể kéo vào dữ liệu mà người đọc đoạn này không được phép xem.

Trong [nghiên cứu của Anthropic](https://www.anthropic.com/research/contextual-retrieval), nhóm thử thêm ngữ cảnh riêng cho từng đoạn trước khi tạo embedding và chỉ mục BM25, sau đó thử xếp hạng lại. Bài này dùng PostgreSQL `ts_rank_cd` và RRF. Nếu thử thêm bộ xếp hạng lại, đo số nguồn đúng bị mất trước và sau khi cắt danh sách cùng độ trễ tăng thêm. Kết quả của nghiên cứu kia không dự đoán sẵn kết quả trên kho tiếng Việt.

### Mở rộng trên PostgreSQL thật

Trong **bản sao** của [`live/seed.py`](seed.py), thay phần từ `vectors = embed(...)` đến hết hàm `main` bằng phần thân sau, giữ nguyên dòng đọc `records` ở trước và phần gọi `main()` ở cuối tệp. Chạy lại đúng lệnh `--live --smoke` ở mục 1. Trình chạy vẫn tải mô hình, nhưng đoạn thay thế chỉ kiểm tra kho dữ liệu và bỏ bước sinh câu trả lời. Đừng dùng số đo của bản sao để báo chất lượng embedding thật.

```text
    from store import confirm
    order = ["M1", "P1-old", "P3", "P2", "P4", "P5", "P6", "P7", "P8", "P1"]
    keys = [d["id"] if d["active"] else d["id"] + "-old" for d in records]
    vectors = [[1.0, float(order.index(key))] + [0.0] * 766 for key in keys]
    bootstrap(records, vectors)
    vector = [1.0] + [0.0] * 767
    for query in ("đổi trả", "đổi trả zzzprobe999"):
        for mode in ("lexical", "dense", "hybrid"):
            rows = search(query, vector, k=3, mode=mode)
            print(mode, [(r["id"], r["version"]) for r in rows])
            if mode == "dense":
                assert [r["id"] for r in rows] == ["P3", "P2", "P4"]
        print("DATABASE", json.dumps(checks(query, vector)))
    for d in records:
        allowed = d["active"] and d["tenant"] == "sen"
        assert confirm(d["id"], d["version"], d["text"]) == allowed
        assert not confirm(d["id"], d["version"], d["text"] + "!")
```

**Vì sao nhánh từ khóa rỗng ở lượt hai?** [`plainto_tsquery`](https://www.postgresql.org/docs/17/textsearch-controls.html) nối các từ sau xử lý bằng AND. Với cấu hình `simple`, từ mới vắng mặt sẽ làm nhánh từ khóa rỗng. Nhánh dense vẫn giữ thứ tự cũ vì ta cố định vector. Hybrid lúc đó lấy thứ tự từ dense. Chỉ mục GIN giúp tra các từ đã lưu trong cột `terms`, bản thân nó không tìm từ đồng nghĩa hay sửa lỗi gõ tiếng Việt.

### Tự tính Reciprocal Rank Fusion

[Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf) (RRF) cho mỗi đoạn ở hạng $r$ một phiếu trị giá $1/(60+r)$, đếm hạng từ 1. Nhánh không tìm thấy đoạn đó đóng góp 0. Hằng số 60 là tham số của công thức, độc lập với số kết quả cần trả.

Lấy hai vị trí đầu của mỗi nhánh. Gọi P1 là A, P2 là B và P3 là C. Giả sử từ khóa trả A, B và vector trả C, B. Nếu chỉ được chuyển một đoạn cho LLM, đoạn nào thắng? Tự tính trước khi chạy ví dụ độc lập sau.

```python
def fuse(rankings, width):
    scores = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking[:width], start=1):
            scores[doc] = scores.get(doc, 0) + 1 / (60 + rank)
    return sorted(scores, key=lambda doc: (-scores[doc], doc))

lists = [["A", "B"], ["C", "B"]]
assert fuse(lists, 2) == ["B", "A", "C"]
assert fuse(lists, 1) == ["A", "C"]
print(fuse(lists, 2), fuse(lists, 1))
```

<details>
<summary>Đáp án và lý do phải tách độ rộng ứng viên khỏi k</summary>

B nhận $2/62$ xấp xỉ 0,03226. A và C mỗi đoạn chỉ nhận $1/61$ xấp xỉ 0,01639. Với `k=1`, kho lấy hai kết quả mỗi nhánh rồi mới chọn B. Nếu mỗi nhánh chỉ chuyển một đoạn, B biến mất trước khi cộng điểm. Nếu A mới là nguồn đúng, chính việc hai nhánh cùng ưu tiên B lại làm kết quả tệ đi. Phải đối chiếu với nhãn nguồn.

</details>

## 3. Chứng minh truy vấn nào chạy HNSW · 15 phút

HNSW (*Hierarchical Navigable Small World*) là chỉ mục đồ thị nhiều tầng để tìm láng giềng gần đúng. Có thể tạo chỉ mục thành công nhưng PostgreSQL vẫn chọn quét tuần tự trên mười hàng. [`checks`](store.py) thử hai đường trong một giao dịch riêng dùng [Repeatable Read](https://www.postgresql.org/docs/17/transaction-iso.html), để hai bên nhìn cùng một trạng thái dữ liệu.

1. **Mốc chính xác.** Hạn chế index scan và bitmap scan, tính khoảng cách trên các hàng hợp lệ, phá hòa theo `id`. Kiểm tra nút `Seq Scan` đã chạy.
2. **Đường gần đúng.** Bật lại index scan, hạn chế quét tuần tự và bước sắp xếp riêng. Giữ `ORDER BY embedding <=> %s::vector LIMIT %s` để có thể dùng chỉ mục cosine. Bật `hnsw.iterative_scan = strict_order` để tìm thêm ứng viên khi bộ lọc loại bớt hàng, trong giới hạn tài nguyên của pgvector.
3. **Đọc bằng chứng.** [`EXPLAIN (ANALYZE, FORMAT JSON)`](https://www.postgresql.org/docs/17/sql-explain.html) thực thi truy vấn. Hàm duyệt các nút của kế hoạch, kiểm tra tên chỉ mục `docs_hnsw` và số vòng lặp thực tế lớn hơn 0. Chạy lại từng truy vấn với cùng thiết lập để lấy các cặp mã và phiên bản. Báo cáo chỉ giữ số đếm, cờ và phiên bản phần mềm.

Các cờ [điều chỉnh planner](https://www.postgresql.org/docs/17/runtime-config-query.html) chỉ có hiệu lực trong giao dịch với `SET LOCAL`. Chúng tác động đến lựa chọn của PostgreSQL, nên vẫn cần đọc kế hoạch. Đừng áp dụng nguyên bộ cờ này cho ứng dụng. Trong `search`, cả dense và nhánh vector của hybrid dùng tìm chính xác để tách tác động của mô hình embedding khỏi sai số chỉ mục.

**Đọc báo cáo.** Đặt $E$ là tập kết quả chính xác và $H$ là tập kết quả gần đúng. `overlap_count` bằng số phần tử chung. `overlap_at_k` bằng $|E \cap H| / |E|$. Nếu E gồm A, B, C và H gồm C, B, D thì độ trùng bằng 2/3. Ngay cả khi H trả đủ ba hàng, A vẫn mất. Nếu chỉ có hai hàng hợp lệ trong E thì mẫu số là 2. Trên bộ thử này, tập rỗng là lỗi cần điều tra.

Một kết quả 3/3 cũng có thể đi cùng câu trả lời sai. Cả hai cách tìm có thể cùng đưa tài liệu về thời hạn đổi trả thông thường vào đầu danh sách cho câu hỏi về hàng khắc tên. Với một truy vấn và một kho rất nhỏ, chưa thể kết luận về độ trễ, hiệu quả ở quy mô lớn hay chất lượng câu trả lời. Xem thêm [lọc và quét lặp trong pgvector 0.8.1](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.1/README.md).

## 4. Kiểm tra trước khi trả lời · 10 phút

Một đoạn đã được chọn lúc 10 giờ. Lúc 10 giờ 01, phiên bản đó bị thu hồi. Một phút sau mô hình mới chọn xong mã. Nếu ứng dụng chỉ so mã với danh sách ban đầu, nó vẫn có thể trả nội dung cũ. `confirm` mở kết nối đọc mới để kiểm tra đồng thời mã, phiên bản và toàn văn dưới RLS hiện tại. [`deliver`](policy.py) chặn phát khi kiểm tra thất bại hoặc có ngoại lệ. Cách này vẫn còn khoảng thời gian giữa lần kiểm tra cuối và lúc gửi. Nó cũng không xác minh đoạn được chọn có trả lời đúng câu hỏi hay không.

**Bài tập cuối.** Chọn ba câu gồm một câu dùng đúng từ trong nguồn, một câu diễn đạt lại và một câu thiếu thông tin. Trước khi chạy, ghi mã nguồn chuẩn hoặc quyết định từ chối. Sau khi chạy, ghi thứ hạng ở từng nhánh, mã do mô hình chọn và kết quả kiểm tra cuối. Tình huống nào cần đổi cách tìm, tình huống nào cần sửa bước chọn hoặc từ chối?

<details>
<summary>Cách chấm và bước điều tra tiếp theo</summary>

- Nếu nguồn chuẩn biến mất ở cả ba nhánh, kiểm tra nguồn đó có thuộc Sen và còn hiệu lực trước khi đổi cách chia đoạn hay mô hình embedding.
- Nếu nguồn hiện ở một nhánh nhưng biến mất sau khi gộp, xem lại độ rộng ứng viên và phép cộng RRF. Đo lại trên cùng bộ câu hỏi.
- Nếu nguồn có trong ba ứng viên cuối nhưng LLM chọn sai, tập trung vào bước chọn. Nếu câu thiếu thông tin vẫn được trả lời, đo tỷ lệ từ chối trên riêng nhóm này.
- Nếu `confirm` từ chối, dừng phát và đọc lại dữ liệu được phép trong lượt mới. Không lấy văn bản cũ từ bộ nhớ đệm để bù.

</details>

**Qua bài khi** chứng minh được số hàng hợp lệ và việc từ chối ghi, tính đúng một ví dụ RRF, giải thích được mẫu số của độ trùng HNSW và chỉ ra bước đầu tiên làm mất nguồn chuẩn trong một ca. Lưu bảng kết quả bằng mã và số đếm. Không lưu DSN, vector, kế hoạch thô hay toàn văn.

## 5. Khi top 1 đúng nhưng câu ngoài phạm vi vẫn lọt

Trong [thí nghiệm về mức đủ của nguồn](improvement.md), nhánh F chỉ thấy đoạn đầu, còn A có thể chọn một trong ba đoạn. Tìm một trường hợp F chọn nhầm dù đoạn đầu đúng chủ đề. Nếu tăng k, sẽ có thêm nguồn trả lời đúng hay chỉ có thêm đoạn dễ nhầm? Kiểm tra [từng danh sách ứng viên](measurements/README.md) trước khi trả lời.

## 6. Đổi kho tài liệu

Đọc [Z01+ trên E](studies/zd-e-qwen3-5-4b.txt), đối chiếu `proof.raw` với `pred` rồi [tự gọi hàm kiểm tra](study_lab.md). Hãy giải thích vì sao truy xuất đúng B6 ở hạng đầu mà không có câu trả lời. Sau đó phân biệt lỗi xảy ra trước và sau khi mô hình chọn nguồn.
