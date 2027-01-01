# Tra cứu chính sách tiếng Việt có nguồn và biết từ chối

[← Lộ trình học](../../README.md)

Hai khách hàng cùng hỏi thời hạn tải bảng kê. Chính sách của Sen là 30 ngày, của Mây chỉ 7 ngày. Nếu xếp hạng chung trước rồi mới lọc, điều gì có thể lọt vào ngữ cảnh? Bài này triển khai phần truy xuất và trả lời bằng **trích nguyên văn** của một hệ thống RAG. Mọi chính sách đều giả lập. Không có LLM, embedding hay kết nối mạng.

## Chạy bằng Python 3.9+ trong thư mục bài

```sh
python3 demo.py --split dev
python3 demo.py
python3 demo.py --jsonl
python3 -m unittest discover -s .
```

Mở [12 chính sách](data/policies.jsonl) và [8 câu dev](data/dev.jsonl). Đoán nguồn đúng cho D02 và D07. D04 hỏi về cấu hình SSO của khách hàng Mây. Người hỏi được phép xem những đoạn nào? Hãy viết phép lọc trước khi đọc lời giải.

## Luồng xử lý

1. [policy.py](policy.py) nhận tổ chức và ngày hiệu lực từ ứng dụng. Chỉ chọn đoạn công khai hoặc đúng tổ chức, tính cả hai đầu mốc thời gian. Mọi thống kê xếp hạng đều tính trên tập đã lọc. So sánh P01 và P02 tại ngày 30/06 và 01/07.
2. Mỗi đoạn là một đơn vị tìm kiếm gồm tiêu đề và nội dung. Chuẩn hóa Unicode NFC, chuyển chữ thường bằng casefold, tách theo chuỗi ký tự từ và loại một danh sách từ phổ biến. Đây là cách tách đơn giản theo âm tiết, dễ bỏ sót từ đồng nghĩa.
3. BM25 ưu tiên các từ ít gặp trong tập đoạn đủ quyền, với tần suất từ tăng dần đến bão hòa và hiệu chỉnh độ dài. Dùng `k1=1.2`, `b=0.75`. Tính mỗi từ truy vấn khác nhau một lần. Lấy tối đa ba đoạn có từ chung, phá hòa bằng mã tài liệu.
4. Bản cơ sở trích đoạn đầu tiên nếu có. Bản có ngưỡng chỉ trích khi điểm BM25 từ 5 trở lên và ít nhất 1/3 số từ truy vấn khác nhau còn lại sau lọc xuất hiện trong đoạn. Trên dev, điểm đầu cao nhất của câu thiếu nguồn khoảng 4,75 và thấp nhất của câu có nguồn khoảng 5,72. Ngưỡng này phụ thuộc ngữ liệu. Từ chối trả cùng một câu chung, không hé lộ tài liệu bị ẩn.
5. [demo.py](demo.py) tạo dự đoán trước khi đọc `*.gold.jsonl`. Tùy chọn `--jsonl` in kết quả có ngưỡng, giữ thứ tự top 3 ngay cả khi từ chối. Kiểm tra tự động yêu cầu trích nguyên văn đúng đoạn tham chiếu. Nếu viết lại bằng LLM, cần đánh giá từng ý theo `expected_facts` và kiểm tra phát biểu ngoài nguồn.

## Kết quả trên 16 câu test

| Phép đo | BM25 | BM25 có ngưỡng |
| --- | ---: | ---: |
| Hit@3 trên 11 câu có nguồn | 11/11 | 11/11 |
| Trích đúng trong các câu đã trả lời | 11/16 | 8/11 |
| Trích đúng trên toàn bộ câu có nguồn | 11/11 | 8/11 |
| Từ chối đúng trên 5 câu thiếu nguồn | 0/5 | 2/5 |
| Từ chối đúng trên mọi lượt từ chối | Không có lượt | 2/5 |
| Câu chứa kết quả sai quyền hoặc sai ngày | 0/16 | 0/16 |

Trên dev, bản có ngưỡng trích đúng 6/6 câu có nguồn và từ chối đúng 2/2 câu thiếu nguồn. Sang test, nó từ chối nhầm T03, T06, T14 và trả lời sai T08, T12, T16. **T08 hỏi số khóa API trên mỗi tài khoản. P03 chỉ cho biết số yêu cầu mỗi phút của từng khóa.** Trích đúng chủ đề vẫn có thể sai câu hỏi. Ngưỡng loại được hai câu thiếu nguồn nhưng bỏ lỡ ba câu có nguồn.

## Tự làm tiếp

- So sánh một ngưỡng khác hoặc chia câu hỏi thành đối tượng và thuộc tính cần tìm. Tinh chỉnh trên dev, bổ sung tập giữ riêng mới để xác nhận.
- Thử thêm một bộ tìm kiếm vector cục bộ rồi hợp nhất thứ hạng. Áp dụng cùng quyền và mốc thời gian trước cả hai cách tìm kiếm. Ghi thông tin mô hình, cách kết hợp và lỗi còn lại.
- Đo p50/p95 sau khởi động, ghi số lần lặp và phần cứng. Thêm test với hai công ty có cùng tiêu đề. Không dùng kết quả từ 16 câu công khai để cam kết chất lượng thực tế.
