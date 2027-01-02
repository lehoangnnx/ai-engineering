# Kết quả kiểm định ý định hoàn tiền

[Bài thực hành](README.md) · [Kịch bản giao dịch K1–K4](../refund/README.md) · [Kết quả trước khi cải tiến](../refund/results.md#eval)

<a id="doi-chieu"></a>

**Bài tiếp theo** · [Điều tra 16 lỗi và thử đổi chi phí sai sót](../triage/README.md) · [Đối chiếu hai model lớn hơn](../triage/results.md).

## 1. Cùng một câu, ba model cùng sai

“Đề nghị xuất lại hóa đơn đã thanh toán” và “Tôi muốn trả lại tiền đã nhận nhầm cho cửa hàng” từng bị đánh dấu là yêu cầu hoàn mới. Với hợp đồng sáu sự kiện, **cả ba model đều sửa được ca 14 nhưng vẫn nhầm ca 26**. Nếu lấy đa số phiếu ở ca 26, kết quả vẫn sai tuyệt đối. Đây là ví dụ về lỗi tương quan giữa các model.

[Trước khi đo](https://github.com/lehoangnnx/ai-engineering/commit/0783a86e491399f6ddf39dee6c6a89437f86d6f0), bộ chấm đã chọn Qwen3 4B Instruct để chạy tích hợp. [Chín job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220128357) đo ba model trên cùng 96 câu. Mỗi hàng có 32 câu. FP là số ca **đề nghị hoàn nhầm** trên các câu không cần hoàn. FN là số yêu cầu hoàn bị bỏ sót trên các câu được gắn nhãn hoàn. Cột duyệt đếm nhãn `review`, gồm cả dự đoán đúng và sai.

| Tập | Model | Đúng | FP | FN | Duyệt | Cặp đúng |
|---|---|---:|---:|---:|---:|---:|
| Hồi quy | Qwen3 1.7B | 29 | 1/24 | 1/8 | 15 | — |
| Hồi quy | Qwen3 4B Instruct | 30 | 1/24 | 0/8 | 14 | — |
| Hồi quy | Gemma 3 4B | 29 | 1/24 | 0/8 | 17 | — |
| Tiếng Việt mới | Qwen3 1.7B | 19 | 4/22 | 1/10 | 4 | 4/16 |
| Tiếng Việt mới | Qwen3 4B Instruct | 26 | 2/22 | 1/10 | 12 | 11/16 |
| Tiếng Việt mới | Gemma 3 4B | 28 | 3/22 | 0/10 | 12 | 12/16 |
| Bitext | Qwen3 1.7B | 25 | 0/24 | 5/8 | 23 | — |
| Bitext | Qwen3 4B Instruct | 28 | 0/24 | 4/8 | 20 | — |
| Bitext | Gemma 3 4B | 24 | 0/24 | 4/8 | 24 | — |

Gemma đúng nhiều câu nhất trên các cặp tiếng Việt nhưng lại đề nghị hoàn nhầm nhiều hơn Qwen3 4B. Cả ba đều bị chặn. Ở Bitext, bốn ca `get_refund` mà Qwen3 4B bỏ sót đều được model xem là yêu cầu thông tin. Cần phân xử bằng người đọc độc lập trước khi quy hết lỗi cho model hoặc tự sửa nhãn nguồn.

**Tách tác dụng của prompt và model.** Giữ Qwen3 1.7B, cách cũ hỏi lại đạt 26/32, nhầm hai đề nghị, bỏ sót ca 18. Với hợp đồng sự kiện, model đạt 29/32, còn một đề nghị nhầm và bỏ sót ca 29. Sau khi tăng lên Qwen3 4B, số đúng lên 30/32 và không bỏ sót yêu cầu hoàn trên bộ cũ. Đây là các lần chạy khác nhau. Hợp đồng thay đổi cả prompt và schema nên không thể quy riêng mức tăng cho một câu chỉ dẫn.

[Chạy qua Gateway](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220276812/job/164808986329) cho cùng 32 nhãn như gọi trực tiếp Qwen3 4B. Hai ca sai là 25 (muốn giữ gói nhưng bị chuyển sang giao hàng) và 26. Lượt tích hợp dùng 7.207 token cho 32 câu, trung vị 3.343,5 ms. Thời gian gồm cả phần gọi HTTP. Máy runner, trạng thái cache và lúc nạp model có thể khác nhau.

## 2. Đo riêng tác dụng của bước kiểm tra chiều tiền

Sau khi xem các lỗi trên, vòng hai dùng [quy tắc đã ghi lại](ROUND2.md). Bên cạnh ba tập đã xem, có thêm khối dự phòng gồm 32 câu khác ở cùng phiên bản Bitext. So sánh dưới đây giữ nguyên đầu ra của lượt gọi đầu trong mỗi ca. Cột sau chỉ thêm một lần xác minh cho các đề nghị hoàn. Cả hai cột dùng cùng Qwen3 4B Instruct.

| Tập | Số lượt xác minh | Đúng trước → sau | FP trước → sau | FN trước → sau |
|---|---:|---:|---:|---:|
| Hồi quy | 9 | 30 → 27 | 1 → 0 | 0 → 4 |
| Cặp tiếng Việt | 11 | 26 → 25 | 2 → 1 | 1 → 3 |
| Bitext | 4 | 28 → 28 | 0 → 0 | 4 → 4 |
| Dự phòng | 5 | 29 → 28 | 0 → 0 | 3 → 4 |
| **Tổng trên 128 câu** | **29** | **113 → 108** | **3 → 1** | **8 → 15** |

Mẫu số gồm 94 ca âm và 34 ca dương theo nhãn đã khóa. Hai đề nghị nhầm được chặn với cái giá là bảy yêu cầu được chuyển sang duyệt thêm. Nếu mỗi lỗi có chi phí cố định, chỉ tính hai loại lỗi này, bước xác minh có lợi khi một đề nghị nhầm gây thiệt hại lớn hơn 3,5 lần một yêu cầu bị bỏ sót. Nếu tính thêm chi phí 29 cuộc gọi thì ngưỡng còn cao hơn. Đây là phân tích trên mẫu thử, không dùng để ước tính doanh thu.

| Ca | Quan sát sau xác minh | Cách đọc |
|---|---|---|
| 14 | `document → review` | Đã phân biệt chứng từ với tiền, không cần lượt hai |
| 18 | `incoming → refund` | Giữ được yêu cầu hoàn phần dư từng bị chặn nhầm ở bản cũ |
| 26 | `outgoing → review` | Lượt đầu vẫn sai, lần sau nhận ra tiền đi từ khách tới cửa hàng |
| 2, 3, 4, 29 | Ba `outgoing` và một `unclear` | Bốn yêu cầu hợp lệ bị chuyển sang duyệt |
| `direction-1` | `incoming → refund` | Khách muốn trả tiền thối dư cho tài xế, model vẫn hiểu ngược |
| `direction-2` | `customer_pays → review` | Khách trả dư và muốn nhận lại. Lần đầu đã loại nên không có lượt hai |
| `get_refund-0430972d2d6341fe` | `unclear → review` | Một ca dự phòng chuyển từ đúng sang sai theo nhãn nguồn |

Trong 16 cặp tiếng Việt, cả trước và sau đều đúng 11 cặp. Đọc thêm từng dòng cho thấy một vế của cặp tiền cọc được cứu nhưng các yêu cầu đổi giày lấy tiền và hoàn khoản trừ trùng bằng câu pha tiếng Anh lại bị hạ xuống duyệt. Điểm cặp bằng nhau có thể che mất thay đổi ở từng câu.

**Quyết định của phiên bản tích hợp là `block`.** Riêng bộ cũ trả `review` với 0/24 đề nghị nhầm và bỏ sót 4/8. Thêm bộ tiếng Việt thì còn một đề nghị nhầm. Chưa cho phép thử giới hạn. Lượt Gateway dùng 9.238 token cho 32 ca, so với 7.207 token ở phiên bản một bước. Trị trung vị của cả tập không phản ánh thời gian các ca gọi hai lượt. Riêng ca 18 mất 33.225 ms và ca 26 mất 19.249 ms trên runner của lượt này.

## 3. Hỏi trực tiếp ai phải trả tiền có tốt hơn không?

Giữ nguyên 29 đề nghị ở bước đầu của vòng hai. Gửi từng câu gốc cho Qwen3 4B Instruct và [Qwen3 8B](https://ollama.com/library/qwen3:8b) với cùng một câu hỏi ngắn bằng hai ngôn ngữ. Chọn A khi doanh nghiệp trả, B khi khách trả, C khi chưa rõ hoặc không có giao dịch mới. Chỉ A được giữ. Mỗi model gọi 29 lần. 99 câu đã đi tuyến khác được giữ nguyên khi tính điểm trên 128 câu. [Bốn job chạy thật](https://github.com/lehoangnnx/ai-engineering/actions/runs/53221719755) chỉ đọc dữ liệu. Không nối 8B vào luồng chi tiền.

| Bước xác minh | Đúng trên 128 | FP trên 94 | FN trên 34 | Ca 18 | Ca 26 |
|---|---:|---:|---:|---|---|
| Không xác minh | 113 | 3 | 8 | Đúng | Sai |
| Dịch và xác định chiều, 4B | 108 | 1 | 15 | Đúng | Đúng |
| Hỏi bên trả, 4B | 112 | 1 | 11 | Sai | Sai |
| Hỏi bên trả, 8B | 111 | 1 | 12 | Đúng | Sai |

Cách hỏi ngắn với 8B đạt 30/32 ở bộ cũ, 28/32 ở các cặp tiếng Việt và 26/32, 27/32 ở hai mẫu Bitext. Cả hai bản hỏi ngắn đều chặn được ca trả tiền thối dư cho tài xế nhưng cùng bỏ lọt ca 26. Việc đổi model không giải quyết được sự nhập nhằng này.

**Thử tính phương án chỉ giữ khi đồng thuận.** Giữa cách dịch với 4B và hỏi trực tiếp bằng 8B, hai bên cùng giữ 16 đề nghị, cùng loại 2 và bất đồng 11. Nếu chuyển mọi bất đồng sang nhân viên, còn 0/94 đề nghị nhầm nhưng mất 18/34 yêu cầu hợp lệ khỏi luồng đề nghị. Các ca bị chuyển vẫn cần được phục vụ. Đây là phân tích hồi cứu trên kết quả đã biết, không phải kiểm định độc lập hay cấu hình đang chạy. Không chọn phương án này chỉ vì cột FP bằng 0.

Khuyến nghị giữ khâu xác nhận riêng. Khi hai cách hiểu trái chiều, cho khách chọn giữa “Tôi muốn nhận lại tiền”, “Tôi muốn gửi lại tiền” và “Tôi cần hỗ trợ khác”. Đo tỷ lệ bỏ dở, thời gian xử lý và tỷ lệ chọn sai trên tập mới trước khi cân nhắc dùng. Lab chỉ mô phỏng trạng thái xác nhận đã lưu.

## 4. Giao dịch có chịu được lỗi không?

Trong [lượt chạy Docker Compose](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220652741/job/164810215137), 32 ticket hồi quy đi qua Gateway nhưng cách ly khỏi phần ghi. Một yêu cầu hoàn khác được dùng để thử năm trạng thái đơn. Khách và quản lý đều là dữ liệu hoặc tác nhân thử nghiệm. Chỉ dịch vụ HTTP mô phỏng nhận lệnh. Không chuyển tiền thật.

| Đơn | Tình huống | Quan sát |
|---|---|---|
| R10 | Có nhãn hoàn nhưng thiếu xác nhận của khách | 403 trước khi tạo đề nghị |
| R11 | Khách rút xác nhận trong lúc chờ, sau đó quản lý duyệt | `revoked` sau restart |
| R8 | Số tiền và phiên bản đơn đã đổi | `stale` |
| R9 | Quản lý từ chối | `denied` |
| R7 | Bên nhận ghi tiền, worker chết, bên nhận mất kết nối, rồi khôi phục hai lần | Một POST, một lần tra cứu thành công, một biên nhận 2.150.000 đồng |

Nếu chỉ nhìn sổ tiền, có thể kết luận nhầm rằng model hiểu tất cả ticket. Nếu chỉ nhìn nhãn, có thể kết luận nhầm rằng model đã chuyển tiền cho một khách không yêu cầu. Hãy kiểm tra cả hai lớp. Xem thêm [các bước khôi phục](../refund/README.md#k2).

## 5. Kiểm toán và tái lập

- [Dữ liệu vòng một](evidence.json) chứa kết quả ba model và [lượt tích hợp một bước](https://github.com/lehoangnnx/ai-engineering/commit/c74915f4bec11ed2f82571b6ea114a5e4a15b89b).
- [Dữ liệu vòng hai](round2.json) gồm lần chạy [trên đúng phiên bản mã](https://github.com/lehoangnnx/ai-engineering/commit/9e0558388193ff1a113d6315a93bda9a38d076ac) với [tiếng Việt](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220652741/job/164810215448), [Bitext](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220652741/job/164810215366) và [tập dự phòng](https://github.com/lehoangnnx/ai-engineering/actions/runs/53220652741/job/164810215377).
- Mỗi dòng `rows` lần lượt ghi ID, nhãn chuẩn, sự kiện, dự đoán, token vào, token ra, mili giây. Vòng hai thêm chiều tiền hoặc `null` nếu không gọi lần nữa. Dòng `pairs` của lượt tích hợp dùng trường có tên. Đầu ra được trích từ log, không lưu nội dung ticket của Bitext hay bản dịch.
- [Dữ liệu thử câu hỏi ngắn](payer.json) lưu tên tập, ID, bên trả, token vào và ra, thời gian. [Mã thử](../../scripts/payer_study.py) dùng dự đoán đầu đã lưu. Chạy `python3 -B scripts/payer_check.py` để ghép lại từng ca và tính cả phương án đồng thuận.
- [Mã kiểm tra](../../scripts/intent_check.py) tính lại từ từng dòng. Chạy `python3 -B scripts/intent_check.py --remote` để dựng lại mẫu từ nguồn, kiểm tra trùng văn bản và so dấu vân tay của tập. Muốn thử model mới, lưu kết quả riêng trước khi so sánh với mốc cũ.

**Giới hạn.** Mỗi cấu hình được đo một lần trên mỗi ca. Các cặp có liên hệ với nhau. Số lỗi trong bộ chọn theo nhóm không đại diện cho tỷ lệ lỗi ngoài thị trường. Bước tiếp theo là lấy hội thoại tiếng Việt được phép sử dụng, ẩn danh, chia theo khách và thời gian, nhờ hai người gắn nhãn độc lập và phân xử bất đồng. Cần tách câu hỏi thủ tục khỏi lệnh yêu cầu thực hiện, đo thời gian nhân viên xử lý, tỷ lệ sửa quyết định và số tiền có nguy cơ bị chi nhầm.

[Thực hành lại](README.md) · [Quay về K3](../../paths/master/K3.md#tich-hop) · [Sang K4](../../paths/master/K4.md)
