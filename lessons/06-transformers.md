# 06 · Transformer dự đoán token tiếp theo như thế nào?

**06/40** · [← 05](05-deep-learning.md) · [Mục lục](../practice/map.md#chang-1) · [07 →](07-llm-apis.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Phần nào của chuỗi email bị cắt?](#bao-gia)

“Hóa đơn chưa gửi” và “chưa gửi hóa đơn” có thể diễn đạt cùng một ý. Nhưng trong hai câu “khách gọi nhân viên” và “nhân viên gọi khách”, chỉ cần đổi vị trí các từ là người gọi và người nhận cuộc gọi đã đổi vai. Làm thế nào để mô hình nhận biết cả nội dung, vị trí và quan hệ giữa các phần của câu?

## Mục tiêu

- Phân biệt từ, token, ID và embedding.
- Tính một hàng attention bằng tay và giải thích mặt nạ nhân quả.
- Phân biệt huấn luyện trước, điều chỉnh theo chỉ dẫn, học từ phản hồi và giải mã.
- Chọn cách sinh văn bản phù hợp với tác vụ, nhận ra giới hạn của điểm xác suất.

<a id="tokens"></a>

## 1. Từ văn bản đến dãy số

**Bộ tách token** (tokenizer) chia văn bản thành các đơn vị mà mô hình có thể xử lý. Tùy bộ tách, một token có thể là một phần của từ, một chuỗi chứa cả khoảng trắng, một dấu câu hoặc một nhóm byte. Vì vậy, không có tỷ lệ cố định để đổi số từ tiếng Việt sang số token.

Hãy xem cách thuật toán **Byte-Pair Encoding** (BPE) xây dựng bộ từ vựng. Giả sử dữ liệu gồm ba lần xuất hiện của `ma` và hai lần của `mat`. Nếu ban đầu mỗi ký tự là một đơn vị, cặp `m a` xuất hiện năm lần và `a t` xuất hiện hai lần. Ta ghép cặp phổ biến nhất thành token `ma`. Khi ấy, `mat` gồm hai token là `ma` và `t`. Thuật toán lặp lại bước đếm và ghép cặp cho đến khi đạt giới hạn đặt ra. Ví dụ này chỉ minh họa cách ghép ký tự, chưa xét cách xử lý byte, khoảng trắng hay ký hiệu đặc biệt.

Mỗi token được ánh xạ sang ID, sau đó tra bảng embedding. Bộ từ vựng và thứ tự ID phải khớp với mô hình. Khi tính ngân sách ngữ cảnh, cần tính cả hướng dẫn, lịch sử, tài liệu, định nghĩa công cụ và phần dự kiến dành cho đầu ra theo quy định của mô hình cụ thể.

## 2. Một lớp attention làm gì?

Xét mô hình sinh văn bản kiểu decoder-only. Gọi $X$ là ma trận biểu diễn $T$ vị trí, mỗi vị trí có $d$ chiều. Thông tin vị trí có thể được cộng vào embedding hoặc đưa vào truy vấn và khóa bằng phép biến đổi phụ thuộc vị trí.

Trong ví dụ này, mỗi đầu chú ý (attention head) học cách thực hiện ba phép chiếu. Có thể hiểu đơn giản là mỗi vị trí đặt một câu hỏi, cung cấp một khóa để các vị trí khác đối chiếu và mang một phần nội dung để tổng hợp.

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

Giả sử truy vấn một chiều bằng 1, ba khóa là $0,\ln2,10$ và ba giá trị tương ứng là $2,8,100$. Ở vị trí thứ hai, ta không được nhìn trước vị trí thứ ba nên phải che khóa thứ ba dù điểm của nó rất lớn. Hai trọng số còn lại tỷ lệ với $e^0$ và $e^{\ln2}$, tức 1 và 2. Sau khi chuẩn hóa, ta được $1/3$ và $2/3$. Đầu ra là $2/3+16/3=6$.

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

**Nếu các chuỗi trong cùng một lô có độ dài khác nhau thì sao?** Ta có thể chèn token đệm (PAD) để các chuỗi dài bằng nhau. Với `[A, B, C, PAD]`, hãy xét ba truy vấn ứng với A, B và C. Mỗi truy vấn chỉ được dùng khóa của token có nội dung ở vị trí hiện tại hoặc trước đó. Thử vẽ bảng các vị trí được phép trước khi xem đáp án.

<details>
<summary>Xem mặt nạ kết hợp</summary>

| Query / Key | A | B | C | PAD |
|---|---|---|---|---|
| A | Cho | Chặn | Chặn | Chặn |
| B | Cho | Cho | Chặn | Chặn |
| C | Cho | Cho | Cho | Chặn |

Ba hàng lần lượt có 1, 2 và 3 ô hợp lệ. Nếu chuyển PAD lên đầu chuỗi, mặt nạ nhân quả vẫn cho A nhìn thấy PAD vì PAD đứng trước A. Do đó, ta cần chặn riêng các khóa ứng với phần đệm và bỏ qua nhãn đệm khi tính mất mát. Nếu cả hàng đều bị che, không thể áp dụng trực tiếp công thức softmax cho hàng đó.

</details>

**Kiểm tra chiều của mặt nạ.** Chuyển PAD ra đầu dãy. Ở hàng B, theo thứ tự cột `[PAD, A, B, C]`, chỉ A và B được phép. Viết rõ `True` nghĩa là gì trước khi đổi bảng sang mã. Trong [PyTorch Transformer](https://docs.pytorch.org/docs/main/generated/torch.nn.Transformer.html), `True` ở `tgt_mask` dạng boolean có nghĩa là chặn. Trong `scaled_dot_product_attention`, `True` ở `attn_mask` dạng boolean lại có nghĩa là cho phép. Thử đổi giá trị ở một ô bị chặn và kiểm tra đầu ra không đổi.

Transformer gốc có cả encoder và decoder. Encoder có thể nhìn ngữ cảnh hai phía trong tác vụ hiểu văn bản. Phần tính ở trên chỉ minh họa một đầu self-attention có mặt nạ của mô hình sinh.

| Giai đoạn | Tín hiệu học hoặc thao tác | Tham số có thay đổi? |
| --- | --- | --- |
| Pretraining tự hồi quy | Dùng token trước để dự đoán token kế tiếp trên tập văn bản lớn | Có |
| Supervised fine-tuning (SFT) | Học từ các cặp chỉ dẫn và câu trả lời mẫu | Có, toàn bộ hoặc một phần |
| Học từ sở thích | Dùng đánh giá so sánh để ưu tiên câu trả lời được chọn | Có |
| Suy luận | Dùng tham số đã học, prompt và ngữ cảnh hiện tại để sinh | Thông thường không |

Trong dãy `[BOS, xin, chào, EOS]`, BOS đánh dấu đầu dãy và EOS đánh dấu cuối dãy. Khi huấn luyện, ta dùng `[BOS, xin, chào]` làm đầu vào. Ở mỗi vị trí, đích cần dự đoán là token ngay sau nó nên dãy đích là `[xin, chào, EOS]`. Mặt nạ cho phép tính song song ở nhiều vị trí mà vẫn che đáp án của từng vị trí.

Ở bước học từ phản hồi của con người (RLHF), một cách làm phổ biến là để người đánh giá xếp hạng nhiều câu trả lời cho cùng một yêu cầu. Nhóm phát triển dùng các thứ hạng đó để huấn luyện một mô hình chấm điểm, thường gọi là mô hình phần thưởng. Sau đó, họ dùng học tăng cường để điều chỉnh cách mô hình ngôn ngữ sinh câu trả lời. Câu trả lời được người đánh giá ưa thích vẫn có thể chứa thông tin sai.

## 4. Mô hình chọn token tiếp theo bằng cách nào?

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

<a id="bao-gia"></a>

## Báo giá B2B · Phần nào của chuỗi email bị cắt?

Cửa sổ 8.192 token phải dành 1.024 token để sinh câu trả lời. Chỉ dẫn và schema chiếm 1.500, lịch sử thư 5.200, ba đoạn tài liệu 1.800. Dòng “đổi thành 120 hộp” nằm cuối thư mới nhất, ngay trên phần trích dẫn cũ.

**Bạn sẽ xử lý thế nào?** Tính phần vượt ngân sách. Thiết kế hai ca để phát hiện bộ cắt làm mất thông tin, kể cả khi tổng số token đã vừa.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Đầu vào được dùng 7.168 nhưng cần 8.500, vượt 1.332 token. Tách chuỗi trích dẫn và thư hiện tại theo cấu trúc. Giữ nguyên nội dung sửa và đoạn chứng cứ cần dùng, đếm lại bằng tokenizer của model. Đưa cùng câu sửa lần lượt ra đầu và cuối thư, đổi thứ tự phần trích dẫn rồi kiểm tra cả số lượng và câu nguồn. Nếu không còn đủ bằng chứng, yêu cầu xác nhận.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 07 →](07-llm-apis.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Trong causal attention chuẩn, token thứ ba có thể dùng thông tin từ token thứ tư khi dự đoán token tiếp theo không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** Mặt nạ chặn vị trí tương lai. Nếu bỏ lớp bảo vệ này khi huấn luyện, mô hình có thể nhìn thấy đáp án.

</details>

**Bài tự làm** · Vẽ mặt nạ cho một chuỗi có padding và chỉ ra ô bị chặn.

[Đối chiếu bài 06 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-06)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 06 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 06`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 06`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Từ attention đến dung lượng KV cache](../deep/serving.md)

</details>

---

Bài 07 đặt mô hình sau một API và kiểm tra dữ liệu trước khi ứng dụng sử dụng.

**[Bài tiếp theo · 07 · LLM API và đầu ra có cấu trúc →](07-llm-apis.md)**

[← 05](05-deep-learning.md) · [Mục lục](../practice/map.md#chang-1) · [Thuật ngữ](../reference/glossary.md) · **06/40**
