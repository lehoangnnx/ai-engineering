# Bảy dự án qua bảy lượt chạy

[Hướng dẫn chạy](README.md) · [Bản ghi JSON](runs.json) · [Bảy job cùng commit](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975)

Đọc báo cáo theo hai câu hỏi. Dữ liệu đã đi hết hệ thống chưa? Người dùng có nhận đúng kết quả không? Chẳng hạn, khi chạy D5, việc tìm được bản sửa qua kiểm thử và việc model tự viết đúng ngay từ đầu là hai kết quả khác nhau.

**Cách kiểm tra.** Mỗi phần dưới có đường dẫn tới job. Mở bước `Run isolated project` và tìm dòng `FIELD`. Bản ghi trong Git bổ sung mã job để tra cứu. `verified` lấy từ cùng commit [240f470cb21a](https://github.com/lehoangnnx/ai-engineering/commit/240f470cb21a0ed3dbb373b170f3742bd4e0cb33). `earlier` giữ các lần thử được dùng để so sánh. Lỗi xảy ra trước khi có JSON được dẫn thẳng tới log. Các số ở đây mô tả dữ liệu thực hành, không phải cam kết chất lượng dịch vụ.

```bash
# Kiểm tra lại dữ liệu đã ghi trong Git, không gọi model
python3 -B scripts/field_report.py

# Nếu đã chạy cả bảy bài từ thư mục gốc, kiểm tra kết quả của bạn
python3 -B scripts/field_report.py --out projects/field/out
```

<a id="d1"></a>

## D1 · Một câu trả lời đúng cần đủ hai quyền

[Chạy D1](../../paths/master/D1.md#chay-that) · [Log D1](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716130)

Câu hỏi về nhà cung cấp Sao Bắc cần nối S1 (giao linh kiện M8) với S2 (M8 được dùng ở dây chuyền Đỏ). Dữ liệu còn có M80 và một tổ chức khác dùng M8. EmbeddingGemma xếp hạng tài liệu có quyền đọc. Neo4j nối chính xác hai cạnh và kiểm tra lại quyền ở nguồn thứ hai. Qwen chọn **Đỏ**. Điểm cosine của tài liệu đầu là 0,7142, không thể đọc thành xác suất câu trả lời đúng.

| Quyền và trạng thái tài liệu | Đường đi hợp lệ |
|---|---|
| Mua hàng và vận hành | S1 + S2 |
| Chỉ mua hàng, hoặc chỉ vận hành | Không có |
| Đủ hai vai trò nhưng S2 bị thu hồi | Không có |

Thử tách lỗi tìm kiếm khỏi lỗi cấp quyền. Nếu đưa cả năm tài liệu vào prompt trước khi lọc, câu trả lời cuối có thể vẫn là Đỏ trong khi phần truy cập đã sai. Trong bài này các cạnh được nạp sẵn và câu trả lời thuộc tập hữu hạn. Chưa đo chất lượng trích quan hệ từ PDF, tính nhất quán khi có cập nhật đồng thời hoặc độ chính xác trên toàn kho.

<a id="d2"></a>

## D2 · Duyệt đúng đơn nhưng sai phiên bản

[Chạy D2](../../paths/master/D2.md#chay-that) · [Log D2](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716145)

Model nhận diện `refund`. Bước xác nhận của người vận hành do kịch bản kiểm thử cung cấp. Công cụ MCP đọc đơn. LangGraph dừng, đóng rồi mở lại tệp checkpoint. Lần đầu, đơn thay đổi trước khi duyệt nên kết quả là `stale`. Lần hai, người xác nhận thiếu quyền nên kết quả là `denied`. Lần ba mới ghi `recorded`.

Đọc sổ PostgreSQL sau hai lần gửi lại song song. Chỉ có **một dòng R7, phiên bản 2, số tiền 2.150.000** và một bản ghi outbox. Nếu kiểm thử chỉ đọc câu trả lời “thành công”, ta không biết dịch vụ có ghi hai lần hay chưa. Chưa có giao dịch ngân hàng. Cần đối soát phía nhận độc lập khi nối cổng thanh toán.

<a id="d3"></a>

## D3 · OCR chính xác vẫn có thể tạo bút toán sai

[Chạy D3](../../paths/master/D3.md#chay-that) · [Log D3](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716126)

| Ảnh đầu vào | Kết quả đọc và kiểm tra | Tác động |
|---|---|---|
| Đủ số liệu | 2 × 500 + 1 × 300 + 130 = 1.430 | Ghi sổ một lần |
| Hai dòng sai bù nhau | 900 + 400 + 130 vẫn bằng 1.430 | Chuyển duyệt từng dòng |
| Thiếu tổng | Đọc đúng ô trống | Chuyển duyệt do thiếu trường |

Tesseract và Poppler đã xử lý ba PDF. So với mẫu gốc có **23/23 ô có số khớp** và một ô trống được nhận đúng. Chỉ 2/3 chứng từ đủ trường, 1/3 đủ điều kiện ghi. Tỷ lệ 1/3 mô tả quyết định trên ba tình huống cố ý tạo ra. Chưa có mẫu độc lập từ nhiều nhà cung cấp.

<a id="d4"></a>

## D4 · Hai cách trả sai doanh thu

[Chạy D4](../../paths/master/D4.md#chay-that) · [Log D4](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716259)

| Cấu hình | Định tuyến đúng | Câu trong phạm vi được trả đúng |
|---|---|---|
| [Model chọn thành phố](https://github.com/lehoangnnx/ai-engineering/actions/runs/53173805639/job/164661683235) | 2/3 | 1/2 |
| [Tách chỉ số và địa danh](https://github.com/lehoangnnx/ai-engineering/actions/runs/53174273746/job/164663164552) | 5/6 | 2/3 |
| Thêm ví dụ phân biệt chỉ số | 6/6 | 3/3 |

Ban đầu model chọn Huế cả ba lần. Một lớp kiểm tra đã chặn hai đề nghị không phù hợp. Ở lượt hai, có câu về Huế bị gắn nhãn OTHER. Bản cuối đưa ví dụ về giá trị thanh toán, tồn kho và truy vấn nguyên nhân vào prompt. Với sáu câu này, cả ba câu ngoài phạm vi đều được chuyển duyệt. Cỡ mẫu thay đổi sau lượt đầu và các câu đã được xem khi sửa. Hãy thử câu hỏi về số lượng đơn thay vì tổng tiền trước khi kết luận.

Ngay cả khi chọn đúng HCM, truy vấn nối toàn bộ sự kiện vẫn trả **330**. Thay bằng điều kiện tồn tại trong cùng tổ chức cho **240**, gồm Book 60 và Gear 180. Ở Huế kết quả là Gift 30. RLS trên hai bảng giới hạn phạm vi dữ liệu. Quy tắc tính doanh thu vẫn cần một bộ đối chứng riêng.

<a id="d5"></a>

## D5 · Đọc lịch sử thử trước khi chấm coding agent

[Chạy D5](../../paths/master/D5.md#chay-that) · [Log D5](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716057)

Ba trong bốn test ban đầu thất bại. [Phiên bản đầu](https://github.com/lehoangnnx/ai-engineering/actions/runs/53173805639/job/164661682827) chỉ chọn trong các biểu thức soạn trước. Phiên bản mới yêu cầu sinh biểu thức và giới hạn cây cú pháp trước khi đưa vào tệp Python tạm.

Với 7 sản phẩm giá 101 và giảm 50%, làm tròn từng món cho 7 × 51 = 357. Làm tròn một lần cho cả dòng cho 354. Trong [lượt bốn](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175068262/job/164665702440), biểu thức Qwen sinh vẫn làm tròn từng món. Phương án dự phòng `round_unit` cũng sai. `round_line` mới vượt **4/4** test. Ở [lượt năm](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175254728/job/164666293561), model đặt sai dấu ngoặc và làm hỏng cả bốn test trước khi chọn đúng phương án dự phòng.

Ở lượt bảy, thứ tự thử là `generated` (3 lỗi) → `round_unit` (3 lỗi) → `round_line` (0 lỗi). Bản được chọn qua bốn test và **1.250/1.250** tổ hợp kiểm tra riêng bằng Decimal. Số lần dùng phương án dự phòng là 2. Không có merge tự động. Các test đều nằm trong repo, kể cả test có tên `test_unseen`.

<a id="d6"></a>

## D6 · Có gói âm thanh chưa chắc đã nghe đúng

[Chạy D6](../../paths/master/D6.md#chay-that) · [Log D6](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667715798)

[Lượt một](https://github.com/lehoangnnx/ai-engineering/actions/runs/53173805639/job/164661683200) và [lượt hai](https://github.com/lehoangnnx/ai-engineering/actions/runs/53174273746/job/164663164566) hết thời gian chờ. [Lượt ba](https://github.com/lehoangnnx/ai-engineering/actions/runs/53174770050/job/164664754897) ghi được trạng thái ICE completed ở cả hai phía nhưng kết nối vẫn đang thiết lập và chưa có gói RTP đi. [Lượt bốn](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175068262/job/164665702357) cố định thêm phiên bản thư viện, nhận 432 gói ở đầu gọi. Nhiều phiên bản đổi cùng lúc nên chưa quy lỗi cho một gói cụ thể.

Khi nghe lại câu “Please tell me your order number.” ở lượt bốn, Whisper ghi “Please help me your order at Humber.”. Vì vậy [lượt năm](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175254728/job/164666293621) dùng cùng một câu hỏi, thay đổi giọng hoặc tốc độ phản hồi. Whisper tiny nhận sai 3/6 từ ở cả ba cấu hình. [Lượt sáu](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175516700/job/164667106628) truyền được âm nhưng thiếu `vocabulary.txt` khi khởi tạo bộ nhận dạng thứ hai. Lượt bảy tải đủ các tệp tại cùng một phiên bản và chạy lại từ đầu. Cả ba cuộc gọi độc lập đều truyền âm qua WebRTC trên cùng máy. Tham số tốc độ là giá trị đặt cho eSpeak NG.

| Giọng và tốc độ | Nhận dạng câu trả lời | WER | Số gói nhận | Sau thu đến có tiếng |
|---|---|---|---|---|
| en-us 145 | Please help me your order at Humber. | 3/6 | 423 | 441 ms |
| en-us 120 | Please help me your order at Humber. | 3/6 | 451 | 464 ms |
| en-gb 145 | Please tell me your Lord at Humber. | 3/6 | 416 | 400 ms |

WER tính khoảng cách chỉnh sửa ở cấp từ chia cho số từ tham chiếu sau khi chuyển chữ thường và bỏ dấu câu. Chỉ một lỗi trong câu sáu từ đã làm WER tăng khoảng 16,7 điểm phần trăm. Thước đo từ khóa `number` có thể đúng khi phần khác của câu vẫn sai. Mỗi cấu hình mới được thử một cuộc trong lượt này, bao gồm ảnh hưởng khởi động lần đầu. Không dùng bảng để chọn giọng tối ưu cho khách hàng.

Trong 3/3 cuộc gọi, bộ phân loại theo từ khóa đã nhận ra yêu cầu về đơn hàng. Các lượng âm thanh chưa phát bị hủy theo thứ tự là 5,148 giây, 5,148 giây, 5,148 giây. Mỗi cuộc loại một đoạn cũ gửi muộn. Đồng hồ độ trễ bắt đầu sau khi đã thu xong và đợi 400 ms. Phép đo bỏ qua thời gian phát hiện hết lượt của khách.

**Đối chiếu trên cùng ba WAV chiều về.** Whisper small.en ghi nhận số lỗi lần lượt là 1/6, 0/6, 1/6. Kết quả theo đúng thứ tự trong bảng.

- en-us 145 — “Please tell me your order, Humber.”
- en-us 120 — “Please tell me your order number.”
- en-gb 145 — “Please tell me your order, Humber.”

Tổng số phép sửa giảm từ 9/18 xuống 2/18. Giọng Mỹ ở tốc độ 120 cho câu hoàn toàn khớp. Hai câu còn lại đều mất đúng từ “number”, một lỗi đáng chú ý với yêu cầu cung cấp mã đơn. Đây là bước nghe lại sau cuộc gọi. Phần nhận dạng câu hỏi trực tiếp vẫn dùng tiny. Chất lượng của giọng máy tiếng Anh chưa cho biết kết quả với người Việt nói qua mạng điện thoại.

<a id="d7"></a>

## D7 · So sánh với cách xếp đơn giản nhất

[Chạy D7](../../paths/master/D7.md#chay-that) · [Log D7](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175710975/job/164667716115)

Trong danh mục sáu sản phẩm mẫu, tìm theo từ, vector và hợp nhất thứ hạng đều đúng **4/4** ở vị trí đầu. Mã V02 hết hàng không xuất hiện trong top 3. Bộ này chưa phân biệt được ba phương pháp. Cần truy vấn đồng nghĩa ít trùng từ, sai chính tả và mã gần giống.

Phần gợi ý dùng **MovieLens 100K**. Cắt theo thời gian cho 79.999 lượt trước và 20.001 lượt sau. 95 lượt thích sau mốc dành cho phim chưa có trong danh mục cũ bị loại khỏi mục tiêu đánh giá. Có 287 người còn ít nhất một mục tiêu, gồm 192 người chưa từng đánh giá trước mốc và 95 người đã có lịch sử.

| Phương pháp | Recall@10 | NDCG@10 | Số phim đề xuất | Hit@10 nhóm có lịch sử |
|---|---|---|---|---|
| Phổ biến | 0,08592 | 0,27395 | 74 | 0,49474 |
| SVD | 0,04641 | 0,1174 | 312 | 0,48421 |
| SVD có dự phòng | 0,08381 | 0,27013 | 309 | 0,49474 |
| EASE có dự phòng | 0,09383 | 0,28009 | 254 | 0,53684 |

Ở tập validation bên trong phần huấn luyện, NDCG@10 lần lượt là 0,26587, 0,27322 và 0,26924 cho hệ số 20, 100 và 500. Dùng 100 cho EASE. So với xếp theo độ phổ biến, NDCG@10 tăng **0,00614** và số phim khác nhau được đề xuất tăng từ 74 lên 254 trên 1.616 phim đủ điều kiện. Nhóm chưa có lịch sử vẫn dùng độ phổ biến. Không có bằng chứng tăng doanh số hay ý nghĩa thống kê.

Điểm SVD thuần thay đổi giữa [lượt ba](https://github.com/lehoangnnx/ai-engineering/actions/runs/53174770050/job/164664754786) và [lượt bốn](https://github.com/lehoangnnx/ai-engineering/actions/runs/53175068262/job/164665702355) dù cùng dữ liệu. Hàng toàn 0 về lý thuyết không có thông tin xếp hạng. Ép điểm hàng này về đúng 0 trước khi sắp xếp ổn định giúp tránh dùng sai số số học làm tín hiệu. Để phục vụ người mới, chuyển sang độ phổ biến hợp lý hơn phá hòa theo mã phim.

Nguồn dữ liệu [GroupLens](https://grouplens.org/datasets/movielens/100k/), F. Maxwell Harper và Joseph A. Konstan (2015), [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872). Bộ kiểm tra đã được xem ở các vòng trước. Khi nộp dự án, đóng băng phương pháp rồi đánh giá lại trên mốc thời gian khác.

[Chọn dự án để làm](README.md) · [Bản đồ kiến thức](../../paths/master/README.md)
