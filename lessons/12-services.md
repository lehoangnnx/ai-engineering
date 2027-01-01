# 12 · Từ script tới dịch vụ AI chịu được lỗi

**12/40** · [← 11](11-protocols.md) · [Mục lục](../practice/map.md#chang-2) · [13 →](13-mlops.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Timeout xảy ra trước hay sau khi lưu?](#bao-gia)

Cần biết hàm Python, kiểu dữ liệu, lỗi tích hợp và tool calling.

**Mục tiêu.** Thiết kế API, phân bổ thời gian cho từng bước và giới hạn số yêu cầu xử lý cùng lúc. Bạn sẽ học cách xác định nơi gây chậm và tránh ghi trùng khi gửi lại yêu cầu.

## 1. Chọn giao diện theo cách người dùng chờ

Một thao tác phân loại ngắn có thể dùng HTTP đồng bộ. Khi cần trích thông tin từ hàng trăm tệp, hãy trả về một mã công việc để người dùng theo dõi tiến độ. Với trợ lý hội thoại, gửi dần từng phần câu trả lời (streaming) giúp người dùng bắt đầu đọc sớm. Vẫn cần đo thời gian đến khi nhận đủ câu trả lời.

| Giao diện minh họa | Ý nghĩa | Lỗi thường bị bỏ quên |
|---|---|---|
| `POST /v1/triage` | Nhận văn bản, trả nhãn và cho biết có dùng phương án dự phòng hay không | Dịch vụ trả đúng cú pháp nhưng sai quy tắc nghiệp vụ |
| `POST /v1/jobs` | Xác nhận tiếp nhận với HTTP 202 và ID sau khi lưu bền vững | Ứng dụng gửi lại yêu cầu ngay khi mất phản hồi |
| `GET /v1/jobs/{id}` | Đọc trạng thái và kết quả trong đúng tenant | Người dùng biết ID của nhau |
| `POST /v1/jobs/{id}/cancel` | Đề nghị hủy, trả trạng thái quan sát được | Worker đã gọi nhà cung cấp trước khi nhận hủy |

Nếu dùng FastAPI, bạn có thể khai báo cấu trúc dữ liệu bằng Pydantic để kiểm tra các trường ngay khi nhận yêu cầu HTTP và tạo tài liệu mô tả API. Kiểm tra nghiệp vụ và quyền dựa trên dữ liệu tin cậy cần thực hiện riêng. Lưu số tiền dưới dạng số nguyên và ghi rõ đơn vị, chẳng hạn 50.000 đồng. Giới hạn kích thước yêu cầu, số phần tử, số token đầu vào và tổng dung lượng tệp.

## 2. Async không tự làm tăng năng lực hệ thống

Khi một tác vụ phải chờ dữ liệu, `await` cho phép vòng lặp sự kiện (event loop) chạy các tác vụ khác. Một hàm đồng bộ chạy lâu vẫn có thể chặn cả vòng lặp. Hãy giới hạn số lần gọi đồng thời theo sức tải của dịch vụ nhận yêu cầu. Nếu không giới hạn độ dài hàng đợi, yêu cầu có thể hết hạn ngay khi còn đang chờ.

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

Ví dụ chạy bằng Python trong terminal. Với notebook đã có event loop, thay dòng cuối bằng `await run()`. Ở đây, semaphore giới hạn số tác vụ chạy cùng lúc trong một tiến trình. Nếu có bốn tiến trình, mỗi tiến trình cho phép hai lượt đồng thời, tổng số có thể lên đến tám. Không có giới hạn số lượt mỗi phút. Ví dụ tạo trước mọi coroutine. Với đầu vào lớn, hãy dùng hàng đợi có sức chứa hữu hạn và một số cố định các tác vụ xử lý (worker).

## 3. Tính nhẩm công suất và thời gian

Trong trạng thái ổn định, số yêu cầu trung bình cùng tồn tại xấp xỉ tốc độ hoàn thành nhân thời gian trung bình trong cùng ranh giới đo. Nếu mỗi yêu cầu chỉ gọi mô hình một lần, tốc độ 15 yêu cầu mỗi giây và thời gian gọi trung bình 2 giây tương ứng với khoảng 30 lượt gọi đang diễn ra. Dự toán này chưa tính lúc lưu lượng tăng đột biến, những lượt chậm bất thường, giới hạn token hay việc thử lại.

Giả sử toàn bộ yêu cầu phải hoàn tất trong 3.000 ms. Dành 200 ms để xác thực và đọc dữ liệu, 450 ms để truy xuất tài liệu, 2.000 ms để gọi mô hình, 150 ms để kiểm tra đầu ra và ghi kết quả, 200 ms để dự phòng. Nếu lượt đầu đã mất 2.700 ms, chỉ còn 300 ms. Cho phép lượt thử lại chờ tới 2.000 ms sẽ khiến yêu cầu có nguy cơ quá hạn. Tính thời gian còn lại bằng đồng hồ đơn điệu và truyền ngân sách xuống từng tầng.

- **Timeout** giới hạn thời gian chờ. Bên gửi đã ngừng chờ nhưng bên nhận có thể vẫn đang xử lý.
- **Retry** chỉ áp dụng khi lỗi có thể phục hồi và việc gọi lại an toàn. Tuân thủ thời gian chờ mà nhà cung cấp đề nghị. Thêm độ trễ ngẫu nhiên để các ứng dụng không đồng loạt thử lại.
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

Đặt ràng buộc duy nhất trên cặp mã tổ chức và khóa nghiệp vụ để hai yêu cầu đồng thời không tạo hai công việc cho cùng một thao tác. Trong cùng giao dịch, lưu cả công việc lẫn sự kiện cần gửi vào bảng outbox. Sau sự cố, tiến trình phát sự kiện có thể gửi lại nên bên nhận cần nhận biết bản trùng. Nếu một dịch vụ khác thực hiện thao tác ghi, ràng buộc tại cơ sở dữ liệu của bạn chưa đủ để ngăn dịch vụ đó ghi hai lần.

**Thử ngắt ở hai thời điểm.** Dùng cùng khóa K, cùng số tiền và hai cơ sở dữ liệu rỗng độc lập. Lần thứ nhất, buộc giao dịch rollback trước commit. Lần thứ hai, bỏ phản hồi sau commit. Cả hai đều báo timeout ở client. Dự đoán số dòng ở phía nhận ngay sau lỗi và sau khi gửi lại K. Thử đổi số tiền nhưng giữ K. Ghi rõ bên nào có quyền kiểm tra sổ. Xem cách [AWS gắn khóa với ý định của bên gọi](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/).

## Bài tập

1. Ba tầng đều cho 3 lần thử **tính cả lần đầu**. Trong tình huống xấu nhất một request tạo bao nhiêu lần gọi cuối?
2. Một luồng stream hỏng sau khi hiển thị nửa câu. Làm sao để tránh người dùng coi đoạn đó là xác nhận giao dịch?
3. Chạy ca A09 trong [lab B](../labs/approval-agent/README.md). Đếm riêng số lần gọi dịch vụ và số lần dữ liệu thực sự thay đổi.

<details><summary>Đáp án</summary>

Có thể lên tới 3 × 3 × 3 = 27. Chỉ cho phép một tầng thử lại và giới hạn tổng thời gian xử lý. Đánh dấu nội dung chưa hoàn tất, hiển thị trạng thái nghiệp vụ từ bản ghi đã xác nhận. Trong A09, cổng giao dịch giả lập nhận hai lần gọi nhưng chỉ ghi một dòng vào sổ vì nhận ra yêu cầu gửi lại.

</details>

**Qua bài khi** tính được công suất trung bình, mô tả tình huống mô phỏng hỏng sau commit và phân biệt ba loại giới hạn là đồng thời, tốc độ và ngân sách token.

## Đọc sâu

- [FastAPI · Request body](https://fastapi.tiangolo.com/tutorial/body/)
- [FastAPI · Concurrency và async](https://fastapi.tiangolo.com/async/)
- [Python · Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html)
- [AWS · Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

<a id="bao-gia"></a>

## Báo giá B2B · Timeout xảy ra trước hay sau khi lưu?

Chạy `python3 projects/quotes/demo.py`. Phía gọi thấy timeout khi phát hành Q17. Nhân viên nhấn lại. Đồng nghiệp định tạo ID mới mỗi lần để tránh lỗi trùng khóa.

**Bạn sẽ xử lý thế nào?** Vẽ hai thứ tự sự kiện, một lần mất kết nối trước commit và một lần sau commit. Viết kỳ vọng cho từng bảng ngay sau lỗi và sau lần thử lại.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Trước commit, giao dịch rollback và cả hai bảng trống. Gửi lại cùng yêu cầu tạo một bản ghi và một việc chờ gửi. Sau commit đã có cả hai, lần sau trả `replay`. Nếu đổi 120 thành 121 trong cùng khóa và xác nhận mới cũng là 121, trả `conflict`. ID mới chỉ phù hợp với yêu cầu mới đã được duyệt. Kiểm tra số dòng thực tế vì hai HTTP 200 vẫn có thể che hai lần ghi.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 13 →](13-mlops.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Client hết thời gian chờ ngay sau khi gửi yêu cầu. Ta có thể kết luận giao dịch đã thất bại không?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa thể kết luận.** Máy chủ có thể đã ghi xong. Tra biên nhận hoặc đối soát theo khóa nghiệp vụ trước khi quyết định thử lại.

</details>

**Bài tự làm** · Mô phỏng lỗi trước và sau commit trên cùng một đầu vào.

[Đối chiếu bài 12 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-12)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 12 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 12`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 12`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [Khôi phục agent bằng SQLite](../agents/05-durability.md)

**Đào sâu** · [Giữ nhất quán giữa cơ sở dữ liệu và hàng đợi](../deep/workflows.md)

</details>

---

Từ một lần gọi, bài 13 mở rộng sang cách quản lý cả phiên bản dịch vụ khi cần quay lui.

**[Bài tiếp theo · 13 · Quản lý phiên bản và phát hành →](13-mlops.md)**

[← 11](11-protocols.md) · [Mục lục](../practice/map.md#chang-2) · [Thuật ngữ](../reference/glossary.md) · **12/40**
