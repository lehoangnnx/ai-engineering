# 17 · Phục vụ mô hình và tính dung lượng GPU

**17/40** · [← 16](16-finetuning.md) · [Mục lục](../practice/map.md#chang-3) · [18 →](18-system-design.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · GPU rẻ hơn API ở mức tải nào?](#bao-gia)

**Mục tiêu.** Ước lượng dung lượng bộ nhớ GPU cần có và thiết kế phép đo để cân bằng thời gian chờ, thông lượng và chất lượng đầu ra.

Một GPU có 24 GiB bộ nhớ chứa được mô hình 8 tỷ tham số. Khi tăng lên 12 phiên cùng lúc, dịch vụ hết bộ nhớ. Điều gì đã bị bỏ sót? Chương này xây dựng phép ước lượng trước khi thuê máy và kế hoạch đo để kiểm tra giả thuyết đó.

## 1. Tách hai giai đoạn suy luận

Với Transformer tự hồi quy dạng decoder, **prefill** xử lý prompt và tạo trạng thái ban đầu cho quá trình sinh. Nhiều vị trí trong prompt có thể được tính song song. **Decode** sinh tiếp từng token, dùng lại trạng thái từ các token đã có. Với cùng một yêu cầu, token sau phụ thuộc token trước.

Máy chủ thường lưu các vector key và value của từng lớp attention trong **KV cache**. Nhờ vậy, ở bước kế tiếp mô hình có thể dùng lại các key và value cũ. Khi mô hình xét toàn bộ ngữ cảnh (full attention), lượng dữ liệu cần đọc vẫn tăng theo chiều dài ngữ cảnh. Đầu vào dài đòi hỏi nhiều phép tính ở giai đoạn prefill. Khi xử lý một lô nhỏ, băng thông bộ nhớ thường giới hạn tốc độ decode. Cần đo trên phần cứng dự định dùng để xác định nút thắt thực tế.

Ba phép đo trả lời ba câu hỏi khác nhau.

| Chỉ số | Cách đo | Câu hỏi |
| --- | --- | --- |
| TTFT | Từ lúc gửi đến lúc nhận token đầu tiên | Người dùng chờ bao lâu để thấy phản hồi? |
| Thời gian giữa các token | Khoảng cách giữa hai token liên tiếp tại điểm đo | Văn bản có bị ngắt quãng? |
| Throughput | Tổng token đầu ra chia thời gian đo của cả hệ thống | Một máy phục vụ được bao nhiêu tải? |

Nếu ứng dụng nhận nhiều token trong cùng một gói dữ liệu, khoảng cách giữa các gói chỉ cho biết nhịp nhận dữ liệu. Ghi thêm thời điểm sinh token tại máy chủ để phân biệt độ trễ do mô hình với độ trễ do truyền dữ liệu.

## 2. Ước lượng trọng số và KV cache

Với trọng số lưu ở cùng độ chính xác, dung lượng thô là số tham số nhân số byte mỗi tham số. 8 tỷ tham số BF16 cần 16 tỷ byte, tương đương khoảng 14,90 GiB vì một GiB bằng $2^{30}$ byte.

Mô hình minh họa dùng full attention, không chia trạng thái qua nhiều GPU, không chia sẻ prefix và không giới hạn cửa sổ. Khi mọi lớp có cùng cấu trúc, dung lượng KV cache cho các phiên đang xử lý xấp xỉ

$$
M_{KV}=2 L H_{KV} D b \sum_{i=1}^{n} T_i.
$$

Kết quả tính theo byte. Hệ số 2 biểu thị key và value. $L$ là số lớp, $H_{KV}$ là số head key/value ở mỗi lớp, $D$ là số chiều mỗi head, $b$ là số byte mỗi phần tử cache. $T_i$ gồm token prompt và phần đã sinh được lưu của phiên thứ $i$. Với grouped-query attention, nhiều query head dùng chung một KV head. Dùng số query head ở đây sẽ tính dư.

```python
GIB = 2 ** 30
params = 8_000_000_000
weight_bytes = params * 2
per_token = 2 * 32 * 8 * 128 * 2


def kv_bytes(lengths):
    return per_token * sum(lengths)


def memory_ceiling(tokens_per_session):
    free = 24 * GIB - weight_bytes - 4 * GIB
    return max(0, free // kv_bytes([tokens_per_session]))


assert per_token == 128 * 1024
assert kv_bytes([4096, 4096]) == GIB
assert memory_ceiling(4096) == 10
assert memory_ceiling(8192) == 5
print(round(weight_bytes / GIB, 2), kv_bytes([4096] * 12) / GIB)
```

Mỗi token tốn 128 KiB. Một phiên 4.096 token cần 0,5 GiB. Mười hai phiên cần thêm 6 GiB. Giả định dành riêng 4 GiB cho runtime, workspace, activation tạm và phần dự phòng, tổng là 24,90 GiB. Trần tính theo bộ nhớ là 10 phiên dưới giả định này. Tải an toàn thực tế còn chịu giới hạn bởi độ trễ, phân mảnh, cách cấp phát và biến động chiều dài.

**Hai cách tính cho hai thời điểm.** Để lý giải đỉnh bộ nhớ đã quan sát, dùng số token thực sự đang được lưu và cách runtime cấp phát. Để quyết định nhận thêm phiên khi cam kết đủ chỗ đến cuối, dự trù cả số token còn có thể sinh. Chẳng hạn, 1.024 token prompt và tối đa 1.024 token mới cần dự trù 2.048 vị trí. [Transformers phân biệt cache động và cache cấp phát trước](https://huggingface.co/docs/transformers/en/kv_cache). Với cache tĩnh, kiểm tra kích thước đã cấp phát dù nhiều vị trí chưa có dữ liệu.

## 3. Ba cách tăng năng lực phục vụ

**Batching.** Với một lô cố định, các yêu cầu ngắn có thể phải chờ yêu cầu dài nhất. Khi ghép lô liên tục (continuous batching), máy chủ có thể thay phiên đã hoàn tất bằng một phiên mới giữa hai bước sinh token. Nếu nhận quá nhiều prompt dài trong một lượt, các phiên đang decode có thể chờ lâu. Thử giới hạn tổng token mỗi lượt và chia nhỏ prefill nếu runtime hỗ trợ.

**Cấp phát theo khối.** PagedAttention quản lý KV cache theo block, giúp tránh việc phải tìm một vùng nhớ lớn liên tục cho mỗi phiên. Block cuối có thể còn chỗ trống. Với block 16 token và phiên 33 token cần 3 block, 15 vị trí chưa dùng. Khi dự toán, làm tròn lên từng phiên theo chính sách cấp phát thực tế.

**Quantization.** Lưu trọng số 4 bit cho 8 tỷ tham số cho con số lý tưởng 4 tỷ byte, xấp xỉ 3,73 GiB. Hệ số tỉ lệ, dữ liệu mô tả và các lớp giữ độ chính xác cao hơn đều chiếm thêm bộ nhớ. Nén trọng số không tự đổi định dạng KV cache. Khả năng tăng tốc còn phụ thuộc kernel và phần cứng. Chấm lại đặc biệt kỹ các trường nhạy với lỗi nhỏ như mã đơn, ngày và số tiền.

## 4. Một benchmark đáng tin

Dùng cùng một tập đầu vào có cả câu ngắn, vừa và dài. Chạy thử với 1, 4 rồi 8 yêu cầu đồng thời. Giữ cố định phiên bản runtime, phần cứng, giới hạn token, cách giải mã và phân phối yêu cầu. Ghi tách lúc khởi động lạnh và sau warm-up. Nêu rõ tải được gửi theo lịch cố định hay chỉ gửi tiếp khi nhận được phản hồi.

Báo cáo số yêu cầu hoàn thành, lỗi, p50/p95 TTFT, độ trễ toàn phần, token/giây, đỉnh VRAM và điểm chất lượng. Nếu quá tải, giới hạn chiều dài, xếp hàng có hạn hoặc trả tín hiệu thử lại. Một cấu hình đạt nhiều token/giây hơn có thể khiến ít yêu cầu hoàn tất đúng hẹn hơn.

## Bài tập

Tám người cùng gửi prompt 4.096 token, mỗi người có thể nhận thêm 2.048 token. Nếu muốn dành trước đủ KV cache cho mọi người theo mô hình trên, máy có đủ không? Tìm số phiên tối đa theo dự toán.

<details>
<summary>Xem lời giải</summary>

Mỗi phiên có tối đa 6.144 token, tương ứng 0,75 GiB. Tám phiên cần 6 GiB, vượt phần còn lại khoảng 5,10 GiB. Dự toán cho phép 6 phiên. Thử `memory_ceiling(6144)` để kiểm tra. Cần đo lại trước khi áp dụng hạn mức thực tế.

</details>

**Đạt khi** bạn tính được trọng số và KV cache riêng, chỉ ra giả định có thể làm sai dự toán và lập được bảng đo để chọn mức đồng thời.

## Đọc tiếp

- [Hugging Face – Các chiến lược KV cache](https://huggingface.co/docs/transformers/en/kv_cache)
- [Hugging Face – Continuous batching](https://huggingface.co/docs/transformers/en/continuous_batching)
- [Kwon và cộng sự – PagedAttention](https://arxiv.org/abs/2309.06180)
- [Hugging Face – Quantization](https://huggingface.co/docs/transformers/en/quantization/overview)

<a id="bao-gia"></a>

## Báo giá B2B · GPU rẻ hơn API ở mức tải nào?

Một dịch vụ tính 180 đồng mỗi yêu cầu đã tính cả thử lại. Máy tự vận hành tốn 36.000 đồng mỗi giờ chạy và 30 đồng biến phí mỗi yêu cầu. Giả sử hai bên cho cùng chất lượng và mọi yêu cầu đều thành công.

**Bạn sẽ xử lý thế nào?** Tính điểm hòa vốn và chi phí mỗi yêu cầu ở mức 60 và 300 yêu cầu/giờ. Nêu ba phép đo trước khi chọn máy.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Điểm hòa vốn là 36.000 / (180 − 30) = 240 yêu cầu/giờ. Tự chạy ở hai mức lần lượt tốn 630 và 150 đồng mỗi yêu cầu. Đo công suất dưới tải đỉnh, p95 với thư dài và tỷ lệ thành công sau kiểm tra. Nếu máy thứ hai phải chạy dự phòng cả giờ thì chi phí cố định gấp đôi. Đây là giả định của bài, không phải bảng giá nhà cung cấp.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 18 →](18-system-design.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Nếu gấp đôi số phiên có cùng độ dài ngữ cảnh, dùng chung trọng số và mỗi phiên giữ KV riêng, phần bộ nhớ nào tăng gấp đôi?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Phần KV của các phiên.** Chỉ có một bản trọng số. Không thể suy ra tổng bộ nhớ cũng tăng gấp đôi.

</details>

**Bài tự làm** · Tính dung lượng ở hai mức đồng thời, tách trọng số khỏi KV.

[Đối chiếu bài 17 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-17)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 17 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 17`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 17`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Tính bộ nhớ khi nhiều phiên dùng chung tiền tố](../deep/serving.md)

</details>

---

Bài 18 dùng giới hạn tài nguyên này để quyết định cách xếp hàng khi tải tăng.

**[Bài tiếp theo · 18 · Thiết kế hệ thống →](18-system-design.md)**

[← 16](16-finetuning.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **17/40**
