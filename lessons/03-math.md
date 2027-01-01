# 03 · Toán để đọc một bước học của mô hình

**03/40** · [← 02](02-data.md) · [Mục lục](../practice/map.md#chang-1) · [04 →](04-ml.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Vì sao hai mã gần nhau lại không thể thay thế?](#bao-gia)

Giả sử mỗi tin nhắn đã được chuyển thành hai con số. Làm sao kết hợp chúng thành một dự đoán? Làm sao biết dự đoán đáng tin đến đâu? Nếu đoán sai, nên thay đổi các hệ số theo hướng nào? Ba câu hỏi này lần lượt cần đại số tuyến tính, xác suất và đạo hàm.

## Mục tiêu

- Tính tích vô hướng, kiểm tra kích thước ma trận và giải thích độ tương đồng cosine (cosine similarity).
- Đọc xác suất có điều kiện, kỳ vọng và độ phân tán trên một mẫu nhỏ.
- Thực hiện một bước cập nhật theo hướng giảm của hàm mất mát (gradient descent) và kiểm tra đạo hàm bằng sai phân hữu hạn.

## 1. Từ đặc trưng đến điểm số

Một số đơn lẻ là **vô hướng**. Một dãy số có thứ tự là **vector**. Ví dụ $x=(2,1)$ có thể biểu diễn hai lần nhắc đến thanh toán và một tín hiệu tài khoản bị khóa. Vị trí của từng đặc trưng phải cố định từ lúc huấn luyện đến lúc dự đoán.

Với trọng số $w=(0.5,2)$ và hệ số chặn $b=-1$, mô hình tuyến tính cho điểm

$$
z=x\cdot w+b=2(0.5)+1(2)-1=2.
$$

Để tính tích vô hướng, ta nhân từng cặp thành phần ở cùng vị trí rồi cộng các tích lại. Nếu chỉ tăng đặc trưng thứ hai thêm một đơn vị, điểm sẽ tăng 2. Hệ số chặn là điểm của mô hình khi mọi đặc trưng đều bằng 0. Điểm $z$ có thể lớn hơn 1 nên ta chưa thể xem nó là xác suất.

Xếp ba ví dụ thành ba hàng của ma trận $X$. Mỗi cột là một đặc trưng.

$$
X=\begin{bmatrix}2&1\\0&1\\3&0\end{bmatrix},
\quad
w=\begin{bmatrix}0.5\\2\end{bmatrix},
\quad
Xw+b\mathbf{1}=\begin{bmatrix}2\\1\\0.5\end{bmatrix}.
$$

Kích thước phép nhân là $(3\times2)(2\times1)=(3\times1)$. Hai chiều ở giữa phải khớp. Vector toàn số 1 giúp cộng cùng một hệ số chặn vào mọi hàng.

### Khi chỉ quan tâm đến hướng

Độ dài Euclid của $x$ là $\lVert x\rVert_2=\sqrt{\sum_i x_i^2}$. Cosine của hai vector khác 0 là

$$
\operatorname{cos}(x,v)=\frac{x\cdot v}{\lVert x\rVert_2\lVert v\rVert_2}.
$$

Với $v=(4,2)$, tích vô hướng và tích hai độ dài đều bằng 10, nên cosine bằng 1. Vector $v$ dài gấp đôi $x$ và cả hai cùng hướng. Trong tìm kiếm, nếu mô hình biểu diễn dữ liệu bằng vector (embedding) được thiết kế để so sánh hướng, ta có thể chuẩn hóa từng vector về độ dài 1 rồi dùng tích vô hướng thay cho cosine. Cần xử lý riêng vector toàn số 0 để tránh chia cho 0.

## 2. Đọc đúng mẫu số của xác suất

Trong 100 yêu cầu, hệ thống đánh dấu 20 yêu cầu để nhân viên xem xét. Sau khi kiểm tra, nhân viên xác nhận 12 trong số 20 yêu cầu này thực sự cần hỗ trợ. Trong 80 yêu cầu còn lại, hệ thống đã bỏ sót ba trường hợp cần hỗ trợ. Gọi $H$ là biến cố “cần nhân viên hỗ trợ” và $F$ là biến cố “được hệ thống gắn cờ”.

| | Cần người | Tự phục vụ | Tổng |
| --- | ---: | ---: | ---: |
| Có cờ | 12 | 8 | 20 |
| Không cờ | 3 | 77 | 80 |
| Tổng | 15 | 85 | 100 |

Xác suất có điều kiện $P(A\mid B)$ trả lời câu hỏi “Trong những trường hợp đã biết $B$ xảy ra, khả năng $A$ xảy ra là bao nhiêu?” Trong nhóm được gắn cờ, tỷ lệ cần hỗ trợ là $P(H\mid F)=12/20=60\%$. Nếu chỉ xét các yêu cầu thực sự cần hỗ trợ, tỷ lệ hệ thống phát hiện được là $P(F\mid H)=12/15=80\%$. Hai phép tính có cùng tử số nhưng khác mẫu số. Công thức Bayes dưới đây cho thấy mối liên hệ giữa chúng.

$$
P(H\mid F)=\frac{P(F\mid H)P(H)}{P(F)}
=\frac{0.8\times0.15}{0.20}=0.6.
$$

Nếu tỷ lệ cần người thay đổi giữa các tháng, tỷ lệ cờ đúng cũng có thể thay đổi dù hệ thống giữ nguyên.

### Trung bình che khuất điều gì?

Giả sử có ba tình huống xảy ra với xác suất ngang nhau. Thời gian chờ tương ứng là 1, 1 và 7 phút. Kỳ vọng là trung bình có trọng số theo xác suất, bằng 3 phút. Để tính phương sai, ta lấy độ lệch của từng thời gian chờ so với kỳ vọng, bình phương rồi tính trung bình theo xác suất. Kết quả là $(4+4+16)/3=8$ phút bình phương. Lấy căn bậc hai, ta được độ lệch chuẩn $\sqrt{8}\approx2.83$ phút.

Một dịch vụ luôn chờ đúng 3 phút có cùng kỳ vọng nhưng độ lệch chuẩn bằng 0. Khi chỉ có mẫu quan sát để ước lượng phương sai tổng thể, công thức phương sai mẫu hiệu chỉnh chia cho $n-1$ với $n>1$. Hãy ghi rõ đang mô tả toàn bộ phân phối giả định hay ước lượng từ mẫu.

## 3. Dùng đạo hàm tìm hướng cập nhật

Để tính tay, ta thu nhỏ bài toán về một đại lượng liên tục. Với đầu vào $x=2$, mục tiêu $y=6$, dự đoán $\hat y=wx$ và hàm mất mát $L=\tfrac12(\hat y-y)^2$, ta muốn giảm $L$.

Đạo hàm cho biết độ dốc của hàm tại điểm đang xét. Trong ví dụ này, trọng số $w$ làm thay đổi dự đoán $\hat y$, rồi dự đoán làm thay đổi mất mát $L$. Theo quy tắc dây chuyền, ta nhân hai đạo hàm $\frac{dL}{d\hat y}$ và $\frac{d\hat y}{dw}$ để tìm $\frac{dL}{dw}$.

$$
\frac{dL}{dw}=(wx-y)x,\qquad
w_{\text{mới}}=w-\eta\frac{dL}{dw}.
$$

Tại $w=1$, dự đoán bằng 2, mất mát bằng 8 và đạo hàm bằng $-8$. Với tốc độ học $\eta=0.1$, trọng số mới là $1.8$. Dùng hai điểm gần nhau để kiểm tra độ dốc mà không cần thư viện tính đạo hàm.

```python
from math import isclose

x, y = 2.0, 6.0
def loss(w):
    return 0.5 * (w * x - y) ** 2

w, eta = 1.0, 0.1
grad = (w * x - y) * x
eps = 1e-5
numeric = (loss(w + eps) - loss(w - eps)) / (2 * eps)
assert isclose(grad, numeric, abs_tol=1e-7)

updated = w - eta * grad
print(f"{w:.1f} -> {updated:.1f}")                # 1.0 -> 1.8
print(f"{loss(w):.2f} -> {loss(updated):.2f}")  # 8.00 -> 2.88
```

**Một kiểm tra có thể qua vì tình cờ.** Nếu quên nhân với `x`, công thức sai `w*x - y` vẫn cho 0 ở `w=3`, đúng bằng đạo hàm thật tại điểm tối ưu. Hãy thử hai phía của điểm này. Với `w=1` và `w=4`, công thức sai cho −4 và 2. Sai phân trung tâm cho xấp xỉ −8 và 4. Độ lớn đo được gấp đôi giá trị tính tay ở cả hai phía. Hãy kiểm tra hệ số trong quy tắc dây chuyền. Khi so sánh với 0, đặt [sai số tuyệt đối cho phép](https://docs.python.org/3/library/math.html#math.isclose) để chấp nhận sai lệch rất nhỏ do làm tròn.

Khi mô hình có nhiều trọng số, các đạo hàm riêng theo từng trọng số tạo thành một vector gọi là **gradient**. Nếu hàm mất mát trơn và gradient khác 0, đi một bước đủ nhỏ theo hướng ngược với gradient sẽ làm giảm mất mát. Nếu bước quá lớn, ta có thể đi qua điểm tốt nhất và làm mất mát tăng trở lại.

## Lỗi thường gặp

- Nhân hai vector có cùng số thành phần nhưng sắp xếp đặc trưng theo thứ tự khác nhau. Hãy đối chiếu tên và thứ tự các cột trước khi tính.
- Nhầm độ tương đồng cosine với xác suất đúng. Cosine có thể âm và phụ thuộc vào cách học biểu diễn.
- Chọn `eps` cực nhỏ khi kiểm tra đạo hàm. Phép trừ hai số gần nhau có thể mất độ chính xác do làm tròn.

## Bài tập

1. Trong bảng trên, lấy ngẫu nhiên một yêu cầu không có cờ. Xác suất thực nghiệm nó vẫn cần nhân viên là bao nhiêu?
2. Mỗi lần bắt đầu lại từ $w=1$. Lặp lại bước cập nhật với $\eta=0.5$ và $\eta=0.6$. Vì sao dấu đạo hàm đúng vẫn chưa đủ?
3. Có 32 ví dụ, mỗi ví dụ gồm 8 đặc trưng. Muốn mô hình cho ra 4 điểm số trên mỗi ví dụ, bạn cần ma trận trọng số kích thước bao nhiêu?

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Trong số 80 yêu cầu không được gắn cờ, có 3 yêu cầu cần nhân viên hỗ trợ. Tỷ lệ quan sát được là $3/80=3.75\%$.
2. Từ $w=1$, hai giá trị mới lần lượt là 5 và 5,8. Mất mát tương ứng là 8 và 15,68. Điểm tối ưu ở $w=3$. Bước đầu nhảy sang phía đối diện ở cùng khoảng cách, bước sau đi xa hơn.
3. $X$ có kích thước $32\times8$, nên $W$ phải là $8\times4$ để $XW$ có kích thước $32\times4$. Nếu thêm hệ số chặn, cần bốn số dùng chung cho mọi hàng.

</details>

## Khi nào học tiếp?

Bạn có thể nhìn kích thước để phát hiện phép nhân sai, giải thích mẫu số của một tỷ lệ và so sánh gradient tính tay với sai phân hữu hạn.

## Đọc thêm

Bốn chương trong giáo trình *Dive into Deep Learning* có cả phần toán và ví dụ thực hành.

- [Linear Algebra](https://d2l.ai/chapter_preliminaries/linear-algebra.html)
- [Probability and Statistics](https://d2l.ai/chapter_preliminaries/probability.html)
- [Calculus](https://d2l.ai/chapter_preliminaries/calculus.html)
- [Landscapes and Gradient Descent](https://d2l.ai/chapter_optimization/gd.html)

<a id="bao-gia"></a>

## Báo giá B2B · Vì sao hai mã gần nhau lại không thể thay thế?

Giả sử bộ tìm kiếm biểu diễn câu hỏi bằng (1, 0), tài liệu M8 bằng (2, 1), tài liệu M80 bằng (5, 0). M8 và M80 có cách mô tả gần nhau nhưng là hai linh kiện khác nhau.

**Bạn sẽ xử lý thế nào?** Tính tích vô hướng và cosine rồi viết một test cho câu hỏi “giá M8”. Có nên chuẩn hóa vector rồi bỏ bước tra mã chính xác?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Tích vô hướng lần lượt là 2 và 5. Cosine lần lượt là 2/√5 ≈ 0,894 và 1. Cả hai đều đưa M80 lên đầu. Chuẩn hóa loại ảnh hưởng độ dài, không tạo ra khái niệm tương đương trong danh mục. Khi đã xác nhận mã, giới hạn ứng viên theo khóa danh mục. Nếu người mua chỉ tả công dụng, tìm ứng viên gần nghĩa rồi hỏi xác nhận trước khi tính giá.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 04 →](04-ml.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Nếu gấp đôi mọi tọa độ của một vector khác 0, độ tương đồng cosine với một vector khác 0 cố định thay đổi ra sao?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Giữ nguyên.** Tích vô hướng và tích hai độ dài cùng tăng gấp đôi. Hướng của vector được giữ nguyên.

</details>

**Bài tự làm** · Tính tay một gradient rồi đối chiếu với sai phân ở hai điểm.

[Đối chiếu bài 03 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-03)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 03 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 03`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 03`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

---

Bài 04 dùng các phép tính trên vector để học cách phân loại ticket.

**[Bài tiếp theo · 04 · Huấn luyện và chọn ngưỡng →](04-ml.md)**

[← 02](02-data.md) · [Mục lục](../practice/map.md#chang-1) · [Thuật ngữ](../reference/glossary.md) · **03/40**
