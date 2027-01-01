# 14 · Quan sát chất lượng, độ trễ và chi phí

**14/40** · [← 13](13-mlops.md) · [Mục lục](../practice/map.md#chang-3) · [15 →](15-safety.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Chín giây nằm ở đâu?](#bao-gia)

**Mục tiêu.** Đọc được trace, đặt mục tiêu dịch vụ và biết tính chi phí trên mỗi tác vụ có kết quả đúng.

Người dùng báo trợ lý trả lời chậm. Độ trễ trung bình của API mô hình vẫn là 700 ms. Có thể lỗi xảy ra trước khi gọi mô hình, giữa hai lần thử hoặc sau khi sinh xong. **Bắt đầu từ một yêu cầu của người dùng**, rồi tìm các thao tác góp phần vào thời gian chờ.

## 1. Đọc một trace

Một **trace** ghi lại hành trình của yêu cầu qua các thành phần. Mỗi thao tác trong hành trình này được biểu diễn bằng một **span**, gồm thời điểm bắt đầu, kết thúc, trạng thái và các thuộc tính liên quan. Các span của cùng một yêu cầu có chung mã truy vết (trace ID). Khi chuyển việc qua hàng đợi, truyền ngữ cảnh truy vết theo thông điệp. Với tác vụ xử lý nhiều thông điệp cùng lúc, có thể dùng liên kết span để giữ quan hệ với từng nguồn.

Một lần chạy giả lập có các mốc tính từ lúc nhận yêu cầu.

| Thao tác | Bắt đầu | Kết thúc | Thời lượng |
| --- | ---: | ---: | ---: |
| Kiểm tra quyền | 0 ms | 20 ms | 20 ms |
| Tìm theo từ khóa | 20 ms | 110 ms | 90 ms |
| Tìm theo vector | 20 ms | 320 ms | 300 ms |
| Hợp nhất kết quả | 320 ms | 350 ms | 30 ms |
| Sinh câu trả lời | 350 ms | 1.050 ms | 700 ms |
| Kiểm tra trích dẫn | 1.050 ms | 1.100 ms | 50 ms |

Hai nhánh tìm kiếm chạy song song. Cộng mọi thời lượng ra 1.190 ms sẽ tính trùng 90 ms. Đường găng, tức chuỗi công việc quyết định tổng thời gian hoàn thành, dài 1.100 ms. Tối ưu tìm từ khóa còn 10 ms không giúp giảm tổng thời gian trong ví dụ này. Giảm tìm vector còn 180 ms giúp tiết kiệm 120 ms, nếu các bước khác giữ nguyên.

Đối với streaming, ghi riêng thời gian đến token đầu tiên (TTFT) và đến khi hoàn thành. Người dùng có thể thấy chữ đầu tiên rất nhanh nhưng vẫn chờ lâu mới có câu trả lời dùng được.

## 2. Chọn dữ liệu cần thu

- **Metrics** là số liệu tổng hợp để phát hiện xu hướng. Đếm yêu cầu theo kết quả cuối, số lần gọi model theo trạng thái, số token và chiều dài hàng đợi. Dùng biểu đồ phân bố (histogram) cho độ trễ. Chọn ranh giới giữa các khoảng đo (bucket) trùng với ngưỡng cần theo dõi.
- **Trace** dùng để điều tra vì sao một lần chạy đặc biệt chậm hoặc tốn kém. Ghi phiên bản dịch vụ, phiên bản prompt, số tài liệu được truy xuất và nguyên nhân dùng phương án dự phòng.
- **Log** ghi sự kiện rời rạc, ví dụ `citation_rejected` kèm mã nguyên nhân và trace ID. Tránh ghi nguyên câu hỏi, tài liệu nội bộ hoặc thông tin xác thực.

Mỗi tổ hợp nhãn có thể tạo một chuỗi số liệu riêng. Với bốn đường dẫn API, ba trạng thái và hai nhóm mô hình, một bộ đếm có thể tạo ra 4 × 3 × 2 = 24 chuỗi. Thêm 10.000 user ID có thể nâng trần lên 240.000. Dùng nhãn có tập giá trị hữu hạn, giữ định danh điều tra ở nơi có quyền truy cập và thời gian lưu phù hợp.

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

Khi thiếu dữ liệu, chưa thể kết luận dịch vụ đang hoạt động tốt hay gặp lỗi. Kiểm tra tín hiệu giám sát và lưu lượng bằng phép thử chủ động. Với lưu lượng thấp, một lỗi đơn lẻ dễ làm tỷ lệ nhảy vọt. Xem cả số sự kiện, tác động và đường phục hồi trước khi gọi người trực.

## 5. Tính chi phí cho một tác vụ thành công

Giả sử đơn giá minh họa là 1 USD trên một triệu token vào và 4 USD trên một triệu token ra. Mỗi lần gọi có 1.500 token vào và 250 token ra, hết 0,0025 USD. Có 100 yêu cầu, 20 lần gọi bổ sung và 90 tác vụ đạt tiêu chí chất lượng.

- Tổng chi phí sinh văn bản là 120 × 0,0025 = 0,30 USD.
- Chi phí trên một tác vụ đạt yêu cầu xấp xỉ 0,00333 USD.
- Nếu cần chi phí toàn hệ thống, cộng phí embedding, rerank, hạ tầng và thời gian kiểm duyệt trên cùng kỳ.

Chạy lại cùng bộ đầu vào khi so sánh hai mô hình. Ghi rõ token cache, retry và cách chấm thành công. Gộp các bucket trước khi tính p95 toàn dịch vụ. Trung bình p95 từng máy không cho p95 của người dùng.

## 6. Tự tính p95 từ mẫu gốc

Với quy ước **nearest rank**, sắp các thời gian tăng dần, lấy giá trị ở vị trí làm tròn lên của 0,95 × số quan sát, đánh số từ 1. Một số công cụ nội suy giữa hai giá trị nên có thể ra số khác. Phải ghi quy ước trước khi so.

```python
from math import ceil

def p95(samples):
    if not samples:
        raise ValueError("no observations")
    ordered = sorted(samples)
    return ordered[ceil(95 * len(ordered) / 100) - 1]

a, b = [100] * 19, [2000]
assert p95(a + b) == 100
assert (p95(a) + p95(b)) / 2 == 1050
assert p95([100] * 18 + [2000] * 2) == 2000
```

Máy A có 19 lượt 100 ms, B có một lượt 2.000 ms. Hạng 19 của mẫu gộp vẫn là 100 ms. Chỉ cần có hai lượt chậm trong tổng 20 lượt thì hạng 19 thành 2.000 ms. Khi có ít mẫu, hãy báo cả số lượt chậm để người đọc hiểu giá trị p95 trong bối cảnh đo. Nếu chỉ còn histogram, gộp các bucket cùng biên và cùng cửa sổ rồi ước lượng phân vị. Không thể khôi phục mẫu gốc từ hai p95 riêng.

**Gộp số đo cho đúng.** Hai ví dụ ở mục 5 và 6 dùng hai tập khác nhau. Để tính cả hai chỉ số trên một báo cáo, dùng 20 yêu cầu ở mục 6, giả sử mỗi yêu cầu gọi một lần hết 0,0025 USD và đều đạt chất lượng. Thêm yêu cầu thứ 21 thất bại ở 3.000 ms, vẫn bị tính đủ phí. Báo cáo này tính thời gian đến kết quả cuối, kể cả lỗi. Tính lại hạng p95, tổng phí và số việc đạt. Nếu lưu số liệu bằng histogram, xem [hướng dẫn gộp của Prometheus](https://prometheus.io/docs/practices/histograms/).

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

<a id="bao-gia"></a>

## Báo giá B2B · Chín giây nằm ở đâu?

Log cho thấy chờ hàng đợi 3 giây, đọc thư 2 giây, tra kho và tra giá đồng thời lần lượt 1 và 3 giây, dựng bản nháp 1 giây. Không có bước nào khác. Dashboard lại cộng thành 10 giây.

**Bạn sẽ xử lý thế nào?** Vẽ một trace theo trục thời gian. Chọn một cải tiến giúp giảm ít nhất 2 giây trong tình huống này và một cải tiến tưởng hữu ích nhưng không giảm thời gian chờ.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đường găng dài 3 + 2 + max(1, 3) + 1 = 9 giây. Giảm chờ hàng đợi từ 3 xuống 1 giây đạt mục tiêu nếu các bước khác giữ nguyên. Tra kho tức thì vẫn phải đợi giá. Gắn một trace ID với từng lần thử, phân biệt thời gian chờ và thực thi. Để tìm p95, lấy phân vị của thời gian toàn yêu cầu, tránh cộng p95 từng bước.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 15 →](15-safety.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Hai lần xử lý tốn 3 và 5 đơn vị chi phí. Chỉ lần thứ hai thành công. Chi phí trên một việc hoàn tất là bao nhiêu?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**8 đơn vị.** Cộng chi phí của cả lượt thất bại rồi chia cho một việc hoàn tất. Chỉ lấy 5 sẽ khiến dự toán thấp hơn thực tế.

</details>

**Bài tự làm** · Thêm một lượt thất bại vào báo cáo, tính lại chi phí và p95.

[Đối chiếu bài 14 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-14)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 14 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 14`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 14`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Vì sao thông lượng tăng nhưng nhiều yêu cầu bị trễ?](../deep/serving-lab.md)

</details>

---

Bài 15 xem xét dữ liệu nào được phép đi vào log và công cụ của agent.

**[Bài tiếp theo · 15 · An toàn hệ thống AI →](15-safety.md)**

[← 13](13-mlops.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **14/40**
