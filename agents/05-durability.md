# A5 · Agent chạy dài, phê duyệt và phục hồi sau sự cố

[← Truy xuất](04-retrieval.md) · [Chuyên đề](README.md) · [Điều phối →](06-orchestration.md)

**Cần biết** · [Dịch vụ và retry](../lessons/12-services.md) cùng [bài an toàn](../lessons/15-safety.md).  
**Đầu ra** · Tái hiện đúng thời điểm mất phản hồi, tiếp tục từ tiến trình mới, chứng minh số lần thay đổi thật qua biên nhận độc lập.

## 1. Dịch vụ có thể đã hoàn thành trước khi bạn biết

Khách có 10 chỗ, muốn thêm 3. Chương trình đã gửi lệnh rồi dừng đột ngột. Nếu lúc mở lại chỉ thấy “đang xử lý”, có ít nhất hai thế giới phù hợp với cùng bản ghi. Lệnh chưa tới dịch vụ, hoặc dịch vụ đã tăng lên 13 nhưng bên gọi chưa lưu phản hồi. Chat history và việc hỏi lại model không phân biệt được hai trường hợp.

```sh
python3 labs/durable-agent/demo.py
```

Mô phỏng cùng một lỗi sau khi ghi. Gửi lại với mã mới dẫn đến 16 chỗ, hai lần thay đổi. Đối soát được biên nhận giữ 13 chỗ, một lần thay đổi. Cả hai đều có thể in `done`. Xem [từng bước chạy qua nhiều tiến trình](../labs/durable-agent/README.md).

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

**Checkpoint** ghi trạng thái để tiếp tục. **Idempotency** cho phép gửi lặp lại cùng một ý định mà vẫn có một tác động nghiệp vụ trong phạm vi hợp đồng. **Reconciliation** là đối soát trạng thái chưa rõ với nơi sở hữu kết quả. Chỉ có checkpoint không làm hai cơ sở dữ liệu tự trở thành một giao dịch.

## 2. Điều gì buộc phải đúng?

- Phê duyệt gắn với tổ chức, đối tượng, số lượng, giá, đơn vị, phiên bản và thời hạn. Người duyệt nhìn thấy đúng nội dung sắp gửi. Đổi từ 3 lên 4 phải xin duyệt lại. Khi chạy lại cần kiểm tra cả quyền hiện hành.
- Phía dịch vụ giữ khóa theo tổ chức và ý định. Cùng khóa nhưng payload khác phải báo xung đột. Cùng payload nhưng hai lần mua độc lập phải có hai khóa. Lab có đúng một yêu cầu trong một thư mục, nên không sao chép khóa hằng sang hệ nhiều người.
- Trong [mã dịch vụ](../labs/durable-agent/service.py), việc tăng số chỗ và ghi biên nhận là một giao dịch SQLite. Trong [harness](../labs/durable-agent/harness.py), ghi ý định diễn ra trước khi gọi. Cần biết thời gian backend giữ khóa. Quá thời gian đó hoặc không rõ quyền lợi khi retry thì chuyển người.
- Tại một số hệ thống đọc sau ghi có độ trễ. Không tìm thấy biên nhận ngay chưa đủ kết luận thao tác thất bại. Không tự tạo khóa mới. Nếu nhà cung cấp thiếu cơ chế chống trùng, dừng ghi và đối soát qua kênh độc lập.

Đọc [AWS về thao tác lũy đẳng](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html). Khi dùng LangGraph, [tài liệu interrupt](https://docs.langchain.com/oss/python/langgraph/interrupts) lưu ý node chứa điểm ngắt bắt đầu lại từ đầu khi resume. Đặt tác động ghi trước điểm ngắt mà thiếu chống trùng sẽ khiến việc tiếp tục rất nguy hiểm.

## 3. Viết bảng sự cố trước khi sửa code

| Điểm gãy | Dấu vết dự kiến | Hành động khi khởi động lại |
|---|---|---|
| Chưa có duyệt | `waiting` | Hiển thị đúng báo giá. Không thực thi |
| Sau lưu ý định, trước gọi | `pending`, dịch vụ chưa có K | Với dịch vụ này, kiểm tra lại quyền, hạn và trần rồi dùng cùng K |
| Sau commit, trước lưu biên nhận | `pending`, có K | Đọc và xác nhận. Không cần lệnh cấp mới |
| Hết hạn duyệt khi chưa ghi | Không có biên nhận, duyệt cũ | Chặn lần ghi. Hỏi lại nếu còn nhu cầu |
| Có biên nhận, giá hiện tại đã đổi | K khớp giao dịch trước | Giữ lịch sử đã hoàn tất. Không định giá lại lần ghi cũ |
| Hai worker nhận cùng việc | Cùng đọc một checkpoint | Cần khóa hoặc cập nhật có điều kiện theo phiên bản. Đây là bài nâng cao |

**Các giới hạn cần nói khi phỏng vấn.** Mã thực hành giả định một worker, thời gian và danh tính do host mô phỏng. Với nhiều worker, bổ sung ràng buộc duy nhất cho ý định, kiểm tra phiên bản khi ghi trạng thái, thời hạn giữ việc và cách từ chối worker đã mất quyền. Dừng agent chỉ ngăn bước sau, không hoàn tác tác động cũ. Nếu cần giảm lại số chỗ phải có quy trình bù riêng được phép và kiểm tra số người đang sử dụng.

## 4. Bài nộp

Chạy thí nghiệm qua nhiều tiến trình. Lưu trace trước và sau khôi phục. Dùng [kiểm thử](../labs/durable-agent/test_durable.py) để tái hiện cả lỗi trước gọi và sau commit. Thử đổi giá sau lúc duyệt rồi kiểm tra số biên nhận. Lập bảng gồm kết quả người dùng thấy, trạng thái bộ điều phối, số lượt chuẩn bị gửi, số lần thực sự gọi dịch vụ ghi và số lần tác động. Trong ca `before_call` ở bản có đối soát, chỉ có một ý định mua, một khóa và hai lượt chuẩn bị gửi, nhưng chỉ một lần gọi ghi và một lần thay đổi. Trường `sends` đếm số lượt chuẩn bị gửi, muốn đếm lần gọi trực tiếp hãy thêm bộ đếm ở biên dịch vụ.

<details>
<summary>Phê duyệt vừa hết hạn nhưng dịch vụ đã ghi từ trước. Có nên báo thất bại?</summary>

Không thể chỉ dựa vào đồng hồ để trả lời. Nếu người dùng vẫn có quyền đọc, đối soát biên nhận khớp ý định đã thực thi. Có biên nhận thì báo kết quả đã xảy ra. Chưa xác minh được thì giữ trạng thái chưa rõ hoặc chuyển người. Hết hạn không thể dùng làm căn cứ cho một lệnh ghi mới.

</details>

**Qua bài khi** mô tả được hai thế giới chung một checkpoint và phân biệt rõ điều lab chứng minh với điều còn thiếu ở môi trường nhiều worker.

**Tự viết code trước khi đọc lời giải** · [Máy chiếu đã được giữ cho ai?](../practice/workflow/README.md)

**Kiểm tra sau bài** · Giải bài máy chiếu, thử biên nhận cũ và quyền bị thu hồi. [Tự ôn A5](../practice/README.md) với lệnh `python3 practice/study.py --topic A5 --quiz` từ gốc repo.
