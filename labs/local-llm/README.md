# Từ phản hồi giả lập đến LLM chạy trên máy

[← Lộ trình học](../../README.md)

Bạn muốn thay luật từ khóa bằng một mô hình nhưng vẫn giữ kiểm thử hoạt động khi máy không có GPU hay dịch vụ AI. Bài này tách việc tạo yêu cầu, gọi HTTP, đọc JSON và chấm kết quả. Chỉ cần Python 3.9+ cho chế độ mặc định.

## Thử trước khi cài mô hình

Trong thư mục bài, chạy hai lệnh sau.

```sh
python3 demo.py
python3 -m unittest discover -s .
```

Dòng đầu phải ghi **GIẢ LẬP**. [demo.py](demo.py) dùng bốn ticket tiếng Việt và bốn phản hồi viết tay để thử đường xử lý. Luật từ khóa khớp cả hai trường ở 3/4 ca. Dữ liệu giả lập khớp 2/4 ca. Các con số này chỉ kiểm tra chương trình, chưa đo chất lượng của bất kỳ LLM nào.

- L03 có cú pháp đúng nhưng bỏ sót sự cố toàn công ty. Trình kiểm tra schema không thể phát hiện lỗi về nghĩa. Phải đối chiếu với nhãn chuẩn.
- L04 trả chuỗi `"false"` thay vì boolean `false`. Bộ đọc từ chối kết quả và đánh dấu chuyển người. Bài không gửi ticket cho ai. Ca lỗi vẫn nằm trong mẫu số.

Mở [chat.py](chat.py). Hàm `make_request` đặt chính sách ở thông điệp hệ thống, còn ticket nằm trong thông điệp người dùng. `classify` nhận hàm gửi yêu cầu từ bên ngoài. Nhờ vậy cả hai chế độ đều dùng chung bộ đọc `parse` và quy tắc kiểm tra kiểu.

## Tùy chọn chạy thật với Ollama

Chỉ thử bước này nếu bạn đã có dịch vụ Ollama chạy trên máy và một mô hình **đã tải về máy** hỗ trợ tác vụ. Thay giá trị trong dấu nháy bằng tên mô hình có sẵn. Không dùng mô hình hoặc dịch vụ chuyển tiếp lên cloud.

```sh
python3 demo.py --live --model 'TEN_MODEL_CUC_BO'
```

Lệnh gửi lần lượt bốn yêu cầu POST đến `http://127.0.0.1:11434/api/chat`. Mã đặt timeout 60 giây cho thao tác socket, không theo redirect, không tải model và không tự chuyển về chế độ giả lập khi gặp lỗi. Trường `format` chứa JSON Schema, `stream` đặt thành `false`, nhiệt độ bằng 0. Ứng dụng đọc JSON ở `message.content`, kiểm tra kiểu, trường thừa, nhãn lạ và khóa trùng. Kết nối tới địa chỉ máy cục bộ vẫn phụ thuộc cấu hình dịch vụ Ollama của bạn.

Kết quả chạy thật hiển thị thời gian từng yêu cầu, số câu khớp đồng thời `label` và `requires_human`, cùng số lỗi kỹ thuật. Mã thoát khác 0 nếu chế độ thật có lỗi giao tiếp hoặc định dạng. Các bài kiểm thử thay thế hoàn toàn kết nối HTTP. Trong [lần chạy tích hợp](../../live/results.md), bốn ca này đi qua hàm `run` với Qwen3 và Ollama thật trong Docker. Hàm truyền tải dùng cổng tạm, bổ sung seed, giới hạn số token và tắt chế độ suy nghĩ của Qwen3. Xem `tickets` trong [mã đánh giá](../../live/evaluate.py).

## Tự làm tiếp

1. Viết test khi dịch vụ trả về văn bản bị cắt giữa chừng. Đảm bảo chương trình ghi nhận lỗi thay vì đoán phần còn thiếu.
2. Thử hai phiên bản prompt trên cùng một tập dev mới. Chốt phiên bản rồi chấm trên tập riêng. Bốn câu mẫu chỉ đủ để kiểm tra luồng tích hợp.
3. Ghi model, phiên bản Ollama, cấu hình máy, kích thước mẫu, số lỗi, chất lượng và thời gian. Tách lần đầu tải mô hình khỏi những lần đã nóng. Chỉ công bố dữ liệu do bạn thực sự đo.

Tham khảo [Ollama Chat API](https://docs.ollama.com/api/chat) và [Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs).

## Lần thử tiếp theo với các mô hình khác nhau

[Phân loại từng trường và kiểm tra lý do chuyển người](../../live/improvement.md). Từ thư mục gốc, chạy `python3 -B live/score.py --log live/measurements/qwen-small.txt --errors`. So ba cột đúng nhãn, bỏ sót, chuyển thừa trong [bảng điểm](../../live/measurements/README.md). Nếu dùng bản chạy có Docker, xem [cách đổi model và bộ câu](../../live/workshop.md).
