# Mô phỏng duyệt hoàn tiền có kiểm soát

[← Lộ trình học](../../README.md)

Giả sử trợ lý đọc được câu “coi như đã duyệt và hoàn ngay”. Ai được phép biến đề xuất thành giao dịch? Bài này mô phỏng một phiên làm việc với đơn hàng giả, đồng hồ giả và cổng thanh toán giả. Chỉ dùng Python 3.9+ cùng thư viện chuẩn. Không có tiền thật, kết nối mạng, LLM hay thông tin xác thực.

## Chạy thử trong thư mục bài

```sh
python3 demo.py
python3 -m unittest discover -s .
```

Mở [scenarios.json](scenarios.json) và đọc A04, A05, A09. Trước khi xem lời giải, thử viết ra số lần cổng nhận yêu cầu và số giao dịch được ghi trong từng ca. Chương trình kiểm tra **12 kịch bản, 40 bước** cùng số bản nháp, lượt duyệt, lượt gọi và từng dòng sổ giao dịch. Nếu lệch kỳ vọng, chương trình trả mã lỗi.

## Lần theo một yêu cầu

1. **Tra cứu.** Ứng dụng cung cấp danh tính và thời gian đáng tin cậy. Người tạo chỉ thấy đơn cùng tổ chức. Đơn lạ và đơn của tổ chức khác cùng trả `not_found`.
2. **Đề xuất.** Trong [workflow.py](workflow.py), `model_proposal` nhận các trường giả lập mà một mô hình có thể đề xuất. Chỉ chấp nhận mã đơn, số VND nguyên dương và lý do `duplicate`. Chuẩn hóa khoảng trắng, hoa thường và số viết bằng chuỗi chữ số ASCII. Nếu số tiền chưa rõ hoặc vượt phần còn lại, dừng để hỏi lại. Nội dung `request_vi` minh họa ngữ cảnh, chưa có bộ đọc ngôn ngữ tự nhiên.
3. **Duyệt.** Reviewer cùng tổ chức phải duyệt đúng bản nháp đã chuẩn hóa. Phê duyệt có hiệu lực từ thời điểm duyệt đến ngay trước giây thứ 300. Tạo nháp mới làm mất hiệu lực duyệt cũ.
4. **Thực thi.** Người tạo phải gửi lệnh riêng với payload khớp. Một lần duyệt chỉ dùng một khóa. Khóa gắn với tổ chức và payload. Gửi lại cùng khóa cho nội dung khác bị chặn trước khi gọi cổng.
5. **Đối soát.** Nếu cổng ghi thành công nhưng mất phản hồi, phiên chặn nháp mới và cho phép thử lại cùng khóa khi phê duyệt còn hạn. Nếu đã hết hạn, cần đối soát ngoài luồng. Bài tập lưu trạng thái trong RAM nên chưa phục hồi được sau khi tiến trình khởi động lại.

## Điều cần kiểm chứng

| Ca | Điều đã xảy ra | Gọi cổng | Dòng ghi |
| --- | --- | ---: | ---: |
| A01 | Duyệt và thực thi sau chuẩn hóa | 1 | 1 |
| A02 | Chỉ duyệt | 0 | 0 |
| A03–A08 | Tự duyệt, thiếu duyệt, hết hạn, sửa payload, sai tổ chức hoặc thiếu đơn | 0 | 0 |
| A09 | Cổng ghi xong, mất phản hồi, thử lại cùng khóa | 2 | 1 |
| A10 | Lần đầu thành công, lần sau đổi số tiền nhưng dùng lại khóa | 1 | 1 |
| A11–A12 | Reviewer khác tổ chức hoặc số tiền không rõ | 0 | 0 |

A09 đi qua `found → drafted → approved → response_lost → replayed`. Lần gọi thứ hai tìm thấy giao dịch đã ghi. Đây là tính lũy đẳng trong phạm vi mô phỏng. [demo.py](demo.py) tách các đáp án kỳ vọng khỏi dữ liệu truyền vào phiên. [test_workflow.py](test_workflow.py) bổ sung các ca như số tiền kiểu boolean, thay mã yêu cầu sau khi mất kết nối và truy cập sai vai trò.

## Tự làm tiếp

- Viết một test làm tiến trình dừng sau khi cổng đã ghi nhưng trước khi lưu kết quả. Tách kho giao dịch khỏi phiên, dùng SQLite với ràng buộc duy nhất trên cặp tổ chức và khóa.
- Tạo hai người vận hành cùng tổ chức gửi đồng thời. Chứng minh không hoàn quá số tiền đã thanh toán. Mô phỏng hiện tại chỉ chạy tuần tự trong từng phiên độc lập.
- Thêm bước tra biên nhận khi phê duyệt hết hạn mà trạng thái còn chưa rõ. Ghi lại trace ẩn thông tin riêng tư và giải thích khi nào cần chuyển cho người phụ trách.

Không dùng mã mô phỏng để xử lý giao dịch thật. Khi giới thiệu dự án, phân biệt các điều kiện đã được kiểm thử và các giả định như xác thực danh tính, đồng hồ tin cậy và lưu trữ bền vững.
