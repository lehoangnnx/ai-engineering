# 06 · Transformer dự đoán token tiếp theo như thế nào?

[← Mục lục](../README.md)

“Hóa đơn chưa gửi” và “chưa gửi hóa đơn” có thể cùng ý. “Khách gọi nhân viên” và “nhân viên gọi khách” lại đảo vai trò dù cùng các từ. Để xử lý ngôn ngữ, mô hình cần biểu diễn cả nội dung, vị trí lẫn quan hệ giữa các phần của câu.

## Mục tiêu

- Phân biệt từ, token, ID và embedding.
- Tính một hàng attention bằng tay và giải thích mặt nạ nhân quả.
- Phân biệt huấn luyện trước, điều chỉnh theo chỉ dẫn, học từ phản hồi và giải mã.
- Chọn cách sinh văn bản phù hợp với tác vụ, nhận ra giới hạn của điểm xác suất.

<a id="tokens"></a>

## 1. Từ văn bản đến dãy số

Một **tokenizer** chuyển văn bản thành dãy đơn vị mà mô hình có thể xử lý. Tùy bộ tách, một token có thể là một phần từ, một chuỗi có khoảng trắng, một dấu câu hoặc một nhóm byte. Số từ tiếng Việt và số token không có tỷ lệ chuyển đổi cố định.

Xét ví dụ nhỏ để hiểu cách học từ vựng **Byte-Pair Encoding** (BPE). Bắt đầu với ba lần xuất hiện của `ma` và hai lần của `mat`. Nếu coi mỗi ký tự là một đơn vị, cặp `m a` xuất hiện năm lần và `a t` xuất hiện hai lần. Ghép cặp phổ biến nhất cho ta token `ma`. Từ `mat` lúc này có thể tách thành `ma` và `t`. Quy trình diễn ra nhiều lần với giới hạn từ vựng. Đây là ví dụ ký tự đơn giản, chưa mô phỏng đầy đủ bước xử lý byte, khoảng trắng hay ký hiệu đặc biệt.

Mỗi token được ánh xạ sang ID, sau đó tra bảng embedding. Bộ từ vựng và thứ tự ID phải khớp với mô hình. Khi tính ngân sách ngữ cảnh, cần tính cả hướng dẫn, lịch sử, tài liệu, định nghĩa công cụ và phần dự kiến dành cho đầu ra theo quy định của mô hình cụ thể.

## 2. Một lớp attention làm gì?

Xét mô hình sinh văn bản kiểu decoder-only. Gọi $X$ là ma trận biểu diễn $T$ vị trí, mỗi vị trí có $d$ chiều. Thông tin vị trí có thể được cộng vào embedding hoặc đưa vào truy vấn và khóa bằng phép biến đổi phụ thuộc vị trí.

Mỗi đầu attention tạo ba ma trận bằng các phép chiếu học được.

| Ma trận | Kích thước | Cách hiểu |
| --- | --- | --- |
| $Q=XW_Q$ | $T\times d_k$ | Truy vấn của mỗi vị trí |
| $K=XW_K$ | $T\times d_k$ | Khóa để so khớp với truy vấn |
| $V=XW_V$ | $T\times d_v$ | Nội dung sẽ được tổng hợp |

$$
A=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right),\qquad H=AV.
$$

$QK^\top$ cho ma trận $T\times T$. Hàng $i$ chứa điểm so khớp giữa truy vấn ở vị trí $i$ và mọi khóa. Chia cho $\sqrt{d_k}$ giúp kiểm soát độ lớn điểm khi số chiều tăng. Mặt nạ nhân quả $M$ cộng 0 cho vị trí được phép và $-\infty$ cho vị trí tương lai. Softmax biến từng hàng thành các trọng số không âm có tổng bằng 1.

### Thử tính ở vị trí thứ hai

Giả sử truy vấn một chiều bằng 1, ba khóa là $0,\ln2,10$ và ba giá trị là $2,8,100$. Ở vị trí thứ hai, khóa thứ ba bị che dù có điểm rất lớn. Hai trọng số còn lại tỷ lệ với $e^0$ và $e^{\ln2}$, tức 1 và 2. Đầu ra là $2/3+16/3=6$.

```python
from math import exp, isclose, log, sqrt

def softmax(scores):
    highest = max(scores)
    weights = [exp(s - highest) for s in scores]
    total = sum(weights)
    return [w / total for w in weights]

query, keys, values = 1.0, [0.0, log(2), 10.0], [2.0, 8.0, 100.0]
position, dim = 1, 1  # Chỉ số 1 là token thứ hai
scores = [query * key / sqrt(dim) if i <= position else -float("inf")
          for i, key in enumerate(keys)]
weights = softmax(scores)
output = sum(w * v for w, v in zip(weights, values))
assert weights[2] == 0 and isclose(output, 6.0)
print([round(w, 3) for w in weights], output)  # [0.333, 0.667, 0.0] 6.0
```

Trừ điểm lớn nhất trước khi lấy hàm mũ giúp tránh tràn số mà vẫn giữ tỷ lệ. Ví dụ luôn có ít nhất một khóa hợp lệ. Nếu che hết cả hàng, cần xử lý riêng vì chuẩn hóa không còn xác định.

## 3. Ghép các khối và huấn luyện

**Multi-head attention** cho phép nhiều bộ tham số tổng hợp thông tin song song. Kiến trúc thông thường ghép các đầu rồi chiếu về chiều ẩn. Mạng truyền thẳng áp dụng cho từng vị trí tiếp tục biến đổi đặc trưng. Đường nối tắt cộng đầu vào của khối vào đầu ra biến đổi, còn chuẩn hóa giúp ổn định huấn luyện. Các khối lặp nhiều lần trước khi chiếu sang điểm số của toàn bộ từ vựng.

**Nếu các chuỗi trong cùng một lô dài khác nhau thì sao?** Có thể chèn token đệm (PAD) để chúng cùng chiều dài. Với `[A, B, C, PAD]`, chỉ xét ba query thật. Mỗi query chỉ được dùng key thật ở vị trí hiện tại hay trước nó. Hãy vẽ bảng trước khi mở kết quả.

<details>
<summary>Xem mặt nạ kết hợp</summary>

| Query / Key | A | B | C | PAD |
|---|---|---|---|---|
| A | Cho | Chặn | Chặn | Chặn |
| B | Cho | Cho | Chặn | Chặn |
| C | Cho | Cho | Cho | Chặn |

Có 1, 2, 3 ô hợp lệ theo từng hàng. Dời PAD lên đầu chuỗi thì chỉ mặt nạ nhân quả sẽ cho A nhìn thấy PAD. Cần chặn key đệm riêng. Khi tính loss cũng loại các nhãn đệm. Tránh tự tính softmax cho hàng chỉ gồm điểm âm vô cùng.

</details>

Transformer gốc có cả encoder và decoder. Encoder có thể nhìn ngữ cảnh hai phía trong tác vụ hiểu văn bản. Phần tính ở trên chỉ minh họa một đầu self-attention có mặt nạ của mô hình sinh.

| Giai đoạn | Tín hiệu học hoặc thao tác | Tham số có thay đổi? |
| --- | --- | --- |
| Pretraining tự hồi quy | Dùng token trước để dự đoán token kế tiếp trên tập văn bản lớn | Có |
| Supervised fine-tuning (SFT) | Học từ các cặp chỉ dẫn và câu trả lời mẫu | Có, toàn bộ hoặc một phần |
| Học từ sở thích | Dùng đánh giá so sánh để ưu tiên câu trả lời được chọn | Có |
| Suy luận | Dùng tham số đã học, prompt và ngữ cảnh hiện tại để sinh | Thông thường không |

Ví dụ huấn luyện với dãy `[BOS, xin, chào, EOS]`, đầu vào là `[BOS, xin, chào]` và mục tiêu dịch sang một vị trí thành `[xin, chào, EOS]`. Mặt nạ cho phép tính các vị trí song song mà không nhìn trước đáp án. Trong một cách triển khai RLHF, người đánh giá xếp hạng nhiều câu trả lời, nhóm phát triển học mô hình phần thưởng rồi tối ưu chính sách bằng học tăng cường. Sở thích của người đánh giá không bảo đảm mọi phát biểu đều đúng.

## 4. Giải mã quyết định văn bản thực sự xuất hiện

Tại mỗi bước sinh, mô hình tạo một điểm chưa chuẩn hóa (logit) cho từng token. **Greedy** chọn token điểm cao nhất từng bước. **Sampling** lấy mẫu theo xác suất, có thể điều chỉnh bằng nhiệt độ $\tau>0$ qua $\operatorname{softmax}(z/\tau)$. Với logits $(0,\ln2)$, xác suất token thứ hai là $2/3$ khi $\tau=1$, tăng lên $4/5$ khi $\tau=0.5$.

**Top-p** giữ tập nhỏ nhất theo thứ tự xác suất giảm dần đạt tổng ít nhất $p$, rồi chuẩn hóa lại để lấy mẫu. Với trích xuất dữ liệu, ưu tiên cấu hình ít biến thiên, kiểm tra schema và đối chiếu giá trị với nguồn. Với việc đề xuất nhiều tiêu đề, thử lấy mẫu rồi chấm độ đa dạng và mức phù hợp.

## Lỗi thường gặp

- Ước lượng chi phí từ số ký tự rồi bỏ qua token công cụ và lịch sử.
- Đọc trọng số attention như bằng chứng một nguồn đúng. Hãy kiểm tra câu trả lời trực tiếp với tài liệu.
- Giảm nhiệt độ để sửa dữ kiện sai. Phân phối tập trung hơn vẫn có thể ưu tiên đáp án sai.

## Bài tập

1. Trong ví dụ attention, tăng giá trị thứ ba lên một triệu. Đầu ra ở vị trí thứ hai thay đổi thế nào?
2. Tăng độ dài dãy từ 128 lên 256. Số phần tử trong ma trận điểm attention đầy đủ của một đầu tăng bao nhiêu lần?
3. Xác suất các token giảm dần là 0,5, 0,3, 0,15 và 0,05. Với top-p bằng 0,75, xác suất sau chuẩn hóa là gì?

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Trọng số thứ ba vẫn bằng 0 vì mặt nạ. Đầu ra vẫn là 6. Thử bỏ điều kiện che để thấy tương lai ảnh hưởng mạnh đến kết quả ra sao.
2. Từ 16.384 lên 65.536 phần tử, tức bốn lần. Đây là kích thước ma trận đầy đủ. Triển khai tối ưu có thể tránh lưu toàn bộ ma trận cùng lúc.
3. Token đầu chỉ đạt 0,5. Hai token đầu cộng thành 0,8 nên dừng. Chia mỗi xác suất cho 0,8, được 0,625 và 0,375. Hai token còn lại có xác suất 0.

</details>

## Khi nào học tiếp?

Bạn có thể mô tả đường đi từ chuỗi đến logits, tính một hàng attention, phân biệt học tham số với thay đổi ngữ cảnh và thiết kế kiểm thử đầu ra độc lập với cách giải mã.

## Đọc thêm

- [Hugging Face · Byte-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/chapter6/5)
- [Vaswani và cộng sự · Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [Hugging Face · Generation strategies](https://huggingface.co/docs/transformers/generation_strategies)
- [Ouyang và cộng sự · Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155)

<!-- nav -->

---

[← Bài 05](05-deep-learning.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 07 →](07-llm-apis.md)

**Kiểm tra sau bài** · Vẽ mặt nạ cho một chuỗi có padding và chỉ ra ô bị chặn. [Tự ôn 06](../practice/README.md) với lệnh `python3 practice/study.py --topic 06 --quiz` từ gốc repo.
