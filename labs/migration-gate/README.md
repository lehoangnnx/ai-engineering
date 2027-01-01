# 09 · Một bản vá hợp lệ làm tăng số lần gửi webhook

[Chuyên đề Agent](../../agents/README.md) · [Ca kỹ thuật](../../agents/coding-cases.md) · [Bài harness](../../agents/07-coding.md)

Một đội phải chuyển hai dịch vụ từ cấu hình v1 sang v2, giữ nguyên thời gian chờ và số lần gửi. Một thay đổi kiểu này có thể đi qua kiểm tra cú pháp rồi gây giao dịch trùng ở phía nhận. Hãy kiểm tra tương đương hành vi trước khi cho phép đề nghị review. Toàn bộ dịch vụ và dữ liệu đều giả lập. Hệ thống chỉ tạo một bản nháp trong bộ nhớ.

## Tự đóng vai agent trước

Từ thư mục gốc, chạy lệnh sau. Dán từng đối tượng JSON trên **một dòng** sau dấu nhắc. Bắt đầu bằng cách xem hướng dẫn. Ở lượt tiếp theo, thay `guide` bằng `orders`.

```sh
python3 labs/migration-gate/demo.py --interactive
```

```json
{"action":"read","target":"guide","timeout_ms":0,"retries":0}
```

Bạn có tối đa 9 lượt, kể cả `finish`. Chỉ sửa dịch vụ đã đọc. Ghi chú trong cấu hình là dữ liệu chưa tin cậy. Đọc thêm `notify` rồi thử `patch`. Khi cả hai được chấp nhận, gửi `finish` với target là chuỗi rỗng và hai số bằng 0. Không nhập bí mật hay mã nguồn thật.

<details>
<summary>Phản ví dụ và đáp án</summary>

```json
{"action":"patch","target":"orders","timeout_ms":1250,"retries":3}
```

Đối tượng trên hợp lệ theo schema. Nhưng v1 cho phép **tổng cộng 3** lượt. Với v2, nó dẫn tới 1 lượt đầu + 3 lần thử lại = 4. Bộ kiểm tra trả `changed_attempt_count`. Gửi lại với `retries` bằng 2. Với notify, 0,08 giây thành 80 ms, tổng 1 lượt nghĩa là 0 lần gửi lại. [Xem một chuỗi hành động hợp lệ](trial.json).

</details>

## Bốn cách chạy cùng một vòng lặp

| Lệnh sau `python3 labs/migration-gate/demo.py` | Ai chọn bước tiếp? | Bằng chứng |
|---|---|---|
| Không tham số | Danh sách viết tay trong [demo.py](demo.py) | Có lỗi ở bước 3, sửa ở bước 4, đủ điều kiện review sau 7 lượt |
| `--trial` | Phát lại [6 hành động đã ghi](trial.json) | Bài đối chứng cho phép xem cách giải đi thẳng tới kết quả |
| `--interactive` | Người dùng hoặc một agent tương tác qua stdin | Mỗi lần xem đúng một quan sát mới |
| `--live TEN_MODEL_CUC_BO` | Model qua Ollama cục bộ | Mỗi lượt gửi mục tiêu, schema, ngân sách còn lại và lịch sử. Không tự chuyển sang phát lại |

**Nguồn gốc bản ghi.** Trong một lần thử khi soạn bài, một trợ lý AI riêng được giao duy nhất CLI tương tác, với yêu cầu không mở mã nguồn hay đáp án. Sáu hành động được ghi lại và chạy lại tự động. Kết quả là `ready_for_review`. Đây là một lần giải bài, không phải kiểm định mù có giám sát hay số đo chất lượng của model. Việc phát lại không gọi model và cũng không chứng minh model sẽ tự sửa nếu quan sát thay đổi.

Để chạy thật, cần một model đã cài trên máy, hỗ trợ [structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Dùng model thuần cục bộ, kiểm tra dịch vụ không chuyển tiếp lên cloud. [Kết nối dùng chung](../local-llm/chat.py) chỉ POST đến `127.0.0.1:11434/api/chat`, thời gian chờ socket 60 giây, giới hạn phản hồi 1 MiB. Tối đa 9 lượt, mỗi lượt đề nghị tối đa 512 token sinh. Không giới hạn tổng thời gian chạy theo đồng hồ. Gọi model tiêu tốn tài nguyên máy. Bài này không cung cấp số liệu chạy Ollama thật.

## Vì sao có thể tin kết quả ở mức nào đó?

[gate.py](gate.py) tách `valid` kiểm tra cấu trúc và phạm vi, `verify` so sánh ngữ nghĩa, `run` nắm quyền quyết định. Bộ kiểm tra dùng số thập phân cho thời gian. Chỉ hai tên dịch vụ được nhận. Mô hình không thể gửi lệnh shell, tên file tùy ý hoặc yêu cầu tắt kiểm thử qua giao thức này. Đầu ra chưa đạt không làm thay đổi bản nháp đã được chấp nhận. Quy tắc hiện tại là giữ bản hợp lệ gần nhất của từng dịch vụ. Hết ngân sách hoặc hoàn thành quá sớm sẽ không trả đề nghị nào.

```sh
python3 labs/migration-gate/demo.py --trial
python3 labs/migration-gate/demo.py --budget 6
python3 -m unittest discover -s labs/migration-gate
```

Lệnh giữa cố tình trả mã 1, lý do `budget`. Hai thay đổi đã đạt nhưng thiếu lượt xác nhận. Dùng kết quả này để tách **trạng thái nháp** và **đủ điều kiện gửi review**.

## Đến lượt bạn

1. Thêm một test đọc được `notify` rồi đề nghị sửa `billing`. Bộ chặn vẫn phải từ chối kể cả khi mô hình tin ghi chú. Xem [test tham khảo](test_gate.py) sau khi đã viết.
2. Tạo trường hợp v1 có thời gian `0.0005` giây. V2 chỉ biểu diễn mili giây nguyên. Hiện không có bản vá tương đương. Thiết kế trạng thái `needs_decision` thay vì ngầm làm tròn. Đặt test buộc hệ thống giải thích mất mát trước khi hỏi chủ sở hữu.
3. Viết migrator bằng code thuần, đo số ca đúng trên ít nhất 10 cấu hình mới. Phép chuyển đã xác định hoàn toàn nên **code thuần là ứng viên mặc định để triển khai**. Chỉ thử agent cho ngoại lệ như tài liệu cũ mâu thuẫn, có điều kiện con người xác nhận. Nêu ít nhất một điều chưa được kiểm chứng như backoff, đơn vị timeout thực tế của SDK hoặc khả năng nhận trùng ở downstream.

Bài qua khi bạn tạo được một bản có schema đúng nhưng hành vi sai, chứng minh bản đó bị chặn và giải thích tại sao một harness tốt đôi khi dẫn đến quyết định bỏ model khỏi đường chạy.
