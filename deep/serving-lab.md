# I2 · Máy sinh nhiều token hơn, vì sao ít người nhận được câu trả lời đúng hạn?

**38/40** · [← I1](serving.md) · [Mục lục](../practice/map.md#chang-6) · [E1 →](evidence.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Nhiều token hơn, ít người được phục vụ hơn](#bao-gia)

Tám người ở hai tổ chức cùng gửi yêu cầu. Mỗi đầu vào dài 4.096 token, trong đó 3.072 token đầu có thể dùng chung trong từng tổ chức. Ở phần 1, bạn đã dành chỗ cho tối đa 2.048 token đầu ra mỗi phiên. Trong đợt thử này **mỗi câu trả lời thực tế dài đúng 64 token**.

Bạn được thay đổi số token mà máy chủ có thể xử lý trong mỗi lượt. Hãy chọn một cấu hình cho trợ lý đang trả lời trực tiếp và một cấu hình cho tác vụ chạy nền. Trong 90 phút, bạn sẽ đo nhịp phản hồi, tìm một cấu hình trông có vẻ nhanh nhưng làm người dùng phải chờ, rồi thử lại khi cache trống.

**Phạm vi** · Hai ví dụ Python 3.9+ chạy độc lập trên CPU bằng thư viện chuẩn. Bộ lập lịch, thời gian và ngưỡng chấp nhận đều do bài học đặt ra. Phần cuối hướng dẫn đo trên máy chủ thật nếu có. Các con số mô phỏng không dùng để dự báo tốc độ GPU.

## 1. Định nghĩa “đúng hạn” trước khi chạy

Giả sử ứng dụng nhận được từng token ngay khi máy chủ sinh xong. Gọi $s$ là lúc gửi và $t_i$ là lúc nhận token thứ $i$. Mọi mốc thời gian đều dùng cùng một đồng hồ, đơn vị mili giây.

| Đại lượng cho mỗi yêu cầu | Cách tính | Giới hạn của bài |
|---|---|---:|
| Thời gian chờ token đầu tiên (TTFT) | $t_1 - s$ | ≤ 300 ms |
| Thời gian trung bình cho mỗi token tiếp theo (TPOT) | $(t_n - t_1)/(n - 1)$ khi $n > 1$ | ≤ 17 ms |
| Khoảng ngắt dài nhất | Giá trị lớn nhất của $t_i - t_{i-1}$ với $i > 1$ | ≤ 25 ms |

Một yêu cầu đạt khi thỏa **đồng thời** ba điều kiện. Trong bài này, nếu đầu ra chỉ có một token thì chỉ chấm TTFT. Nếu không nhận được token nào thì tính là thất bại. Với tác vụ cần một tệp hoàn chỉnh, bạn còn phải đo thời gian đến khi nhận đủ tệp và kiểm tra nội dung.

Hai yêu cầu được gửi cùng lúc ở mốc 0. Phản hồi A có các mốc nhận token `[100, 116, 132, 148]`. Phản hồi B có các mốc `[100, 101, 102, 148]`. Bạn có thể phân biệt chúng nếu chỉ ghi TTFT, TPOT và thời gian hoàn thành không?

```python
def summary(sent, received):
    if not received:
        return None
    if sent > received[0] or received != sorted(received):
        raise ValueError("Mốc thời gian không hợp lệ")
    gaps = [b - a for a, b in zip(received, received[1:])]
    mean = sum(gaps) / len(gaps) if gaps else None
    return received[0] - sent, mean, max(gaps, default=None)

a = summary(0, [100, 116, 132, 148])
b = summary(0, [100, 101, 102, 148])
assert a == (100, 16, 16)
assert b == (100, 16, 46)
assert summary(70, [170]) == (100, None, None)
assert summary(0, []) is None
print(a, b)
```

<details>
<summary>Vì sao hai số trung bình giống nhau?</summary>

Cả hai đều hoàn thành sau 148 ms, có TTFT bằng 100 ms và TPOT bằng 48/3 = 16 ms. Riêng B ngắt 46 ms trước token cuối. Khi chỉ ghi thời gian trung bình, ta đã đánh mất thông tin về phân bố các khoảng ngắt.

Trong dịch vụ thật, một gói dữ liệu có thể chứa nhiều token. Bạn chỉ quan sát được khoảng cách giữa các gói tại máy khách, trừ khi có thêm thời điểm sinh ở máy chủ. [NVIDIA AIPerf](https://docs.nvidia.com/aiperf/v0.12.0/reference/ai-perf-metrics-reference) phân biệt các phép đo này và còn tách thời gian đến token đầu tiên khỏi thời gian đến phần nội dung đầu tiên người dùng có thể thấy. Hãy ghi công thức bên cạnh tên chỉ số vì các công cụ có thể dùng thuật ngữ khác nhau.

</details>

### Từ từng yêu cầu đến cả đợt chạy

- **Thông lượng token đầu ra** bằng tổng token đầu ra chia cho số giây từ lần gửi đầu đến lần hoàn tất cuối.
- **Goodput trong bài này** bằng số yêu cầu đạt cả ba điều kiện chia cho cùng khoảng thời gian. Đơn vị là yêu cầu đạt mỗi giây.
- **Tỷ lệ đạt** bằng số yêu cầu đạt chia cho tổng số đã gửi. Nếu hệ thống bỏ bớt yêu cầu để trả lời nhanh, báo cả số bị từ chối và hết hạn.

Bài tập chỉ đo trải nghiệm về thời gian. Khi đánh giá sản phẩm, hãy kiểm tra cả tính đúng đắn của câu trả lời lẫn quyền truy cập. Báo riêng nguyên nhân thất bại. Cách đo theo một đợt ngắn ở đây cũng khác với cách [DistServe](https://arxiv.org/abs/2401.09670) tìm tải tối đa mà hệ thống có thể duy trì trong khi đạt mục tiêu độ trễ.

## 2. Xếp lịch từng lượt thay vì đợi cả lô

Trong một đợt xử lý, có người đang đọc câu trả lời và có người vừa gửi tài liệu mới. Nếu dành toàn bộ lượt tiếp theo cho tài liệu dài, những người đang đọc sẽ thấy chữ dừng lại. Nếu chỉ sinh tiếp cho các phiên cũ, người mới có thể chờ rất lâu.

**Continuous batching** cho phép thay đổi thành phần lô giữa các lượt xử lý. **Chunked prefill** chia đầu vào dài thành nhiều phần để có thể xen kẽ với việc sinh tiếp. [Sarathi-Serve](https://arxiv.org/abs/2403.02310) phân tích cách tổ chức này. [Hướng dẫn vLLM 0.36.0](https://docs.vllm.ai/en/v0.36.0/configuration/optimization/) mô tả chính sách ưu tiên decode khi bật chunked prefill và cách điều chỉnh `max_num_batched_tokens`.

Ta xây một mô hình nhỏ dựa trên nguyên tắc đó. Mọi yêu cầu đến lúc 0 và có đủ bộ nhớ cho độ dài thực tế. Không có lỗi mạng, hủy yêu cầu, sinh nhiều token dự đoán trước hoặc thu hồi bộ nhớ giữa phiên.

1. Mỗi lượt có ngân sách $B$ token. Mỗi phiên đang sinh được dành một token. Các phiên đã kết thúc rời khỏi lô.
2. Dùng phần còn lại cho đầu vào chưa xử lý theo thứ tự đến. Nếu đầu vào dài hơn phần còn lại, tiếp tục ở lượt sau.
3. Khi xử lý hết đầu vào của một phiên, trả token đầu tiên của phiên đó vào cuối lượt. Các phiên đang sinh cũng nhận token vào cuối lượt.
4. Giả định một lượt mất $8 + \lceil P/128 \rceil + D$ ms. $P$ là số token đầu vào xử lý ở lượt này, $D$ là số phiên đang decode khi bắt đầu lượt. Số 8 mô phỏng chi phí cố định mỗi lượt. Các hệ số được chọn để dễ tính, không lấy từ cấu hình GPU.

**Tính hai lượt đầu với B = 1.024 khi đã có cache.** Mỗi người còn 1.024 token cần xử lý. Lượt đầu dùng hết ngân sách cho người thứ nhất và mất 8 + 8 + 0 = 16 ms. Lượt hai dành một token cho người thứ nhất, chỉ còn 1.023 cho người thứ hai. Sau 17 ms nữa, người thứ nhất có token thứ hai. Người thứ hai còn thiếu đúng một token đầu vào. Họ sẽ nhận token đầu tiên ở mốc nào?

## 3. Chạy thí nghiệm và tìm cấu hình dễ gây hiểu nhầm

Hàm `report` ở phần này chỉ dùng cho kết quả do `simulate` tạo ra, mỗi yêu cầu nhận đủ 64 token. Nếu thay nguồn dữ liệu bằng phản hồi thật, dùng cách kiểm tra trong `summary` ở mục 1 để xử lý riêng trường hợp nhận 0 hoặc 1 token.

Chép khối dưới đây vào tệp `schedule.py` trong thư mục thử nghiệm rồi chạy `python3 schedule.py`. Trước khi chạy, hãy dự đoán điều gì xảy ra khi tăng ngân sách từ 1.024 lên 2.048. So sánh trên cùng tám yêu cầu.

```python
from math import ceil

def simulate(budget, uncached=1024, users=8, output=64):
    assert budget >= users >= 1 and uncached >= 1 and output >= 2
    left = [uncached] * users
    events = [[] for _ in left]
    clock = 0
    while any(len(row) < output for row in events):
        active = [i for i, row in enumerate(events) if 0 < len(row) < output]
        free = budget - len(active)
        prefill = 0
        first = []
        for i, remaining in enumerate(left):
            if remaining and free:
                take = min(remaining, free)
                free -= take
                left[i] -= take
                prefill += take
                if left[i] == 0:
                    first.append(i)
        assert 0 < prefill + len(active) <= budget
        clock += 8 + ceil(prefill / 128) + len(active)
        for i in active + first:
            events[i].append(clock)
    assert all(len(row) == output for row in events)
    return events

def report(events, gap_limit=25):
    duration = max(row[-1] for row in events)
    passed = 0
    for row in events:
        tpot = (row[-1] - row[0]) / (len(row) - 1)
        gap = max(b - a for a, b in zip(row, row[1:]))
        passed += row[0] <= 300 and tpot <= 17 and gap <= gap_limit
    rate = 1000 * sum(map(len, events)) / duration
    goodput = 1000 * passed / duration
    return duration, passed, round(rate, 1), round(goodput, 2)

for remaining in (1024, 4096):
    for budget in (256, 512, 1024, 2048, 4096):
        print(remaining, budget, report(simulate(budget, remaining)))

assert simulate(1024)[1][0] == 50
assert report(simulate(1024)) == (1145, 8, 447.2, 6.99)
assert report(simulate(2048)) == (1113, 3, 460.0, 2.7)
assert report(simulate(2048), gap_limit=30)[1] == 8
assert report(simulate(512, 4096))[1] == 2
assert report(simulate(1024, 4096))[1] == 1
```

<details>
<summary>Đọc kết quả khi đã có sẵn 3.072 token chung</summary>

| Ngân sách mỗi lượt | Tổng thời gian (ms) | Token ra/giây | Đạt | Yêu cầu đạt/giây |
|---:|---:|---:|---:|---:|
| 256 | 1.337 | 382,9 | 5/8 | 3,74 |
| 512 | 1.209 | 423,5 | 8/8 | 6,62 |
| 1.024 | 1.145 | 447,2 | 8/8 | 6,99 |
| 2.048 | 1.113 | 460,0 | 3/8 | 2,70 |
| 4.096 | 1.097 | 466,7 | 4/8 | 3,65 |

Với ngân sách 1.024, lượt ba vẫn chỉ có một phiên đang sinh. Máy xử lý token còn thiếu của người thứ hai và 1.022 token cho người thứ ba. Lượt này mất 17 ms. Người thứ hai nhận token đầu tiên ở mốc 16 + 17 + 17 = 50 ms.

Với ngân sách 2.048, hai phiên hoàn tất prefill ngay lượt đầu. Các lượt sau có thể chứa cả phần đầu vào dài lẫn nhiều phiên đang sinh. Năm phiên gặp một khoảng ngắt 29 ms. Cả tám vẫn đạt TTFT và TPOT. Chỉ cần bỏ phép đo khoảng ngắt là bạn có thể đưa ra quyết định khác.

Trong năm cấu hình này, nếu cần tám người đều đạt khi cache đã sẵn sàng, mức 1.024 cho goodput cao nhất. Nếu cả đợt chạy nền chỉ cần hoàn tất sớm và kết quả như nhau, mức 4.096 cho thời gian ngắn nhất.

</details>

<details>
<summary>Ba cách bác bỏ kết luận “1.024 luôn tốt nhất”</summary>

1. **Đổi điều kiện nghiệm thu.** Khi cho phép ngắt đến 30 ms, mức 2.048 đạt 8/8 và kết thúc sớm hơn mức 1.024. Chỉ đổi ngưỡng nếu có căn cứ từ sản phẩm. Không chỉnh tiêu chí sau khi xem kết quả để hợp thức hóa cấu hình mình thích.
2. **Đổi trạng thái cache.** Khi cả 4.096 token đều cần xử lý ở từng phiên, mức 512 đạt 2/8, mức 1.024 đạt 1/8. Không mức nào trong năm lựa chọn đạt đủ 8/8. Ở đây ta cố ý không cho phép dùng lại tiền tố trong đợt chạy. Hệ thống thật có thể bắt đầu dùng chung ngay sau khi phiên đầu tính xong.
3. **Mở rộng dải thử.** Thử `report(simulate(8192))`. Cả tám phiên kết thúc prefill cùng lúc ở mốc 72 ms. Các lượt sau đều mất 16 ms. Kết quả là 8/8 trong 1.080 ms. Lợi thế này phụ thuộc giả định không có ai đang đọc trước đợt mới. Một lô có nhiều token prefill có thể làm gián đoạn các phiên đã chạy từ trước.

Tám quan sát đủ để kiểm tra logic bộ lập lịch. Chưa đủ để ước lượng p95 ổn định. Cũng cần phân biệt giới hạn bộ nhớ ở phần 1. Ví dụ này chỉ sinh 64 token mỗi phiên, nên ngay cả khi không dùng chung, tám phiên chỉ cần 8 × 260 = 2.080 khối. Nếu vẫn phải bảo đảm 2.048 token đầu ra khi cache trống, không thể nhận cả tám theo cách dành trước của phần 1.

</details>

## 4. Từ thí nghiệm đến hệ thống thật

### Có nên chuyển yêu cầu tới máy đang giữ tiền tố?

Giả sử hai máy dùng cùng mô hình và đủ quyền phục vụ. Máy A đã có tiền tố nhưng dự kiến phải xếp hàng 180 ms rồi xử lý phần còn lại trong 35 ms. Máy B chưa có tiền tố, hàng đợi chỉ 10 ms nhưng cần 160 ms để xử lý. Mọi thời gian khác như nhau. Chọn A vì có cache sẽ tốn thêm 45 ms. Khi hàng đợi của A giảm xuống dưới 135 ms, thứ tự mới đảo lại.

Nếu tách máy prefill và máy decode như trong [DistServe](https://arxiv.org/abs/2401.09670), còn phải tính chi phí chuyển K, V. Với 4.096 token × 128 KiB, lượng dữ liệu thô là 512 MiB. Nếu phải chuyển toàn bộ, đường truyền hữu dụng 25 GiB/giây cần ít nhất 20 ms cho riêng dữ liệu. Độ trễ cố định, tranh chấp băng thông và khả năng chồng lấp việc truyền với tính toán sẽ quyết định phần nào thực sự nằm trên đường găng.

[Phiên bản vLLM 0.36.0](https://github.com/vllm-project/vllm/releases/tag/v0.36.0) có những thay đổi về lưu KV ở nhiều tầng bộ nhớ. Đọc [danh sách chỉ số](https://docs.vllm.ai/en/v0.36.0/usage/metrics/) rồi tìm `vllm:prompt_tokens_cached_by_source`. Hãy tách các token dùng lại trực tiếp trên GPU khỏi các token phải lấy từ bộ nhớ máy chủ, đĩa hoặc một máy khác. Cùng số token được dùng lại có thể dẫn tới thời gian chờ khác nhau.

### Đo trên máy có vLLM nếu đã có sẵn

Phần này tùy chọn, cần máy chủ thử nghiệm riêng và có thể tiêu tốn tài nguyên GPU. Dùng bộ tạo dữ liệu giả. Không chạy trên dịch vụ đang phục vụ người dùng. Lệnh minh họa dựa trên [CLI vLLM 0.36.0](https://docs.vllm.ai/en/v0.36.0/cli/bench/serve/), chưa chạy trên GPU trong bài. Biến `MODEL` phải trỏ đến mô hình và tokenizer đã cài tại máy, với tên được máy chủ thử nghiệm chấp nhận. Nếu máy chủ dùng bí danh, đối chiếu thêm cờ `--served-model-name`.

```sh
vllm bench serve --help
vllm bench serve --base-url http://127.0.0.1:8000 \
  --backend openai --model "$MODEL" \
  --dataset-name random --random-prefix-len 3072 \
  --random-input-len 1024 --random-range-ratio 0 \
  --random-output-len 64 --ignore-eos \
  --num-prompts 8 --request-rate inf \
  --goodput ttft:300 tpot:17 --save-result --save-detailed
```

- `--random-input-len` là chiều dài phần ngẫu nhiên. Phiên bản trên cộng thêm tiền tố để tạo đầu vào mục tiêu 4.096 token. Kiểm tra số token thực tế. Dữ liệu ngẫu nhiên chỉ phù hợp để thử tải. Cờ `--ignore-eos` yêu cầu tiếp tục sinh dù gặp tín hiệu kết thúc, khác hành vi trò chuyện thông thường.
- `--request-rate inf` tạo một đợt gửi dồn. Tiền tố giống nhau không bảo đảm các khối đã có sẵn khi yêu cầu đầu tiên tới. Lệnh này cũng không tự mô phỏng hai tổ chức. Muốn so cache trống với cache đã có dữ liệu, chuẩn bị hai trạng thái riêng, dùng đúng tiền tố của từng nhóm và xác nhận bằng số liệu máy chủ. Đừng mặc định bước làm nóng của công cụ đã nạp đúng tiền tố.
- Cờ `--goodput` trên chỉ xét TTFT và TPOT. Muốn chấm khoảng ngắt, cần thu thêm các mốc thời gian ở đúng điểm đo. Nếu chỉ quan sát được từng gói phản hồi, đặt một mục tiêu riêng cho khoảng cách giữa các gói.
- Thay đổi `max_num_batched_tokens` ở **phía máy chủ**, giữ nguyên giới hạn độ dài mô hình, phần cứng và các cờ còn lại. Chỉ thử các mức mà phiên bản và cấu hình thực tế cho phép. Đọc biến `token_budget` trong [mã lập lịch của vLLM](https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/sched/scheduler.py) và đối chiếu đúng phiên bản trước khi suy luận về hành vi.

### Ghi gì khi kết quả khác dự đoán?

| Dấu hiệu | Bằng chứng cần thu | Thử thay đổi một yếu tố |
|---|---|---|
| TTFT tăng khi số người dùng tăng | Thời gian xếp hàng và `vllm:num_requests_waiting_by_reason` | Giữ độ dài như cũ, giảm tốc độ gửi |
| Dùng lại ít hơn dự kiến | Mức tăng của `vllm:prefix_cache_hits` chia cho mức tăng của `vllm:prefix_cache_queries` trên cùng cửa sổ, nếu mẫu số dương | Đổi vị trí trường động trong dữ liệu giả, so chuỗi mã token từ đầu |
| Đang đọc thì văn bản dừng | Phân bố khoảng ngắt ở máy khách, thời gian giữa các token ở máy chủ, số lần tạm ngưng phiên | Đổi ngân sách mỗi lượt khi có cả đầu vào dài và phiên đang sinh |
| VRAM còn ít, độ trễ tăng mạnh | `vllm:kv_cache_usage_perc` và mức tăng của `vllm:num_preemptions` | Giảm số phiên cùng lúc rồi đo lại |

Khi so cấu hình, giữ lại phiên bản phần mềm, mô hình, bộ tách token, phần cứng, phân bố độ dài và cách phát tải. Chạy lặp, đảo thứ tự cấu hình, đo cả tải đều lẫn tải dồn. Với bộ nhớ đệm, ghi riêng chi phí chuẩn bị và thời gian duy trì. Chỉ nên công bố kết quả sau khi đối chiếu cả chất lượng trên tác vụ thật.

### Kiểm tra phép đo trước khi chỉnh tham số

Đang có tám người mới. Một người cũ vừa nhận token đầu ở mốc 0. Nếu bắt đầu đo từ mốc này, số token được **sinh thêm** khi mọi người hoàn tất là $8 × 64 + 63 = 575$. Dùng số 576 sẽ đếm cả token của phiên cũ đã có trước khi thử.

Với người cũ, biết thời điểm nhận token đầu chưa đủ để suy ra thời gian chờ token đầu (TTFT) vì chưa có mốc gửi yêu cầu. Hãy chấm riêng khả năng **tiếp tục phục vụ** bằng thời gian trung bình mỗi token tiếp theo và khoảng ngắt dài nhất. Nếu đã vi phạm một trong hai, có thể kết luận phiên này trượt dù chưa biết TTFT. Nếu cả hai đều đạt, chỉ kết luận về giai đoạn đang đọc.

Tách đơn vị “token mỗi giây” và “người được phục vụ đúng hạn”. [Tài liệu tối ưu của vLLM](https://docs.vllm.ai/en/stable/configuration/optimization/) mô tả quan hệ giữa ngân sách xử lý mỗi lượt, thời gian tới token đầu và thời gian giữa các token. Bộ mô phỏng trong bài không dự báo giá trị cụ thể trên GPU của bạn.

## 5. Bài chuyển giao · Người dùng đã bắt đầu đọc từ trước

Sửa bộ mô phỏng để có một phiên vừa nhận token đầu ở mốc 0, còn phải nhận thêm 63 token. Ngay sau đó tám yêu cầu mới đến cùng lúc. So mức 1.024 và 8.192. Đo khoảng ngắt đầu của người đang đọc và số người mới đạt. Giữ riêng hai nhóm khi báo cáo.

<details>
<summary>Gợi ý và phép tính để bắt lỗi trong bản tự viết</summary>

Khởi tạo `left = [0] + [uncached] * users`, `events = [[0]] + [[] for _ in range(users)]`. Dùng điều kiện `budget >= users + 1`. Khi chấm riêng nhóm đến sau, truyền `events[1:]` vào `report`. Đừng cộng token đã nhận trước đợt thử vào thông lượng sinh mới.

Ở lượt đầu, phiên cũ chiếm một vị trí decode. Với ngân sách 1.024, có thể xử lý 1.023 token prefill, khoảng ngắt là 8 + 8 + 1 = 17 ms. Với 8.192, máy xử lý 8.191 token prefill, khoảng ngắt lên tới 8 + 64 + 1 = 73 ms. Phiên cũ vi phạm giới hạn ngay ở lượt đầu. 

Kết quả còn cho thấy một điểm dễ bỏ qua. Ở mức 1.024, khoảng ngắt dài nhất của phiên cũ là 23 ms, nhưng TPOT lại bằng 1.092/63 ≈ 17,33 ms. Phiên cũ vẫn trượt. Nhóm mới đạt 4/8 ở mức 1.024 và 8/8 ở mức 8.192. Nếu phải bảo đảm cả phiên cũ lẫn phiên mới, cả hai cấu hình đều chưa đạt. Hãy thử giãn thời điểm tiếp nhận yêu cầu và nhớ tính cả thời gian xếp hàng từ lúc người dùng gửi.

</details>

**Bài nộp** · Một bảng gồm số phiên cũ và mới đạt, lần ngắt dài nhất, thông lượng và lý do chọn hoặc loại từng cấu hình. Đính kèm mã chạy lại, nêu một giả định cần kiểm chứng trên máy thật và giải thích dữ liệu nào có thể khiến bạn đổi quyết định. [Mẫu báo cáo thí nghiệm](../projects/experiment.md)

<a id="bao-gia"></a>

## Báo giá B2B · Nhiều token hơn, ít người được phục vụ hơn

Trong cùng một phút với 100 yêu cầu, cấu hình A sinh 12.000 token và trả 90 bản nháp hợp lệ trong hạn. B sinh 18.000 token và trả 75 bản hợp lệ trong hạn. B gom lô lớn hơn.

**Bạn sẽ xử lý thế nào?** Tính throughput và goodput. Lập thử nghiệm để biết thư ngắn bị kẹt ở hàng đợi hay ở bước xử lý prompt dài.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

A đạt 200 token/giây và 1,5 bản đạt yêu cầu/giây. B đạt 300 và 1,25. Chọn A nếu mục tiêu là bản hợp lệ đúng hạn. Phát lại cùng thời điểm đến và phân bố chiều dài. Tách thời gian chờ, thời gian đến token đầu và thời gian hoàn tất theo nhóm thư. Thử giới hạn token mỗi lô, xem cả thư dài có bị bỏ đói không.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống E1 →](evidence.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Hệ thống sinh 6 token. Từ token đầu đến token cuối mất 100 ms. Trung bình mỗi khoảng giữa hai token liên tiếp mất bao lâu?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**20 ms.** Sáu token tạo năm khoảng. Con số này chưa cho biết người dùng phải chờ bao lâu mới thấy token đầu.

</details>

**Bài tự làm** · Tìm cấu hình tăng thông lượng nhưng giảm số yêu cầu đúng hạn.

[Đối chiếu bài I2 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-i2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic I2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic I2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done I2`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Ôn phép đo và mục tiêu dịch vụ](../lessons/14-observability.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

E1 chỉ ra cách đánh giá một thay đổi khi có nhóm người dùng nhanh hơn và nhóm khác chậm đi.

**[Bài tiếp theo · E1 · So sánh hai phiên bản →](evidence.md)**

[← I1](serving.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **38/40**
