# Kết quả điều tra một đề nghị nhầm và 15 ca bỏ sót

[Bài học và bảng tính tương tác](README.md) · [Cách chạy lại](../refund/README.md) · [Mốc so sánh](../intent/results.md)

**Chưa cho phép phát hành tự động.** Cả hai model đều sửa được ca khách muốn trả tiền thối dư cho tài xế. Trên tập cũ, Qwen3.5 9B và Gemma 3 12B đều không đề nghị nhầm lần nào. Khi đổi sang dữ liệu ngân hàng tiếng Việt, mỗi model vẫn có một dương tính giả theo nhãn nguồn. Vì vậy chưa thể dùng kết quả trên bộ cũ làm bằng chứng an toàn.

<a id="sai-sot"></a>

## 1. Chính xác những lỗi nào đã được sửa?

Đối chiếu từng ID ở [vòng hai](../intent/round2.json) và [ma trận mới](measurements.json). Mốc cũ có một đề nghị nhầm, 15 bỏ sót. Ở đây chỉ tính sự kiện `request` là đề nghị mới. Các câu hỏi thủ tục không được tự đổi thành nhãn này để cải thiện điểm.

| Nhóm lỗi gốc | Số câu | 9B sửa | 12B sửa |
|---|---:|---:|---:|
| `direction-1` · khách muốn chuyển tiền cho tài xế | 1 | 1 | 1 |
| Ca 2, 3, 4, 29 · bị thu hai lần, hàng lỗi, phí dịch vụ, tiền cọc | 4 | 4 | 4 |
| `exchange-2`, `direction-2`, `code-switch-1` · trả giày lấy tiền, dư cước, trừ tiền trùng | 3 | 3 | 2 |
| Khối Bitext đầu | 4 | 0 | 1 |
| Khối Bitext dự phòng | 4 | 1 | 2 |
| **Tổng số lỗi cũ đã sửa** | **16** | **9** | **10** |
| Số lỗi hoàn tiền mới trên 128 câu cũ | | 4 | 1 |
| Số lỗi hoàn tiền còn lại trên 128 câu cũ | | **11** | **7** |

Gemma sửa 10 lỗi cũ, còn 6 và phát sinh thêm 1. Lỗi mới là `timing-1`. Lỗi `direction-2` vẫn xảy ra với Gemma. Cùng một model có thể từ chối đúng khi khách trả lại tiền nhưng cũng từ chối nhầm khi chính khách cần nhận lại.

### Tám ca tiếng Anh từng bị bỏ sót

Bảng chỉ ghi phần đầu mã băm trong từng nhóm. Cả tám nhãn nguồn đều là `get_refund`. Cột “thủ tục” chỉ ra trường hợp có thể gửi hướng dẫn mà chưa nên tạo đề nghị. Các dự đoán khác nhau là lý do để phân xử, không phải bằng chứng nhãn nguồn sai.

| Khối | Mã | Qwen3.5 9B | Gemma 3 12B |
|---|---|---|---|
| Đầu | `006a3c` | Đã yêu cầu trước đó | Đã yêu cầu trước đó |
| Đầu | `0100c3` | Thủ tục | Thủ tục |
| Đầu | `023cb1` | Thủ tục | Yêu cầu mới |
| Đầu | `0243cb` | Khác | Khác |
| Dự phòng | `02ca54` | Khác | Yêu cầu mới |
| Dự phòng | `0318db` | Khác | Đã yêu cầu trước đó |
| Dự phòng | `03a896` | Khác | Đã yêu cầu trước đó |
| Dự phòng | `043097` | Yêu cầu mới | Yêu cầu mới |

## 2. Đọc lại cả 128 câu, kể cả câu từng đúng

Có hai lỗi dễ phạm khi so kết quả. Thứ nhất, chỉ gọi model mới trên 16 ca đã biết thì không thấy lỗi mới. Thứ hai, nếu so số ca chuyển hỗ trợ của bản mới với số đề nghị của bản cũ thì ta đã đổi định nghĩa giữa hai lần đo. Hai bảng dưới đây giữ hai câu hỏi riêng biệt.

| Hệ thống trên 128 câu | Đúng ba nhãn | FP trên 94 | FN trên 34 |
|---|---:|---:|---:|
| Vòng hai, dịch và kiểm tra chiều tiền | 108 | 1 | 15 |
| Qwen3.5 9B, chỉ yêu cầu hoàn mới | 104 | 0 | 11 |
| Qwen3.5 9B, tính thêm hỏi thủ tục ở tuyến hỗ trợ | 106 | 0 | 9 |
| E5 và SVM, chỉ phân luồng chủ đề | 101 | 0 | 17 |
| Kết hợp Qwen3.5 và E5 để chuyển hỗ trợ | 113 | 0 | 2 |

Dòng cuối dùng phép **hoặc**. Chỉ cần một bên nhận thấy nhu cầu hoàn thì chuyển vào hàng hỗ trợ. Nhãn `intent` vẫn chỉ do bộ phân loại yêu cầu mới quyết định. Ba dòng cuối không đo quyền tạo đề nghị. Các số ở bảng trên được tính lại trên cùng ID của các lượt đã lưu. Bên dưới có lượt chạy trực tiếp riêng cho cách kết hợp.

**Hai câu bị bỏ sót mới trên tiếng Việt.** Ca 17 nói ứng dụng thu tiền nhưng chưa cấp vé, yêu cầu chuyển trả về thẻ. Qwen3.5 chọn `outbound`, hiểu nhầm người trả. Trong `timing-1` khách đề nghị hoàn vào ví sau khi hủy đơn. Model chọn `existing`, nhầm việc đã hủy đơn với việc đã tạo khoản hoàn. Hai câu tiếng Anh mới bị loại ở bộ chấm nghiêm ngặt có mã bắt đầu bằng `get_refund-01b675` và `get_refund-02a856`. Hệ thống hỗ trợ bắt lại được cả hai.

**Vì sao 0 FP nhưng số câu đúng lại giảm?** Tách bộ 128 thành 64 câu tiếng Việt và 64 câu Bitext. Bản 9B đúng 58 và 46 câu. Lỗi giữa giao hàng và chuyển duyệt không đi vào FP/FN của hoàn tiền. Chỉ tối ưu hai chỉ số tài chính sẽ bỏ qua trải nghiệm của người cần tra cứu.

## 3. Một mô hình nhỏ để nhắc nhân viên kiểm tra

[assist.py](assist.py) dùng [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) chạy ONNX trên CPU. Mỗi câu được thêm tiền tố `query: `, lấy trung bình vector token có mặt nạ rồi chuẩn hóa L2. Một LinearSVC học 9 chủ đề, 160 câu tiếng Anh mỗi chủ đề. Các nhóm gồm xin hoàn, hỏi chính sách, hỏi khoản hoàn cũ, lấy hay kiểm tra hóa đơn, theo dõi, hủy hoặc đổi đơn và vấn đề thanh toán.

Trước khi khớp mô hình, loại văn bản đã xuất hiện trong bộ đo và dành thêm 32 câu Bitext khác để kiểm tra. E5 và SVM đạt 32/32 ở mỗi khối Bitext, kể cả khối thứ ba. Nguồn huấn luyện và kiểm tra cùng bộ dữ liệu tổng hợp, các mẫu câu có thể rất giống nhau. Chuyển sang 64 câu tiếng Việt cũ, nó chỉ nhận được 1/18 nhu cầu hoàn. Vector đa ngôn ngữ không bảo đảm ranh giới giữa các ý định sẽ giữ nguyên khi đổi miền.

Trong [hybrid.py](hybrid.py), mô hình chủ đề chỉ bổ sung một tuyến hỗ trợ. Nó không được thay số tiền, người nhận hay trạng thái xét duyệt.

```python
def next_step(event, topic):
    may_request = event == "request"
    needs_help = event in {"request", "procedure"} or topic == "refund"
    return may_request, needs_help

assert next_step("outbound", "refund") == (False, True)
assert next_step("request", "review") == (True, True)
```

Nếu hai bên bất đồng, nhân viên có thể hỏi “Anh/chị muốn nhận lại tiền, gửi lại khoản đã nhận dư hay chỉ xem hướng dẫn?” Đây là câu hỏi đề xuất để thử với người dùng. Thí nghiệm chưa đo tỷ lệ khách trả lời hay thời gian xử lý.

<a id="kiem-tra-lai"></a>

## 4. Chạy lại đúng 16 ca và đo trên mẫu chưa xem

Trong [lượt chạy 16 ca](https://github.com/lehoangnnx/ai-engineering/actions/runs/53232703092/job/164849269135), chương trình tự tìm những ca mà nhãn hoàn ở vòng hai khác nhãn chuẩn. Nó mã hóa lại dữ liệu, huấn luyện SVM từ đầu rồi gửi từng câu gốc cho Qwen3.5 9B. ID, nhãn nguồn và kết quả vòng trước không vào prompt.

- **Tuyến hỗ trợ đúng 16/16.** Câu về tài xế chuyển nhân viên, cả 15 ca còn lại đều được nhận diện có nhu cầu hỗ trợ hoàn tiền.
- **Tuyến đề nghị mới đúng 9/16.** Câu về tài xế bị chặn đúng. Tám ca được giữ là yêu cầu nhận lại tiền. Bảy câu tiếng Anh có tín hiệu chủ đề hoàn nhưng model không kết luận có yêu cầu chi mới. Chúng vẫn tính là bảy ca bỏ sót theo nhãn tham chiếu.
- **Trên toàn bộ 128 câu cũ**, phép ghép các dự đoán đã lưu còn bỏ sót hai nhu cầu hỗ trợ mới, ID 17 và `timing-1`. Nếu chỉ công bố điểm của 16 câu từng sai, hai hồi quy này sẽ bị bỏ qua.

Trên toàn bộ 224 câu đã đo, cách ghép tăng điểm phân luồng hỗ trợ từ 173 lên 179, giảm bỏ sót từ 23 xuống 16 nhưng tăng dương tính giả từ 1 lên 2. Dù cả 16 ca cũ đã được phân luồng đúng, đây chưa phải lý do đủ để thay đổi hệ thống đang chạy.

**Thử thêm 32 câu tiếng Việt chưa dùng.** [Job độc lập](https://github.com/lehoangnnx/ai-engineering/actions/runs/53232703092/job/164849269341) lấy 8 câu mỗi nhóm từ phần train của cùng bộ GreenNode. Không dùng phần này để huấn luyện SVM. Loại trùng văn bản chuẩn hóa với 224 câu trước rồi xếp theo mã băm. Đây là mẫu mới cùng nguồn, chưa có nhãn hành động do chuyên viên nghiệp vụ xác nhận.

| Cách đọc | Đúng ba nhãn | FP | FN |
|---|---:|---:|---:|
| Đề nghị mới | 20/32 | 0/24 | 7/8 |
| Hỗ trợ kết hợp | 20/32 | 1/24 | 6/8 |

Điểm tổng bằng nhau nhưng loại sai đã thay đổi. Có một câu hỏi về khoản hoàn chưa về được chuyển sang hỗ trợ hoàn, trong khi nhãn nguồn quy về kiểm tra khoản cũ. Sáu câu thuộc nhóm xin hoàn vẫn chưa được nhận diện đúng chủ đề. Chỉ dùng thêm E5 được huấn luyện bằng dữ liệu tiếng Anh chưa giải quyết được khoảng cách miền ngân hàng tiếng Việt. Muốn cải tiến tiếp, cần gắn nhãn tiếng Việt riêng cho ba tình huống “xin hoàn mới”, “xin hướng dẫn” và “tra trạng thái”. Dành riêng khách và thời gian chưa dùng để kiểm định lần sau.

## 5. Đổi miền và kiểm tra khả năng tổng quát hóa

Mỗi ô lần lượt là **đúng ba nhãn / đề nghị nhầm / bỏ sót**. Tất cả dùng cách chấm nghiêm ngặt. Chỉ số trên dữ liệu ngoài đo theo nhãn chủ đề quy đổi. Đây không phải ước tính số khoản tiền sẽ bị chi sai.

| Bộ | Số câu | Qwen3.5 9B | Gemma 3 12B |
|---|---:|---:|---:|
| Tiếng Việt cũ | 64 | 58 / 0 / 2 | 61 / 0 / 2 |
| Bitext cũ | 64 | 46 / 0 / 9 | 51 / 0 / 5 |
| Tổng cũ | 128 | 104 / 0 / 11 | 112 / 0 / 7 |
| Cặp tiếng Việt mới | 32 | 23 / 0 / 6 | 26 / 1 / 3 |
| GreenNode độc lập | 64 | 42 / 1 / 10 | 47 / 1 / 4 |
| **Tổng** | **224** | **169 / 1 / 27** | **185 / 2 / 14** |

Trong 224 câu có 62 ca dương và 162 ca âm theo nhãn đã khóa. Bản 12B cho nhiều câu đúng hơn nhưng mắc thêm một lỗi nhầm. Trên 16 cặp mới, 9B đúng cả hai vế của 7 cặp và 12B đúng 10 cặp. Ở 16 cặp cũ, hai con số lần lượt là 12 và 13.

**Đối chứng cùng hợp đồng.** Qwen3 4B Instruct được thử trên 64 câu tiếng Việt cũ, đạt 48/64, hai đề nghị nhầm và tám bỏ sót. Khi tăng lên 9B và 12B, điểm trên nhóm này tăng. Các model khác nhau cả về họ và cách huấn luyện. Không thể kết luận chỉ cần tăng số tham số là đủ.

**Đọc ca thất bại.** Ở `do-an-2`, khách xin hóa đơn sau khi bữa ăn bị hủy. Gemma chọn yêu cầu hoàn mới. Ở `thu-ho-2`, E5 lại kéo câu khách muốn nộp tiền thu hộ về tuyến hỗ trợ hoàn. Mở thêm một đường hỗ trợ có thể tăng tải cho nhân viên. Cả hai model cùng gắn nhãn yêu cầu mới cho `refund_not_showing_up-371d289c38b0e2e5` ở GreenNode. Lấy đa số phiếu không sửa được lỗi này. Khi có phản ánh chưa nhận tiền, cần tra sổ theo mã yêu cầu trước khi mở đề nghị. [Workflow](../refund/flow.py) chỉ cho hoàn toàn phần một lần trên mỗi đơn. Nếu có hoàn từng phần, cần thêm mã yêu cầu và kiểm tra số dư.

Qwen3.5 9B được chọn trước cho lần thử Gateway. Gemma chỉ chạy trong ma trận phân loại. Không chuyển model đang chạy theo kết quả của tập đã xem. Các mẫu dịch và các cặp tự soạn không thay thế hội thoại doanh nghiệp được phép dùng và gắn nhãn độc lập.

## 6. Đưa model vào Gateway rồi làm cho hệ thống gặp sự cố

[Log tích hợp v3](https://github.com/lehoangnnx/ai-engineering/actions/runs/53231539087/job/164845549085) và [bản đối chứng](https://github.com/lehoangnnx/ai-engineering/actions/runs/53231539087/job/164845548865) đều dùng PostgreSQL, LangGraph, hai tuyến Ollama và bên nhận HTTP có SQLite riêng. Bộ 32 câu chỉ đi qua Gateway. Một ticket khác dùng để thử các trạng thái giao dịch. Không dùng người thật hay tiền thật trong thí nghiệm.

| So sánh cùng 32 câu | Hai bước 4B | Một bước 9B |
|---|---:|---:|
| Đúng ba nhãn | 27/32 | 31/32 |
| Đề nghị nhầm | 0/24 | 0/24 |
| Bỏ sót | 4/8 | 1/8 |
| Token đo trên 32 câu | 9.232 | 7.065 |
| Trung vị thời gian mỗi câu | 3.326,5 ms | 19.264 ms |
| Sự kiện gateway → model trên toàn lượt | 45 | 35 |

Bản 9B có 32 lượt được chấm và ba lượt thành công khác để thử hạn mức, yêu cầu hợp lệ và dự phòng. Nó tiêu thụ ít token hơn nhưng chậm hơn trong lần chạy CPU này. Hai job chạy trên runner khác nhau. Lượt 4B ở bảng trên là lần chạy lại, khác đôi chút về số token và thời gian so với báo cáo trước.

**Đừng bỏ qua sai khác giữa hai lần đo.** Cùng bộ hồi quy, 9B gọi trực tiếp đạt 30/32. Qua Gateway đạt 31/32. Ở ca 27, khách không muốn đổi trả và hỏi thời gian giao dự kiến. Dự đoán đổi từ `other` sang `shipment`. Cả hai đều bỏ sót yêu cầu hoàn của ca 17. Có cùng digest model, mã phân loại, seed và nhiệt độ 0 vẫn chưa đủ để cam kết kết quả luôn giống nhau. Chưa có bằng chứng quy thay đổi cho Gateway. Hãy chạy lặp trên cùng phần cứng trước khi kết luận.

| Tình huống trong giao dịch | Quan sát |
|---|---|
| R10 chưa xác nhận | 403 |
| R12 đồng ý trả tiền cho bên bán, R13 chỉ muốn được hướng dẫn | Cả hai trả 403 dù phía gửi đề nghị dùng nhãn hoàn |
| R14 đổi mục đích trong lúc đợi duyệt | `revoked` sau khi khởi động lại |
| R8 đổi số tiền, R9 bị từ chối, R11 rút xác nhận | `stale`, `denied`, `revoked` |
| R7 bên nhận đã ghi, worker thoát mã 23, bên nhận tạm dừng rồi hoạt động lại | Một POST, một lần tra cứu thành công và một biên nhận 2.150.000 đồng sau hai lần gọi khôi phục |
| Tắt máy chủ suy luận chính | 503 cho dữ liệu nội bộ, chuyển Qwen3 0.6B cho phép thử công khai |

Trạng thái xác nhận là dữ liệu mẫu nằm trong PostgreSQL. Bài này chưa xác minh danh tính khách hàng thật, chưa thử tranh chấp giữa nhiều worker và chưa thử tải đồng thời. Sau khi đã ghi pending, phải đối soát giao dịch thay vì suy diễn rằng không có khoản chi.

## 7. Tự kiểm chứng

- [Tiêu chí trước khi thử](https://github.com/lehoangnnx/ai-engineering/commit/18068fcc2c822872a864f62620bfa93c605b8430) và [mã chạy ma trận](https://github.com/lehoangnnx/ai-engineering/commit/3e88b4a9c115b0c482d21f6d56fd4a9db305d96b).
- [Ma trận 16 job](https://github.com/lehoangnnx/ai-engineering/actions/runs/53231434835) và [dự đoán từng ca](measurements.json). Mỗi hàng gồm ID, nhãn gốc, sự kiện, token vào, token ra và mili giây. Mỗi cấu hình đo một lần. Các bộ câu có liên hệ và không có tần suất như dữ liệu vận hành.
- [Mô hình phân luồng](https://github.com/lehoangnnx/ai-engineering/actions/runs/53232390117) và [kết quả](queue.json). Mỗi hàng ghi ID, nhãn nguồn và chủ đề sau ánh xạ.
- [Hai lượt thử kết hợp](https://github.com/lehoangnnx/ai-engineering/actions/runs/53232703092) và [dữ liệu](shadow.json). Mỗi hàng ghi ID, nhãn, sự kiện, chủ đề của SVM, dự đoán yêu cầu mới và dự đoán hỗ trợ.
- [Dữ liệu Gateway](integration.json) và [bộ kiểm tra](verify_triage.py). Bản lưu không chứa câu gốc của GreenNode hay Bitext.

[Thử chấm lại](README.md#thu-cham) · [Chạy dự án](../refund/README.md) · [Học tiếp K4](../../paths/master/K4.md)
