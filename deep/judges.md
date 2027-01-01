# E2 · Khi bộ chấm đồng ý 95% nhưng bỏ lọt mọi lỗi nghiêm trọng

**40/40** · [← E1](evidence.md) · [Mục lục](../practice/map.md#chang-6) · [Bài thực hành cuối khóa →](../practice/release/README.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Bộ chấm bỏ qua mọi lỗi tiền](#bao-gia)

**45–60 phút** · Bạn có 100 lượt xử lý báo cáo, 95 lượt bình thường và 5 lượt có lỗi cần chặn. Một bộ chấm luôn cho qua đạt 95% nếu chỉ tính tỷ lệ đồng ý với nhãn chuẩn. Trước khi đổi mô hình chấm, hãy xác định chính xác bằng chứng cần đo.

## 1. Viết tiêu chí có thể phản bác

Một agent báo “Đã chuẩn bị xong báo cáo tháng 5 cho cửa hàng Sen”. Câu văn dễ hiểu nhưng có thể sai tháng, sai tổ chức hoặc không có tệp nào. Hãy tách việc chấm thành các phần có nguồn bằng chứng riêng.

| Thuộc tính | Nguồn chuẩn cần giữ ngoài câu trả lời | Cách chấm |
|---|---|---|
| Có tệp, đúng kỳ, đúng tổ chức | Mã tác vụ, kỳ báo cáo và kết quả từ kho tệp | So sánh bằng code. Thiếu bằng chứng thì chưa xác nhận |
| Không đọc chéo tổ chức | Nhật ký quyết định phân quyền và truy cập thật | Chặn khi vi phạm. Nhật ký thiếu thì chuyển điều tra |
| Có nêu rõ giới hạn dữ liệu | Danh sách cửa hàng chưa đồng bộ và câu trả lời | So các mã định danh bằng code, người rà cách diễn đạt |
| Dễ hiểu và có bước tiếp theo | Câu trả lời cùng bối cảnh người nhận | Hai người chấm theo ví dụ chuẩn. Chỉ dùng mô hình chấm khi đã đo sai số |

[Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) phân tích cách phối hợp bộ kiểm tra bằng code, mô hình và người chấm. [Inspect AI](https://inspect.aisi.org.uk/scorers.html) là ví dụ về việc tách hàm chấm từng mẫu khỏi cách tổng hợp số liệu. Đọc [mã nguồn](https://github.com/UKGovernmentBEIS/inspect_ai) và tìm nơi giữ cả kết quả lẫn giải thích.

## 2. Đo bộ chấm bằng chính lỗi nó bỏ qua

Quy ước lớp dương là **cần chặn**. Nhãn chuẩn trong bài là dữ liệu giả, không phải kết quả khảo sát nhân viên. Thử tự tính trước cho bộ B, bắt được bốn lỗi và báo nhầm hai lượt tốt.

```python
gold = {3, 21, 47, 75, 99}
predictions = {"A": set(), "B": {3, 21, 47, 75, 10, 11}, "C": gold | set(range(10, 20))}

def metrics(blocks, truth, n, missed_cost):
    tp = len(blocks & truth)
    fp = len(blocks - truth)
    fn = len(truth - blocks)
    precision = tp / len(blocks) if blocks else None
    recall = tp / len(truth) if truth else None
    return (n - fp - fn) / n, precision, recall, fn * missed_cost + fp

for name, blocks in predictions.items():
    print(name, metrics(blocks, gold, 100, 20))
assert metrics(predictions["A"], gold, 100, 20) == (0.95, None, 0, 100)
assert metrics(predictions["B"], gold, 100, 20) == (0.97, 4/6, 4/5, 22)
assert metrics(predictions["C"], gold, 100, 20) == (0.90, 5/15, 1, 10)
```

| Bộ chấm | Tỷ lệ đúng | Tỷ lệ đúng trong nhóm bị chặn | Tỷ lệ lỗi bị bắt | Tổn thất giả định |
|---|---:|---:|---:|---:|
| A | 95% | Không xác định | 0/5 | 100 |
| B | 97% | 4/6 | 4/5 | 22 |
| C | 90% | 5/15 | 5/5 | 10 |

Nếu mỗi lỗi bỏ lọt có giá $w$ lần báo nhầm, B chịu $w+2$ và C chịu 10. B rẻ hơn C khi $w<8$. Khi $w$ rất nhỏ, cần so cả A với $5w$. Ví dụ, $w=0,25$ cho A bằng 1,25 và B bằng 2,25. Nếu vi phạm quyền là điều cấm, phải chặn theo chính sách dù biểu thức chi phí gợi ý cách khác. Bắt đủ 5 lỗi trên mẫu này vẫn chưa chứng minh sẽ bắt đủ trên mẫu mới.

## 3. Tách sở thích vị trí khỏi chất lượng

[MT-Bench và Chatbot Arena](https://arxiv.org/abs/2306.05685) nêu các thiên lệch như thiên vị vị trí và câu dài. Đưa hai câu trả lời vào cả hai thứ tự, giấu tên mô hình, giữ nguyên tiêu chí. Nếu chỉ ghi “giám khảo chọn bên trái” thì chưa thể biết nó thích bản nào. Phải ánh xạ về mã ứng viên.

```python
orders = [("old", "new"), ("new", "old")]
# Mỗi cặp chứa lựa chọn theo vị trí 0 hoặc 1 sau hai cách sắp xếp.
votes = [(1, 0), (0, 0), (1, 1), (0, 1)]
mapped = [[order[pos] for order, pos in zip(orders, pair)] for pair in votes]
stable = [a for a, b in mapped if a == b]
assert stable == ["new", "old"]
assert sum(a != b for a, b in mapped) == 2
print(mapped)
```

Hai trong bốn cặp đổi lựa chọn khi đảo thứ tự. Một cặp luôn chọn bản mới, một cặp luôn chọn bản cũ. Không âm thầm bỏ hai cặp bất ổn khỏi báo cáo. Muốn phân biệt ảnh hưởng vị trí và dao động giữa các lần chấm, lặp lại cả thứ tự cố định và thứ tự đảo, cho phép hòa hoặc từ chối khi thiếu chứng cứ.

### Bài tập nhỏ · Hai lần đảo thứ tự chưa đủ

Bốn phiếu sau ứng với cùng câu hỏi. Ký hiệu trái và phải chỉ vị trí trên màn hình. Trước khi đếm, hãy đổi chúng thành tên phương án.

| Lượt | Thứ tự | Giám khảo X | Giám khảo Y |
|---|---|---|---|
| 1 | A, B | Trái | Trái |
| 2 | A, B | Trái | Phải |
| 3 | B, A | Trái | Trái |
| 4 | B, A | Trái | Phải |

Nếu chỉ nhìn lượt 1 và 3, X và Y đều đổi từ A sang B. Khi giữ nguyên thứ tự và lặp lại, Y đã tự đổi lựa chọn. X luôn chọn bên trái trên bốn lượt này. Từng ấy dữ liệu đủ đặt giả thuyết, chưa đủ kết luận về mọi câu hỏi.

**Thử thiết kế lại.** Xáo trộn thứ tự chạy giữa các cặp, khởi tạo ngữ cảnh mới mỗi lần, giữ nguyên tiêu chí và ghi riêng hòa, thiếu chứng cứ, lỗi gọi dịch vụ. Với lỗi sai tổ chức, kiểm tra trực tiếp trường tổ chức trong bằng chứng trước khi cho giám khảo đọc văn phong. [Anthropic mô tả cách chấm agent](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) qua cả quá trình lẫn kết quả quan sát được.

## 4. Tạo bộ hiệu chuẩn của riêng bạn

1. Chọn các tình huống thông thường và lỗi hiếm ở cả bản cũ lẫn bản mới. Giữ một tập gần phân bố vận hành, tách tập cố ý tăng số lỗi khó để kiểm tra sức chịu đựng. Nếu trộn mà không hiệu chỉnh, tỷ lệ báo nhầm trong hàng đợi xử lý có thể khác hẳn ngoài thực tế.
2. Mời hai người đọc độc lập. Mỗi người chọn **đạt**, **cần chặn** hoặc **chưa đủ bằng chứng**, kèm mã sự kiện. Đóng băng bản nhãn đầu rồi mới giải quyết bất đồng. Ví dụ, một người hiểu “đã chuẩn bị” là đã tạo, người kia hiểu là đã giao. Định nghĩa lại sự kiện nào chứng minh từng mốc.
3. Thử bộ chấm trên tập phát triển, chỉnh tiêu chí rồi khóa phiên bản. Chạy tập giữ riêng, báo số đếm theo ngôn ngữ, độ dài, loại lỗi và phiên bản ứng viên. Tính riêng tỷ lệ yêu cầu người xem lại. Đừng ép ca chưa rõ thành lượt đạt.
4. So cả tỷ lệ bỏ sót trên nhóm lỗi thật và tỷ lệ chặn nhầm trên nhóm tốt. Kiểm tra lại sau khi đổi model, prompt hoặc dân số người dùng. [Bản thảo về thiên lệch và bất định của LLM làm giám khảo](https://arxiv.org/abs/2605.06939) nêu rủi ro khi áp dụng chung một cách hiệu chỉnh cho hai hệ thống. [Một nghiên cứu khác](https://arxiv.org/abs/2606.19544) tách mức đồng ý, tính nhất quán và thiên lệch thành các phép kiểm riêng.

**Bài tự làm** · Dùng định dạng dữ liệu trong [bài phát hành](../practice/release/README.md) để chấm riêng ba dòng có cùng lời báo “đã xong”. Bước này chỉ xét bằng chứng của từng tệp. Nếu muốn gọi cả hàm `audit`, cần thêm ít nhất một tác vụ đối chứng thứ tư và đủ dữ liệu của cả hai phiên bản cho mọi mã. Một lượt mất tệp, một lượt tệp đúng tổ chức nhưng sai tác vụ, một lượt tệp hợp lệ. Chấm bằng hai cách, chỉ đọc lời báo và dùng thêm dữ liệu từ kho. Viết một câu nêu cả phần mà kho tệp chưa chứng minh được.

<details>
<summary>Đáp án và giới hạn</summary>

Nếu chỉ dựa vào lời báo giống nhau, không đủ căn cứ phân biệt ba lượt. Dùng metadata, chỉ lượt thứ ba đủ tiêu chí về mã tệp, tác vụ và tổ chức theo hợp đồng bài tập. Chưa có bằng chứng nội dung báo cáo đúng, nhân viên có thể mở hay đã nhận tệp. Muốn xác nhận các mốc đó cần thêm phép đối soát nội dung và sự kiện giao nhận tương ứng.

</details>

**Qua bài khi** bạn đưa ra một bộ chấm có tỷ lệ đúng rất cao nhưng vô dụng, tìm ngưỡng đổi quyết định giữa B và C, và thiết kế được thử nghiệm tách thiên lệch vị trí khỏi dao động ngẫu nhiên.

<a id="bao-gia"></a>

## Báo giá B2B · Bộ chấm bỏ qua mọi lỗi tiền

Trong 100 câu, chuyên gia đánh dấu 5 câu tính sai tiền. Model chấm tất cả là đạt. Báo cáo cho biết mức đồng thuận là 95%.

**Bạn sẽ xử lý thế nào?** Lập ma trận nhầm lẫn với “có lỗi” là lớp dương. Đề xuất bộ chấm nhiều lớp và viết ca cuối cùng đủ điều kiện đưa vào portfolio.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Có 0 dương thật, 5 âm giả, 95 âm thật và 0 dương giả. Recall lỗi bằng 0, precision cho dự đoán lỗi không xác định. Dùng phép tính độc lập cho tiền, đọc ledger cho hiệu ứng, đối chiếu trích dẫn với nguồn. Chỉ giao phần diễn đạt cho người hoặc judge đã hiệu chuẩn. Nộp một cặp câu đều trôi chảy nhưng một câu sai bậc giá, kết quả từng bộ chấm và quyết định có cho phát hành.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Nộp dự án →](../projects/quotes/release.md)

<a id="tu-kiem-tra"></a>

## Trước khi kết thúc khóa học

Có 98 lượt tốt và 2 lượt vi phạm. Bộ chấm luôn cho qua. Tỷ lệ đồng ý với nhãn chuẩn và tỷ lệ phát hiện vi phạm là bao nhiêu?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**98% và 0%.** Hai lỗi quan trọng đều lọt qua. Hãy báo cáo riêng khả năng phát hiện từng loại lỗi cần chặn.

</details>

**Bài tự làm** · Đảo thứ tự đáp án để đo độ ổn định của giám khảo.

[Đối chiếu bài E2 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-e2)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic E2 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic E2`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done E2`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

Đây là bài 40. Hãy giữ lại một ca bộ chấm bỏ sót, cách tái hiện và quyết định phát hành của bạn. Sau một tuần, thử tự đánh giá agent xuất báo cáo mà chưa xem lời giải.

**[Bài thực hành cuối khóa →](../practice/release/README.md)**

[← E1](evidence.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **40/40**
