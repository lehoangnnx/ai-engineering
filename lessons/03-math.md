# 03 · Toán để đọc một bước học của mô hình

[← Mục lục](../README.md)

Giả sử mỗi tin nhắn đã được chuyển thành hai con số. Làm sao kết hợp chúng thành một dự đoán? Làm sao biết dự đoán đáng tin đến đâu? Nếu đoán sai, nên thay đổi các hệ số theo hướng nào? Ba câu hỏi này lần lượt cần đại số tuyến tính, xác suất và đạo hàm.

## Mục tiêu

- Tính tích vô hướng, kiểm tra kích thước ma trận và giải thích cosine similarity.
- Đọc xác suất có điều kiện, kỳ vọng và độ phân tán trên một mẫu nhỏ.
- Tính một bước gradient descent và dùng sai phân hữu hạn kiểm tra đạo hàm.

## 1. Từ đặc trưng đến điểm số

Một số đơn lẻ là **vô hướng**. Một dãy số có thứ tự là **vector**. Ví dụ $x=(2,1)$ có thể biểu diễn hai lần nhắc đến thanh toán và một tín hiệu tài khoản bị khóa. Vị trí của từng đặc trưng phải cố định từ lúc huấn luyện đến lúc dự đoán.

Với trọng số $w=(0.5,2)$ và hệ số chặn $b=-1$, mô hình tuyến tính cho điểm

$$
z=x\cdot w+b=2(0.5)+1(2)-1=2.
$$

Tích vô hướng nhân các thành phần cùng vị trí rồi cộng lại. Khi đặc trưng thứ hai tăng một đơn vị và các giá trị khác giữ nguyên, điểm tăng 2. Hệ số chặn cho biết điểm khi tất cả đặc trưng bằng 0. Điểm $z$ có thể lớn hơn 1 nên chưa thể diễn giải trực tiếp thành xác suất.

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

Với $v=(4,2)$, tích vô hướng là 10, tích hai độ dài cũng là 10, nên cosine bằng 1. Vector dài hơn gấp đôi nhưng cùng hướng. Trong tìm kiếm, nếu mô hình embedding được thiết kế để so sánh hướng, chuẩn hóa vector về độ dài 1 giúp dùng tích vô hướng thay cho cosine. Vector toàn số 0 cần xử lý riêng để tránh chia cho 0.

## 2. Đọc đúng mẫu số của xác suất

Một hệ thống gắn cờ 20 trong 100 yêu cầu. Nhân viên xác nhận 12 trong 20 cờ đúng. Trong 80 yêu cầu còn lại, có ba trường hợp cũng cần người xử lý. Gọi $H$ là sự kiện cần người và $F$ là sự kiện có cờ.

| | Cần người | Tự phục vụ | Tổng |
| --- | ---: | ---: | ---: |
| Có cờ | 12 | 8 | 20 |
| Không cờ | 3 | 77 | 80 |
| Tổng | 15 | 85 | 100 |

Xác suất có điều kiện $P(A\mid B)$ giới hạn quan sát trong nhóm $B$. Từ dữ liệu trên, ta ước lượng $P(H\mid F)=12/20=60\%$ nhưng $P(F\mid H)=12/15=80\%$. Cùng tử số, hai mẫu số phản ánh hai câu hỏi khác nhau. Có thể đi từ tỷ lệ này đến tỷ lệ kia bằng công thức Bayes.

$$
P(H\mid F)=\frac{P(F\mid H)P(H)}{P(F)}
=\frac{0.8\times0.15}{0.20}=0.6.
$$

Nếu tỷ lệ cần người thay đổi giữa các tháng, tỷ lệ cờ đúng cũng có thể thay đổi dù hệ thống giữ nguyên.

### Trung bình che khuất điều gì?

Giả sử thời gian chờ có ba khả năng đồng xác suất là 1, 1 và 7 phút. Kỳ vọng là trung bình có trọng số theo xác suất, bằng 3 phút. Phương sai của phân phối này là trung bình bình phương khoảng cách đến kỳ vọng, bằng $(4+4+16)/3=8$ phút bình phương. Độ lệch chuẩn bằng $\sqrt{8}\approx2.83$ phút.

Một dịch vụ luôn chờ đúng 3 phút có cùng kỳ vọng nhưng độ lệch chuẩn bằng 0. Khi chỉ có mẫu quan sát để ước lượng phương sai tổng thể, công thức phương sai mẫu hiệu chỉnh chia cho $n-1$ với $n>1$. Hãy ghi rõ đang mô tả toàn bộ phân phối giả định hay ước lượng từ mẫu.

## 3. Dùng đạo hàm tìm hướng cập nhật

Để tính tay, ta thu nhỏ bài toán về một đại lượng liên tục. Với đầu vào $x=2$, mục tiêu $y=6$, dự đoán $\hat y=wx$ và hàm mất mát $L=\tfrac12(\hat y-y)^2$, ta muốn giảm $L$.

Đạo hàm là độ dốc cục bộ. Theo quy tắc dây chuyền, độ nhạy của mất mát với $w$ bằng độ nhạy với dự đoán nhân độ nhạy của dự đoán với $w$.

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

Với nhiều trọng số, gom các đạo hàm riêng thành vector **gradient**. Hướng ngược gradient giúp giảm hàm trơn ở lân cận khi bước đủ nhỏ và gradient khác 0. Tốc độ học quá lớn có thể vượt qua vùng tốt rồi làm mất mát tăng.

## Lỗi thường gặp

- So hai vector có cùng độ dài nhưng thứ tự đặc trưng khác nhau. Kiểm tra tên cột trước khi nhân.
- Nhầm độ tương đồng cosine với xác suất đúng. Cosine có thể âm và phụ thuộc vào cách học biểu diễn.
- Chọn `eps` cực nhỏ khi kiểm tra đạo hàm. Phép trừ hai số gần nhau có thể mất độ chính xác do làm tròn.

## Bài tập

1. Trong bảng trên, lấy ngẫu nhiên một yêu cầu không có cờ. Xác suất thực nghiệm nó vẫn cần nhân viên là bao nhiêu?
2. Lặp lại bước cập nhật với $\eta=0.5$ và $\eta=0.6$. Vì sao dấu đạo hàm đúng vẫn chưa đủ?
3. Nếu có 32 ví dụ, mỗi ví dụ 8 đặc trưng và cần 4 điểm mỗi ví dụ, ma trận trọng số có kích thước nào?

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Chỉ xét 80 yêu cầu không cờ. Có 3 yêu cầu cần người, được $3/80=3.75\%$.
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

<!-- nav -->

---

[← Bài 02](02-data.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 04 →](04-ml.md)

**Kiểm tra sau bài** · Tính tay một gradient rồi đối chiếu với sai phân ở hai điểm. [Tự ôn 03](../practice/README.md) với lệnh `python3 practice/study.py --topic 03 --quiz` từ gốc repo.
