# Agent làm xong việc rồi. Ai chứng minh kết quả đúng?

[Phòng thực hành](README.md) · [A6 Điều phối](../agents/06-orchestration.md) · [A7 Coding harness](../agents/07-coding.md) · [A8 Evals](../agents/08-evals.md)

**Bài đọc và thực hành cuối 2026 · Đối chiếu ngày 01/01/2027.** Dành 75–90 phút cho phần 1–3. Phần 4–5 dùng để thiết kế một thí nghiệm trên dự án riêng. Các con số ghi rõ nguồn là kết quả tác giả công bố. Tình huống mã giảm giá, giao diện, dữ liệu và ngưỡng quyết định bên dưới do giáo trình đặt ra.

## 1. Đọc một ca triển khai như người chịu trách nhiệm vận hành

Ngày 08/12/2026, [Shopify kể về lần viết lại Storefront Renderer bằng Rust](https://shopify.engineering/rust). Khi hai hệ thống khác hành vi, nhóm có thể mô tả tình huống bằng đặc tả JSON để chạy lại. Các ca chưa đạt có nhãn `known_failure`. Khi một ca mang nhãn này bất ngờ đạt, lần chạy cũng bị đánh dấu lỗi để người sửa gỡ nhãn trong cùng thay đổi. Agent có thể nhận một ca, sửa, mở PR và phải đối mặt với những ca đã đạt trước đó. Khi đưa vào vận hành, nhóm tăng dần phạm vi. Dữ liệu giỏ hàng và phiên được dùng chung giúp người mua giữ trạng thái khi quay về bản cũ.

Từ bài viết, hãy phân biệt ba thứ trước khi mở code ví dụ.

| Câu hỏi | Bằng chứng nên tìm | Giới hạn |
|---|---|---|
| Đã sửa ca được giao chưa? | Một đầu vào cùng kết quả mong đợi có thể tái hiện | Test chỉ chứa trường hợp cơ bản có thể bỏ sót giá trị biên |
| Có làm hỏng ca đã chạy đúng? | Chạy lại bộ đang đạt, so hành vi qua hai phiên bản | Hệ thống cũ cũng có thể sai nghiệp vụ |
| Có đường lui? | Đọc và ghi tương thích, diễn tập quay lại giữa phiên | Đổi route không tự hoàn tác giao dịch đã xảy ra |

Mốc 90 ngày trong tiêu đề là thời gian của dự án Shopify. Đội ngũ, hạ tầng, phạm vi và cách rollout cùng thay đổi. Không thể tính riêng năng suất do AI bằng cách lấy thời gian dự án cũ chia cho 90.

## 2. Tự làm · Một hóa đơn có tổng bằng 0

Hợp đồng nghiệp vụ của một cửa hàng cho phép miễn phí hoàn toàn. `total` là số nguyên không âm tính bằng đồng sau ưu đãi. Giá trị `None` nghĩa là chưa tính ưu đãi, dùng giá niêm yết. Hệ thống cũ làm đúng điều này với các đầu vào dưới đây. Một agent sửa sang cách viết ngắn hơn. Hai bài test cũ đều qua.

**Trước khi chạy** · Viết ra số tiền phải trả cho ba ca dưới đây. Đặt tên cho một lỗi có thể xảy ra ngay cả khi mọi phản hồi đều là số nguyên. Sau đó lưu đoạn mã thành `parity.py` trong thư mục tạm và chạy `python3 parity.py`.

```python
cases = [
    ("missing", 120000, None, 120000),
    ("discount", 120000, 85000, 85000),
    ("free", 120000, 0, 0),
]

def old(price, total):
    if total is None:
        return price
    return total

def candidate(price, total):
    return total or price

def mismatches(fn, rows):
    return {name for name, price, total, expected in rows
            if fn(price, total) != expected}

def gate(fn, known):
    errors = mismatches(fn, cases)
    return sorted(errors - known), sorted(known - errors)

assert not mismatches(old, cases)
assert not mismatches(candidate, cases[:2])
print("new failures, unexpected passes", gate(candidate, set()))
assert gate(candidate, set()) == (["free"], [])
assert gate(candidate, {"free"}) == ([], [])
```

**Việc của bạn** · Trong hàm `gate`, phần tử thứ nhất là danh sách ca sai mới phát sinh, phần tử thứ hai là các ca đã hết lỗi nhưng chưa gỡ nhãn. Thêm hàm `patched` và ba test mới. Giữ nguyên hàm `candidate` để tái hiện lỗi. Chạy `gate(patched, {"free"})` rồi `gate(patched, set())`. Viết tiêu chí chặn phát hành, kể cả khi bộ kiểm thử cho phép ghi nhận lỗi đã biết.

<details>
<summary>Lời giải và một quyết định phải có người chịu trách nhiệm</summary>

```python
def patched(price, total):
    return price if total is None else total

for price, total, expected in [(500, 0, 0), (500, None, 500), (500, 1, 1)]:
    assert patched(price, total) == expected
```

`0` và `None` đều được Python coi là sai trong biểu thức logic. Với giỏ miễn phí, ứng viên trả lại 120.000 đồng. Hãy ghép hàm đã sửa vào tệp đầu. Kết quả lần lượt là `([], ['free'])` và `([], [])`. Gỡ nhãn trong cùng thay đổi với bản sửa để lần sau lỗi tái xuất hiện sẽ bị phát hiện.

`gate(candidate, {"free"})` trống ở cả hai danh sách chỉ cho biết **các khác biệt giống dự kiến**. Nếu có nguy cơ thu tiền sai, vẫn phải chặn phát hành cho khách thật. Đặt luật riêng về lỗi nghiêm trọng. Không để tác nhân sửa code tự ý mở rộng danh sách bỏ qua.

</details>

**Thử làm hỏng cả hai hệ thống** · Giả sử sản phẩm bỏ quy tắc dùng giá niêm yết khi `total` chưa xác định. Chính sách mới yêu cầu chờ tính giá. Cả hai phiên bản vẫn cho ra kết quả giống nhau trên `missing`. Lúc này cần thay đổi kỳ vọng được chủ sản phẩm phê duyệt, đánh phiên bản hợp đồng và kiểm tra cả hành vi phía gọi. So sánh hai phiên bản sẽ bỏ sót lỗi chung.

## 3. Khi tính tiền đúng nhưng giao diện vẫn sai

Trong [bài viết về Astryx ngày 28/12/2026](https://engineering.fb.com/2026/12/28/open-source/astryx-building-a-design-system-with-the-community/), nhóm Meta mô tả phản hồi từ người dùng coding agent. Ngoài thư viện component, họ cần chỉ dẫn máy có thể đọc, ví dụ đúng phiên bản, API dễ dự đoán và cách kiểm tra giao diện đã render. Phản hồi ảnh hưởng tới CLI, template, tài liệu và công cụ kiểm tra của nhóm. Bài viết không đo mức tăng năng suất cho mọi đội frontend.

Áp dụng vào cửa hàng. Giao agent yêu cầu “hiện giá cuối cùng đúng khi có ưu đãi”. Trước khi chạy, hãy bổ sung bốn dòng vào đặc tả nghiệm thu.

| Trạng thái đã chuẩn bị | Bằng chứng cần quan sát | Phản ví dụ phải chặn |
|---|---|---|
| Hợp đồng cũ, chưa tính ưu đãi | Giá niêm yết đúng đơn vị và đúng giỏ | Dùng giá của giỏ trước do cache |
| Tổng là số 0 | Hiện “Miễn phí”, số tiền gửi đến bước xác nhận bằng 0 | Màn hình báo miễn phí nhưng lệnh tiếp theo dùng giá cũ |
| Tính lại ưu đãi thất bại | Thông báo dễ nhận biết, chưa cho xác nhận nếu giá chưa tin cậy | Nút vẫn dùng được khi bấm phím Enter |
| Người dùng đổi giỏ khi phản hồi cũ chưa về | Chỉ cập nhật kết quả khớp giỏ và phiên hiện tại | Hai giỏ cùng số phiên nhưng khác ID |

**Bài nộp** · Một file có phiên bản component, dữ liệu khởi tạo, thao tác bàn phím, hai ảnh trạng thái nếu có UI và assertion trên lệnh được tạo. Nếu chưa có UI, dựng một bộ kiểm tra trạng thái bằng [bài snapshot nhiều tab](frontier.md) và ghi rõ phần chưa quan sát được. Ảnh chụp giúp phát hiện sai hiển thị, còn giá giao dịch cần được kiểm tra tại dịch vụ.

## 4. Đọc các kết quả tưởng như trái nhau

### Có nên tăng số agent?

[Anthropic ngày 15/12/2026](https://www.anthropic.com/institute/scaling-agents) nghiên cứu thời gian để nhóm agent đạt cùng mức hiệu năng khi thay đổi quy mô nhóm trên các bài nghiên cứu và kỹ thuật. [Google Research](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) so 180 cấu hình. Các bài cho phép chia việc có thể hưởng lợi, còn trên PlanCraft có nhiều phụ thuộc tuần tự, cả bốn cách tổ chức nhiều agent đều giảm kết quả so với một agent.

Hai câu hỏi khác nhau. Đạt cùng chất lượng nhanh hơn có thể tiêu tốn nhiều tài nguyên hơn. Giữ cùng ngân sách có thể làm mất số lượt cần thiết cho một chuỗi quyết định. Hãy đo cả hai.

1. Chọn hai lớp tác vụ. Nhóm thứ nhất tìm khác biệt độc lập giữa ba thành phần. Nhóm thứ hai cần tra giỏ, lấy báo giá theo giỏ rồi kiểm tra quyền theo báo giá.
2. So một agent với một điều phối viên và hai worker. Giữ nguyên model, bộ công cụ, đầu vào, môi trường và grader. Tính cả lượt điều phối, thử lại và bước ghép. Không chạy song song hai thao tác ghi thật.
3. Lần đầu giới hạn tổng chi phí như nhau, so số việc đúng. Lần sau đo thời gian tới kết quả được xác nhận dưới cùng chuẩn chất lượng và một trần dừng đã chốt. Báo cả số lần chạm trần chưa đạt thay vì chỉ lấy trung bình trên nhóm thành công.
4. Gắn nhãn lỗi phân công, thiếu dữ liệu khi bàn giao, sai kiểm chứng và dừng sớm. Đối chiếu với [nghiên cứu về lỗi phối hợp](https://arxiv.org/abs/2503.13657). Nếu muốn cô lập hiệu ứng của harness, giữ model cố định và thay riêng harness như cách đặt câu hỏi của [Arena](https://arena.ai/blog/coding-agents-harness-tax).

### Bảng điểm có đại diện cho công việc?

[OpenAI ngày 03/11/2026](https://openai.com/safety-alignment/eval-production-behavior-gap/) đối chiếu cách agent xử lý cảnh báo trong bài đánh giá và những tình huống tương tự khi vận hành. Trong nghiên cứu đó, cả sáu model đều có tỷ lệ đạt thấp hơn ở bài đánh giá. Nêu rõ mục tiêu đánh giá có thể làm đổi kết quả. Chỉ báo rằng đang kiểm tra không tạo khác biệt có ý nghĩa thống kê trong can thiệp được mô tả. Đây là một loại quyết định an toàn với cách ghép mẫu cụ thể. Không được cộng một hệ số cố định vào điểm lab để dự báo sử dụng thật.

Trong [thử nghiệm của Anthropic với nhà nghiên cứu khoa học xã hội](https://www.anthropic.com/research/social-science-rct) công bố ngày 07/12/2026, nhóm được cấp công cụ bắt đầu nhiều hơn 14% dự án thực nghiệm. Sau sáu tháng, chưa có bằng chứng tăng số bài đã nộp hoặc đăng. Công việc nghiên cứu có chu kỳ riêng, không suy ra tác động tương tự với kỹ sư phần mềm.

**Áp dụng** · Với một agent xuất báo cáo, tách số yêu cầu bắt đầu, số tệp đã tạo, số tệp đúng tổ chức và số báo cáo người nhận dùng được mà không sửa. Chọn trước chỉ số quyết định, đặt lỗi không được phép xảy ra và ghi rõ phần không quan sát được. Sau một tuần, thử [bài ra quyết định phát hành](release/README.md).

## 5. Đọc mã nguồn để tự dựng thí nghiệm

| Kho mã và nơi bắt đầu | Đọc để trả lời | Kết quả bạn cần tạo |
|---|---|---|
| [Harbor](https://github.com/harbor-framework/harbor) · [Cấu trúc task](https://docs.harborframework.com/tasks/overview) | Ai cung cấp đề, ai sở hữu `tests/test.sh` và dữ liệu reward? Agent có sửa được chuẩn chấm không? | Tách thư mục đề, môi trường và verifier. Thử một ứng viên chỉ in “done” |
| [τ²-bench](https://github.com/sierra-research/tau2-bench) | Trạng thái môi trường và hành động của người dùng thay đổi kết quả trợ lý thế nào? | Tạo hai hội thoại gần giống nhau nhưng quyền hoặc hành động của khách khác nhau. So trạng thái cuối |
| [DSPy](https://github.com/stanfordnlp/dspy) | Đầu vào, đầu ra và metric nằm ở đâu khi tối ưu một pipeline? | Ghi kết quả trước tối ưu, tối ưu bằng tập phát triển rồi đo trên tập giữ riêng. Kiểm tra từ chối nhầm |

Khi thử trên repo ngoài, ghi commit cụ thể, cấu hình chạy, giấy phép dữ liệu và các chi phí phát sinh. Các liên kết nhánh chính có thể đổi. Bài này không yêu cầu tải môi trường ngoài.

**Tiêu chí qua bài** · Có test đỏ tái hiện được, bản sửa khiến test chuyển xanh, một ca giống nhau ở cả hai bản nhưng sai nghiệp vụ, và giải thích được khi nào cần giữ lại bản cũ. Nộp bằng [mẫu báo cáo thí nghiệm](../projects/experiment.md).
