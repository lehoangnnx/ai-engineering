# I1 · Một GPU có đủ cho tám phiên làm việc cùng lúc?

**37/40** · [← W2](workflows-lab.md) · [Mục lục](../practice/map.md#chang-6) · [I2 →](serving-lab.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Một thư dài chiếm bao nhiêu KV cache?](#bao-gia)

Tám nhân viên mở trợ lý cùng lúc. Mỗi người gửi 4.096 token, trong đó 3.072 token đầu mô tả công cụ và quy định của tổ chức. Phần còn lại là nội dung riêng của từng yêu cầu. Mỗi câu trả lời được phép dài đến 2.048 token. Máy có một GPU 24 GiB.

Ở [bài 17](../lessons/17-inference.md), nếu dành trước đủ bộ nhớ cho cả tám phiên, bạn sẽ thiếu khoảng 0,9 GiB. Một kỹ sư đề xuất dùng chung phần đầu của mỗi yêu cầu. **Điều gì phải đúng để cách này có hiệu quả? Nếu cả tám yêu cầu đến khi bộ nhớ đệm còn trống thì sao?**

Dành 75–90 phút để tự tính, chạy hai ví dụ và viết quyết định tiếp nhận yêu cầu. Các số liệu về trợ lý dưới đây là giả định. Hai đoạn Python chạy độc lập bằng thư viện chuẩn từ phiên bản 3.9. Tài liệu kỹ thuật được đối chiếu ngày 01/01/2027.

## 1. Từ câu lệnh đến token đầu tiên

Giả sử mô hình Transformer chỉ có phần giải mã, dùng attention nhân quả trên toàn bộ ngữ cảnh và sinh từng token một. Tạm bỏ qua việc sinh trước nhiều token ứng viên.

| Thời điểm | Mô hình phải làm gì? | Dữ liệu giữ lại |
|---|---|---|
| Nhận câu lệnh | Chuyển văn bản, mẫu hội thoại và mô tả công cụ thành dãy mã token | Dãy mã theo đúng thứ tự |
| **Prefill** | Xử lý các vị trí của đầu vào, lấy điểm số ở vị trí cuối để chọn token đầu ra thứ nhất | Khóa và giá trị (K, V) của các vị trí đầu vào ở từng lớp |
| **Decode** | Đưa token vừa chọn vào mô hình, dùng các K, V cũ cùng K, V mới để chọn token tiếp theo | Thêm K, V của vị trí vừa xử lý |
| Kết thúc | Trả kết quả, giải phóng phần bộ nhớ phiên không còn dùng | Một số khối có thể được giữ lại để phục vụ yêu cầu sau |

Nếu nhận 64 token đầu ra thì theo cách đếm trên, ta có một giai đoạn prefill và **63 bước decode**. Token cuối có thể chưa được đưa ngược vào mô hình. Khi dự trù bộ nhớ, bài này vẫn dành chỗ cho đủ 64 vị trí để có một cận trên đơn giản. Một giai đoạn prefill có thể kéo dài nhiều lượt chạy của bộ lập lịch. Xem cơ chế trong [Sarathi-Serve](https://arxiv.org/abs/2403.02310).

### Vì sao dùng lại được K, V?

Ở vị trí thứ 10, mặt nạ nhân quả chặn mọi token từ vị trí 11 trở đi. Khi nối thêm token thứ 11, biểu diễn của mười vị trí cũ không cần tính lại nếu toàn bộ điều kiện tính toán cũ được giữ nguyên. Truy vấn Q ở vị trí mới vẫn cần truy cập các khóa và giá trị liên quan trước đó.

Thử thay token thứ 2 nhưng giữ nguyên các token từ thứ 3 đến thứ 10. Các vị trí phía sau có thể đã nhận thông tin khác từ vị trí thứ 2 qua các lớp attention. Chỉ so phần đuôi giống nhau sẽ không đủ để xác nhận hai trạng thái tương đương. Đây là lý do cần kiểm tra **tiền tố**, tức dãy token giống hệt nhau tính liên tục từ đầu.

## 2. Một lựa chọn kiến trúc làm thay đổi dự toán bao nhiêu?

Giữ nguyên ví dụ của bài 17. Mô hình có 32 lớp, mỗi lớp có 32 đầu truy vấn, mỗi đầu có 128 chiều. Mỗi phần tử K hoặc V dùng 2 byte. Để so sánh, ta chỉ thay số đầu K, V và tính riêng bộ nhớ dành cho hai loại vector này.

| Kiến trúc | Số đầu K, V mỗi lớp | Số đầu Q dùng chung một cặp đầu K, V | KV cho một token qua 32 lớp | KV cho 6.144 token |
|---|---:|---:|---:|---:|
| Multi-head attention (MHA) | 32 | 1 | 512 KiB | 3 GiB |
| Grouped-query attention (GQA) | 8 | 4 | 128 KiB | 0,75 GiB |
| Multi-query attention (MQA) | 1 | 32 | 16 KiB | 0,09375 GiB |

Tự tính hàng GQA bằng $2 \times 32 \times 8 \times 128 \times 2 = 131\,072$ byte. Hai thừa số 2 lần lượt biểu thị số ma trận (K và V) và số byte của một phần tử. Bốn đầu truy vấn có thể nhận bốn kết quả khác nhau vì mỗi đầu vẫn tạo truy vấn riêng.

[GQA của Ainslie và cộng sự](https://arxiv.org/abs/2305.13245) mô tả cách huấn luyện để chuyển từ mô hình nhiều đầu sang cấu trúc dùng chung. Khi triển khai, hãy đọc cấu hình của mô hình đã chọn. Không thể tùy ý đổi số đầu K, V trong tệp cấu hình rồi kỳ vọng trọng số vẫn tương thích. Bảng trên chỉ so kích thước cache. Không suy từ đó ra tốc độ hoặc chất lượng của ba mô hình.

**Giới hạn của công thức.** Nếu có lớp chỉ nhìn một cửa sổ gần nhất, hãy tính chiều dài được giữ lại theo từng lớp. Nếu mô hình nén trạng thái thành biểu diễn ẩn khác, phải xem kích thước các tensor mà thư viện thực sự cấp phát. Khi chia mô hình qua nhiều GPU, cần biết trạng thái nào được chia và trạng thái nào được sao chép trên từng máy.

## 3. Ba cơ chế dễ gọi chung là “tối ưu attention”

| Cơ chế | Câu hỏi nó giải quyết | Điều vẫn phải trả giá |
|---|---|---|
| [FlashAttention](https://arxiv.org/abs/2205.14135) | Có thể chia phép tính thành các ô nhỏ để giảm lượng dữ liệu chuyển giữa bộ nhớ chính của GPU và bộ nhớ trong chip không? | Attention đầy đủ vẫn cần xét các cặp vị trí hợp lệ |
| [PagedAttention](https://arxiv.org/abs/2309.06180) | Có thể đặt các khối K, V ở những vùng nhớ rời nhau rồi tra bảng để đọc đúng thứ tự không? | Phải quản lý bảng khối, phần trống ở khối cuối và vòng đời khối dùng chung |
| [Prefix caching của vLLM](https://docs.vllm.ai/en/v0.36.0/design/prefix_caching/) | Phần đầu nào đã có K, V tương thích để yêu cầu mới bỏ qua một phần prefill? | Vẫn phải xử lý phần riêng và sinh câu trả lời. Khối cũ có thể đã bị thu hồi |

Một hệ thống có thể dùng cả ba cơ chế. Nếu bộ nhớ cạn vì số phiên quá lớn, giảm lưu lượng đọc ghi trong một phép attention chưa chắc giải phóng đủ chỗ cho các phiên. Nếu văn bản hiện lên chậm sau token đầu tiên, tăng tỷ lệ dùng lại tiền tố cũng chưa chắc cải thiện nhịp sinh.

### Từ vị trí logic đến khối vật lý

Chọn khối chứa 16 vị trí. Với GQA ở trên, một khối qua toàn bộ các lớp chiếm 16 × 128 KiB = 2 MiB. Giả sử hai phiên có 32 token đầu giống nhau, rồi mỗi phiên nhận một token khác. Khối 7 và 12 đã có sẵn khi phiên B bắt đầu.

```mermaid
flowchart TD
    A["Bảng khối của phiên A"] --> C["Khối 7 · vị trí 1–16"]
    B["Bảng khối của phiên B"] --> C
    A --> D["Khối 12 · vị trí 17–32"]
    B --> D
    A --> E["Khối 4 · vị trí 33 của A"]
    B --> F["Khối 9 · vị trí 33 của B"]
```

Có sáu mục trong hai bảng nhưng chỉ cần bốn khối vật lý, tổng 8 MiB. Mỗi khối cuối còn 15 chỗ trống. Với vị trí đánh số từ 1, phần nguyên của `(vị_trí - 1) / 16` cho chỉ số trong bảng, còn phần dư cho độ lệch trong khối. Vị trí 33 của B nằm ở ô 0 của khối 9.

Nếu A kết thúc trước, khối 7 và 12 vẫn còn B tham chiếu. Khi không còn phiên nào cần một khối, hệ thống có thể giữ nội dung để tái sử dụng cho đến lúc cần chỗ trống. Vì vậy, **bộ nhớ còn chứa dữ liệu cũ** và **bộ nhớ đang bị các phiên giữ** là hai đại lượng khác nhau.

## 4. Tám phiên vừa hay không vừa?

Giả sử mô hình có 8 tỷ tham số, mỗi tham số 2 byte. Dành riêng 4 GiB cho phần còn lại của hệ thống. Đây là số giả định cho bài toán, không phải mặc định của vLLM. Số khối KV tối đa còn lại là phần nguyên của phép chia

$$
\frac{24 \times 2^{30} - 16 \times 10^9 - 4 \times 2^{30}}{2 \times 2^{20}}.
$$

Một phiên cần tối đa 384 khối. Tiền tố chung 3.072 token chiếm 192 khối. Nếu có hai tổ chức, mỗi tổ chức bốn phiên, mỗi tổ chức đã có sẵn một bản tiền tố riêng và mọi phiên trong tổ chức đó dùng lại được bản này, cần bao nhiêu khối?

**Dự đoán trước khi chạy** · Nếu từ hai tổ chức tăng lên sáu tổ chức mà vẫn chỉ có tám phiên, yêu cầu bộ nhớ có đổi không?

```python
from math import ceil

GiB = 2**30
block = 16
bytes_per_token = 2 * 32 * 8 * 128 * 2
page = block * bytes_per_token
capacity = (24 * GiB - 8_000_000_000 * 2 - 4 * GiB) // page

def reserve(groups, shared_tokens=3072, sessions=8):
    assert 1 <= groups <= sessions and 0 <= shared_tokens <= 4096
    whole = shared_tokens // block
    per_session = ceil((4096 + 2048) / block)
    return groups * whole + sessions * (per_session - whole)

assert capacity == 2610
assert reserve(2) == 1920
assert reserve(5) <= capacity < reserve(6)
assert reserve(8) == reserve(2, 0) == 3072
assert reserve(2, 3071) == 1926
for groups in (1, 2, 5, 6, 8):
    pages = reserve(groups)
    print(groups, pages, pages * page / GiB, pages <= capacity)
```

<details>
<summary>Đối chiếu dự toán và tìm giả định dễ vỡ nhất</summary>

| Số nhóm dùng chung | Số khối | Dung lượng KV | Vừa trong 2.610 khối? |
|---:|---:|---:|---|
| 1 | 1.728 | 3,375 GiB | Có |
| 2 | 1.920 | 3,75 GiB | Có |
| 5 | 2.496 | 4,875 GiB | Có |
| 6 | 2.688 | 5,25 GiB | Không |
| 8 | 3.072 | 6 GiB | Không |

Hai tổ chức cần 2 × 192 khối chung và 8 × 192 khối riêng. Nếu chỉ còn 3.071 token đầu trùng nhau, mỗi tổ chức chỉ dùng chung được 191 khối trọn vẹn. Mỗi phiên cần thêm một khối riêng, trong khi phần chung giảm hai khối. Chênh lệch là sáu khối, tương đương 12 MiB.

Nếu cả tám phiên vào cùng lúc khi chưa có khối nào được tính xong, hệ thống có thể phải tính và lưu trùng. Cột “Vừa” chỉ có giá trị khi điều kiện chia sẻ thực sự được đáp ứng. Trong trường hợp xấu nhất của ví dụ, chỉ có thể dành trước trọn hạn mức cho sáu phiên. Có thể cho các phiên còn lại xếp hàng, hoặc chỉ nhận thêm sau khi xác nhận các khối thực tế đã dùng chung được.

</details>

### Tự tính khoản chênh chỉ một token

Một phiên giữ 3.073 token trong các khối 16 vị trí. Cần 193 khối để chứa chúng. Khối cuối mới dùng một vị trí, còn 15 vị trí đã cấp phát. Với 128 KiB KV mỗi token, phần dư là 1.920 KiB, tức 1,875 MiB. Nếu phiên ấy tiếp tục sinh, 15 vị trí này có thể được dùng dần.

Đừng đồng nhất **phần trống đã cấp phát** với **phần tiền tố không thể dùng chung**. Hai phiên cùng bắt đầu bằng 3.073 token có thể chia sẻ 192 khối đầy theo giả định của bài. Mỗi phiên vẫn cần chỗ cho phần riêng. Nếu token khác nhau đầu tiên nằm ở vị trí 3.072 tính từ 1, hãy tính lại số khối đầy giống nhau từ đầu. Theo [thiết kế prefix cache của vLLM](https://docs.vllm.ai/en/stable/design/prefix_caching/), cần xem cả thông tin đi kèm khối và điều kiện cách ly khi dùng lại.

**Tự kiểm.** Nếu giảm hạn mức đầu ra 1 token ở một phiên đang dự trù 6.144 token, số khối dự trù chưa đổi. Hãy tính mức giảm nhỏ nhất giúp giải phóng một khối trước khi đề nghị thay hạn mức cho khách.

## 5. Một token đổi chỗ có thể làm mất bao nhiêu lượt tính?

Trong [thiết kế vLLM 0.36.0](https://docs.vllm.ai/en/v0.36.0/design/prefix_caching/), việc nhận diện một khối dựa vào cả tiền tố phía trước, mã token của khối và thông tin bổ sung như bộ điều chỉnh LoRA hay dữ liệu đa phương thức. Khi tái sử dụng qua tiền tố, hệ thống chỉ lưu để dùng chung các khối đã đầy. [RadixAttention trong SGLang](https://www.lmsys.org/blog/2024-01-17-sglang/) minh họa hướng khác, tổ chức các tiền tố dưới dạng cây nén và tìm nhánh chung dài nhất. Hai cách cùng khai thác trật tự token, nhưng cách quản lý và thu hồi khác nhau.

**Bài thử.** Đã có một bản tiền tố trong bộ nhớ. Một yêu cầu mới thay mã phiên ở đầu, giữa hoặc sau toàn bộ phần chung. Dự đoán số token có thể bỏ qua trong mỗi trường hợp. Ví dụ dùng dãy số làm mã token đã tách sẵn và giả định luôn còn phần riêng cần xử lý.

```python
def reusable(stored, incoming, old_scope, new_scope, block=16):
    if old_scope != new_scope:
        return 0
    matched = 0
    for left, right in zip(stored, incoming):
        if left != right:
            break
        matched += 1
    return matched // block * block

prefix = list(range(3072))
incoming = prefix + [8100] * 1024
scope = ("sen", "model-7", "adapter-2")
for position, expected in [(0, 0), (17, 16), (3071, 3056), (3072, 3072)]:
    modified = incoming.copy()
    modified[position] = 9999
    hit = reusable(prefix, modified, scope, scope)
    assert hit == expected
    print(position, hit)

assert reusable(prefix, incoming, scope, ("mai", "model-7", "adapter-2")) == 0
```

<details>
<summary>Vì sao chỉ số 17 cho phép dùng lại 16 token?</summary>

Chỉ số bắt đầu từ 0. Trước token bị đổi có 17 vị trí giống nhau, đủ một khối 16 token. Khối thứ hai đã khác. Dù các khối sau chứa cùng mã token, tiền tố trước chúng đã thay đổi. Chỉ số 3.072 nằm ngoài phần chung nên vẫn dùng được 192 khối.

Hàm trên tính giới hạn lý tưởng cho tiền tố đã có sẵn. Nếu **toàn bộ** câu lệnh trùng khớp, một số đường thực thi vẫn phải tính lại phần cuối để lấy điểm số cho token tiếp theo. Đọc ghi chú trong hàm `get_computed_blocks` của [trình quản lý KV của vLLM](https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/kv_cache_manager.py). Đây là liên kết tới nhánh phát triển, hãy kiểm tra lại đúng phiên bản đang dùng.

</details>

### Ca thực tế · Công cụ rà soát mã của Cloudflare

Trong [bài viết ngày 19/10/2026](https://blog.cloudflare.com/obsessive-inference-optimization), Cloudflare mô tả hệ thống rà soát mã có hàng nghìn token chung. Đường dẫn làm việc và ngày chạy lại nằm trước điểm đánh dấu lưu cache. Vì vậy, hai lần rà soát ở hai kho mã khác nhau khó dùng lại phần chung. Nhóm kỹ sư tách chỉ dẫn ổn định khỏi thông tin môi trường và điều chỉnh vị trí lưu. Theo biểu đồ của nhóm, tỷ lệ yêu cầu đầu tiên đọc được cache tăng từ khoảng 14–26% lên 91–99,5%.

Đơn vị ở đây là **yêu cầu đầu phiên có đọc được cache**. Một yêu cầu dùng lại 16 trong 4.096 token và một yêu cầu dùng lại 3.072 trong 4.096 token đều được tính là một lần đọc thành công. Chi phí tiết kiệm được có thể rất khác. Cloudflare còn thay đổi mô hình, mức suy luận và số lần gọi. Không thể quy toàn bộ mức giảm chi phí cho một thay đổi về tiền tố. Cách đặt điểm lưu của nhà cung cấp trong bài viết cũng khác cơ chế tự quản lý khối của vLLM.

### Thực hành với một ứng dụng nhiều tổ chức

1. Chỉ đưa lên đầu phần chỉ dẫn ổn định được phép dùng chung. Xem lại [thứ tự ưu tiên và nguồn dữ kiện](../agents/02-context.md). Sau khi sắp xếp lại, chạy lại bộ kiểm tra chất lượng vì thay đổi thứ tự có thể làm đổi câu trả lời.
2. Lấy phạm vi truy cập từ phiên đã xác thực. Tách vùng dùng lại cache theo chính sách. Với vLLM, đọc mục `cache_salt` trong tài liệu thiết kế ở trên. Kiểm tra quyền truy xuất dữ liệu, phê duyệt và quyền sử dụng công cụ riêng ở phía máy chủ.
3. Ghi ba số cho cùng một đợt thử gồm tỷ lệ yêu cầu có dùng lại, tỷ lệ token được dùng lại và số yêu cầu đúng hạn. Thử lại khi đổi phiên bản chỉ dẫn, đổi bộ điều chỉnh mô hình và khởi động lại máy chủ.

**Bài nộp** · Thiết kế cho sáu tổ chức dùng tám phiên. Giả sử các nhóm có nhiều phiên đều chia sẻ cùng số khối trong nội bộ nhóm. Hãy tìm độ dài tiền tố chung tối thiểu, tính theo khối 16 token, để đủ bộ nhớ khi giữ trọn hạn mức. Nếu quy định của từng tổ chức chỉ dài 3.072 token, bạn sẽ làm gì?

<details>
<summary>Đáp án và quyết định tiếp nhận</summary>

Gọi số khối chung mỗi nhóm là $p$. Tổng số khối là $8 \times 384 - (8 - 6)p$. Để không vượt 2.610 khối, cần $p \ge 231$, tức 3.696 token trùng nhau trong từng nhóm có nhiều phiên. Với 230 khối, tổng là 2.612, vẫn thiếu hai khối.

Nếu độ dài trùng nhau khác nhau giữa các nhóm, với $n_i$ phiên trong nhóm $i$ cùng dùng $p_i$ khối và không chia sẻ thêm giữa các nhóm con, điều kiện là $\sum_i (n_i-1)p_i \ge 462$. Chẳng hạn hai nhóm hai phiên lần lượt dùng chung 230 và 232 khối vẫn đủ. Nếu cả hai chỉ trùng 3.072 token, mỗi nhóm tiết kiệm 192 khối, còn thiếu 78 khối.

Không chèn thêm văn bản vô ích để đạt con số này. Phép tính giả định tổng đầu vào vẫn là 4.096 token. Nếu không có đủ phần thật sự trùng nhau, hãy giới hạn số yêu cầu đang chạy, thương lượng độ dài đầu ra hoặc đổi cấu hình phục vụ. Ghi riêng phương án khi cache chưa sẵn sàng.

</details>

**Qua bài khi** bạn phân biệt được số token theo từng phiên với số khối thực sự chiếm bộ nhớ, nêu được điều kiện dùng chung và có phương án xử lý khi dự đoán sai. Sang [phần 2](serving-lab.md) để kiểm tra liệu đủ bộ nhớ có đồng nghĩa với trả lời đúng hạn hay không.

<a id="bao-gia"></a>

## Báo giá B2B · Một thư dài chiếm bao nhiêu KV cache?

Mô hình giả định có 32 lớp, 8 KV head mỗi lớp, chiều mỗi head là 128 và mỗi phần tử 2 byte. Một phiên giữ 8.192 token. Nhóm định mở 16 phiên trên GPU 24 GiB với trọng số đã chiếm 12 GiB.

**Bạn sẽ xử lý thế nào?** Tính bộ nhớ cho riêng cache K và V. Đề xuất một giới hạn nhận tải có thể thử trước khi mua thêm máy.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Mỗi token cần 2 × 32 × 8 × 128 × 2 = 131.072 byte. Một phiên đủ dài dùng 1 GiB, 16 phiên cần 16 GiB. Tổng 28 GiB đã vượt dung lượng trước khi tính vùng tạm. Giới hạn tổng token đang hoạt động và dành chỗ cho phần sinh tiếp. Thử 8 phiên dài rồi đo đỉnh bộ nhớ, phân mảnh và độ trễ thay vì coi 12 phiên là mức an toàn.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống I2 →](serving-lab.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Mỗi khối chứa 16 token. Một phiên có 17 token, không dùng chung khối. Cần mấy khối và còn trống bao nhiêu vị trí?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**2 khối và 15 vị trí trống.** Phải cấp cả khối thứ hai cho token thứ 17.

</details>

**Bài tự làm** · Dự toán bộ nhớ KV và đo phần dư do cấp phát theo khối.

[Đối chiếu bài I1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-i1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic I1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic I1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done I1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Ôn attention](../lessons/06-transformers.md) · [Ôn cách tính bộ nhớ](../lessons/17-inference.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

I2 dùng giới hạn bộ nhớ và thời gian chờ để so các cách xếp lịch.

**[Bài tiếp theo · I2 · Lập lịch phục vụ mô hình →](serving-lab.md)**

[← W2](workflows-lab.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **37/40**
