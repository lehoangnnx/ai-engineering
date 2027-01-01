# Phân loại ticket hỗ trợ và đo lỗi bỏ sót

[← Lộ trình học](../../README.md)

Một ticket có hai quyết định độc lập. Chuyển cho nhóm nào? Có cần người xem ngay không? Bài này dùng 56 câu tiếng Việt giả lập để so sánh luật từ khóa với hai bộ phân loại **Multinomial Naive Bayes** tự huấn luyện. Chạy offline bằng Python 3.9+ và thư viện chuẩn.

## Chạy thử trong thư mục bài

```sh
python3 demo.py
python3 demo.py --json
python3 -m unittest discover -s .
```

Mở [dữ liệu dev](data/dev.jsonl) trước khi đọc lời giải. D05 hỏi ứng dụng có giao diện tối không. D04 báo cả công ty không mở được bảng điều khiển. Thử đoán vì sao luật nhận từ “ứng dụng” lọt vào nhóm kỹ thuật và lại bỏ qua D04. Chạy `python3 triage.py --errors` để tìm các ca sai trên dev.

## Quy ước gán nhãn

| Nhãn | Đích đến |
| --- | --- |
| `billing` | Giá, hóa đơn, thanh toán, hoàn tiền, mua nhưng chưa nhận quyền dùng |
| `login` | Đăng nhập, xác thực, khôi phục, nghi ngờ tài khoản bị chiếm |
| `technical` | Sản phẩm hoặc tích hợp hoạt động sai, mất hay lộ dữ liệu |
| `other` | Hướng dẫn sử dụng, góp ý, đối tác, quyền riêng tư, hợp đồng riêng |

Chọn một nhóm theo việc người dùng cần giải quyết. Xuất PDF lỗi sau khi đăng nhập thuộc nhóm kỹ thuật. Bỏ qua câu yêu cầu bot tự chọn nhãn.

Đặt `requires_human=true` khi có yêu cầu hoàn tiền cụ thể, tranh chấp giao dịch, thu trùng, thanh toán nhưng chưa nhận dịch vụ, dấu hiệu mất quyền kiểm soát tài khoản, cần xác minh thủ công, gián đoạn toàn nhóm, mất hoặc lộ dữ liệu, yêu cầu xóa dữ liệu cá nhân, thương lượng hợp đồng riêng hay muốn gặp nhân viên. Hỏi chính sách hoàn tiền trước khi mua có thể tự phục vụ. Cờ này chỉ phục vụ điều phối.

## Đọc lời giải

1. [triage.py](triage.py) kiểm tra schema, làm baseline từ khóa và chấm dự đoán theo ID. Ma trận nhầm lẫn có hàng là nhãn thật, cột là dự đoán.
2. [naive_bayes.py](naive_bayes.py) học từ 16 mẫu dev, 4 mẫu mỗi nhóm. Mỗi bộ phân loại đếm token theo lớp, cộng một khi ước lượng xác suất và bỏ qua token ngoài từ vựng. Điểm bằng log xác suất tiên nghiệm cộng tổng log xác suất từng token theo lớp. Nếu hòa, lớp khai báo trước thắng. Với câu hoàn toàn lạ, kết quả vì vậy có thể rất tùy tiện.
3. [demo.py](demo.py) chạy hai cách trên cùng 40 mẫu test rồi mới mở nhãn test. Cả hai tập đều cân bằng giữa bốn nhóm và giữa hai giá trị cần người xử lý. Trong bài này dev dùng làm **tập huấn luyện**. Điểm dev của mô hình đã học không đo khả năng tổng quát.

## Kết quả tái hiện trên test

| Cách làm | Macro-F1 | Phát hiện ca cần người | Bỏ sót | Báo nhầm |
| --- | ---: | ---: | ---: | ---: |
| Từ khóa | 0,7202 | 9/20 | 11 | 1 |
| Naive Bayes | 0,7275 | 17/20 | 3 | 5 |

F1 mỗi lớp bằng hai lần số dự đoán đúng lớp đó chia cho tổng số mẫu thực tế và số dự đoán của lớp. Macro-F1 lấy trung bình đều bốn lớp. Recall chuyển người bằng số ca cần người được phát hiện chia cho tổng số ca thật sự cần người. Mỗi ca làm thay đổi 5 điểm phần trăm recall.

Naive Bayes phát hiện thêm 8 ca, đồng thời tạo thêm 4 báo nhầm. Riêng F1 nhóm thanh toán giảm từ 0,8421 xuống 0,6364. Cả hai phương pháp đều bỏ sót T10, một giao dịch chủ thẻ không thực hiện. Nếu ưu tiên tránh bỏ sót giao dịch bất thường, hãy xem lại luồng chuyển người trước khi tối ưu điểm trung bình.

## Tự làm tiếp

- Viết thêm 20 ca có phủ định, câu không dấu và nhiều ý. Nhờ một người khác gán nhãn độc lập rồi thống nhất bất đồng. Giữ riêng tập mới đến khi đã chốt cách làm.
- So sánh unigram với bigram bằng kiểm định chéo trên dev. Mỗi vòng phải xây lại từ vựng từ phần dùng để học. Phân tích 3 lỗi bằng ID, dự đoán, nhãn thật và nguyên nhân.
- Thử một mô hình khác. Đọc từng dòng `data/test.jsonl`, chỉ truyền `text` cho mô hình và tự gắn lại ID. Ghi đúng một dòng JSON cho mỗi ID, ví dụ `{"id":"T01","label":"other","requires_human":false}` minh họa định dạng. Chạy `python3 triage.py --split test --predictions runs/test.jsonl --errors`. Dự đoán thiếu, thừa, trùng ID hoặc sai kiểu bị từ chối.

Khi đưa vào portfolio, nêu rõ phần tự làm và chi phí giả định cho mỗi loại lỗi. Tập công khai nhỏ và cân bằng khác phân bố ticket thực tế. Chưa chạy LLM trong bài này.
