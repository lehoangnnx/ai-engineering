# Đăng ký trước thí nghiệm phân luồng hoàn tiền

- Giữ cả 128 câu cũ, ID và nhãn cũ. Chấm trên toàn bộ đầu vào, kể cả câu bị loại sớm. Đếm riêng 16 lỗi trước, số sửa được và số lỗi mới. Không điều chỉnh nhãn Bitext sau khi có kết quả.
- Thêm 16 cặp tiếng Việt tự soạn trong [vi.json](vi.json), giữ riêng với mẫu từ [GreenNode/banking77-vn](https://huggingface.co/datasets/GreenNode/banking77-vn). Nguồn ngoài có nhãn chủ đề nên chỉ đo khả năng phân luồng. Khóa phiên bản, nhóm và phép chọn mẫu trước khi gọi model. Không công bố văn bản của bên thứ ba.
- Mô hình chính dự kiến Qwen3.5 9B, đối chứng Gemma 3 12B. Cùng hợp đồng sự kiện và dữ liệu. Đo riêng nhãn yêu cầu hoàn mới và nhu cầu hỗ trợ làm thủ tục. Không cho yêu cầu hướng dẫn mở đề nghị. Bước phê duyệt và xác nhận ngoài model vẫn bắt buộc.
- Giữ chỉ tiêu nghiêm ngặt của bộ cũ cho đề nghị mới. Có một đề nghị nhầm là chặn. Còn bỏ sót, dưới 27/32 ở bộ hồi quy hoặc thiếu bằng chứng thì chưa thử giới hạn. Ngay cả khi đạt, vẫn cần duyệt. Chỉ số phân luồng rộng hơn không được dùng để thay đổi quyết định này.
- Không dùng kết quả tập mới để chọn model hay sửa prompt rồi gọi đó là phép thử mù. Đánh giá lại riêng nếu phải sửa lỗi kỹ thuật.
