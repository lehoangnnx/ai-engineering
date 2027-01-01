# 05 · Mạng nơ-ron, kích thước tensor và lan truyền ngược

**05/40** · [← 04](04-ml.md) · [Mục lục](../practice/map.md#chang-1) · [06 →](06-transformers.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Mô hình học quy luật hay học tên khách?](#bao-gia)

Giả sử hai công cụ kiểm tra độc lập cho kết quả 0 hoặc 1. Ta muốn chuyển yêu cầu cho người kiểm tra khi hai công cụ bất đồng. Một mô hình tuyến tính xử lý tốt nhiều bài toán nhưng gặp khó ở quy tắc đơn giản này. Thử xây một mạng có tầng ẩn để hiểu vì sao.

## Mục tiêu

- Giải thích vai trò của hàm kích hoạt và biểu diễn trung gian.
- Theo dõi kích thước tensor từ ID token đến điểm phân loại.
- Tính gradient qua hai tầng, kiểm tra bằng sai phân hữu hạn và đọc một vòng huấn luyện.

## 1. Vì sao thêm tầng ẩn?

Phép XOR trả về 1 khi hai đầu vào khác nhau và 0 khi chúng giống nhau. Bảng sau liệt kê cả bốn trường hợp.

| Công cụ A | Công cụ B | Cần xem lại |
| ---: | ---: | ---: |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

Với quy tắc phân loại dương khi $w_1x_1+w_2x_2+b\geq0$, hàng đầu đòi hỏi $b<0$. Hai hàng dương đòi hỏi $w_1\geq-b$ và $w_2\geq-b$. Khi đó hàng cuối có điểm ít nhất $-b>0$, trái với nhãn 0. Không thể tìm được một đường thẳng phân chia đúng cả bốn hàng.

Hãy dùng hàm kích hoạt $\operatorname{ReLU}(z)=\max(0,z)$ để tạo hai đặc trưng mới.

$$
h_1=\operatorname{ReLU}(x_1-x_2),\qquad
h_2=\operatorname{ReLU}(x_2-x_1).
$$

Tổng $h_1+h_2$ bằng 1 khi hai bit khác nhau và bằng 0 khi chúng giống nhau. Ta vừa xây một mạng nhỏ bằng tay. Trong huấn luyện, thuật toán sẽ điều chỉnh các trọng số để tìm cách biểu diễn hữu ích.

Nếu bỏ hàm phi tuyến giữa hai tầng, $(XW_1+b_1)W_2+b_2$ rút gọn thành $X(W_1W_2)+(b_1W_2+b_2)$. Như vậy, dù xếp thêm bao nhiêu tầng, ta vẫn có thể gộp chúng thành một phép nhân ma trận rồi cộng hệ số chặn. Phép biến đổi này gọi là phép biến đổi affine. Ta vẫn chưa giải được bài toán XOR.

## 2. Mỗi trục của tensor biểu diễn điều gì?

Tensor là một mảng có thể có nhiều trục. `[2, 4, 3]` cho biết hai phần tử ở trục đầu, mỗi phần tử có bốn hàng, mỗi hàng có ba số. Điều quan trọng là mỗi trục mang ý nghĩa gì.

Giả sử ta phân loại hai tin nhắn cùng lúc. Mỗi tin được tách thành các đơn vị văn bản gọi là token. Sau khi chèn thêm token đệm vào tin ngắn hơn, mỗi tin có bốn vị trí. Mỗi token được gán một mã số nguyên (ID) từ 0 đến 999.

| Bước | Kích thước | Diễn giải |
| --- | --- | --- |
| ID | `[2, 4]` | Hai tin, bốn vị trí mỗi tin |
| Bảng embedding | `[1000, 3]` | Mỗi ID tra ra một vector ba chiều |
| Sau tra cứu | `[2, 4, 3]` | Mỗi vị trí có một vector |
| Trung bình có mặt nạ | `[2, 3]` | Cộng các vector ở vị trí có nội dung rồi chia cho số token thực, bỏ qua phần đệm |
| Tầng ẩn | `[2, 5]` | Nhân trọng số `[3, 5]`, cộng bias `[5]` rồi kích hoạt |
| Điểm đầu ra | `[2, 1]` | Nhân trọng số `[5, 1]` rồi cộng một bias |

Trong ví dụ này, bảng **embedding** chứa các vector mà mô hình học được, mỗi hàng ứng với một ID. Hai ID 18 và 19 nằm cạnh nhau chưa chắc đại diện cho hai token gần nghĩa. Khi một ID xuất hiện nhiều lần, các phần đóng góp vào gradient của hàng tương ứng được cộng dồn. Nếu chỉ lấy trung bình các vector, “A gọi B” và “B gọi A” có thể cho cùng kết quả. Muốn phân biệt ai là người gọi, mô hình cần biết thứ tự các token.

## 3. Tính tay một lượt lan truyền ngược

Để dễ tính bằng tay, ta xét mạng chỉ có một đầu vào, một nơ-ron ẩn và một đầu ra liên tục. Ta dùng hàm mất mát bình phương, đặt $x=2$, $y=1$, $w_1=0.5$, $w_2=2$ và bỏ các hệ số chặn (bias).

$$
a=w_1x,\quad h=\operatorname{ReLU}(a),\quad
\hat y=w_2h,\quad L=\tfrac12(\hat y-y)^2.
$$

Lượt đi xuôi cho $a=1$, $h=1$, $\hat y=2$, $L=0.5$. Lượt đi ngược bắt đầu từ sai số $\hat y-y=1$. Vì $a>0$, đạo hàm ReLU tại đó bằng 1.

$$
\frac{\partial L}{\partial w_2}=(\hat y-y)h=1,\qquad
\frac{\partial L}{\partial w_1}=(\hat y-y)w_2\operatorname{ReLU}'(a)x=4.
$$

Vì sao đạo hàm theo $w_1$ lại chứa $w_2$? Khi $w_1$ thay đổi, ảnh hưởng của nó phải đi qua hàm kích hoạt rồi qua tầng đầu ra mới làm thay đổi mất mát. **Lan truyền ngược** (backpropagation) áp dụng quy tắc dây chuyền theo chiều ngược lại và dùng lại các giá trị đã tính ở lượt đi xuôi.

```python
from math import isclose

x, y = 2.0, 1.0
def loss(w1, w2):
    prediction = w2 * max(0.0, w1 * x)
    return 0.5 * (prediction - y) ** 2

w1, w2 = 0.5, 2.0
a = w1 * x
h = max(0.0, a)
error = w2 * h - y
g2 = error * h
g1 = error * w2 * (1.0 if a > 0 else 0.0) * x

eps = 1e-5
n1 = (loss(w1 + eps, w2) - loss(w1 - eps, w2)) / (2 * eps)
n2 = (loss(w1, w2 + eps) - loss(w1, w2 - eps)) / (2 * eps)
assert isclose(g1, n1, abs_tol=1e-7)
assert isclose(g2, n2, abs_tol=1e-7)

rate = 0.05
next_w1, next_w2 = w1 - rate * g1, w2 - rate * g2
print(g1, g2)                             # 4.0 1.0
print(round(loss(next_w1, next_w2), 5))   # 0.01445
```

Cả hai gradient phải được tính ở cùng bộ tham số cũ. Nếu đổi $w_2$ trước khi tính $g_1$, ta sẽ kiểm tra hai điểm khác nhau. Với ReLU tại đúng 0, đạo hàm không tồn tại theo nghĩa thông thường. Tránh điểm gãy khi kiểm tra bằng sai phân.

Thử đặt `w1 = 0` và giữ `w2 = 2`. Lệnh `assert` so sánh `g1` với `n1` sẽ thất bại. In hai giá trị ngay trước lệnh đó để tìm nguyên nhân. Nếu giảm `w1` một chút, ReLU vẫn cho 0 và mất mát giữ nguyên. Nếu tăng một chút, dự đoán thành $4w_1$, nên độ dốc bên phải tiến tới −4. Sai phân trung tâm lúc này xấp xỉ −2, còn điều kiện `a > 0` trong mã chọn 0. Sự bất đồng ở [điểm không khả vi](https://docs.pytorch.org/docs/main/generated/torch.autograd.gradcheck.gradcheck.html) chưa đủ để kết luận code sai. Thử lại ở hai điểm cách 0 xa hơn `eps`.

## 4. Từ ví dụ đơn đến vòng huấn luyện

Một **lô nhỏ** (mini-batch) là nhóm mẫu dùng để ước lượng gradient. Một **epoch** thường là một lượt qua toàn bộ tập huấn luyện. Với 100 mẫu, mỗi lô tối đa 32 mẫu, ta có ba lô đủ 32 mẫu và một lô cuối chỉ có 4 mẫu. Nếu giữ cả lô cuối và cập nhật sau mỗi lô, ta có bốn lần cập nhật trong mỗi epoch.

1. Khởi tạo trọng số ngẫu nhiên để các nơ-ron bắt đầu với những giá trị khác nhau. Lưu cấu hình và giá trị khởi tạo bộ sinh số ngẫu nhiên (seed) để có thể chạy lại.
2. Xóa gradient cũ nếu thư viện mặc định cộng dồn gradient. Tính đầu ra ở lượt đi xuôi, tính mất mát trung bình rồi lan truyền ngược.
3. Dùng thuật toán tối ưu như SGD để cập nhật tham số dựa trên gradient. Trước khi huấn luyện lâu, hãy thử xem mạng có học thuộc được một lô rất nhỏ hay không. Nếu không, hãy kiểm tra lại cách tính và dữ liệu.
4. Đánh giá trên tập phát triển, giữ nguyên trọng số. Nếu mô hình dùng dropout, hãy chuyển sang chế độ đánh giá để tắt cơ chế ngẫu nhiên bỏ qua một phần đầu ra của các nơ-ron. Lưu phiên bản tốt nhất theo tiêu chí đã chọn.

## Lỗi thường gặp

- Trộn `[B, 1]` với `[B]` trong phép trừ có broadcasting có thể tạo ma trận `[B, B]`. Kiểm tra cả kích thước lẫn ý nghĩa từng trục.
- Chia tổng embedding cho độ dài đã đệm làm vector của câu ngắn bị co lại. Nếu không có token thật, xử lý bằng quy tắc đầu vào rỗng.
- Nếu mất mát không giảm, có thể nhiều nơ-ron dùng ReLU đang có gradient bằng 0. Hãy kiểm tra đầu ra của tầng ẩn và độ lớn gradient trước khi tăng số vòng huấn luyện.

## Bài tập

1. Mạng phân loại tin nhắn trong bảng có bao nhiêu tham số học được, kể cả embedding và bias?
2. Với $x=2$ và $w_1=-0.5$, gradient của cả hai trọng số trong ví dụ sẽ ra sao?
3. Làm [bài thực hành mạng XOR](../labs/tiny-neural-net/README.md). Mạng ở lab dùng tanh và mất mát trung bình trên bốn hàng. Với $h=\tanh(u)$, đạo hàm theo $u$ là $1-h^2$. Trong bản sao, bỏ hệ số này ở nhánh `dh`. Dự đoán những tham số bị ảnh hưởng, chạy riêng `test_gradients` rồi xem toàn bộ sai số bằng `python3 demo.py`. Khôi phục công thức trước khi so hai seed.

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Embedding có 3.000 số, tầng ẩn có $3\times5+5=20$, tầng cuối có $5+1=6$. Tổng 3.026. Kích thước batch không làm thay đổi số tham số.
2. Giá trị trước ReLU bằng $-1$, nên đầu ra ẩn bằng 0 và đạo hàm cục bộ bằng 0. Cả hai gradient đều bằng 0 cho mẫu này, dù mất mát vẫn dương.
3. Khi đạo hàm bị sửa sai, sai phân hữu hạn của hàm mất mát vẫn tính theo forward ban đầu. So sánh từng tham số sẽ chỉ ra vị trí lệch. Sau khi sửa, kiểm tra lại cả gradient và bốn dự đoán.

</details>

## Khi nào học tiếp?

Bạn có thể tự lập bảng kích thước, tính gradient qua hai tầng và mô tả khác biệt giữa tính đạo hàm, cập nhật trọng số và đánh giá.

## Đọc thêm

- [Dive into Deep Learning · Multilayer Perceptrons](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html)
- [Dive into Deep Learning · Backpropagation](https://d2l.ai/chapter_multilayer-perceptrons/backprop.html)
- [PyTorch · Embedding](https://docs.pytorch.org/docs/stable/generated/torch.nn.Embedding.html)
- [PyTorch · Optimizing Model Parameters](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html)

<a id="bao-gia"></a>

## Báo giá B2B · Mô hình học quy luật hay học tên khách?

Bộ phân loại nhận ba đặc trưng gồm độ dài thư, số lần sửa và mã khách đã mã hóa. Độ chính xác khi chia ngẫu nhiên là 98%, khi giữ riêng khách mới chỉ còn 74%. Một đồng nghiệp muốn thêm tầng ẩn.

**Bạn sẽ xử lý thế nào?** Thiết kế phép thử tách lỗi học thuộc khỏi lỗi tối ưu. Với một logit đầu ra, nhãn 1 và xác suất 0,2, gradient của binary cross-entropy theo logit là bao nhiêu?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Gradient là p − y = −0,8. Một bước nhỏ đi ngược gradient làm tăng logit nếu trực tiếp tối ưu logit ấy. Điều này chưa nói gì về khách mới. Thử cùng cách chia theo khách, cùng seed, bỏ mã khách và nhóm thư trùng mẫu. So sánh trên cả khách cũ lẫn mới với logistic regression. Nếu chênh lệch thu hẹp, điều tra đặc trưng trước khi tăng số tham số.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 06 →](06-transformers.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một trọng số có gradient là −0,4. Nếu dùng gradient descent với bước học 0,1 và không có thành phần khác, trọng số thay đổi thế nào?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Tăng 0,04.** Ta trừ đi tích của 0,1 và −0,4. Dấu của gradient quyết định chiều cập nhật.

</details>

**Bài tự làm** · Tự kiểm một phần tử gradient của mạng XOR.

[Đối chiếu bài 05 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-05)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 05 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 05`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 05`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

---

Bài 06 chuyển từ các lớp của mạng nhỏ sang cách Transformer kết hợp thông tin giữa các token.

**[Bài tiếp theo · 06 · Transformer →](06-transformers.md)**

[← 04](04-ml.md) · [Mục lục](../practice/map.md#chang-1) · [Thuật ngữ](../reference/glossary.md) · **05/40**
