# 16 · Khi nào nên fine-tune? Từ dữ liệu SFT đến LoRA

**16/40** · [← 15](15-safety.md) · [Mục lục](../practice/map.md#chang-3) · [17 →](17-inference.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Dạy model đọc đơn hay học thuộc bảng giá?](#bao-gia)

**Mục tiêu.** Xác định khi nào nên tinh chỉnh mô hình, tạo mẫu hội thoại để huấn luyện có giám sát (SFT) và tính số tham số cần học thêm khi dùng LoRA.

Trợ lý chuyển nhầm ticket sang nhóm kỹ thuật mỗi khi người dùng nhắc tới “ứng dụng”. Tăng kích thước mô hình, thêm ví dụ hay huấn luyện lại? Hãy phân loại lỗi trước khi dùng GPU. Mỗi cách sửa tác động đến một phần khác nhau của hệ thống.

## 1. Chọn cách sửa theo nguyên nhân

| Quan sát trên tập phát triển | Thử trước | Lý do |
| --- | --- | --- |
| Sai giá gói sau lần cập nhật | Tra cứu dữ liệu có phiên bản | Giá và ngày hiệu lực thay đổi độc lập với mô hình |
| Đầu ra thiếu trường bắt buộc | Quy định cấu trúc đầu ra, kiểm tra và xử lý lỗi | Có thể xác minh bằng mã |
| Người gán nhãn không thống nhất | Làm rõ quy tắc và gán lại mẫu khó | Nhãn mâu thuẫn tạo tín hiệu học trái chiều |
| Sai lặp lại ở một hành vi ổn định dù đã có ví dụ | Thử SFT có đối chứng | Có thể dạy ánh xạ đầu vào sang hành vi mong đợi |
| Bài toán ít nhãn, cần tiết kiệm chi phí | Lấy mô hình tuyến tính dùng đặc trưng từ làm mốc so sánh | Có thể giải quyết mà không cần sinh văn bản |

Một thử nghiệm tốt bắt đầu bằng giả thuyết có khả năng bị bác bỏ. Chẳng hạn, ta muốn SFT giúp phân biệt yêu cầu đổi giao diện với lỗi hiển thị mà vẫn phát hiện được ít nhất cùng tỷ lệ yêu cầu cần chuyển cho nhân viên. Trước khi huấn luyện, hãy chọn chỉ số và xác định mức cải thiện tối thiểu để đáng triển khai.

## 2. SFT học gì?

**Supervised fine-tuning** tiếp tục huấn luyện mô hình có sẵn bằng các cặp đầu vào và câu trả lời mẫu. Với mô hình sinh tự hồi quy và mục tiêu chỉ chấm phần trả lời, loss trung bình cho một ví dụ dài $T$ token đầu ra là

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T}\log p_\theta(y_t \mid x, y_{<t}).
$$

Khi huấn luyện, mô hình dự đoán từng token dựa trên phần đáp án đúng đứng trước nó. Khi sử dụng, mô hình phải dựa vào chính các token nó vừa sinh. Vì vậy loss thấp chưa cho biết tỷ lệ JSON hợp lệ hay mức độ tuân thủ quy tắc nghiệp vụ. Nếu hai token đúng được gán xác suất 0,8 và 0,5, loss trung bình xấp xỉ 0,458 theo log tự nhiên.

Với dữ liệu hội thoại, hãy dùng mẫu định dạng (chat template) tương thích với mô hình. Xem văn bản sau khi áp dụng mẫu và kiểm tra những token nào được tính vào hàm mất mát (loss). Nếu chỉ chấm lượt trả lời của trợ lý, hãy kiểm tra mặt nạ (mask) sau khi giới hạn độ dài. Nếu cắt mất toàn bộ câu trả lời, ví dụ đó không còn tín hiệu để học.

**Thử cắt một mẫu.** Giả sử sau khi áp dụng mẫu hội thoại, năm token có mặt nạ `[0, 0, 0, 1, 1]`. Số 1 đánh dấu token được chấm. Nếu chỉ giữ ba token đầu, JSONL vẫn đọc được nhưng không còn token đích. Khi dùng [TRL SFT Trainer](https://huggingface.co/docs/trl/en/sft_trainer) với `assistant_only_loss=True`, kiểm tra mẫu hội thoại có đánh dấu vùng sinh bằng `{% generation %}` và `{% endgeneration %}` sau khi thư viện áp dụng cấu hình. Đếm số mẫu không còn token đích trước khi chạy train.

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

Chia dữ liệu thành tập huấn luyện (train), tập chọn cấu hình (validation) và tập kiểm tra cuối (test) theo hội thoại hoặc nhóm ví dụ gốc **trước** khi sinh biến thể. Đặt các bản viết lại của cùng một tình huống vào cùng tập. Đếm tỷ lệ nhãn sau khi chia và rà lại các mẫu gần trùng. Chỉ mở tập kiểm tra cuối sau khi đã chốt cấu hình. Nếu đã dùng test công khai để sửa prompt, cần một tập mới cho kết luận độc lập.

## 4. LoRA thay đổi phần nào?

SFT mô tả cách giám sát quá trình học. **LoRA** mô tả cách tham số hóa phần cập nhật. Có thể dùng LoRA trong một thử nghiệm SFT. Với lớp tuyến tính có ma trận trọng số đóng băng $W$, LoRA dạng gốc học hai ma trận nhỏ $A$ và $B$.

$$
W' = W + \frac{\alpha}{r}BA,\quad
A \in \mathbb{R}^{r \times d_{in}},\quad
B \in \mathbb{R}^{d_{out} \times r}.
$$

Với $d_{in}=d_{out}=4096$, ma trận gốc có 16.777.216 tham số. Chọn hạng $r=8$ cho 65.536 tham số mới, khoảng 0,39% kích thước ma trận gốc. Con số này chỉ áp dụng cho một lớp được chọn. Bộ nhớ GPU còn phải chứa trọng số gốc, kết quả tính toán trung gian, gradient của phần điều chỉnh (adapter) và trạng thái của bộ tối ưu. Không suy ra tỷ lệ tiết kiệm bộ nhớ từ tỷ lệ tham số.

## 5. Thiết kế thí nghiệm và đọc kết quả

1. Cố định phiên bản mô hình, bộ tách token, mẫu hội thoại, cách chia dữ liệu và cách giải mã. So sánh mô hình ban đầu dùng prompt đã tối ưu với chính mô hình đó sau khi gắn adapter.
2. Ghi rõ module được gắn LoRA, rank, hệ số alpha, learning rate, batch hiệu dụng, seed và số bước. Thử thay một biến mỗi lượt, chọn checkpoint theo validation.
3. Đo macro-F1 cho việc phân loại, recall cho việc phát hiện yêu cầu cần nhân viên, tỷ lệ đầu ra hợp lệ, độ trễ p95 và chi phí trên mỗi yêu cầu. Tính cả những lượt có đầu ra sai định dạng. Xem riêng lỗi mới xuất hiện ở nhãn ít gặp.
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

<a id="bao-gia"></a>

## Báo giá B2B · Dạy model đọc đơn hay học thuộc bảng giá?

Có 2.000 thư đã sửa tay. Phần lớn lỗi xuất hiện khi người mua đổi số lượng ở câu cuối. Bảng giá thay đổi mỗi tuần. Một đề xuất là đưa cả giá vào nhãn để model tạo luôn báo giá.

**Bạn sẽ xử lý thế nào?** Thiết kế một cặp ví dụ SFT chỉ khác câu chốt, một tập kiểm tra tách biệt và điều kiện dừng đầu tư.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Giữ lịch sử “12 hộp M8”, đổi câu cuối giữa “chốt 120 hộp” và “giữ nguyên”. Nhãn lần lượt là 120 và 12, kèm đơn vị và mã. Dùng thư đã được phép xử lý và ẩn thông tin cá nhân. Tách theo luồng thư, khách và thời gian để tránh bản sao. So với prompt có ví dụ cùng schema. Nếu số lần phải sửa không giảm đủ bù chi phí, dừng. Giá lấy từ bảng hiệu lực.

</details>

[Thử ba cách tìm nguồn](../projects/quotes/retrieval.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 17 →](17-inference.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Giá dịch vụ thay đổi hằng ngày. Để trả lời giá hôm nay, nên bắt đầu bằng cách nào?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Tra nguồn giá còn hiệu lực.** Kiểm tra ngày áp dụng và quyền đọc. Huấn luyện lại theo từng lần đổi giá sẽ nhanh lạc hậu.

</details>

**Bài tự làm** · So retrieval và SFT trên lỗi dữ kiện với lỗi định dạng.

[Đối chiếu bài 16 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-16)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 16 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 16`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 16`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

---

Bài 17 tính chi phí bộ nhớ để phục vụ mô hình sau khi chọn phương án triển khai.

**[Bài tiếp theo · 17 · Inference và bộ nhớ GPU →](17-inference.md)**

[← 15](15-safety.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **16/40**
