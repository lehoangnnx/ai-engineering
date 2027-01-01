# 05 · Mạng nơ-ron, kích thước tensor và lan truyền ngược

[← Mục lục](../README.md)

Giả sử hai công cụ kiểm tra độc lập cho kết quả 0 hoặc 1. Ta muốn chuyển yêu cầu cho người kiểm tra khi hai công cụ bất đồng. Một mô hình tuyến tính xử lý tốt nhiều bài toán nhưng gặp khó ở quy tắc đơn giản này. Thử xây một mạng có tầng ẩn để hiểu vì sao.

## Mục tiêu

- Giải thích vai trò của hàm kích hoạt và biểu diễn trung gian.
- Theo dõi kích thước tensor từ ID token đến điểm phân loại.
- Tính gradient qua hai tầng, kiểm tra bằng sai phân hữu hạn và đọc một vòng huấn luyện.

## 1. Vì sao thêm tầng ẩn?

Bảng chân trị của phép XOR, tức là hai giá trị khác nhau, có bốn hàng.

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

Nếu bỏ hàm phi tuyến giữa hai tầng, $(XW_1+b_1)W_2+b_2$ rút gọn thành $X(W_1W_2)+(b_1W_2+b_2)$. Xếp thêm các phép biến đổi dạng này vẫn chỉ cho một phép biến đổi affine.

## 2. Đọc kích thước như đọc hợp đồng dữ liệu

Tensor là một mảng có thể có nhiều trục. `[2, 4, 3]` cho biết hai phần tử ở trục đầu, mỗi phần tử có bốn hàng, mỗi hàng có ba số. Điều quan trọng là mỗi trục mang ý nghĩa gì.

Giả sử ta phân loại hai tin nhắn cùng lúc. Mỗi tin đã tách thành bốn token, kể cả phần đệm để có độ dài bằng nhau. Mỗi token có ID nguyên từ 0 đến 999.

| Bước | Kích thước | Diễn giải |
| --- | --- | --- |
| ID | `[2, 4]` | Hai tin, bốn vị trí mỗi tin |
| Bảng embedding | `[1000, 3]` | Mỗi ID tra ra một vector ba chiều |
| Sau tra cứu | `[2, 4, 3]` | Mỗi vị trí có một vector |
| Trung bình có mặt nạ | `[2, 3]` | Chỉ cộng và chia theo số token thật |
| Tầng ẩn | `[2, 5]` | Nhân trọng số `[3, 5]`, cộng bias `[5]` rồi kích hoạt |
| Điểm đầu ra | `[2, 1]` | Nhân trọng số `[5, 1]` rồi cộng một bias |

**Embedding** là bảng tham số học được. ID 18 và 19 ở cạnh nhau không có nghĩa hai token gần nghĩa. Trong bước tra cứu thông thường, gradient từ các lần xuất hiện cùng ID cộng dồn vào cùng hàng của bảng. Khi chỉ lấy trung bình, “A gọi B” và “B gọi A” có thể cho cùng vector. Muốn giữ thứ tự, mô hình cần cơ chế xử lý theo vị trí.

## 3. Tính tay một lượt lan truyền ngược

Thu nhỏ mạng về một đầu vào, một nơ-ron ẩn và một đầu ra liên tục. Để tính dễ, dùng mất mát bình phương. Đặt $x=2$, $y=1$, $w_1=0.5$, $w_2=2$ và bỏ bias.

$$
a=w_1x,\quad h=\operatorname{ReLU}(a),\quad
\hat y=w_2h,\quad L=\tfrac12(\hat y-y)^2.
$$

Lượt đi xuôi cho $a=1$, $h=1$, $\hat y=2$, $L=0.5$. Lượt đi ngược bắt đầu từ sai số $\hat y-y=1$. Vì $a>0$, đạo hàm ReLU tại đó bằng 1.

$$
\frac{\partial L}{\partial w_2}=(\hat y-y)h=1,\qquad
\frac{\partial L}{\partial w_1}=(\hat y-y)w_2\operatorname{ReLU}'(a)x=4.
$$

Tầng gần đầu vào nhận ảnh hưởng đi qua cả trọng số tầng sau và hàm kích hoạt. **Backpropagation** áp dụng quy tắc dây chuyền, dùng lại các giá trị đã tính ở lượt đi xuôi.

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

## 4. Từ ví dụ đơn đến vòng huấn luyện

Một **mini-batch** là nhóm mẫu dùng cho một lần ước lượng gradient. Một **epoch** thường là một lượt qua toàn bộ tập học. Ví dụ 100 mẫu, batch size 32 và giữ batch cuối sẽ có bốn lần cập nhật mỗi epoch.

1. Khởi tạo trọng số ngẫu nhiên để các nơ-ron không bắt đầu hoàn toàn giống nhau. Lưu seed và cấu hình.
2. Xóa gradient cũ nếu thư viện cộng dồn mặc định. Chạy forward, tính mất mát trung bình và backpropagation.
3. Optimizer như SGD dùng gradient để cập nhật tham số. Thử học thuộc một batch rất nhỏ để kiểm tra code trước khi chạy lâu.
4. Đo trên dev mà không cập nhật trọng số. Với thư viện có dropout, chuyển sang chế độ đánh giá để tắt bỏ ngẫu nhiên nơ-ron. Lưu phiên bản có chỉ số dev tốt theo tiêu chí đã chọn.

## Lỗi thường gặp

- Trộn `[B, 1]` với `[B]` trong phép trừ có broadcasting có thể tạo ma trận `[B, B]`. Kiểm tra cả kích thước lẫn ý nghĩa từng trục.
- Chia tổng embedding cho độ dài đã đệm làm vector của câu ngắn bị co lại. Nếu không có token thật, xử lý bằng quy tắc đầu vào rỗng.
- Loss đứng yên có thể do gradient bằng 0 ở nhiều ReLU. Kiểm tra đầu ra tầng ẩn và độ lớn gradient trước khi tăng số epoch.

## Bài tập

1. Mạng phân loại tin nhắn trong bảng có bao nhiêu tham số học được, kể cả embedding và bias?
2. Với $x=2$ và $w_1=-0.5$, gradient của cả hai trọng số trong ví dụ sẽ ra sao?
3. Làm [bài thực hành mạng XOR](../labs/tiny-neural-net/README.md). Đổi một công thức đạo hàm rồi kiểm tra xem phép thử nào phát hiện lỗi đầu tiên.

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

<!-- nav -->

---

[← Bài 04](04-ml.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 06 →](06-transformers.md)

**Kiểm tra sau bài** · Tự kiểm một phần tử gradient của mạng XOR. [Tự ôn 05](../practice/README.md) với lệnh `python3 practice/study.py --topic 05 --quiz` từ gốc repo.
