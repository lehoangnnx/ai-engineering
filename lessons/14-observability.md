# 14 · Quan sát chất lượng, độ trễ và chi phí

[← Mục lục](../README.md)

**Mục tiêu.** Đọc được trace, đặt mục tiêu dịch vụ và biết tính chi phí trên mỗi tác vụ có kết quả đúng.

Người dùng báo trợ lý trả lời chậm. Độ trễ trung bình của API mô hình vẫn là 700 ms. Có thể lỗi xảy ra trước khi gọi mô hình, giữa hai lần thử hoặc sau khi sinh xong. **Bắt đầu từ một yêu cầu của người dùng**, rồi tìm các thao tác góp phần vào thời gian chờ.

## 1. Đọc một trace

Một **trace** mô tả hành trình của một yêu cầu qua các thành phần. Mỗi **span** ghi một thao tác có thời điểm bắt đầu, kết thúc, trạng thái và thuộc tính. Trace ID nối chúng lại. Khi chuyển việc qua hàng đợi, truyền ngữ cảnh truy vết theo thông điệp. Với tác vụ xử lý nhiều thông điệp cùng lúc, có thể dùng liên kết span để giữ quan hệ với từng nguồn.

Một lần chạy giả lập có các mốc tính từ lúc nhận yêu cầu.

| Thao tác | Bắt đầu | Kết thúc | Thời lượng |
| --- | ---: | ---: | ---: |
| Kiểm tra quyền | 0 ms | 20 ms | 20 ms |
| Tìm theo từ khóa | 20 ms | 110 ms | 90 ms |
| Tìm theo vector | 20 ms | 320 ms | 300 ms |
| Hợp nhất kết quả | 320 ms | 350 ms | 30 ms |
| Sinh câu trả lời | 350 ms | 1.050 ms | 700 ms |
| Kiểm tra trích dẫn | 1.050 ms | 1.100 ms | 50 ms |

Hai nhánh tìm kiếm chạy song song. Cộng mọi thời lượng ra 1.190 ms sẽ tính trùng 90 ms. Đường găng dài 1.100 ms. Tối ưu tìm từ khóa còn 10 ms không giúp giảm tổng thời gian trong ví dụ này. Giảm tìm vector còn 180 ms giúp tiết kiệm 120 ms, nếu các bước khác giữ nguyên.

Đối với streaming, ghi riêng thời gian đến token đầu tiên (TTFT) và đến khi hoàn thành. Người dùng có thể thấy chữ đầu tiên rất nhanh nhưng vẫn chờ lâu mới có câu trả lời dùng được.

## 2. Chọn dữ liệu cần thu

- **Metrics** là số liệu tổng hợp để phát hiện xu hướng. Đếm yêu cầu theo kết quả cuối, số lần gọi model theo trạng thái, số token và chiều dài hàng đợi. Dùng histogram cho độ trễ và đặt biên bucket ngay tại ngưỡng cần theo dõi.
- **Trace** dùng để điều tra vì sao một lần chạy đặc biệt chậm hoặc tốn kém. Ghi phiên bản dịch vụ, phiên bản prompt, số tài liệu được truy xuất và nguyên nhân dùng phương án dự phòng.
- **Log** ghi sự kiện rời rạc, ví dụ `citation_rejected` kèm mã nguyên nhân và trace ID. Tránh ghi nguyên câu hỏi, tài liệu nội bộ hoặc thông tin xác thực.

Một chuỗi số liệu mới có thể xuất hiện cho mỗi tổ hợp nhãn. Bốn route × ba trạng thái × hai nhóm model tạo tối đa 24 tổ hợp cho một bộ đếm. Thêm 10.000 user ID có thể nâng trần lên 240.000. Dùng nhãn có tập giá trị hữu hạn, giữ định danh điều tra ở nơi có quyền truy cập và thời gian lưu phù hợp.

## 3. Đặt mục tiêu dịch vụ

**SLI** là đại lượng đo mức phục vụ. **SLO** là mục tiêu cho đại lượng đó trong một khoảng thời gian. Ví dụ minh họa cho endpoint trả lời ngắn trong 30 ngày gần nhất.

> Ít nhất 99,5% yêu cầu hợp lệ nhận phản hồi đúng schema trong 2 giây, kể cả phản hồi từ chối đúng định dạng.

Mẫu số tính theo yêu cầu gốc. Timeout và lỗi nội bộ vẫn được tính. Đếm các lần retry ở bảng khác. Mục tiêu này đo khả năng phục vụ, chưa đo độ đúng ngữ nghĩa. Báo cáo kèm độ chính xác của trích dẫn, tỷ lệ từ chối sai và số câu được trả lời đúng trên mẫu đã chấm. Nếu từ chối mọi câu, hệ thống có thể đạt SLO thời gian nhưng thất bại về chất lượng.

Với 200.000 yêu cầu, ngân sách lỗi là 1.000 yêu cầu. Nếu đã có 650 lần lỗi hoặc chậm, còn 350 tại thời điểm tính. Trong cửa sổ trượt, cả tử số và mẫu số có thể thay đổi.

## 4. Cảnh báo theo tốc độ tiêu hao ngân sách lỗi

**Burn rate** bằng tỷ lệ sự kiện xấu chia cho tỷ lệ xấu cho phép. Mục tiêu 99,5% cho phép 0,5% xấu. Quan sát 8% xấu tương ứng 16 lần tốc độ dự kiến. Nếu lưu lượng đều và tỷ lệ này kéo dài, toàn bộ ngân sách 30 ngày sẽ hết trong khoảng 45 giờ.

Ví dụ sau dùng hai cửa sổ kết thúc cùng lúc. Cửa sổ dài xác nhận mức độ nghiêm trọng, cửa sổ ngắn kiểm tra sự cố còn tiếp diễn. Ngưỡng 14,4 lần lấy từ ví dụ của Google SRE cho mục tiêu 30 ngày. Điều chỉnh theo mức độ rủi ro và lưu lượng thực tế.

```python
from fractions import Fraction


def burn_rate(bad, total):
    if not 0 <= bad <= total:
        raise ValueError("Số liệu không hợp lệ")
    if total == 0:
        return None
    return Fraction(bad, total) / Fraction(5, 1000)


def should_page(hour, five_minutes):
    rates = [burn_rate(*hour), burn_rate(*five_minutes)]
    if None in rates:
        return None
    return min(rates) > Fraction(144, 10)


assert should_page((800, 10000), (80, 1000)) is True
assert should_page((800, 10000), (2, 1000)) is False
assert should_page((800, 10000), (0, 0)) is None
print(float(burn_rate(800, 10000)))
```

Không có dữ liệu là trạng thái riêng. Kiểm tra tín hiệu giám sát và lưu lượng bằng phép thử chủ động. Với lưu lượng thấp, một lỗi đơn lẻ dễ làm tỷ lệ nhảy vọt. Xem cả số sự kiện, tác động và đường phục hồi trước khi gọi người trực.

## 5. Tính chi phí cho một tác vụ thành công

Giả sử đơn giá minh họa là 1 USD trên một triệu token vào và 4 USD trên một triệu token ra. Mỗi lần gọi có 1.500 token vào và 250 token ra, hết 0,0025 USD. Có 100 yêu cầu, 20 lần gọi bổ sung và 90 tác vụ đạt tiêu chí chất lượng.

- Tổng chi phí sinh văn bản là 120 × 0,0025 = 0,30 USD.
- Chi phí trên một tác vụ đạt yêu cầu xấp xỉ 0,00333 USD.
- Nếu cần chi phí toàn hệ thống, cộng phí embedding, rerank, hạ tầng và thời gian kiểm duyệt trên cùng kỳ.

Chạy lại cùng bộ đầu vào khi so sánh hai mô hình. Ghi rõ token cache, retry và cách chấm thành công. Gộp các bucket trước khi tính p95 toàn dịch vụ. Trung bình p95 từng máy không cho p95 của người dùng.

## Bài tập

Trong một giờ, 400/5.000 yêu cầu xấu. Năm phút gần nhất, 1/500 yêu cầu xấu. Có cần gọi người trực theo luật trên? Nếu đúng lúc đó độ chính xác trích dẫn giảm mạnh, bạn kiểm tra điều gì?

<details>
<summary>Xem lời giải</summary>

Hai tốc độ là 16 và 0,4. Luật này không gọi người trực. Điều tra chất lượng riêng bằng cách lấy mẫu theo phiên bản index và prompt, đối chiếu top-k với tài liệu đúng, sau đó kiểm tra khâu sinh và kiểm tra trích dẫn. Một cảnh báo chất lượng nghiêm trọng có thể yêu cầu dừng phát hành dù SLO thời gian vẫn đạt.

</details>

**Đạt khi** bạn vẽ được đường găng của một trace, nêu mẫu số từng chỉ số, tính được ngân sách lỗi và chỉ ra hành động cụ thể khi cảnh báo xảy ra.

## Đọc tiếp

- [OpenTelemetry – Traces và spans](https://opentelemetry.io/docs/concepts/signals/traces/)
- [Prometheus – Đặt tên metric và chọn nhãn](https://prometheus.io/docs/practices/naming/)
- [Google SRE – Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)
- [Google SRE – Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)

<!-- nav -->

---

[← Bài 13](13-mlops.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 15 →](15-safety.md)
