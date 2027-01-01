# W1 · Khi agent đã cấp đủ chỗ nhưng báo cáo vẫn sai

**35/40** · [← R2](retrieval-lab.md) · [Mục lục](../practice/map.md#chang-6) · [W2 →](workflows-lab.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Đã tạo báo giá, tại sao khách chưa nhận?](#bao-gia)

**Thời lượng gợi ý 60 phút.** Bạn cần biết giao dịch SQL, khóa duy nhất và cách xử lý khi gọi API bị mất phản hồi. Học xong, bạn sẽ chỉ ra được chỗ có thể mất sự kiện, chỗ có thể nhận trùng và bằng chứng cần có trước khi agent báo hoàn tất.

Trong [bài cấp chỗ SaaS](../labs/durable-agent/README.md), một nhóm có 10 chỗ, mua thêm 3 và nhận đúng một biên nhận. Bây giờ ta thêm một dịch vụ lập báo cáo cho bộ phận vận hành. Dịch vụ này cũng bắt đầu ở 10. Mỗi lần mua thành công, nó nhận một sự kiện rồi cộng số chỗ đã mua vào bảng báo cáo.

Cuối ngày, quản trị viên thấy 13 chỗ trên màn hình cấp quyền và **16 chỗ trên báo cáo**. Nếu bạn cho agent gọi lại lệnh mua, lỗi nào sẽ được sửa?

<details>
<summary>Khoanh vùng trước khi sửa</summary>

Chưa có căn cứ để mua lại. Hãy so biên nhận ở dịch vụ cấp chỗ, mã sự kiện đã phát và các lần cập nhật báo cáo. Một giao dịch mua thành công duy nhất vẫn có thể sinh ra hai lần giao cùng một sự kiện. Cũng có thể dịch vụ nguồn đã phát hai mã khác nhau cho cùng lần mua. Hai lỗi này cần hai cách sửa khác nhau.

</details>

## 1. Theo dấu một lần mua qua ba hệ thống

Giả sử mã nhóm chỉ có ý nghĩa bên trong từng tổ chức. Theo hợp đồng của ví dụ này, mỗi lần mua thành công sinh đúng một sự kiện `SeatsAdded`. Trước khi gọi dịch vụ, ứng dụng đã kiểm tra quyền, giá và phê duyệt theo A5.

| Dữ kiện | Ví dụ | Điều cần giữ khi thử lại |
|---|---|---|
| Khóa của yêu cầu mua | `sen/K7` | Cùng một ý định giữ cùng khóa. Nếu đổi số lượng mà giữ khóa, dịch vụ từ chối |
| Mã sự kiện | `sen/E8` | Gửi lại cùng sự kiện phải giữ nguyên mã lẫn nội dung |
| Khóa phân nhóm | `sen/TEAM-1` | Hai lần mua khác nhau cho cùng nhóm có chung khóa này |
| Phiên bản của nhóm | `8` | Ở đây mỗi thay đổi số chỗ tăng đúng một phiên bản. Phiên bản trước là 7 |
| Vị trí lưu trên kênh truyền | Phân vùng 2, vị trí 41 | Hai bản sao của E8 có thể nằm ở hai vị trí khác nhau |

**Tại sao tách mã yêu cầu khỏi mã sự kiện?** Nếu sau này cùng lần mua còn phát thêm sự kiện về hóa đơn, cả hai có thể mang cùng mã yêu cầu để truy vết. Mỗi sự kiện vẫn cần danh tính riêng. Hệ thống nguồn có thể đặt ràng buộc duy nhất theo tổ chức, yêu cầu và loại sự kiện nếu nghiệp vụ quy định mỗi loại chỉ xuất hiện một lần cho mỗi yêu cầu.

### Thử chọn nhầm khóa

Khách mua thêm 3 chỗ hai lần, với hai phê duyệt độc lập. Kênh truyền giao lại bản sao của lần mua thứ nhất. Dự đoán kết quả nếu báo cáo loại trùng theo vị trí trên kênh, theo nhóm hoặc theo mã sự kiện. Lưu đoạn sau thành `keys.py` và chạy `python3 keys.py`.

```python
# Một tổ chức, một nhóm, một phân vùng và một bên lập báo cáo.
rows = [
    # position, team, event_id, delta
    (41, "TEAM-1", "E8", 3),
    (42, "TEAM-1", "E8", 3),
    (43, "TEAM-1", "E9", 3),
]

def seats(key):
    seen = set()
    total = 10
    for row in rows:
        if row[key] not in seen:
            seen.add(row[key])
            total += row[3]
    return total

observed = [seats(i) for i in range(3)]
print(observed)
assert observed == [19, 13, 16]
```

<details>
<summary>Vì sao cùng con số 16 lúc đầu là sai, bây giờ lại đúng?</summary>

Ở đầu bài chỉ có một lần mua. Trong đoạn mã có hai lần mua hợp lệ nên số đúng là 10 + 3 + 3 = 16. Dùng vị trí trên kênh sẽ tính cả ba lượt. Dùng mã nhóm sẽ bỏ luôn lần mua thứ hai. Mã sự kiện cho kết quả đúng nhờ giả định mỗi lần mua phát đúng một mã và bản sao giữ nguyên mã. Biến `seen` trong RAM sẽ mất khi tiến trình dừng.

</details>

## 2. Phía gửi làm thế nào để không quên sự kiện?

Nếu ghi giao dịch mua rồi mới gửi sự kiện, tiến trình có thể dừng giữa hai việc. Nếu gửi trước, hệ thống có thể báo đã cấp chỗ cho một giao dịch sau đó bị hủy. Đây là bài toán **ghi vào hai hệ thống độc lập** (*dual write*).

Với **transactional outbox**, dịch vụ cấp chỗ ghi thay đổi, biên nhận và sự kiện cần gửi vào cùng một giao dịch cục bộ. Khi giao dịch được xác nhận (*commit*), cả ba cùng có hiệu lực. Nếu giao dịch bị hủy (*rollback*), nhóm vẫn có 10 chỗ và không phát sinh biên nhận hay sự kiện mới. Một tiến trình chuyển tiếp (*relay*) đọc sự kiện đã lưu và chuyển cho hệ thống trung gian (*broker*). [AWS mô tả cách tổ chức này và nguy cơ giao trùng](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).

```mermaid
sequenceDiagram
    participant S as Dịch vụ cấp chỗ
    participant R as Tiến trình chuyển tiếp
    participant B as Kênh sự kiện
    participant C as Dịch vụ báo cáo
    S->>S: Ghi 13 chỗ, biên nhận và E8 cùng giao dịch
    R->>S: Đọc E8 chưa gửi
    R->>B: Gửi E8
    B-->>R: Đã tiếp nhận
    Note over R,B: Tiến trình dừng trước khi đánh dấu đã gửi
    B->>C: Giao E8
    C->>C: Lưu E8 và cập nhật báo cáo lên 13
    R->>S: Khởi động lại và đọc thấy E8
    R->>B: Gửi lại E8
    B-->>R: Đã tiếp nhận
    R->>S: Đánh dấu đã gửi
    B->>C: Giao E8 lần nữa
    C->>C: Đã xử lý E8 nên giữ nguyên 13
```

Nếu đánh dấu “đã gửi” trước khi thực sự chuyển sự kiện thì sao? Nếu tiến trình dừng ngay sau khi đánh dấu, lần quét sau sẽ bỏ sót E8. Lựa chọn trong bài là chấp nhận khả năng giao lặp và xử lý trùng ở phía nhận.

Giao dịch nguồn chỉ bảo đảm sự kiện đã được lưu cùng thay đổi. Để sự kiện cuối cùng đến nơi, cần giữ dữ liệu đủ lâu, có người hoặc tiến trình xử lý lỗi, cho phép gửi lại và bảo đảm phía nhận có thể tiếp tục hoạt động. Hãy theo dõi **thời gian chờ của sự kiện cũ nhất chưa gửi**, vì chỉ một sự kiện bị kẹt cũng đủ làm sai báo cáo của một khách hàng.

## 3. Phía nhận cần ghi hai thứ cùng lúc

Dịch vụ báo cáo lưu sổ sự kiện đã xử lý, thường gọi là **inbox**. Nếu nhiều chức năng dùng chung một sổ, khóa có thể là bộ `(consumer, tenant, event_id)`. Ở đây `consumer` là tên chức năng ổn định như `seat_report`, không dùng tên máy hoặc mã tiến trình tạm thời. Một chức năng khác như tổng hợp hóa đơn vẫn phải nhận được E8.

Trong cùng một giao dịch tại kho báo cáo, áp dụng [mẫu Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html).

1. Thử ghi mã sự kiện cùng các trường nghiệp vụ cần đối chiếu. Dùng ràng buộc duy nhất trong cơ sở dữ liệu để hai tiến trình không cùng giành quyền xử lý.
2. Nếu đây là lần đầu, cập nhật báo cáo. Nếu mã đã có, so nội dung. Cùng mã nhưng khác nhóm hoặc số chỗ là xung đột cần điều tra.
3. Xác nhận giao dịch rồi mới báo lại rằng đã xử lý. Nếu tiến trình dừng ở giữa hai bước này, lần giao sau vẫn thấy mã đã ghi.

Hãy dự đoán hai cách hỏng nếu tách giao dịch. Lưu mã trước rồi dừng sẽ làm lần sau bỏ qua một việc chưa thực hiện. Cộng chỗ trước rồi dừng sẽ làm lần sau cộng tiếp. Cả hai trường hợp đều có thể xảy ra dù bảng lưu mã có khóa duy nhất.

### Ranh giới của lời hứa “đúng một lần”

Giả sử dịch vụ nguồn đặt mã đúng, phía nhận giữ sổ đủ lâu, sự kiện cuối cùng được giao và một lần xử lý hợp lệ hoàn tất. Khi đó mỗi sự kiện chỉ làm tăng số chỗ **một lần trong kho báo cáo**. Nếu phía nhận còn gọi nhà cung cấp email, giao dịch cục bộ không thể tự thu hồi email đã gửi. Cần thêm cơ chế lưu yêu cầu gửi, khóa chống trùng hoặc cách tra biên nhận tại nhà cung cấp. Nếu thiếu bằng chứng, báo trạng thái chưa xác định.

[Thiết kế của Apache Kafka](https://kafka.apache.org/43/design/design/) phân biệt luồng đọc, xử lý và ghi trở lại Kafka với luồng ghi ra hệ thống ngoài. Trong luồng thứ nhất, có thể ghi kết quả và vị trí đọc trong cùng giao dịch Kafka. Bên đọc kết quả dùng `read_committed` để chỉ thấy dữ liệu giao dịch đã được xác nhận. Trong luồng thứ hai, phải phối hợp với kho đích. Chỉ bật tính năng chống gửi trùng ở bên phát thông điệp chưa bảo vệ được câu lệnh cộng số chỗ trong SQL.

## 4. Agent chạy lại từ đâu?

| Thành phần | Khi khôi phục | Việc người viết ứng dụng phải làm |
|---|---|---|
| [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/interrupts) | Khi tiếp tục sau `interrupt()`, nút chứa điểm dừng chạy lại từ đầu | Tách bước xin duyệt khỏi lệnh ghi. Duy trì khóa ổn định cho thao tác có thể chạy lại |
| [LangGraph Functional API](https://docs.langchain.com/oss/python/langgraph/functional-api) | Hàm đầu vào chạy lại, có thể dùng kết quả tác vụ đã lưu | Đặt thao tác không tất định vào tác vụ. Vẫn dự phòng lúc dịch vụ ngoài đã ghi nhưng kết quả tác vụ chưa kịp lưu |
| [Temporal Workflow](https://docs.temporal.io/workflow-definition) và [Activity](https://docs.temporal.io/activity-definition) | Workflow có thể tái dựng tiến độ theo lịch sử. Activity có thể được thử lại | Giữ luồng điều phối tương thích với lịch sử. Đưa lệnh thay đổi bên ngoài vào Activity và truyền cùng khóa nghiệp vụ qua các lần thử |

Một lần chạy lại của bộ điều phối, một lần gọi lại API và một lượt giao lại sự kiện là ba hiện tượng riêng. Dịch vụ cấp chỗ là nơi xác nhận lần mua có thành công hay không. Nếu dịch vụ đã trả lại biên nhận cho yêu cầu K7 nhưng báo cáo còn ở phiên bản 7, agent có thể trả lời *“Nhóm đã có 13 chỗ. Báo cáo vẫn ở phiên bản cũ, mình chưa xác nhận được số liệu mới trên báo cáo.”* Đừng gửi thêm một lệnh mua để sửa độ trễ của báo cáo.

## 5. Chọn cách chuyển sự kiện dựa trên hạ tầng sẵn có

**Quét bảng định kỳ.** Tiến trình chọn các dòng chưa gửi, gửi đi rồi cập nhật trạng thái. Cách này phù hợp với bài thực hành vì có thể xem trực tiếp từng dòng. Khi có nhiều tiến trình, cần quy tắc nhận việc và thu hồi việc bị bỏ dở. Khóa một dòng trong lúc chọn việc không ngăn được trường hợp kênh đã nhận sự kiện nhưng tiến trình chưa đánh dấu xong.

**Đọc nhật ký thay đổi.** CDC (*change data capture*) theo dõi các thay đổi đã ghi. Với PostgreSQL, một cách làm là giải mã nhật ký ghi trước (*write-ahead log*, WAL). [Tài liệu PostgreSQL về logical decoding](https://www.postgresql.org/docs/current/logicaldecoding-explanation.html) giải thích vị trí đọc có thể lùi sau sự cố và làm phát lại một số thay đổi. Nếu bên đọc tụt lại, cơ chế giữ dữ liệu để đọc tiếp cũng có thể khiến WAL chiếm thêm dung lượng.

- [Ví dụ mã nguồn của Debezium](https://github.com/debezium/debezium-examples/blob/main/outbox/README.md) dùng dịch vụ nhận đơn và dịch vụ giao hàng. Lần theo `order-service`, bảng `inventory.outboxevent`, thông điệp Kafka và `shipment-service`. Theo [cấu hình mặc định của Outbox Event Router](https://github.com/debezium/debezium/blob/main/documentation/modules/ROOT/pages/transformations/outbox-event-router.adoc), `id` của sự kiện nằm ở phần đầu thông điệp, còn `aggregateid` dùng làm khóa của thông điệp. Hãy tìm trường tương ứng với E8 và trường tương ứng với nhóm. Khi tự cài đặt, kiểm tra cả cách chọn phân vùng. Gửi cùng khóa vào một phân vùng giúp giữ thứ tự đã ghi trên phân vùng đó. Nếu hai tiến trình chuyển tiếp đã gửi phiên bản 9 trước phiên bản 8, kênh truyền không tự sửa được thứ tự nghiệp vụ.
- [SeatGeek](https://chairnerd.seatgeek.com/transactional-outbox-pattern/) mô tả một biến thể ghi thông điệp trực tiếp vào WAL của PostgreSQL bằng `pg_logical_emit_message()` trong giao dịch. Nhóm dùng Debezium trên Kafka Connect, tự viết bước chuyển đổi để phù hợp với hệ thống quản lý lược đồ và phát tín hiệu định kỳ để theo dõi tiến độ. Bài học ở đây là phải phân biệt “không có đơn mới” với “bộ đọc đã ngừng hoạt động”.
- [Clear Street](https://www.clearstreet.io/news/blog/transactional-outboxes) chỉ ra vấn đề khi truyền thẳng mô hình lưu trữ nội bộ cho dịch vụ khác. Hãy so việc phát cả dòng trong bảng nhóm với việc chỉ phát sự kiện `SeatsAdded` đã định nghĩa rõ các trường cần dùng. Đổi tên cột nội bộ sẽ ảnh hưởng tới những bên nào?

### Hai sự cố cùng làm báo cáo lệch ba chỗ

| Dữ liệu lúc kiểm tra | Giả thuyết phù hợp | Việc nên làm trước |
|---|---|---|
| Một biên nhận mua, một mã E8, hai lần xử lý E8 | Hàng đợi giao lại hoặc tiến trình chuyển tiếp phát lại | Đối chiếu vị trí thông điệp trong hàng đợi và dấu đã xử lý ở bên nhận |
| Một biên nhận mua, hai mã E8 và E9 cùng trỏ đến lần mua đó | Nguồn đã tạo hai sự kiện cho cùng một lần mua | Xem quy tắc duy nhất của cặp mã mua và loại sự kiện ở nguồn |
| Hai biên nhận khác nhau cho một ý định mua | Ứng dụng tạo khóa mới khi gửi lại | Dừng ghi thêm, đối chiếu lịch sử yêu cầu với dịch vụ cấp chỗ |

[Hướng dẫn outbox của AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) nêu khả năng phát trùng và cách theo dõi thông điệp đã xử lý. Điều kiện “một sự kiện cho một lần mua” thuộc hợp đồng của bài. Nếu một lần mua được phép giao thành nhiều đợt, khóa theo mã mua đơn thuần sẽ chặn nhầm đợt tiếp theo. Hãy đề xuất khóa có mã đợt rồi thử hai lần giao lại đợt đầu và một lần giao đợt hai.

### Bài tính cho buổi trực vận hành

Bộ đọc dừng 10 phút. Nguồn phát đều 30 sự kiện/giây. Khi chạy lại, phía nhận xử lý thành công 50 sự kiện/giây và nguồn vẫn tiếp tục phát. Mỗi sự kiện chiếm trung bình 2.000 byte trong dữ liệu gửi đi. Tính số việc tồn, số byte dữ liệu tương ứng và thời gian tối thiểu để bắt kịp theo mô hình này. Có thể dùng kết quả đó để cấp ổ đĩa cho WAL không?

<details>
<summary>Đáp án và các giả định cần kiểm chứng</summary>

Có 30 × 600 = 18.000 sự kiện, tương đương 36 triệu byte, khoảng 36 MB thập phân. Tốc độ giảm việc tồn là 50 − 30 = 20 sự kiện/giây. Cần 900 giây, tức 15 phút, nếu không có thêm lỗi và tốc độ xử lý giữ nguyên. Ở mức 30 sự kiện/giây, hàng đợi không ngắn lại.

WAL còn chứa thay đổi từ giao dịch khác cùng nhiều thông tin phục vụ lưu trữ. Muốn ước tính dung lượng cần đo tốc độ phát sinh WAL thực tế, khoảng trễ của bộ đọc và chính sách giữ dữ liệu. Số byte trong thông điệp không đủ cho phép tính đó.

</details>

**Trước khi sang bài sau**, hãy ghi riêng ba câu trả lời. Ai có thể xác nhận đã cấp chỗ? Ai biết sự kiện còn chờ gửi? Ai biết báo cáo đã cộng chỗ? Trong [bài thực hành SQLite](workflows-lab.md), bạn sẽ lần lượt làm hỏng từng bước để kiểm tra câu trả lời của mình.

<a id="bao-gia"></a>

## Báo giá B2B · Đã tạo báo giá, tại sao khách chưa nhận?

Database đã có Q17, ứng dụng chết trước khi đưa việc gửi vào hàng đợi. Đội hỗ trợ tìm thấy báo giá và đánh dấu “đã gửi”.

**Bạn sẽ xử lý thế nào?** Vẽ lại giao dịch với outbox. Chỉ ra hai thời điểm chương trình có thể chết và trạng thái có thể khẳng định tại mỗi thời điểm.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Ghi báo giá và ý định gửi trong cùng giao dịch. Trước commit, cả hai biến mất nếu rollback. Sau commit, trạng thái `pending` chỉ khẳng định còn việc cần xử lý. Worker chuyển tiếp có thể chết sau khi phía ngoài nhận nhưng trước khi đánh dấu. Phải đối soát bằng khóa ổn định hoặc tra cứu biên nhận. Không dùng số dòng báo giá để báo cáo tỷ lệ khách đã nhận.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống W2 →](workflows-lab.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Thay đổi đơn hàng đã commit. Tiến trình dừng trước khi gửi sự kiện. Nếu đã lưu dòng outbox trong cùng giao dịch, làm sao biết còn gì cần gửi?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Đọc các dòng outbox chưa được xác nhận.** Chúng tồn tại cùng thay đổi đơn hàng. Cần tính đến khả năng một sự kiện được gửi nhiều lần.

</details>

**Bài tự làm** · Vẽ ranh giới giao dịch của bên gửi và bên nhận.

[Đối chiếu bài W1 và xem các ca kiểm tra](../practice/solutions/advanced.md#bai-w1)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic W1 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic W1`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done W1`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Liên quan** · [Bài 12 · Dịch vụ](../lessons/12-services.md) · [A5 · Phục hồi](../agents/05-durability.md)

[Sáu cặp bài chuyên sâu](README.md)

</details>

---

W2 cho bạn dừng tiến trình ở từng thời điểm để kiểm tra giả định đó.

**[Bài tiếp theo · W2 · Phục hồi với SQLite →](workflows-lab.md)**

[← R2](retrieval-lab.md) · [Mục lục](../practice/map.md#chang-6) · [Thuật ngữ](../reference/glossary.md) · **35/40**
