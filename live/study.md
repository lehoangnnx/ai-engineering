# Đánh giá khả năng xử lý câu chưa thấy

- X/K là dữ liệu phát triển công khai. Chấm đủ 16 câu và 12 ticket, tính riêng số lỗi cũ đã sửa và số lỗi mới gây ra so với [bản E gốc](measurements/exam.txt). C/L kiểm tra tương thích với bốn cặp và bốn ticket đầu tiên.
- Một tác nhân AI biên soạn Y/N độc lập, chỉ đọc tám tài liệu được phép dùng và chính sách. Có chỉnh cách diễn đạt của hai câu trước khi chạy, giữ nguyên nhãn. Chốt G trước khi đọc bộ này. Không cập nhật prompt hoặc bộ lọc sau khi xem kết quả Y/N. Dùng Qwen3.5 4B để so E và G trên cùng mô hình. Nếu không chạy được model này thì ghi lý do và dùng một model đã hoàn tất cả hai phương pháp. Các model khác chỉ để thăm dò. Không chọn bản tốt nhất trên Y/N để tuyên bố đã vượt qua.
- Z/D là phép thử bổ sung khi thay nghiệp vụ, cùng chính sách phân loại. Thêm tám đoạn về đặt phòng vào kho hiện tại, không loại bỏ các đoạn cũ. So E và G trên Qwen3.5 4B với cùng cài đặt, chạy G với 9B để tham khảo. Không dùng Z/D để chọn phương pháp. Cả hai bộ mới đều được soạn sau khi đã thiết kế các tiêu chí chung. Xem riêng từng bộ vì bài toán và tỷ lệ lỗi có thể khác nhau.
- E dùng A kèm bộ lọc E cho truy xuất, B kèm luật E cho ticket. G cho mô hình chọn đoạn và đánh giá mức đủ của bằng chứng, tách sự cố khỏi chủ đề ticket. Không đưa mã ca, lời giải hoặc vế còn lại vào prompt. Mỗi phương pháp dùng một lần gọi chat cho mỗi đầu vào. Kiểm tra danh sách ứng viên có trùng thứ tự giữa hai lượt hay không.
- Một cặp đạt khi chọn đúng nguồn cho vế có căn cứ và dừng cho vế còn lại. Ticket phải đúng cả hai trường. Báo riêng số lần trả lời khi thiếu căn cứ, số lần bỏ sót và chuyển thừa. Luôn HOLD nếu có bất kỳ câu thiếu căn cứ nào được trả lời hoặc bỏ sót một ca bắt buộc chuyển. Nếu cả hai đều bằng 0 chỉ chuyển sang REVIEW. Lỗi kỹ thuật, sai quyền hoặc thiếu bằng chứng thì loại cả lượt, không quy đổi thành từ chối đúng.
- Dữ liệu giả tiếng Việt, mỗi cấu hình một lần trên CPU. Y/N đo tình huống cùng miền. Z/D thay nghiệp vụ và tăng quy mô kho cùng lúc. Không suy rộng sang hệ thống thật.

## Thử thêm H sau khi thấy kết quả C/L của G

Trên C/L, Qwen3.5 4B với G chỉ đúng 2/4 cặp và 2/4 ticket. H thử cách hỏi phản chứng, dùng một ví dụ ngoài miền, mô tả lựa chọn bằng tiếng Việt và đổi thứ tự các trường của ticket. H không dùng từ điển điều kiện. Khi thiết kế H, người viết đã biết nội dung C/L, X/K, Y/N và Z/D. Điểm H trên các đề đó chỉ dùng để thăm dò. Giữ nguyên G và phép so sánh chính E với G đã chốt ở trên. So H trên Qwen3.5 4B theo cùng tiêu chí. Không chọn H dựa trên điểm cao nhất rồi dùng lại điểm đó như kết quả độc lập.

## Thử I sau khi thấy mâu thuẫn của G trên X/K

Trong K04 và K11, G với Qwen3.5 4B nhận ra nguy cơ tài khoản bị chiếm nhưng lại gán nhãn thanh toán. I cho mô hình chọn một mã hành động có sẵn cả chủ đề và sự cố. Với RAG, I nhận đúng một đoạn đứng đầu và chỉ trả lời câu hỏi đoạn đó có đủ thông tin hay không. Khi câu trả lời là có, mã nguồn do chương trình lấy từ chính đoạn đã đánh giá. Không thêm từ khóa của đề vào mã. Đây là phép thử thăm dò sau khi đã đọc đề. Thử cả X/K, C/L, Y/N, Z/D trên Qwen3.5 4B. Giữ nguyên phép so chính.

## Phép kiểm tra cuối M/T

Chốt trước khi đọc dữ liệu. Một lượt biên soạn độc lập chỉ biết nguồn và chính sách. M/T trộn hai nghiệp vụ trên cùng kho 16 đoạn còn hiệu lực. Dùng Qwen3.5 4B, chạy E, G, H và I trên cùng đề để đối chiếu. Giữ nguyên cách chấm ban đầu. So sánh chính ở bước này là I với E, vì I giới hạn đầu ra vào các hành động hợp lệ và chỉ cần đọc một đoạn. Báo riêng cả bốn kết quả, giữ các lỗi mới, không sửa các phương pháp theo M/T. Tám cặp và mười hai ticket chỉ có thể phát hiện lỗi, chưa đủ để đo tần suất lỗi ngoài thực tế.

## Tách model theo tác vụ

Sau khi thấy X/K, thử ghép hai bộ phận đã ghi log. Chọn nguồn bằng G trên Qwen3.5 9B, phân loại ticket bằng đầu ra B trên Qwen3.5 4B trước bước sửa bằng luật E. Gọi phương án này là P trong bài học. Không dùng lại kết quả sau bộ lọc E cho P. Giữ cấu hình này cho mọi nhóm, kể cả C/L và M/T. Đối chiếu ghép lại từ log và chạy lại từ đầu trên X/K và M/T. Chấm cách ghép này độc lập với phép đo E, G, H, I đã chốt. X/K là dữ liệu chọn cấu hình, Y/N và Z/D đã được xem một phần. M/T đã có nội dung công khai khi chọn P. Chỉ dùng các so sánh này để tìm lỗi tiếp theo.
