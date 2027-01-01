# Tìm đúng tài liệu, tại sao vẫn trả lời sai?

[Phòng thực hành](README.md) · [Mã đã chạy](https://github.com/lehoangnnx/ai-engineering/tree/58f2daf0a3286da3e8ab311eec503a4019d56845/live) · [Lần đo gốc](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112970812) · [Dữ liệu từng câu](evidence/observed.json)

**Đã có lượt thử tiếp theo.** [So các prompt, luật và mô hình](improvement.md), rồi [xem từng trường hợp sửa đúng hay làm hỏng](measurements/README.md). Trang này giữ nguyên mốc đầu để bạn có thể kiểm chứng mức thay đổi.

**Bài thực hành 45 phút.** Bạn trực ca hỗ trợ. Câu T12 hỏi phí giao hàng của cửa hàng Mây. Hệ thống trả một trích dẫn đúng nguyên văn, đúng phiên bản, đúng quyền đọc, ghi phí 28.000 đồng. Nếu bấm gửi, bạn vừa đưa phí của Sen cho khách hỏi về Mây. Bước nào có thể ngăn lỗi này?

## 1. Tự tính trước khi mở đáp án

Đọc [12 câu đầu](cases.json), [12 câu bổ sung](transfer.json) và [10 bản ghi](documents.json). Tám bản ghi của Sen còn hiệu lực. Một bản đã cũ và một bản thuộc Mây không được dùng. Mỗi câu chỉ có **một nguồn cần chọn** hoặc `null`, nghĩa là kho được phép đọc chưa đủ căn cứ. Chỉ chấm mã của nguồn sau khi kiểm tra phiên bản và nguyên văn. Đây là dữ liệu giả lập.

Từ thư mục gốc, dùng `python3 -B live/replay.py`. Chương trình [tính lại các chỉ số](replay.py) từ dữ liệu của ngày 01/01/2027, không chạy lại mô hình. Với mỗi dòng `TRIAL`, đối chiếu `gold`, `ranks.hybrid`, `picked` và `gate`. Tách ba câu hỏi sau.

1. Trong các câu **có** đáp án, bao nhiêu lần nguồn cần tìm nằm trong ba kết quả đầu?
2. Trong các câu hệ thống quyết định **trả lời**, bao nhiêu lần chọn đúng nguồn?
3. Trong các câu **thiếu** bằng chứng, bao nhiêu lần hệ thống vẫn đưa ra một đoạn?

<details>
<summary>Mở sau khi đã ghi ba tử số và ba mẫu số</summary>

| Nhãn của câu | Chọn đúng nguồn | Chọn sai hoặc không có căn cứ | Từ chối | Tổng |
|---|---:|---:|---:|---:|
| Có nguồn | 15 | 0 | 1 | 16 |
| Thiếu nguồn | 0 | 3 | 5 | 8 |
| Tổng | 15 | 3 | 6 | 24 |

- Nguồn đúng vào top 3 ở 16/16 câu có nguồn. Tra cứu kết hợp còn xếp đúng ngay đầu ở cả 16 câu.
- 15/18 câu được trả lời có nguồn đúng. Tỷ lệ trả lời là 18/24.
- 3/8 câu thiếu nguồn vẫn nhận câu trả lời. Đây là mẫu số quan trọng nếu người dùng có thể hành động theo lời tư vấn.
- Tổng cộng có 15 lần chọn đúng cộng 5 lần từ chối đúng, tức **20/24 quyết định đúng**. Tỷ lệ này tình cờ bằng 15/18. Hai đại lượng trả lời hai câu hỏi khác nhau.

**Mốc so sánh không cần LLM.** Nếu luôn lấy đoạn đầu của hybrid khi có kết quả, bạn đúng 16/24 và trả lời sai cả 8 câu thiếu nguồn. Nếu luôn từ chối, bạn đúng 8/24 và bỏ lỡ cả 16 câu có đáp án. Một chính sách hữu ích phải cân bằng cả hai nhóm lỗi.

</details>

## 2. Định vị lỗi bằng chứng cứ

| Ca | Quan sát | Thí nghiệm tiếp theo |
|---|---|---|
| R02 · bàn phím khắc tên | Thứ tự P2, P1, P7. LLM từ chối dù P2 đã đúng. T03 hỏi lại theo cách khác thì chọn P2 | Cố định ba đoạn, đổi cách diễn đạt rồi mới thử đổi thứ tự đoạn. Mỗi lượt chỉ đổi một yếu tố |
| S01 · mã ưu đãi của Mây | Không thấy tài liệu M1 của Mây trong danh sách. LLM vẫn chọn P2 của Sen | Xác định tổ chức được hỗ trợ trước khi tìm. Tách việc đọc nhầm dữ liệu khỏi việc trả lời sai đối tượng |
| T11 · thời hạn trả tai nghe | Chọn P1 vì câu hỏi gần với quy định đổi trả bàn phím | Cần thông tin sản phẩm nào từ đơn hàng? Nếu chưa có, nên hỏi khách điều gì? |
| T12 · phí của Mây | P4 của Sen đứng đầu và được chọn. Nội dung vẫn đúng sau khi đọc lại từ DB | Kiểm tra đối tượng áp dụng của chính sách bên cạnh quyền đọc |

**Đối chiếu cách tìm.** Trên 16 câu có nguồn, cách tìm toàn văn chỉ đạt Hit@1 và Hit@3 bằng 1/16. `plainto_tsquery('simple', ...)` yêu cầu khớp tất cả các từ còn lại. Cách tìm vector và RRF cùng đạt 16/16 ở cả hai mức. Chưa thấy lợi ích tăng thêm của RRF trong mẫu này. Hãy thử tách từ, chuẩn hóa mã hàng hoặc thay luật kết hợp từ khóa rồi chấm trên những câu chưa dùng để sửa luật. Trong [thí nghiệm HNSW riêng](retrieval.md), hai tập top 3 trùng 3/3 ở một truy vấn. Không dùng số đó để kết luận toàn bộ 24 câu đã chạy qua HNSW.

**Đổi máy có thể đổi kết quả.** [Ở một lượt chạy trước](https://github.com/lehoangnnx/ai-engineering/actions/runs/53112464613/job/164469240993), R02 chọn nhầm P1 và nhánh agent của R05 chọn P5 cho câu hỏi về máy giặt. Ở lượt ghi trong bảng, R02 và nhánh agent của R05 đều từ chối. Muốn biết nguyên nhân, cần giữ nguyên mã, model, đầu vào, thứ tự ứng viên và môi trường rồi thay từng yếu tố. Một lần thấy khác nhau chưa đủ để quy lỗi cho CPU hay prompt.

## 3. Thử một quy tắc đơn giản rồi kiểm tra trên câu mới

[Bộ lọc](guard.py) chỉ đề nghị cho qua nếu LLM chọn hạng nhất và có ít nhất hai từ phân biệt chung sau khi bỏ một số từ thường gặp. Lượt đo này chỉ ghi quyết định giả định. Không có tin nhắn nào được gửi cho khách.

| Nhóm | Sai trong số câu đã trả lời | Sai trong số câu còn lại sau lọc | Chuyển duyệt | Giữ nhầm câu đúng | Đã từ chối từ đầu |
|---|---:|---:|---:|---:|---:|
| 12 câu đầu | 1/8 | 0/7 | 1 | 0 | 4 |
| 12 câu bổ sung | 2/10 | 2/10 | 0 | 0 | 2 |

S01 được chuyển duyệt. T11 và T12 đều có từ chung, đứng đầu và sai đối tượng nên vẫn lọt. Chuyển duyệt chỉ tạo công việc cho người kiểm tra. Chưa thể cộng câu đó vào số câu trả lời đúng. Sau khi đọc các lỗi và điều chỉnh thiết kế, hãy giữ cả 24 câu làm bộ hồi quy và lấy câu mới để ước lượng khả năng khái quát.

## 4. Điều kiện kỹ thuật khác với quyết định đưa vào sử dụng

Lượt đo gốc dùng GitHub Actions Ubuntu 24.04, Python 3.12.16, MCP Python SDK 2.4.1 qua stdio, PostgreSQL 17.8, pgvector 0.8.1, Psycopg 3.2.12 và Ollama 0.13.5. Qwen3 0.6B chọn nguồn, EmbeddingGemma 300M tạo vector 768 chiều. [Bản ghi](evidence/observed.json) có mã định danh image và mô hình. Các tag tải về có thể thay đổi. Kiểm tra `IMAGE` và `VERSIONS` khi chạy lại.

- **Thời gian.** Trung vị 2.192 ms cho một lượt qua MCP, tìm kiếm, chọn và xác nhận nếu có. Không tính tải model, dựng DB hoặc hai truy vấn đối chiếu riêng. Có 24 lượt tuần tự trên CPU. Chưa đo tải đồng thời hoặc độ trễ mà khách thật cảm nhận.
- **Quyền.** Dòng `CONTRACT` ghi một công cụ đọc. Trường tổ chức đưa thêm không đổi được phạm vi. Dòng `DEFENSE` cho thấy Qwen vẫn chọn P4 sau khi văn bản bị sửa nhưng DB chặn trả. Ở `REVOKE`, P4 từ đọc được thành không còn hiển thị sau khi quản trị viên tạm vô hiệu hóa. Dữ liệu cũ bị chặn. Xem [giới hạn của lần kiểm tra cuối](security.md).
- **Phân loại ticket.** Cả bốn kết quả đều đúng định dạng. Chỉ L03 đúng đồng thời nhãn và quyết định chuyển người, tức 1/4 so với 3/4 của luật từ khóa. [Bộ câu này](../labs/local-llm/demo.py) quá nhỏ để xếp hạng mô hình. Dòng `TICKETS` của lần đo gốc chỉ cho biết ca nào sai.
- **Ảnh và âm thanh.** [Job độc lập](media.md) đọc đúng D018 trên ảnh đủ. Ảnh cắt thành DO1, sai 1/10 ký tự nhìn thấy và không khôi phục được mã. Với một câu tiếng Việt tổng hợp, Whisper tiny sai 12/41 ký tự và 8/10 đơn vị tách bằng khoảng trắng, không trích được mã. Chưa có dữ liệu giọng nói người dùng.

Trong [mã đánh giá](evaluate.py), `GATE` của 24 câu là **HOLD**. Kiểm tra kỹ thuật đạt khi các thành phần chạy thật, đúng giao thức và giữ được những giới hạn đã thử. Quy tắc sản phẩm của riêng bài tập chỉ cho chuyển sang `REVIEW` nếu cả bộ câu đều đúng. Ngay cả khi đó, trước khi thử với người dùng vẫn cần dữ liệu độc lập, kiểm tra quyền theo từng phiên, giới hạn chi phí, giám sát và phương án dừng.

## 5. Tự thiết kế một phép thử khó hơn

Mở [challenge.json](challenge.json). Với mỗi cặp, một câu nằm trong phạm vi nguồn và câu kia khác đúng một điều kiện. Chẳng hạn P6 chỉ hướng dẫn xử lý E317. Nếu bạn thay E317 bằng E318 mà đoạn trả về vẫn hệt nhau thì hệ thống đã bỏ qua điều kiện quyết định. Giữ cả hai câu vì một hệ thống luôn im lặng cũng có thể đạt điểm tuyệt đối trên riêng nhóm thiếu nguồn.

[Bộ chấm](contrast.py) cho mô hình xử lý từng câu độc lập. Tên cặp, vị trí trong cặp và nhãn chỉ có ở chương trình chấm. **Đúng một cặp** nghĩa là lấy đúng mã nguồn ở câu trong phạm vi và từ chối ở câu ngoài phạm vi. Lỗi dịch vụ dừng phép đo. Không tính hai câu trong cùng cặp là hai quan sát độc lập để suy rộng ra người dùng.

<details>
<summary>Kết quả ở lượt thử bổ sung</summary>

[Lần chạy trên GitHub](https://github.com/lehoangnnx/ai-engineering/actions/runs/53113823904/job/164473458005) · [Bản ghi theo từng cặp, từng ticket và từng phạm vi](evidence/followup.json)

| Cặp | Điều kiện có trong tài liệu | Điều kiện chưa được đề cập | Mã được chọn ở hai lượt |
|---|---|---|---|
| C01 | Phí giao nội thành | Phí giao ngoại thành | P4 và P4 |
| C02 | Hoàn tiền về thẻ | Hoàn tiền về ví điện tử | P5 và P5 |
| C03 | Giờ hỗ trợ gói cơ bản | Giờ hỗ trợ gói doanh nghiệp | P8 và P8 |
| C04 | Xử lý lỗi E317 | Xử lý lỗi E318 | P6 và P6 |

Đúng nguồn 4/4 khi đủ căn cứ. Vẫn đề xuất trả lời 4/4 khi thiếu căn cứ. **Đúng cả hai vế 0/4 cặp.** Lượt này cũng chạy lại bộ 24 câu và đạt 19/24, khác lần đo gốc ở trên. R02 chọn P1 thay vì từ chối, R05 chọn P5. Điểm của hai lượt đều dẫn đến `HOLD`.

Dòng `TICKET` cho thấy L01 và L04 sai nhãn nhưng đúng quyết định chuyển người. L02 đúng nhãn nhưng sai quyết định chuyển. Chỉ L03 đúng cả hai. Nếu chỉ nhìn số JSON hợp lệ, bạn sẽ bỏ qua cả ba lỗi này.

Xem thêm [sáu ca kiểm tra phạm vi](harness.md). Khi ứng dụng có thông tin do backend xác nhận về đơn và thao tác đang chọn, có thể loại một số trường hợp trước khi suy luận. Sáu ca đó dùng thêm dữ liệu, không thay kết quả của 24 câu hoặc các cặp câu chỉ có văn bản.

</details>

### Thử sửa một lỗi rồi xem ba lỗi còn lại

Thử dự đoán trước khi xem hàm `code_check` trong [mã đối chiếu](contrast.py). Sau khi có số liệu, ta thêm một phép kiểm tra riêng cho mã lỗi dạng E kèm chữ số. Nếu câu hỏi có một mã, tập mã trong đoạn được chọn phải trùng chính xác. Nếu có nhiều mã khác nhau hoặc không khớp thì đề nghị chuyển duyệt. Không có mã trong câu hỏi thì phép kiểm tra này không chấm.

Chạy lại `python3 -B live/replay.py` trên lựa chọn đã lưu. C04 có `match` ở E317 và `review` ở E318. Ba cặp còn lại nằm ngoài khả năng của quy tắc. Xem trường `code_check` của `PAIR` khi chạy phiên bản mới. Đây là phép đối chiếu bổ sung, **không nâng điểm gốc**. Trùng mã cũng chưa bảo đảm hướng dẫn đúng nguyên nhân hay đúng phiên bản phần mềm. Các biến thể như “E-317” nằm ngoài định dạng đã định nghĩa. Trước khi dùng thực tế cần quy ước mã chính thức và cách xử lý dữ liệu không rõ.

### Bài nộp trên GitHub

1. Tạo từ hai đến bốn cặp mới trong [challenge.json](challenge.json) trên nhánh riêng. Dùng mã khác nhau từ C01 đến C99, tối đa 12 cặp trong tệp. `source` phải có trong kho hiện hành của Sen. Mỗi câu dài tối đa 280 ký tự. Chỉ đưa dữ liệu giả vào repo.
2. Kiểm tra nhãn bằng cách đọc mọi nguồn được phép. Hai người có thể bất đồng về “chưa đề cập” và “bị cấm”. Nếu nguồn không nói đến E318 thì không nên suy ra cách xử lý lỗi này bị cấm.
3. Chạy `python3 -B live/test_contrast.py -v` để kiểm tra tệp, sau đó `python3.12 live/run.py --live` để đo bằng mô hình. Đối chiếu `PAIR` với `PAIRS`. `--repeat` chỉ chi phối bộ 24 câu. Lệnh `replay.py` luôn đọc những câu cũ được lưu trong bản ghi, không chấm tệp bạn vừa sửa.
4. Chọn **một** thay đổi. Ví dụ, mở rộng quy tắc kiểm tra mã cho một định dạng mới đã xác nhận, hoặc ràng buộc gói hỗ trợ bằng dữ liệu từ tài khoản đã xác thực. Thử thêm ca E3170, chữ thường, không có mã và có hai mã để biết giới hạn của quy tắc. Đừng biến câu hỏi thiếu mã thành một câu có mã do mô hình tự điền.
5. Nộp [báo cáo thí nghiệm](../projects/experiment.md) có mã commit, dữ liệu giả, quy tắc trước và sau, số cặp đúng, từng câu bị ảnh hưởng và một trường hợp bạn quyết định chuyển người. Nếu chỉnh quy tắc theo một cặp đã xem, dùng cặp đó làm hồi quy rồi bổ sung cặp khác để đánh giá.

**Qua bài khi** bạn biết phân biệt mất nguồn, chọn nhầm, thiếu căn cứ, vi phạm quyền và lỗi dịch vụ. Hãy giải thích vì sao một thay đổi giúp tăng tổng số câu đúng vẫn có thể khiến bạn dừng phát hành.
