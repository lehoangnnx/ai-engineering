# 12 · Từ script tới dịch vụ AI chịu được lỗi

**Học sâu** · [Khôi phục agent bằng SQLite](../agents/05-durability.md)

[Trang chủ](../README.md) · Cần biết hàm Python, kiểu dữ liệu, lỗi tích hợp và tool calling.

**Mục tiêu.** Thiết kế API, đặt deadline và giới hạn đồng thời, phân biệt proxy chậm với worker quá tải, bảo vệ thao tác ghi trước retry.

## 1. Chọn giao diện theo cách người dùng chờ

Một thao tác phân loại ngắn có thể dùng HTTP đồng bộ. Một yêu cầu trích thông tin từ hàng trăm tệp nên có tài nguyên công việc để theo dõi. Trả lời theo dòng giúp người dùng thấy token sớm hơn nhưng thời gian đầu ra đầy đủ vẫn phải đo riêng.

| Giao diện minh họa | Ý nghĩa | Lỗi thường bị bỏ quên |
|---|---|---|
| `POST /v1/triage` | Nhận văn bản, trả nhãn và trạng thái fallback | Provider trả lời đúng cú pháp nhưng không hợp lệ |
| `POST /v1/jobs` | Xác nhận tiếp nhận với HTTP 202 và ID sau khi lưu bền vững | Client retry ngay sau khi mất phản hồi |
| `GET /v1/jobs/{id}` | Đọc trạng thái và kết quả trong đúng tenant | Người dùng biết ID của nhau |
| `POST /v1/jobs/{id}/cancel` | Đề nghị hủy, trả trạng thái quan sát được | Worker đã gọi nhà cung cấp trước khi nhận hủy |

Nếu dùng FastAPI, mô hình Pydantic ở biên HTTP giúp xác thực trường và sinh mô tả. Kiểm tra nghiệp vụ và quyền dựa trên dữ liệu tin cậy cần thực hiện riêng. Đơn vị tiền là số nguyên với đơn vị ghi tường minh. Đặt giới hạn request, số phần tử, token đầu vào và tổng dung lượng file.

## 2. Async không tự làm tăng năng lực hệ thống

`await` nhường quyền cho event loop khi một tác vụ chờ I/O. Gọi hàm chặn hoặc tính toán CPU nặng ngay trong coroutine vẫn có thể giữ event loop. Giới hạn song song theo năng lực downstream. Hàng đợi cũng phải có giới hạn, nếu không request sẽ chết vì chờ trước khi được xử lý.

```python
import asyncio

async def run():
    limiter = asyncio.Semaphore(2)
    current = peak = 0

    async def call(i):
        nonlocal current, peak
        async with limiter:
            current += 1
            peak = max(peak, current)
            try:
                await asyncio.sleep(0.005)  # giả lập I/O
                return i * i
            finally:
                current -= 1

    tasks = [call(i) for i in range(5)]
    result = await asyncio.wait_for(asyncio.gather(*tasks), timeout=2)
    assert result == [0, 1, 4, 9, 16]
    assert peak == 2 and current == 0
    print("Số lượt đồng thời cao nhất", peak)

asyncio.run(run())
```

Ví dụ chạy bằng Python trong terminal. Với notebook đã có event loop, thay dòng cuối bằng `await run()`. Semaphore này chỉ có hiệu lực trong một process. Với 4 replica, mỗi replica cho 2 lượt, tổng có thể đến 8. Semaphore không phải rate limiter theo phút. Đoạn trên tạo trước mọi coroutine, nên khi đầu vào rất lớn hãy dùng queue hữu hạn với số worker cố định.

## 3. Tính nhẩm công suất và thời gian

Trong trạng thái ổn định, số yêu cầu trung bình cùng tồn tại xấp xỉ tốc độ hoàn thành nhân thời gian trung bình trong cùng ranh giới đo. Với 15 request/giây và 2 giây trung bình cho một lần gọi, có khoảng 30 request đang xử lý nếu mỗi request gọi đúng một lần. Đây là giá trị trung bình, chưa có dự phòng cho burst, tail latency, giới hạn token hoặc retry.

Giả sử deadline đầu cuối 3.000 ms. Cấp 200 ms cho auth và đọc dữ liệu, 450 ms cho retrieval, 2.000 ms cho model, 150 ms để kiểm output và ghi kết quả, 200 ms dự phòng. Nếu lần đầu đã tiêu 2.700 ms, retry với timeout 2.000 ms sẽ phá deadline. Tính thời gian còn lại bằng đồng hồ đơn điệu và truyền ngân sách xuống từng tầng.

- **Timeout** giới hạn thời gian chờ. Client hết thời gian không chứng minh phía nhận đã hủy công việc.
- **Retry** chỉ áp dụng khi lỗi có thể phục hồi và việc gọi lại an toàn. Tôn trọng hướng dẫn giãn nhịp của provider. Thêm độ lệch ngẫu nhiên để nhiều client không gọi lại cùng lúc.
- **Backpressure** giới hạn việc mới khi tài nguyên đầy. Có thể trả trạng thái quá tải rõ ràng hoặc chuyển sang xử lý sau nếu sản phẩm cho phép.
- **Fallback** cần phân quyền và chính sách dữ liệu tương đương. Không tự chuyển dữ liệu sang nhà cung cấp chưa được phê duyệt.

## 4. Worker bị mất phản hồi

```mermaid
flowchart TD
  A["Client gửi khóa K"] --> B{"Đã ghi nhận K trong tenant?"}
  B -->|Chưa| C["Ghi job và outbox trong cùng giao dịch"]
  B -->|Rồi| D{"Cùng nội dung?"}
  D -->|Có| E["Trả trạng thái đã lưu"]
  D -->|Khác| F["Từ chối dùng lại khóa"]
  C --> G["Worker gọi dịch vụ với K"]
  G --> H{"Biết kết quả?"}
  H -->|Có| I["Lưu biên nhận"]
  H -->|Không| J["Tra trạng thái hoặc đối soát"]
```

Dùng unique constraint theo tenant và khóa để hai request đồng thời không cùng tạo job. Outbox ghi ý định gửi sự kiện trong cùng giao dịch với job. Tiến trình xuất sự kiện có thể gửi lại sau sự cố. Consumer vẫn cần xử lý trùng. Khi một dịch vụ khác sở hữu side effect, một unique constraint tại hệ thống của bạn không đảm bảo dịch vụ đó chỉ thực hiện một lần.

## Bài tập

1. Ba tầng đều cho 3 lần thử **tính cả lần đầu**. Trong tình huống xấu nhất một request tạo bao nhiêu lần gọi cuối?
2. Một luồng stream hỏng sau khi hiển thị nửa câu. Làm sao để tránh người dùng coi đoạn đó là xác nhận giao dịch?
3. Chạy ca A09 trong [lab B](../labs/approval-agent/README.md). Chỉ ra đâu là số request và đâu là số hiệu ứng.

<details><summary>Đáp án</summary>

Có thể lên tới 3 × 3 × 3 = 27. Chọn một tầng sở hữu retry và ràng buộc tổng deadline. Đánh dấu nội dung chưa hoàn tất, hiển thị trạng thái nghiệp vụ từ bản ghi đã xác nhận. A09 có hai lần gọi gateway nhưng một dòng sổ vì gateway mô phỏng hỗ trợ chống lặp.

</details>

**Qua bài khi** tính được công suất trung bình, mô tả tình huống mô phỏng hỏng sau commit và phân biệt ba loại giới hạn là đồng thời, tốc độ và ngân sách token.

## Đọc sâu

- [FastAPI · Request body](https://fastapi.tiangolo.com/tutorial/body/)
- [FastAPI · Concurrency và async](https://fastapi.tiangolo.com/async/)
- [Python · Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html)
- [AWS · Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

<!-- nav -->

---

[← Bài 11](11-protocols.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 13 →](13-mlops.md)

**Kiểm tra sau bài** · Mô phỏng lỗi trước và sau commit trên cùng một đầu vào. [Tự ôn 12](../practice/README.md) với lệnh `python3 practice/study.py --topic 12 --quiz` từ gốc repo.
