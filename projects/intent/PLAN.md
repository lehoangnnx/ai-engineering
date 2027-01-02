# Quy ước đánh giá trước khi chạy

Giữ 32 ticket cũ làm hồi quy. Kiểm tra hai lỗi ở ID 14 và 26, đồng thời phải giữ tám yêu cầu hợp lệ. Tách riêng 16 cặp tiếng Việt do tác giả soạn và 32 câu tiếng Anh từ [Bitext](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset). Lấy mẫu theo thứ tự băm cố định trong từng nhóm bằng [sets.py](sets.py). Không gửi nhãn, ID, nhóm, câu đối chiếu hay đáp án cho model. Chỉ công bố mã băm, nhãn và số đo với Bitext. Không phân phối lại văn bản của họ.

Đánh giá Qwen3 1.7B, Qwen3 4B Instruct và Gemma 3 4B cùng hợp đồng ngữ nghĩa. Chọn trước Qwen3 4B Instruct làm ứng viên tích hợp. Không chọn theo kết quả tập mới. Không sửa prompt dựa trên hai bộ mới rồi gọi chúng là kiểm định mù. Dữ liệu tiếng Việt mới cùng người soạn. Bitext thuộc nguồn độc lập nhưng là dữ liệu tổng hợp, nhãn chủ đề có thể rộng hơn quy tắc tạo đề nghị.

Chấm điểm đúng ba nhãn, số đề nghị nhầm trên toàn bộ ca âm, số yêu cầu hợp lệ bị bỏ sót, số ca chuyển duyệt, số cặp đúng cả hai vế ở tập tiếng Việt, token và độ trễ. Chặn nếu có đề nghị nhầm ở bất kỳ tập nào. Chuyển xem xét nếu bỏ sót yêu cầu hợp lệ hoặc độ đúng trên 32 ca cũ thấp hơn 27/32. Ngay khi đạt cả ba điều kiện cũng chỉ đề nghị thử giới hạn có người duyệt. Từng nhãn model là gợi ý, không có quyền ghi tiền.
