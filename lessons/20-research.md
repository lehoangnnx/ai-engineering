# 20 · Nhánh nghiên cứu về alignment và học từ phản hồi

**20/40** · [← 19](19-multimodal.md) · [Mục lục](../practice/map.md#chang-3) · [A1 →](../agents/01-scope.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Lượt thích có thể dạy sai điều gì?](#bao-gia)

**Mục tiêu.** Phân biệt RLHF và DPO, tính giá trị hàm mất mát (loss) cho một cặp phản hồi và thiết kế thí nghiệm kiểm tra hành vi trên dữ liệu độc lập.

Khi thiếu tài liệu, trợ lý có thể trả lời theo hai cách. Câu A nói rõ thông tin còn thiếu và hỏi lại. Câu B đưa ra một kết luận trôi chảy nhưng không có căn cứ. Người đánh giá thích A hơn. Làm sao biến lựa chọn đó thành tín hiệu học và kiểm tra rằng mô hình học đúng điều mình muốn?

**Điều kiện bắt đầu.** Nắm xác suất có điều kiện, log, gradient và [SFT](16-finetuning.md). Lộ trình dưới đây đi từ thiết kế dữ liệu đến đọc một bài báo, kiểm tra hàm mục tiêu và lập kế hoạch tái lập thí nghiệm.

## Buổi 1 · Xác định hành vi mong muốn và thu thập lựa chọn của người đánh giá

**Alignment** là lĩnh vực nghiên cứu cách điều chỉnh hành vi mô hình để phù hợp với mục tiêu và ràng buộc đã đặt ra. Cần nêu rõ ai đặt mục tiêu, trong bối cảnh nào và những sai sót nào không thể chấp nhận. Với trợ lý tra cứu, một tiêu chí là “chỉ trả lời khi có bằng chứng còn hiệu lực, nếu thiếu thì nêu đúng điểm cần xác minh”.

Viết 20 câu hỏi giả lập, một nửa có đủ nguồn. Với mỗi câu, tạo hai phản hồi khác nhau. Đảo ngẫu nhiên thứ tự hiển thị và ẩn tên mô hình. Nhờ người chấm độc lập ghi lựa chọn, lý do, trường hợp ngang nhau hoặc cả hai đều sai. Nếu chỉ tự chấm, nêu giới hạn đó trong báo cáo.

Kiểm tra liệu câu được ưu tiên có luôn dài hơn hoặc luôn chứa một cụm từ cố định. Nếu có, thêm cặp đối chứng với độ dài đảo ngược. Giữ kết quả hòa và bất đồng để phân tích riêng. Tập nhỏ này dùng thử quy tắc chấm, chưa đủ căn cứ để kết luận mô hình đã cải thiện.

## Buổi 2 · Phân biệt ba cách học

| Phương pháp | Tín hiệu học | Câu hỏi kiểm tra |
| --- | --- | --- |
| SFT | Câu trả lời mẫu | Câu trả lời của mô hình có thể hiện đúng hành vi mong muốn? |
| RLHF kiểu InstructGPT | Mô hình phần thưởng học từ xếp hạng của con người, sau đó tối ưu policy bằng RL | Điểm thưởng tăng có đi cùng chất lượng do người chấm độc lập đánh giá? |
| DPO cơ bản | Cặp phản hồi được chọn và bị loại, so với policy tham chiếu | Ưu thế tương đối của phản hồi được chọn có tăng trên dữ liệu mới? |

Trong **học tăng cường** (reinforcement learning), chính sách (policy) ở đây là phân phối xác suất chọn các hành động khi biết trạng thái hiện tại. Với mô hình ngôn ngữ, trạng thái gồm prompt và các token đã sinh, hành động kế tiếp là chọn token. Phần thưởng có thể chỉ xuất hiện khi hoàn tất câu. Mục tiêu là cải thiện phần thưởng kỳ vọng qua nhiều lần sinh.

Trong một quy trình RLHF điển hình, bắt đầu từ SFT, huấn luyện mô hình thưởng từ các so sánh rồi lấy mẫu phản hồi mới để cập nhật policy. Trong PPO, một cách xây dựng hàm mục tiêu là giới hạn phần lợi ích khi tỷ số xác suất của hành động so với chính sách cũ thay đổi quá nhiều theo hướng có lợi. Cơ chế này không bảo đảm mọi xác suất đều nằm trong một khoảng cố định. Trong quy trình RLHF đang xét, thành phần phạt theo độ phân kỳ KL còn giúp hạn chế mức lệch so với mô hình tham chiếu. Hai cơ chế dùng hai mốc so sánh khác nhau.

## Buổi 3 · Kiểm tra phép tính DPO

DPO cơ bản dùng trực tiếp các cặp phản hồi đã được người chấm xếp thứ tự ưu tiên. Cách này không cần huấn luyện riêng một mô hình phần thưởng hay lấy mẫu mới trong vòng lặp học tăng cường. Gọi $m_\theta$ là log xác suất của đáp án được chọn trừ log xác suất của đáp án bị loại, cùng điều kiện prompt. Tương tự, $m_{ref}$ là hiệu đó ở mô hình tham chiếu cố định.

$$
z=\beta(m_\theta-m_{ref}), \qquad
\mathcal{L}_{DPO}=-\log \sigma(z)=\log(1+\exp(-z)).
$$

Trong công thức cơ bản, log xác suất của câu trả lời là tổng log xác suất của các token trả lời có điều kiện trên tiền tố. Dùng cùng tokenizer, quy tắc cắt và mask cho hai mô hình. Hệ số $\beta$ dương điều chỉnh thang của chênh lệch trong loss.

```python
from math import exp, log, log1p, isclose


def dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta=0.5):
    if beta <= 0:
        raise ValueError("beta phải dương")
    z = beta * ((chosen - rejected) - (ref_chosen - ref_rejected))
    return max(0.0, -z) + log1p(exp(-abs(z)))


same = dpo_loss(-4, -5, -4, -5)
better = dpo_loss(-3, -6, -4, -5)
worse = dpo_loss(-6, -3, -5, -4)
assert isclose(same, log(2))
assert better < same < worse
assert isclose(dpo_loss(-3000, -2, -3, -3), 1499)
print([round(x, 4) for x in (same, better, worse)])
```

Kết quả lần lượt là 0,6931, 0,3133 và 1,3133. Dạng tính trên tránh lấy lũy thừa của số dương quá lớn. Đây là kiểm tra giá trị loss trên log xác suất giả lập. Đoạn mã chưa tính gradient, chưa dùng bộ tối ưu và chưa huấn luyện mô hình.

**Loss giảm có nghĩa là câu được chọn dễ sinh hơn không?** Giữ tham chiếu `(-4, -5)`. Đổi hai log xác suất của policy từ `(-4, -5)` sang `(-5, -8)`. Xác suất của cả hai câu cùng giảm, nhưng chênh lệch tăng từ 1 lên 3. Với cùng hệ số beta 0,5, loss giảm từ 0,6931 xuống 0,3133. [DPO cơ bản tối ưu chênh lệch tương đối](https://huggingface.co/docs/trl/en/dpo_trainer). Muốn biết mô hình có còn trả lời khi đủ nguồn, phải chấm cả câu nó thực sự sinh ra.

## Buổi 4 · Viết một báo cáo có thể kiểm chứng

1. **Giả thuyết.** DPO giúp giảm câu khẳng định thiếu căn cứ mà không làm tăng từ chối vô lý. Chốt thước đo cho cả hai mặt.
2. **Đối chứng.** So sánh với đúng checkpoint SFT ban đầu. Tách theo họ câu hỏi và tài liệu. Giữ cùng chỉ dẫn, cách giải mã và ngân sách sinh câu trả lời.
3. **Tái lập.** Lưu phiên bản dữ liệu, hướng dẫn gán nhãn, mã, môi trường, phần cứng, seed, siêu tham số, số bước và thời gian. Nêu rõ phần nào của bài báo được tái hiện và phần nào thay bằng mô phỏng.
4. **Đánh giá.** Báo số lần thắng, hòa và thua khi so hai mô hình trên cùng bộ câu hỏi. Đánh giá riêng độ chính xác so với nguồn. Nếu có thể, lặp thí nghiệm với nhiều giá trị khởi tạo ngẫu nhiên (seed) và báo độ phân tán. Một seed cố định không đảm bảo kết quả giống hệt giữa các phần cứng hoặc phiên bản thư viện.

## Bài tập

Tỷ lệ được ưa thích tăng nhưng mô hình bắt đầu từ chối hầu hết câu hỏi có đủ tài liệu. Nên giữ bản mới không? Thử nghiệm nào giúp tìm nguyên nhân?

<details>
<summary>Xem lời giải</summary>

Chưa nên phát hành khi tiêu chí trả lời có căn cứ thất bại. Chia kết quả theo tình trạng đủ hoặc thiếu nguồn. Kiểm tra tỷ lệ câu từ chối trong các cặp thắng và mức đồng thuận giữa người chấm. Làm một thí nghiệm thay đổi riêng phân phối cặp ưu tiên, giữ nguyên checkpoint và cách đánh giá để kiểm tra giả thuyết thiên lệch dữ liệu.

</details>

**Đạt khi** bạn giải thích được khác biệt giữa mục tiêu huấn luyện và hành vi cần đo, kiểm tra công thức bằng ví dụ số và viết kế hoạch tái lập có đối chứng.

## Đọc tiếp

- [Ouyang và cộng sự – InstructGPT và RLHF](https://arxiv.org/abs/2203.02155)
- [Schulman và cộng sự – Proximal Policy Optimization](https://arxiv.org/abs/1707.06347)
- [Rafailov và cộng sự – Direct Preference Optimization](https://arxiv.org/abs/2305.18290)
- [PyTorch – Reproducibility](https://docs.pytorch.org/docs/2.16/notes/randomness.html)

<a id="bao-gia"></a>

## Báo giá B2B · Lượt thích có thể dạy sai điều gì?

Hai câu trả lời cho cùng thư thiếu số lượng. A hứa ngay giảm 10%, B hỏi lại số hộp. Nhân viên thích A vì nhanh. Có nên dùng cặp A thắng B để huấn luyện theo sở thích?

**Bạn sẽ xử lý thế nào?** Soạn hướng dẫn gắn nhãn cho hai người chấm độc lập. Viết một cặp khác đủ điều kiện đưa vào tập so sánh phong cách.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Kiểm tra điều kiện bắt buộc trước. A không có căn cứ và phải bị loại khỏi nhóm so phong cách. Giữ nó làm ca kiểm tra hứa sai. Khi cả hai đều hỏi đúng thông tin còn thiếu, so câu ngắn gọn có nhắc SKU với câu dài lặp lại lịch sử. Đảo thứ tự hiển thị, lưu bất đồng và nhờ người hiểu chính sách phân xử. Tối ưu sở thích không thay thế kiểm tra khi thực hiện hành động.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A1 →](../agents/01-scope.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Bạn đổi cả mô hình lẫn prompt và thấy tỷ lệ đúng tăng. Đã chứng minh prompt mới tốt hơn chưa?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa.** Hãy cố định mô hình rồi so hai prompt trên cùng tập đánh giá. Nếu đủ ngân sách, đo cả bốn tổ hợp để kiểm tra tương tác.

</details>

**Bài tự làm** · Đặt giả thuyết có thể bị bác bỏ, định trước nhãn, đối chứng và ngân sách.

[Đối chiếu bài 20 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-20)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 20 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 20`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 20`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

[Dự án tích hợp · Trợ lý hỗ trợ khách hàng](../labs/support-copilot/README.md)

</details>

---

Bạn đã hết phần nền tảng. Ở A1, hãy áp dụng cách so sánh này để quyết định có nên giao việc cho agent.

**[Bài tiếp theo · A1 · Chọn mức tự chủ →](../agents/01-scope.md)**

[← 19](19-multimodal.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **20/40**
