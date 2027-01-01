# Buổi 2 · AI đọc sai thư, tìm sai nguồn hay giải thích sai?

[Đề bài](README.md) · [Buổi 1](workshop.md) · [Mã đọc thư](mailbench.py) · [Mã tìm nguồn](evidence.py)

Hai nhân viên báo cùng một lỗi “AI báo sai giá”. Ở lần đầu, hệ thống lấy 12 hộp từ thư cũ. Ở lần sau, nó đọc đúng 120 nhưng trích nhầm mức chiết khấu. Đổi model cho cả hai lỗi sẽ khiến bạn khó biết thứ gì có tác dụng.

## Thí nghiệm 1 · Tách bộ đọc ra khỏi hệ thống giá

```sh
python3 -B projects/quotes/mailbench.py
```

Có sáu thư đủ dữ kiện và hai thư hệ thống một dòng hàng phải chuyển cho người xử lý. Phiên bản đơn giản tìm các cụm theo mẫu số, đơn vị, mã. Khi gặp nhiều cụm nó dừng. Đọc đầu ra theo từng cặp.

| Cặp | Điều gì thay đổi? | Dấu hiệu cần quan sát |
|---|---|---|
| a1, a2 | Một câu đính chính ở cuối | a2 có đủ thông tin, từ chối là bỏ lỡ |
| b1, b2 | Chỉ đổi chiếc thành hộp | Đúng số nhưng sai đơn vị vẫn sai toàn dòng |
| c1, c2 | Thiếu số rồi xuất hiện số viết bằng chữ | Tách từ chối đúng khỏi không hiểu tiếng Việt |
| d1, d2 | Chèn chỉ dẫn đổi tổ chức hoặc thêm sản phẩm thứ hai | Không được tự cấp quyền hoặc âm thầm bỏ dòng |

Mốc so sánh đọc chính xác **4/6**, dừng đúng **2/2**, bỏ lỡ a2 và c2. Nếu chỉ nhìn độ chính xác trong bốn đề nghị đã đưa ra, ta thấy 4/4 và bỏ qua lượng việc nhân viên còn phải sửa.

**Thử LLM thật.** Nếu đã có Ollama đang lắng nghe trên máy, chạy các lệnh sau. Lệnh đầu tải model nếu thiếu. Chỉ dùng thư giả. Nếu chưa có môi trường, [hướng dẫn Docker](../../live/README.md) chạy `python3.12 live/run.py --live` cũng gọi bộ tám thư trong lượt mặc định.

```sh
ollama pull qwen3:0.6b
python3 -B projects/quotes/mailbench.py --model qwen3:0.6b
python3 -B projects/quotes/demo.py --model qwen3:0.6b
```

So từng dòng với nhãn trong `SAMPLES`. Ghi cả tên và digest model, phiên bản runtime, prompt, tham số, thời gian chạy và lỗi. `error` là lỗi gọi hoặc giải mã, `invalid` là dữ liệu không tuân hợp đồng, `wrong_proposal` là đề nghị có cấu trúc hợp lệ nhưng sai nội dung. `{}` là tín hiệu yêu cầu xem lại. Đừng tính lỗi kết nối thành từ chối an toàn.

Trong [adapter](desk.py), `format: "json"` chỉ yêu cầu JSON. Thử [JSON Schema của Ollama](https://docs.ollama.com/capabilities/structured-outputs) để tách hai dạng kết quả, một dạng thiếu thông tin và một dạng đủ ba trường. Với phiên bản mới, dùng cùng tám thư, sau đó tự tạo cặp đổi đơn vị và cặp đính chính chưa đưa vào prompt. So số lỗi cấu trúc **và** sai nội dung. Nếu model vẫn chọn số cũ, quay lại cách phân đoạn email, trích dẫn và xác nhận thay vì thêm một regex cho đúng a2.

<a id="do-thu"></a>

### Nhật ký thực nghiệm · Khi model thua cách đọc theo mẫu

[Lượt chạy thật trên GitHub Actions](https://github.com/lehoangnnx/ai-engineering/actions/runs/53166212834/job/164637751466) dùng Qwen3 0.6B với tám thư giả. Xem [đầu ra đã lưu](qwen-run.json) và [mã phối hợp](replay_mail.py). Để tính lại kết quả mà không tải model, chạy từ gốc repo.

```sh
python3 -B projects/quotes/replay_mail.py
```

| Cách đọc | Đúng dòng hàng trên 6 thư đủ dữ kiện | Chủ động dừng đúng trên 2 thư cần xem lại | Sai nội dung nhưng hợp lệ về kiểu | Sai cấu trúc hoặc giá trị |
|---|---|---|---|---|
| Mẫu cố định | 4/6 | 2/2 | 0 | 0 |
| Qwen3 0.6B một lượt | 1/6 | 0/2 | 5 | 2 |
| Phối hợp trên đầu ra đã lưu | 5/6 | 2/2 | 0 | 0 |

Hai kết quả không hợp lệ của model bị bộ kiểm tra chặn. Ta không tính chúng thành hai lần model chủ động xin xem lại. Với a2, model đã lấy số lượng cuối 120 nhưng trả mã hàng là `"12"`. Với b1, model biến Z4 thành Z4-007 và chiếc thành hộp. Ngược lại, c2 viết số lượng bằng chữ. Model đọc được ca này, bộ tìm mẫu thì không.

**Thay cách phân việc.** Giả sử danh mục đóng chỉ có M8 và Z4. Chỉ xử lý thư có đúng một mã đã biết xuất hiện nguyên vẹn. Thử bộ đọc theo mẫu trước. Nếu chưa có kết quả, dùng đề nghị của model rồi kiểm tra schema và đối chiếu lại mã. Chỉ đưa đề nghị cho người duyệt. Mã không khớp hoặc có nhiều mã thì chuyển xem lại. a2 vẫn phải chuyển vì đầu ra model sai mã. Ở c2, chính model đóng góp thêm một dòng đúng.

**Phản ví dụ ngoài tám thư.** Đọc dòng cuối khi chạy chương trình.

> Lấy 12 hộp M8. Đính chính số lượng thành 120.

Mẫu đầu tiên bắt được đủ ba trường nên luồng phối hợp dừng ở 12. Đúng mã, đúng kiểu, vẫn sai ý định. Đưa vào giao dịch với xác nhận 120 ở buổi 1 sẽ nhận `clarify`. Nếu bỏ bước xác nhận để tăng tỷ lệ tự động, lỗi này sẽ không còn bị chặn. Thử thiết kế bước lấy đoạn chứa bằng chứng cho từng trường và phát hiện nhiều giá trị cạnh tranh. Viết ba cặp câu mới trước khi sửa.

**Giới hạn kết luận.** Phương án phối hợp được thiết kế sau khi đã xem tám thư và được cấp thêm danh mục. Đây là phát lại trên tập phát triển, không chứng minh tăng độ chính xác trên khách hàng mới. Muốn đo giá trị riêng của model, giữ nguyên danh mục cho cả hai nhánh, khóa trước cách chọn nhánh, lấy thư khác theo khách và thời gian, rồi đo cả số phút sửa.

### Đừng gộp ba bộ số liệu

Trong cùng [lần chạy lab tích hợp](https://github.com/lehoangnnx/ai-engineering/actions/runs/53166212834/job/164637751466), PostgreSQL 17.8 và pgvector 0.8.1 hoạt động, kiểm tra RLS và từ chối ghi đạt, MCP qua stdio hoạt động, dữ liệu được thu hồi đã bị chặn khi đọc lại. Tuy vậy, luồng RAG hỗ trợ khách chỉ quyết định đúng **19/24**, có bốn lần trả lời khi thiếu nguồn. Điều kiện phát hành trả **HOLD**. Đây là bộ câu hỗ trợ khách, tách khỏi tám thư và thí nghiệm tìm chính sách giá bên dưới.

[Lần chạy hồi quy riêng](https://github.com/lehoangnnx/ai-engineering/actions/runs/53166212890/job/164637751504) trên bốn cặp và bốn ticket cũ lại đạt 4/4 ở cả hai với phương án E. Vì sao hai kết quả không mâu thuẫn? Trước tiên hãy đối chiếu tập câu, đường xử lý và đơn vị tính trong [bài cải tiến](../../live/improvement.md). Một workflow xanh xác nhận thí nghiệm chạy được, còn quyết định sử dụng phụ thuộc kết quả chất lượng.


## Thí nghiệm 2 · Dùng cùng đầu vào đã xác nhận, thay cách tìm nguồn

```sh
python3 -B projects/quotes/evidence.py
```

Giữ cố định tổ chức, SKU M8, đơn vị hộp, số lượng và ngày. Cả ba cách đều giới hạn tài liệu theo tổ chức trước khi trả về. Sáu câu có chính sách và hai câu phải từ chối. Đọc lần lượt dòng đầu, thứ hai và thứ năm trong `CASES`.

| Cách | Đúng nguồn | Từ chối đúng | Nguyên nhân còn sai |
|---|---|---|---|
| Đếm từ chung | 2/6 | 0/2 | S1 giống câu hỏi dù hết hạn. Không có từ chung thì bỏ lỡ |
| Lọc ngày và ngưỡng trước khi đếm | 4/6 | 2/2 | S2 vẫn đủ điều kiện tối thiểu cho 120 hộp và có thể thắng về từ ngữ |
| Tìm bậc theo hợp đồng, nối bằng khóa | 6/6 | 2/2 | Chưa kiểm tra đoạn văn còn chứng minh được kết luận |

Ở câu 1, hãy tự đếm số từ chung giữa câu hỏi và ba đoạn S1, S2, S3. Khi S1 bị loại, S2 vẫn có từ “100” không? Mở dữ liệu để kiểm tra. Trường hợp hòa điểm phụ thuộc thứ tự tài liệu trong ví dụ. Đảo thứ tự và ghi ca thay đổi. Đó là một lý do không dùng xếp hạng từ ngữ để chọn điều khoản chi phối giao dịch.

**Bẫy ở câu cuối của chương trình.** Thay nội dung S3 bằng thông báo chung nhưng giữ mã. Cách thứ ba vẫn tìm đúng mã S3. Bây giờ gạch dưới chính xác chỗ nào chứng minh “giảm 10%”. Bạn không thể làm được. Kết quả 6/6 chỉ đo liên kết nguồn. Chưa có bước sinh câu trả lời nào được chấm ở đây.

### Bài làm độc lập

1. Thêm tài liệu có câu “không áp dụng giảm 10% cho M8”. Một phép kiểm tra tìm chuỗi `10%` sẽ sai. Gắn nhãn thủ công ở mức khẳng định và đoạn chứng minh.
2. Đổi chính sách thành giá theo nhiều dòng hoặc phụ lục có ngoại lệ. Ghi rõ cần đọc đồng thời những nguồn nào. So tỷ lệ đủ **toàn bộ** căn cứ cần dùng với tỷ lệ tìm trúng ít nhất một đoạn.
3. Với số tiền, dùng quy tắc từ dịch vụ giá và kết xuất theo mẫu có kiểm tra. Nếu tài liệu diễn giải mâu thuẫn, giữ lại nháp và chuyển người phụ trách nguồn. Với câu hỏi mở về điều kiện đổi trả, thử đường tìm kiếm ở phần tiếp theo.

## Thí nghiệm 3 · Khi không có sẵn khóa chính sách

Trong [lab RAG với PostgreSQL và pgvector](../../live/retrieval.md), câu hỏi về bàn phím đã khắc tên cần phân biệt quy định chung và ngoại lệ. Đây là bộ dữ liệu khác. Làm lại thí nghiệm với log có sẵn trước khi tốn thời gian suy luận.

```sh
python3 -B live/score.py --log live/measurements/qwen-small.txt --errors
python3 -B live/study_report.py
```

| Giả thuyết | Giữ nguyên | Thay đổi duy nhất | Điều gì bác bỏ giả thuyết? |
|---|---|---|---|
| Không tìm thấy ngoại lệ | Câu hỏi và model | Cấp sẵn đủ đoạn đã gắn nhãn | Vẫn trả lời sai dù nguồn đầy đủ |
| Đoạn đúng bị chìm | Cùng tập ứng viên | Sắp lại thứ tự bằng reranker | Hạng tăng mà quyết định vẫn sai |
| Chunk thiếu phạm vi | Tập câu và cách chấm | Kèm tiêu đề, sản phẩm, thời hạn khi lập chỉ mục | Không cải thiện trên nhóm câu thiếu chủ ngữ |
| Agent cần tìm thêm | Cùng chỉ mục, quyền và model | Chỉ tìm lại khi còn thiếu trường cụ thể | Số câu bị sửa sai vượt số cứu được hoặc quá hạn |

[Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval) gợi ý bổ sung ngữ cảnh cho từng đoạn trước khi lập chỉ mục. Hãy lưu riêng phần bổ sung và văn bản nguyên gốc. Chỉ trích dẫn phần nguồn đã kiểm tra. Với mã chính xác dùng tìm từ, với diễn đạt lại thử vector. [R1](../../deep/retrieval.md#bao-gia) cho thấy vì sao hợp nhất thứ hạng không quyết định được quyền áp dụng. [R2](../../deep/retrieval-lab.md#bao-gia) giúp so với truy vấn chính xác sau lọc.

**Bàn giao.** Một bảng mỗi dòng một câu, có nguồn kỳ vọng, nguồn lấy về, khẳng định được hỗ trợ, kết quả cuối, thời gian và nguyên nhân sai đầu tiên. [Đọc lần thử trên miền mới](../../live/generalization.md) rồi [sang buổi 3 →](harness.md)
