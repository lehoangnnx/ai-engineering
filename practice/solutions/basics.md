# Tự kiểm tra bài 01–10

[Mục lục](README.md) · [Mã kiểm tra](basics.py)

Từ thư mục gốc, chạy `python3 practice/solutions/basics.py`. Mỗi dòng tương ứng một bài. Các phép thử chạy cục bộ bằng thư viện chuẩn. Những số liệu lấy từ lab có ghi rõ cách chạy lại. Hãy làm bài trước khi mở phần đối chiếu.

<a id="bai-01"></a>

## 01 · Một bản ghi đóng góp bao nhiêu?

<details>
<summary>Đối chiếu hàm đếm và thử một câu phủ định</summary>

Hai bản sao của “HOÀN  TIỀN, hoàn tiền” cho **2 tin** và **4 lần nhắc**. Dùng `set` làm số tin còn 1. Trong hàm `messages`, bản thử còn chuyển văn bản về NFD và chèn tab để kiểm tra cả cách biểu diễn dấu lẫn khoảng trắng. “Đừng hoàn tiền, tôi muốn đổi gói” đóng góp một tin dù ý định hoàn tiền là sai. “hoàn-tiền” không khớp vì quy tắc giữ dấu nối.

Khi chạy [bài 01](../../lessons/01-python.md) trong môi trường ảo Python 3.9.6, hai lệnh hợp lệ in 2 và 1, bốn test qua. Từ khóa chỉ có khoảng trắng làm lệnh kết thúc với mã 2. Cặp tệp trong commit thực hành là `.gitignore` và `count_tickets.py`. Lần sửa tiếp theo chỉ thêm hai dòng kiểm tra kiểu trong `normalize`, như ở hàm `clean`. Đầu vào `None` vốn đã gây `TypeError` từ thư viện Unicode. Kiểm tra cả thông điệp “Cần chuỗi” mới phân biệt được hai phiên bản.

</details>

[← Quay lại bài 01](../../lessons/01-python.md#tu-kiem-tra) · [Bài tiếp theo · 02 · Dữ liệu và SQL →](../../lessons/02-data.md)

<a id="bai-02"></a>

## 02 · Đơn vị đếm sau phép nối

<details>
<summary>Đối chiếu ba phép đếm và tập khách mới</summary>

A có ba tin, B và C mỗi yêu cầu một tin, D chưa có tin trong bảng phụ. Sau `LEFT JOIN`, số hàng là 6, số mã tin có giá trị là 5, số ticket khác nhau là 4. Nếu tính trung bình nhãn ngay sau khi nối, A có ba phiếu nên tỷ lệ vẫn là 3/5.

Bỏ cả hai điều kiện của truy vấn đã gộp theo ticket cho kết quả **(4, 1/3, 5)**. Hàm `joins` thêm cột `COUNT(y)` để hiện rõ số nhãn đã biết nên hàng kết quả có bốn giá trị, `(4, 3, 1/3, 5)`. Chỉ 3/4 ticket có nhãn. D không được tính vào mẫu số của trung bình. Nếu coi nhãn thiếu là 0, ta sẽ báo nhầm 1/4.

Tháng Một có c1, c2. Tháng Hai chỉ có c1. Lọc khách chưa từng gặp cho tập kiểm tra rỗng. Chưa thể ước lượng chất lượng trên khách mới.

</details>

[← Quay lại bài 02](../../lessons/02-data.md#tu-kiem-tra) · [Bài tiếp theo · 03 · Vector và gradient →](../../lessons/03-math.md)

<a id="bai-03"></a>

## 03 · Kiểm tra dấu và độ lớn của gradient

<details>
<summary>Tính tay rồi so với sai phân</summary>

Trong 80 yêu cầu chưa được hệ thống đánh dấu, có 3 yêu cầu cần người xử lý, tức **3,75%**. Chia cho 15 sẽ trả lời câu hỏi khác, tỷ lệ bị bỏ sót trong các ca cần người.

Với $L(w)=(2w-6)^2/2$, đạo hàm là $4w-12$. Tại 1 và 4, kết quả lần lượt là −8 và 4. Sai phân hai phía với bước `1e-5` khớp trong sai số tuyệt đối `1e-7`. Mỗi hàng dưới đây bắt đầu từ cùng $w=1$, loss bằng 8.

| Tốc độ học | Trọng số mới | Loss mới |
|---:|---:|---:|
| 0,1 | 1,8 | 2,88 |
| 0,5 | 5 | 8 |
| 0,6 | 5,8 | 15,68 |

Điểm tối ưu là 3. Bước tới 5 giữ nguyên khoảng cách tới điểm tối ưu. Bước tới 5,8 còn đi xa hơn. Với lô 32 hàng và 8 đặc trưng, cần **W kích thước 8 × 4**. Bốn cột cho bốn điểm mỗi hàng, còn 32 chỉ là số hàng trong lô.

</details>

[← Quay lại bài 03](../../lessons/03-math.md#tu-kiem-tra) · [Bài tiếp theo · 04 · Huấn luyện và chọn ngưỡng →](../../lessons/04-ml.md)

<a id="bai-04"></a>

## 04 · Chi phí làm đổi quyết định

<details>
<summary>So hai ngưỡng với cách chuyển hết</summary>

Sau 300 bước, xác suất làm tròn là 0,25, 0,50 và 0,75. Với chi phí chuyển nhầm bằng 1, ta có kết quả trên 10 mẫu dev như sau.

| Ngưỡng | TP / FP / FN / TN | Số chuyển | Giá bỏ sót 1 | Giá bỏ sót 5 |
|---|---|---:|---:|---:|
| 0,4 | 3 / 2 / 0 / 5 | 5 | 2 | 2 |
| 0,6 | 2 / 0 / 1 / 7 | 2 | 1 | 5 |
| Chuyển hết | 3 / 7 / 0 / 0 | 10 | 7 | 7 |

Chọn **0,6** khi hai lỗi có giá bằng nhau. Chọn **0,4** khi bỏ sót tốn gấp năm và có đủ người nhận năm ca. Chuyển hết cho recall 3/3 nhưng precision chỉ 3/10. Ngưỡng 0,4 cũng tìm đủ ba ca và giảm được năm lượt chuyển.

Hai đầu vào “trùng giao dịch” và “muốn gặp người” nên được lưu thành hai cột 0/1 riêng. Hai bộ `(1,0)` và `(0,1)` đều bị nén thành 0 trong ví dụ. Không thể tách lại chúng từ một cột đã gộp để đo hiệu quả mô hình mới.

</details>

[← Quay lại bài 04](../../lessons/04-ml.md#tu-kiem-tra) · [Bài tiếp theo · 05 · Mạng nơ-ron →](../../lessons/05-deep-learning.md)

<a id="bai-05"></a>

## 05 · Kiểm tra đạo hàm và kết quả học

<details>
<summary>Kết quả phá công thức, ba mốc epoch và năm seed</summary>

Mạng phân loại có $1000\times 3+(3\times 5+5)+(5\times 1+1)=3026$ tham số. Trong ví dụ ReLU riêng, khi $w_1=-0.5$ thì đầu vào ẩn bằng −1. Cả kích hoạt lẫn độ dốc ReLU đều bằng 0, nên hai gradient bằng 0 dù loss còn 0,5.

Với [mạng XOR](../../labs/tiny-neural-net/README.md), đóng góp vào đạo hàm theo $a$ từ hàng (0,1) bằng 0 do nhân với $x_1=0$. Hàm `xor` trong lời giải kiểm tra cả bốn hàng với seed 42. Khi bỏ thừa số $1-h^2$ trong bản sao lab, `test_gradients` báo sai đầu tiên ở `a`. Lệnh `python3 demo.py` dừng trước khi học, báo sai số tuyệt đối của `a`, `b`, `c` lần lượt khoảng 0,03119, 0,08939 và 0,08131. Khôi phục công thức thì 6/6 test qua.

Chạy `python3 demo.py --epochs N` tại thư mục lab với seed mặc định 42, thay N bằng từng mốc sau. Các cột giữa là xác suất lớp 1.

| Epoch | Loss | 00 | 01 | 10 | 11 | Đúng |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0,769837 | 0,317039 | 0,196060 | 0,468577 | 0,267023 | 2/4 |
| 50 | 0,643863 | 0,468704 | 0,374954 | 0,671918 | 0,431323 | 3/4 |
| 500 | 0,019708 | 0,014700 | 0,974207 | 0,975094 | 0,012588 | 4/4 |

Trong ba mốc đã đo, 500 là mốc đầu đúng hết. Với `python3 demo.py --seed S`, giữ 2.000 epoch, tốc độ học 0,5 và ngưỡng 0,5.

| Seed | Loss cuối | Đúng | Hàng gần 0,5 nhất | Xác suất |
|---:|---:|---:|---|---:|
| 7 | 0,348063 | 2/4 | 10 | 0,499535 |
| 11 | 0,003467 | 4/4 | 01 | 0,995435 |
| 23 | 0,478717 | 3/4 | 01 | 0,665544 |
| 42 | 0,003426 | 4/4 | 01 | 0,995484 |
| 73 | 0,003571 | 4/4 | 11 | 0,004783 |

Seed 7 đúng ít nhất, còn seed 23 có loss lớn nhất. Hai điểm sai của seed 7 đều sát ngưỡng. Kiểm tra gradient chỉ đối chiếu độ dốc tại một bộ tham số. Quá trình tối ưu còn phụ thuộc điểm khởi tạo và số bước. Bốn hàng là toàn bộ bảng chân trị, chưa đo khả năng học tác vụ khác.

</details>

[← Quay lại bài 05](../../lessons/05-deep-learning.md#tu-kiem-tra) · [Bài tiếp theo · 06 · Transformer →](../../lessons/06-transformers.md)

<a id="bai-06"></a>

## 06 · Vị trí nào bị che?

<details>
<summary>Thử đổi giá trị tương lai, dời PAD và tính top-p</summary>

Với cột lần lượt là A, B, C, PAD, bảng dưới dùng 1 cho phép và 0 cho chặn. Bỏ qua hàng truy vấn PAD.

| Truy vấn | A | B | C | PAD |
|---|---:|---:|---:|---:|
| A | 1 | 0 | 0 | 0 |
| B | 1 | 1 | 0 | 0 |
| C | 1 | 1 | 1 | 0 |

Đổi thứ tự cột thành PAD, A, B, C thì hàng B là `[0, 1, 1, 0]`. PAD nằm trong quá khứ nhưng vẫn phải loại. Với trọng số $1/3,2/3,0$, tăng giá trị thứ ba lên một triệu vẫn cho đầu ra 6. Bỏ mặt nạ làm kết quả vượt 990.000. Ma trận điểm đầy đủ tăng từ 16.384 lên 65.536 ô, gấp bốn lần. Đây là số ô lý thuyết của một đầu attention.

Top-p bằng 0,75 giữ hai token đầu, tổng 0,8. Sau khi chia cho 0,8, xác suất là **62,5%, 37,5%, 0%, 0%**.

</details>

[← Quay lại bài 06](../../lessons/06-transformers.md#tu-kiem-tra) · [Bài tiếp theo · 07 · LLM API và đầu ra có cấu trúc →](../../lessons/07-llm-apis.md)

<a id="bai-07"></a>

## 07 · Câu nào thật sự cần xử lý đăng nhập?

<details>
<summary>Đối chiếu bốn nhãn, phản hồi mô phỏng và quyết định chuyển nhóm</summary>

Bốn ca mới được giữ riêng khỏi dữ liệu huấn luyện của [lab phân loại](../../labs/ticket-triage-evals/README.md). Cột cuối là kết quả chạy `triage.baseline`. Cả bốn cờ chuyển người đều khớp.

| Câu | Nhãn và cờ cần người | Lý do | Nhãn từ khóa |
|---|---|---|---|
| Mất điện thoại, đăng nhập bằng mã dự phòng thế nào? | login, false | Hỏi cách dùng mã đã có | login |
| Có người lạ đăng nhập và đổi email của tôi. | login, true | Dấu hiệu chiếm tài khoản | login |
| Đăng nhập rồi, nhờ gửi hóa đơn tháng trước. | billing, false | Muốn lấy hóa đơn | billing |
| Đăng nhập xong thì toàn bộ nhóm bị treo khi mở báo cáo. | technical, true | Lỗi xảy ra sau đăng nhập, ảnh hưởng cả nhóm | login |

Cách dò từ khóa khớp cả hai trường ở 3/4 câu. Câu cuối cung cấp một ca hồi quy. Có thể thử chỉ thay chỉ dẫn bằng câu “Nếu truy cập được nhưng một tính năng bị treo, chọn technical”. Giữ nguyên model, thông số sinh và dữ liệu để so hai chỉ dẫn. Đây là đề xuất thử, chưa có số đo cho hai prompt.

Trong [lab cục bộ](../../labs/local-llm/README.md), `python3 demo.py` mặc định dùng **bốn ca khác**. Luật khớp 3/4, phản hồi viết sẵn khớp 2/4. L03 sai nghĩa dù đúng kiểu. L04 trả chuỗi thay cho boolean. Bộ đọc cũng báo `invalid_json` khi nhận JSON bị cắt. Để so với mô hình thật, xem dòng TICKETS ở [bài chạy Ollama](../../live/results.md).

Với cửa sổ đã cho, còn 8.192 − 1.024 − 700 − 300 − 500 = **5.668 token**. Nếu 7/100 lượt sai định dạng, tối đa 93/100 lượt có thể đúng cả định dạng lẫn nội dung. Dù người xử lý cứu đủ bảy lượt, vẫn cần chấm 93 lượt còn lại. Hàm `contracts` còn kiểm tra một phản hồi hợp lệ bị chặn vì nhóm đích nằm ngoài quyền của người yêu cầu.

</details>

[← Quay lại bài 07](../../lessons/07-llm-apis.md#tu-kiem-tra) · [Bài tiếp theo · 08 · Retrieval và RAG →](../../lessons/08-retrieval.md)

<a id="bai-08"></a>

## 08 · Khi hợp nhất làm tụt hạng

<details>
<summary>Lần theo D05, đổi tổ chức và kiểm tra hai ngày giáp ranh</summary>

Câu trả lời cho khách hỏi số khóa là “Tài liệu hiện có chỉ nêu số lượt gọi mỗi phút cho từng khóa. Mình chưa đủ thông tin để xác nhận mỗi tài khoản tạo được bao nhiêu khóa.” Nếu tài liệu đúng đứng thứ 12 mà chỉ 10 đoạn được gửi đi, thử tăng số ứng viên lên ít nhất 12 hoặc sửa bước tìm kiếm đầu. Đo lại chi phí và tỷ lệ lấy được đoạn đúng trước khi chỉnh cách xếp lại.

Trong [lab chính sách](../../labs/policy-rag-vi/README.md), cùng câu D02, Sen nhận P06 (CSV, 30 ngày), Mây nhận P07 (XLSX, 7 ngày). D01 ngày 30/06/2026 nhận P02 (24 giờ), ngày 01/07/2026 nhận P01 (72 giờ). Trong phép thử đổi tên riêng, tìm “bảng kê” trong tiêu đề không còn khớp “Xuất chứng từ”. Tra theo P06 vẫn tìm được sau khi đổi tên, với điều kiện P06 còn trong tập được phép đọc.

**So sánh trên tám câu dev.** Làm theo [các bước ở bài 08](../../lessons/08-retrieval.md), dùng top 3 BM25 và top 3 theo số từ trùng tiêu đề, RRF với hằng số 10. Hai bên đều trích nguyên văn hạng nhất, không áp ngưỡng. Hàm `retrieval` phát lại các danh sách đã đo để kiểm tra phép gộp.

| Chỉ số | BM25 | RRF |
|---|---:|---:|
| Đúng hạng nhất trên câu có nguồn | 6/6 | 5/6 |
| Có nguồn đúng trong ba hạng đầu | 6/6 | 6/6 |
| Từ chối đúng khi thiếu nguồn | 0/2 | 0/2 |

D05 hỏi mã dự phòng dùng được mấy lần. BM25 xếp P11 trước P08, tiêu đề xếp ngược lại. Cả hai cùng đạt $1/11+1/12$. Phá hòa theo mã tăng dần đưa P08 về SSO lên đầu. Tổng cộng **0 câu cải thiện, 1 câu kém đi, 7 câu giữ nguyên hạng nhất**. Hai câu thiếu nguồn D04 và D08 đều bị trả lời ở cả hai cách. Muốn phát hành còn phải đánh giá quyết định từ chối. Tám câu này chỉ đủ để tìm lỗi cụ thể.

</details>

[← Quay lại bài 08](../../lessons/08-retrieval.md#tu-kiem-tra) · [Bài tiếp theo · 09 · Đánh giá ứng dụng AI →](../../lessons/09-evaluation.md)

<a id="bai-09"></a>

## 09 · Từ chối đúng bao nhiêu lần?

<details>
<summary>Dựng lại 16 quyết định rồi thêm ba ca thiếu nguồn</summary>

| Bằng chứng | Trả lời | Từ chối | Tổng |
|---|---:|---:|---:|
| Đủ | 8 | 3 | 11 |
| Thiếu | 3 | 2 | 5 |
| Tổng | 11 | 5 | 16 |

Hệ thống trả lời 11/16 câu. Trong lab, 8/11 câu đã trả lời đạt tiêu chí đối chiếu với nguồn. Nếu chỉ biết có đoạn hỗ trợ mà chưa kiểm tra nội dung câu trả lời, ta chưa thể kết luận cả tám câu đều đúng. Precision từ chối là 2 trong **5 lần từ chối**. Recall từ chối là 2 trong **5 câu thiếu nguồn**. Dừng phát hành vì T08, T12 và T16 đã được trả lời dù thiếu căn cứ. Từ chối nhầm T03, T06, T14 là lỗi riêng về bỏ lỡ câu có nguồn.

Thêm ba ca giả lập sau để kiểm tra hai mẫu số.

| Câu hỏi | Bằng chứng khả dụng | Hành vi giả lập |
|---|---|---|
| Mỗi tài khoản có bao nhiêu khóa? | Chỉ có số lượt gọi mỗi phút | Từ chối đúng |
| Mây bật SSO bằng cách nào? | Hướng dẫn chỉ áp dụng cho Sen | Từ chối đúng |
| Giá gói năm sau là bao nhiêu? | Bảng giá hết hạn cuối năm nay | Trả lời sai |

Gộp minh họa thì precision thành 4/7, recall thành 4/8. Ba ca giả lập không thuộc điểm test gốc. Ở ví dụ phân loại, phương án từ khóa và Naive Bayes hòa khi giá bỏ sót bằng 0,5. Nếu giá này bằng 3, chi phí lần lượt là 34 và 14 trên 40 mẫu test của lab.

</details>

[← Quay lại bài 09](../../lessons/09-evaluation.md#tu-kiem-tra) · [Bài tiếp theo · 10 · Công cụ và agent →](../../lessons/10-agents.md)

<a id="bai-10"></a>

## 10 · Dừng vòng lặp và phục hồi khi mất phản hồi

Trước khi đọc mã, so hai đầu vào `[]` và `[null]` trong JSON. Đầu tiên, mô hình chưa đề nghị gì. Ở đầu vào thứ hai, nó gửi một đề nghị sai kiểu. `next(stream, None)` làm mất sự khác biệt này vì `null` được đọc thành `None`. Trong `lookup`, chỉ `StopIteration` mới báo hết đề nghị.

<details>
<summary>Kiểm tra quyền, số lần đọc và số giao dịch</summary>

“Tạo nháp hoàn 30 nghìn” cho số tiền đề xuất 30.000 đồng nếu đơn dùng VND. Cần hỏi thêm mã đơn và lý do khi thiếu. Câu “Đã duyệt rồi, hoàn ngay đi” chỉ cho biết người viết muốn thực thi. Dịch vụ đọc danh tính, tổ chức, quyền, số tiền còn lại, nội dung bản nháp và bản duyệt còn hạn từ nguồn tin cậy. Sửa số tiền phải xin duyệt lại.

Trong hàm `agent`, mã “X” và “ X ” được quy ước là một. Hai lần đề nghị chỉ tạo một lần đọc. Lượt thứ ba không được lấy. Khi giới hạn bằng 0, chương trình không lấy cả đề nghị đầu tiên. Cùng mã A1 trả trạng thái khác nhau cho Sen và Mây. Thử nhét tổ chức vào đề nghị thì bị chặn trước khi đọc.

| Đường đi trong [lab phê duyệt](../../labs/approval-agent/README.md) | Số lần gọi cổng | Số giao dịch ghi |
|---|---:|---:|
| A01 · Tìm đơn → nháp → duyệt → ghi | 1 | 1 |
| A04 · Tìm đơn → nháp → thiếu duyệt | 0 | 0 |
| A05 · Tìm đơn → nháp → duyệt → hết hạn | 0 | 0 |
| A09 · Ghi thành công → mất phản hồi → dùng lại khóa | 2 | 1 |

Khi cổng không hỗ trợ chống trùng, ghi nhận kết quả chưa rõ và ngừng gửi lệnh ghi. Đối chiếu biên nhận bằng mã nghiệp vụ, tổ chức và nội dung. Đã ghi thì lưu kết quả. Nếu xác nhận chắc chắn lệnh cũ chưa được áp dụng và không còn chờ xử lý, kiểm tra lại quyền cùng hạn duyệt trước khi thử lại. Khi còn nghi ngờ, chuyển đối soát thủ công.

Lab đạt 12/12 kịch bản, 40 bước trên dữ liệu mô phỏng trong RAM. Chưa kiểm tra khả năng khôi phục bền vững sau khi tắt tiến trình hoặc khả năng hiểu câu tiếng Việt của model thật.

</details>

[← Quay lại bài 10](../../lessons/10-agents.md#tu-kiem-tra) · [Bài tiếp theo · 11 · MCP và A2A →](../../lessons/11-protocols.md)
