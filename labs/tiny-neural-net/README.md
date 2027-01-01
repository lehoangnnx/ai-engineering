[← Mục lục](../../README.md) · [Đọc lại bài 05](../../lessons/05-deep-learning.md)

# Thực hành · Tự huấn luyện mạng XOR

Hai bộ kiểm tra trả về 0 hoặc 1. Gọi người xem lại khi chúng **bất đồng**. Hãy học bảng chân trị này từ bốn ví dụ bằng mạng có hai đầu vào, hai nơ-ron ẩn và một đầu ra.

## Mục tiêu

- Theo dõi đủ chín tham số từ lúc khởi tạo đến lúc dự đoán.
- Đối chiếu backpropagation với sai phân hữu hạn.
- Phân biệt lỗi đạo hàm và hiện tượng huấn luyện chưa đạt mục tiêu.

## Chạy thử

Từ thư mục chứa [demo.py](demo.py), dùng Python 3.9+ và thư viện chuẩn. Không cần tải dữ liệu, cài gói hoặc kết nối mạng.

```bash
python3 demo.py
python3 -m unittest -v
python3 demo.py --seed 7
```

Nếu máy dùng lệnh `python` cho Python 3, thay `python3` trong các lệnh trên. Sáu kiểm thử ở [test_xor.py](test_xor.py) kiểm tra đầu ra khi trọng số bằng 0, gradient, khả năng học XOR, tính lặp lại, điểm đầu ra cực lớn và tham số cấu hình không hợp lệ.

Kết quả dưới đây được ghi từ hai lần chạy với 2.000 epoch, tốc độ học 0,5 và ngưỡng dự đoán 0,5. Các chữ số cuối có thể khác tùy nền tảng.

| Seed | Loss đầu | Loss cuối | Số hàng đúng trên train |
| --- | ---: | ---: | ---: |
| 42 | 0,769837 | 0,003426 | 4/4 |
| 7 | 0,764690 | 0,348063 | 2/4 |

Bốn hàng đã bao phủ toàn bộ miền đầu vào XOR. Kết quả 4/4 xác nhận mạng học được bảng chân trị. Chưa có phép đo khái quát hóa sang dữ liệu khác.

## Đọc code theo một mẫu

Trong `forward`, hai nơ-ron ẩn dùng tanh. Đầu ra là sigmoid của logit $s$.

$$
h=\tanh(ax_1+bx_2+c),\quad j=\tanh(dx_1+ex_2+f),
\quad s=vh+wj+z,\quad p=\sigma(s).
$$

Hai nhóm ba tham số tạo tầng ẩn, ba tham số cuối tạo điểm đầu ra. Với $x=(0,1)$, biểu thức của $h$ rút gọn thành $\tanh(b+c)$. Thử dự đoán gradient của $a$ do riêng hàng này đóng góp trước khi chạy.

Trong `backward`, mỗi hàng đóng góp $\delta=(p-y)/4$ vào đạo hàm theo $s$ vì mất mát được lấy trung bình trên bốn hàng. Gradient theo $a$ từ riêng hàng đó là $\delta v(1-h^2)x_1$. Vì $x_1=0$, kết quả bằng 0. Các hàng có $x_1=1$ vẫn có thể thay đổi $a$.

`gradient_errors` tăng rồi giảm riêng từng tham số một lượng $\epsilon=10^{-5}$, giữ nguyên tám tham số còn lại. Nó so sánh độ dốc đo từ hai giá trị loss với gradient do `backward` trả về. Nếu sai số tuyệt đối của bất kỳ tham số nào đạt $10^{-7}$, CLI dừng trước khi học.

## Thí nghiệm phá rồi sửa

1. Trong bản sao thực hành, sửa `dh = delta * v * (1 - h * h)` thành `dh = delta * v` để cố ý bỏ đạo hàm tanh.
2. Chạy `python3 -m unittest -v test_xor.TinyNetworkTests.test_gradients` rồi `python3 demo.py`. Ghi lại tên tham số có lỗi. Tại cùng bộ trọng số ban đầu, các đạo hàm thuộc nhánh `a, b, c` sẽ bị ảnh hưởng.
3. Khôi phục hệ số `(1 - h * h)`, chạy lại toàn bộ kiểm thử. So kết quả seed 42 với seed 7. Cả hai qua kiểm tra đạo hàm nhưng kết quả tối ưu khác nhau.
4. Giữ seed 42, chạy `python3 demo.py --epochs 0`, `python3 demo.py --epochs 50` và `python3 demo.py --epochs 500`. Lập bảng loss và xác suất từng hàng. Xác định thời điểm đầu tiên trong ba mốc mà dự đoán đúng cả bốn hàng.

## Sản phẩm tự làm

Thử năm seed định trước với cùng tốc độ học và số epoch. Báo cáo cả lần kém nhất, ghi rõ cấu hình và đánh dấu hàng có xác suất gần 0,5 nhất. Giải thích vì sao gradient đúng tại điểm được kiểm tra vẫn chưa bảo đảm thu được nghiệm tốt sau 2.000 bước.
