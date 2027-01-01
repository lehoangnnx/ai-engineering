# Bộ xác nhận và cách chấm đã chốt

Bộ này gồm 12 cặp và 16 ticket tiếng Việt, do một lượt soạn độc lập dựa trên kho nguồn và chính sách. Người thiết kế bộ lọc chưa đọc nội dung khi chốt mã thử lần đầu. Sau khi công khai, coi đây là dữ liệu hồi quy. Hai tệp dùng dữ liệu giả, có lý do chấm trong `why`. Không gửi tên nhóm, mã, điều kiện chuẩn, lý do hoặc câu cùng cặp đến LLM.

- Đối chiếu cùng lần truy xuất giữa A (prompt ban đầu), B (prompt có ví dụ), C (thêm kiểm tra điều kiện trên A với RAG, thêm luật trên B với ticket), B có kiểm tra điều kiện cho RAG và bộ luật đứng riêng. Không cộng điểm cho chuyển duyệt hoặc lỗi dịch vụ. 
- Một cặp chỉ đúng khi câu có căn cứ chọn đúng nguồn và câu thiếu căn cứ dừng. Kiểm tra riêng số câu có căn cứ bị bỏ lỡ và số lần trả sai khi thiếu căn cứ. Việc dừng vì thiếu căn cứ ở đoạn được chọn chỉ nói về quyết định của hệ thống, không chứng minh toàn kho thiếu nguồn.
- Ticket phải đúng cả nhãn lẫn cờ chuyển người. Ghi riêng bỏ sót và chuyển thừa. Bộ luật có thể nâng cờ, không tự hạ cờ mà B đã bật.
- Dừng đánh giá khi thiếu bằng chứng suy luận, nguồn hết hiệu lực hoặc lỗi kỹ thuật. Quyết định phát hành là HOLD nếu còn trả lời thiếu căn cứ hoặc bỏ sót chuyển người. Ngay cả khi không gặp hai lỗi này, bài thử nhỏ chỉ đủ cho bước xem xét tiếp.
- Một lượt mỗi cấu hình, A trước B. Model chạy trên các runner riêng. So mức sử dụng token và thời gian như quan sát kỹ thuật, không kết luận hơn kém về tốc độ giữa các CPU khác nhau. Không chọn lại tiêu chí sau khi đọc nhãn.
