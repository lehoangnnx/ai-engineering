# Phiếu tự học · Một thay đổi, một phép đo

[Chuyên đề](README.md) · [Đồ án](capstone.md) · [Mẫu báo cáo chi tiết](../projects/experiment.md)

Sao chép phiếu này vào bản fork. Mỗi tuần ghi đường dẫn tới một test, trace đã lọc hoặc quyết định thiết kế. Nếu dữ liệu không được phép chia sẻ, công bố một ca tái hiện bằng dữ liệu tổng hợp. Không cần công khai hồ sơ khách hàng, khóa API hay prompt nội bộ.

## Tuần 0 · Tự xếp điểm bắt đầu

Tự trả lời trước khi mở lời giải. Mỗi câu 0 điểm nếu chưa biết, 1 nếu giải thích được, 2 nếu tự tạo được phản ví dụ có kiểm thử. Điểm từng câu quan trọng hơn tổng. Học lại bài tương ứng nếu chưa chứng minh được cách làm.

| Bài | Câu hỏi |
|---|---|
| [A1](01-scope.md) | Khách hỏi “tăng thêm 3 thì sao?” có đủ để gọi lệnh ghi chưa? |
| [A2](02-context.md) | Lịch sử cho biết đã duyệt hôm qua. Hôm nay giá thay đổi. Trường nào phải làm mới? |
| [A3](03-tools.md) | JSON hợp lệ có thể vi phạm quyền theo cách nào? |
| [A4](04-retrieval.md) | Trích đúng 4/4 có thể che mất lỗi nào nếu có 8 câu trả lời được? |
| [A5](05-durability.md) | Sau timeout, bằng chứng nào phân biệt đã ghi với chưa ghi? |
| [A6](06-orchestration.md) | Hai tác vụ đều mất 5 giây nhưng tác vụ thứ hai cần ID từ thứ nhất. Chạy hai agent giúp gì? |
| [A7](07-coding.md) | Chuyển tổng 3 lượt thành 3 retries sai ở đâu? |
| [A8](08-evals.md) | Năm việc đều có một lần đúng trong ba lượt. Có thể kết luận ổn định không? |

<details>
<summary>Đối chiếu với đáp án ngắn</summary>

1. Chưa. Giữ ở mức hỏi hoặc báo giá cho tới khi có yêu cầu và phê duyệt đúng đối tượng.
2. Phiên bản, giá, thời hạn, người có quyền và các trường thay đổi cần đối chiếu lại. Không dùng lời kể thay biên nhận.
3. ID đúng định dạng nhưng thuộc tổ chức khác. Kiểm tra ở phía phục vụ dữ liệu.
4. Bỏ lỡ 4/8 cơ hội trả lời. Báo cả số từ chối thừa và số trả lời thiếu nguồn.
5. Tra khóa cùng ý định ở nguồn có thẩm quyền và đối chiếu tham số. Nếu chưa rõ, chưa kết luận thất bại.
6. Hai bước phụ thuộc nhau vẫn cần ít nhất 10 giây trong mô hình này, cộng phần điều phối.
7. Có thêm lượt đầu, thành 4. Test tổng thay vì chỉ kiểm tra trường số nguyên.
8. Chưa biết số việc thành công cả ba lần. Đo riêng theo từng việc và xem hậu quả của lần sai.

</details>

## Bảng tiến độ

- [ ] A1 · Đã có nhu cầu, đối chứng, tiêu chí dừng và 10 tình huống.
- [ ] A2 · Tái hiện một dữ kiện cũ và một trường hợp đổi ý.
- [ ] A3 · Từ chối sai quyền ngay cả khi đề xuất đúng schema.
- [ ] A4 · Chỉ ra lúc truy vấn đơn giản hơn thắng và lý do.
- [ ] A5 · Mở lại tác vụ sau lỗi, kiểm tra số ghi từ dịch vụ.
- [ ] A6 · Có sơ đồ phụ thuộc, trần chi phí chung, xử lý nhánh muộn.
- [ ] A7 · Test bắt được lỗi mà schema bỏ lọt. Phiên mới chạy lại được.
- [ ] A8 · Có quyết định và một ca hồi quy làm bằng chứng.
- [ ] Đồ án · Người khác đã chạy thử hoặc đã ghi rõ chưa có người kiểm tra.

## Phiếu thử nghiệm có thể sao chép

| Câu hỏi | Ghi trước khi chạy | Ghi sau khi chạy |
|---|---|---|
| Người dùng cần kết quả gì? | Một ví dụ cụ thể | Việc nào vẫn phải làm tay? |
| Đối chứng là gì? | Thủ công, code hoặc model hiện tại | Đường dẫn lệnh và phiên bản |
| Biến duy nhất thay đổi? | Dự đoán và điều kiện bác bỏ | Kết quả có trái dự đoán? |
| Chấm thế nào? | Nhãn, bằng chứng, tập giữ lại và ngân sách | Tử số, mẫu số, chi phí toàn bộ lượt và giới hạn |
| Rủi ro nào chặn phát hành? | Sai quyền, ghi trùng, lộ dữ liệu, báo xong giả | Mã ca, bước lỗi, trạng thái quan sát |
| Ai chịu trách nhiệm? | Người duyệt, cách ngắt và đối soát | Giữ, sửa hoặc bỏ. Việc tiếp theo nhỏ nhất |

### Ví dụ đã điền ngắn

Giả thuyết là chỉ cần dừng sớm thì tiết kiệm lượt mà không đổi quyết định. Chạy [lab đổi trả](../labs/agentic-rag/README.md) với trần 2. So `fixed` với `fixed_stop`, giữ nguyên truy vấn. Cả hai đúng 12/14, lượt giảm từ 28 xuống 24. Chưa có đo latency hay dữ liệu ngoài bộ 14 ca. Quyết định thử trên câu chưa thấy, kiểm tra trường hợp trang đầu chưa trả đủ. Không dùng kết quả này để tuyên bố tiết kiệm tiền API.

## Tự bảo vệ trong 90 giây

Thử nói bằng tiếng Việt trước, sau đó tóm tắt bằng tiếng Anh theo bốn câu hỏi. **What was the user trying to do? What failed? What did you change and measure? What remains unverified?** Người nghe nên có thể mô tả lại lỗi, phép đo và điều bạn chưa dám kết luận.
