[← Học về AI agent](../../agents/README.md) · [Bài 08 · Retrieval](../../lessons/08-retrieval.md) · [Bài 09 · Evaluation](../../lessons/09-evaluation.md)

# Agentic RAG · Khi nào cần tra cứu lần nữa?

> “Hôm nay tôi trả món này còn kịp không?”

Khách đang xem đơn DH103. Câu hỏi không có tên sản phẩm. Tìm cụm “đổi trả” sẽ thấy nhiều quy định có vẻ phù hợp. Mở đơn trước, ta biết mặt hàng là bàn phím, mã quy định là KB và ngày mua là 03/07/2026. **Thông tin vừa đọc thay đổi truy vấn kế tiếp.**

Bài thực hành mô phỏng vòng lặp quan sát, chọn truy vấn, kiểm tra bằng chứng và dừng. Python thực hiện truy xuất, tính số ngày và tạo câu trả lời theo mẫu. Bộ điều phối dùng quy tắc viết sẵn. Toàn bộ dữ liệu là giả lập, chạy ngoại tuyến bằng Python 3.9+ và thư viện chuẩn, không có LLM hay thao tác đổi trả thật.

## 1. Chạy trong ba phút

Từ thư mục gốc của repo, chạy từng lệnh sau. `--show` in chi tiết một câu sau khi đã chấm cả bộ. `--budget` đặt trần từ 1 đến 5 lần đọc cho mỗi câu, mặc định là 2.

```bash
python3 labs/agentic-rag/demo.py --show R03
python3 labs/agentic-rag/demo.py --show R03 --budget 1
python3 labs/agentic-rag/demo.py --show R06
python3 labs/agentic-rag/demo.py --show R11
python3 labs/agentic-rag/demo.py --show R11 --budget 3
python3 -m unittest discover -s labs/agentic-rag -v
```

**Mục tiêu** là giải thích được vì sao lượt đọc thứ hai có ích với R03, vì sao R06 phải dừng ngay cả khi còn ngân sách và khi nào một truy vấn cơ sở dữ liệu sẽ đơn giản hơn vòng lặp.

## 2. Theo dõi một quyết định

Theo dõi chiến lược `adaptive` ở R03. Hệ thống đã có số đơn do người dùng chọn, phạm vi tổ chức `sen` và ngày hỏi 17/07/2026. Các trường này đến từ phiên làm việc giả lập. Câu hỏi chỉ là dữ liệu tìm kiếm.

| Bước | Quan sát | Hành động |
| --- | --- | --- |
| 1 | Chỉ biết số đơn, tổ chức và ngày hỏi | Đọc đơn trong phạm vi đã xác thực |
| 2 | Đơn `S103` ghi mua ngày 03/07/2026, mã `KB` | Tìm hồ sơ theo đúng mã `KB` |
| 3 | Bản `KB-1` có hiệu lực ngày mua và cho phép 14 ngày | Tính 17/07 trừ 03/07 bằng 14 ngày. Kết luận còn hạn, dẫn `S103` và `KB-1` |

Đổi sang `--show R12`. Số đơn, câu hỏi và ngày hỏi giống hệt nhưng tổ chức là `may`. Lượt hai phải tìm mã `CM` thay vì `KB`. Kiểm tra trace để chắc chắn đơn `S103` không xuất hiện trong kết quả của `may`.

```mermaid
flowchart TD
    A["Đọc đơn theo quyền"] --> B{"Đủ thông tin để xét?"}
    B -->|Thiếu hoặc sai ngày| C["Chưa kết luận"]
    B -->|Đơn cấm đổi trả| D["Trả lý do và nguồn đơn"]
    B -->|Có mã| E{"Còn lượt và mã chưa gặp?"}
    E -->|Không| C
    E -->|Có| F["Tra hồ sơ theo mã"]
    F -->|Chuyển tới mã khác| E
    F -->|Không thấy| C
    F -->|Có quy định| G{"Đúng một phiên bản ngày mua?"}
    G -->|Không| C
    G -->|Có| H["Tính hạn và dẫn nguồn"]
```

## 3. Năm chiến lược dùng cùng kho

Mỗi lượt đọc trả tối đa hai hồ sơ. Cả năm cách đều dùng cùng bộ lọc phạm vi, cùng hàm `assess` để xét bằng chứng và cùng cách chấm. Tra theo văn bản dùng độ tương đồng Jaccard, tức số từ chung chia số từ trong hợp của hai tập. Từ được chuẩn hóa Unicode và hoa thường. Nếu hòa điểm, sắp xếp theo ID để có thể lặp lại thí nghiệm.

| Cách | Kế hoạch | Dữ liệu dùng để chọn truy vấn sau |
| --- | --- | --- |
| `one` | Một truy vấn duy nhất trên tiêu đề đơn và chính sách bằng số đơn kèm câu hỏi | Không có lượt sau |
| `fixed` | Tra chính xác số đơn, sau đó tìm chính sách bằng “đổi trả” kèm câu hỏi gốc. Nếu được cấp thêm lượt, lấy trang kế tiếp | Kế hoạch đã lập trước khi đọc đơn |
| `fixed_stop` | Dùng đúng các truy vấn của `fixed` và dừng sớm | Quan sát chỉ thay đổi việc dừng hay tiếp tục |
| `by_name` | Tra số đơn, tìm “đổi trả” kèm tên mặt hàng trên đơn, đọc tiếp từng trang khi còn thiếu | Tên mặt hàng vừa đọc |
| `adaptive` | Tra chính xác số đơn, xem còn thiếu mã nào rồi tìm theo mã đó. Theo liên kết chuyển mã nếu đủ lượt | Mã từ đơn hoặc hồ sơ vừa đọc |

Ba cách `fixed_stop`, `by_name` và `adaptive` cùng dừng khi không còn mã cần tìm hoặc khi lần tra vừa rồi không có kết quả. Điều này bao gồm các trường hợp đã có kết luận, đơn thiếu ngày mua, quy định xung đột hoặc gặp vòng tham chiếu. `fixed` luôn chạy đủ kế hoạch. Giới hạn lượt áp dụng cho từng câu, nên tổng số lượt thực dùng có thể khác nhau.

Tên `adaptive` trong CLI chỉ cách dò theo mã. `by_name` cũng thay đổi truy vấn theo quan sát. Cả hai đều phải chứng minh đúng liên kết giữa mã trên đơn và bản quy định có hiệu lực. Tên sản phẩm chỉ giúp tìm ứng viên.

Một đối chứng dễ bỏ qua là truy vấn có phép nối. Khi đơn và quy định cùng nằm trong cơ sở dữ liệu có khóa tin cậy, hãy thử nối trực tiếp theo mã và hiệu lực. Nếu công việc chỉ cần phép nối này, dùng SQL và kiểm tra ràng buộc ngay tại dịch vụ sẽ dễ kiểm soát. Vòng lặp trong lab giúp quan sát tình huống phải lần theo kết quả từ các nguồn đọc riêng biệt.

## 4. Quy tắc nghiệp vụ và dữ liệu

- [corpus.json](corpus.json) có 12 đơn, 5 hồ sơ quy định dùng chung và 1 hồ sơ chuyển mã. Một hồ sơ quy định chứa tất cả các phiên bản để phát hiện cả khoảng trống lẫn chồng lấn. Hai đầu mốc hiệu lực đều được tính, `end: null` nghĩa là chưa có ngày kết thúc.
- [queries.jsonl](queries.jsonl) có 14 câu. Mỗi hàng gồm ID câu, tổ chức, số đơn, ngày hỏi và văn bản. Các ngày là ngày lịch. Xét phiên bản theo **ngày mua**, tính ngày mua là ngày 0, chấp nhận ngày cuối cùng.
- [gold.json](gold.json) chứa quyết định và ID bằng chứng mong đợi. CLI chỉ đọc tệp này sau khi chạy cả năm cách. [demo.py](demo.py) dùng `retrieve` để đọc, `assess` để suy luận từ tài liệu đã thấy, `run` để chọn bước và `score` để chấm.
- [test_agentic_rag.py](test_agentic_rag.py) kiểm tra biên thời gian, giới hạn quyền, ghi nhận nguồn, hết ngân sách, chuyển mã vòng, thay đổi dữ liệu và kết quả đối chứng.

Bốn quyết định là `eligible` (còn hạn), `late` (quá hạn), `excluded` (đơn ghi rõ không nhận đổi trả) và `abstain` (chưa thể kết luận). Một kết quả thiếu chứng cứ phải dừng ở `abstain`. Trong bộ này, các câu từ chối không công bố nguồn. Trace dùng để kiểm tra nội bộ.

## 5. Kết quả có thể chạy lại

Tám câu có đủ căn cứ để kết luận, sáu câu cần từ chối. Các con số dưới đây là kết quả đo trên đúng bộ ví dụ công khai này.

| Trần | Cách | Quyết định đúng | Đúng nguồn / đã trả lời | Từ chối đúng / cần từ chối | Từ chối nhầm | Lượt đọc | Hồ sơ nhận |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | one | 10/14 | 4/4 | 6/6 | 4 | 14 | 28 |
| 1 | fixed | 7/14 | 1/1 | 6/6 | 7 | 14 | 13 |
| 1 | fixed_stop | 7/14 | 1/1 | 6/6 | 7 | 14 | 13 |
| 1 | by_name | 7/14 | 1/1 | 6/6 | 7 | 14 | 13 |
| 1 | adaptive | 7/14 | 1/1 | 6/6 | 7 | 14 | 13 |
| 2 | one | 10/14 | 4/4 | 6/6 | 4 | 14 | 28 |
| 2 | fixed | 12/14 | 6/6 | 6/6 | 2 | 28 | 41 |
| 2 | fixed_stop | 12/14 | 6/6 | 6/6 | 2 | 24 | 33 |
| 2 | by_name | 14/14 | 8/8 | 6/6 | 0 | 24 | 33 |
| 2 | adaptive | 13/14 | 7/7 | 6/6 | 1 | 24 | 22 |
| 3 | one | 10/14 | 4/4 | 6/6 | 4 | 14 | 28 |
| 3 | fixed | 14/14 | 8/8 | 6/6 | 0 | 42 | 69 |
| 3 | fixed_stop | 14/14 | 8/8 | 6/6 | 0 | 27 | 39 |
| 3 | by_name | 14/14 | 8/8 | 6/6 | 0 | 25 | 35 |
| 3 | adaptive | 14/14 | 8/8 | 6/6 | 0 | 25 | 23 |

### Tách tác dụng của từng thay đổi

1. **Cho dừng sớm.** So `fixed` với `fixed_stop` ở trần 2. Dùng cùng truy vấn vẫn đạt 12/14, giảm từ 28 xuống 24 lượt đọc. Cả hai sai R03 và R11. Số lượt tiết kiệm được đến từ điều kiện dừng.
2. **Thay câu hỏi bằng tên trên đơn.** So `fixed_stop` với `by_name`. Cả hai cùng dùng 24 lượt và nhận 33 hồ sơ. Tên mặt hàng giúp tìm đúng thêm hai ca ở trần 2. Riêng R03, khách chỉ nói “món này”, còn đơn ghi rõ “Bàn phím”.
3. **Dò đúng mã hay tìm theo tên?** Với trần 2, `adaptive` nhận ít hơn 11 hồ sơ so với `by_name` nhưng thiếu một câu đúng. Ở R11, tìm “đổi trả Bàn phím cơ” trả cả `KB` lẫn `OLD` trong một trang. Dò chính xác `OLD` chỉ cho biết cần đọc tiếp `KB`. Lượt thứ ba mới đủ cho cách này.

Với trần 1, `one` có lợi vì có thể tìm cả đơn và quy định trong một lượt. Với trần 3, `by_name` và `adaptive` cùng đạt 14/14 sau 25 lượt, nhưng nhận 35 và 23 hồ sơ. Số hồ sơ tiếp nhận có thể ảnh hưởng lượng dữ liệu phải xử lý. Muốn kết luận về tốc độ hoặc chi phí, cần đo thêm kích thước dữ liệu, thời gian và giá của từng loại truy vấn.

“Đúng nguồn” kiểm tra tập ID trích dẫn có khớp chính xác đáp án tham chiếu trong các câu đã kết luận. Chỉ số này chưa kiểm tra từng phát biểu trong câu trả lời tự do. “Từ chối đúng” chỉ kiểm tra quyết định cuối, kể cả khi hệ thống không tìm thấy đơn do truy xuất yếu. Dùng trace để kiểm tra lý do. “Hồ sơ nhận” cộng số kết quả trả về qua từng lượt, kể cả kết quả lặp nếu có. Lượt tìm rỗng vẫn tính một lần gọi.

## 6. Bốn tình huống đáng tự thử

1. **R01 và R02.** Hai đơn tai nghe mua cách nhau một ngày, cùng được hỏi sau tám ngày. Tại sao hai kết luận trái ngược?
2. **R06 và R10.** Một đơn tìm thấy hai bản còn hiệu lực, đơn kia không có bản nào. Tăng ngân sách lên 5 có giải quyết được không?
3. **R11.** Mở trace `adaptive` với hai lượt rồi ba lượt. Nếu mã cũ trỏ lại chính mình thì cơ chế nào ngăn lặp?
4. **Đảo kết quả so sánh.** Trong bộ nhớ, đổi tên mặt hàng trên đơn `S103` thành “Mẫu thử KX” và giữ nguyên mã `KB`. Dự đoán cách nào còn trả lời đúng R03 với trần 2. Chạy test `test_name_mismatch_can_reverse_the_comparison` để kiểm tra.

<details>
<summary>Gợi ý tự kiểm tra</summary>

1. Bản AU-1 áp dụng đến hết 30/06 cho phép 15 ngày. AU-2 bắt đầu 01/07 chỉ cho 7 ngày. Dùng ngày hỏi để chọn phiên bản khiến R01 bị kết luận sai.
2. Hồ sơ đã chứa toàn bộ phiên bản. Đọc thêm không xử lý được xung đột hoặc lỗ hổng thời gian. Chuyển cho người có thẩm quyền xác minh chính sách.
3. Đơn S110 dẫn tới OLD, rồi OLD dẫn tới KB. Ba lượt mới có đủ nguồn. `assess` phát hiện mã đã đi qua, còn `run` giới hạn tổng số lượt ngay cả khi không có vòng.
4. Tên mới không khớp các từ chỉ sản phẩm trong tiêu đề quy định. Hai kết quả đầu sau phân xử hòa điểm là AU và CM. `by_name` thiếu KB nên từ chối. `adaptive` vẫn tìm đúng mã KB. Bài test chỉ đổi bản sao dữ liệu trong bộ nhớ, không thay đổi bộ 14 câu gốc.

</details>

## 7. Trước khi đưa lên portfolio

Tạo thêm tình huống độc lập, gồm ít nhất một trường hợp `one` thắng khi chỉ có một lượt, một trường hợp không xác định đúng mã và một trường hợp có nguồn đúng nhưng trích dẫn sai. Ghi lại giả thuyết, thuật toán, câu sai và cách kiểm chứng sau khi sửa.

Kho nhỏ, tên sản phẩm có cấu trúc và mã tra cứu đã được cung cấp sẵn. Số liệu này chỉ mô tả hành vi của năm kế hoạch đọc trên dữ liệu giả. Nếu thay bộ điều phối bằng LLM, giữ bộ lọc quyền, giới hạn lượt và kiểm tra bằng chứng ở mã ứng dụng. Đo thêm độ trễ, chi phí, số lần gọi mô hình, tỷ lệ suy luận đúng và biến thiên qua nhiều lượt chạy.

**Thực hành mở rộng** · [Thử trên mô hình thật](../../live/harness.md). Ở phiên bản này agent được chọn giữa dùng kết quả hiện tại, tìm thêm một lần hoặc dừng. Hãy tính chi phí của ba lựa chọn.
