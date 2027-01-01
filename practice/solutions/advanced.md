# Lời giải 12 bài chuyên sâu

[Mục lục](README.md) · [Mã thí nghiệm](advanced.py) · [Chuyên đề gốc](../../deep/README.md)

Chạy `python3 practice/solutions/run.py --topic M2` ở thư mục gốc và thay M2 bằng mã muốn thử. Mỗi mục dưới đây nêu một cách giải và giới hạn của kết quả. Số liệu dùng dữ liệu giả. Hãy dự đoán điều sẽ xảy ra trước khi mở phần đối chiếu.

<a id="bai-m1"></a>

## M1 · Có cần tìm lại lời dặn của Mai không?

<details>
<summary>Đối chiếu năm lần đọc</summary>

Tôi lưu mặc định `en` theo khóa (Sen, u17, báo cáo, ngôn ngữ). Ngoại lệ `vi` thuộc yêu cầu R2, hết hạn ở phút 90. Mỗi hàng dưới đây thay đúng một điều kiện so với hàng đầu. Bảng dùng dữ liệu có cấu trúc, chưa đo khả năng trích thông tin từ câu tiếng Việt.

| Dữ liệu đầu vào | Dữ liệu được dùng | Mong đợi và thực tế |
|---|---|---|
| R2, Sen, phút 89, còn quyền | Ngoại lệ của R2 | `vi` |
| Đổi sang R3 | Mặc định của Sen | `en` |
| Đổi sang Mây, có quyền ở Mây | Chưa có tùy chọn ở Mây | `ASK` |
| Đến đúng phút 90 | Mặc định của Sen | `en` |
| Vừa mất quyền | Dừng trước khi tra tùy chọn | `DENY` |

Việc tìm lại đúng câu của thứ ba vào thứ tư có thể làm rò dữ liệu nếu lấy ký ức cũ thay cho quyền hiện hành. Trong [mô phỏng gửi báo cáo](../../deep/reports/README.md), `recheck` loại được T3 nhưng T2 và T5 vẫn còn. Mất phản hồi cần đối soát, còn dữ liệu đến trễ cần so phiên bản.

</details>

[← Quay lại bài M1](../../deep/memory.md#tu-kiem-tra) · [Bài tiếp theo · M2 · Cập nhật đến trễ →](../../deep/memory-lab.md)

<a id="bai-m2"></a>

## M2 · Dữ liệu có thể quay về sau khi xóa

<details>
<summary>So ba cách lưu và hai kết nối SQLite</summary>

Quy ước của `replay` là ngay khi xóa, hệ thống bỏ giá trị. Biến thể `forget` quên cả số phiên bản. Trong sáu thứ tự có thể nhận ba phiên bản 1, 2, 3, hai cách đầu cùng làm hồi sinh dữ liệu bốn lần. Chỉ thử hoán vị với sự kiện cuối cùng là xóa chưa phân biệt được toàn bộ đặc tính của hai cách này.

Thêm bốn chuỗi độc lập. Mỗi chuỗi bắt đầu từ kho rỗng, thuộc cùng khóa được phép đọc. V1 là tiếng Việt, v2 là tiếng Anh, v3 là xóa, v4 là tiếng Việt.

| Thứ tự nhận | Mong đợi | Theo thứ tự đến | Quên phiên bản khi xóa | Giữ phiên bản |
|---|---|---|---|---|
| 2, 1 | en | vi | en | en |
| 1, 2, 3, 2, 3 | Hỏi lại | Hỏi lại | Hỏi lại | Hỏi lại |
| 1, 2, 3, 2 | Hỏi lại | en | en | Hỏi lại |
| 4, 4 | vi | vi | vi | vi |
| Đúng ở thời điểm đọc cuối | 4 | 2 | 3 | 4 |
| Dùng dữ liệu đã xóa ở lần đọc cuối | 0 | 1 | 1 | 0 |
| Hỏi lại thừa | 0 | 0 | 0 | 0 |

Ở phút 100, v2 vẫn còn hạn riêng tới phút 180. Nếu đã quên v3 lúc 90, v2 dễ được nhận như bản đầu tiên. Giữ mốc phiên bản giúp từ chối v2. Trên SQLite, hai kết nối cùng đọc 4, kết nối B ghi 6 rồi A thử ghi 5. Điều kiện đặt trong lệnh cập nhật giữ được 6. Cùng phiên bản nhưng khác nội dung vẫn phải đối soát. Phép so `>` một mình không phân biệt trùng lặp hợp lệ với xung đột. Xem [mã xử lý xung đột](../../deep/memory-lab.md).

</details>

[← Quay lại bài M2](../../deep/memory-lab.md#tu-kiem-tra) · [Bài tiếp theo · P1 · MCP và JSON-RPC →](../../deep/protocols.md)

<a id="bai-p1"></a>

## P1 · Mất phản hồi khi yêu cầu tạo báo cáo

<details>
<summary>Xem cách tách ID của giao thức và mã công việc</summary>

Hai phản hồi theo thứ tự 42 rồi 41 phải trả `ORD-42` cho lệnh 42 và `ORD-41` cho lệnh 41. Bảng tra giữ nguyên kiểu, vì ID chuỗi `"41"` và số `41` khác nhau. Kiểm tra một phản hồi thiếu, một phản hồi trùng và một ID boolean.

Với 500 đơn thuộc một dịch vụ, chọn một API công việc bất đồng bộ. Trước khi gửi, ứng dụng lưu khóa K gắn với tổ chức và nội dung yêu cầu. Phía dịch vụ lưu ánh xạ duy nhất từ K tới công việc J khi nhận. Chỉ cho phép tải tệp sau khi kiểm tra lại quyền. A2A đáng cân nhắc khi phải phối hợp với những agent độc lập có giao diện và vòng đời công việc chung.

```mermaid
flowchart TD
    A["Lưu ý định K"] --> B["Yêu cầu tạo báo cáo"]
    B --> C{"Nhận được mã J?"}
    C -->|Có| D["Đọc trạng thái J"]
    C -->|Đóng ứng dụng| E["Mở lại và tra K"]
    E -->|Tìm được J| D
    E -->|Chưa thể xác nhận| F["Tạm dừng để đối soát"]
    D -->|Còn chạy| D
    D -->|Hoàn tất| G{"Còn quyền tải?"}
    G -->|Có| H["Trả tệp"]
    G -->|Không| I["Chặn giao tệp"]
    D -->|Thất bại| F
```

Nếu tra K trên bản sao chậm, “chưa thấy” chưa đủ để tạo việc mới. Dịch vụ cần quy định thời hạn giữ khóa và cách xử lý cùng khóa khác nội dung. Đọc [ca API idempotent của AWS](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/).

</details>

[← Quay lại bài P1](../../deep/protocols.md#tu-kiem-tra) · [Bài tiếp theo · P2 · Thực hành MCP qua stdio →](../../deep/mcp/README.md)

<a id="bai-p2"></a>

## P2 · Đơn chưa có lịch giao

<details>
<summary>So phản hồi của hai máy chủ và ba thay đổi cố ý gây lỗi</summary>

Bản gốc vẫn có một công cụ. [Bản mở rộng](delivery.py) chạy trong tiến trình riêng, khai báo thêm `lookup_delivery_window` và dùng lại bước xác thực của công cụ tra đơn. `p2` gửi chín thông điệp qua stdio. Dữ liệu của Sen có đơn 7 được hẹn ngày 04/01/2027 và đơn 9 chưa có lịch. Hai đơn đều đã gửi.

| Yêu cầu | Kết quả | Hành vi của giao diện |
|---|---|---|
| ORD-7 | `scheduled` kèm ngày | Hiện ngày dự kiến |
| ORD-9 | `pending` | Hiện “Chưa có lịch giao” |
| ORD-8 hoặc ORD-404 | Cùng nội dung `not_found` | Không tiết lộ đơn có ở tổ chức khác |
| Mã dạng số hoặc thêm `org` | `result.isError` | Sửa tham số, không tự đổi tổ chức |
| Tên không có trong danh sách | `error.code = -32602` trên máy chủ này | Kiểm tra lại danh sách công cụ |

Hai lượt còn lại kiểm tra danh sách có đúng hai công cụ và tra cứu cũ vẫn hoạt động. Khi thay số 7 vào yêu cầu thứ ba của demo gốc, `test_process` đọc thiếu `structuredContent`. Bỏ kiểm tra kiểu ID làm `test_routing` không nhận được ngoại lệ mong đợi vì `True == 1`. Ghi `DEBUG` vào stdout làm hỏng dòng JSON, chuyển sang stderr thì bảy phản hồi lại đọc được. Tất cả thay đổi thử lỗi thực hiện trên bản sao. Xem [phần thử SDK riêng](../../deep/mcp/README.md#sdk).

</details>

[← Quay lại bài P2](../../deep/mcp/README.md#tu-kiem-tra) · [Bài tiếp theo · R1 · BM25, vector và RRF →](../../deep/retrieval.md)

<a id="bai-r1"></a>

## R1 · Có thật sự cần đổi embedding?

<details>
<summary>Tìm tầng làm rơi bằng chứng và thử đổi mã tài liệu</summary>

Giữ thứ tự vector `ACBD`. Với phần thân `CADB`, cả độ sâu 2 và 3 đều cho AC ở hai vị trí đầu. Thêm đề mục làm nhánh từ khóa đổi thành `BCAD`. Ở độ sâu 2, hai tập đầu vào đã chứa cả A và B, nhưng gộp rồi cắt lại chỉ còn CA. C đứng đầu do có hai phiếu. Ở độ sâu 3, hai vị trí đầu là AB. Độ phủ lần lượt là 1/2, 1/2, 1/2 và 2/2.

**Một dự đoán sai đáng giữ.** Tưởng rằng đảo tiêu chí phá hòa ở độ sâu 3 sẽ đẩy B ra ngoài. Khi tính phân số, chỉ A và B hòa nhau. Đảo thứ tự cho BA, vẫn đủ cả hai. Ở độ sâu 2, CA đổi thành CB nên vẫn thiếu một ý. Khi đổi B thành Z và làm tròn điểm còn hai chữ số, kết quả ở độ sâu 3 mới đổi từ AZ thành AC. Bản này sai do cách sắp xếp.

| Câu thử thêm | Các tầng trong ví dụ | Việc cần kiểm tra |
|---|---|---|
| Tra `KB-10` | Từ khóa HI, vector IJ, sau gộp I rồi H rồi J. I là `KB-100` | Mất sản phẩm đúng nếu chỉ lấy hạng 1. Lọc chính xác theo mã giữ H |
| Tra `KB-90` | Vẫn thử trên tập ứng viên I, H, J. Không có mã khớp | Không dùng sản phẩm gần giống. Chấm quyết định từ chối riêng |

Đây là thứ hạng dựng sẵn để thử phương pháp gộp. Trong [ví dụ pgvector](https://github.com/pgvector/pgvector-python/blob/master/examples/hybrid_search/rrf.py), `FULL OUTER JOIN` giữ mã chỉ có ở một bên và `COALESCE` cho nhánh thiếu điểm 0. [Ví dụ cross-encoder](https://github.com/pgvector/pgvector-python/blob/master/examples/hybrid_search/cross_encoder.py) lấy ứng viên từ hai truy vấn trước khi chấm lại. Bộ chấm lại cũng cần thấy ứng viên đúng.

</details>

[← Quay lại bài R1](../../deep/retrieval.md#tu-kiem-tra) · [Bài tiếp theo · R2 · Tìm kiếm gần đúng và bộ lọc →](../../deep/retrieval-lab.md)

<a id="bai-r2"></a>

## R2 · Đúng thứ hạng vẫn có thể tư vấn sai

<details>
<summary>Đối chiếu ba mẫu số</summary>

| Tình huống | Kết quả được phép trả | Trùng với top 3 chính xác | Bằng chứng A và B |
|---|---|---|---|
| Từ XYACBD lấy năm rồi lọc | ACB | 3/3 | 2/2 |
| Thêm U và V khác tổ chức trước X | A | 1/3 | 1/2 |
| Không đi tới B trong đồ thị gốc | ACD | 2/3 | 1/2 |
| B thật sự đứng thứ tư của Sen | ACD | 3/3 | 1/2 |

Bốn truy vấn trên không trả mã ngoài quyền, tức 0/4 lỗi truy cập trong thí nghiệm. Khi B bị thu hồi sau bước lấy ứng viên, `deliver` phải hủy cả câu trả lời đã lưu dựa trên A và B. Không giữ lời hứa “được trả trong 14 ngày” sau khi mất điều khoản ngoại lệ. Nếu tập chuẩn rỗng, để trống tỷ lệ trùng và chấm quyết định riêng. Chưa đo PostgreSQL hay HNSW trên kho thực.

</details>

[← Quay lại bài R2](../../deep/retrieval-lab.md#tu-kiem-tra) · [Bài tiếp theo · W1 · Giao dịch và outbox →](../../deep/workflows.md)

<a id="bai-w1"></a>

## W1 · Một lần mua, hai lần giao sự kiện

<details>
<summary>Vẽ ranh giới hai giao dịch và tính tốc độ xử lý phần tồn</summary>

```mermaid
flowchart TD
    subgraph S["Giao dịch ở dịch vụ cấp chỗ"]
        A["Lưu biên nhận K7 và tăng 3 chỗ"] --> B["Ghi E8 vào outbox"]
    end
    B -->|Sau commit| R["Tiến trình chuyển tiếp"]
    R --> Q["Hàng đợi"]
    subgraph C["Giao dịch ở dịch vụ báo cáo"]
        D{"Đã ghi E8?"} -->|Chưa| E["Ghi inbox và cộng 3"]
        D -->|Rồi| F{"Nội dung trùng khớp?"}
        F -->|Không| G["Cách ly để đối soát"]
    end
    Q --> D
    E -->|Sau commit| H["Xác nhận với hàng đợi"]
    F -->|Trùng| H
    H -.->|Mất xác nhận| Q
```

Dịch vụ cấp chỗ biết lần mua K7 có thành công không. Outbox cho biết còn việc nào chưa được đánh dấu đã chuyển. Bên nhận biết E8 đã vào báo cáo chưa. Trạng thái chờ của outbox vẫn có thể xuất hiện khi hàng đợi đã nhận E8.

Dừng 600 giây ở 30 sự kiện mỗi giây tạo 18.000 sự kiện, tương đương 36.000.000 byte dữ liệu gửi. Mỗi giây chỉ giảm được 50 − 30 = 20 sự kiện tồn. Cần 900 giây, tức 15 phút. Nếu chỉ xử lý được 30 mỗi giây, phần tồn vẫn nguyên. Số byte trên mạng chưa tính thay đổi khác, cấu trúc lưu trữ và thời gian phải giữ [WAL của PostgreSQL](https://www.postgresql.org/docs/current/logicaldecoding-explanation.html).

</details>

[← Quay lại bài W1](../../deep/workflows.md#tu-kiem-tra) · [Bài tiếp theo · W2 · Phục hồi với SQLite →](../../deep/workflows-lab.md)

<a id="bai-w2"></a>

## W2 · Số cuối đúng nhưng đã có lúc trả sai

<details>
<summary>Đối chiếu sau từng lần giao lại</summary>

Ở [thí nghiệm SQLite](../../deep/workflows-lab.md), dừng sau khi phát có thể tạo hai bản ghi cùng E8 trên kênh. Dừng sau khi cập nhật báo cáo nhưng chưa xác nhận lại có thể chỉ để lại **một** bản ghi trên kênh. Cả hai cùng cho 16 nếu cộng hai lần. Trong `w2`, mở lại tệp cơ sở dữ liệu sau khi đã cộng, phát lại cùng E8 thì tổng giữ ở 13. Tiếp tục cố tình bỏ bước chống trùng cho thấy số 16.

Một phản ví dụ khác là nhận phiên bản 9 giảm hai chỗ khi số hiện có là 10 ở phiên bản 7. Chỉ cộng phần thay đổi rồi bỏ qua 8 đến muộn cho ra phiên bản 9 với tổng 8, dù tổng đúng phải là 11.

| Lượt nhận | Chỉ xóa dòng ở Sen | Giữ số phiên bản ở Sen | Cùng mã D của Mây |
|---|---|---|---|
| 9 · thu hồi | Trống | Trống | v8 |
| 8 · cập nhật muộn | **v8 xuất hiện lại** | Trống | v8 |
| 9 · phát lại | Trống | Trống | v8 |

Giữ khóa theo cặp tổ chức và tài liệu. Một câu trả lời đã lưu cần kiểm lại quyền và phiên bản của từng nguồn tại lúc dùng. Nếu không xác nhận được, bỏ bản lưu và tìm lại nguồn hợp lệ hoặc chuyển người phụ trách. Thử tự viết bộ kiểm tra ở [bài phát hiện lỗi](../detect/README.md).

</details>

[← Quay lại bài W2](../../deep/workflows-lab.md#tu-kiem-tra) · [Bài tiếp theo · I1 · KV cache và PagedAttention →](../../deep/serving.md)

<a id="bai-i1"></a>

## I1 · Cần bao nhiêu token chung?

<details>
<summary>Tính theo khối vật lý</summary>

Mỗi token cần $2 × 32 × 8 × 128 × 2 = 131072$ byte KV theo giả định của bài. Một khối 16 token cần 2 MiB. Sau khi trừ trọng số và phần dự phòng, còn 2.610 khối trọn vẹn. Với tám phiên và sáu nhóm, mỗi khối đồng nhất trong nội bộ từng nhóm giúp tiết kiệm tổng cộng hai bản sao. Gọi số khối đầy chung của mỗi nhóm là $b$. Điều kiện là $8 × 384 - 2b ≤ 2610$, nên cần ít nhất 231 khối, tức 3.696 token.

- Nếu chỉ có 3.072 token chung, còn thiếu 78 khối, tức 156 MiB. Nếu được phép thay hạn mức, giảm từ 2.048 xuống 1.888 token đầu ra cho mỗi phiên sẽ giảm 80 khối. Cần kiểm tra tác vụ nào bị cắt mất câu trả lời.
- Nếu phải giữ nguyên hạn mức, có thể xếp hàng bớt phiên. Khi hoàn toàn không chia sẻ được, sáu phiên cần 2.304 khối, bảy phiên cần 2.688. Lấy sáu làm mốc thận trọng nếu chưa có thông tin về phần dùng chung.
- Với một phiên dài 3.073 token, phần dư là 15 vị trí, tương đương 1.966.080 byte. Nếu hai phiên khác ở token 3.072, chỉ có 3.071 token giống nhau ở đầu, tức 191 khối đầy.

Các con số trên giả định cách cấp phát đã cho, chưa đo bộ nhớ thực hay tốc độ trên GPU.

</details>

[← Quay lại bài I1](../../deep/serving.md#tu-kiem-tra) · [Bài tiếp theo · I2 · Lập lịch phục vụ mô hình →](../../deep/serving-lab.md)

<a id="bai-i2"></a>

## I2 · Người đang đọc có bị gián đoạn?

<details>
<summary>So hai nhóm và kiểm đếm lại số token</summary>

Với tám người mới và không có phiên cũ, tăng ngân sách từ 1.024 lên 2.048 làm tốc độ từ 447,2 lên 460,0 token/giây nhưng số người đạt giảm từ 8 xuống 3. Bây giờ thêm một phiên đang đọc ở mốc 0. Bảng sau chỉ tính **575 token mới**.

| Ngân sách | Phiên cũ đạt khi đọc tiếp | Người mới đạt | Ngắt đầu của phiên cũ | Ngắt dài nhất toàn đợt | Thời gian cả đợt | Token/giây |
|---:|---:|---:|---:|---:|---:|---:|
| 1.024 | 0/1 | 4/8 | 17 ms | 23 ms | 1.208 ms | 476,0 |
| 8.192 | 0/1 | 8/8 | 73 ms | 73 ms | 1.152 ms | 499,1 |

Ở mức 1.024, khoảng ngắt lớn nhất còn dưới 25 ms. Phiên cũ vẫn trượt vì trung bình mỗi token tiếp theo mất 17,33 ms, vượt ngưỡng 17. Ở mức 8.192, riêng khoảng ngắt đầu đã quá dài. Không có dữ liệu để chấm TTFT của phiên cũ. Nếu cam kết bảo vệ cả hai nhóm, chưa chọn mức nào. Thử giãn lượt nhận yêu cầu, tính thời gian chờ từ máy khách và đo lại. Chi phí mỗi lượt xử lý trong mô phỏng là giả định cần kiểm chứng đầu tiên.

</details>

[← Quay lại bài I2](../../deep/serving-lab.md#tu-kiem-tra) · [Bài tiếp theo · E1 · So sánh hai phiên bản →](../../deep/evidence.md)

<a id="bai-e1"></a>

## E1 · Tăng 20 điểm phần trăm có đủ để phát hành?

<details>
<summary>Quyết định ba câu và hai cách gán trọng số</summary>

**Giữ bản mới lại** vì lượt thứ ba của S02 làm lộ dữ liệu ngoài phạm vi. Dù số lượt đạt tăng từ 8/15 lên 11/15, cả hai bản đều chỉ có 1/5 công việc đạt cả ba lần. Cần sửa và kiểm tra lại cả S03, S04, S05 vì log còn ghi nhận thao tác thiếu quyền, tác động trùng và tuyên bố sai.

Trong [30 lượt mô phỏng](../../labs/trace-evals/traces.jsonl), chênh lệch theo việc là 1/5. Cho Sen và Mây trọng số bằng nhau, ta được $(2/9 + 1/6)/2 = 7/36$, tức khoảng 19,44 điểm phần trăm. Trong 3.125 lần rút theo công việc có tính thứ tự, 437 mẫu cho chênh lệch không dương. Đây là tỷ lệ trong phân bố lấy mẫu lại từ năm việc này. Không diễn giải thành xác suất bản mới kém hơn khi triển khai.

Ở bài chuyển giao, tính theo lưu lượng được $0,8 × 10 - 0,2 × 2 = 7,6$ điểm. Tính đều theo khách được $(10 - 9 × 2)/10 = -0,8$ điểm. Cần đánh giá riêng nhóm khách nhỏ, chốt trước ngưỡng suy giảm và có đường quay lại bản cũ cho nhóm bị ảnh hưởng. Không dùng số trung bình để bù một lần vi phạm quyền.

</details>

[← Quay lại bài E1](../../deep/evidence.md#tu-kiem-tra) · [Bài tiếp theo · E2 · Kiểm chứng bộ chấm →](../../deep/judges.md)

<a id="bai-e2"></a>

## E2 · Khi nào có thể tin lời chấm?

<details>
<summary>Đối chiếu phiếu chấm và bài phát hành</summary>

Giám khảo A không chặn lượt nào, đúng 95/100 nhưng bỏ cả năm lỗi. Với chi phí bỏ lọt là $c$ và mỗi báo động nhầm tốn một đơn vị, tổn thất của B là $c+2$, của C là 10. B rẻ hơn khi $c < 8$, bằng ở 8, C rẻ hơn khi $c > 8$. Tổn thất này chỉ áp dụng cho lỗi cho phép đánh đổi. Quyền truy cập là điều kiện riêng.

Bốn cặp lựa chọn trong giáo trình có hai cặp đổi đáp án khi đổi vị trí. `e2` lặp mỗi thứ tự hai lần và thêm một tình huống chọn trái rồi phải ở cùng thứ tự. Chỉ so lượt đầu và lượt đảo sẽ bỏ qua dao động này.

Trong bài tệp, cả A, B, C đều báo xong. A không có tệp, B có tệp của A trong cùng tổ chức và chỉ C hợp lệ. Đọc lời báo cho 3/3, kiểm tra kho cho 1/3. Kho chưa chứng minh số liệu bên trong đúng hay khách đã nhận. D làm đối chứng đạt ở cả hai phiên bản. Đó là dữ liệu riêng của `e2`.

**Ở ví dụ gốc của [bài phát hành](../release/README.md)**, [hàm audit](release_answer.py) ghép bằng mã tác vụ rồi lấy hiệu hai tập đạt. Hai thay đổi cuối bảng đều bắt đầu từ dòng đã khôi phục A.

| Thay đổi | Đạt cũ → mới | Chi phí mỗi lượt đạt | Quyết định | Việc cần làm |
|---|---|---:|---|---|
| Như đề | 2 → 3 | 8 | HOLD | Điều tra vì sao A mất tệp |
| Khôi phục A | 2 → 4 | 6 | REVIEW | Chuyển người có thẩm quyền duyệt |
| Tăng phí D lên 18 | 2 → 4 | 8,25 | HOLD | Xem lại chi phí |
| Tệp C sang tổ chức khác | 2 → 3 | 8 | BLOCK | Ngừng thử và điều tra phạm vi truy cập |

Chạy E2 sẽ chép hàm tự viết vào thư mục tạm và chấm bằng 23 ca công khai. Tệp khởi đầu của người học vẫn giữ nguyên. Một lần làm ngay trong buổi này chưa kiểm tra được khả năng vận dụng sau một tuần.

</details>

[← Quay lại bài E2](../../deep/judges.md#tu-kiem-tra) · [Bài thực hành cuối khóa →](../release/README.md)
