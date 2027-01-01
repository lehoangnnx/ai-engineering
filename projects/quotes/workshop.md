# Buổi 1 · Từ đề nghị của model đến một giao dịch có thể kiểm tra

[Đề bài](README.md) · [Tệp để làm](starter.py) · [Bộ kiểm tra](grade.py)

Trước khi mở lời giải, tạo nhánh riêng trên bản sao của bạn. Chỉ sửa `projects/quotes/starter.py`. Mọi lệnh chạy từ gốc repo. Tệp này đã nhập sẵn `writer` để quản lý giao dịch.

```sh
git switch -c practice/quote-desk
python3 -B projects/quotes/grade.py
```

Bản ban đầu qua 16/31 kiểm tra. Hàm luôn trả về “cần xem lại” vẫn được điểm ở những ca đáng lẽ phải dừng. Hãy tìm một ca hợp lệ bị bỏ lỡ trong từng nhóm trước khi viết code.

## 1. Ai có quyền khẳng định điều gì?

| Dữ liệu | Nguồn chịu trách nhiệm | Lỗi cần chặn |
|---|---|---|
| Mã, số lượng, đơn vị đề nghị | Parser hoặc LLM đọc thư | Lẫn số cũ, thiếu trường, sai kiểu |
| Tổ chức, quyền thao tác | Dịch vụ xác thực và phân quyền | Client tự thêm `org` hoặc tự bật quyền |
| Khách, dòng hàng chốt, ID yêu cầu | Người xử lý xác nhận trên hồ sơ | Lấy đầu ra model làm bằng chứng cho chính nó |
| Bậc, giá và hiệu lực | Hệ thống giá của tài chính | Tài liệu cũ có nội dung rất giống |
| Quyết định duyệt | Chủ thể có thẩm quyền | Bản nháp đổi sau duyệt |

**Nhiệm vụ 1.** Hàm `parse(proposal)` chỉ nhận dict có đúng ba khóa. `sku` là chuỗi có ký tự ngoài khoảng trắng, giữ nguyên chữ hoa thường. `qty` là số nguyên từ 1 đến 10.000, loại bool, chuỗi số và số thực. `unit` thuộc `box` hoặc `piece`. Trả tuple theo thứ tự trên, còn sai thì trả `None`. Hãy thử `True`, `"120"` và mã chưa từng thấy.

```sh
python3 -B projects/quotes/grade.py --part parse --strict
```

Đích là 9/9. Bây giờ đổi số thành 12. Cấu trúc vẫn đúng. Muốn phát hiện nhầm ý khách phải đối chiếu với dữ kiện độc lập, ví dụ nhân viên xem lại dòng chốt trên thư gốc.

## 2. Giá có hiệu lực tại thời điểm nào?

Đọc schema `rates(org, sku, unit, minimum, start, end, version, price, pct)`. Dùng ngày ISO hợp lệ do host cung cấp. `start` tính cả ngày đầu, `end` loại ngày cuối. Giá nguyên đồng dương, phần trăm nguyên từ 0 đến 100 đã được hệ thống nguồn kiểm tra.

**Nhiệm vụ 2.** `price(db, org, fields, day)` nhận tuple hợp lệ từ bước 1. Lọc đúng tổ chức, SKU, đơn vị, thời gian và số lượng tối thiểu. Lấy bậc có `minimum` cao nhất. Trả `(version, total)`. Thiếu kết quả hoặc có hai bậc cao nhất cùng ngưỡng thì trả `None` để tài chính đối soát.

Thử tự viết truy vấn có tham số trước khi mở gợi ý. Không lấy phiên bản lớn nhất theo tên. Phiên bản là định danh, không có ý nghĩa ưu tiên.

<details>
<summary>Vì sao lấy hai dòng? Làm tròn ở đâu?</summary>

```sql
SELECT version, minimum, price, pct
FROM rates
WHERE org = ? AND sku = ? AND unit = ?
  AND start <= ? AND ? < end AND minimum <= ?
ORDER BY minimum DESC LIMIT 2
```

Truyền lần lượt tổ chức, mã, đơn vị, ngày hai lần rồi số lượng. Nếu hai dòng có cùng ngưỡng thì thứ tự vật lý trong cơ sở dữ liệu không được quyết định giá.

Bảy chiếc, mỗi chiếc 101 đồng, giảm 50%. Làm tròn từng chiếc sẽ thành 51 × 7 = 357 đồng. Quy tắc của bài là làm tròn một lần cho cả dòng, nửa đồng làm tròn lên, được 354 đồng. Với số không âm, lấy `(qty * price * (100 - pct) + 50) // 100`. Thỏa thuận khác cần cách xử lý khác.

</details>

```sh
python3 -B projects/quotes/grade.py --part price --strict
```

Đích là 9/9. Thêm một SKU khác vào cơ sở dữ liệu thử. Nếu phải sửa logic chọn giá để hỗ trợ mã mới thì cần xem lại thiết kế.

## 3. Chỉ ghi khi điều kiện còn đúng

**Nhiệm vụ 3.** `confirmed` là tuple do host cung cấp, theo thứ tự `org, request, customer, sku, qty, unit`. Mở [schema và fixture](desk.py) để xem bảng. Thực hiện theo thứ tự sau.

1. Nếu `allowed` không phải chính xác `True`, trả `denied`, kể cả khi bên gọi chỉ muốn lấy lại kết quả. Sai định dạng đề nghị hoặc không khớp ba trường đã chốt thì trả `clarify`.
2. Mở `with writer(db):`. Đọc `quotes` theo khóa `(org, request)`. Nếu đã ghi và sáu trường đầu khớp, trả `replay`. Khác nội dung trả `conflict`. Đừng tính lại một giao dịch đã xong theo bảng giá hôm nay.
3. Với yêu cầu mới, tính giá trong giao dịch. Dòng `approvals` phải khớp sáu trường, phiên bản, tổng tiền và `active=1`. Thiếu giá, thiếu duyệt hay bất kỳ khác biệt nào đều trả `review`.
4. Ghi tám trường vào `quotes`. Nếu `fault == 'before'`, ném `TimeoutError` ngay lúc này để thử rollback. Nếu không, ghi `(org, request, 'pending')` vào `outbox` trong cùng giao dịch.
5. Ra khỏi khối giao dịch mới mô phỏng `fault == 'after'` bằng `TimeoutError`. Bình thường trả `created`. Không bắt rồi nuốt lỗi bên trong khối.

```sh
python3 -B projects/quotes/grade.py --part issue --strict
python3 -B projects/quotes/grade.py --strict
python3 -B projects/quotes/grade.py --reference --strict
python3 -B -m unittest discover -s projects/quotes -v
```

Lệnh đầu chấm 13 tình huống, lệnh hai chấm cả ba hàm của bạn. Hai lệnh cuối chỉ kiểm tra **bản tham khảo**. Bộ chấm người học chạy hai luồng có kết nối riêng, bộ unittest còn chạy hai tiến trình với một file SQLite chung. Mỗi lần thử dùng dữ liệu mới.

| Điểm dừng | Ngay sau lỗi, báo giá / outbox | Thử lại nguyên yêu cầu | Cuối cùng |
|---|---|---|---|
| Trước commit | 0 / 0 | `created` | 1 / 1 |
| Sau commit | 1 / 1 | `replay` | 1 / 1 |
| Đổi khách trước lần ghi | 0 / 0 | `review` nếu chưa duyệt lại | 0 / 0 |

## 4. Điểm gãy khi chuyển sang hệ thống thật

SQLite dùng `BEGIN IMMEDIATE` để tuần tự hóa các lượt ghi. PostgreSQL có nhiều writer. Không thể chỉ chép hai câu SELECT và INSERT rồi giả định chúng có cùng hành vi. Với PostgreSQL, thử đặt khóa duy nhất theo phạm vi nghiệp vụ, xử lý tranh chấp khi insert, đọc lại bản đã thắng và so nội dung. Đồng thời quản lý phiên bản hoặc khóa dòng phê duyệt để không bỏ qua lần thu hồi song song. [Đọc cơ chế cô lập giao dịch](https://www.postgresql.org/docs/current/transaction-iso.html).

Nếu bảng giá và phê duyệt nằm ở hai dịch vụ khác nhau, giao dịch cục bộ không thể khóa cả hai. Một thiết kế có thể thử là để dịch vụ có thẩm quyền xác nhận phiên bản và phát hành trong cùng ranh giới. Gọi model trước giao dịch, tránh giữ khóa trong khi chờ mạng. Với dịch vụ gửi thư ngoài, xem [bài W1](../../deep/workflows.md#bao-gia) và [W2](../../deep/workflows-lab.md#bao-gia).

**Bàn giao.** Chụp đầu ra một test đỏ và một test xanh. Giải thích tại sao đơn đổi giá phải duyệt lại trong khi yêu cầu lặp đã hoàn tất vẫn nhận kết quả cũ. [Sang buổi 2 →](retrieval.md)
