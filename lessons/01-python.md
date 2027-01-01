# 01 · Từ một dòng Python đến chương trình có kiểm thử

[← Mục lục](../README.md)

Một nhóm hỗ trợ muốn đếm yêu cầu nhắc đến “hoàn tiền” trong ngày. Tin nhắn có thể viết hoa, thừa khoảng trắng hoặc lặp lại cùng một cụm từ. Trước khi thử mô hình, hãy làm một công cụ đếm đơn giản mà đồng đội có thể chạy lại và kiểm tra.

## Mục tiêu

- Tạo môi trường Python riêng và kiểm tra trình thông dịch đang dùng.
- Biến quy tắc đếm thành hàm có kiểu dữ liệu, xử lý lỗi và giao diện dòng lệnh (CLI).
- Viết kiểm thử cho các trường hợp dễ hiểu nhầm và lưu thay đổi bằng Git.

## 1. Chuẩn bị chỗ thực hành

Dùng một thư mục thực hành riêng. Các ví dụ dùng Python 3.9 trở lên và thư viện chuẩn. Nếu cài mới, chọn bản Python 3 còn được hỗ trợ. Trên macOS hoặc Linux, mở terminal rồi chạy các lệnh sau.

```bash
mkdir -p support-lab
cd support-lab
python3 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

Trên Windows PowerShell, dùng `py -m venv .venv` và `.\.venv\Scripts\Activate.ps1`. Nếu không kích hoạt, có thể gọi trực tiếp `.venv/bin/python` trên macOS/Linux hoặc `.\.venv\Scripts\python.exe` trên Windows.

Kiểm tra đường dẫn in ra có chứa `.venv`. Môi trường ảo tách gói phụ thuộc giữa các dự án. Khi cần cài gói, dùng `python -m pip` để gọi đúng trình quản lý gói của Python đang chạy. Ghi phiên bản Python và cách dựng lại môi trường vào README.

## 2. Xác định đơn vị đếm

Trong Python, biến là tên tham chiếu đến một giá trị. Một tin nhắn có kiểu chuỗi `str`. Danh sách `list[str]` giữ nhiều tin theo thứ tự và có thể chứa phần tử trùng. Một số nguyên `int` đủ để lưu kết quả đếm. Thử chạy đoạn sau trong một tệp hoặc trình thông dịch.

```python
messages = ["Hoàn tiền giúp mình", "Giá gói tháng?", "HOÀN   TIỀN, hoàn tiền"]
total = 0
for message in messages:
    normalized = " ".join(message.casefold().split())
    if "hoàn tiền" in normalized:
        total += 1
print(total)  # 2
```

`for` lần lượt gán từng chuỗi cho `message`. `casefold()` chuẩn hóa chữ hoa và thường để so sánh. `split()` tách theo khoảng trắng, rồi `join` nối lại bằng một dấu cách. Toán tử `in` trả về giá trị đúng hoặc sai. Dấu thụt dòng cho biết lệnh nào thuộc vòng lặp và điều kiện.

Tin thứ ba đóng góp đúng một đơn vị. Nếu mục tiêu là đếm số lần cụm từ xuất hiện, kết quả phải là ba. Hai cách đếm trả lời hai câu hỏi khác nhau. Ghi rõ lựa chọn trước khi viết test.

## 3. Tách logic khỏi cách nhận dữ liệu

Lưu đoạn mã độc lập dưới đây thành `count_tickets.py` trong thư mục thực hành. Phần xử lý chính trả về số nguyên, còn `main` nhận tham số và in kết quả.

```python
import argparse
import unicodedata
import unittest

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.casefold().split())

def count_tickets(messages: list[str], keyword: str) -> int:
    phrase = normalize(keyword)
    if not phrase:
        raise ValueError("Từ khóa không được để trống")
    return sum(1 for message in messages if phrase in normalize(message))

class CountTests(unittest.TestCase):
    def test_repeated_phrase(self):
        self.assertEqual(count_tickets(["Hoàn tiền, hoàn tiền"], "HOÀN tiền"), 1)

    def test_empty_list(self):
        self.assertEqual(count_tickets([], "hóa đơn"), 0)

    def test_blank_keyword(self):
        with self.assertRaises(ValueError):
            count_tickets(["Xin chào"], "  ")

    def test_unicode_and_spaces(self):
        text = unicodedata.normalize("NFD", "HOÀN    TIỀN")
        self.assertEqual(count_tickets([text], "hoàn tiền"), 1)

def main() -> None:
    parser = argparse.ArgumentParser(description="Đếm số tin chứa cụm từ")
    parser.add_argument("messages", nargs="*")
    parser.add_argument("--keyword", default="hoàn tiền")
    args = parser.parse_args()
    try:
        print(count_tickets(args.messages, args.keyword))
    except ValueError as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    main()
```

Ký hiệu `-> int` mô tả kiểu trả về dự kiến. Python không tự kiểm tra mọi chú thích kiểu lúc chạy. Ví dụ, nếu nguồn JSON trả về `null` thay cho tin nhắn, hãy kiểm tra dữ liệu ngay khi đọc. Đừng tự động biến giá trị thiếu thành chữ `"None"`.

Hàm `normalize` dùng NFC để hai cách mã hóa dấu tiếng Việt tương đương có cùng biểu diễn. Trong `sum`, biểu thức sinh tạo một số 1 cho mỗi tin khớp. Trường hợp từ khóa rỗng cần xử lý riêng vì chuỗi rỗng nằm trong mọi chuỗi.

Chạy lần lượt các lệnh dưới đây. Hai lệnh đầu cho kết quả 2 và 1. Lệnh cuối phải báo bốn kiểm thử thành công.

```bash
python count_tickets.py "Hoàn tiền" "Lỗi đăng nhập" "HOÀN   TIỀN"
python count_tickets.py --keyword "hóa đơn" "Gửi hóa đơn" "Xin chào"
python -m unittest -v count_tickets
```

Khi `unittest` nhập mô-đun, điều kiện `__name__ == "__main__"` sai nên CLI không chạy. Nhờ đó, có thể gọi cùng một hàm từ test, CLI và sau này từ API. Thử `python count_tickets.py --keyword " "` để xem thông báo lỗi và mã thoát khác 0.

## 4. Lưu một thay đổi có thể xem lại

Chỉ thực hành các lệnh Git dưới đây trong thư mục riêng vừa tạo. Nếu thư mục đã có Git, bỏ qua `git init`. Tạo tệp `.gitignore` chứa ba dòng sau.

```text
.venv/
__pycache__/
.env
```

```bash
git init
git status --short
git add .gitignore count_tickets.py
git diff --cached
git commit -m "Count support messages matching a normalized phrase"
```

`git add` đưa phiên bản hiện tại của tệp vào vùng chờ. `git diff --cached` cho thấy nội dung sẽ nằm trong commit. Nếu sửa tiếp, chạy lại test rồi thêm phiên bản mới vào vùng chờ. Trước khi chia sẻ, kiểm tra cả lịch sử và dữ liệu mẫu để tránh lộ khóa hoặc tin nhắn thật.

## Lỗi thường gặp

| Hiện tượng | Cách kiểm tra |
| --- | --- |
| Máy báo thiếu gói dù đã cài | So đường dẫn `sys.executable` với môi trường dự kiến |
| CLI nhận ba tin thay vì một | Đặt mỗi tin nhiều từ trong một cặp dấu nháy |
| Kết quả hợp lệ về cú pháp nhưng sai ý | Kiểm tra những câu phủ định như “tôi không muốn hoàn tiền” |

## Bài tập

1. Viết test cho hai tin giống hệt nhau, mỗi tin lặp cụm “hoàn tiền” hai lần. Kết quả bao nhiêu?
2. Tìm một câu mà công cụ đếm đúng theo quy tắc, nhưng sẽ phân loại sai nếu dùng để phát hiện yêu cầu thực sự.

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Trong một phương thức test của `CountTests`, đặt `text = "hoàn tiền, hoàn tiền"` rồi gọi `self.assertEqual(count_tickets([text, text], "hoàn tiền"), 2)`. Mỗi phần tử là một bản ghi. Dùng `set` sẽ làm mất một bản ghi, còn đếm số lần xuất hiện sẽ cho bốn.
2. “Tôi đã được hoàn tiền rồi, cảm ơn” vẫn chứa cụm từ. Phân loại ý định cần nhãn khác cho yêu cầu mới và thông báo đã giải quyết. Lưu câu này làm ví dụ kiểm thử khi chuyển sang học máy.

</details>

## Khi nào học tiếp?

Bạn có thể tự dựng môi trường, giải thích vì sao một tin chỉ được đếm một lần, thêm một test thất bại rồi sửa code để test qua, và đọc được chính xác phần thay đổi trước commit.

## Đọc thêm

- [Python Tutorial · Virtual Environments and Packages](https://docs.python.org/3/tutorial/venv.html)
- [Python · argparse](https://docs.python.org/3/library/argparse.html)
- [Python · unittest](https://docs.python.org/3/library/unittest.html)
- [Pro Git · Recording Changes to the Repository](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)

<!-- nav -->

---

[← Tự đánh giá](../reference/diagnostic.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 02 →](02-data.md)

**Kiểm tra sau bài** · Thêm test khoảng trắng, chữ hoa và ticket nhắc cùng từ hai lần. [Tự ôn 01](../practice/README.md) với lệnh `python3 practice/study.py --topic 01 --quiz` từ gốc repo.
