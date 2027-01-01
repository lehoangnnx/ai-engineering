# 20 · Nhánh nghiên cứu về alignment và học từ phản hồi

[← Mục lục](../README.md)

**Mục tiêu.** Phân biệt RLHF và DPO, tính loss từ một cặp phản hồi và thiết kế thí nghiệm kiểm tra hành vi trên dữ liệu độc lập.

Trợ lý có hai cách đáp khi thiếu tài liệu. Câu A nói rõ thông tin còn thiếu và hỏi lại. Câu B đưa ra một kết luận trôi chảy nhưng không có căn cứ. Người đánh giá thích A hơn. Làm sao biến lựa chọn đó thành tín hiệu học và kiểm tra rằng mô hình học đúng điều mình muốn?

**Điều kiện bắt đầu.** Nắm xác suất có điều kiện, log, gradient và [SFT](16-finetuning.md). Lộ trình dưới đây đi từ thiết kế dữ liệu đến đọc một bài báo, kiểm tra hàm mục tiêu và lập kế hoạch tái lập thí nghiệm.

## Buổi 1 · Định nghĩa hành vi và thu thập sở thích

**Alignment** nghiên cứu cách khiến hành vi mô hình phù hợp hơn với mục tiêu và ràng buộc mong muốn. Cần nêu rõ ai đặt mục tiêu, trong bối cảnh nào và những sai số nào không thể đánh đổi. Với trợ lý tra cứu, một tiêu chí là “chỉ trả lời khi có bằng chứng còn hiệu lực, nếu thiếu thì nêu đúng điểm cần xác minh”.

Viết 20 câu hỏi giả lập, một nửa có đủ nguồn. Với mỗi câu, tạo hai phản hồi khác nhau. Đảo ngẫu nhiên thứ tự hiển thị và ẩn tên mô hình. Nhờ người chấm độc lập ghi lựa chọn, lý do, trường hợp ngang nhau hoặc cả hai đều sai. Nếu chỉ tự chấm, nêu giới hạn đó trong báo cáo.

Kiểm tra liệu câu được ưu tiên có luôn dài hơn hoặc luôn chứa một cụm từ cố định. Nếu có, thêm cặp đối chứng với độ dài đảo ngược. Giữ kết quả hòa và bất đồng để phân tích riêng. Tập nhỏ này dùng thử quy tắc chấm, chưa đủ căn cứ để kết luận mô hình đã cải thiện.

## Buổi 2 · Phân biệt ba cách học

| Phương pháp | Tín hiệu học | Câu hỏi kiểm tra |
| --- | --- | --- |
| SFT | Câu trả lời mẫu | Mô hình có sinh được hành vi đích? |
| RLHF kiểu InstructGPT | Mô hình phần thưởng học từ xếp hạng của con người, sau đó tối ưu policy bằng RL | Điểm thưởng tăng có đi cùng chất lượng do người chấm độc lập đánh giá? |
| DPO cơ bản | Cặp phản hồi được chọn và bị loại, so với policy tham chiếu | Ưu thế tương đối của phản hồi được chọn có tăng trên dữ liệu mới? |

Trong **reinforcement learning**, policy là phân phối chọn hành động theo trạng thái. Với mô hình ngôn ngữ, trạng thái gồm prompt và các token đã sinh, hành động kế tiếp là chọn token. Phần thưởng có thể chỉ xuất hiện khi hoàn tất câu. Mục tiêu là cải thiện phần thưởng kỳ vọng qua nhiều lần sinh.

Trong một quy trình RLHF điển hình, bắt đầu từ SFT, huấn luyện mô hình thưởng từ các so sánh rồi lấy mẫu phản hồi mới để cập nhật policy. PPO dùng một mục tiêu có thể chặn bớt động lực thay đổi xác suất hành động quá mạnh trong mỗi bước tối ưu. Thành phần phạt KL với mô hình tham chiếu giữ policy gần hành vi gốc. Hai cơ chế có vai trò khác nhau.

## Buổi 3 · Kiểm tra phép tính DPO

DPO cơ bản huấn luyện trực tiếp trên cặp sở thích đã có, không cần huấn luyện riêng một mô hình thưởng rồi lấy mẫu trong vòng lặp RL. Gọi $m_\theta$ là log xác suất của đáp án được chọn trừ log xác suất của đáp án bị loại, cùng điều kiện prompt. Tương tự, $m_{ref}$ là hiệu đó ở mô hình tham chiếu cố định.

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

Kết quả lần lượt là 0,6931, 0,3133 và 1,3133. Dạng tính trên tránh lấy lũy thừa của số dương quá lớn. Đây là kiểm tra giá trị loss trên log xác suất giả lập. Chưa có gradient, optimizer hay quá trình huấn luyện.

## Buổi 4 · Viết một báo cáo có thể kiểm chứng

1. **Giả thuyết.** DPO giúp giảm câu khẳng định thiếu căn cứ mà không làm tăng từ chối vô lý. Chốt thước đo cho cả hai mặt.
2. **Đối chứng.** So sánh với đúng checkpoint SFT ban đầu. Tách theo họ câu hỏi và tài liệu. Giữ prompt, decoding và ngân sách tạo phản hồi tương đương.
3. **Tái lập.** Lưu phiên bản dữ liệu, hướng dẫn gán nhãn, mã, môi trường, phần cứng, seed, siêu tham số, số bước và thời gian. Nêu rõ phần nào của bài báo được tái hiện và phần nào thay bằng mô phỏng.
4. **Đánh giá.** Báo thắng, hòa, thua trên cùng câu hỏi. Kiểm tra độ đúng theo nguồn riêng. Khi có điều kiện, lặp nhiều seed và báo độ phân tán. Một seed cố định không đảm bảo kết quả giống hệt giữa các phần cứng hoặc phiên bản thư viện.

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

<!-- nav -->

---

[← Bài 19](19-multimodal.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Dự án tích hợp →](../labs/support-copilot/README.md)

**Kiểm tra sau bài** · Đặt giả thuyết có thể bị bác bỏ, định trước nhãn, đối chứng và ngân sách. [Tự ôn 20](../practice/README.md) với lệnh `python3 practice/study.py --topic 20 --quiz` từ gốc repo.
