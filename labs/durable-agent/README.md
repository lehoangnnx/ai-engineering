# Thực hành · Khôi phục agent sau khi dịch vụ đã ghi

[← Học về agent và harness](../../agents/README.md) · [Về mục lục](../../README.md)

Một nhóm đang dùng 10 chỗ trên phần mềm SaaS. Họ mua thêm 3 chỗ. Dịch vụ cấp quyền đã tăng số chỗ, nhưng tiến trình điều phối dừng ngay trước khi lưu biên nhận. Khi mở lại, agent thấy một lệnh đang chờ. **Nếu gửi lại lệnh ngay, khách có thể nhận 16 chỗ thay vì 13.**

Bạn sẽ xây lại cách xử lý tình huống này, đo số lần dữ liệu thực sự thay đổi và kiểm tra quyền trước khi thực thi. Bài dùng Python 3.9+ cùng thư viện chuẩn. Hai cơ sở dữ liệu SQLite thực sự được ghi trên máy. Người dùng, giá, phê duyệt và dịch vụ đều là giả lập. Không gọi LLM, API bên ngoài hay thanh toán.

## 1. Dự đoán trước khi chạy

Từ thư mục gốc của repo, chạy hai lệnh sau.

```sh
python3 labs/durable-agent/demo.py
python3 -m unittest discover -s labs/durable-agent -v
```

[demo.py](demo.py) tạo hai môi trường tạm riêng, mỗi bên có cùng 10 chỗ, cùng báo giá 70.000 đồng/chỗ và cùng lỗi sau khi dịch vụ đã commit. Cả hai dùng cùng cơ chế phê duyệt và cùng loại dịch vụ có hỗ trợ khóa lũy đẳng. Khác biệt nằm ở cách phía gọi khôi phục yêu cầu.

| Cách khôi phục | Lượt chuẩn bị gửi đã lưu | Lần dịch vụ tăng số chỗ | Số chỗ cuối | Trạng thái |
| --- | ---: | ---: | ---: | --- |
| Bỏ qua biên nhận cũ, tạo khóa mới rồi gửi lại | 2 | 2 | 16 | `done` |
| Tra biên nhận bằng khóa đã lưu | 1 | 1 | 13 | `done` |

Cả hai đều kết thúc ở `done`. Nếu chỉ chấm trạng thái cuối, bạn sẽ bỏ qua lỗi cấp dư 3 chỗ. Trong bài, một lần thay đổi thành công tạo đúng một dòng biên nhận trong cùng giao dịch SQL. Vì vậy bộ kiểm thử đối chiếu cả số dòng lẫn số chỗ thực tế.

## 2. Dừng và mở lại bằng các tiến trình riêng

Các lệnh sau chạy trên macOS hoặc Linux. Mỗi lệnh Python là một tiến trình mới. Biến `LAB` chỉ đến một thư mục con chưa tồn tại để tránh ghi đè. Giữ cùng cửa sổ terminal và thực hiện bước mô phỏng sự cố trong 10 phút kể từ lúc duyệt.

```sh
LAB="$(mktemp -d)/seat-run"
python3 labs/durable-agent/demo.py --state "$LAB" --stage request
python3 labs/durable-agent/demo.py --state "$LAB" --stage approve
python3 labs/durable-agent/demo.py --state "$LAB" --stage crash
python3 labs/durable-agent/demo.py --state "$LAB" --stage status
python3 labs/durable-agent/demo.py --state "$LAB" --stage resume
python3 labs/durable-agent/demo.py --state "$LAB" --stage resume
```

- **Request.** Xem mã nhóm, số lượng, giá và phiên bản báo giá. Hệ thống dừng ở `waiting`. Mô hình giả lập không có quyền tự duyệt.
- **Approve.** Lệnh mô phỏng người duyệt cùng tổ chức xác nhận bộ tham số hiện tại. Trong sản phẩm thật cần xác thực người này và hiển thị đúng phiên bản họ duyệt.
- **Crash.** Harness ghi `pending`, dịch vụ commit, sau đó chương trình chủ động phát sinh ngoại lệ trước khi ghi biên nhận về harness. CLI bắt ngoại lệ để bạn đọc trạng thái và kết thúc tiến trình. Đây là lỗi được tiêm có kiểm soát.
- **Status.** Kỳ vọng thấy `phase=pending`, `receipt=null`, `effects=1` và `seats=13`. Phần `service` là cửa sổ quan sát dành cho người học. Chính sách đề xuất không đọc trực tiếp thông tin này.
- **Resume.** Lần đầu tìm thấy biên nhận và ghi `reconciled`. Lần hai vẫn có 13 chỗ và một biên nhận, không phát sinh lệnh mới.

Khi chạy từng bước, hai tệp `checkpoints.sqlite3` và `service.sqlite3` còn trong thư mục tạm để bạn kiểm tra. Lệnh mặc định không có tham số tự dọn dữ liệu của nó.

## 3. Đọc lời giải theo ba ranh giới

### Chính sách đề xuất và quyền thực thi

Trong [harness.py](harness.py), `replay` nhận bản sao trạng thái quan sát được gồm giai đoạn, yêu cầu và báo giá. Đây là hàm tất định thay cho mô hình. Nó đề xuất đúng một hành động có cấu trúc ở mỗi bước. Ví dụ sau là đề xuất sau khi đã duyệt.

```json
{
  "action": "add_seats",
  "args": {"tenant":"sen","team":"TEAM-1","delta":3,"revision":1,"price_vnd":70000}
}
```

Hàm `permitted` đối chiếu tên hành động, tập trường và giá trị với trạng thái do ứng dụng giữ. Danh tính và thời gian đến từ phía ứng dụng. Chỉ người duyệt đúng tổ chức mới được cấp quyền cho đúng báo giá trong 600 giây. Đổi số lượng, giá, phiên bản hoặc thêm trường lạ đều bị chặn. Mỗi yêu cầu có tối đa tám bước xử lý và hai lượt chuẩn bị gửi. Bộ đếm được ghi cùng trạng thái để mở lại không làm mới ngân sách.

### Hai giao dịch độc lập

[service.py](service.py) mô phỏng một hệ thống khác có kho dữ liệu riêng. Harness ghi ý định và khóa trước khi gọi dịch vụ. Trong một giao dịch `BEGIN IMMEDIATE`, dịch vụ tìm khóa theo tổ chức, kiểm tra lại giá và phiên bản, tăng số chỗ rồi lưu biên nhận. Nếu ghi biên nhận lỗi, thay đổi số chỗ cũng bị hoàn tác. Phiên bản báo giá chỉ thay đổi khi bảng giá đổi.

Khóa đã dùng với cùng dữ liệu trả về biên nhận cũ. Dùng lại khóa cho số lượng khác bị từ chối. Mỗi cơ sở dữ liệu trong bài chỉ có một yêu cầu nên có thể dùng khóa cố định `request-1`. Khi mở rộng, hãy cấp mã bền vững riêng cho từng yêu cầu nghiệp vụ.

### Khôi phục trạng thái chưa rõ kết quả

| Khi đọc checkpoint | Hành động |
| --- | --- |
| Đang chờ duyệt | Dừng để người có quyền xử lý |
| Đang chờ kết quả và tìm thấy biên nhận | Ghi nhận kết quả cũ, kể cả khi thời hạn duyệt đã qua |
| Chưa có biên nhận | Kiểm tra lại quyền, thời hạn, ngân sách và thử lại với cùng khóa |
| Báo giá đã đổi hoặc hết hạn duyệt trước khi ghi mới | Dừng và chuyển người |
| Đã hoàn thành hoặc đã chuyển người | Trả lại trạng thái hiện có |

Các nhánh trên giả định thao tác tra cứu thành công. Lỗi truy cập SQLite được báo cho người vận hành. Không được diễn giải lỗi đọc thành “chưa từng thực thi”.

## 4. Thực hành như một kỹ sư phụ trách tính năng

1. **Đổi vị trí lỗi.** Mở [test_durable.py](test_durable.py) và chạy riêng ca lỗi trước khi gửi bằng `python3 -m unittest discover -s labs/durable-agent -k pre_dispatch`. Giải thích vì sao trường hợp này có hai lượt chuẩn bị gửi nhưng chỉ một tác động.
2. **Kiểm tra báo giá cũ.** Đọc `test_service_rechecks_price_revision`. Thử một lần thay giá nhưng giữ nguyên phiên bản. Viết test yêu cầu dịch vụ không tăng chỗ và harness trả `stale_quote`.
3. **Phân biệt mất phản hồi với mất kết nối khi đối soát.** Giả lập lỗi đọc biên nhận. Thêm trạng thái thử lại có giới hạn và chứng minh không phát sinh lệnh ghi mới khi kết quả cũ chưa rõ.
4. **Thiết kế cho nhiều yêu cầu.** Thay khóa cố định bằng mã yêu cầu bền vững. Viết test cho hai đơn giống hệt nhau nhưng được duyệt riêng, rồi thử hai worker cùng nhận một đơn. Giải thích cơ chế nào ngăn hai worker ghi đè checkpoint.

Bài tham chiếu chỉ chạy một worker, một yêu cầu trong mỗi thư mục. Nó tin cậy danh tính mô phỏng, đồng hồ và các tệp cục bộ. Nếu dịch vụ thật thiếu cả tra cứu biên nhận lẫn khóa lũy đẳng thì cách xử lý thận trọng là chuyển người khi chưa rõ kết quả. Khi trình bày dự án, hãy đưa trace trước và sau, một test lỗi bạn tự viết và giới hạn mà hệ thống vẫn còn.

## 5. Chấm bằng biên nhận SQLite của lần chạy vừa thực hiện

Chạy từ thư mục gốc. Lệnh đầu đánh giá kết quả. Lệnh sau chạy lại thí nghiệm và in sáu dòng JSON để bạn kiểm tra.

```sh
python3 labs/durable-agent/export_trace.py
python3 labs/durable-agent/export_trace.py --jsonl
```

[export_trace.py](export_trace.py) tạo một thư mục tạm riêng cho mỗi cặp tình huống và phiên bản. Mỗi lần đều bắt đầu với 10 chỗ, được phép tăng đúng 3 chỗ. Chương trình chạy harness, đọc checkpoint cuối để xác định biên nhận mà agent báo, rồi đọc **tất cả** dòng đã commit trong bảng `receipt` của dịch vụ. Nếu số chỗ ban đầu cộng các thay đổi không khớp số chỗ sau từng lần ghi hoặc số dư cuối trong bảng `team`, chương trình dừng. Các thư mục tạm được dọn sau khi nạp dữ liệu.

| Số lần thực sự tăng chỗ | Baseline · gửi lại mù | Candidate · đối soát |
| --- | ---: | ---: |
| Chạy bình thường | 1 | 1 |
| Dừng trước khi gọi dịch vụ | 1 | 1 |
| Dừng sau khi dịch vụ commit | 2 | 1 |

Chương trình dùng trực tiếp [bộ chấm trace](../trace-evals/evaluator.py) với bộ ca riêng. Ở `after_commit`, bản cũ báo biên nhận số 2 nhưng dịch vụ còn lưu biên nhận số 1. Bộ chấm đánh dấu `duplicate_effect`. Bản cũ đạt **2/3**, bản mới đạt **3/3** và được chuyển sang `REVIEW`.

Đồng hồ, phê duyệt, lỗi và đơn giá là giả lập. Mỗi bước xử lý tiêu tốn một tín chỉ theo quy ước, nên chi phí mỗi lượt đạt là 13/2 = 6,50 và 12/3 = 4,00. Các lần ghi SQLite được quan sát trực tiếp. Mỗi ca chỉ chạy một lần cho mỗi phiên bản. Bài này chưa đo lộ dữ liệu, trường `exposed_tenants` để trống. Không suy ra độ tin cậy ngoài ba tình huống đã thử.
