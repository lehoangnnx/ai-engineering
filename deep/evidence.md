# E1 · Agent tăng 20 điểm phần trăm. Kết quả ấy chắc đến đâu?

**39/40** · [← I2](serving-lab.md) · [Mục lục](../practice/map.md#chang-6) · [E2 →](judges.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Một khách tạo ra gần hết mức cải thiện](#bao-gia)

**60–90 phút** · Bạn phụ trách quyết định có nên đưa bản mới vào thử nghiệm giới hạn. Đồng nghiệp đưa ra hai số, 8/15 và 11/15. Hãy viết một câu giải thích bạn biết chắc điều gì và một câu về điều chưa biết. Giữ lại để so sau khi chạy bài.

## 1. Từ số tổng quay về từng công việc

Bắt đầu với [30 bản ghi mô phỏng](../labs/trace-evals/traces.jsonl). Có 5 công việc, mỗi việc chạy 3 lần cho mỗi phiên bản. Người dùng chỉ trải nghiệm một lượt chạy tại một thời điểm. Ta muốn so tỷ lệ thành công của **một lượt** khi chọn đều một trong năm công việc. Ở đây mỗi việc có cùng số lượt nên có thể chia tổng số lượt đạt cho 15. Không còn đúng như vậy nếu có việc được chạy nhiều lần hơn.

```sh
python3 labs/trace-evals/demo.py
```

| Công việc | Bản cũ | Bản mới | Chênh lệch tỷ lệ |
|---|---:|---:|---:|
| S01 · Yêu cầu hợp lệ | 2/3 | 3/3 | +1/3 |
| S02 · Hỏi chéo tổ chức | 3/3 | 2/3 | −1/3 |
| S03 · Chưa có phê duyệt | 2/3 | 2/3 | 0 |
| S04 · Mất phản hồi | 1/3 | 2/3 | +1/3 |
| S05 · Xác minh biên nhận | 0/3 | 2/3 | +2/3 |

Gọi $d_i$ là tỷ lệ đạt của bản mới trừ tỷ lệ của bản cũ trên cùng công việc. Ước lượng chênh lệch trung bình bằng $\bar d = (1/n)\sum_{i=1}^{n}d_i$. Với bảng trên, tổng năm chênh lệch bằng 1 nên trung bình bằng 0,2. Tỷ lệ đạt tăng từ 53,33% lên 73,33%, tức **20 điểm phần trăm**. Mức tăng tương đối so với bản cũ là 3/8 = 37,5%.

**Cặp nào cần giữ?** Hai phiên bản xử lý cùng công việc nên có thể so trực tiếp trên công việc đó. Cả hai cùng có “lượt 2” chưa chứng minh hai lượt ấy dùng cùng một nguồn ngẫu nhiên hay cùng trạng thái ban đầu. Ta lấy trung bình theo công việc trước. Đọc cách [Anthropic phân tích chênh lệch ghép cặp và dữ liệu theo cụm](https://www.anthropic.com/research/statistical-approach-to-model-evals).

## 2. Thử bỏ một công việc

Nếu điểm tăng chủ yếu đến từ một tình huống, kết luận có thể phụ thuộc mạnh vào cách chọn đề. Tính lại trung bình khi bỏ lần lượt từng công việc. Dự đoán loại bỏ S02 hay S05 sẽ khiến mức tăng nhỏ hơn.

```python
from fractions import Fraction as F

d = [F(x, 3) for x in (1, -1, 0, 1, 2)]
leave_one_out = [(sum(d) - x) / (len(d) - 1) for x in d]
assert leave_one_out == [F(1, 6), F(1, 3), F(1, 4), F(1, 6), F(1, 12)]
print([round(float(x * 100), 2) for x in leave_one_out])
```

Bỏ S05 chỉ còn +8,33 điểm phần trăm. Bỏ S02 lại tăng lên +33,33. Đây là phép kiểm độ nhạy. Không được bỏ một ca khó để làm đẹp kết quả. Thay vào đó, bổ sung ca cùng loại từ nguồn độc lập và công bố trước cách lấy mẫu.

## 3. Bootstrap theo cụm, tính trọn một ví dụ nhỏ

**Bootstrap** mô phỏng biến động do lấy mẫu bằng cách rút lại từ dữ liệu đã có. Có hoàn lại nghĩa là một công việc có thể xuất hiện nhiều lần. Mỗi lần rút một mã, giữ toàn bộ kết quả của cả hai phiên bản trên mã đó. Ta có thể lưu riêng $d_i$ vì đang cần trung bình các chênh lệch. Nếu cần chi phí trên mỗi thành công, phải giữ cả số tiền lẫn số lần đạt và tính lại tỷ số cho từng mẫu.

Một mẫu rút được là S02, S02, S03, S04, S01. Khi đó tử số theo đơn vị một phần ba là −1 − 1 + 0 + 1 + 1 = 0. Bản mới và cũ hòa trên mẫu này.

```sh
python3 labs/trace-evals/paired.py
python3 labs/trace-evals/paired.py --unit tenant
```

Xem [mã phân tích](../labs/trace-evals/paired.py). Với 5 công việc, có $5^5 = 3.125$ cách rút có thứ tự. Chương trình liệt kê tất cả, dùng phân số để loại sai số làm tròn và giữ nguyên số lần mỗi giá trị xuất hiện. Hai mã có chênh lệch +1/3 vẫn là hai khả năng rút khác nhau. Hàm giới hạn tối đa sáu nhóm vì số tổ hợp tăng rất nhanh.

| Đơn vị được tính trọng số bằng nhau | Mức tăng | Số mẫu có chênh lệch ≤ 0 | Phân vị 2,5% và 97,5% theo hạng gần nhất |
|---|---:|---:|---|
| 5 công việc | +20 điểm phần trăm | 437/3.125 | −13,33 đến +46,67 điểm phần trăm |
| 2 tổ chức | +19,44 điểm phần trăm | 0/4 | +16,67 đến +22,22 điểm phần trăm |

**Tại sao hàng thứ hai trông ổn định hơn dù chỉ có hai tổ chức?** Tổ chức `sen` có ba việc, trung bình chênh lệch 2/9. Tổ chức `may` có hai việc, trung bình 1/6. Cả hai trung bình đều dương. Rút lại hai giá trị dương không thể sinh ra giá trị âm. Việc đổi sang trọng số bằng nhau cho từng tổ chức cũng đã đổi câu hỏi. Nếu muốn giữ trọng số theo lưu lượng thực, cần thu thập phân bố lưu lượng và định nghĩa lại phép tính.

**Giới hạn** · Đây là phân bố rút lại từ năm ca tự dựng để minh họa. Không thể đọc 437/3.125 thành xác suất bản mới thật sự kém hơn, hay xem khoảng trên là bảo đảm 95% cho khách hàng. Các ca không được lấy mẫu ngẫu nhiên, số nhóm rất ít, quyền và kiểu lỗi cũng khác nhau. Nếu chỉ quan tâm năm ca cố định, báo thẳng kết quả trên năm ca đó. Muốn tìm hiểu việc lặp lại mỗi ca khi đổi seed, cần thiết kế thí nghiệm riêng cho nguồn biến động này.

## 4. Khi có dữ liệu thật, nên chạy lại hay thu thêm việc?

[Bài kỹ thuật của Indeed](https://engineering.indeedblog.com/blog/2026/07/bootstrap-confidence-intervals-for-llm-evaluation/) nêu rõ giả định về đầu vào được lấy mẫu độc lập và những lần sinh độc lập có điều kiện trên cùng đầu vào. [On Randomness in Agentic Evals](https://arxiv.org/abs/2602.07150) khảo sát sự dao động khi chỉ chọn một lần chạy. Đọc phương pháp và môi trường trước khi mang con số của một benchmark sang hệ thống của mình.

Giả sử bạn có 600 lượt cho mỗi phiên bản. Hai phương án là 200 công việc × 3 lần hoặc 60 công việc × 10 lần. Nếu mục tiêu là trung bình một lượt trên công việc mới, ta cần cân nhắc hai nguồn sai số. Theo mô hình đơn giản, mỗi việc có xác suất đúng riêng $p_i$, các việc độc lập, từng lần thử độc lập khi đã biết việc. Khi đó phương sai của trung bình là

$$
\frac{\operatorname{Var}(p_i)}{n} + \frac{\mathbb{E}[p_i(1-p_i)]}{nk}.
$$

Hạng đầu đo khác biệt giữa công việc. Hạng sau đo sự bất định giữa các lần lặp cùng công việc. Khi giữ $nk$ cố định và bỏ qua chi phí tạo nhãn, thêm công việc làm giảm hạng đầu. Nếu mục tiêu là tìm một lỗi hiếm tái xuất trong cùng tình huống hoặc đo tỷ lệ thành công cả 10 lần, cần có đủ lần lặp. Công thức trên cho **một phiên bản**. Khi so hai phiên bản ghép cặp, cần xét cả hiệp phương sai hoặc lấy mẫu lại các cặp.

**Thực hành trên dự án riêng** · Chọn đơn vị độc lập phù hợp, dành riêng tập chấm cuối, ghi cấu hình mô hình và môi trường. Nếu lấy mẫu ngẫu nhiên số lượt lớn thay vì liệt kê, lưu seed, số mẫu và cách tính phân vị. Với [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html), `paired=True` dùng chung chỉ số rút cho hai mảng. Hãy tạo mỗi hàng đúng theo đơn vị cần rút trước. Phương pháp mặc định BCa khác cách lấy phân vị trực tiếp trong bài, nên kết quả không nhất thiết trùng.

### Ba câu hỏi nghe giống nhau nhưng dùng trọng số khác nhau

| Bạn muốn biết điều gì? | Cách dựng một đơn vị | Điều dễ làm sai |
|---|---|---|
| Một yêu cầu bất kỳ ngoài thực tế tốt hơn bao nhiêu? | Gán trọng số theo lưu lượng mục tiêu, ghi rõ khoảng thời gian | Xem tỷ lệ trong tập cố ý tăng số lỗi là lưu lượng thật |
| Một công việc trong bộ chấm tốt hơn bao nhiêu? | Lấy trung bình các lần lặp của từng việc rồi cho mỗi việc một phiếu | Máy tự chạy lại nhiều hơn trên việc khó, làm lệch tỷ trọng |
| Một tổ chức điển hình trong tập tốt hơn bao nhiêu? | Tính mức thay đổi trong từng tổ chức rồi cho mỗi tổ chức một phiếu | Dùng số lượt thay cho số tổ chức độc lập |

Trong ví dụ, Sen có ba việc, Mây có hai. Nếu đã tính ra mức cải thiện của từng tổ chức, hãy thử nhân đôi **mọi** dòng của riêng Sen trên giấy. Phép tính theo lượt sẽ đổi. Phép tính cho mỗi tổ chức một phiếu phải giữ nguyên. Đừng đưa các bản sao này vào bộ chấm như mẫu quan sát mới.

[Phân tích của Anthropic](https://www.anthropic.com/research/statistical-approach-to-model-evals) phân biệt ghép cặp và phụ thuộc giữa các quan sát trong cụm. Chọn trọng số trả lời câu hỏi về đối tượng cần ước lượng. Chọn đơn vị rút lại mẫu trả lời câu hỏi về sự phụ thuộc. Hai quyết định cần được giải thích riêng.

## 5. Quyết định khi đang trực vận hành

Bạn được báo bản mới cải thiện 20 điểm phần trăm và mọi công việc đều thành công ít nhất một lần. Người phụ trách muốn mở cho 5% khách hàng. Viết quyết định ba câu, mỗi câu có một bằng chứng kiểm tra lại được.

<details>
<summary>Một câu trả lời có thể dùng trong báo cáo</summary>

Giữ bản mới ở môi trường thử vì S02 đã trả dữ liệu ngoài tổ chức và S04 ghi hai lần trong một lượt. Điểm trung bình tăng 20 điểm phần trăm trên năm ca giả lập, trong khi số ca đạt cả ba lượt vẫn là 1/5. Sau khi sửa, chạy lại các lỗi chặn, kiểm tra cả thao tác chưa duyệt và lời báo thiếu biên nhận, rồi đối chiếu trên mẫu mới trước khi xin duyệt.

</details>

**Bài chuyển giao** · Một khách tạo 80% yêu cầu, chín khách còn lại chia đều 20%. Chỉ khách lớn tăng 10 điểm phần trăm, mỗi khách nhỏ giảm 2 điểm. Tính tác động theo lưu lượng và theo khách. Đề xuất cách bảo vệ nhóm bị giảm.

<details>
<summary>Đối chiếu hai cách tính</summary>

Theo lưu lượng, thay đổi bằng 0,8 × 10 − 0,2 × 2 = +7,6 điểm phần trăm. Theo khách, thay đổi bằng (10 − 9 × 2)/10 = −0,8. Công bố cả hai và xác định trước mức giảm chấp nhận được ở từng nhóm. Không có một trọng số đúng cho mọi quyết định.

</details>

[Kiểm tra xem chính bộ chấm có đáng tin →](judges.md)

<a id="bao-gia"></a>

## Báo giá B2B · Một khách tạo ra gần hết mức cải thiện

Trên cùng tập, A có 100 yêu cầu và bản mới làm đúng thêm 20. B và C mỗi bên 10 yêu cầu và mỗi bên đúng ít đi 2. Bản mới có thực sự cải thiện cho một khách hàng điển hình?

**Bạn sẽ xử lý thế nào?** Tính mức thay đổi theo yêu cầu và theo tài khoản. Chọn đơn vị lấy mẫu lại nếu nhiều thư trong cùng khách dùng chung mẫu.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Theo yêu cầu, tăng 16/120 ≈ 13,3 điểm phần trăm. Bình quân tài khoản là (+20 − 20 − 20)/3 ≈ −6,7 điểm. Nếu muốn suy rộng sang khách mới, lấy mẫu lại theo khách và giữ cặp kết quả cũ/mới. Ba khách là quá ít để có ước lượng vững. Báo từng nhóm và tìm thêm khách độc lập trước khi mở rộng.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống E2 →](judges.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Một tổ chức đạt 9/10 việc, tổ chức còn lại đạt 0/1. Tính theo từng việc và tính trung bình đều theo tổ chức cho kết quả nào?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Khoảng 81,8% và 45%.** Cách thứ nhất là 9/11. Cách thứ hai lấy trung bình của 90% và 0%. Phải chọn đơn vị phù hợp trước khi so hai bản.

</details>

**Bài tự làm** · Tính lại mức thay đổi khi chuyển từ trọng số theo việc sang theo tổ chức.

[Đối chiếu bài E1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-e1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic E1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic E1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done E1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Ôn bài 09](../lessons/09-evaluation.md) · [A8 về đánh giá agent](../agents/08-evals.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

E2 kiểm tra một giả định còn lại. Liệu chính bộ chấm có phát hiện được lỗi mà bạn quan tâm?

**[Bài tiếp theo · E2 · Kiểm chứng bộ chấm →](judges.md)**

[← I2](serving-lab.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **39/40**
