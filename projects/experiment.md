# Mẫu ghi nhận một thí nghiệm AI

[Trang chủ](../README.md) · [Cách đánh giá AI](../lessons/09-evaluation.md) · [Chọn đề tài](portfolio.md)

Sao chép mẫu vào một báo cáo mới cho từng quyết định. Ghi trước phần 1–3 khi chưa xem kết quả cuối cùng. Thay các ô trống bằng số đo hoặc “chưa đo”, kèm lý do.

## 1. Quyết định

- Người dùng muốn hoàn thành việc gì? Đơn vị đo là một câu hỏi, một phiên hay một tác vụ?
- Giải pháp hiện tại là gì? Phương án thay thế thay đổi **một** yếu tố nào?
- Chi phí bỏ sót, cảnh báo nhầm và một lần chạy lại là bao nhiêu? Phần nào là giả định?
- Điều gì buộc phải dừng thử nghiệm, kể cả khi điểm trung bình cao hơn?

## 2. Dữ liệu và tiêu chí chấm

| Phần | Cần điền |
|---|---|
| Nguồn và quyền dùng | Thật, hư cấu hoặc đã khử định danh, phạm vi cho phép |
| Phiên bản và phân chia | Train, dev, test, khóa chống trùng theo người hoặc thời gian |
| Số lượng | Tổng, từng nhóm và từng loại lỗi quan trọng |
| Rubric | Hai ca ranh giới có lời giải, cách xử lý bất đồng |
| Thước đo chính | Công thức, tử số, mẫu số, xử lý kết quả thiếu |
| Điều kiện đạt | Ngưỡng chất lượng, giới hạn chi phí, trạng thái an toàn bắt buộc |

## 3. Cách chạy lại

Ghi commit, môi trường, CPU/GPU, model, tokenizer, prompt, encoder, index, phiên bản công cụ, seed và cấu hình sinh. Ghi lệnh chạy offline, lệnh chạy model thật nếu có, số lần lặp, warm-up, mức đồng thời, thời gian chờ và cách tính tiền. Không lưu bí mật hoặc ví dụ của người dùng khi chưa có quyền.

## 4. Kết quả

| Biến thể | Đúng / tổng | Sai trước fallback | Chuyển người | p50 / p95 | Chi phí / tác vụ thành công |
|---|---|---|---|---|---|
| Baseline | | | | | |
| Phương án mới | | | | | |

Không bỏ lượt lỗi hoặc lần gọi lại khỏi chi phí. Nếu chưa có giá, báo token, số request và ghi chi phí chưa đo. Khi mẫu ít, trình bày số đếm. Khi so hai phiên bản, lưu các ID mà một bên thắng và các ID mà một bên thua.

| Mã ca | Mong đợi | Quan sát | Thành phần gây lỗi | Bằng chứng | Test hồi quy |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |

## 5. Kết luận

Chọn phát hành, giữ baseline hay thu thập thêm dữ liệu. Nêu lập luận mạnh nhất chống lại chính lựa chọn đó. Mô tả cơ chế dừng, rollback, điều còn chưa xác minh và giới hạn khi chuyển từ dữ liệu mô phỏng sang thực tế. Phân biệt công việc ban đầu của repo với phần tự phát triển.
