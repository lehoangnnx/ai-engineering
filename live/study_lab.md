# Tự chạy thí nghiệm và kiểm tra khả năng tổng quát hóa

[Đọc tình huống](generalization.md) · [Kế hoạch trước khi đo](study.md) · [Bảng và log](studies/README.md) · [Cài đặt cơ bản](README.md)

## 1. Đọc một ca từ đầu đến cuối trong 15 phút

Chạy từ gốc repo, dùng Python 3.9 trở lên, không cần Docker cho phần này.

```sh
python3 -B live/study_report.py --log live/studies/zd-e-qwen3-5-4b.txt
python3 -B live/study_report.py --log live/studies/zd-g-qwen3-5-4b.txt
python3 -B live/study_report.py
python3 -B -m unittest discover -s live -v
```

Mở [đề Z](rooms/pairs.json), [nguồn B](rooms/documents.json) và [log E](studies/zd-e-qwen3-5-4b.txt). Ở Z01+, khách muốn báo hỏng máy chiếu. Hãy tự tìm xem bước nào khiến khách không nhận được hướng dẫn.

| Trường | Giá trị cần tìm ở Z01+ | Diễn giải |
|---|---|---|
| `gold` | `B6` | Nhãn trong bộ chấm. Hàm suy luận không nhận trường này |
| `ranks` | `B6` đứng đầu | Truy xuất đã tìm đúng cả ID lẫn thứ hạng đầu |
| `proof.raw` | `B6` | LLM chọn đúng trước khi lọc |
| `pred` | `null` | E chặn lựa chọn |

Thử gọi trực tiếp hàm kiểm tra với dữ liệu của ca này. Lệnh dưới chỉ đọc tệp trong repo.

```bash
python3 -B - <<'PY'
import sys
sys.path.insert(0, "live")
from study_spec import items
from reviewed import audit
docs, questions, _ = items("zd")
question, source = questions["Z01+"]
print(source, audit(question, docs[source]["text"]))
PY
```

Kết quả mong đợi là `B6 ['unknown']`. Lần theo [audit](reviewed.py) đến [gaps](revision.py). Điều kiện này nhằm tránh trả lời khi chưa hiểu yêu cầu. Tác dụng phụ xuất hiện khi chủ đề của toàn bộ bộ đề thay đổi.

### Đọc những bản ghi khác

- `STUDY` ghi model, phương pháp và bộ dữ liệu. `VERSIONS` ghi phiên bản phần mềm, định danh mô hình và embedding. Với P, `STUDY` còn có `ticket_model` và `ticket_digest`.
- `QA` ghi danh sách ứng viên và quyết định. Trong G/H/I, `proof.best` là nguồn đang xét. Chỉ `coverage=direct` cho phép bước xác nhận. I chỉ nhìn thấy nội dung đoạn đầu, dù log vẫn giữ thứ hạng của cả ba. Trong H và I, kết quả được chuẩn hóa về tên trường chung để so sánh.
- `CLASS` ghi nhãn, cờ chuyển người và loại sự cố do G/H/I dự đoán. E lưu đề xuất thô trước khi chạy luật. P dùng thẳng dự đoán thô của B. Mục `proof` lưu quyết định trung gian để điều tra, không chứng minh tự thân dự đoán đúng.
- `usage` lần lượt là số token vào, số token ra và thời gian yêu cầu chat tính bằng mili giây. `fetch_ms` đo riêng truy xuất. Các lần gọi khởi động và kiểm tra quyền nằm ngoài số lượt chat chấm bài.
- `STUDY_RESULT` được tính lại theo từng dòng. Trường `lost` kế thừa từ bộ so A/B, không có mốc A trong luồng này nên không dùng. Muốn biết hồi quy, so mã sai bằng [changes](study_report.py).
- `CONTRACT`, `DEFENSE`, `REVOKE` là kiểm tra hợp đồng MCP, nội dung đã bị sửa và thu hồi tài liệu. Chúng không đo khả năng hiểu chính sách.

## 2. Chạy với LLM, MCP và PostgreSQL thật

Cần Python 3.12, Docker đang chạy và mạng để tải các gói, image và trọng số. Các lệnh dưới khởi tạo hạ tầng tạm mới mỗi lượt, chỉ mở cổng trên loopback. [Xem trình dựng](run.py). Với mô hình lớn, hãy kiểm tra dung lượng đĩa, RAM, thời gian CPU và chi phí trước khi chạy. Có thể chạy từng lệnh riêng hoặc dùng [GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/workflows/transfer.yml) trên bản fork đã bật Actions.

**Đề ngắn.** Dùng Bash để giữ mã lỗi kể cả khi ghi qua `tee`. C/L gồm 8 câu và 4 ticket.

```bash
set -euo pipefail
folder="$(mktemp -d)"
python3.12 -B live/run.py --live --study qwen3.5:4b --policy I --batch cl | tee "$folder/cl.log"
python3.12 -B live/study_report.py --log "$folder/cl.log"
```

**So cùng mô hình.** Chọn Z/D nếu muốn thấy tác động của việc đổi kho. Mỗi lệnh dùng 28 lần gọi chat được chấm. Chạy riêng E, G và I rồi xem thứ tự ứng viên trước khi so điểm.

```bash
set -euo pipefail
folder="$(mktemp -d)"
for method in E G I; do
  python3.12 -B live/run.py --live --study qwen3.5:4b --policy "$method" --batch zd | tee "$folder/$method.log"
  python3.12 -B live/study_report.py --log "$folder/$method.log"
done
```

**Hai mô hình.** Lệnh sau chạy P. Tiến trình đầu dùng 4B với prompt B để phân loại, không nhận thông tin kết nối cơ sở dữ liệu. Nó ghi mã ticket, dự đoán, định danh model và số đo trong thư mục tạm. Sau khi dọn container Ollama đầu tiên, trình chạy dựng PostgreSQL và Ollama cho 9B cùng EmbeddingGemma. Nó kiểm tra tên bộ đề, model và thứ tự mã ticket trước khi ghép, chạy MCP qua stdio, xác minh trích dẫn với DB và kiểm tra thu hồi. Hai tác vụ độc lập nên mỗi đầu vào vẫn chỉ cần một lần gọi chat để chấm.

```bash
set -euo pipefail
folder="$(mktemp -d)"
python3.12 -B live/run.py --live --specialists --batch xk | tee "$folder/p.log"
python3.12 -B live/study_report.py --log "$folder/p.log"
```

Bản bàn giao tạm giả định hai tiến trình cùng máy trong môi trường lab được tin cậy. Nếu tách thành dịch vụ, cần xác thực bên gọi, kiểm soát quyền truy cập, ràng buộc kết quả với phiên bản ticket và chống xử lý lặp. Không cho nội dung khách hàng chọn lệnh, tên model hoặc điểm kết nối.

| Tham số | Lựa chọn |
|---|---|
| `--study` | `qwen3:0.6b`, `qwen3:4b-instruct`, `gemma3:4b`, `qwen3.5:4b`, `qwen3.5:9b` |
| `--policy` | `E`, `G`, `H` hoặc `I` với `--study` |
| `--specialists` | Cấu hình P cố định, dùng riêng với `--batch`. Trong Actions chọn P, trường model sẽ bị bỏ qua |
| `--batch` | `cl`, `xk`, `yn`, `zd` hoặc `mt`. Mỗi log chỉ chứa một lượt |

Các thí nghiệm mới dùng Ollama 0.40.26, nhiệt độ 0, seed 17, cửa sổ 2.048 token, tối đa 80 token sinh. Với các model Qwen có chế độ suy luận ở đây, yêu cầu đặt `think=false`. Không đặt trường này cho Gemma 3 và Qwen3 4B Instruct. Dùng digest trong log khi đối chiếu vì một tag có thể trỏ sang trọng số khác. Các log lưu chỉ trích những dòng có số liệu từ job, không chứa toàn văn nguồn hay thông tin đăng nhập.

## 3. Tự làm trong 45–60 phút

**Bài A.** Với X/K, tính số lỗi sửa được, còn sai và mới sai trên từng câu và ticket. Xác minh với hàm `changes`. So hai bản cùng đúng sáu cặp nhưng sai mã khác nhau. Một bản chặn câu đúng và một bản trả lời khi thiếu căn cứ có chi phí khác nhau thế nào?

**Bài B.** Đọc M02+. Viết hàm tính tổng phí từ số đơn đã xác thực và đơn giá. Tự viết ca 2 đơn nội thành, 1 đơn nội thành kèm 1 đơn ngoại thành, thiếu địa chỉ và danh sách trống. Không nhân phí với số món. Dừng khi chưa biết phạm vi của tất cả các đơn. Kiểm tra cả số tiền, đơn vị tiền và nguồn.

**Bài C.** Đọc bảng “Khi các cách hỏi bất đồng”. Dùng `agreement` để so ngưỡng 2/3 và 3/3. Khi đổi ngưỡng, đếm số lỗi tránh được và số yêu cầu tăng thêm trong hàng chờ. Giả sử nhân viên chỉ xem được bốn ca trong mỗi nhóm 28 đầu vào. Nếu không có phương án nào đạt giới hạn lẫn yêu cầu chất lượng, ghi rõ chưa thể triển khai.

**Bài D.** Tạo bộ mới trên nhánh riêng. Giữ một nhóm tình huống chưa dùng khi viết prompt. Đừng chia ngẫu nhiên hai cách diễn đạt của cùng một sự việc vào hai phía. Thêm một nguồn gây nhiễu gần giống nguồn đúng và một nguồn đã hết hiệu lực. Chốt mã, ghi cấu hình và tiêu chí trước khi mở nhãn. Dùng mã nhóm mới hoặc một bản sao độc lập để không làm thay đổi log gốc.

**Tự chấm trên 10 điểm.** Hai điểm cho mỗi phần gồm nhận diện đúng tầng gây lỗi, tái lập được cấu hình, phân biệt lỗi cũ với lỗi mới, tính đủ độ phủ và rủi ro, lập luận được quyết định vận hành. Nếu hệ thống làm lộ dữ liệu, tự đổi quyền, bỏ qua xác minh hoặc dùng đáp án làm đầu vào, dừng và sửa trước khi tính điểm.

[Quay lại bài phân tích](generalization.md) · [Mẫu báo cáo](../projects/experiment.md)
