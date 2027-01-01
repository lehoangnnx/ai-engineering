# Đóng góp cho AI Engineering

[Trang chủ](README.md) · [Cách khảo sát JD](research/README.md)

Bắt đầu nhỏ bằng cách giải thích lại đoạn khó hiểu, bổ sung một phản ví dụ tiếng Việt hoặc viết test cho một lỗi tái hiện được. Khi phát hiện lỗi, hãy ghi rõ bài, mục, câu đang gây hiểu lầm và dẫn nguồn gốc. Không cần gửi token, log khách hàng hoặc dữ liệu cá nhân.

## Một thay đổi dễ review

1. Fork, tạo nhánh và mô tả một vấn đề duy nhất. Đọc phần liên quan trước khi thêm nội dung mới.
2. Với bài học, viết mục tiêu, kiến thức cần có, một ví dụ tính được, một cách làm dễ sai, bài tập có lời giải ẩn và tiêu chí qua bài. Giải thích thuật ngữ tiếng Anh ở lần đầu dùng.
3. Với code, giữ chế độ mặc định chạy offline bằng thư viện chuẩn Python 3.9 trở lên. Lệnh gọi dịch vụ thật cần cờ bật rõ ràng, giới hạn thời gian và hướng dẫn chi phí. Viết test cả luồng thành công và lỗi. Tất cả khối Python trong chương phải chạy độc lập, không dùng pseudocode dưới nhãn Python.
4. Với số liệu, tách dữ liệu minh họa, kết quả thật trên fixture và dữ liệu production. Ghi tử số, mẫu số và giới hạn. Khi đã dùng lỗi test để chỉnh model, cần bộ giữ lại mới để tuyên bố hiệu quả trên dữ liệu chưa thấy.
5. Chạy `python3 scripts/check.py` từ gốc repo. Đọc diff, kiểm tra link ngoài, mở Preview của GitHub để xem Mermaid và công thức. Gửi PR kèm kết quả kiểm tra, điều chưa kiểm tra được và nguồn.

Để thêm bài hoặc lab, cập nhật đường dẫn học, số lượng tương ứng trong bài kiểm tra và mục lục. Với thay đổi liên quan đến JD, giữ nguyên nhóm khảo sát gốc để bảo toàn mẫu số. Thêm mẫu mới với ngày và phương pháp riêng, hoặc sửa lỗi đã xác định kèm căn cứ. Không trích lại nguyên văn JD.

## Chia sẻ có trách nhiệm

Ưu tiên tài liệu chuẩn, paper, tài liệu của thư viện và đường dẫn tới mã nguồn. Chỉ đóng góp nội dung tự viết hoặc có quyền sử dụng, ghi rõ công cụ hỗ trợ và nguồn đã đối chiếu. Không đưa tài liệu nội bộ, tài khoản thật hoặc đoạn trích dài từ sách vào kho. Khi chia sẻ tài liệu này, có thể dẫn link tới repo hay từng bài. Các nguồn bên ngoài có điều khoản riêng.
