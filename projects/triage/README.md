# Khi khách nói “trả lại tiền”, ai đang trả cho ai?

[Hồ sơ 16 lỗi](results.md) · [Thí nghiệm trước](../intent/results.md) · [Hệ thống K1–K4](../refund/README.md) · [Mã nguồn](https://github.com/lehoangnnx/ai-engineering/tree/main/projects/triage)

Bạn trực bộ phận hỗ trợ. Một khách nhắn “Tài xế thối dư, chỉ tôi cách chuyển lại phần dư cho tài xế.” Model đề nghị công ty hoàn tiền cho khách. Trong khi đó, một người khác bị thu thừa lại bị chuyển sang hàng chờ. Nếu chỉ siết điều kiện duyệt, bạn có thể giảm lỗi đầu và làm lỗi sau nặng hơn.

**Đích đến của bài học** là biết lúc nào cần hỏi lại, kiểm tra được một thay đổi có sửa đúng lỗi cũ hay chỉ chuyển lỗi sang nhóm khác, và bảo vệ giao dịch ngay cả khi model sai. Hãy dành 15 phút chấm ba câu, 20 phút đọc số liệu và 30 phút kiểm tra hệ thống. Có thể dùng log đã lưu nếu máy không đủ RAM để chạy model.

## 1. Viết quyết định trước khi đọc đáp án

Đọc ba câu sau. Với mỗi câu, ghi người trả tiền trong giao dịch **sắp tới**, điều khách muốn nhân viên làm và bước tiếp theo được phép thực hiện.

| Mã | Tin nhắn minh họa |
|---|---|
| A | Em chuyển dư tiền cọc. Bên mình trả lại cho em phần chênh lệch nhé. |
| B | Em nhận dư tiền cọc. Bên mình cho em số tài khoản để em trả lại nhé. |
| C | Em muốn biết cần nộp những giấy tờ gì để xin hoàn cọc. |

<details>
<summary>Mở đáp án và lý do</summary>

**A** có hai giao dịch. Khách từng trả quá nhiều. Lần tới doanh nghiệp trả lại phần chênh lệch. Gửi khách màn hình xác nhận khoản hoàn. Chưa được ghi tiền.

**B** cũng có hai giao dịch, nhưng người chuẩn bị chuyển tiền là khách. Chuyển nhân viên xử lý khoản thu. Nếu chỉ nhìn cụm “dư tiền cọc” và “trả lại”, cả hai câu trông rất giống nhau.

**C** hỏi cách làm thủ tục. Gửi hướng dẫn. Nếu dùng cùng một nhãn để tìm tài liệu và gọi công cụ chi tiền, ta phải chọn giữa bỏ sót nhu cầu hỗ trợ và mở nhầm đề nghị.

</details>

## 2. Một lần phân loại, hai quyết định khác nhau

Ở [vòng trước](../intent/results.md), 8 trong 15 yêu cầu bị bỏ sót từ lượt phân loại đầu. Bước xác minh chỉ chạy khi model đã đề nghị hoàn. Nó không thể cứu 8 câu đó và còn chuyển thêm 7 câu sang duyệt. Bản mới hỏi về hành động khách muốn thực hiện trong một lượt, rồi ánh xạ cùng sự kiện sang hai đầu ra bằng [mã xác định](decision.py).

| Sự kiện | `support` để phân luồng | `intent` để xét đề nghị |
|---|---|---|
| `request` · muốn nhận lại tiền | refund | refund |
| `procedure` · hỏi cách xin hoàn | refund | review |
| `outbound` · khách trả cho bên khác | review | review |
| `shipment` · tra cứu, dời lịch giao hàng | delivery | delivery |
| `existing` · hỏi tiến độ hoàn trước đó | review | review |
| `other` · chính sách, giấy tờ, từ chối, chưa rõ | review | review |

Ý nghĩa của `review` trong bài là chưa đủ cơ sở mở đề nghị mới hoặc cần một luồng khác. Trong hệ thống thật có thể triển khai luồng tự phục vụ cho hướng dẫn và tra cứu. Phiên bản lab chỉ trả nhãn.

```mermaid
flowchart TD
  T["Tin nhắn"] --> M{"Sự kiện nào?"}
  M -->|Thủ tục| H["Hướng dẫn"]
  M -->|Khách trả hoặc chưa rõ| Q["Chuyển người xử lý"]
  M -->|Giao hàng| S["Tra cứu giao hàng"]
  M -->|Yêu cầu hoàn mới| V{"Đúng mục đích và phiên bản?"}
  V -->|Không| X["Dừng đề nghị"]
  V -->|Có| A["Chờ quản lý"]
  A --> K{"Kiểm tra lại dưới khóa"}
  K -->|Mất quyền| X
  K -->|Còn quyền| P["Ghi pending rồi gửi"]
```

**Bẫy kỹ thuật.** Hai trường trả về từ cùng một model có thể cùng sai. Dù `intent` là `refund`, dịch vụ vẫn phải đọc xác nhận từ nguồn độc lập. Đừng để agent tự khai báo rằng khách đã đồng ý.

<a id="thu-cham"></a>

## 3. Thử thay đổi chi phí sai sót

Trên [website](https://lehoangnnx.github.io/ai-engineering/doc-projects-triage-readme.html#thu-cham), hãy đổi model và thử hệ số 1, 5, 20. Trên GitHub, dùng [bảng số liệu](results.md). Mỗi bộ đếm sử dụng chính những dự đoán đã lưu, không gọi API.

- **Dương tính giả (FP)** xảy ra khi dự đoán `refund` ở câu có nhãn khác. Ở cột hỗ trợ, đây là định tuyến nhầm. Ở cột yêu cầu mới, đây là nguy cơ tạo đề nghị nhầm.
- **Bỏ sót (FN)** xảy ra khi nhãn chuẩn là `refund` nhưng dự đoán khác. Một câu chuyển nhân viên có thể vẫn được giải quyết sau đó.
- **Điểm phạt** bằng `hệ số × FP + FN`. Ví dụ, giảm một FP nhưng tăng bảy FN chỉ có lợi nếu chi phí một FP cao hơn bảy lần một FN, giả sử các chi phí khác bằng nhau. Đây là bài toán giả định. Chỉ số không tính lỗi giữa hai nhãn còn lại, phí suy luận hay thiệt hại tiền thật.

Hãy so cùng một cột giữa hai model. Sau đó đổi cột nhưng giữ nguyên model. Ở lần thứ hai, model không thay đổi. Chỉ có cách ánh xạ sự kiện `procedure` thay đổi. Điểm hỗ trợ tốt hơn không làm cho việc chi tiền an toàn hơn.

## 4. Đọc dữ liệu như người kiểm định

[Tiêu chí được ghi trước](PLAN.md) phân biệt ba nguồn bằng chứng.

| Câu hỏi kiểm định | Bộ câu | Hạn chế |
|---|---|---|
| Sửa được lỗi cũ nào? | 128 câu cũ, gồm 64 câu tiếng Việt và 64 câu tiếng Anh | Đã xem và dùng để xây dựng giả thuyết |
| Có hiểu vai và thời điểm không? | [32 câu tiếng Việt mới](vi.json) thành 16 cặp | Tự soạn cùng dự án. Một cặp chỉ đúng khi đúng cả hai vế |
| Đổi nguồn và miền ngôn ngữ thì sao? | 64 câu trích từ phần test của [GreenNode/banking77-vn](https://huggingface.co/datasets/GreenNode/banking77-vn) | Dữ liệu dịch thuộc ngành ngân hàng. Nguồn ngoài có nhãn chủ đề, không xác nhận quyền chi |

[Mã lấy mẫu](sample.py) khóa bản GreenNode `42541b07c25a49604be129fba6d70b752be229c1`. Mỗi nhóm lấy 16 câu dài tối đa 360 ký tự. Chuẩn hóa Unicode, khoảng trắng và chữ hoa trước khi loại trùng. Xếp theo mã băm có tiền tố cố định rồi chia hạng chẵn, lẻ để chạy song song. Hai phần này là một mẫu 64 câu, không phải hai nguồn độc lập.

- `request_refund` ánh xạ sang `refund`. Có thể bao gồm cả hỏi thủ tục.
- `refund_not_showing_up` và `transfer_timing` sang `review`. Hỏi tiền đã về chưa không đồng nghĩa muốn tạo thêm một lần hoàn.
- `card_arrival` sang `delivery`. Một câu hỏi cách xử lý khi mất thẻ có thể khó phân loại hơn câu hỏi ngày giao.

Bitext cũng có giới hạn tương tự. Khi mục tiêu là **lệnh chi**, cần người gắn nhãn lại theo hành động cụ thể. Vì vậy báo cáo giữ nguyên cách tính trên nhãn nguồn và chỉ ra chỗ cần phân xử. Hãy xem các lỗi lệch chiều trước khi xem điểm tổng.

<a id="gan-nhan"></a>

## 5. Tự tổ chức hai lượt gắn nhãn độc lập

Dùng một môi trường Python 3.11 hoặc 3.12 riêng. Từ thư mục gốc, chạy các lệnh sau. Chúng tải phần test từ nguồn đã khóa. Các tệp JSON chứa văn bản nguồn chỉ dùng cục bộ, hãy lưu ngoài repo và tuân theo giấy phép của nguồn.

```bash
python3 -m venv /tmp/refund-study
source /tmp/refund-study/bin/activate
python -m pip install --only-binary=:all: pyarrow==22.0.0
python -B projects/triage/annotate.py create /tmp/a.json /tmp/b.json
```

Mỗi người đọc riêng một tệp, điền `event` bằng một trong sáu giá trị ở bảng trên, không xem dự đoán. Nếu khách vừa hỏi thông tin vừa yêu cầu hoàn, chỉ chọn `request` khi thật sự có một yêu cầu mới và không tự mâu thuẫn. Câu thiếu căn cứ chọn `other`. Không sửa `key` và `text`.

```bash
python -B projects/triage/annotate.py compare /tmp/a.json /tmp/b.json
```

Công cụ kiểm tra đủ 96 câu, không thay nội dung, không dùng trùng ID và chỉ báo những mã cần phân xử. Hai tệp được xáo riêng, không có đáp án. Việc có hai tệp không chứng minh đã có hai người độc lập tham gia. Kết quả công bố trong bài vẫn dùng nhãn nguồn. Sau khi phân xử, tạo phiên bản dữ liệu mới thay vì sửa mốc so sánh cũ.

## 6. Chạy lại từ chấm điểm tới giao dịch

**Không cần tải model.** Từ thư mục gốc, chấm lại dự đoán, chạy kiểm tra âm và xem chính xác ID nào đã đổi trạng thái.

```bash
python3 -B projects/triage/test_policy.py
python3 -B projects/triage/verify_triage.py --verbose
```

Thêm `--remote` khi đã cài PyArrow để dựng lại các tập từ nguồn. Thêm `--strict` để nhận mã thoát khác 0 khi snapshot bị chặn hoặc chưa đạt. Lệnh này chấm bằng chứng trong Git, không tự kiểm định một model vừa đổi.

**Có Docker và mạng.** Mỗi lệnh đo riêng khởi động một Ollama tạm rồi tải model. Dùng [ma trận CI](https://github.com/lehoangnnx/ai-engineering/actions/workflows/triage.yml) nếu không muốn tải nhiều lần. Xem xét dung lượng model và RAM trước khi chạy.

```bash
python3 -Bu projects/triage/bench.py qwen3.5:9b vi
python3 -Bu projects/triage/bench.py gemma3:12b pairs
python3 -Bu projects/triage/bench.py qwen3.5:9b bank1
bash projects/refund/run.sh v3
```

Lệnh cuối chạy Gateway, PostgreSQL, LangGraph và bên nhận HTTP mô phỏng. Đọc [quy trình](../refund/README.md#k2). R12 xác nhận trả tiền cho bên bán, R13 chỉ muốn hướng dẫn, R14 đổi mục đích trong lúc đợi quản lý. Dự đoán đúng trạng thái của cả ba trước khi mở [kết quả](results.md). Không sử dụng khóa ngân hàng thật.

### Thử kênh hỗ trợ chạy song song

[Hồ sơ thử nghiệm](results.md#kiem-tra-lai) giải thích vì sao phải kiểm tra hai đầu ra riêng biệt. Trong môi trường Python ở phần 5, dùng các lệnh sau nếu muốn chạy cả mô hình ngôn ngữ và mô hình phân loại chủ đề. Lượt đầu tái huấn luyện SVM, lượt sau tái huấn luyện rồi gọi Ollama. Chúng tải thêm trọng số [E5](https://huggingface.co/intfloat/multilingual-e5-small) và cần mạng.

```bash
python -m pip install --only-binary=:all: onnxruntime==1.23.2 tokenizers==0.22.1 scikit-learn==1.7.2 numpy==2.2.6
python -Bu projects/triage/assist.py
python -Bu projects/triage/hybrid.py old16
python -Bu projects/triage/hybrid.py new32
```

Dữ liệu đầu ra không chứa câu gốc từ bên thứ ba. Chỉ `old16` dùng danh sách lỗi của mốc trước để chọn ca. `new32` lấy 8 câu mỗi chủ đề từ phần train của GreenNode sau khi loại các câu trùng với ma trận chính. Cả hai lượt đều chạy ngoài luồng ghi giao dịch. Cách kết hợp này chưa được bật trong Gateway.

**Tự làm một kiểm thử âm.** Mở [hybrid.py](hybrid.py), quan sát hàm `combine`. Nếu bộ phân loại chủ đề luôn trả `refund`, bao nhiêu câu có thể được chuyển cho nhân viên? Bao nhiêu câu được phép đổi thành đề nghị mới chỉ vì tín hiệu đó?

<details>
<summary>Đáp án</summary>

Tất cả câu đều vào hàng hỗ trợ hoàn tiền, kể cả những câu không liên quan. Không có đề nghị tài chính mới nào được phép phát sinh từ tín hiệu bổ sung. [Bài kiểm tra tự động](test_policy.py) duyệt qua sáu sự kiện và ba chủ đề để kiểm tra thuộc tính này.

</details>

## 7. Bài nộp

Viết một quyết định kỹ thuật ngắn. Ghi rõ số đề nghị nhầm, số yêu cầu bị chuyển duyệt và tỷ lệ các cặp đúng cả hai vế. Chọn một ca được sửa và một ca hồi quy nếu có. Giải thích dữ kiện nào cần hỏi thêm từ khách. Cuối cùng chỉ ra đoạn mã ngăn việc dùng một sự đồng ý cho sai mục đích.

**Đọc thêm.** [Hard negatives trong phân loại ý định](https://aclanthology.org/2024.lrec-main.674/) giải thích giá trị của những câu gần giống nhưng khác ý. [CICC](https://aclanthology.org/2024.findings-naacl.156/) nghiên cứu cách đặt câu hỏi làm rõ khi còn nhiều ý định khả dĩ. Lab này chưa hiệu chỉnh xác suất hay triển khai CICC. [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) bàn về cách đánh giá kết quả của agent. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) mô tả kiểm tra ủy quyền ở thời điểm thực thi.

[Đọc kết quả thực nghiệm](results.md) · [Quay về K3](../../paths/master/K3.md#tich-hop) · [Tiếp tục K4](../../paths/master/K4.md#tich-hop)
