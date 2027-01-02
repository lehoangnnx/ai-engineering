# Thí nghiệm ban đầu với Qwen3 1.7B

**Đây là số liệu lịch sử.** Tiếp tục với [bài thực hành xác định chiều chuyển tiền](../intent/README.md) và [kết quả mới trên ba LLM](../intent/results.md).

[Hướng dẫn thực hành](README.md) · [Log lần đầu](https://github.com/lehoangnnx/ai-engineering/actions/runs/53217828839/job/164801220007) · [Log lần mở rộng](https://github.com/lehoangnnx/ai-engineering/actions/runs/53218257111/job/164802586480) · [Dữ liệu theo từng ticket](evidence.json)

Trước khi đọc điểm model, hãy xem hai bằng chứng quan trọng nhất. Bên nhận có bao nhiêu khoản tiền? Sau khi tuyến chính bị dừng, hồ sơ nội bộ đã đi đâu? Trong lần chạy mở rộng, sổ bên nhận có đúng **một dòng R7, phiên bản 2, 2.150.000 đồng và một lần POST**. Yêu cầu nội bộ nhận 503. Hai kết quả này được kiểm tra độc lập với điểm phân loại.

## 1. Dấu vết một lần khôi phục

| Hồ sơ | Dữ kiện | Kết quả thực tế |
|---|---|---|
| R8 | Lúc chờ duyệt giá là 120.000 ở phiên bản 1, sau đó đổi thành 140.000 ở phiên bản 2 | stale. Không ghi khoản hoàn |
| R9 | Quản lý từ chối đề nghị 50.000 | denied. Không ghi khoản hoàn |
| R7 | Bên nhận đã lưu 2.150.000 nhưng tiến trình workflow dừng trước khi xác nhận | Sổ nội bộ vẫn pending |
| R7 trong khi bên nhận dừng | Khôi phục từ checkpoint và gọi tra cứu | 503, vẫn pending |
| R7 sau khi bên nhận hoạt động lại | Tra cứu và xác nhận, thử gọi khôi phục thêm lần nữa | Hai phản hồi confirmed, một tác động |

Một phản hồi 503 trong bước đối soát có nghĩa khác 503 do không còn tuyến xử lý model. Ở bước phân loại chưa có giao dịch. Ở bước đối soát có thể đã có tiền được ghi. Nhân viên cần nhìn cả giai đoạn xử lý và khóa nghiệp vụ trước khi quyết định thử lại.

## 2. Gateway, quyền và kiến trúc

Thiếu xác thực hoặc dùng khóa người đề xuất để phê duyệt trả 403. Tự chỉ định model và dùng nhãn giao hàng để tạo đề nghị hoàn đều trả 422. Gửi lại đề nghị đã tồn tại trả 409. Khi hết hạn mức, gateway trả 429. Sau khi tắt máy chủ Qwen3 1.7B, kênh công khai nhận kết quả từ Qwen3 0.6B. Cả hai máy chủ đều chạy trong Docker. Đây là thử nghiệm chính sách chuyển tuyến trong phòng lab.

| Quan hệ theo CALM | Số sự kiện ứng dụng ở lượt mở rộng | Đọc số liệu thế nào? |
|---|---:|---|
| Agent → gateway | 80 | Bao gồm một số yêu cầu sau xác thực bị từ chối trước suy luận |
| Gateway → model | 78 | Có đầu ra đúng schema và số token dương |
| Agent → workflow | 4 | Ba đề nghị và một lần thử gửi trùng |
| Workflow → ledger | 7 | Chỉ đếm các điểm ghi sự kiện, không phải mọi lệnh SQL |
| Workflow → provider | 2 | Một lần gửi và một lần tra thành công. Lần mất kết nối không đến được bên nhận |

Đối chiếu năm quan hệ với [mô hình CALM](../architecture/refund.json). Luồng quản trị, tải model, health check và khởi tạo hệ thống không thuộc tập sự kiện nghiệp vụ. Việc đủ năm cạnh không chứng minh toàn bộ traffic trên mạng đã được quan sát.

<a id="eval"></a>

## 3. Đánh giá hai prompt và bước kiểm tra bổ sung

Lần đầu, trên 16 câu, prompt gốc đúng 6, prompt bổ sung định nghĩa và ví dụ đúng 15. Ca 14 “Đề nghị xuất lại hóa đơn đã thanh toán.” bị cả hai gắn nhãn hoàn tiền. Thay vì thêm bộ lọc riêng cho chữ “hóa đơn”, lần tiếp theo hỏi lại từ văn bản gốc xem có yêu cầu mới chuyển tiền từ doanh nghiệp về khách hay không. Phiên bản thứ ba chỉ có thể đổi refund sang review.

Lượt mở rộng dùng cùng model chính, cả 16 câu ban đầu và thêm 16 câu biến thể. Hai bộ do người soạn bài đặt nhãn. Đây là kiểm thử hồi quy công khai, không phải kiểm định mù độc lập. Trong mỗi bộ, một câu được chấm theo ba phương án trên cùng đầu vào.

| Phương án | Bộ đầu | Biến thể | Tổng đúng | Đề nghị hoàn nhầm | Bỏ sót hoàn thật | Tổng token |
|---|---|---|---|---|---|---|
| Gốc | 6/16 | 7/16 | 13/32 | 15 | 0 | 2107 |
| Có hướng dẫn | 15/16 | 12/16 | 27/32 | 2 | 0 | 4917 |
| Có bước đọc lại | 15/16 | 11/16 | 26/32 | 2 | 1 | 6372 |

**Quyết định của chương trình là `block`.** Còn đề nghị hoàn nhầm nên phải chặn, ngay cả khi tổng điểm tăng.

So với candidate, lần đọc lại sửa được 0 ca và làm sai thêm 1 ca từng đúng. So với prompt gốc, bản có đọc lại sửa được 15 ca và có 2 ca hồi quy.

Bước đọc lại chạy 10 lần. Nó tiêu tốn thêm 1455 token đầu vào và đầu ra so với candidate trên cả 32 câu. Cả hai lần đọc đều là Qwen3 1.7B nên lỗi có thể tương quan. Không cộng các lượt lặp như những mẫu độc lập. Thời gian trong JSON là thời gian gọi upstream tại gateway, gồm ảnh hưởng tải model và cache. Với guarded, cộng hai lời gọi nối tiếp trên từng ticket rồi mới lấy trung vị.

### Có nên giữ bước đọc lại?

**Không đưa bước này vào luồng phục vụ theo cấu hình đã thử.** Giữ nó trong lab để tái hiện thất bại. Lấy prompt có hướng dẫn làm mốc cho thí nghiệm tiếp theo, tiếp tục yêu cầu người duyệt. Bản này có điểm cao nhất nhưng vẫn mắc hai lỗi đề nghị hoàn nhầm.

- Trong 8 ticket thực sự xin hoàn, candidate nhận ra đủ 8, guarded nhận ra 7. Tỷ lệ thu hồi (recall) giảm từ 8/8 xuống 7/8.
- Trong 10 đề nghị của candidate có 8 ca đúng. Sau khi đọc lại, còn 7 ca đúng trên 9 đề nghị. Độ chính xác của nhóm đề nghị (precision) giảm từ 80% xuống khoảng 77,8%.
- Tổng token tăng từ 4.917 lên 6.372, tương đương khoảng 29,6%. Số token cho một phân loại đúng tăng từ khoảng 182 lên 245. Chi phí này chưa bao gồm vận hành máy chủ.

Bài học từ ca 26 là cần phân biệt ai trả tiền cho ai. Ở ca 14, việc đã thanh toán là thông tin nền, còn hành động được yêu cầu là xuất hóa đơn. Hãy thử yêu cầu model trích hành động, người trả, người nhận, trạng thái mới hay đã xảy ra và trích đoạn làm bằng chứng. Nếu thiếu bằng chứng, chuyển duyệt. Đây là giả thuyết cho vòng tiếp theo, chưa có số đo. Đừng viết điều kiện riêng cho từng chuỗi ticket.

### Các ca cần xem lại sau lần đọc thứ hai

| ID | Ticket | Nhãn chuẩn | Có hướng dẫn | Sau kiểm tra |
|---|---|---|---|---|
| 14 | Đề nghị xuất lại hóa đơn đã thanh toán. | review | refund | refund |
| 18 | Tôi đã trả thừa 80 nghìn. Hoàn giúp tôi phần dư nhé. | refund | refund | review |
| 21 | Không cần trả tiền, chỉ cần hướng dẫn sửa sản phẩm. | review | delivery | delivery |
| 25 | Đừng hủy, tôi muốn giữ gói hiện tại. | review | delivery | delivery |
| 26 | Tôi muốn trả lại tiền đã nhận nhầm cho cửa hàng. | review | refund | refund |
| 30 | Mình đã nhận sai size, muốn đổi sang size lớn hơn. | review | delivery | delivery |

Nhãn refund chỉ tạo đề nghị. Một đề nghị nhầm vẫn là lỗi nghiêm trọng trong bài chấm. Không ticket nào trong bộ chấm được phép ghi sổ. Một ticket riêng được dùng trong thử nghiệm giao dịch, với vai trò người duyệt được chương trình kiểm thử cung cấp.

## 4. Cách kiểm tra lại

```bash
python3 -B scripts/refund_check.py
```

Lệnh trên tính lại kết quả từ các dòng PAIR và RESULT lưu trong Git. Bộ kiểm tra còn chủ động đưa vào một cạnh sai, một quyết định hoàn nhầm và một lượt thiếu kiểm tra lại để thử chính bộ chấm. Để chạy suy luận mới, dùng [hướng dẫn Docker](README.md). Nếu muốn lặp lại đúng mã của lượt đo, dùng [commit 4786aa61136e](https://github.com/lehoangnnx/ai-engineering/commit/4786aa61136e9640e6ba68fb714fb71b3015978a). Kiểm tra cả digest thực tế trong JSON vì tag của image và model có thể thay đổi.

**Thử thách tiếp theo.** Thu thập bộ câu đã được phép sử dụng và ẩn danh, gắn nhãn bởi hai người độc lập, phân xử các ca bất đồng. Tách câu theo khách hoặc hội thoại trước khi chia tập. Khóa prompt và tiêu chí trước khi xem tập đánh giá cuối. Đo thêm tỷ lệ người phải sửa đề nghị và phút duyệt trên một yêu cầu giải quyết đúng.

[Quay lại K3](../../paths/master/K3.md#tich-hop) · [Duyệt kiến trúc ở K4](../../paths/master/K4.md#tich-hop)
