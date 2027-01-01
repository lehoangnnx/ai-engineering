# Buổi 4 · Có nên mở tính năng cho khách đầu tiên?

[Đề bài](README.md) · [Buổi 3](harness.md) · [Dữ liệu](shadow.csv) · [Cách tính](shadow.py)

Bạn tham dự buổi duyệt phát hành. Đội sản phẩm báo “đúng hơn 90% và tiết kiệm 45 phút”. Trưởng nhóm bán hàng phản đối vì một khách phải làm lại nhiều hơn trước. Cả hai đều đang nhìn cùng một bảng.

## 1. Viết quy tắc trước khi xem báo cáo

Đây là dữ liệu **mô phỏng** một đợt chạy song song. Mỗi dòng là một yêu cầu độc lập về mã định danh. Nhiều dòng có thể thuộc cùng tài khoản. `minutes_before` và `minutes_after` là hai ước lượng thời gian xử lý cùng việc theo cách cũ và mới, kể cả sửa lỗi. `correct` là kết quả đã chấm, `critical` đánh dấu lỗi nghiêm trọng. `credits` là đơn vị giả lập. Dữ liệu này không sinh từ `demo.py` hay từ lần chạy Ollama.

Nhóm giả định chỉ xem xét thử nghiệm giới hạn khi đúng ít nhất 90%, không có lỗi nghiêm trọng, p95 không quá 3.000 ms và không tài khoản nào tốn thêm tổng thời gian. Đây là thỏa thuận của bài. Khi làm thật, thương lượng ngân sách lỗi và thời gian theo từng loại thao tác với chủ quy trình.

Trước khi chạy, viết dự đoán cho A, B và C. Tính tỷ lệ đúng nếu chọn ngẫu nhiên một yêu cầu và nếu chọn đều một tài khoản rồi lấy một yêu cầu của tài khoản ấy.

```sh
python3 -B projects/quotes/shadow.py
```

<details>
<summary>Đối chiếu quyết định trong buổi duyệt</summary>

| Tài khoản | Đúng | Phút cũ | Phút mới | Phút tiết kiệm |
|---|---|---|---|---|
| A | 8/8 | 64 | 20 | 44 |
| B | 2/2 | 16 | 10 | 6 |
| C | 1/2 | 16 | 21 | −5 |

11/12 yêu cầu đúng, khoảng 91,7%. Bình quân đều theo tài khoản là 83,3%. Tổng 45 credits cho 11 yêu cầu đúng, tức khoảng 4,09 mỗi yêu cầu đúng, gồm cả chi phí ca sai. Nếu không có ca đúng thì tỷ số này không xác định.

Với cách lấy thứ hạng gần trên, `ceil(0,95 × 12) = 12`, nên p95 chính là giá trị lớn nhất 7.500 ms. Đừng kết luận về độ trễ dài hạn từ 12 dòng. Bản ghi 11 vừa có lỗi nghiêm trọng, vừa chậm, vừa làm tài khoản C mất thêm thời gian. Quyết định **HOLD** do ba điều kiện. Bảng chưa cho biết chúng có cùng nguyên nhân hay không.

</details>

## 2. Tái hiện trước khi sửa

Tạo một bản sao dữ liệu trong bộ nhớ. Giả sử chỉ cải thiện tốc độ dòng 11. Lần sau giả sử sửa đúng nội dung và thời gian. Các thay đổi dưới đây là phân tích giả định, không được ghi đè dữ liệu đánh giá gốc.

```sh
cd projects/quotes
python3 -B - <<'PY'
from shadow import load, score
rows = load()
bad = next(r for r in rows if r['id'] == '11')
bad['latency_ms'] = 2000
print(score(rows)['alerts'])
bad.update(correct=1, critical=0, minutes_after=6)
print(score(rows)['decision'])
PY
cd ../..
```

Kết quả đầu còn `critical` và `rework`. Kết quả sau là `REVIEW_FOR_PILOT`. Thử nghiệm này chỉ cho biết quy tắc hành xử thế nào. Khi có phiên bản mới phải chạy lại với dữ liệu và nhãn độc lập, ghi cả trường hợp bị bỏ lỡ.

**Dữ liệu điều tra đang thiếu gì?** Đề nghị đội vận hành thu các trường dưới đây trước khi suy đoán lỗi do model. Giới hạn quyền xem và thời gian lưu. Tránh lưu toàn văn email hay thông tin nhận dạng trực tiếp trong trace.

| Nhóm | Dữ kiện | Câu hỏi cần trả lời |
|---|---|---|
| Định tuyến | Mã tương quan, phiên bản quy trình, loại đầu vào, số lượt | Yêu cầu đi nhánh nào, có bị lặp không? |
| Trích xuất | Phiên bản model và prompt, kết quả kiểm tra từng trường | Nhầm số, đơn vị hay đối tượng? |
| Truy xuất | Snapshot, phiên bản nguồn, kết quả kiểm tra quyền, lý do dừng | Có tìm đúng ngoại lệ và đúng phạm vi? |
| Giao dịch | Phiên bản duyệt, trạng thái giao dịch, khóa thao tác đã ẩn danh, biên nhận | Sai ở khâu lập nháp, ghi hay giao ra ngoài? |
| Độ trễ | Chờ hàng đợi, thời gian từng tool, thời gian người sửa | Nút thắt nằm ở đâu? |

Thực hành [đọc trace có nhánh chạy song song](../../lessons/14-observability.md#bao-gia). Sau đó viết truy vấn tìm tất cả yêu cầu cùng phiên bản nguồn với ca hỏng. Nếu chưa có snapshot và nhãn, ghi rõ chưa thể xác định phạm vi.

## 3. Diễn tập sự cố sau khi đã cho thử

Giả sử đội hỗ trợ nhận hai phản ánh liên tiếp về báo giá gửi nhầm phiên bản. Dưới đây là phương án diễn tập, không phải diễn biến của dòng 11.

1. **Trực vận hành** dừng đường gửi và giữ hàng đợi, chuyển về duyệt tay. Lưu mã phiên bản và mốc thời gian. Phân biệt bản nháp, đã ghi, đang chờ và đã có biên nhận.
2. **Kỹ sư dữ liệu** đối chiếu phiên bản có hiệu lực với bản ghi lúc duyệt. **Backend** xác minh idempotency key và kiểm tra các lượt retry. Nếu chưa biết bên ngoài đã nhận hay chưa, tra biên nhận trước khi gửi lại.
3. **Chủ quy trình** xác nhận khách bị ảnh hưởng và phương án sửa sai. Đổi model về bản cũ không thu hồi được thư đã gửi. Việc đính chính phải có người có quyền phê duyệt.
4. **Kỹ sư phụ trách phát hành** quay lại cấu hình tương thích, giữ chính sách thu hồi mới nhất. Chạy lại ca hỏng, ca lân cận và ca đối chứng. Đưa bản sửa vào chế độ chỉ đọc trước.
5. **Người duyệt** so với đối chứng cùng thời gian, cùng nhóm khách. Chỉ bật tạo nháp cho nhóm tình nguyện khi đã đủ bằng chứng. Mở quyền gửi là quyết định khác. [Google SRE](https://sre.google/workbook/canarying-releases/) giải thích cách chọn đối chứng khi triển khai giới hạn.

## 4. Bài cuối · Chuyển sang một ngành khác

Chọn một việc chưa có trong dữ liệu mẫu. Gợi ý là điều phối lịch bảo trì máy. Mã thiết bị có thể giống SKU nhưng giờ trống thay đổi ngay khi một người khác đặt lịch. Hãy tìm chỗ phép tương tự bị phá vỡ.

| Phần giao nộp | Tiêu chuẩn để người khác kiểm tra |
|---|---|
| README và quyết định sản phẩm | Ai đang mất thời gian, cách đo trước và sau, phần nào không cần model |
| Mã và dữ liệu giả | Một lệnh chạy lại, hai ca hợp lệ, hai ca phải dừng và một ca tranh chấp |
| Bảng đo | Đối chứng, thay đổi duy nhất, kết quả từng ca, chi phí, phân nhóm và giới hạn |
| Bản ghi sự cố | Thời điểm ngắt, trạng thái bên ngoài, lần thử lại, cách bù khi đã có hiệu ứng |
| Quyết định | Giữ hay mở tính năng, người phê duyệt, ngưỡng dừng và phần chưa kiểm chứng |

**Tự chấm** mỗi hàng 0 nếu thiếu, 1 nếu có mô tả, 2 nếu người khác tái hiện hoặc kiểm chứng được. Mục tiêu học tập là ít nhất 8/10. Nếu còn đọc sai quyền hoặc ghi trùng, chưa đạt dù tổng cao. Quyết định giữ tính năng ở chế độ thử nghiệm có thể là một bài làm xuất sắc.

[40 tình huống để tự phỏng vấn](cases.md) · [Dự án portfolio](../portfolio.md) · [Đối chiếu với công việc trong ngành](../../research/industry.md)
