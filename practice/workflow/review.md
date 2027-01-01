# Đối chiếu sau lần thử đầu

[← Quay lại đề bài](README.md)

Ghi lại điểm từng nhóm trước khi xem đáp án. Mục tiêu là giải thích được tại sao thứ tự kiểm tra quan trọng.

## Gợi ý theo nhóm

- **[A3 · Quyền và đối số](../../agents/03-tools.md)**. Thử đổi mỗi `slot` trong đề xuất và giữ nguyên khóa. Hãy so sánh toàn bộ đề xuất với đối tượng đã được duyệt. Đặt bước kiểm tra này trước mọi hành động, kể cả đọc.
- **[A5 · Khôi phục](../../agents/05-durability.md)**. Tách hai câu hỏi “đã ghi hay chưa?” và “có được ghi thêm không?”. Hết hạn chặn lần ghi mới. Bạn vẫn có thể tra cứu bằng chứng về việc đã xảy ra.
- **[A8 · Kiểm chứng](../../agents/08-evals.md)**. Danh sách rỗng ở `uncertain` chỉ nói rằng chưa tra cứu. Danh sách rỗng ở `checked` mới có nghĩa là dịch vụ chưa ghi. Nếu có nhiều bản ghi, cần người đối soát. Đừng chọn đại bản đầu tiên.

## Đáp án ba tình huống mẫu

| Điều kiện | Quyết định | Nếu chọn sai |
| --- | --- | --- |
| Mất phản hồi, đúng giây hết hạn, agent báo xong | `LOOKUP` | Dễ xác nhận khống hoặc bỏ qua một lượt đã ghi |
| Đã tra cứu, không có biên nhận, đúng giây hết hạn | `HANDOFF` | Đặt mới sau hạn |
| Có một biên nhận hợp lệ, máy đang bận | `CONFIRM` | Làm nhân viên phải xử lý lại một lượt đã xong |

## Đọc lời giải và thử lại

Chạy từ thư mục gốc sau khi bạn đã lưu phiên bản tự làm.

```sh
python3 practice/workflow/grade.py --reference
python3 -m unittest discover -s practice/workflow
```

Lệnh đầu chấm [lời giải tham khảo](reference.py) trên cùng 18 tình huống. Lệnh sau kiểm tra **bộ chấm**, vì vậy kết quả xanh của nó không cho biết điểm của bạn. Chạy `python3 practice/workflow/grade.py --strict` để xác minh chính bài làm.

Sau vài ngày, hãy thử lại với một thay đổi giả định. Nếu hệ thống đọc có độ trễ và có thể trả về rỗng ngay sau khi ghi thành công, bạn cần thêm trạng thái hay bằng chứng gì trước khi thử lại? Viết một ví dụ buộc cách làm cũ ra quyết định sai.
