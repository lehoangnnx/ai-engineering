# A5 · Agent chạy dài, phê duyệt và phục hồi sau sự cố

**25/40** · [← A4](04-retrieval.md) · [Mục lục](../practice/map.md#chang-4) · [A6 →](06-orchestration.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Nhấn duyệt sau hai ngày](#bao-gia)

**Cần biết** · [Dịch vụ và retry](../lessons/12-services.md) cùng [bài an toàn](../lessons/15-safety.md).  
**Đầu ra** · Tái hiện sự cố mất phản hồi, tiếp tục công việc trong tiến trình mới và dùng biên nhận độc lập để xác định dữ liệu đã thay đổi bao nhiêu lần.

## 1. Dịch vụ có thể đã hoàn thành trước khi bạn biết

Khách có 10 chỗ và muốn mua thêm 3. Chương trình gửi lệnh rồi dừng đột ngột. Khi khởi động lại, chương trình chỉ thấy dòng “đang xử lý”. Có hai khả năng. Lệnh chưa tới dịch vụ, hoặc dịch vụ đã tăng số chỗ lên 13 nhưng bên gọi chưa kịp lưu phản hồi. Không thể phân biệt hai tình huống này chỉ bằng cách đọc lịch sử trò chuyện hay hỏi lại mô hình.

```sh
python3 labs/durable-agent/demo.py
```

Trong cả hai lần thử, tiến trình đều dừng sau khi dịch vụ đã ghi. Nếu gửi lại với khóa mới, dịch vụ cấp thêm 3 chỗ lần nữa và số chỗ tăng lên 16. Nếu tra được biên nhận cũ, chương trình giữ nguyên 13 chỗ. Cả hai cách đều có thể in `done`. Xem [từng bước chạy qua nhiều tiến trình](../labs/durable-agent/README.md).

```mermaid
sequenceDiagram
  participant H as Bộ điều phối
  participant D as Kho tiến độ
  participant S as Dịch vụ cấp chỗ
  H->>D: Lưu ý định và khóa K
  H->>S: Cộng 3 theo K
  S->>S: Ghi 13 chỗ và biên nhận cùng giao dịch
  Note over H,S: Tiến trình dừng trước khi lưu phản hồi
  H->>D: Đọc lại trạng thái pending
  H->>S: Tra biên nhận K và tham số
  alt Có biên nhận khớp
    S-->>H: Đã cấp, tổng sau ghi là 13
    H->>D: Lưu done và mã biên nhận
  else Chưa xác minh được
    H->>H: Kiểm tra hợp đồng dịch vụ và hạn duyệt
    H->>D: Ghi bước tiếp hoặc bàn giao
  end
```

**Checkpoint** là bản ghi trạng thái để chương trình biết phải tiếp tục từ đâu. **Idempotency** (tính lũy đẳng) bảo đảm rằng gửi lại cùng một yêu cầu không làm phát sinh thêm tác động trong phạm vi dịch vụ cam kết. **Reconciliation** là đối soát với dịch vụ nắm giữ kết quả khi chưa rõ điều gì đã xảy ra. Lưu checkpoint không thể tự gộp hai lần ghi ở hai cơ sở dữ liệu thành một giao dịch.

## 2. Điều gì buộc phải đúng?

- Phê duyệt gắn với tổ chức, đối tượng, số lượng, giá, đơn vị, phiên bản và thời hạn. Người duyệt nhìn thấy đúng nội dung sắp gửi. Đổi từ 3 lên 4 phải xin duyệt lại. Khi chạy lại cần kiểm tra cả quyền hiện hành.
- Dịch vụ quản lý khóa theo tổ chức và từng yêu cầu nghiệp vụ. Dùng lại khóa với nội dung khác phải gây lỗi xung đột. Hai lần mua độc lập, dù cùng nội dung, phải có hai khóa khác nhau. Bài thực hành chỉ có một yêu cầu trong mỗi thư mục. Không dùng khóa cố định như vậy cho hệ thống nhiều người.
- Trong [mã dịch vụ](../labs/durable-agent/service.py), dịch vụ tăng số chỗ và lưu biên nhận trong cùng một giao dịch SQLite. [Harness](../labs/durable-agent/harness.py) ghi lại ý định trước khi gọi dịch vụ. Nếu đã quá thời hạn lưu khóa hoặc chưa rõ dịch vụ có còn bảo đảm chống trùng, hãy chuyển cho người phụ trách đối soát.
- Tại một số hệ thống đọc sau ghi có độ trễ. Không tìm thấy biên nhận ngay chưa đủ kết luận thao tác thất bại. Không tự tạo khóa mới. Nếu nhà cung cấp thiếu cơ chế chống trùng, dừng ghi và đối soát qua kênh độc lập.

Đọc [AWS về thao tác lũy đẳng](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html). Khi dùng LangGraph, [tài liệu interrupt](https://docs.langchain.com/oss/python/langgraph/interrupts) lưu ý node chứa điểm ngắt bắt đầu lại từ đầu khi resume. Đặt tác động ghi trước điểm ngắt mà thiếu chống trùng sẽ khiến việc tiếp tục rất nguy hiểm.

## 3. Viết bảng sự cố trước khi sửa code

| Điểm gãy | Dấu vết dự kiến | Hành động khi khởi động lại |
|---|---|---|
| Chưa có duyệt | `waiting` | Hiển thị đúng báo giá. Không thực thi |
| Đã lưu ý định, chưa gọi dịch vụ | `pending`, dịch vụ chưa có K | Kiểm tra lại quyền, thời hạn và số lượt còn lại rồi dùng cùng khóa K |
| Sau commit, trước lưu biên nhận | `pending`, có K | Đọc và xác nhận. Không cần lệnh cấp mới |
| Hết hạn duyệt khi chưa ghi | Không có biên nhận, duyệt cũ | Chặn lần ghi. Hỏi lại nếu còn nhu cầu |
| Có biên nhận, giá hiện tại đã đổi | K khớp giao dịch trước | Giữ lịch sử đã hoàn tất. Không định giá lại lần ghi cũ |
| Hai worker nhận cùng việc | Cùng đọc một checkpoint | Cần khóa hoặc cập nhật có điều kiện theo phiên bản. Đây là bài nâng cao |

**Các giới hạn cần nói khi phỏng vấn.** Mã thực hành giả định một worker, thời gian và danh tính do host mô phỏng. Với nhiều worker, bổ sung ràng buộc duy nhất cho ý định, kiểm tra phiên bản khi ghi trạng thái, thời hạn giữ việc và cách từ chối worker đã mất quyền. Dừng agent chỉ ngăn bước sau, không hoàn tác tác động cũ. Nếu cần giảm lại số chỗ phải có quy trình bù riêng được phép và kiểm tra số người đang sử dụng.

**Hai lần gọi có nhất thiết tạo hai tác động?** Dùng cùng khóa và cùng nội dung khi thử lại, sau đó thử một ý định mua độc lập có nội dung giống hệt nhưng khóa mới. [AWS giải thích tại sao mã do bên gọi cung cấp](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) giúp phân biệt hai trường hợp. Đếm bằng `sends` sẽ không trả lời được câu hỏi này. Trong lab, một lần gọi `add` cũng có thể bị từ chối vì giá đã đổi.

## 4. Bài nộp

Chạy thí nghiệm qua nhiều tiến trình. Lưu trace trước và sau khôi phục. Dùng [kiểm thử](../labs/durable-agent/test_durable.py) để tái hiện cả lỗi trước gọi và sau commit. Thử đổi giá sau lúc duyệt rồi kiểm tra số biên nhận. Lập bảng gồm kết quả người dùng thấy, trạng thái bộ điều phối, số lượt chuẩn bị gửi, số lần thực sự gọi dịch vụ ghi và số lần tác động. Trong ca `before_call` ở bản có đối soát, chỉ có một ý định mua, một khóa và hai lượt chuẩn bị gửi, nhưng chỉ một lần gọi ghi và một lần thay đổi. Trường `sends` đếm số lượt chuẩn bị gửi. Để đo số lần gọi trực tiếp trong một tiến trình, dùng `with patch.object(h.service, "add", wraps=h.service.add) as add:` quanh `h.run(...)` với `patch` từ `unittest.mock`. Đọc `add.call_count` ngay cả khi gặp `SimulatedCrash`. Sau khi khởi động lại, gắn bộ đếm vào đối tượng dịch vụ mới và cộng kết quả hai tiến trình. Đối chiếu riêng số biên nhận và số chỗ bằng `h.service.summary("sen", "TEAM-1")`. Thử cả ca đổi giá sau duyệt để có ít nhất một lần gọi ghi nhưng không có tác động.

<details>
<summary>Phê duyệt vừa hết hạn nhưng dịch vụ đã ghi từ trước. Có nên báo thất bại?</summary>

Không thể chỉ dựa vào đồng hồ để trả lời. Nếu người dùng vẫn có quyền đọc, đối soát biên nhận khớp ý định đã thực thi. Có biên nhận thì báo kết quả đã xảy ra. Chưa xác minh được thì giữ trạng thái chưa rõ hoặc chuyển người. Hết hạn không thể dùng làm căn cứ cho một lệnh ghi mới.

</details>

**Qua bài khi** bạn giải thích được vì sao hai kết quả khác nhau có thể để lại cùng một checkpoint và chỉ ra điều cần kiểm chứng thêm nếu nhiều tiến trình cùng xử lý một yêu cầu.

**Tự viết code trước khi đọc lời giải** · [Máy chiếu đã được giữ cho ai?](../practice/workflow/README.md)

<a id="bao-gia"></a>

## Báo giá B2B · Nhấn duyệt sau hai ngày

Phiếu Q17 của khách C7 được lập theo S3. Trong lúc chờ, tài chính thay bằng S4 cùng tổng tiền nhưng đổi điều kiện thanh toán. Một worker nhận lại sự kiện duyệt S3 sau khi khởi động lại.

**Bạn sẽ xử lý thế nào?** Lập sơ đồ chuyển trạng thái. Viết test thay duy nhất phiên bản chính sách và test thay duy nhất người nhận. Khi nào được tiếp tục một yêu cầu đã hoàn tất?

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Cả hai thay đổi đều buộc duyệt lại trước lần ghi đầu tiên. Gắn quyết định với toàn bộ nội dung có hiệu lực, người duyệt, hạn duyệt và phiên bản. Khi phục hồi, đọc trạng thái bền vững rồi kiểm tra quyền hiện tại. Nếu cùng yêu cầu đã ghi thành công, trả kết quả cũ theo quyền đọc và tránh tạo việc gửi mới. Muốn sửa báo giá đã phát hành cần quy trình thay thế riêng.

</details>

[Thực hành xử lý đơn](../projects/quotes/workshop.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống A6 →](06-orchestration.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Sau khi kết nối bị ngắt, bạn tìm thấy biên nhận cùng khóa nhưng số lượng khác yêu cầu. Có nên coi đây là lần ghi thành công?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Không.** Dừng để đối soát xung đột. Biên nhận phải khớp cả phạm vi, ý định và tham số của lần ghi.

</details>

**Bài tự làm** · Giải bài máy chiếu, thử biên nhận cũ và quyền bị thu hồi.

[Đối chiếu bài A5 và xem các ca kiểm tra](../practice/solutions/agents.md#bai-a5)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic A5 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic A5`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done A5`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Điều gì xảy ra sau giao dịch đầu tiên?](../deep/workflows.md)

**Thực hành mở rộng** · [So hai thời điểm trước và sau thu hồi](../live/results.md). Việc giữ nguyên khóa có đủ để tiếp tục trả nội dung đã lưu không?

[Chuyên đề Agent và harness](README.md)

</details>

---

A6 mở rộng bài toán từ một tiến trình sang nhiều nhánh cùng làm việc.

**[Bài tiếp theo · A6 · Điều phối nhiều agent →](06-orchestration.md)**

[← A4](04-retrieval.md) · [Mục lục](../practice/map.md#chang-4) · [Thuật ngữ](../reference/glossary.md) · **25/40**
