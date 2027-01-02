# Vòng hai · Giữ nguyên ngưỡng, thêm phép kiểm tra chiều chuyển tiền

Sau khi thấy lỗi ở câu 26 và nhóm câu đảo chiều tiếng Việt, giữ nguyên Qwen3 4B Instruct. Khi bước đầu cho rằng có đề nghị hoàn, yêu cầu dịch sát nghĩa theo ngôi của khách rồi xác định tiền vào, ra hay chưa rõ. Chỉ giữ đề nghị khi tiền vào. Không ghi bản dịch vào log. Không dùng ID hay câu gốc làm điều kiện.

Ba tập ban đầu dùng để phân tích lại. Thêm 32 câu Bitext chưa chấm, lấy khối tiếp theo trong từng nhóm theo cùng thứ tự băm. Đây là mẫu mới cùng nguồn. [Quy tắc cũ](PLAN.md) áp dụng trên cả bốn tập, ngưỡng 27/32 chỉ dành cho bộ hồi quy. So hai phương án trên chính lượt dự đoán đầu của vòng hai. Không đổi model theo điểm tập dự phòng.
