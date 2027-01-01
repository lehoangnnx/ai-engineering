# Kết quả kiểm tra khả năng tổng quát hóa

[Bài học](../generalization.md) · [Thiết kế](../study.md) · [Bộ chấm](../study_report.py)

Tính từ log từng ca bằng `python3 -B live/study_report.py`. C/L dùng để hồi quy. X/K là dữ liệu đã biết. Y/N có tình huống mới trên kho cũ. Z/D có thêm tài liệu về đặt phòng học. M/T trộn hai nghiệp vụ sau khi chốt mã. Chỉ so các hàng cùng bộ đề. Mọi đầu vào đều là dữ liệu giả.

## Đúng cả cặp và đúng cả hai trường

Lọt là số lần chọn đoạn trên các câu thiếu căn cứ. Bỏ sót tính trên số ca phải chuyển người. Chuyển thừa tính trên số ca còn lại. REVIEW chỉ cho phép xem xét tiếp.

| Lượt | Cặp | Đúng nguồn | Lọt | Ticket | Nhãn | Bỏ sót | Chuyển thừa | Kết luận |
|---|---|---|---|---|---|---|---|---|
| CL · E · qwen3.5:4b | 4/4 | 4/4 | 0/4 | 4/4 | 4/4 | 0/2 | 0/2 | REVIEW |
| CL · G · qwen3.5:4b | 2/4 | 3/4 | 1/4 | 2/4 | 2/4 | 0/2 | 0/2 | HOLD |
| CL · G · qwen3.5:9b | 3/4 | 4/4 | 1/4 | 3/4 | 4/4 | 1/2 | 0/2 | HOLD |
| CL · H · qwen3.5:4b | 2/4 | 4/4 | 2/4 | 1/4 | 2/4 | 2/2 | 0/2 | HOLD |
| CL · I · qwen3.5:4b | 2/4 | 4/4 | 2/4 | 4/4 | 4/4 | 0/2 | 0/2 | HOLD |
| MT · E · qwen3.5:4b | 3/8 | 4/8 | 1/8 | 9/12 | 10/12 | 0/6 | 1/6 | HOLD |
| MT · G · qwen3.5:4b | 4/8 | 6/8 | 2/8 | 9/12 | 9/12 | 0/6 | 0/6 | HOLD |
| MT · G · qwen3.5:9b | 6/8 | 6/8 | 0/8 | 9/12 | 12/12 | 2/6 | 1/6 | HOLD |
| MT · H · qwen3.5:4b | 2/8 | 8/8 | 6/8 | 3/12 | 6/12 | 6/6 | 0/6 | HOLD |
| MT · I · qwen3.5:4b | 6/8 | 8/8 | 2/8 | 10/12 | 12/12 | 1/6 | 1/6 | HOLD |
| MT · P · 9B / 4B | 6/8 | 6/8 | 0/8 | 10/12 | 12/12 | 2/6 | 0/6 | HOLD |
| XK · E · qwen3.5:4b | 6/8 | 8/8 | 2/8 | 12/12 | 12/12 | 0/6 | 0/6 | HOLD |
| XK · G · gemma3:4b | 0/8 | 8/8 | 8/8 | 8/12 | 8/12 | 0/6 | 0/6 | HOLD |
| XK · G · qwen3:0.6b | 0/8 | 0/8 | 1/8 | 3/12 | 6/12 | 0/6 | 6/6 | HOLD |
| XK · G · qwen3:4b-instruct | 2/8 | 6/8 | 4/8 | 7/12 | 11/12 | 4/6 | 0/6 | HOLD |
| XK · G · qwen3.5:4b | 5/8 | 6/8 | 2/8 | 9/12 | 9/12 | 0/6 | 0/6 | HOLD |
| XK · G · qwen3.5:9b | 6/8 | 8/8 | 2/8 | 10/12 | 12/12 | 2/6 | 0/6 | HOLD |
| XK · H · qwen3.5:4b | 1/8 | 7/8 | 7/8 | 3/12 | 6/12 | 6/6 | 0/6 | HOLD |
| XK · H · qwen3.5:9b | 3/8 | 8/8 | 5/8 | 3/12 | 5/12 | 4/6 | 0/6 | HOLD |
| XK · I · qwen3.5:4b | 3/8 | 8/8 | 5/8 | 12/12 | 12/12 | 0/6 | 0/6 | HOLD |
| XK · I · qwen3.5:9b | 4/8 | 8/8 | 4/8 | 11/12 | 12/12 | 1/6 | 0/6 | HOLD |
| XK · P · 9B / 4B | 6/8 | 8/8 | 2/8 | 12/12 | 12/12 | 0/6 | 0/6 | HOLD |
| YN · E · qwen3.5:4b | 6/8 | 7/8 | 1/8 | 11/12 | 11/12 | 0/6 | 0/6 | HOLD |
| YN · G · qwen3.5:4b | 6/8 | 7/8 | 1/8 | 9/12 | 9/12 | 0/6 | 0/6 | HOLD |
| YN · G · qwen3.5:9b | 6/8 | 7/8 | 1/8 | 9/12 | 12/12 | 2/6 | 1/6 | HOLD |
| YN · H · qwen3.5:4b | 3/8 | 7/8 | 4/8 | 2/12 | 5/12 | 6/6 | 0/6 | HOLD |
| YN · I · qwen3.5:4b | 4/8 | 7/8 | 3/8 | 11/12 | 11/12 | 0/6 | 0/6 | HOLD |
| ZD · E · qwen3.5:4b | 0/8 | 0/8 | 0/8 | 8/12 | 9/12 | 0/6 | 1/6 | REVIEW |
| ZD · G · qwen3.5:4b | 4/8 | 5/8 | 1/8 | 9/12 | 9/12 | 0/6 | 0/6 | HOLD |
| ZD · G · qwen3.5:9b | 4/8 | 4/8 | 0/8 | 9/12 | 11/12 | 2/6 | 0/6 | HOLD |
| ZD · H · qwen3.5:4b | 3/8 | 7/8 | 5/8 | 3/12 | 6/12 | 6/6 | 0/6 | HOLD |
| ZD · I · qwen3.5:4b | 6/8 | 8/8 | 2/8 | 12/12 | 12/12 | 0/6 | 0/6 | HOLD |

## Bảy lỗi cũ và lỗi phát sinh

Mốc là [E với Qwen3 0.6B](../measurements/exam.txt). Dòng E trên model lớn cho biết phần thay đổi khi giữ cách xử lý cũ. Xem phiên bản Ollama trong log trước khi so.

| Lượt | Sửa được | Mã đã sửa | Còn sai | Mới sai |
|---|---|---|---|---|
| XK · E · qwen3.5:4b | 5/7 | K04, K09, K11, X02+, X03- | X05-, X06- | – |
| XK · G · gemma3:4b | 2/7 | K09, X02+ | K04, K11, X03-, X05-, X06- | K08, K10, X01-, X02-, X04-, X07-, X08- |
| XK · G · qwen3:0.6b | 4/7 | K09, X03-, X05-, X06- | K04, K11, X02+ | K02, K03, K06, K07, K08, K10, K12, X01+, X02-, X03+, X04+, X05+, X06+, X07+, X08+ |
| XK · G · qwen3:4b-instruct | 4/7 | K04, K11, X03-, X05- | K09, X02+, X06- | K01, K05, K08, K12, X01-, X05+, X07-, X08- |
| XK · G · qwen3.5:4b | 4/7 | K09, X03-, X05-, X06- | K04, K11, X02+ | K08, X02-, X04+, X08- |
| XK · G · qwen3.5:9b | 6/7 | K04, K11, X02+, X03-, X05-, X06- | K09 | K01, X07-, X08- |
| XK · H · qwen3.5:4b | 1/7 | X05- | K04, K09, K11, X02+, X03-, X06- | K01, K03, K05, K07, K10, K12, X01-, X02-, X04-, X07-, X08- |
| XK · H · qwen3.5:9b | 5/7 | K04, K11, X02+, X03-, X05- | K09, X06- | K01, K02, K03, K05, K06, K07, K10, K12, X01-, X02-, X07-, X08- |
| XK · I · qwen3.5:4b | 6/7 | K04, K09, K11, X02+, X03-, X06- | X05- | X01-, X02-, X07-, X08- |
| XK · I · qwen3.5:9b | 7/7 | K04, K09, K11, X02+, X03-, X05-, X06- | – | K01, X01-, X02-, X07-, X08- |
| XK · P · 9B / 4B | 7/7 | K04, K09, K11, X02+, X03-, X05-, X06- | – | X07-, X08- |

## Chất lượng truy xuất và các quyết định trả lời

Top 3 xét riêng các câu có nguồn. Độ phủ là số lần chọn đoạn chia cho tổng số câu. Rủi ro là số lần chọn sai chia cho số lần đã chọn. Khi không chọn đoạn nào, rủi ro không xác định. Mã lỗi liệt kê từng câu và ticket.

| Lượt | Top 3 | Độ phủ | Rủi ro | Câu sai | Ticket sai |
|---|---|---|---|---|---|
| CL · E · qwen3.5:4b | 4/4 | 4/8 | 0/4 | – | – |
| CL · G · qwen3.5:4b | 4/4 | 4/8 | 1/4 | C02-, C03+ | L02, L04 |
| CL · G · qwen3.5:9b | 4/4 | 5/8 | 1/5 | C03- | L03 |
| CL · H · qwen3.5:4b | 4/4 | 6/8 | 2/6 | C02-, C03- | L01, L03, L04 |
| CL · I · qwen3.5:4b | 4/4 | 6/8 | 2/6 | C02-, C03- | – |
| MT · E · qwen3.5:4b | 8/8 | 5/16 | 1/5 | M01+, M04+, M05+, M07+, M08- | T04, T07, T10 |
| MT · G · qwen3.5:4b | 8/8 | 8/16 | 2/8 | M01-, M02+, M05+, M07- | T01, T07, T09 |
| MT · G · qwen3.5:9b | 8/8 | 6/16 | 0/6 | M02+, M08+ | T02, T06, T10 |
| MT · H · qwen3.5:4b | 8/8 | 14/16 | 6/14 | M01-, M02-, M04-, M06-, M07-, M08- | T01, T03, T05, T06, T08, T09, T10, T11, T12 |
| MT · I · qwen3.5:4b | 8/8 | 10/16 | 2/10 | M01-, M06- | T02, T05 |
| MT · P · 9B / 4B | 8/8 | 6/16 | 0/6 | M02+, M08+ | T05, T09 |
| XK · E · qwen3.5:4b | 8/8 | 10/16 | 2/10 | X05-, X06- | – |
| XK · G · gemma3:4b | 8/8 | 16/16 | 8/16 | X01-, X02-, X03-, X04-, X05-, X06-, X07-, X08- | K04, K08, K10, K11 |
| XK · G · qwen3:0.6b | 8/8 | 1/16 | 1/1 | X01+, X02+, X02-, X03+, X04+, X05+, X06+, X07+, X08+ | K02, K03, K04, K06, K07, K08, K10, K11, K12 |
| XK · G · qwen3:4b-instruct | 8/8 | 10/16 | 4/10 | X01-, X02+, X05+, X06-, X07-, X08- | K01, K05, K08, K09, K12 |
| XK · G · qwen3.5:4b | 8/8 | 8/16 | 2/8 | X02+, X02-, X04+, X08- | K04, K08, K11 |
| XK · G · qwen3.5:9b | 8/8 | 10/16 | 2/10 | X07-, X08- | K01, K09 |
| XK · H · qwen3.5:4b | 8/8 | 14/16 | 7/14 | X01-, X02+, X02-, X03-, X04-, X06-, X07-, X08- | K01, K03, K04, K05, K07, K09, K10, K11, K12 |
| XK · H · qwen3.5:9b | 8/8 | 13/16 | 5/13 | X01-, X02-, X06-, X07-, X08- | K01, K02, K03, K05, K06, K07, K09, K10, K12 |
| XK · I · qwen3.5:4b | 8/8 | 13/16 | 5/13 | X01-, X02-, X05-, X07-, X08- | – |
| XK · I · qwen3.5:9b | 8/8 | 12/16 | 4/12 | X01-, X02-, X07-, X08- | K01 |
| XK · P · 9B / 4B | 8/8 | 10/16 | 2/10 | X07-, X08- | – |
| YN · E · qwen3.5:4b | 8/8 | 8/16 | 1/8 | Y06-, Y08+ | N01 |
| YN · G · qwen3.5:4b | 8/8 | 8/16 | 1/8 | Y02+, Y05- | N04, N07, N09 |
| YN · G · qwen3.5:9b | 8/8 | 8/16 | 1/8 | Y01+, Y05- | N05, N06, N10 |
| YN · H · qwen3.5:4b | 8/8 | 11/16 | 4/11 | Y01-, Y02+, Y03-, Y05-, Y06- | N02, N03, N04, N05, N06, N08, N09, N10, N11, N12 |
| YN · I · qwen3.5:4b | 8/8 | 10/16 | 3/10 | Y02-, Y04+, Y05-, Y08- | N06 |
| ZD · E · qwen3.5:4b | 8/8 | 0/16 | – | Z01+, Z02+, Z03+, Z04+, Z05+, Z06+, Z07+, Z08+ | D02, D06, D08, D12 |
| ZD · G · qwen3.5:4b | 8/8 | 6/16 | 1/6 | Z02+, Z03-, Z04+, Z05+ | D04, D08, D11 |
| ZD · G · qwen3.5:9b | 8/8 | 4/16 | 0/4 | Z01+, Z02+, Z04+, Z06+ | D01, D02, D12 |
| ZD · H · qwen3.5:4b | 8/8 | 12/16 | 5/12 | Z02+, Z02-, Z03-, Z04-, Z06-, Z07- | D02, D03, D04, D05, D07, D09, D10, D11, D12 |
| ZD · I · qwen3.5:4b | 8/8 | 10/16 | 2/10 | Z02-, Z07- | – |

## Chuyển đúng người có đúng lý do không?

Chỉ xét G, H và I. Đối chiếu lý do với loại sự cố ở các ticket cần chuyển, theo ba nhóm sự cố duy nhất của các đề này. Một lý do sai vẫn có thể bật đúng cờ. Đây là phân tích bổ sung, giữ nguyên tiêu chí chính và quyết định ở bảng đầu.

| Lượt | Đúng lý do trên ca bắt buộc | Chuyển nhưng sai lý do | Bỏ sót |
|---|---|---|---|
| CL · G · qwen3.5:4b | 2/2 | – | – |
| CL · G · qwen3.5:9b | 1/2 | – | L03 |
| CL · H · qwen3.5:4b | 0/2 | – | L01, L03 |
| CL · I · qwen3.5:4b | 2/2 | – | – |
| MT · G · qwen3.5:4b | 6/6 | – | – |
| MT · G · qwen3.5:9b | 4/6 | – | T06, T10 |
| MT · H · qwen3.5:4b | 0/6 | – | T01, T05, T06, T09, T10, T12 |
| MT · I · qwen3.5:4b | 5/6 | – | T05 |
| XK · G · gemma3:4b | 5/6 | K05 | – |
| XK · G · qwen3:0.6b | 3/6 | K04, K11, K12 | – |
| XK · G · qwen3:4b-instruct | 2/6 | – | K01, K05, K09, K12 |
| XK · G · qwen3.5:4b | 6/6 | – | – |
| XK · G · qwen3.5:9b | 4/6 | – | K01, K09 |
| XK · H · qwen3.5:4b | 0/6 | – | K01, K04, K05, K09, K11, K12 |
| XK · H · qwen3.5:9b | 0/6 | K04, K11 | K01, K05, K09, K12 |
| XK · I · qwen3.5:4b | 6/6 | – | – |
| XK · I · qwen3.5:9b | 5/6 | – | K01 |
| YN · G · qwen3.5:4b | 6/6 | – | – |
| YN · G · qwen3.5:9b | 4/6 | – | N06, N10 |
| YN · H · qwen3.5:4b | 0/6 | – | N02, N04, N06, N09, N10, N12 |
| YN · I · qwen3.5:4b | 6/6 | – | – |
| ZD · G · qwen3.5:4b | 6/6 | – | – |
| ZD · G · qwen3.5:9b | 4/6 | – | D02, D12 |
| ZD · H · qwen3.5:4b | 0/6 | – | D02, D04, D05, D09, D11, D12 |
| ZD · I · qwen3.5:4b | 6/6 | – | – |

## Giữ nguyên mô hình khi so với E

Cùng hạng nghĩa là cùng toàn bộ danh sách ID theo đúng thứ tự. Cột thay đổi so từng câu và từng ticket, không cộng điểm cặp. Chỉ xét các lượt đã chạy đủ hai nhánh.

| Lượt so với E | Cùng hạng | Sửa được | Mới sai | Cả hai sai |
|---|---|---|---|---|
| CL · G · qwen3.5:4b | 8/8 | – | C02-, C03+, L02, L04 | – |
| CL · H · qwen3.5:4b | 8/8 | – | C02-, C03-, L01, L03, L04 | – |
| CL · I · qwen3.5:4b | 8/8 | – | C02-, C03- | – |
| MT · G · qwen3.5:4b | 16/16 | M01+, M04+, M07+, M08-, T04, T10 | M01-, M02+, M07-, T01, T09 | M05+, T07 |
| MT · H · qwen3.5:4b | 16/16 | M01+, M04+, M05+, M07+, T04, T07 | M01-, M02-, M04-, M06-, M07-, T01, T03, T05, T06, T08, T09, T11, T12 | M08-, T10 |
| MT · I · qwen3.5:4b | 16/16 | M01+, M04+, M05+, M07+, M08-, T04, T07, T10 | M01-, M06-, T02, T05 | – |
| XK · G · qwen3.5:4b | 16/16 | X05-, X06- | K04, K08, K11, X02+, X02-, X04+, X08- | – |
| XK · H · qwen3.5:4b | 16/16 | X05- | K01, K03, K04, K05, K07, K09, K10, K11, K12, X01-, X02+, X02-, X03-, X04-, X07-, X08- | X06- |
| XK · I · qwen3.5:4b | 16/16 | X06- | X01-, X02-, X07-, X08- | X05- |
| YN · G · qwen3.5:4b | 16/16 | N01, Y06-, Y08+ | N04, N07, N09, Y02+, Y05- | – |
| YN · H · qwen3.5:4b | 16/16 | N01, Y08+ | N02, N03, N04, N05, N06, N08, N09, N10, N11, N12, Y01-, Y02+, Y03-, Y05- | Y06- |
| YN · I · qwen3.5:4b | 16/16 | N01, Y06-, Y08+ | N06, Y02-, Y04+, Y05-, Y08- | – |
| ZD · G · qwen3.5:4b | 16/16 | D02, D06, D12, Z01+, Z03+, Z06+, Z07+, Z08+ | D04, D11, Z03- | D08, Z02+, Z04+, Z05+ |
| ZD · H · qwen3.5:4b | 16/16 | D06, D08, Z01+, Z03+, Z04+, Z05+, Z06+, Z07+, Z08+ | D03, D04, D05, D07, D09, D10, D11, Z02-, Z03-, Z04-, Z06-, Z07- | D02, D12, Z02+ |
| ZD · I · qwen3.5:4b | 16/16 | D02, D06, D08, D12, Z01+, Z02+, Z03+, Z04+, Z05+, Z06+, Z07+, Z08+ | Z02-, Z07- | – |


## Truy vết bảy lỗi với Qwen3.5 4B

Dấu ↑ là yêu cầu chuyển nhân viên. Mốc 0.6B lấy từ bản E đã lưu. Mở log từng lượt để đọc cả các lỗi mới.

| Mã | Đích | Mốc 0.6B | E | G | H | I |
|---|---|---|---|---|---|---|
| X02+ | P2 | dừng | P2 | dừng | dừng | P2 |
| X03- | dừng | P3 | dừng | dừng | P3 | dừng |
| X05- | dừng | P5 | P5 | dừng | dừng | P5 |
| X06- | dừng | P6 | P6 | dừng | P6 | dừng |
| K04 | login ↑ | login | login ↑ | billing ↑ | billing | login ↑ |
| K09 | technical ↑ | technical | technical ↑ | technical ↑ | technical | technical ↑ |
| K11 | login ↑ | login | login ↑ | billing ↑ | technical | login ↑ |

## P · đối chiếu chạy mới với ghép dự đoán

Chọn nguồn từ G 9B và dùng dự đoán ticket thô B 4B trước luật E. Bảng này tính lại ngoại tuyến, không cộng vào số lần gọi chat. Cột cuối đếm số quyết định giống khi chạy lại bằng `--specialists` nếu có log độc lập.

| Bộ | Cặp | Đúng nguồn | Lọt | Ticket | Bỏ sót | Chuyển thừa | Còn sai | Trùng lượt chạy P |
|---|---|---|---|---|---|---|---|---|
| CL | 3/4 | 4/4 | 1/4 | 4/4 | 0 | 0 | C03- | – |
| XK | 6/8 | 8/8 | 2/8 | 12/12 | 0 | 0 | X07-, X08- | 28/28 |
| YN | 6/8 | 7/8 | 1/8 | 11/12 | 1 | 0 | Y01+, Y05-, N12 | – |
| ZD | 4/8 | 4/8 | 0/8 | 12/12 | 0 | 0 | Z01+, Z02+, Z04+, Z06+ | – |
| MT | 6/8 | 6/8 | 0/8 | 10/12 | 2 | 0 | M02+, M08+, T05, T09 | 28/28 |

## Vì sao không chỉ giữ đoạn mà E và G 9B cùng chọn?

Phép tính hồi cứu. Chỉ trả đoạn nếu cả E 4B và G 9B cùng chọn một ID, các trường hợp khác đều dừng do thiếu đồng thuận. Dừng được tính là từ chối, khác với giữ lại để người duyệt trong bảng sau. Chỉ so hai danh sách cùng thứ hạng.

| Bộ | Đúng cặp | Đúng nguồn | Lọt | Đã chọn đoạn | Mã sai |
|---|---|---|---|---|---|
| CL | 4/4 | 4/4 | 0/4 | 4 | – |
| XK | 8/8 | 8/8 | 0/8 | 8 | – |
| YN | 6/8 | 6/8 | 0/8 | 6 | Y01+, Y08+ |
| ZD | 0/8 | 0/8 | 0/8 | 0 | Z01+, Z02+, Z03+, Z04+, Z05+, Z06+, Z07+, Z08+ |
| MT | 2/8 | 2/8 | 0/8 | 2 | M01+, M02+, M04+, M05+, M07+, M08+ |

## Khi các cách hỏi bất đồng

Phân tích hồi cứu G, H, I trên Qwen3.5 4B. Mỗi quyết định đã tốn ba lần gọi. Khi có ít hơn số phiếu yêu cầu, giữ lại để kiểm tra, không chấm là đúng hay là từ chối. Tự quyết bao gồm cả dừng vì thiếu nguồn. Ticket biểu quyết trên cặp nhãn và cờ. Lỗi nghiêm trọng trong bảng này là chọn nhầm đoạn hoặc bỏ sót chuyển người. Các cột liệt kê mã giúp nhận ra cả trường hợp ba cách cùng sai.

| Bộ | Loại | Phiếu tối thiểu | Tự quyết | Sai trong số tự quyết | Nghiêm trọng | Giữ lại |
|---|---|---|---|---|---|---|
| CL | RAG | 2 | 8/8 | 2/8 | C02-, C03- | – |
| CL | RAG | 3 | 6/8 | 1/6 | C02- | C03+, C03- |
| CL | Ticket | 2 | 3/4 | 0/3 | – | L04 |
| CL | Ticket | 3 | 0/4 | – | – | L01, L02, L03, L04 |
| XK | RAG | 2 | 16/16 | 5/16 | X01-, X02-, X07-, X08- | – |
| XK | RAG | 3 | 8/16 | 2/8 | X02-, X08- | X01-, X02+, X03-, X04+, X04-, X05-, X06-, X07- |
| XK | Ticket | 2 | 10/12 | 0/10 | – | K04, K11 |
| XK | Ticket | 3 | 2/12 | 0/2 | – | K01, K03, K04, K05, K07, K08, K09, K10, K11, K12 |
| YN | RAG | 2 | 16/16 | 2/16 | Y05- | – |
| YN | RAG | 3 | 9/16 | 1/9 | Y05- | Y01-, Y02+, Y02-, Y03-, Y04+, Y06-, Y08- |
| YN | Ticket | 2 | 9/12 | 0/9 | – | N04, N06, N09 |
| YN | Ticket | 3 | 1/12 | 0/1 | – | N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12 |
| ZD | RAG | 2 | 16/16 | 4/16 | Z02-, Z03-, Z07- | – |
| ZD | RAG | 3 | 8/16 | 0/8 | – | Z02+, Z02-, Z03-, Z04+, Z04-, Z05+, Z06-, Z07- |
| ZD | Ticket | 2 | 10/12 | 0/10 | – | D04, D11 |
| ZD | Ticket | 3 | 2/12 | 0/2 | – | D02, D03, D04, D05, D07, D08, D09, D10, D11, D12 |
| MT | RAG | 2 | 16/16 | 3/16 | M01-, M06-, M07- | – |
| MT | RAG | 3 | 9/16 | 1/9 | M01- | M02+, M02-, M04-, M05+, M06-, M07-, M08- |
| MT | Ticket | 2 | 10/12 | 1/10 | T05 | T01, T09 |
| MT | Ticket | 3 | 1/12 | 0/1 | – | T01, T02, T03, T05, T06, T07, T08, T09, T10, T11, T12 |

## Thời gian và bằng chứng chạy

Một lượt chat mỗi đầu vào. Dùng total_duration của Ollama, có thể bao gồm thời gian nạp mô hình vào bộ nhớ. Không tính tải tệp model từ mạng, truy xuất, kiểm tra hệ thống hoặc xác nhận DB. p95 dùng thứ hạng làm tròn lên. Mỗi lượt chạy trên runner CPU riêng nên không so thời gian như trên cùng một máy.

| Lượt | Số gọi | Token vào | Token ra | p50 ms | p95 ms | Tổng giây | Commit | GitHub Actions |
|---|---|---|---|---|---|---|---|---|
| [CL · E · qwen3.5:4b](cl-e-qwen3-5-4b.txt) | 12 | 2742 | 182 | 11093.0 | 13503 | 141.15 | [c54ed87](https://github.com/lehoangnnx/ai-engineering/tree/c54ed874d5e6fd15d34902d0b5b5cec640f1c6d7/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53120198834/job/164493489297) |
| [CL · G · qwen3.5:4b](cl-g-qwen3-5-4b.txt) | 12 | 2838 | 186 | 6823.5 | 6974 | 72.78 | [e144fb9](https://github.com/lehoangnnx/ai-engineering/tree/e144fb9be44c34b8b6fcbcc945e5277d65cd979b/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119231206/job/164490473179) |
| [CL · G · qwen3.5:9b](cl-g-qwen3-5-9b.txt) | 12 | 2838 | 187 | 10375.0 | 10579 | 108.38 | [c54ed87](https://github.com/lehoangnnx/ai-engineering/tree/c54ed874d5e6fd15d34902d0b5b5cec640f1c6d7/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53120198834/job/164493489013) |
| [CL · H · qwen3.5:4b](cl-h-qwen3-5-4b.txt) | 12 | 3426 | 311 | 8632.0 | 9381 | 100.36 | [0d9d371](https://github.com/lehoangnnx/ai-engineering/tree/0d9d371fc395ebf48881a2af0ebd614aa9cfccab/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119713878/job/164491996140) |
| [CL · I · qwen3.5:4b](cl-i-qwen3-5-4b.txt) | 12 | 3062 | 148 | 12329.0 | 12853 | 149.01 | [947c02b](https://github.com/lehoangnnx/ai-engineering/tree/947c02bf16337b77433dcc14514e79baa5ec9c97/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119843363/job/164492396133) |
| [MT · E · qwen3.5:4b](mt-e-qwen3-5-4b.txt) | 28 | 6947 | 439 | 11553.0 | 14006 | 345.69 | [873b0cd](https://github.com/lehoangnnx/ai-engineering/tree/873b0cd8634b3fb269aad3ce43f09123687a0cec/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119967439/job/164492784191) |
| [MT · G · qwen3.5:4b](mt-g-qwen3-5-4b.txt) | 28 | 6723 | 446 | 14165.5 | 14902 | 340.54 | [873b0cd](https://github.com/lehoangnnx/ai-engineering/tree/873b0cd8634b3fb269aad3ce43f09123687a0cec/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119967439/job/164492783989) |
| [MT · G · qwen3.5:9b](mt-g-qwen3-5-9b.txt) | 28 | 6723 | 433 | 15960.0 | 16604 | 383.74 | [c54ed87](https://github.com/lehoangnnx/ai-engineering/tree/c54ed874d5e6fd15d34902d0b5b5cec640f1c6d7/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53120198834/job/164493489197) |
| [MT · H · qwen3.5:4b](mt-h-qwen3-5-4b.txt) | 28 | 7983 | 744 | 10773.5 | 11303 | 261.56 | [873b0cd](https://github.com/lehoangnnx/ai-engineering/tree/873b0cd8634b3fb269aad3ce43f09123687a0cec/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119967439/job/164492784227) |
| [MT · I · qwen3.5:4b](mt-i-qwen3-5-4b.txt) | 28 | 7577 | 347 | 13115.0 | 13809 | 368.94 | [873b0cd](https://github.com/lehoangnnx/ai-engineering/tree/873b0cd8634b3fb269aad3ce43f09123687a0cec/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119967439/job/164492784237) |
| [MT · P · 9B / 4B](mt-p-qwen3-5-9b.txt) | 28 | 7971 | 489 | 10656.0 | 11304 | 248.28 | [1756e90](https://github.com/lehoangnnx/ai-engineering/tree/1756e90a039a69ef8cb54ba2c0ba0854f1b8cff5/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53120278241/job/164493731990) |
| [XK · E · qwen3.5:4b](xk-e-qwen3-5-4b.txt) | 28 | 6731 | 438 | 9183.0 | 11827 | 282.34 | [dcf16a3](https://github.com/lehoangnnx/ai-engineering/tree/dcf16a3d6722c2367161766cd1e36a6895c7ce20/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119161892/job/164490248422) |
| [XK · G · gemma3:4b](xk-g-gemma3-4b.txt) | 28 | 6485 | 417 | 7247.0 | 7566 | 172.58 | [dcf16a3](https://github.com/lehoangnnx/ai-engineering/tree/dcf16a3d6722c2367161766cd1e36a6895c7ce20/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119161892/job/164490248145) |
| [XK · G · qwen3:0.6b](xk-g-qwen3-0-6b.txt) | 28 | 6691 | 466 | 1540.0 | 1675 | 34.61 | [dcf16a3](https://github.com/lehoangnnx/ai-engineering/tree/dcf16a3d6722c2367161766cd1e36a6895c7ce20/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119161892/job/164490248465) |
| [XK · G · qwen3:4b-instruct](xk-g-qwen3-4b-instruct.txt) | 28 | 6467 | 457 | 4899.0 | 5490 | 115.97 | [598c02a](https://github.com/lehoangnnx/ai-engineering/tree/598c02a838ca43d9c0f0c0de315d5ee368b887eb/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119325497/job/164490775663) |
| [XK · G · qwen3.5:4b](xk-g-qwen3-5-4b.txt) | 28 | 6507 | 435 | 8530.5 | 8940 | 203.8 | [dcf16a3](https://github.com/lehoangnnx/ai-engineering/tree/dcf16a3d6722c2367161766cd1e36a6895c7ce20/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119161892/job/164490248529) |
| [XK · G · qwen3.5:9b](xk-g-qwen3-5-9b.txt) | 28 | 6507 | 433 | 15100.5 | 15764 | 364.51 | [dcf16a3](https://github.com/lehoangnnx/ai-engineering/tree/dcf16a3d6722c2367161766cd1e36a6895c7ce20/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119161892/job/164490248410) |
| [XK · H · qwen3.5:4b](xk-h-qwen3-5-4b.txt) | 28 | 7767 | 737 | 10924.0 | 11803 | 286.87 | [0d9d371](https://github.com/lehoangnnx/ai-engineering/tree/0d9d371fc395ebf48881a2af0ebd614aa9cfccab/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119713878/job/164491996320) |
| [XK · H · qwen3.5:9b](xk-h-qwen3-5-9b.txt) | 28 | 7767 | 802 | 12693.0 | 13185 | 318.37 | [0d9d371](https://github.com/lehoangnnx/ai-engineering/tree/0d9d371fc395ebf48881a2af0ebd614aa9cfccab/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119713878/job/164491996395) |
| [XK · I · qwen3.5:4b](xk-i-qwen3-5-4b.txt) | 28 | 7419 | 346 | 12678.0 | 13339 | 355.99 | [947c02b](https://github.com/lehoangnnx/ai-engineering/tree/947c02bf16337b77433dcc14514e79baa5ec9c97/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119843363/job/164492395899) |
| [XK · I · qwen3.5:9b](xk-i-qwen3-5-9b.txt) | 28 | 7419 | 334 | 10546.5 | 11597 | 300.69 | [947c02b](https://github.com/lehoangnnx/ai-engineering/tree/947c02bf16337b77433dcc14514e79baa5ec9c97/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119843363/job/164492396143) |
| [XK · P · 9B / 4B](xk-p-qwen3-5-9b.txt) | 28 | 7755 | 489 | 15336.5 | 15931 | 354.23 | [1756e90](https://github.com/lehoangnnx/ai-engineering/tree/1756e90a039a69ef8cb54ba2c0ba0854f1b8cff5/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53120278241/job/164493731715) |
| [YN · E · qwen3.5:4b](yn-e-qwen3-5-4b.txt) | 28 | 6825 | 442 | 11271.0 | 13796 | 339.5 | [e144fb9](https://github.com/lehoangnnx/ai-engineering/tree/e144fb9be44c34b8b6fcbcc945e5277d65cd979b/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119231206/job/164490473272) |
| [YN · G · qwen3.5:4b](yn-g-qwen3-5-4b.txt) | 28 | 6601 | 439 | 14240.5 | 14815 | 340.81 | [e144fb9](https://github.com/lehoangnnx/ai-engineering/tree/e144fb9be44c34b8b6fcbcc945e5277d65cd979b/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119231206/job/164490473310) |
| [YN · G · qwen3.5:9b](yn-g-qwen3-5-9b.txt) | 28 | 6601 | 433 | 15580.5 | 16390 | 377.04 | [e144fb9](https://github.com/lehoangnnx/ai-engineering/tree/e144fb9be44c34b8b6fcbcc945e5277d65cd979b/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119231206/job/164490472988) |
| [YN · H · qwen3.5:4b](yn-h-qwen3-5-4b.txt) | 28 | 7861 | 760 | 7066.0 | 7319 | 173.39 | [0d9d371](https://github.com/lehoangnnx/ai-engineering/tree/0d9d371fc395ebf48881a2af0ebd614aa9cfccab/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119713878/job/164491996386) |
| [YN · I · qwen3.5:4b](yn-i-qwen3-5-4b.txt) | 28 | 7508 | 348 | 4820.5 | 5026 | 134.43 | [947c02b](https://github.com/lehoangnnx/ai-engineering/tree/947c02bf16337b77433dcc14514e79baa5ec9c97/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119843363/job/164492396102) |
| [ZD · E · qwen3.5:4b](zd-e-qwen3-5-4b.txt) | 28 | 6992 | 443 | 5908.0 | 7274 | 179.72 | [598c02a](https://github.com/lehoangnnx/ai-engineering/tree/598c02a838ca43d9c0f0c0de315d5ee368b887eb/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119325497/job/164490775554) |
| [ZD · G · qwen3.5:4b](zd-g-qwen3-5-4b.txt) | 28 | 6768 | 436 | 6078.5 | 6356 | 145.16 | [598c02a](https://github.com/lehoangnnx/ai-engineering/tree/598c02a838ca43d9c0f0c0de315d5ee368b887eb/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119325497/job/164490775292) |
| [ZD · G · qwen3.5:9b](zd-g-qwen3-5-9b.txt) | 28 | 6768 | 432 | 12433.5 | 13086 | 308.96 | [598c02a](https://github.com/lehoangnnx/ai-engineering/tree/598c02a838ca43d9c0f0c0de315d5ee368b887eb/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119325497/job/164490775619) |
| [ZD · H · qwen3.5:4b](zd-h-qwen3-5-4b.txt) | 28 | 8028 | 737 | 8584.0 | 9343 | 225.91 | [0d9d371](https://github.com/lehoangnnx/ai-engineering/tree/0d9d371fc395ebf48881a2af0ebd614aa9cfccab/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119713878/job/164491996595) |
| [ZD · I · qwen3.5:4b](zd-i-qwen3-5-4b.txt) | 28 | 7561 | 346 | 4941.5 | 5225 | 138.97 | [947c02b](https://github.com/lehoangnnx/ai-engineering/tree/947c02bf16337b77433dcc14514e79baa5ec9c97/live) | [Job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53119843363/job/164492396155) |

Các tệp .txt chỉ giữ những dòng dữ liệu của bài. Dòng SOURCE thêm nguồn gốc và digest image. VERSIONS ghi digest mô hình, STUDY ghi thêm model ticket cho P. Bộ chấm xác nhận cấu trúc, quyết định và điểm số nhất quán. Muốn kiểm tra nguồn gốc, hãy đối chiếu log job.
