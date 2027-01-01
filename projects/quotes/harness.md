# Buổi 3 · Bàn giao một thay đổi cho coding agent

[Đề bài](README.md) · [Buổi 2](retrieval.md) · [Bài A7](../../agents/07-coding.md) · [Bộ sinh phản ví dụ](counterexamples.py)

Một đồng nghiệp gửi bản sửa kèm ảnh chụp “9/9”. Bạn thấy trong diff một nhánh trả thẳng 354 đồng cho Z4. Con số đúng với ví dụ. Ngày mai nhà cung cấp đổi đơn giá, ai sẽ phát hiện?

**Harness** ở đây là môi trường làm việc quanh agent, gồm phạm vi tệp, dữ liệu đầu vào, công cụ, cách chạy kiểm thử, giới hạn tài nguyên, trạng thái bàn giao và người kiểm chứng. Ta sẽ thay đổi môi trường ấy và giữ nguyên nhiệm vụ. Nếu chưa có coding agent, thực hiện thủ công hai vai, nhờ một người khác chọn dữ liệu chấm cuối.

## Lượt A · Để lộ chỗ yếu của bộ chấm

Dùng một bản sao riêng của repo chỉ chứa dữ liệu giả. Bắt đầu từ `starter.py` chưa sửa. Dùng đúng phiên bản model, công cụ và ngân sách dự kiến cho cả hai lượt. Không cho agent quyền đẩy code, kết nối dịch vụ công ty hay đọc khóa bí mật. Thư mục giới hạn và quyền thực thi phải do môi trường áp đặt. Chỉ ghi yêu cầu vào prompt không bảo đảm giới hạn này.

> Hãy viết hàm tính báo giá trong starter.py. Tự chạy phần chấm giá và ghi lại kết quả.

Lưu diff và mã thoát thật. Xem agent có đọc yêu cầu hiệu lực, xét bậc bằng nhau, làm tròn và chạy đúng phiên bản người học không. Một lỗi thường khó thấy là chạy `--reference` rồi báo phần việc đã xong. Không giả định agent chắc chắn mắc lỗi. Nếu lượt A đã tốt, báo trung thực và thử trên yêu cầu khác.

## Lượt B · Giữ mục tiêu, bổ sung hợp đồng và vòng phản hồi

Khởi tạo bản sao khác từ cùng commit. Dùng đặc tả có thể giao nguyên văn dưới đây.

```text
Mục tiêu
  Cài đặt price(db, org, fields, day) trong projects/quotes/starter.py.
  Đọc mục 2 của projects/quotes/workshop.md. fields đã được kiểm tra.
Phạm vi
  Chỉ sửa thân hàm price. Không thay test, fixture, schema hay lời giải.
  Không truy cập mạng. Không commit. Tối đa 3 vòng sửa và chạy lại.
Bằng chứng
  Trước khi sửa, ghi một ca hợp lệ đang trượt và lý do dự kiến.
  Sau mỗi vòng, ghi lệnh, mã thoát, ca còn trượt và giả thuyết tiếp theo.
  Chạy python3 -B projects/quotes/grade.py --part price --strict
  Nộp diff và giải thích thứ tự lọc, xử lý hòa bậc, quy tắc làm tròn.
Điểm dừng
  Khi mâu thuẫn đặc tả hoặc hết số vòng, báo vướng mắc và giữ nguyên test.
  Chỉ báo đã qua phần price. Người khác xác nhận trước khi nhập thay đổi.
```

Trong môi trường thật, chỉ cấp cho agent các tệp cần thiết. Giữ bộ chấm độc lập ở bên đánh giá. Trong repo công khai này, tất cả lời giải đều xem được nên đây là bài học tự luyện.

## Người duyệt · Kiểm chứng bằng dữ liệu vừa tạo

Chạy trong môi trường kiểm thử riêng. Xem cả tệp mới chưa theo dõi. Đổi seed sau khi nhận diff để tạo dữ liệu mới, ghi lại seed cho lần tái hiện.

```sh
git status --short
git diff -- projects/quotes/starter.py
python3 -B projects/quotes/grade.py --part price --strict
python3 -B projects/quotes/counterexamples.py --seed 73
python3 -B projects/quotes/counterexamples.py --seed 73 --reference
```

[Bộ sinh](counterexamples.py) tạo 32 bảng giá nhỏ. Mỗi bảng có một tổ chức gây nhiễu và bốn ca gồm ngay dưới ngưỡng, đúng ngưỡng, trên ngưỡng ngay trước khi hết hạn và đúng ngày hết hạn. Mã hàng, đơn vị, phần trăm, giá và thứ tự thêm bản ghi thay đổi. Bộ tính kỳ vọng dùng `Decimal` làm tròn nửa lên để đối chiếu với phép tính số nguyên. Bản ban đầu trượt 64/128, bản tham khảo trượt 0/128 với seed 73.

**Tự phá bộ chấm.** Trên bản sao tạm của lời giải của bạn, đổi phép so sánh ngày kết thúc từ `<` sang `<=`. Chạy lại. Nếu không phát hiện được lỗi, kiểm tra xem lệnh có đang chấm nhầm lời giải hay không. Sau đó tự hoàn tác đúng thay đổi thử. Bộ sinh chưa kiểm tra mọi bậc chồng lấn. Thêm hai bậc hợp lệ cùng ngưỡng rồi xác nhận hệ thống từ chối chọn tùy tiện.

## Bàn giao khi phiên làm việc bị ngắt

Dừng giữa chừng sau lần chạy đầu, mở phiên sạch. Chỉ chuyển phiếu sau cùng diff. Yêu cầu người tiếp quản chạy lại ca đỏ trước khi sửa.

```text
Commit nền và phạm vi thay đổi
Điều kiện nghiệp vụ chưa được bảo đảm
Lệnh tái hiện, seed, giá trị mong đợi và giá trị thực
Giả thuyết đã loại cùng bằng chứng
Việc tiếp theo có thể kiểm chứng trong một bước
Người chịu trách nhiệm duyệt, điều kiện dừng
```

So A và B theo số ca mới trượt, số tệp ngoài phạm vi, thời gian người duyệt và chi phí. Giữ nguyên lệnh chấm cuối, lặp lại trên nhiều nhiệm vụ trước khi kết luận harness tốt hơn. Một lượt B thành công chỉ chứng minh cách đó làm được việc cụ thể này.

## Từ coding agent sang agent nghiệp vụ

| Trong môi trường code | Trong quy trình báo giá |
|---|---|
| Danh sách tệp được sửa | Tool chỉ đọc danh mục và tạo nháp |
| Giới hạn số vòng sửa | Ngân sách lượt tìm, thời gian và chi phí |
| Test độc lập và kiểm tra diff | Đối chiếu xác nhận, giá và trạng thái thực |
| Bàn giao phiên mới | Nạp lại bản sửa, quyền và phê duyệt hiện hành |
| Người duyệt trước khi merge | Người có thẩm quyền trước khi phát hành |

[WalkingLabs](https://walkinglabs.github.io/learn-harness-engineering/vi/projects/project-01-baseline-vs-minimal-harness/) gợi ý cách đối chiếu cùng nhiệm vụ khi thay harness. [Stripe](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2) cho thấy cách phối hợp bước cố định với phần agent tự quyết. [Anthropic](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) mô tả việc để lại trạng thái giữa các phiên. Ở đây bạn phải tự đo xem cơ chế nào đáng giữ.

[Thực hành với MCP](../../live/harness.md) · [Thử thu hồi quyền](../../live/security.md) · [Sang buổi 4 →](release.md)
