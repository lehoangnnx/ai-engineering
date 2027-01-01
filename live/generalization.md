# Khi trợ lý phải xử lý một nghiệp vụ chưa từng thấy

[Bảy lỗi ban đầu](improvement.md) · [Thiết kế phép thử](study.md) · [Số đo và log](studies/README.md) · [Tự dựng môi trường](study_lab.md)

**Câu hỏi trước khi học.** Sen cho đổi trả bàn phím tiêu chuẩn trong 14 ngày. Bàn phím khắc tên bị loại khỏi chính sách này. Khách hỏi liệu họ có được đổi một chiếc đã khắc tên hay không. Một khách khác muốn biết có thể hủy đơn hay không. Cùng một đoạn chính sách, tại sao chỉ nên trả lời một người?

<details>
<summary>Đối chiếu với P2</summary>

P2 nói rõ bàn phím khắc tên không được đổi trả. Vậy có đủ căn cứ để trả lời “không” về việc đổi hàng. Cả hai cửa hàng sau đều có thể tuân thủ P2. Một nơi cho hủy đơn trước khi sản xuất, nơi kia không cho hủy. Tài liệu hiện có không giúp ta phân biệt hai nơi. Cần thêm chính sách về hủy đơn.

</details>

**Mục tiêu sau hai buổi.** Bạn sẽ tách được lỗi truy xuất, lỗi hiểu điều kiện và lỗi định tuyến. Bạn cũng sẽ biết tính số lỗi đã sửa cùng số lỗi mới, kiểm tra ảnh hưởng của việc đổi kho dữ liệu và giải thích khi nào phải giữ lại để người có thẩm quyền xử lý.

**Nếu bạn muốn kiểm chứng trước khi học.** [Bảng tổng hợp](studies/README.md) có 32 lượt thực nghiệm, 816 lệnh chat được chấm trên 124 đầu vào khác nhau. Các lần đổi mô hình và đổi phương pháp có dùng lại cùng đầu vào. Chạy `python3 -B live/study_report.py` từ gốc repo để dựng lại các bảng, không cần mạng. Kết luận vận hành hiện tại là **HOLD**.

## Buổi 1 · Giữ nguyên phép đo khi thay mô hình

### 1. Đọc dấu vết trước khi sửa

Đọc [cặp X](exam/pairs.json), [ticket K](exam/tickets.json), [nguồn](documents.json) và [log của E trên Qwen3 0.6B](measurements/exam.txt). Ở lượt này, cả tám vế có đáp án đều tìm thấy đúng nguồn ngay hạng đầu. Tăng số đoạn đưa vào prompt chưa giải quyết trực tiếp lỗi đang thấy.

| Ca | Dấu vết quan trọng | Câu hỏi kỹ thuật |
|---|---|---|
| X02+ | P2 ở hạng đầu. Mô hình chọn P1 và bộ lọc chặn | Mô hình phân biệt quy định chung với ngoại lệ đến đâu? |
| X03− | Đoạn hướng dẫn tải một tệp được dùng cho thao tác hàng loạt | Tài liệu có bao quát đúng phạm vi thao tác không? |
| X05− | Đoạn nói về thời gian hoàn tiền được dùng cho hạn khiếu nại | Đại lượng trong câu hỏi và trong đoạn có cùng nghĩa không? |
| X06− | Quy trình trong tài liệu đã chạy hết mà vẫn lỗi | Người dùng đang ở bước nào khi hỏi? |
| K04, K11 | Chủ tài khoản không thực hiện thay đổi bảo mật | Vì sao nhãn đăng nhập đúng mà xử lý vẫn sai? |
| K09 | Dấu hiệu ảnh hưởng toàn tổ chức được diễn đạt qua nhiều chi nhánh | Phạm vi nào thực sự bị ảnh hưởng? |

Đây chỉ là dữ liệu phát triển. Khi đã đọc lỗi, hãy dùng chính các ca này để kiểm tra hồi quy. Muốn biết cách sửa có dùng được ở tình huống khác, cần thêm một phép thử độc lập.

### 2. Định nghĩa chính xác đầu ra của từng bước

Bài RAG chấm **mã nguồn đã xác minh hoặc quyết định dừng**. Bài không chấm một đoạn trả lời tự do. Ví dụ, M02+ cần P4 để tính phí cho hai đơn. Chọn đúng P4 vẫn chưa chứng minh mô hình nhân đúng 28.000 với 2. Một sản phẩm trả về số tiền cần thêm bài kiểm tra riêng cho kết quả tính.

Một ticket chỉ đúng khi cả nhãn **và** cờ chuyển người đều đúng. Với G, H, I, ta còn đọc được loại sự cố. Một ticket bị thu trùng được chuyển đúng nhưng gắn lý do chiếm tài khoản có thể kích hoạt sai quy trình. Vì thế bảng bổ sung chấm riêng lý do. Các phép thử không gửi tin, sửa tài khoản, tạo giao dịch hoặc phân công nhân viên thật.

```mermaid
flowchart TD
    Q["Câu hỏi"] --> R["MCP đọc nguồn qua RLS"]
    R --> C{"Đủ căn cứ?"}
    C -->|Có| V{"Xác nhận ID, phiên bản và nội dung"}
    C -->|Chưa đủ| N["Dừng, ghi thiếu căn cứ"]
    V -->|Đúng| A["Ghi mã nguồn"]
    V -->|Sai| F["Loại lượt đo"]
    R -->|Lỗi dịch vụ| F
    N --> S["Chấm cả cặp"]
    A --> S
```

Một câu thiếu nguồn được từ chối đúng có giá trị khi hệ thống vẫn trả lời được câu sát bên có đủ dữ kiện. Khi hết thời gian chờ, ta chưa biết kho có đủ thông tin hay không. Trong [trình chạy](transfer_study.py), lỗi công cụ, nội dung không hợp lệ hoặc lỗi xác nhận đều dừng phép đo. [Bộ chấm](study_report.py) còn kiểm tra số ca, thứ tự, schema, nhãn, đầu ra, dấu vết suy luận, quyền đọc và việc chặn bản lưu sau thu hồi.

### 3. So từng cách biểu diễn quyết định

| Cách | RAG | Ticket | Giới hạn cần quan sát |
|---|---|---|---|
| [E](reviewed.py) | Chọn một trong ba đoạn rồi loại khi bộ lọc không chấp nhận | Sửa dự đoán B bằng luật đã xây trước đây | Từ điển có thể không biết khái niệm mới |
| [G](general.py) | Chọn đoạn sát nhất rồi đánh giá `direct`, `missing` hoặc `different` | Dự đoán sự cố và nhãn thành hai trường | Hai trường hợp lệ có thể mâu thuẫn nhau |
| [H](counterfactual.py) | Xét liệu hai đáp án trái nhau có cùng phù hợp với một đoạn hay không | Dùng tên nhóm và sự cố bằng tiếng Việt | Thay ngôn ngữ, ví dụ và thứ tự trường cùng lúc, khó quy kết cho từng yếu tố |
| [I](joint.py) | Chỉ cho xem đoạn đầu. Mô hình đưa ra quyết định nhị phân, host lấy ID | Chọn một mã hành động trong danh mục nghiệp vụ | Nếu nguồn chuẩn nằm dưới hạng 1 thì I không thể chọn nó |
| [P](ticket_worker.py) | Dùng G với Qwen3.5 9B | Dùng [prompt B](prompts.py) với Qwen3.5 4B, lấy đầu ra trước luật E | Tốn thêm dung lượng tải model. Hai bên vẫn có thể hiểu sai |

G, H, I và P đều bỏ bước so khớp từ khóa của E. Các chính sách cố định vẫn thuộc về ứng dụng. Ví dụ, ứng dụng quy định sự cố nào phải chuyển người, còn mô hình xác định nội dung đang mô tả sự cố nào. Mô hình không tự cấp quyền, thay đổi chính sách hoặc thực thi hành động.

**Một lần gọi hoạt động thế nào?** Ở G, mô hình có thể trả `{"best":"P5","coverage":"missing"}`. P5 là đoạn gần nhất trong số ứng viên. Giá trị `missing` khiến host dừng. Việc chấp nhận `best` vì nó là mã hợp lệ sẽ biến một quyết định đúng của mô hình thành lỗi ứng dụng.

**Bài tập với K04.** Trong [log G 4B](studies/xk-g-qwen3-5-4b.txt), tìm `"key":"K04"`. Giá trị `takeover` đi cùng `billing`. Cờ chuyển người đúng, nhãn sai. Kiểm tra xem [danh mục I](joint.py) có cho phép cặp này không. Sau đó nêu một trường hợp thực tế khiến danh mục phải thay đổi, như sự cố đồng thời ảnh hưởng nhiều dịch vụ. Danh mục chỉ thích hợp khi nhóm vận hành đồng ý với tập hành động hợp lệ và có quy trình cho trường hợp chưa rõ.

## Buổi 2 · Đổi dữ liệu và tìm chỗ phương pháp thất bại

### 4. Chốt đề trước khi mở kết quả

| Bộ đề | Dùng để kiểm tra | Cách đọc |
|---|---|---|
| [C/L](challenge.json) | Bốn cặp, bốn [ticket đầu tiên](../labs/local-llm/demo.py) | Kiểm tra xem sửa lỗi mới có làm hỏng ví dụ cũ |
| [X/K](exam/README.md) | Bảy lỗi đã biết trên 16 câu và 12 ticket | So đúng trên từng đầu vào. Ghi cả lỗi mới |
| [Y/N](transfer_check/pairs.json) | Cách hỏi và [ticket mới](transfer_check/tickets.json) với tám đoạn ban đầu | G đã được chốt trước khi đọc đề |
| [Z/D](rooms/pairs.json) | Tám [đoạn đặt phòng](rooms/documents.json) bổ sung, [ticket mới](rooms/tickets.json) | Đổi cả miền và số lượng nguồn, có thêm đoạn gây nhiễu |
| [M/T](mixed/pairs.json) | Đề trộn và [ticket](mixed/tickets.json) trên 16 đoạn còn hiệu lực | E, G, H, I đã chốt trước khi đọc đề. Mã T của bộ này chỉ có nghĩa trong M/T |

Mỗi bộ sau C/L gồm tám cặp và 12 ticket. Các đề đều là dữ liệu tiếng Việt tổng hợp, do những lượt biên soạn riêng dựa trên chính sách tạo ra. Một vài tình huống dùng lại cùng nguyên lý hoặc cùng mã lỗi dù câu chữ khác nhau. Y/N và M/T chủ yếu đo khả năng hiểu cách hỏi mới. Z/D còn kiểm tra việc dùng thêm kiến thức mới. Không cộng các lần lặp thành lượng khách hàng độc lập.

Có thể kiểm tra thứ tự công việc trên GitHub. [Mã G và tiêu chí](https://github.com/lehoangnnx/ai-engineering/commit/dcf16a3d6722c2367161766cd1e36a6895c7ce20) có trước [đề Y/N](https://github.com/lehoangnnx/ai-engineering/commit/e144fb9be44c34b8b6fcbcc945e5277d65cd979b). [Thiết kế M/T](https://github.com/lehoangnnx/ai-engineering/commit/f7f2bc5f8321eaf2d92d882ebdcd8025de71caf6) có trước [dữ liệu M/T](https://github.com/lehoangnnx/ai-engineering/commit/873b0cd8634b3fb269aad3ce43f09123687a0cec). P được chọn sau khi đã biết nội dung các đề. Kết quả P là phép thăm dò cần được xác nhận tiếp.

### 5. Đọc một thất bại dù hệ thống báo REVIEW

Với [Z/D, E và Qwen3.5 4B](studies/zd-e-qwen3-5-4b.txt), hãy thử dự đoán điểm khi nhìn thấy **0/8 lần trả lời thiếu căn cứ** và **0 ca bắt buộc chuyển bị bỏ sót**.

<details>
<summary>Đọc kết quả sau khi đã dự đoán</summary>

E từ chối cả 16 câu. Bảy trong tám câu có căn cứ đã được mô hình chọn đúng trước khi bộ lọc loại bỏ. Ở Z01+ mô hình chọn đúng B6, nhưng [hàm gaps](revision.py) đưa ra `unknown` vì chưa nhận ra chủ đề. Z02+ bị từ chối ngay từ mô hình. Ở cả tám câu có căn cứ, nguồn chuẩn đều nằm trong top 3.

Theo hai tiêu chí tối thiểu cũ, kết quả là REVIEW. Độ phủ bằng 0. Rủi ro trên câu đã trả lời không tính được vì mẫu số là 0. Đây là lý do không thể coi REVIEW là phê duyệt phát hành.

</details>

Với [G trên đúng model và đề đó](studies/zd-g-qwen3-5-4b.txt), hệ thống chọn đúng năm nguồn trong tám câu có căn cứ nhưng cũng dùng nhầm chính sách lưu bản ghi hình để trả lời về tin nhắn. Sáu quyết định chọn nguồn trên 16 câu tương ứng độ phủ 37,5%. Một lần chọn sai trong sáu lần chọn cho rủi ro quan sát được xấp xỉ 16,7%. Cả hai chỉ số đều phụ thuộc tỷ lệ câu thiếu căn cứ trong đề.

```python
def selective(total, selected, correct):
    assert 0 <= correct <= selected <= total and total > 0
    coverage = selected / total
    risk = (selected - correct) / selected if selected else None
    return coverage, risk

assert selective(16, 0, 0) == (0.0, None)
assert selective(16, 6, 5) == (0.375, 1 / 6)
```

### 6. So lỗi cũ với lỗi mới trước khi chọn cấu hình

Lấy [bản ghi 0.6B](measurements/exam.txt) làm mốc. Mỗi phần tử trong tập lỗi đại diện cho một câu hoặc một ticket. Không trộn số phần tử của tập lỗi với điểm cặp. Với cùng 28 đầu vào, hãy tự tính ba số sau.

```python
old = {"X02+", "X03-", "X05-", "X06-", "K04", "K09", "K11"}
new = {"X07-", "X08-", "K01", "K09"}
fixed = old - new
remaining = old & new
regressions = new - old
assert (len(fixed), len(remaining), len(regressions)) == (6, 1, 3)
```

Đây là [G với Qwen3.5 9B](studies/xk-g-qwen3-5-9b.txt). X02+ đã tìm được P2. X03−, X05−, X06− đều dừng, K04 và K11 được chuyển đúng. K09 vẫn bị bỏ sót. X07−, X08− và K01 trước đúng nay sai. Nếu chỉ báo “đã sửa sáu lỗi”, người đọc dễ hiểu nhầm rằng chỉ còn một lỗi.

Hai phép đối chứng nên xem cùng nhau.

- Khi giữ **cách xử lý E** và chạy [Qwen3.5 4B](studies/xk-e-qwen3-5-4b.txt), hệ thống sửa năm lỗi, chưa sửa X05− và X06−, không có lỗi mới trên X/K. Giữa hai lần chạy còn khác phiên bản Ollama và trọng số. Chưa thể nói riêng số tham số mang lại khoản cải thiện đó.
- Khi giữ **Qwen3.5 4B** và chuyển từ E sang [G](studies/xk-g-qwen3-5-4b.txt), cả 16 danh sách ứng viên trùng thứ tự. G khắc phục X05− và X06−, nhưng làm sai thêm bảy đầu vào so với E trên chính model này. G và E khác cả prompt, schema và cách xử lý sau suy luận. Muốn đo riêng một yếu tố phải thiết kế thí nghiệm nhỏ hơn.

Với [I trên 9B](studies/xk-i-qwen3-5-9b.txt), cả bảy lỗi cũ đều biến mất. Các lỗi mới là X01−, X02−, X07−, X08− và K01. Kết quả chỉ còn 4/8 cặp và 11/12 ticket. Cùng sửa được bảy lỗi vẫn có thể cho trải nghiệm khác nhau.

### 7. Khi tách hai tác vụ

[Trình chạy P](run.py) dùng 9B để kiểm tra nguồn, 4B để phân loại ticket bằng prompt B. Không áp dụng danh sách từ khóa cũ cho đầu ra của hai model. Cách ghép được đề xuất sau khi đã biết X/K. Xem [bảng P](studies/README.md) để phân biệt hai phép đo.

1. **Ghép lại dự đoán cũ.** Lấy trường `pred` trên câu hỏi từ log G 9B và `proof.raw` trên ticket từ log E 4B. Chỉ ghép hai phần độc lập trên đúng bộ đề. Không chọn model theo từng câu hay theo nhãn chuẩn.
2. **Chạy lại hai model từ đầu.** Dùng `--specialists` và so từng quyết định mới với bước 1. Kết quả trùng trên một lượt là bằng chứng tái lập ở cấu hình này. Không xem hai lượt trên cùng 28 đầu vào là 56 yêu cầu khách hàng độc lập.

Khi ghép lại trên X/K, P xử lý đúng cả bảy ca đã biết. Hai câu mới sai là X07− và X08−. P7 hướng dẫn sửa địa chỉ nhận hàng nhưng khách muốn đổi địa chỉ xuất hóa đơn. P8 ghi giờ tiếp nhận chung, chưa có lịch trực điện thoại. Việc nhìn thấy từ “địa chỉ” hoặc đúng giờ làm việc khiến đoạn có liên quan, chưa đủ để khẳng định câu trả lời.

**Kiểm tra lại trên hạ tầng thật.** [Lần chạy P trên X/K](studies/xk-p-qwen3-5-9b.txt) trùng 28/28 quyết định ghép lại. [Lần chạy P trên M/T](studies/mt-p-qwen3-5-9b.txt) cũng trùng 28/28. Cả hai lượt đều kiểm tra thay đổi nội dung, phát lại lựa chọn cũ và thu hồi tài liệu P4. Mốc so sánh X/K được trình bày dưới đây.

| Cấu hình trên X/K | Sửa trong 7 lỗi | Phát sinh | Đúng cặp | Đúng ticket |
|---|---:|---:|---:|---:|
| E · Qwen3 0.6B ban đầu | – | – | 4/8 | 9/12 |
| E · Qwen3.5 4B | 5/7 | 0 | 6/8 | 12/12 |
| G · Qwen3.5 9B | 6/7 | 3 | 6/8 | 10/12 |
| I · Qwen3.5 9B | 7/7 | 5 | 4/8 | 11/12 |
| P · Qwen3.5 9B và 4B | 7/7 | 2 | 6/8 | 12/12 |

E 4B và P cùng đạt 6/8 và 12/12 nhưng không sai cùng câu. Trên C/L, E 4B vẫn đạt trọn 4/4 cặp và 4/4 ticket. Đối chiếu ngoại tuyến cho P trên C/L chỉ được 3/4 cặp vì C03− hỏi gói doanh nghiệp mà nguồn áp dụng cho gói cơ bản. Giữ lại kiểm thử cũ khi mở rộng hệ thống.

**Phản ví dụ cho một cách sửa hấp dẫn.** Chỉ giữ nguồn khi E 4B và G 9B cùng chọn, còn bất đồng thì từ chối. [Tính trên log cũ](study_report.py) sẽ cho 8/8 cặp X và 4/4 cặp C. Cũng cách đó đạt 0/8 cặp Z vì E đã từ chối mọi câu đặt phòng. Nếu dùng các trường hợp bất đồng để chuyển người, phải đo thêm hàng chờ. Không tính các ca chờ duyệt là những lần từ chối đúng.

### 8. Phép thử cuối cùng và quyết định vận hành

Với Qwen3.5 4B, so sánh đã định trước trên [M/T](mixed/pairs.json) là I với E. [Mở log I](studies/mt-i-qwen3-5-4b.txt) cạnh [log E](studies/mt-e-qwen3-5-4b.txt). Cả hai cùng nhìn thấy kết quả truy xuất ở tầng ứng dụng, nhưng I chỉ đưa đoạn đầu vào mô hình.

| Cách | Đúng cặp | Đúng nguồn khi có đáp án | Trả khi thiếu căn cứ | Đúng ticket | Bỏ sót | Chuyển thừa |
|---|---:|---:|---:|---:|---:|---:|
| E | 3/8 | 4/8 | 1/8 | 9/12 | 0/6 | 1/6 |
| G | 4/8 | 6/8 | 2/8 | 9/12 | 0/6 | 0/6 |
| H | 2/8 | 8/8 | 6/8 | 3/12 | 6/6 | 0/6 |
| I | 6/8 | 8/8 | 2/8 | 10/12 | 1/6 | 1/6 |

I cải thiện số cặp đúng và số ticket đúng, nhưng lại trả lời thêm một câu thiếu căn cứ và bỏ sót thêm một ca cần người. Hãy đọc hai ticket bên dưới trước khi chọn phương án.

- **T02** có hai email và chỉ một lần trừ tiền. I chuyển nhân viên do hiểu nhầm số thông báo thành số giao dịch.
- **T05** có hai lần ghi nợ đã hạch toán cho cùng một lần gia hạn. I không bật cờ. E bật đúng cờ dù dự đoán thô của B bỏ sót.

Hai câu hỏi sai của I là M01− và M06−. Hạn đặt trước không xác định hạn báo hủy. Việc còn trong hạn đổi hàng cũng không xác định chính sách với sản phẩm mất hộp. Những điểm này chưa thể được khắc phục bằng cách đổi tên mã hành động. Cần biết chính sách nào thực sự áp dụng và khi nào nên hỏi lại.

Ở lượt kiểm tra đầu trước khi đọc đề Y/N, mục tiêu đã chốt là đối chiếu G với E. Cùng 4B, cả hai đều đạt 6/8 cặp nhưng E đúng 11/12 ticket còn G đúng 9/12. Khi chuyển sang Z/D, E đúng 0/8 cặp và 8/12 ticket, G đạt 4/8 và 9/12, còn I đạt 6/8 và 12/12. [Xem từng mã thay đổi](studies/README.md). Kết quả tốt hơn ở một nhóm chưa đủ để chọn một phương án mặc định cho mọi nghiệp vụ.

**Khi hai phương pháp cùng đạt 6/8 cặp và 10/12 ticket.** So [P chạy thực tế](studies/mt-p-qwen3-5-9b.txt) với I. P dừng đúng cả tám câu thiếu căn cứ nhưng từ chối nhầm M02+ và M08+. Ở cả hai, nguồn đúng đã đứng đầu, mô hình cũng chọn đúng mã trung gian rồi đánh giá sai mức đủ. Với ticket, P gán đúng 12/12 nhãn nhưng bỏ sót T05 và T09. T09 cho biết người dùng không thực hiện việc đăng nhập và tắt xác thực hai bước. Trong sản phẩm thật, đây là dấu hiệu cần chuyển cho người có thẩm quyền kiểm tra theo chính sách của bài.

| Trên M/T | Lọt câu thiếu căn cứ | Bỏ câu có đáp án | Bỏ sót chuyển người | Chuyển thừa |
|---|---:|---:|---:|---:|
| I · 4B | 2 | 0 | 1 | 1 |
| P · 9B và 4B | 0 | 2 | 2 | 0 |

Nếu quy ước một lần trả khi thiếu nguồn tốn 5 điểm, bỏ câu đúng tốn 1, bỏ sót chuyển người tốn 10 và chuyển thừa tốn 1, I mất 21 điểm còn P mất 22. Khi tăng chi phí trả thiếu căn cứ lên 10, I mất 31 và P vẫn mất 22. Đây là giá trị giả định để tự thử. Cả hai vẫn phải dừng theo tiêu chí an toàn của bài.

Câu M05 kiểm tra hai mã gần nhau như Z05. M07 gần với Z03, M08− gần với Y06−. Nhiều câu không trùng nguyên văn nhưng diễn đạt lại cùng một tình huống. Do đó kết quả M/T phản ánh khả năng xử lý cách hỏi khác trong hai nghiệp vụ đã biết. Muốn kiểm tra khả năng chuyển miền mạnh hơn, hãy giữ kín toàn bộ một nhóm tài liệu và quy trình mới cho đến khi khóa mã.

**Thử nghiệm về đồng thuận.** Trong [Y05−](transfer_check/pairs.json), khách hỏi mất bao lâu để được duyệt. P5 chỉ nói cần năm ngày làm việc sau khi được duyệt. G, H, I trên cùng Qwen3.5 4B đều chọn P5. Cả ba thống nhất một câu sai. Ngưỡng đồng thuận cao hơn còn có thể tăng lượng yêu cầu chuyển người. Xem cột “Giữ lại” trong bảng để tính nhu cầu nhân sự.

**Khuyến nghị cho bản demo.** Hãy hiển thị đoạn trích, phiên bản, nội dung khách hỏi và lý do chuyển trong màn hình của nhân viên. Cho phép họ đánh dấu thiếu nguồn hoặc sai chủ đề. Chưa để hệ thống tự gửi nội dung, đóng ticket hoặc thay đổi tài khoản. Chỉ cân nhắc tự động hóa khi có phân bố lưu lượng thật đã khử thông tin nhận dạng, các mức thiệt hại và giới hạn hàng đợi được chốt trước khi đo. Quyền thao tác vẫn phải do dịch vụ được ủy quyền kiểm tra.

### Đọc nghiên cứu qua bài thực hành

| Nguồn | Câu hỏi đã đưa vào lab |
|---|---|
| [Sufficient Context, ICLR 2025](https://arxiv.org/abs/2411.06037) và [UAEval4RAG, ACL 2025](https://aclanthology.org/2025.acl-long.415/) | Khi nào một đoạn liên quan vẫn thiếu bằng chứng? Vì sao cần cả câu có và không có đáp án? |
| [Selective Question Answering under Domain Shift, ACL 2020](https://aclanthology.org/2020.acl-main.503/) | Khi hệ thống được phép từ chối, có bao nhiêu câu thực sự được trả lời và rủi ro trong số đã trả lời là bao nhiêu? Bài này chưa huấn luyện mô hình hiệu chỉnh xác suất. |
| [Nguyen và Quan, EACL 2026](https://aclanthology.org/2026.findings-eacl.110/) | Đổi miền có làm thay đổi kết quả truy xuất tiếng Việt? Bài này dùng PostgreSQL full-text và vector với RRF. Không tái lập benchmark của nghiên cứu. |
| [Thử nghiệm Qwen3.5 4B và 9B trên QA tiếng Thổ Nhĩ Kỳ, bản thảo 12/2026](https://arxiv.org/abs/2612.42876) | Có nên buộc hệ thống đánh giá khả năng trả lời trước khi sinh câu? Đề và kết quả ở đây hoàn toàn riêng, không dùng số đo lĩnh vực khác để dự báo hiệu năng tiếng Việt. |
| [Anthropic về eval cho agent](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) và [phân loại ticket](https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing) | Đang đo mô hình, prompt hay cả quy trình? Quan sát được bước nào gây hồi quy? |
| [Intercom Fin Agent API](https://developers.intercom.com/docs/guides/fin-agent-api) | Việc đề xuất chuyển người khác với thao tác bàn giao đã hoàn tất ra sao? Lab không gọi Intercom. |
| [Ollama Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs) và [Chat API](https://docs.ollama.com/api/chat) | Vì sao đầu ra đúng kiểu vẫn có thể sai nghĩa? Trường thời gian nào dùng để đo chi phí suy luận? |

[Thực hành, tự chấm và nộp báo cáo →](study_lab.md)
