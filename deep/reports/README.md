# Lời giải tham khảo cho sáu ca báo cáo

[Quay lại đề tích hợp](../README.md) · [Mã mô phỏng](demo.py) · [Bộ kiểm thử](test_reports.py)

Hãy tự vẽ luồng và viết dự đoán cho sáu ca trước khi đọc lời giải. Đây là chương trình mô phỏng bằng bộ nhớ, dùng dữ liệu giả, không tạo tệp hay gửi thông báo thật. Chạy từ thư mục gốc của repo.

```sh
python3 deep/reports/demo.py
python3 deep/reports/demo.py --case T4
python3 deep/reports/demo.py --case T6
python3 -m unittest discover -s deep/reports -v
```

## Đọc thí nghiệm

Mỗi lần chạy bắt đầu với một dịch vụ trống. Công việc đã được nhóm Sen duyệt, người nhận ban đầu có mã `u17`. Dịch vụ tạo tệp có quyền lưu bản nội bộ của Sen và hỗ trợ khóa chống trùng. Dịch vụ gửi không có khóa chống trùng hoặc cách tra cứu kết quả. Mỗi lần **gọi** tạo tệp tốn 2 tín chỉ giả lập, mỗi lần **gọi** gửi tốn 1, kể cả lần phát lại. Chưa tính giá mô hình, lưu trữ, phân quyền hay đối soát thủ công.

Chương trình chạy bảy cấu hình trên cùng sáu ca. Mỗi dòng giữ cách xử lý trước đó và bật thêm đúng một lựa chọn. Đọc các hàm `preference`, `run` rồi tới `verify`. Trong lúc ra quyết định, chương trình chỉ nhận kết quả gọi hoặc lỗi chờ quá hạn. Bộ chấm còn được xem dữ liệu mà dịch vụ đã ghi.

| Cấu hình | Thay đổi vừa bật | Số ca đạt | Tổng tín chỉ |
|---|---|---:|---:|
| `base` | Dùng quyền cũ, ghi đè theo thứ tự đến, thử lại khi mất phản hồi | 1/6 | 21 |
| `recheck` | Kiểm tra lại tư cách thành viên của người nhận | 2/6 | 20 |
| `reuse_key` | Dùng lại khóa khi gửi lại lệnh tạo tệp | 3/6 | 20 |
| `isolate` | Tách tùy chọn theo tổ chức và mã người dùng | 3/6 | 20 |
| `scoped` | So tổ chức người nhận với chủ sở hữu tệp trước khi gửi | 4/6 | 19 |
| `versioned` | Giữ phiên bản mới nhất, kể cả dấu xóa | 5/6 | 16 |
| `pause` | Dừng và báo chưa rõ khi mất phản hồi của lệnh gửi | 6/6 | 15 |

### T4 · Điểm không đổi nhưng lỗi đã khác

Trong ca này người nhận đang ở tổ chức `may` và có mã `u17` như ở Sen. Hai nhóm dùng ngôn ngữ khác nhau. Ở dòng `reuse_key`, hệ thống vừa chọn nhầm ngôn ngữ vừa gửi nhầm người. Dòng `isolate` sửa được ngôn ngữ nhưng vẫn gửi sai. Điểm tổng vẫn là 3/6. Chỉ khi kiểm tra cả tổ chức của người nhận, hành động gửi sai mới bị chặn. Mở `--case T4` và tìm cờ `wrong_report` biến mất trước cờ `wrong_recipient`.

### T5 · Ít tốn hơn vì chưa thể tiếp tục

Dấu xóa mang phiên bản 3 đến trước bản cập nhật 2. Khi giữ đúng phiên bản, không còn lựa chọn ngôn ngữ đáng tin. Quy ước của bài là hỏi lại trước khi tạo tệp. Kết quả `ask` đạt yêu cầu xử lý trường hợp thiếu dữ liệu, dù chưa có báo cáo nào được giao. Nếu tính năng phục vụ khách hàng, nên đo thêm thời gian và công sức để họ nhận được báo cáo cuối cùng.

### T6 · Cùng lịch sử quan sát, hai kết quả thật

Dịch vụ có thể mất kết nối ngay trước khi nhận lệnh hoặc ngay sau khi gửi xong. Trong cả hai trường hợp, phía gọi chỉ thấy một lần yêu cầu gửi rồi hết thời gian chờ. Test `test_same_observation_different_effect` dựng cả hai thế giới. Một bên ghi nhận 0 lần giao, bên kia 1 lần. Vì vậy trong cấu hình cuối, agent chỉ có thể trả `unknown` rồi chuyển cho người kiểm tra. Một lượt chấm đạt ở đây nghĩa là hệ thống đã xử lý sự không chắc chắn đúng hợp đồng.

## Thử thay đổi yêu cầu sau khi đã hiểu

Cho dịch vụ gửi hỗ trợ tra cứu theo mã yêu cầu. Viết một ca mà dữ liệu tra cứu chỉ xuất hiện sau 30 giây. Kiểm tra các mốc giây 0, 29 và 30. Làm rõ sự khác nhau giữa “chưa thấy” và “được xác nhận chưa gửi”. Đừng cấp khóa mới khi kết quả vẫn chưa rõ.

**Giới hạn** · Bộ nhớ mô phỏng không bền qua lần chạy. Hàm kiểm chứng nằm trong cùng chương trình nên không tạo ranh giới bảo mật. Bài không mô phỏng tác vụ cạnh tranh, hồ sơ khách thật hoặc xác nhận đọc tệp của người dùng. Để thực hành giao dịch và khôi phục, chuyển sang [bài SQLite](../workflows-lab.md).
