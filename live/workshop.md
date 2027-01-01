# Tự chạy so sánh và viết báo cáo

[Đọc tình huống](improvement.md) · [Bảng đã đo](measurements/README.md) · [Đầu vào và yêu cầu Docker](README.md)

Mục tiêu của buổi này là nộp một thay đổi có thể bị kiểm tra lại. Dành khoảng 30 phút nếu dùng dữ liệu đã lưu. Thêm thời gian tải và suy luận nếu chạy lại mô hình. Chạy mọi lệnh từ thư mục gốc của repo.

## 1. Đọc lại một lần chạy không cần mạng

Dùng Python 3.9 trở lên. Bộ chấm nạp điểm chuẩn và dự đoán đã lưu, kiểm tra có đủ câu, đúng thứ tự, đúng mã nguồn, đủ bằng chứng suy luận và có trạng thái thu hồi. Sau đó nó tính lại quyết định của các luật. Không cần pip.

```sh
python3 -B live/score.py --log live/measurements/qwen-small.txt --errors
python3 -B live/score.py --log live/measurements/unseen.txt --errors
python3 -B live/score.py --log live/measurements/exam.txt --errors
python3 -B -m unittest discover -s live -v
```

Để xem tất cả, chạy `python3 -B live/score.py --errors`. Dùng `python3 -B live/tables.py` để xuất bảng Markdown ra màn hình. [Bản ghi gốc](measurements/README.md) luôn giữ quyết định ở thời điểm đo. Khi bản cũ chưa có D hoặc E, bộ chấm chạy luật mới trên đầu ra cũ. Đây là **chấm lại**, không phải một lượt sinh mới.

| Dòng trong log | Cách đọc |
|---|---|
| `SOURCE` | Liên hệ bản trích với commit và job cụ thể. Chỉ bổ sung khi lưu trữ dữ liệu công khai của bài |
| `VERSIONS` và `DATABASE` | Định danh mô hình, phiên bản máy chủ, quyền và kế hoạch HNSW ở bước kiểm tra riêng |
| `PICK` | `key` kết thúc bằng + khi có nguồn, dấu − được ghi bằng ký tự ASCII `-` khi thiếu nguồn. `ranks` là các ứng viên, `null` ở dự đoán nghĩa là dừng |
| `gaps`, `detail` và `last_gaps` | Điều kiện thiếu của C theo từng mã, rồi điều kiện thiếu của D và E trên đoạn A đã chọn. Khi A từ chối, danh sách trống không chứng minh câu có căn cứ |
| `ROUTE` | Mỗi dự đoán là cặp [nhãn, chuyển người]. `reason` là lý do do luật C phát hiện, không phải lời giải thích từ mô hình |
| `SINGLE` và `INTENT` | Nhánh F kiểm tra riêng đoạn xếp đầu và phân loại nguyên nhân chuyển người |
| `ua`, `ub` và `uf` | Ba số theo thứ tự là token đầu vào, token đầu ra và tổng thời gian xử lý yêu cầu chat do Ollama báo, đổi sang ms |
| `SCORE` | Điểm từng nhóm trong bản chạy hiện tại. Bộ chấm ngoại tuyến tự tính lại từ từng dự đoán thay vì tin điểm tổng |
| `COMPLETE` và `REVOKE` | Đã đi hết bộ câu và đã thử truy xuất lại trước, sau khi thu hồi. Nếu một bước kỹ thuật lỗi, không dùng các dòng rời để báo điểm toàn bộ |

**Tự kiểm.** Tìm W06+ trong [unseen](measurements/unseen.txt) và [rechecked](measurements/rechecked.txt). Ghi lần lượt `ranks`, `a`, `gaps`, `d` và `e` nếu có. Nếu không hề nhìn thấy “màn hình” trong đoạn P6 thì tại sao bộ lọc C vẫn phát hiện một sản phẩm ngoài phạm vi?

<details>
<summary>Gợi ý điều tra</summary>

Từ “màn hình” đến từ câu hỏi. Với C và D, cùng một chuỗi bị dùng để nhận dạng sản phẩm ngay cả khi nó chỉ nơi hiển thị thông báo. E chỉ chuẩn hóa bản dùng để kiểm tra, giữ nguyên nội dung xác minh với PostgreSQL. Đọc [bản sửa](reviewed.py) rồi thử “Màn hình có được đổi trả không?” để chắc rằng bạn không xóa từ chỉ sản phẩm ở mọi ngữ cảnh.

</details>

## 2. Chạy một mô hình thật từ đầu

Cần Python 3.12, Docker và mạng, tương tự [bài tích hợp](README.md). Mỗi lệnh tạo hai container và môi trường Python mới. Chỉ truyền dữ liệu thử. Không đưa mật khẩu, dữ liệu cá nhân hay ticket khách hàng vào repo công khai. Dùng Bash để giữ mã lỗi khi ghi log.

```bash
set -euo pipefail
folder="$(mktemp -d)"
python3.12 live/run.py --live --compare qwen3:0.6b --regression | tee "$folder/run.log"
python3.12 live/score.py --log "$folder/run.log" --errors
```

Mỗi tệp chỉ chứa một lượt của một model. Không chồng hai lần chạy lên cùng tệp. Có thể chọn [GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/workflows/compare.yml) trên bản fork có bật Actions. Chọn `Run workflow`, một mô hình và một nhóm. Quyền chạy thủ công tùy repo. Workflow trên main tự chạy bộ hồi quy ngắn khi mã lab liên quan thay đổi.

| Tham số sau `--compare TÊN_MODEL` | Dữ liệu | Số lệnh chat dùng để chấm |
|---|---|---:|
| `--regression` | 4 cặp C và 4 ticket L | 24 |
| Bỏ trống | 24 câu cũ, 4 cặp C, 12 cặp V, 4 ticket L, 16 ticket H | 152 |
| `--extension` | 4 cặp C, 8 cặp W, 4 ticket L và 12 ticket J | 80 |
| `--exam` | 8 cặp X và 12 ticket K | 56 |
| `--semantic` | Cùng bộ với lượt 152 lệnh, dùng nhánh F | 76 |

A và B gọi model riêng. C, D, E tái sử dụng dự đoán. Nhánh F chạy một lượt chat cho mỗi đầu vào. Bảng trên chưa tính khởi động, lời gọi kiểm tra nội dung bị sửa hay yêu cầu embedding. Mỗi lệnh có thể mất nhiều phút trên CPU. Xem thời gian của chính máy bạn, không cộng `fetch_ms` hai lần khi so tổng chi phí thí nghiệm.

```bash
python3.12 live/run.py --live --compare qwen3:1.7b
python3.12 live/run.py --live --compare llama3.2:1b
python3.12 live/run.py --live --compare gemma3:1b
python3.12 live/run.py --live --compare qwen3:0.6b --semantic
```

**Ghi chú tái lập.** Các lệnh dùng CPU, nhiệt độ 0, seed 17, cửa sổ cấu hình 2.048 token và trần sinh 80 token. Với Qwen3, `think` đặt thành false. Với model còn lại, trường này được bỏ qua ở phía gửi. Ghi lại cả tag và digest. Chạy từng cấu hình một lần chưa đủ để xếp hạng chất lượng tổng quát. Muốn đo độ ổn định, tạo từng log riêng qua các lần chạy và so cùng mã câu. Không gộp lượt lặp thành khách hàng mới.

### Vì sao Gemma có runtime riêng?

[Lượt đầu](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116201378/job/164480936404) dừng ở bước tải. Sau khi bổ sung phân loại lỗi an toàn, [ba lần tải kế tiếp](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116480592/job/164481806522) đều báo `requires a newer version`. Bộ chạy dùng [Ollama 0.40.26](https://github.com/ollama/ollama/releases/tag/v0.40.26) riêng cho Gemma. Các cấu hình còn lại dùng 0.13.5 để giữ mốc trước. Kiểm tra mức trùng thứ hạng từng câu trong bảng, vì runtime còn chạy cả embedding. Không quy mọi chênh lệch cho kích thước mô hình.

## 3. Thử làm sai rồi kiểm chứng

**Bài A · Phát hiện kết quả không hợp lệ.** Sao chép một tệp đo vào thư mục tạm. Xóa một dòng `PICK`, hoặc thay số token sinh bằng 0. Lệnh `score.py --log` phải dừng. Đọc [test thay đổi bằng chứng](test_comparison.py) để thử thêm trường hợp. Việc kiểm tra nhất quán nội bộ chưa xác minh được nguồn gốc tệp. Hãy đối chiếu với commit và job được dẫn.

**Bài B · So hai chính sách.** Tự lập bảng theo từng câu. Dùng A và C để cô lập tác dụng của kiểm tra sau khi chọn. Với ticket dùng B và C, vì luật ticket nhận đầu vào B. So C với `rules` để xem mô hình mang lại gì. Nếu chỉ đo A và C cho ticket thì bạn đã đổi cả prompt lẫn luật, nên không thể kết luận riêng tác dụng của từng thay đổi.

**Bài C · Chuyển từ câu chữ sang dữ kiện.** Chọn một lỗi. Ghi trường nào có thể kiểm chứng bằng dữ liệu ứng dụng, trường nào cần người dùng trả lời. Ví dụ, muốn phát hiện thu trùng cần đối chiếu số lần thu thành công trên cùng nghĩa vụ thanh toán, tiền tệ và trạng thái hoàn tác. Tách hai thông báo về một khoản thu khỏi hai khoản thu thực sự. Dùng dữ liệu giả, không phát lệnh hoàn tiền.

**Bài D · Tự viết bộ xác nhận tiếp theo.** Trên nhánh riêng, sao chép cấu trúc [X](exam/pairs.json) và [K](exam/tickets.json) rồi viết câu mới trong bản sao. Giữ mã X và K theo đúng nhóm, đừng ghi đè bộ chuẩn trong nhánh dùng để chấm báo cáo đã công bố. Viết câu trước, không dùng lại câu trong ví dụ prompt. Nhờ một người khác kiểm tra nhãn. Chốt mã và dữ liệu ở hai commit độc lập. Chấm bản sao bằng `--exam` rồi `score.py --log` với chính phiên bản dữ liệu ấy.

## 4. Tiêu chí nộp bài

Nộp một [báo cáo thí nghiệm](../projects/experiment.md) và một test làm hỏng được bản cũ. Bảng tự chấm có mười điểm.

| Điểm | Bằng chứng |
|---:|---|
| 2 | Ghi đầu vào giả, nhóm dữ liệu, commit, cấu hình model và thứ tự thử |
| 2 | Phân biệt tìm thiếu nguồn, chọn sai, thiếu điều kiện, lỗi công cụ và thay đổi quyền |
| 2 | Báo đúng cặp, số lọt, số chặn nhầm, đúng đồng thời hai trường ticket, bỏ sót và chuyển thừa |
| 2 | So với luật không dùng LLM chọn nguồn và ít nhất một câu chưa dùng để chỉnh mã |
| 2 | Lập luận phát hành hoặc giữ lại, chỉ ra dữ kiện còn thiếu và cách khôi phục bản trước |

Nếu rò dữ liệu, bỏ qua phân quyền, đánh dấu lỗi dịch vụ thành từ chối đúng hoặc sửa đáp án sau khi đo để nâng điểm thì phải làm lại phần thí nghiệm. Điểm bài tập không cấp quyền vận hành với khách hàng thật.

**Bước tiếp theo** · Dùng [bài thực hành chuyển sang nghiệp vụ mới](study_lab.md) để so các cách biểu diễn quyết định và kiểm tra xem dự đoán thô nào bị bộ lọc loại bỏ.
