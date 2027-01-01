# 19 · Nhánh thực hành đa phương thức với ảnh, OCR và giọng nói

[← Mục lục](../README.md)

**Mục tiêu.** Tách lỗi nhận dạng khỏi lỗi trích xuất, tự tính tỷ lệ lỗi theo từ (WER) và theo ký tự (CER), rồi thiết kế bước xác nhận khi ảnh và lời nói không khớp.

Một nhân viên hỗ trợ nhận ảnh biên nhận và tin nhắn thoại. Hệ thống cần tìm mã đơn, tóm tắt yêu cầu và chỉ rõ bằng chứng. Khi mã đơn bị sai một ký tự, nhân viên phải thấy vùng ảnh gốc để kiểm tra. Khi âm thanh khó nghe, hệ thống phải cho biết đoạn nào cần nghe lại.

**Điều kiện bắt đầu.** Biết phân chia dữ liệu, chấm kết quả có nhãn và kiểm tra cấu trúc đầu ra. Bài thực hành gồm ba buổi, ưu tiên xác định nguồn lỗi. Đoạn Python tính điểm từ các chuỗi có sẵn, không cần chạy mô hình.

## Buổi 1 · Trích xuất từ ảnh tài liệu

Bước phân loại ảnh xác định ảnh có phải là biên nhận hay không. Bước phát hiện đối tượng khoanh vùng cần đọc. Công nghệ nhận dạng ký tự quang học (OCR) chuyển hình ảnh của chữ thành văn bản. Với tài liệu nhiều cột, nội dung đúng nhưng ghép nhầm dòng vẫn dẫn đến sai trường.

Tạo 12 biên nhận giả lập từ ba bố cục. Giữ một bố cục làm tập đánh giá độc lập. Lưu mã đơn chuẩn, vùng chứa mã và trạng thái đủ rõ để đọc. Tạo thêm bản xoay nhẹ hoặc thiếu một góc. Đặt các biến thể của cùng ảnh vào cùng tập.

So sánh hai hướng nếu có sẵn mô hình phù hợp.

- **OCR rồi trích xuất** giữ tọa độ từng vùng, chuỗi nhận dạng và quy tắc chọn trường. Có thể chấm riêng việc tìm vùng, đọc ký tự và chọn đúng trường.
- **Vision-language model** nhận hình và câu hỏi, sinh câu trả lời có cấu trúc. Đối chiếu bằng chứng với ảnh. Vị trí do mô hình đề xuất vẫn có thể sai.

Nếu mã đúng là `D018` nhưng OCR đọc `DO18`, có một ký tự sai trên bốn ký tự. CER của trường là 25%, độ đúng tuyệt đối của mã là 0/1. Không tự thay mọi chữ O bằng số 0 nếu quy tắc mã cho phép cả hai.

## Buổi 2 · Chuyển giọng nói thành văn bản

Hệ thống nhận dạng tiếng nói tự động (ASR) chuyển tín hiệu âm thanh thành bản chép lời. Tự thu một câu với thông tin giả lập để làm mẫu. Ghi tần số lấy mẫu, số kênh, độ dài và điều kiện thu. Đổi tần số theo yêu cầu của mô hình. Với âm thanh dài, lưu thời gian bắt đầu và kết thúc từng đoạn, kiểm tra chỗ nối có bỏ sót hoặc lặp từ hay không.

Chốt quy tắc chấm trước khi thử. Ví dụ này chuẩn hóa Unicode NFC, chuyển chữ thường, gộp khoảng trắng và giữ dấu tiếng Việt. Khi tính WER, ví dụ tách văn bản theo khoảng trắng. Trong tiếng Việt, hai tiếng của một từ ghép có thể được tính thành hai đơn vị. Khi tính CER, mỗi điểm mã Unicode sau chuẩn hóa được tính là một đơn vị, kể cả khoảng trắng.

Cả hai dùng số phép sửa tối thiểu chia cho độ dài tham chiếu, với chi phí 1 cho mỗi lần thay, xóa hoặc chèn. Một bản chép có nhiều từ thừa có thể có WER lớn hơn 100%.

```python
import unicodedata
from fractions import Fraction


def normalize(s):
    return " ".join(unicodedata.normalize("NFC", s.lower()).split())


def errors(reference, hypothesis):
    previous = list(range(len(hypothesis) + 1))
    for i, a in enumerate(reference, 1):
        current = [i]
        for j, b in enumerate(hypothesis, 1):
            current.append(min(previous[j] + 1, current[-1] + 1,
                               previous[j - 1] + int(a != b)))
        previous = current
    return previous[-1]


def rate(pairs, words):
    edits = units = 0
    for ref, hyp in pairs:
        a, b = normalize(ref), normalize(hyp)
        if words:
            a, b = a.split(), b.split()
        edits += errors(a, b)
        units += len(a)
    return Fraction(edits, units) if units else None


speech = [("Tôi cần đổi gói", "Tôi cần đổi gối")]
assert rate(speech, True) == Fraction(1, 4)
assert rate(speech, False) == Fraction(1, 15)
assert rate([("D018", "DO18")], False) == Fraction(1, 4)
assert rate([("đổi", "xin đổi gói")], True) == 2
assert rate([("", "à")], True) is None
print(rate(speech, True), rate(speech, False))
```

Hàng thứ `i` của bảng quy hoạch động biểu diễn chi phí khớp `i` đơn vị đầu tiên của tham chiếu với từng tiền tố dự đoán. Mỗi ô lưu chi phí nhỏ nhất trong ba phương án gồm xóa, chèn hoặc đối chiếu hai ký tự hay hai từ. Nếu hai đơn vị khớp nhau, bước đối chiếu không tốn thêm chi phí. Nếu khác, tính một lần thay thế. Chỉ cần giữ hai hàng. Ví dụ giọng nói có WER 25% và CER khoảng 6,67%. Để chấm cả tập, cộng số lỗi rồi chia tổng độ dài tham chiếu. Với tập chỉ có im lặng, báo riêng số lần sinh lời ngoài ý muốn.

**Tách lỗi biểu diễn khỏi lỗi chính tả.** Giữ chuỗi chuẩn `"má"`. Thử `"ma\u0301"` (dấu sắc tách rời) và `"ma\u0300"` (dấu huyền tách rời) trong Python. So `errors(a, b) / len(a)` trước và sau khi chuẩn hóa cả hai vế. Theo [quy tắc chuẩn hóa Unicode](https://www.unicode.org/reports/tr15/), NFC đưa các biểu diễn tương đương về cùng dạng. Dấu huyền và dấu sắc vẫn khác nhau. Nếu bỏ dấu, ta có thể vô tình xóa chính lỗi cần đo.

## Buổi 3 · Ghép bằng chứng

Tạo một bản ghi cho mỗi trường gồm giá trị, loại nguồn, ID tệp giả lập, vùng ảnh hoặc đoạn thời gian và trạng thái cần xác minh. Nếu mã đơn đọc được từ ảnh khác với mã đơn trong bản chép lời, giữ cả hai nguồn và yêu cầu xác nhận. Đo tỷ lệ mã chính xác, tỷ lệ tự xử lý và số lần hệ thống tự xử lý sai. Ghi lại ba lỗi tiêu biểu cùng nguyên nhân.

## Bài tập

Hai câu có độ dài tham chiếu lần lượt là 4 và 16 đơn vị. Câu đầu sai 1, câu sau sai 2. WER gộp là bao nhiêu? Nếu hai lỗi sau nằm trong mã đơn, chỉ số nào cần bổ sung?

<details>
<summary>Xem lời giải</summary>

WER gộp là 3/20 = 15%. Trung bình tỷ lệ hai câu bằng 18,75% và trả lời một câu hỏi khác vì mỗi câu có trọng số bằng nhau. Cần đo mã đơn khớp tuyệt đối và tỷ lệ mã sai được chấp nhận tự động.

</details>

**Đạt khi** bạn có thể truy lỗi về vùng ảnh hoặc đoạn âm thanh, nêu quy tắc chuẩn hóa và giải thích vì sao CER thấp vẫn có thể tạo sai sót nghiệp vụ lớn.

## Đọc tiếp

- [Hugging Face – Document question answering](https://huggingface.co/docs/transformers/en/tasks/document_question_answering)
- [Hugging Face – Automatic speech recognition](https://huggingface.co/docs/transformers/en/tasks/asr)
- [TorchMetrics – Word Error Rate](https://lightning.ai/docs/torchmetrics/stable/text/word_error_rate)
- [TorchMetrics – Char Error Rate](https://lightning.ai/docs/torchmetrics/stable/text/char_error_rate)

<!-- nav -->

---

[← Bài 18](18-system-design.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 20 →](20-research.md)

**Kiểm tra sau bài** · Tạo mẫu tiếng Việt sai dấu và xem CER thay đổi sau chuẩn hóa. [Tự ôn 19](../practice/README.md) với lệnh `python3 practice/study.py --topic 19 --quiz` từ gốc repo.

Sau khi tự làm, [đối chiếu cách giải và các ca kiểm tra](../practice/solutions/systems.md#bai-19) hoặc chạy `python3 practice/solutions/run.py --topic 19` từ thư mục gốc.

**Thực hành mở rộng** · [Làm tiếp với Tesseract và Whisper](../live/media.md). So ảnh đủ, ảnh bị cắt và giọng nói tiếng Việt tổng hợp. Đừng sửa nhãn chuẩn sau khi xem kết quả.
