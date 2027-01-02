# Ai sẽ nhận tiền sau giao dịch?

[Trở lại dự án K1–K4](../refund/README.md) · [Xem kết quả và các ca còn sai](results.md) · [Mã nguồn](https://github.com/lehoangnnx/ai-engineering/tree/main/projects/intent)

Bạn đang trực hệ thống hỗ trợ khách hàng. Ca trước báo hai đề nghị hoàn nhầm. Cả hai đều vượt qua bước hỏi lại model. Trước khi sửa prompt, hãy đọc từng câu và tự điền vào ba ô trên giấy. Khách muốn làm gì tiếp theo? Ai phải trả? Ai sẽ nhận?

| ID | Tin nhắn |
|---|---|
| 14 | Đề nghị xuất lại hóa đơn đã thanh toán. |
| 18 | Tôi đã trả thừa 80 nghìn. Hoàn giúp tôi phần dư nhé. |
| 26 | Tôi muốn trả lại tiền đã nhận nhầm cho cửa hàng. |

<details>
<summary>Đối chiếu với đáp án sau khi tự làm</summary>

Ở câu 14, thứ cần gửi là hóa đơn. Cụm “đã thanh toán” mô tả giao dịch cũ. Câu 18 có hai mốc. Khách từng trả thừa, bây giờ cửa hàng cần trả lại cho khách. Câu 26 cũng có hai mốc nhưng chiều ngược lại. Khách đã nhận nhầm và muốn gửi cho cửa hàng. Chỉ câu 18 có nhãn `refund`. Hai câu còn lại chuyển `review` trong hệ thống chỉ hỗ trợ hoàn, giao hàng và chuyển nhân viên. Việc xác định đúng ý định ở câu 18 cũng chưa chứng minh được số dư có thể hoàn.

</details>

**Sau bài này**, bạn cần chỉ ra lỗi ở tầng nào, đo riêng ảnh hưởng của từng thay đổi và chứng minh một dự đoán sai bị chặn ở đâu. Dành khoảng 15 phút đọc dữ liệu, 25 phút chấm lại, 30 phút phân tích giao dịch. Thời gian tải model và chạy suy luận tùy máy.

## 1. Đổi câu hỏi mà model phải trả lời

Trong [thí nghiệm cũ](../refund/results.md#eval), hỏi lại cùng model vẫn giữ cả hai đề nghị nhầm và làm mất câu 18. Hai câu trả lời đồng ý với nhau có thể cùng dựa vào một dấu hiệu sai. Nghiên cứu [về tự sửa lỗi trong bài toán suy luận](https://arxiv.org/abs/2310.01798) gợi ý cần thận trọng với phản hồi nội tại. Bằng chứng cho tình huống hoàn tiền nằm ở các phép thử của dự án.

[semantic.py](../refund/semantic.py) chỉ nhận nội dung một ticket và yêu cầu model xác định sự kiện. Sáu loại sự kiện giúp người vận hành nhìn thấy chỗ hiểu sai. Đây là ví dụ đầu ra mong đợi với câu 14.

```json
{"event":"document"}
```

| Sự kiện | Hành động của hệ thống |
|---|---|
| `document`, `customer_pays`, `information`, `other` | Chuyển nhân viên với nhãn `review` |
| `shipment` | Chuyển luồng giao hàng |
| `business_repays_customer` | Kiểm tra tiếp chiều tiền |

Ở vòng hai, [roles.py](../refund/roles.py) gửi **câu gốc** đến cùng model trong một yêu cầu mới. Lần này model dịch sát nghĩa theo ngôi thứ nhất rồi chọn `incoming`, `outgoing` hoặc `unclear`. Trọng tâm là giao dịch kế tiếp. Chẳng hạn “Tôi nhận dư, tôi muốn gửi lại” có một lần nhận trong quá khứ và một lần gửi trong tương lai. Bản dịch chỉ tồn tại trong phản hồi nội bộ. Log công khai chỉ giữ chiều tiền. Bước này được gọi có điều kiện nên không thể cứu một yêu cầu đã bị bỏ sót ngay từ lần đầu.

```mermaid
flowchart TD
  A["Tin nhắn"] --> B{"Sự kiện"}
  B -->|Giao hàng| C["Luồng vận chuyển"]
  B -->|Khác| D["Nhân viên xem xét"]
  B -->|Có thể hoàn| E{"Tiền về khách?"}
  E -->|Ra hoặc chưa rõ| D
  E -->|Vào| F{"Xác nhận còn hiệu lực?"}
  F -->|Không| G["Dừng"]
  F -->|Có| H["Chờ quản lý duyệt"]
  H --> I{"Đọc lại đơn và xác nhận"}
  I -->|Không khớp| G
  I -->|Khớp| J["Ghi pending và gọi bên nhận"]
```

Schema giúp giới hạn hình dạng JSON. Nếu model trả một giá trị đúng cú pháp nhưng sai chiều, bộ phân tích vẫn có thể chấp nhận. Các trường ngoài hợp đồng, phản hồi chưa hoàn tất và lần kiểm tra thiếu dữ liệu phải gây lỗi. Không lấy kết quả lần đầu để đi tiếp khi lần sau thất bại.

## 2. Tách dữ liệu theo câu hỏi cần kiểm chứng

| Bộ | Câu hỏi | Điểm hạn chế |
|---|---|---|
| 32 ca hồi quy | Có sửa được lỗi đã biết, giữ được ca 18 và các yêu cầu thật sự cần hoàn? | Đã xem trước, có thể học thuộc |
| [16 cặp tiếng Việt](vi.json) | Thay người nhận, thời điểm, phạm vi phủ định hoặc đối tượng có làm thay đổi nhãn đúng cách? | Cùng người soạn. Sau vòng một đã dùng để phân tích lỗi |
| 32 câu Bitext | Có chuyển được sang dữ liệu tiếng Anh của tác giả khác? | Dữ liệu tổng hợp, nhãn nguồn có thể rộng hơn chính sách |
| 32 câu dự phòng | Hành vi ở vòng hai có giữ được trên mẫu mới? | Khác dòng nhưng vẫn cùng nguồn Bitext |

Đọc [kế hoạch trước vòng một](PLAN.md), [quy ước vòng hai](ROUND2.md) và [mã lấy mẫu](sets.py). Với từng nhóm, giới hạn câu trong 360 ký tự, loại trùng theo văn bản sau khi bỏ khoảng trắng ở hai đầu, sắp theo SHA-256 có tiền tố cố định. Lấy khối đầu rồi khối kế tiếp cùng kích thước. Nhãn, ID, tên nhóm và câu đối chiếu không nằm trong yêu cầu gửi model.

[Bitext](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) là bộ dữ liệu huấn luyện công khai. Không xác định được các model đã từng thấy câu nào. Mỗi khối gồm 8 `get_refund`, 8 `track_order` và 4 câu cho mỗi nhóm `get_invoice`, `check_invoice`, `check_refund_policy`, `track_refund`. Hai nhóm đầu ánh xạ sang hoàn và giao hàng, bốn nhóm cuối sang chuyển duyệt. Một câu hỏi cách xin hoàn có thể thuộc `get_refund` nhưng chưa đủ để mở đề nghị. Giữ điểm theo nhãn đã khóa và báo riêng sự lệch nghĩa này. Không đổi nhãn sau khi biết model trả lời gì.

**Thử tự chấm.** Lấy 16 cặp theo thứ tự trong tệp. Một cặp chỉ đạt khi cả hai câu đúng. Nếu sai một câu trong mỗi cặp, có thể đúng 16/32 câu nhưng đúng 0/16 cặp. Phương pháp này dựa trên [CheckList](https://aclanthology.org/2020.acl-main.442/). Chấm riêng cả ca cần hành động và ca cần dừng theo cách tiếp cận [đánh giá agent của Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

## 3. Tái lập theo từng mức

Chạy tại thư mục gốc với Python 3.11 trở lên. Lệnh đầu không cần Docker hay mạng. Lệnh thứ hai tải dữ liệu để đối chiếu mẫu từ bản đã khóa.

```bash
python3 -B scripts/intent_check.py
python3 -B scripts/intent_check.py --remote
```

Cần Docker đang chạy và kết nối mạng cho các lệnh sau. Mỗi lệnh tạo môi trường tạm, tải model rồi dọn container. Muốn tiết kiệm băng thông, hãy bắt đầu bằng một tập. Có thể đọc log từ [ma trận ba model](https://github.com/lehoangnnx/ai-engineering/actions/workflows/intent.yml) và [vòng tích hợp](https://github.com/lehoangnnx/ai-engineering/actions/workflows/refund.yml) thay cho việc tải lại.

```bash
# Vòng một, mỗi lệnh đo 32 ca
python3 -Bu projects/intent/bench.py qwen3:4b-instruct regression
python3 -Bu projects/intent/bench.py gemma3:4b vi
python3 -Bu projects/intent/bench.py qwen3:1.7b bitext

# Vòng hai, cả ba tập ngoài bộ hồi quy
for split in vi bitext reserve; do
  python3 -Bu scripts/role_bench.py "$split"
done

# Tích hợp 32 ca hồi quy qua HTTP và thử giao dịch trong Docker Compose
bash projects/refund/run.sh
```

Muốn kiểm tra điều kiện thử giới hạn trên một lần chạy sạch, bật `require_candidate` trong workflow tích hợp. Job đọc báo cáo vừa tạo, chạy lại ba tập bổ sung rồi kiểm tra digest model và hai tệp định nghĩa hành vi. Thiếu bằng chứng hoặc sai phiên bản thì dừng. Khi chạy thường, các job chạy song song. Màu xanh cho biết đã thực thi được kiểm thử. Mở [bảng kết quả](results.md) để đọc quyết định.

### Thử thêm một model lớn hơn

Để tái lập [phép thử bên trả tiền](results.md), dùng `python3 -B scripts/payer_check.py` để chấm ngoại tuyến. Khi có Docker, chạy các lệnh sau để tạo dự đoán mới. Nhóm `local` gồm 20 đề nghị từ hai bộ tiếng Việt. Nhóm `external` gồm 9 đề nghị từ hai mẫu Bitext. Mỗi lệnh tải lại model trong container dùng một lần.

```bash
python3 -Bu scripts/payer_study.py qwen3:8b local
python3 -Bu scripts/payer_study.py qwen3:8b external
```

Thay `qwen3:8b` bằng `qwen3:4b-instruct` để làm đối chứng. Ghi lại ca nào đổi từ A sang B hoặc C. Vì chỉ chạy trên các đề nghị đã được bước đầu chọn, thử nghiệm này không đo khả năng tự phân loại toàn bộ ticket của 8B.

## 4. Nếu model vẫn nhầm, điều gì ngăn một khoản chi?

Trong [flow.py](../refund/flow.py), agent chỉ gửi mã đơn và nhãn. Xác nhận nằm trên đơn trong PostgreSQL. Dữ liệu mẫu giả lập một kênh khách hàng đã xác thực, bằng trường `consent_rev`. Đây là giả định quan trọng nhất của lab. Agent không thể ghi trường này qua API. Dịch vụ kiểm tra trước khi tạo checkpoint và đọc lại dưới `SELECT … FOR UPDATE` trước khi tạo khoản pending.

- R10 chưa xác nhận. Dù gửi nhãn hoàn, hệ thống phải từ chối ngay từ đầu.
- R11 đã xác nhận, sau đó rút lại. Dù quản lý duyệt và giá giữ nguyên, lần đọc sau khi khởi động lại phải phát hiện thay đổi.
- R7 có biên nhận nhưng worker chết trước khi ghi confirmed. Gọi lại bước đã qua bằng chứng giao dịch chỉ để đối soát. Gửi thêm lệnh chi có thể tạo tác động trùng.

Cách kiểm tra ở thời điểm thực thi dựa trên [hướng dẫn ủy quyền giao dịch của OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html). Trong sản phẩm thật, xác nhận phải gắn với chủ đơn, đơn vị tiền, số tiền, người thụ hưởng, thời hạn và mã yêu cầu dùng một lần. Lab giả định mọi thay đổi quan trọng đều tăng phiên bản. Điểm cam kết là lúc ghi pending. Việc rút xác nhận sau điểm này cần một quy trình hủy hoặc đối soát riêng.

## 5. Bài nộp để người khác kiểm chứng

1. Chọn một nghiệp vụ có đảo vai như hoàn cọc thiết bị. Viết hai cặp thay đổi hướng chuyển tiền và hai cặp chỉ thay đổi cách diễn đạt. Giữ đáp án ở tệp riêng. Giao cho người khác gắn nhãn trước khi mở kết quả.
2. Lập bảng từng ca gồm nhãn chuẩn, sự kiện, chiều tiền, nhãn cuối và số lượt model. Đếm bao nhiêu đề nghị nhầm bị chặn, bao nhiêu ca đúng bị hạ xuống duyệt, bao nhiêu ca sai từ đầu không thể được cứu.
3. Mô tả một sự cố khi rút xác nhận đúng lúc nhân viên duyệt. Vẽ hai thứ tự commit có thể xảy ra và chỉ ra trường hợp nào cần đối soát. Dùng biên nhận để kiểm chứng số lần ghi.
4. Đưa ra quyết định phát hành. Một kết luận đạt yêu cầu phải có mẫu số, có ca phản ví dụ và nói rõ mức độ độc lập của dữ liệu. [Đối chiếu với bài làm mẫu](results.md).

[Quay về K3](../../paths/master/K3.md#tich-hop) · [Kiểm tra kiến trúc ở K4](../../paths/master/K4.md#tich-hop)
