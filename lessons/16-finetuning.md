# 16 · Khi nào nên fine-tune? Từ dữ liệu SFT đến LoRA

[← Mục lục](../README.md)

**Mục tiêu.** Chọn bài toán đáng huấn luyện, tạo mẫu hội thoại SFT và ước lượng chi phí tham số cho LoRA.

Trợ lý chuyển nhầm ticket sang nhóm kỹ thuật mỗi khi người dùng nhắc tới “ứng dụng”. Tăng kích thước mô hình, thêm ví dụ hay huấn luyện lại? Hãy phân loại lỗi trước khi dùng GPU. Mỗi cách sửa tác động đến một phần khác nhau của hệ thống.

## 1. Chọn đúng can thiệp

| Quan sát trên tập phát triển | Thử trước | Lý do |
| --- | --- | --- |
| Sai giá gói sau lần cập nhật | Tra cứu dữ liệu có phiên bản | Giá và ngày hiệu lực thay đổi độc lập với mô hình |
| Output thiếu trường bắt buộc | Schema, kiểm tra và xử lý lỗi | Có thể xác minh bằng mã |
| Người gán nhãn không thống nhất | Làm rõ quy tắc và gán lại mẫu khó | Nhãn mâu thuẫn tạo tín hiệu học trái chiều |
| Sai lặp lại ở một hành vi ổn định dù đã có ví dụ | Thử SFT có đối chứng | Có thể dạy ánh xạ đầu vào sang hành vi mong đợi |
| Phân loại ít nhãn, cần chạy rẻ | Baseline tuyến tính trên đặc trưng từ | Có thể giải quyết mà không cần sinh văn bản |

Một thử nghiệm tốt bắt đầu bằng giả thuyết có khả năng bị bác bỏ. Ví dụ “SFT giúp phân biệt yêu cầu đổi giao diện với lỗi hiển thị, đồng thời không giảm recall chuyển cho nhân viên”. Chốt bộ đo và mức cải thiện đáng giá trước khi huấn luyện.

## 2. SFT học gì?

**Supervised fine-tuning** tiếp tục huấn luyện mô hình có sẵn bằng các cặp đầu vào và câu trả lời mẫu. Với mô hình sinh tự hồi quy và mục tiêu chỉ chấm phần trả lời, loss trung bình cho một ví dụ dài $T$ token đầu ra là

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T}\log p_\theta(y_t \mid x, y_{<t}).
$$

Trong lúc học, mô hình thấy tiền tố đáp án đúng. Khi chạy thật, nó phải tiếp tục từ token chính nó đã sinh. Vì vậy loss thấp chưa cho biết tỷ lệ JSON hợp lệ hay mức độ tuân thủ quy tắc nghiệp vụ. Nếu hai token đúng được gán xác suất 0,8 và 0,5, loss trung bình xấp xỉ 0,458 theo log tự nhiên.

Với dữ liệu hội thoại, dùng chat template tương thích mô hình, xem văn bản sau khi render và kiểm tra token nào bị loại khỏi loss. Nếu mục tiêu chỉ chấm lượt trợ lý, kiểm tra mask thực tế trên vài mẫu sau khi cắt độ dài. Một nhãn bị cắt hết khiến ví dụ không còn tín hiệu cần học.

## 3. Chuẩn bị dữ liệu có đối chứng

Ví dụ dưới đây tạo các dòng JSONL minh họa theo quy tắc của [lab phân loại ticket](../labs/ticket-triage-evals/README.md). Hai ticket cùng từ khóa “giao diện” nhưng khác ý định. Cặp còn lại tách việc hỏi chính sách hoàn tiền khỏi yêu cầu hoàn thật. Tất cả đều là dữ liệu tổng hợp mới.

```python
import json
from math import log

rows = [
    ("ui", "Mình muốn có giao diện chữ to hơn.", "other", False),
    ("ui", "Giao diện hiện trắng khi mở báo cáo.", "technical", False),
    ("refund", "Chưa mua, mình muốn hỏi điều kiện hoàn phí.", "billing", False),
    ("refund", "Tôi muốn được hoàn phí cho tháng vừa trả.", "billing", True),
]


def make_example(question, label, human):
    assert label in {"billing", "technical", "login", "other"}
    assert type(human) is bool
    answer = json.dumps({"label": label, "requires_human": human},
                        ensure_ascii=False, separators=(",", ":"))
    return {"messages": [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]}


for group, question, label, human in rows:
    example = make_example(question, label, human)
    line = json.dumps(example, ensure_ascii=False)
    answer = json.loads(json.loads(line)["messages"][1]["content"])
    assert answer == {"label": label, "requires_human": human}
    print(line)

assert round(-(log(0.8) + log(0.5)) / 2, 3) == 0.458
```

Đây là kiểm tra định dạng dữ liệu. Chưa có quá trình tối ưu trọng số và bốn mẫu chưa đủ đại diện. Khi mở rộng tập dữ liệu, thêm nhãn `login`, các trường hợp chuyển người ở từng hàng đợi và ví dụ đa dạng cách gõ. Giữ thông tin nguồn, phiên bản hướng dẫn và nhóm diễn đạt trong metadata riêng. Khi chấm bằng lab, mã ứng dụng gắn `id` gốc vào kết quả sau khi mô hình trả lời.

Tách train, validation và test theo hội thoại hoặc họ ví dụ gốc **trước** khi sinh biến thể. Đặt các bản viết lại của cùng một tình huống vào cùng tập. Đếm tỷ lệ nhãn sau khi chia và rà lại các mẫu gần trùng. Dùng validation để chọn cấu hình, khóa test đến quyết định cuối. Nếu đã dùng test công khai để sửa prompt, cần một tập mới cho kết luận độc lập.

## 4. LoRA thay đổi phần nào?

SFT mô tả cách giám sát quá trình học. **LoRA** mô tả cách tham số hóa phần cập nhật. Có thể dùng LoRA trong một thử nghiệm SFT. Với lớp tuyến tính có ma trận trọng số đóng băng $W$, LoRA dạng gốc học hai ma trận nhỏ $A$ và $B$.

$$
W' = W + \frac{\alpha}{r}BA,\quad
A \in \mathbb{R}^{r \times d_{in}},\quad
B \in \mathbb{R}^{d_{out} \times r}.
$$

Với $d_{in}=d_{out}=4096$, ma trận gốc có 16.777.216 tham số. Chọn hạng $r=8$ cho 65.536 tham số mới, khoảng 0,39% kích thước ma trận gốc. Con số này chỉ áp dụng cho một lớp được chọn. VRAM còn phải chứa trọng số gốc, activation, gradient của adapter và trạng thái optimizer. Không suy ra tỷ lệ tiết kiệm bộ nhớ từ tỷ lệ tham số.

## 5. Thiết kế thí nghiệm và đọc kết quả

1. Cố định model revision, tokenizer, template, tập chia và cách giải mã. So sánh baseline có prompt tốt với cùng mô hình gắn adapter.
2. Ghi rõ module được gắn LoRA, rank, hệ số alpha, learning rate, batch hiệu dụng, seed và số bước. Thử thay một biến mỗi lượt, chọn checkpoint theo validation.
3. Đo macro-F1 cho hàng đợi, recall chuyển người, tỷ lệ output hợp lệ, p95 và chi phí mỗi ticket. Đếm cả output hỏng. Xem riêng lỗi mới xuất hiện ở nhãn ít gặp.
4. Lưu adapter cùng định danh model nền, bộ kiểm tra tương thích và phương án quay lại baseline. Kiểm tra quyền sử dụng dữ liệu và điều kiện phân phối model trước khi chia sẻ.

## Bài tập

Một kết quả giả định cho thấy macro-F1 tăng từ 0,80 lên 0,85 nhưng số ticket cần người được phát hiện giảm từ 49/50 xuống 46/50. Điều kiện phát hành yêu cầu recall ít nhất 96%. Nếu adapter hạng 8 được gắn vào hai ma trận vuông 4.096 chiều ở mỗi lớp trong 32 lớp thì có bao nhiêu tham số được học thêm?

<details>
<summary>Xem lời giải</summary>

Recall giảm từ 98% xuống 92%, không đủ điều kiện. Xem các trường hợp bỏ sót và bổ sung dữ liệu train độc lập trước lần thử sau. Số tham số mới là 65.536 × 2 × 32 = 4.194.304, giả sử chỉ hai ma trận LoRA ở mỗi vị trí được học, không cập nhật bias hay thành phần khác.

</details>

**Đạt khi** bạn giải thích được vì sao chọn SFT, chỉ ra token được chấm, tính đúng kích thước adapter và biết từ chối một bản có điểm trung bình cao hơn.

## Đọc tiếp

- [Hu và cộng sự – LoRA](https://arxiv.org/abs/2106.09685)
- [Hugging Face TRL – SFT Trainer](https://huggingface.co/docs/trl/en/sft_trainer)
- [Hugging Face PEFT – LoRA](https://huggingface.co/docs/peft/en/developer_guides/lora)
- [scikit-learn – Chia dữ liệu theo nhóm](https://scikit-learn.org/stable/modules/cross_validation.html)

<!-- nav -->

---

[← Bài 15](15-safety.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 17 →](17-inference.md)

**Kiểm tra sau bài** · So retrieval và SFT trên lỗi dữ kiện với lỗi định dạng. [Tự ôn 16](../practice/README.md) với lệnh `python3 practice/study.py --topic 16 --quiz` từ gốc repo.
