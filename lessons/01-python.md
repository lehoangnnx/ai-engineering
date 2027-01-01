# 01 · Từ một dòng Python đến chương trình có kiểm thử

**01/40** · [← Trang chủ](../README.md) · [Mục lục](../practice/map.md#chang-1) · [02 →](02-data.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Một hộp hay một giá trị đúng?](#bao-gia)

**Thử ngay trên GitHub.** Một *ticket* là một yêu cầu hỗ trợ. Trong bài này, mỗi ticket chỉ có một tin. Hãy đọc ba tin sau và đoán có bao nhiêu ticket nhắc đến cụm “hoàn tiền”.

1. “Hoàn tiền giúp mình”
2. “Giá gói tháng?”
3. “HOÀN   TIỀN, hoàn tiền”

<details>
<summary>Đã đoán xong? Mở để kiểm tra</summary>

**Hai ticket**, ở dòng 1 và 3. Cụm từ xuất hiện ba lần, nhưng khách ở dòng 3 chỉ gửi một tin. Hãy giữ dự đoán này để kiểm tra đoạn Python ở mục 2.

</details>

**Nếu đang đọc trên điện thoại**, bạn có thể đọc mục 2 và lần theo từng dòng của vòng lặp. Khi có máy tính, quay lại mục 1. Sau buổi này, bạn sẽ có tệp `count_tickets.py`, bốn kiểm thử mẫu và một kiểm thử do bạn tự viết. Nếu đã quen Python, hãy thử tự viết hàm trước khi xem mục 3.

## Mục tiêu

- Tạo môi trường Python riêng và kiểm tra trình thông dịch đang dùng.
- Viết hàm đếm có chú thích kiểu dữ liệu, xử lý đầu vào không hợp lệ và cho phép người dùng chạy chương trình từ dòng lệnh (CLI).
- Viết kiểm thử cho các trường hợp dễ hiểu nhầm và lưu thay đổi bằng Git.

## 1. Chuẩn bị chỗ thực hành

Mở một thư mục dành cho việc học, chẳng hạn `projects`. Nếu bạn đã tải giáo trình vào `projects/ai-engineering`, hãy đứng ở `projects` trước khi chạy các lệnh dưới đây. Như vậy `support-lab` là thư mục riêng nằm cạnh `ai-engineering`. Chỉ chạy `git init` trong thư mục thực hành.

Kiểm tra `python3 --version` và `git --version` (trên Windows dùng `py -3 --version` cho Python). Nếu thiếu, xem hướng dẫn cài [Python](https://www.python.org/downloads/) và [Git](https://git-scm.com/downloads).

Các ví dụ dùng Python 3.9 trở lên và thư viện chuẩn. Nếu cài mới, chọn bản Python 3 còn được hỗ trợ. Trên macOS hoặc Linux, mở terminal rồi chạy các lệnh sau.

```bash
mkdir -p support-lab
cd support-lab
python3 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

Trên Windows PowerShell, dùng `py -m venv .venv` và `.\.venv\Scripts\Activate.ps1`. Nếu không kích hoạt, có thể gọi trực tiếp `.venv/bin/python` trên macOS/Linux hoặc `.\.venv\Scripts\python.exe` trên Windows.

Kiểm tra đường dẫn vừa in ra có trỏ tới `.venv` của đúng dự án hay không. Chạy thêm `python -c "import sys; print(sys.prefix != sys.base_prefix)"`. Kết quả `True` [xác nhận Python đang chạy trong một môi trường ảo](https://docs.python.org/3/library/venv.html#how-venvs-work). Kiểm tra cả hai để tránh dùng nhầm môi trường ảo của dự án khác. Môi trường này giúp mỗi dự án dùng các gói riêng. Khi cần cài gói, chạy `python -m pip` để dùng đúng trình quản lý gói của phiên bản Python đang chạy. Ghi vào README phiên bản Python và các bước tạo lại môi trường.

## 2. Xác định đơn vị đếm

Trong Python, biến là tên tham chiếu đến một giá trị. Một tin nhắn có kiểu chuỗi `str`. Danh sách `list[str]` giữ nhiều tin theo thứ tự và có thể chứa phần tử trùng. Một số nguyên `int` đủ để lưu kết quả đếm. Trong thư mục `support-lab`, tạo tệp `first.py`, chép đoạn dưới vào rồi chạy `python first.py` trong terminal đã kích hoạt môi trường ảo. Đối chiếu kết quả với dự đoán ở đầu bài.

```python
messages = ["Hoàn tiền giúp mình", "Giá gói tháng?", "HOÀN   TIỀN, hoàn tiền"]
total = 0
for message in messages:
    normalized = " ".join(message.casefold().split())
    if "hoàn tiền" in normalized:
        total += 1
print(total)  # 2
```

Ở mỗi lượt lặp, `for` gán một tin nhắn cho biến `message`. Hàm `casefold()` giúp so sánh chuỗi mà không phân biệt chữ hoa và chữ thường. Hàm `split()` tách chuỗi theo khoảng trắng, rồi `join` nối các phần lại bằng một dấu cách. Nếu chuỗi đã chuẩn hóa chứa “hoàn tiền”, phép kiểm tra bằng `in` trả về `True` và chương trình tăng `total` thêm một. Hãy nhìn vào độ thụt đầu dòng để xác định câu lệnh nào nằm trong vòng lặp và câu lệnh nào nằm trong nhánh `if`.

Tin thứ ba nhắc đến “hoàn tiền” hai lần. Vì sao chương trình chỉ cộng một? Điều kiện `if` chỉ kiểm tra xem tin đó có chứa cụm từ hay không. Trong cả danh sách có hai tin khớp, nhưng cụm từ xuất hiện tổng cộng ba lần. Trước khi viết kiểm thử, hãy xác định bạn muốn đếm tin nhắn hay đếm số lần xuất hiện.

![Sau chuẩn hóa, tin thứ ba đóng góp một tin khớp nhưng hai lần nhắc. Tổng cộng có hai tin và ba lần nhắc.](images/counting.svg)

## 3. Tách phần xử lý khỏi cách nhận dữ liệu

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

Hàm `normalize` dùng dạng chuẩn Unicode NFC để những chữ tiếng Việt có dấu được mã hóa theo các cách tương đương có cùng biểu diễn. Trong `sum`, biểu thức sinh trả về số 1 cho mỗi tin khớp. Cần kiểm tra từ khóa rỗng trước, vì phép tìm chuỗi rỗng trong bất kỳ chuỗi nào cũng trả về `True`.

Chạy lần lượt các lệnh dưới đây. Hai lệnh đầu cho kết quả 2 và 1. Lệnh cuối phải báo bốn kiểm thử thành công.

```bash
python count_tickets.py "Hoàn tiền" "Lỗi đăng nhập" "HOÀN   TIỀN"
python count_tickets.py --keyword "hóa đơn" "Gửi hóa đơn" "Xin chào"
python -m unittest -v count_tickets
```

Khi `unittest` nạp mô-đun để chạy kiểm thử, điều kiện `__name__ == "__main__"` không thỏa mãn nên chương trình sẽ bỏ qua phần đọc tham số dòng lệnh. Bạn có thể dùng lại cùng một hàm đếm trong bài kiểm thử, trên dòng lệnh và sau này trong API. Thử chạy `python count_tickets.py --keyword " "` để xem thông báo lỗi. [Hàm `parser.error`](https://docs.python.org/3/library/argparse.html#argparse.ArgumentParser.error) ghi lỗi vào luồng lỗi và trả mã thoát 2. Gõ `echo $?` ngay sau lệnh đó trên macOS/Linux, hoặc `$LASTEXITCODE` trong PowerShell. So với lần chạy đầu cũng in số 2 nhưng kết thúc thành công với mã 0. Một số là kết quả đếm, số kia cho biết lệnh có chạy thành công hay không.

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
| Đếm đúng cụm từ nhưng hiểu sai ý khách | Kiểm tra những câu phủ định như “tôi không muốn hoàn tiền” |

## Bài tập

1. Viết kiểm thử cho hai tin giống hệt nhau, mỗi tin lặp cụm “hoàn tiền” hai lần. Nếu đếm theo tin nhắn, hàm cần trả về bao nhiêu?
2. Tìm một câu mà công cụ đếm đúng theo quy tắc, nhưng sẽ phân loại sai nếu dùng để phát hiện yêu cầu thực sự.

<details>
<summary>Lời giải và cách tự kiểm tra</summary>

1. Trong một phương thức test của `CountTests`, đặt `text = "hoàn tiền, hoàn tiền"` rồi gọi `self.assertEqual(count_tickets([text, text], "hoàn tiền"), 2)`. Mỗi phần tử là một bản ghi. Dùng `set` sẽ làm mất một bản ghi, còn đếm số lần xuất hiện sẽ cho bốn.
2. “Tôi đã được hoàn tiền rồi, cảm ơn” vẫn chứa cụm từ. Phân loại ý định cần nhãn khác cho yêu cầu mới và thông báo đã giải quyết. Lưu câu này làm ví dụ kiểm thử khi chuyển sang học máy.

</details>

## Khi nào học tiếp?

Chạy lại `python -m unittest -v count_tickets` sau khi thêm kiểm thử ở bài tập 1. Nếu cả năm kiểm thử đều đạt và bạn giải thích được vì sao hai tin giống nhau vẫn được tính hai lần, hãy chuyển đến [câu tự kiểm tra](#tu-kiem-tra). Lưu ý rằng lệnh Git ở mục 4 chỉ lưu phiên bản bốn kiểm thử. Nhớ xem lại thay đổi và lưu thêm lần nữa nếu muốn giữ cả bài làm.

**Thử thách thêm nếu còn thời gian.** Viết một kiểm thử mà chương trình hiện tại chưa vượt qua. Ví dụ, bổ sung yêu cầu báo `TypeError` với thông điệp “Cần chuỗi” nếu một phần tử là `None`. Dùng `self.assertRaisesRegex(TypeError, "Cần chuỗi")` trong khối `with`. Nếu chỉ kiểm tra loại lỗi, thư viện Unicode đã ném `TypeError` và test sẽ qua ngay cả khi bạn chưa xử lý đầu vào.

## Đọc thêm

- [Python Tutorial · Virtual Environments and Packages](https://docs.python.org/3/tutorial/venv.html)
- [Python · argparse](https://docs.python.org/3/library/argparse.html)
- [Python · unittest](https://docs.python.org/3/library/unittest.html)
- [Pro Git · Recording Changes to the Repository](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)

<a id="bao-gia"></a>

## Báo giá B2B · Một hộp hay một giá trị đúng?

Khách sửa yêu cầu từ 12 thành 120 hộp M8. Bộ đọc email trả về `qty=True`. Python cho phép `True * 50000` và kết quả nhìn hệt tiền một hộp. Nếu chỉ kiểm tra số dương, ta vừa biến lỗi đọc thư thành báo giá hợp lệ.

**Bạn sẽ xử lý thế nào?** Viết hai test cho `parse` trong `starter.py`. Một test phải bắt được lỗi trên. Test kia phải ngăn cách sửa quá tay làm mất đơn chỉ mua một hộp.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Cho cùng mã hàng và đơn vị, `True` phải trả `None` còn `1` phải giữ nguyên. `isinstance(True, int)` vẫn đúng vì `bool` kế thừa `int`. Trong hợp đồng JSON này, kiểm tra `type(qty) is int` rồi mới xét khoảng. Đừng dùng `int(qty)` để chữa dữ liệu. Nó cũng biến 1,9 thành 1. Số 12 vẫn qua bước này dù sai ý khách. Ta sẽ giải quyết ở bài 07.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 02 →](02-data.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Khách gửi hai tin giống hệt nhau, mỗi tin nhắc “hoàn tiền” hai lần. Hàm đếm theo tin phải trả về mấy?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**2 tin.** Đếm số lần xuất hiện sẽ ra 4. Loại trùng theo nội dung sẽ chỉ còn 1 tin.

</details>

**Bài tự làm** · Thêm test khoảng trắng, chữ hoa và ticket nhắc cùng từ hai lần.

[Đối chiếu bài 01 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-01)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do). Nếu đang ở `support-lab`, mở terminal thứ hai trong `ai-engineering`. Lệnh kiểm thử ở mục 3 vẫn chạy trong `support-lab`.

- Ôn nhanh với `python3 practice/study.py --topic 01 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 01`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 01`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

---

Hai tin này có thể thuộc cùng một yêu cầu hỗ trợ. Sang bài 02, bạn sẽ dùng SQL để đếm đúng số yêu cầu.

**[Bài tiếp theo · 02 · Dữ liệu và SQL →](02-data.md)**

[← Trang chủ](../README.md) · [Mục lục](../practice/map.md#chang-1) · [Thuật ngữ](../reference/glossary.md) · **01/40**
