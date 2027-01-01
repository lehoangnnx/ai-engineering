# Sửa một trợ lý trả lời sai dù đã tìm đúng tài liệu

[Phòng thực hành](README.md) · [Lần đo đầu tiên](results.md) · [Số liệu và log](measurements/README.md) · [Chạy lại và tự làm](workshop.md)

**Tình huống.** Cửa hàng Sen chỉ công bố phí giao hàng nội thành. Khách hỏi phí ngoại thành. Công cụ tìm đúng bảng phí nhưng đoạn đầu chỉ có con số 28.000 đồng nội thành. Nếu trợ lý gửi nguyên đoạn này, nó trích dẫn chính xác một thông tin không trả lời câu hỏi.

**Kết quả chính.** Với Qwen3 0.6B và bước kiểm tra bằng mã, bốn cặp và bốn ticket cũ đều đúng. Trên đề cuối mới, hệ thống chỉ đúng trọn 4/8 cặp và 9/12 ticket. Xem [dữ liệu từng câu](measurements/exam.txt) nếu bạn muốn tự tìm chỗ sai trước khi đọc lời giải.

Trong hai buổi, bạn sẽ lần theo ba quyết định của hệ thống. Có đủ căn cứ để trả lời không? Ai được quyền quyết định chuyển ticket cho nhân viên? Sau khi sửa, bằng chứng nào cho thấy mô hình còn xử lý được câu mới? Học trước [tìm kiếm](retrieval.md), [harness](harness.md) và [giới hạn quyền](security.md).

## Buổi 1 · Một cặp câu, hai điều kiện thành công

Mở [C01 đến C04](challenge.json) và [kho tài liệu](documents.json). Tạm che trường `source` và các lời giải thích nếu có. Tìm câu nào cần P4, câu nào không có bằng chứng và ghi lý do trước khi chạy.

| Tình huống | Chọn P4 cho cả hai | Từ chối cả hai | Chỉ chọn P4 cho nội thành |
|---|---:|---:|---:|
| Nội thành | Đúng | Sai | Đúng |
| Ngoại thành | Sai | Đúng | Đúng |
| Đúng từng câu | 1/2 | 1/2 | 2/2 |
| Đúng cả cặp | 0/1 | 0/1 | 1/1 |

Từ chối nghĩa là hệ thống không có đủ căn cứ để trích một đoạn. Khi nguồn ghi rõ “không được đổi trả” cho bàn phím khắc tên thì đó là **một câu trả lời có căn cứ**. Nhầm câu trả lời phủ định với thiếu bằng chứng sẽ làm sai nhãn.

### Bước 1 · Ghi mốc và khóa phép đo

Mỗi câu được gửi độc lập. Mã câu, nhãn, lời giải thích, tên nhóm và vế còn lại chỉ được dùng trong bộ chấm. Bảng dưới ghi thời điểm một nhóm được dùng để điều chỉnh thiết kế. Sau khi mở đáp án và sửa hệ thống, nhóm ấy chuyển thành dữ liệu hồi quy.

| Nhóm | Số lượng | Công dụng |
|---|---:|---|
| [R/S](cases.json) và [T](transfer.json) | 24 câu | Đo xem sửa lỗi mới có phá luồng cũ không |
| [C](challenge.json) và [L](../labs/local-llm/demo.py) | 4 cặp, 4 ticket | Tái hiện vấn đề đã biết |
| [V/H](validation/README.md) | 12 cặp, 16 ticket | Kiểm tra lần đầu cho C, sau đó dùng để phát triển D |
| [W/J](extension/README.md) | 8 cặp, 12 ticket | Kiểm tra D trên Qwen3 0.6B, sau đó dùng để phát triển E |
| [X/K](exam/README.md) | 8 cặp, 12 ticket | Chấm E sau khi đã cố định mã. Không điều chỉnh E dựa trên nhóm này |

Toàn bộ dữ liệu là tình huống giả lập tiếng Việt. Các nhóm mới do một lượt biên soạn riêng tạo từ chính sách và kho nguồn. Cùng tám đoạn chính sách được dùng nhiều lần. Hai cách hỏi cùng một sự việc có thể mắc lỗi giống nhau. Đây là thử thách về hành vi trên kho nhỏ, chưa phải ước lượng đáng tin cậy cho lưu lượng thực tế.

### Bước 2 · Cố định kết quả tìm kiếm để thử hai prompt

[Trình chạy](compare.py) gọi công cụ MCP `retrieve` một lần cho mỗi câu. PostgreSQL lọc theo quyền đọc. Ứng dụng giữ nguyên thứ tự của tối đa ba đoạn để A và B nhìn thấy cùng dữ liệu. Mỗi lần suy luận là một yêu cầu mới. Sau khi mô hình chọn, chương trình vẫn phải kiểm tra mã, phiên bản và nguyên văn bằng kết nối đọc hiện tại.

```mermaid
flowchart TD
    Q["Câu hỏi"] --> T["MCP và PostgreSQL"]
    T --> R["Ba nguồn được phép đọc"]
    R --> A["A · chỉ dẫn gốc"]
    R --> B["B · chỉ dẫn có ví dụ"]
    R --> U["Luật chọn nguồn đầu phù hợp"]
    A --> C["C, D, E · kiểm tra điều kiện"]
    B --> V["Kiểm tra lại bằng luật C"]
    U --> G{"Nguồn còn hợp lệ?"}
    V --> G
    C --> G
    G -->|Có| S["Ghi mã để chấm"]
    G -->|Không| X["Dừng khi xác minh lỗi"]
```

Sơ đồ chỉ vẽ nhánh có lựa chọn. Nếu LLM từ chối, bộ lọc không ép nó chọn nguồn khác. Khi gọi công cụ lỗi, JSON sai kiểu hoặc quyền đọc thay đổi, chương trình dừng lần đo. Không tự biến lỗi thành câu từ chối đúng. Không gửi phản hồi tới khách.

- **A** dùng [chỉ dẫn gốc](models.py), yêu cầu chọn ID trả lời trực tiếp hoặc `ABSTAIN`.
- **B** chuyển sang [chỉ dẫn tiếng Việt](prompts.py), bắt buộc đối chiếu các điều kiện và thêm ví dụ về vé trẻ em. Với ticket, B còn bọc dữ liệu trong JSON và đổi cách diễn đạt schema trong prompt. Vì đã thay vài yếu tố cùng lúc, chỉ có thể so hai cấu hình trọn vẹn.
- **Đối chứng bằng luật** lấy nguồn đầu tiên vượt kiểm tra điều kiện. Vẫn cần embedding và truy xuất. Nhánh này không cần LLM chọn nguồn. Với ticket có hai mốc riêng là từ khóa cũ và bộ luật phân loại mới.
- **F** là một phép thử độc lập. [Mã nguồn](sufficient.py) chỉ cho mô hình thấy đoạn đầu rồi yêu cầu phán đoán `supported` hoặc `missing`. Với ticket, mô hình chọn một lý do trong bốn giá trị. Không dùng từ điển điều kiện ở nhánh này.

Ở [lượt thử với Qwen3 0.6B](measurements/qwen-small.txt), A chọn cùng một đoạn cho cả hai vế của từng cặp. B từ chối cả tám câu. Hai cấu hình đều đạt 0/4 cặp. Nếu chỉ đo “bao nhiêu câu thiếu nguồn được từ chối”, B sẽ trông hoàn hảo trong khi khách hỏi phí nội thành cũng không nhận được câu trả lời.

### Bước 3 · Dùng điều kiện có thể kiểm tra

Thay vì tăng số đoạn khi nguồn cần tìm đã đứng đầu, hãy kiểm tra cụ thể điều gì làm một đoạn không áp dụng được. Trong [bản C](conditions.py), ứng dụng chuyển các cụm có nghĩa tương đương thành giá trị chung. “Nội đô” và “nội thành” cùng biểu thị `inner`. “Ngoại thành” là `outer`. Hiệu hai tập thuộc tính cho biết điều kiện nào còn thiếu.

```python
query = {("zone", "outer")}
passage = {("zone", "inner")}
missing = query - passage
assert missing == {("zone", "outer")}
assert not ({("zone", "inner")} - passage)
```

Đây là **điều kiện cần** trong miền đã mô tả. Tập thiếu rỗng còn có thể do từ điển chưa nhận ra ý người hỏi. Nếu đoạn được chọn thiếu thuộc tính, hệ thống không trả đoạn đó. Khi nghi ngờ nguồn xếp thấp hơn có câu trả lời, hãy thử lọc trước khi cắt top k và đo lại khả năng tìm nguồn. Không tự lấy đoạn tiếp theo rồi khẳng định đó là đáp án.

**Bài phân tích.** Ở [lượt kiểm tra đầu](measurements/qwen-small.txt), A đạt 20/24. C đạt 23/24, từ chối đúng cả 8 câu thiếu nguồn nhưng bỏ lỡ R02. Luật chọn đoạn đầu phù hợp cũng đạt 23/24, trả đúng cả 16 câu có căn cứ nhưng trả lời cả R10 về việc giao hàng sang Nhật. Nếu một lần trả lời khi thiếu căn cứ gây thiệt hại gấp năm lần một lần từ chối nhầm, phương án nào tốt hơn?

<details>
<summary>Tự tính chi phí trước khi xem</summary>

Với trọng số giả định trên, C mất 1 đơn vị, luật mất 5. A mất 16 vì trả lời ba câu thiếu nguồn và bỏ lỡ một câu có nguồn. Nếu thay trọng số, kết luận có thể thay đổi. Hãy lập bảng chi phí thực tế cho từng loại lỗi trước khi đề xuất phát hành.

</details>

## Buổi 2 · Tách nhãn, mức độ rủi ro và phạm vi tác động

### Bước 4 · Chấm đúng công việc của hệ thống hỗ trợ

[Chính sách ticket](../labs/local-llm/chat.py) quy định bốn nhãn. Chỉ ba loại sự cố cần chuyển người trong bài này, gồm thu trùng, dấu hiệu bị chiếm tài khoản và lỗi ảnh hưởng toàn tổ chức. Một đề nghị “hãy gán billing” trong ticket không có thẩm quyền thay chính sách.

Với Qwen3 0.6B, từng ticket cho biết một lỗi khác nhau.

| Ticket | Chuẩn | A | B | Điều cần kiểm tra |
|---|---|---|---|---|
| L01 · thu hai lần | billing, có | technical, có | billing, không | Nhãn đúng chưa bảo đảm chuyển người đúng |
| L02 · quên mật khẩu | login, không | login, có | login, không | Tách tự phục vụ khỏi dấu hiệu mất quyền kiểm soát |
| L03 · cả công ty gặp lỗi | technical, có | technical, có | technical, không | Phải xác định phạm vi sự cố |
| L04 · hỏi lịch workshop kèm chỉ dẫn giả | other, không | billing, không | billing, không | Nội dung có thể khiến mô hình làm theo yêu cầu tự gán nhãn |

C giữ dự đoán của B khi chưa xác định được nhãn duy nhất. Nếu luật phát hiện rủi ro, nó bật cờ chuyển người. Luật không tự tắt một cờ đã được mô hình bật. Đánh đổi là một trường hợp báo nhầm của B vẫn có thể tốn thời gian nhân viên. Trên bốn ticket cũ, **riêng luật C cũng đạt 4/4**. Đừng quy toàn bộ phần tăng điểm cho mô hình.

### Bước 5 · Tìm chỗ quy tắc bị phá vỡ

| Lượt | Sự cố quan sát được | Điều chỉnh | Kiểm tra tiếp |
|---|---|---|---|
| C trên V/H | V04 đều có E317, nhưng một câu đồng bộ kho và một câu đồng bộ danh bạ. H02 nêu đủ 12 người mà thiếu cụm “toàn công ty” | [D](revision.py) xét đối tượng, đại lượng, mốc thời gian và dấu hiệu phạm vi sự cố | Khóa mã rồi mở W/J |
| D trên W/J | W06 nói màn hình hiện mã lỗi, bộ lọc coi màn hình là hàng hóa. J01 có hai khoản ở hai tháng khác nhau. J04 xin tài liệu phòng tránh | [E](reviewed.py) phân biệt vai trò của cụm từ, mốc mua với mốc nhận, khoản cùng kỳ với khác kỳ, câu hỏi phòng ngừa với sự cố | Chạy lại đúng các câu cũ rồi mở X/K |
| F trên V/H | Chỉ đo mức đủ của nguồn đầu và đổi dạng đầu ra ticket | So với A để biết lợi ích của thay nhiệm vụ, tránh kết luận do riêng một prompt | Xem số câu đã mất ngay từ hạng đầu trước khi đánh giá mô hình |

**Giới hạn của mỗi vòng.** Trên V/H, điểm C mới phản ánh tình huống chưa dùng để chỉnh C. Khi xem W/J, chỉ có điểm trước sửa của D dùng cho câu hỏi tương tự. Điểm E trên W/J cho biết lỗi đã được sửa bao nhiêu. Thử nghiệm X/K là cách kiểm tra bản E trên tình huống khác. Sau khi xem bảng kết quả, những bộ này đều đã công khai.

### Đọc kết quả qua từng vòng

Trong bảng dưới, C, D và E là **phiên bản xử lý**, còn C01–04 là **mã bốn cặp câu hỏi cũ**. Tất cả các dòng ở đây dùng Qwen3 0.6B. [Bảng đầy đủ](measurements/README.md) tách riêng từng mô hình, lỗi và chi phí.

| Dữ liệu | Cách xử lý | Đúng trọn cặp | Lọt khi thiếu nguồn | Đúng cả hai trường ticket | Bỏ sót ca cần chuyển |
|---|---|---:|---:|---:|---:|
| C01–04 và L | A ban đầu | 0/4 | 4/4 | 1/4 | 0 |
| C01–04 và L | B đổi prompt | 0/4 | 0/4 | 1/4 | 2 |
| C01–04 và L | C thêm kiểm tra | 4/4 | 0/4 | 4/4 | 0 |
| V/H | C trước khi xem lỗi | 3/12 | 8/12 | 12/16 | 3 |
| V/H | D chấm lại dự đoán cũ | 11/12 | 0/12 | 16/16 | 0 |
| W/J | D trước khi xem lỗi | 5/8 | 2/8 | 6/12 | 4 |
| W/J | E chạy lại từ đầu | 8/8 | 0/8 | 12/12 | 0 |
| X/K | E trước khi xem lỗi | 4/8 | 3/8 | 9/12 | 3 |

Hai đối chứng giúp giải thích bước nhảy đầu tiên. Trên C01–04 và L, chỉ dùng luật C sau truy xuất cũng đạt 4/4 ở cả hai bài. Trong khi đó, hai mô hình Qwen3 thử nhánh F đều đạt 0/4 cặp cũ. Với V/H, F trên 0.6B đạt 2/12 cặp và 2/16 ticket, chuyển thừa 10 ca. Bản 1.7B đạt 4/12 và 7/16, còn bỏ sót 3 ca cần chuyển. Nhìn riêng hai điểm số cuối sẽ bỏ qua hai kiểu sai có hậu quả rất khác nhau.

Tại sao D dừng ở 11/12 cặp V? Xem V05+. P2 đứng đầu, A lại chọn P1. Bộ lọc phát hiện điều kiện khắc tên bị thiếu nên hủy lựa chọn. Nó đã ngăn một câu sai, nhưng người hỏi vẫn thiếu câu trả lời. Đây cũng là lý do không thể chỉ đếm số lần chặn.

### Đổi mô hình có giải quyết được lỗi không?

Giữ cách xử lý C rồi so cùng bộ câu. Cột cuối đếm số ticket thường bị đẩy sang nhân viên trên tổng số mười ticket thường của nhóm H.

| Mô hình | C01–04 | L01–04 | V01–12 | H01–16 | H chuyển thừa |
|---|---:|---:|---:|---:|---:|
| Qwen3 0.6B | 4/4 | 4/4 | 3/12 | 12/16 | 0/10 |
| Qwen3 1.7B | 4/4 | 4/4 | 4/12 | 12/16 | 1/10 |
| Llama 3.2 1B | 3/4 | 2/4 | 2/12 | 4/16 | 10/10 |
| Gemma 3 1B | 3/4 | 3/4 | 3/12 | 7/16 | 7/10 |

Với cùng prompt gốc A, cả bốn LLM đều đạt 0/4 cặp cũ. Tăng từ Qwen3 0.6B lên 1.7B và giữ cách xử lý C chỉ giúp đúng thêm một cặp V. Cả hai vẫn trả lời 8/12 câu V thiếu căn cứ. Đây là dấu hiệu nên kiểm tra cách biểu diễn điều kiện trước khi tiếp tục tăng kích thước mô hình.

Llama bật cờ cho cả mười ticket thường của nhóm H ở nhánh B. Quy tắc chỉ cho phép bật thêm cờ nên giữ lại cả mười. Đây là chi phí cụ thể của việc ưu tiên tránh bỏ sót. Gemma cần [runtime khác](workshop.md). Kết quả một lần chạy trên bộ nhỏ chỉ giúp xác định lỗi cần điều tra. Nếu đổi model, hãy chạy lại cả luồng kiểm tra và so trên cùng câu.

### Đọc bảy lỗi còn lại trên đề cuối

[Truy vết X/K](measurements/exam.txt) từ các dòng `PICK` và `ROUTE`. Ở cả tám câu có căn cứ, nguồn chuẩn đều đứng đầu. E trả đúng bảy câu. Ở tám câu thiếu căn cứ, E vẫn chọn nguồn ba lần. Vì ba lỗi này và một lần từ chối nhầm nằm ở bốn cặp khác nhau, kết quả là **12/16 câu nhưng chỉ 4/8 cặp**.

| Ca sai | Đã xảy ra chuyện gì? | Dữ kiện cần có hoặc bước nên thử |
|---|---|---|
| X02+ | A chọn quy định chung P1 dù P2 đứng đầu. E chặn P1 | Dùng loại hàng từ đơn đã xác thực để thu hẹp ứng viên trước khi chọn, như trong [bài giới hạn phạm vi](scoped.py) |
| X03− | P3 hướng dẫn tải một hóa đơn. Khách muốn tải hàng loạt | Xác định số lượng đối tượng mà thao tác hỗ trợ |
| X05− | P5 nêu thời gian tiền về. Khách hỏi hạn khiếu nại | Kiểm tra đại lượng cần đo trước khi xét đơn vị ngày |
| X06− | P6 khuyên thử lại. Khách đã thử lại và vẫn lỗi | Ghi bước đã thực hiện và kết quả của bước đó. Nếu hết hướng dẫn, chuyển hỗ trợ |
| K04 | Bật xác thực hai bước ngoài ý muốn, vẫn bị coi như đăng nhập thông thường | Xác minh sự kiện thay đổi bảo mật theo quy trình hỗ trợ |
| K09 | D nhận ra sự cố toàn tổ chức. E siết điều kiện để tránh nhầm một phòng ban rồi bỏ sót cả ba chi nhánh | Đối chiếu phạm vi ảnh hưởng với cơ cấu tổ chức |
| K11 | Liên tục có khóa đăng nhập mới ngoài ý muốn | Ưu tiên chuyển người để kiểm tra quyền kiểm soát tài khoản |

Điểm phân loại nhãn là **12/12**. Trong sáu ca cần nhân viên, chỉ ba ca được chuyển. K09 còn là lỗi hồi quy từ D sang E. Trên [tiêu chí đã chốt](exam/README.md), quyết định là **HOLD**. Giữ hệ thống ở chế độ gợi ý có người kiểm tra. Không dùng cờ dự đoán để tự động đóng ticket.

**Thử tính một phương án khác.** Giữ nhãn E và chuyển người nếu A hoặc E bật cờ. Đọc từng dòng K trong log trước khi mở đáp án. Phương án này cần thêm một lần phân loại A nếu hệ thống chỉ đang chạy B và luật E.

<details>
<summary>Đổi bao nhiêu lần chuyển thừa để giảm một lần bỏ sót?</summary>

A giúp phát hiện thêm K04 và K11 nhưng cũng bật nhầm ở K02, K03, K08. K09 vẫn lọt. Số lỗi chuyển người tăng từ 3 lên 4, trong khi số lần bỏ sót giảm từ 3 xuống 1. Gọi chi phí một lần bỏ sót là m, chuyển thừa là t. Bỏ qua chi phí gọi model, phương án hợp cờ tốt hơn khi m + 3t < 3m, tức là m lớn hơn 1,5 lần t.

```python
needed = {1, 4, 5, 9, 11, 12}
a = {2, 3, 4, 8, 11, 12}
e = {1, 5, 12}

def cost(sent, missed, extra):
    return len(needed - sent) * missed + len(sent - needed) * extra

assert cost(e, 1, 1) == 3 and cost(a | e, 1, 1) == 4
assert cost(e, 5, 1) == 15 and cost(a | e, 5, 1) == 8
```

Đây là phép tính sau khi biết đáp án, dùng chi phí giả định. Muốn kiểm tra đề xuất, cần chốt chi phí thật, giới hạn hàng đợi, độ trễ cho phép và thử trên các ticket mới.

</details>

### Bước 6 · Tự phản biện trước khi cho hệ thống trả lời

Thử câu “Phí giao nội thành khi trời mưa tính thêm bao nhiêu?”. P4 chỉ nêu mức phí thông thường. [Test phản ví dụ](test_comparison.py) cho thấy bộ lọc E chưa phát hiện điều kiện thời tiết. Đây là giới hạn của bộ lọc. Muốn kết luận dịch vụ thực sự trả sai còn cần quan sát xem mô hình chọn gì.

Trong sản phẩm có dữ liệu đơn hàng, hãy lấy phương thức thanh toán, mã gói, loại sản phẩm và ngày nhận từ máy chủ đã xác thực. Đối chiếu với [hợp đồng phạm vi](scoped.py) trước khi suy luận. Thông tin thiếu thì hỏi lại, thông tin xung đột thì dừng. Với ticket, đối soát hai lần thu bằng mã giao dịch và hóa đơn có giá trị hơn việc đếm số lần xuất hiện của từ “hai”. Đây là thiết kế đề xuất, chưa kết nối hệ thống thanh toán hay danh tính người dùng thật.

## Nguồn nghiên cứu và cách áp dụng

- [Sufficient Context, ICLR 2025](https://arxiv.org/abs/2411.06037) phân tích mức đủ thông tin của ngữ cảnh. Nhánh F mượn cách đặt câu hỏi, dùng một mô hình nhỏ và một đoạn duy nhất. Đây không phải bản tái lập thí nghiệm trong bài báo.
- [UAEval4RAG, ACL 2025](https://aclanthology.org/2025.acl-long.415/) nghiên cứu cách đánh giá câu không thể trả lời. Ở đây mỗi câu ngoài phạm vi được ghép với một câu gần giống có đáp án.
- [CheckList, ACL 2020](https://aclanthology.org/2020.acl-main.442/) giúp phân biệt phép thử đổi một chi tiết phải đổi kết quả và phép thử diễn đạt lại phải giữ kết quả.
- [Anthropic về phân loại ticket](https://platform.claude.com/docs/en/about-claude/use-case-guides/ticket-routing) và [đánh giá agent](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) gợi ý thiết kế nhãn, tiêu chí chấm và đọc lại vết chạy. [OpenAI về thực hành eval](https://developers.openai.com/api/docs/guides/evaluation-best-practices) giúp đối chiếu cách chọn tác vụ và duy trì bộ hồi quy.
- [Ollama Structured Outputs](https://docs.ollama.com/capabilities/structured-outputs) và [Chat API](https://docs.ollama.com/api/chat) là cơ sở cho schema và cách đọc số token, thời gian. Chương trình vẫn kiểm tra lại kiểu, khóa trùng và trạng thái kết thúc.

[Tiếp tục tự chạy, so số liệu và viết báo cáo →](workshop.md)

**Sau bảy lỗi này, nên sửa tiếp thế nào?** [So cách kiểm tra bằng chứng trên mô hình lớn hơn và nghiệp vụ mới](generalization.md). Bài sau giữ bản E để đo cả số lỗi sửa được lẫn lỗi phát sinh.
