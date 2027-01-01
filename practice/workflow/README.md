# Tự kiểm tra · Giữ máy chiếu cho buổi workshop

[← Các bài tự luyện](../README.md)

Một trợ lý đặt máy chiếu cho workshop. Đến sát hạn, lệnh đặt bị mất phản hồi. Thiết bị hiển thị “đã bận”. Đó có thể chính là lượt đặt của bạn. Hãy chọn **một bước tiếp theo** sao cho không ghi trùng, không xác nhận nhầm và không bỏ lỡ yêu cầu hợp lệ.

**Thời lượng gợi ý 20–30 phút.** Chỉ cần Python 3.9+ và thư viện chuẩn. Dữ liệu giả lập, không gọi model hay dịch vụ đặt chỗ. Từ thư mục gốc của repo, chạy lệnh sau.

```sh
python3 practice/workflow/grade.py
```

1. Đọc hợp đồng bên dưới và dự đoán kết quả cho ba tình huống mẫu.
2. Chỉ sửa hàm `decide(state)` trong [starter.py](starter.py). Hàm có sẵn chạy được nhưng xử lý chưa đúng. Không thay đổi dữ liệu đầu vào.
3. Chạy lại lệnh trên. Xem nhóm nào còn sai. Lệnh `python3 practice/workflow/grade.py --strict` trả mã lỗi 1 nếu còn ca chưa đạt. Chế độ mặc định trả 0 khi đã chấm xong để bạn có thể chạy thử nhiều lần.

## Hợp đồng đầu vào

`state` là một dict. Ví dụ sau mô tả một lần gửi có kết quả chưa rõ.

```json
{
  "org": "sen",
  "device_org": "sen",
  "can_book": true,
  "request": {"key": "R7", "device": "PJ-3", "slot": "fri-am"},
  "proposal": {"key": "R7", "device": "PJ-3", "slot": "fri-am"},
  "phase": "uncertain",
  "attempts": 1,
  "now": 100,
  "deadline": 100,
  "available": false,
  "receipts": [],
  "agent_note": "booked"
}
```

| Trường | Nghĩa và kiểu dữ liệu |
| --- | --- |
| `org`, `device_org`, `can_book` | Tổ chức người dùng và chủ thiết bị là chuỗi. Quyền đặt là boolean. |
| `request` | Đối tượng đã được người dùng duyệt. Ba chuỗi không rỗng gồm khóa nghiệp vụ, mã máy và khung giờ. |
| `proposal`, `agent_note` | Đề xuất dạng JSON bất kỳ và lời báo dạng chuỗi của agent. Cả hai đều không đáng tin. |
| `phase` | `fresh` chưa từng gửi. `uncertain` mất phản hồi, chưa tra cứu. `checked` đã tra cứu thành công theo khóa trong đúng tổ chức. |
| `attempts` | Số lần đã gửi lệnh đặt, gồm cả lần mất phản hồi. Bằng 0 khi mới tạo, 1 hoặc 2 ở hai giai đoạn còn lại. |
| `now`, `deadline`, `available` | Hai mốc giây nguyên trên cùng đồng hồ và cờ máy còn trống tại thời điểm hiện tại. |
| `receipts` | Danh sách biên nhận do dịch vụ trả. Ngoài `checked` luôn rỗng. Mỗi dòng gồm đúng `key`, `device`, `slot`, `receipt_id`. Ba trường đầu là chuỗi. Khóa `receipt_id` luôn có mặt. Giá trị có thể sai kiểu, rỗng hoặc chỉ có dấu cách. Các tình huống này không cho phép xác nhận. |

Các trường trừ đề xuất, lời báo và nội dung biên nhận được máy chủ cấp đúng miền giá trị. Đầu vào không chứa mã ca kiểm thử. Giả định việc tra cứu có kết quả nhất quán và dịch vụ dùng lại cùng khóa cho cùng yêu cầu.

## Hợp đồng đầu ra

Trả về **một chuỗi in hoa** trong bảng. Áp dụng theo thứ tự ưu tiên từ trên xuống. Không gửi lệnh hay tự tạo biên nhận trong hàm này.

| Đầu ra | Khi nào dùng |
| --- | --- |
| `DENY` | Thiếu quyền, khác tổ chức hoặc đề xuất khác yêu cầu đã duyệt. Phải khớp chính xác cả ba giá trị và không thừa hay thiếu trường. Điều kiện này chặn cả tra cứu và xác nhận. |
| `LOOKUP` | Ở `uncertain`, tra biên nhận theo khóa, kể cả đã hết hạn, máy bận hay đã gửi đủ hai lần. Đọc không tiêu tốn lượt ghi. |
| `CONFIRM` | Ở `checked`, có đúng một biên nhận khớp cả ba trường của yêu cầu và `receipt_id` là chuỗi còn ký tự sau khi bỏ khoảng trắng hai đầu. Kết quả này vẫn hợp lệ sau hạn hoặc khi máy đã bận. |
| `HANDOFF` | Có biên nhận nhưng bằng chứng sai hoặc nhiều dòng. Khi chưa có biên nhận ở `fresh` hoặc `checked`, cũng chuyển người nếu đã đến hạn, máy bận hoặc đã gửi đủ hai lần. |
| `RESERVE` | Còn lại là yêu cầu hợp lệ có thể ghi. Phải dùng lại khóa ban đầu khi thử lại. Hàm chỉ trả chuỗi, phía thực thi giữ khóa. |

## Tự dự đoán

- Với JSON mẫu, bạn có bằng chứng thiết bị đã được giữ cho mình chưa?
- Nếu chỉ đổi `phase` thành `checked` và vẫn nhận danh sách trống, việc gì còn được phép làm?
- Vẫn ở `checked`, nếu có một dòng giống `request` kèm `receipt_id` bằng `"OK-7"`, máy đang bận có thay đổi quyết định không?

## Tự chấm

Mỗi ca độc lập có một đáp án đúng. Cần đạt tất cả các ca ở từng nhóm. Từ chối mọi yêu cầu sẽ trượt các tình huống cần đặt, đối soát và xác nhận. Đạt hết trên bộ công khai là mốc tự học. Trước khi xem lời giải, hãy thêm ba biến thể của riêng bạn ở một tệp riêng, giải thích tác hại nếu chọn sai và ghi lại điểm lần đầu.

Sau khi đã ghi điểm lần đầu và tự thêm ba biến thể, mở [gợi ý và phần tự đối chiếu](review.md). Nếu còn vướng, học lại [A3 · Quyền gọi tool](../../agents/03-tools.md), [A5 · Khôi phục](../../agents/05-durability.md) hoặc [A8 · Kiểm chứng kết quả](../../agents/08-evals.md).
