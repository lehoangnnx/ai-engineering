# Bài 19 · Đọc mã đơn từ ảnh và tin nhắn thoại

[Bài học](../lessons/19-multimodal.md) · [Mã nguồn](media.py) · [Bài tập trên chuỗi có sẵn](../practice/solutions/systems.md#bai-19)

Nếu ảnh bị cắt mất số cuối và máy đọc đúng từng chữ còn lại, bạn có đủ thông tin để tìm đơn hàng không? Thử đo riêng hai việc, đọc nội dung còn thấy được và khôi phục đúng mã ban đầu.

## Chạy từ thư mục gốc của repo

Để kiểm tra hàm chấm với các chuỗi cho sẵn, dùng Python 3.9 trở lên. Lệnh này chạy offline, không gọi mô hình.

```bash
python3 -B live/media.py
```

Để chạy nhận dạng thật trên CPU, dùng Ubuntu 24.04 x86-64 và Python 3.12. Các lệnh sau cài gói hệ thống, tạo môi trường Python riêng trong thư mục tạm rồi chạy [chương trình](media.py).

```bash
sudo apt-get update
sudo apt-get install -y --no-install-recommends python3-venv fonts-dejavu-core \
  tesseract-ocr tesseract-ocr-vie espeak-ng
env_dir="$(mktemp -d)"
python3.12 -m venv "$env_dir"
"$env_dir/bin/python" -m pip install --only-binary=:all: Pillow==12.2.0 faster-whisper==1.2.1
"$env_dir/bin/python" -m pip check
"$env_dir/bin/python" -B live/media.py --live
```

Mỗi lần chạy `--live`, chương trình tải khoảng 78 MB trọng số và dữ liệu của Whisper tiny từ Hugging Face. Cần thêm dung lượng cho các gói cài đặt. Không cần khóa API hay GPU. Ảnh và tiếng nói đều được tạo trên máy từ dữ liệu giả. Chương trình giữ ảnh trong bộ nhớ và tự dọn tệp WAV cùng bản tải mô hình khi kết thúc. Có thể dùng lại môi trường `$env_dir` cho các lần chạy tiếp theo.

## Đọc ba dòng JSON

| `id` | Đầu vào của mô hình | Chuỗi tham chiếu để tính lỗi |
| --- | --- | --- |
| `ocr-full` | Một dòng chữ DejaVu Sans, Tesseract đọc tiếng Việt | `Mã đơn D018` |
| `ocr-cut` | Cùng ảnh, cắt bỏ số cuối trước khi chạy Tesseract | `Mã đơn D01` |
| `asr-vi` | eSpeak NG đọc tiếng Việt, Whisper tiny chép lời trên CPU với INT8 | `Tôi cần đổi gói. Mã đơn đê không một tám.` |

Đọc `observed` trước khi xem điểm. Với giọng nói tổng hợp, `reference` là câu đưa cho bộ đọc. Lỗi có thể phát sinh khi tổng hợp hoặc khi chép lời. Trường `audio` cho biết tần số lấy mẫu, số kênh và thời lượng WAV gốc. Trường `version` ghi phiên bản các công cụ và mã phiên bản mô hình để đối chiếu giữa những lần chạy.

- `metric.cer` tính tỷ lệ lỗi ký tự cho cả dòng. `metric.wer` tính thêm tỷ lệ lỗi theo đơn vị tách bằng khoảng trắng cho lời nói. Cả hai dùng chữ thường, Unicode NFC, gộp khoảng trắng, giữ dấu tiếng Việt và dấu câu. `rate` là số phép sửa tối thiểu (`edits`) chia cho độ dài tham chiếu (`units`), làm tròn đến 5 chữ số thập phân.
- `code_reference` luôn là `D018`, kể cả khi ảnh thiếu chữ. Quy tắc trích mã tìm cụm cuối câu gồm chữ D và ba ký tự chữ hoặc số, không phân biệt hoa thường. Với lời nói, quy tắc còn hiểu “đê” hoặc “d” rồi ba tiếng chỉ từng chữ số từ “không” đến “chín”. Dạng khác có thể trả `code_observed: null`. Máy giữ nguyên `DO18` để lộ nhầm lẫn giữa O và 0.
- `metric.code_exact` chỉ đúng khi mã trích được khớp mã gốc. Nếu mã thiếu, sai định dạng hoặc hai nguồn mâu thuẫn, cần xác minh lại. Ba mẫu cùng một mã chỉ giúp tìm nguyên nhân lỗi, chưa đủ để ước lượng độ chính xác cho khách hàng.

**Tự chấm trước khi chạy.** Giả sử máy đọc ảnh đủ thành `Mã đơn DO18` và ảnh cắt thành `Mã đơn D01`. CER của mỗi dòng là bao nhiêu? Có bao nhiêu mã đúng?

<details>
<summary>Đối chiếu phép tính minh họa</summary>

Dòng đủ sai 1/11 ký tự, khoảng 9,09%. Nếu chỉ xét trường mã, sai 1/4 ký tự, tức 25%. Dòng cắt sai 0/10 ký tự nhìn thấy. Cả hai đều không khôi phục được mã gốc, nên số mã đúng là 0/2. Hãy thay hai giả định bằng `observed` của lần chạy rồi tính lại.

</details>

## Khi kết quả khác dự kiến

Điểm thấp hoặc bản chép rỗng vẫn là kết quả đo. Nếu chương trình dừng với lỗi `ocr`, kiểm tra `tesseract --list-langs` có `vie` và máy có phông `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`. Nếu lỗi `asr`, kiểm tra `espeak-ng --voices=vi`, môi trường Python và khả năng tải mô hình công khai. Nếu mới có hai dòng JSON, phần âm thanh chưa hoàn tất.

## Tài liệu đối chiếu

- [Pillow ImageDraw](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html) và [các chế độ phân đoạn của Tesseract](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) giải thích cách đo độ dài dòng và vì sao dùng `--psm 7`.
- [Hướng dẫn eSpeak NG](https://manpages.debian.org/bookworm/espeak-ng/espeak-ng.1.en.html) và [danh sách giọng đọc](https://github.com/espeak-ng/espeak-ng/blob/master/docs/languages.md) mô tả cách chọn `vi` và ghi WAV.
- [faster-whisper 1.2.1](https://pypi.org/project/faster-whisper/1.2.1/), [bản mô hình đã chọn](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356) và [tải theo phiên bản](https://huggingface.co/docs/huggingface_hub/en/guides/download) giúp kiểm tra cách chạy CPU và tái lập lần đo.
