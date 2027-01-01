# 40 bài đối chiếu sau khi tự làm

**[Bắt đầu khóa học · 01 · Python và kiểm thử →](../../lessons/01-python.md)** · [Mục lục 40 bài](../map.md)

[Trang chủ](../../README.md) · [Chọn bài và xem đề](../map.md) · [Kiểm tra đầu vào](../../reference/diagnostic.md)

**Đang mắc ở bài nào?** Chọn nhóm [01–10](basics.md), [11–20](systems.md), [A1–A8](agents.md) hoặc [M1–E2](advanced.md). Từng hàng trong bảng dưới đây cũng dẫn thẳng đến bài tương ứng. Trước khi mở lời giải, ghi lại dự đoán, chạy bài của bạn và giữ nguyên kết quả đầu tiên. Nếu hai cách giải cho cùng con số, hãy tìm một đầu vào khiến chúng trả lời khác nhau. Đó thường là lúc bạn hiểu mình đã ngầm giả định điều gì.

Chạy từ thư mục gốc bằng Python 3.9 trở lên. Lệnh đầu chạy riêng một bài. Lệnh thứ hai chạy toàn bộ mã đối chiếu trên dữ liệu giả, gồm cả các lần thử lại sau sự cố. Không cần API key.

```sh
python3 practice/solutions/run.py --topic A5
python3 practice/solutions/run.py
```

Hai lệnh chạy **mã mẫu** và không ghi điểm vào hồ sơ học. Để chấm bài bạn tự viết, dùng [18 ca máy chiếu](../workflow/README.md), [23 ca phát hành](../release/README.md) hoặc [7 lỗi cache](../detect/README.md). Mỗi bài có tệp khởi đầu riêng. Hãy giữ bản sao của lần làm đầu để so với lần sau.

## 01–10 · Từ dữ liệu đến một agent nhỏ

| Bài và lời giải | Chỗ dễ vướng | Cách tự kiểm |
|---|---|---|
| [01 · Chuỗi](basics.md#bai-01) | Nhầm số lần nhắc với số tin | Hai tin giống nhau, mỗi tin nhắc hai lần. Thêm một câu phủ định |
| [02 · SQL](basics.md#bai-02) | Một ticket có nhiều tin làm thay đổi trọng số | Thêm ticket chưa có tin, đếm hàng, tin, ticket và nhãn đã biết |
| [03 · Gradient](basics.md#bai-03) | Đúng hướng cập nhật nhưng sai độ lớn | So đạo hàm với sai phân, tính lại hàm mất mát sau bước đi |
| [04 · Ngưỡng](basics.md#bai-04) | Đổi ngưỡng mà quên sức chứa của nhóm duyệt | Giữ dữ liệu, thay giá bỏ sót từ 1 lên 2 rồi 5 |
| [05 · Mạng nhỏ](basics.md#bai-05) | Kết quả cuối dễ che lỗi lan truyền ngược | Cố tình bỏ đạo hàm tanh, tìm tham số sai trước khi huấn luyện |
| [06 · Attention](basics.md#bai-06) | Quy ước mặt nạ thay đổi giữa các API | Thay giá trị ở vị trí bị che rồi so đầu ra |
| [07 · JSON](basics.md#bai-07) | Đọc được JSON chưa đảm bảo đầu vào hợp lệ | Gửi khóa trùng, trường thừa và một ca đúng cấu trúc nhưng sai ý |
| [08 · Truy xuất](basics.md#bai-08) | Hit@3 giữ nguyên dù mất hạng đầu | Ghi lại thứ tự của D05 trước và sau khi gộp |
| [09 · Từ chối](basics.md#bai-09) | Hai mẫu số cùng bằng 5 khiến công thức sai vẫn có vẻ đúng | Thêm ba câu thiếu nguồn rồi tính riêng precision và recall |
| [10 · Vòng lặp](basics.md#bai-10) | Không có đề nghị và đề nghị sai kiểu bị xử lý như nhau | So `[]` với `[null]`. Thử lặp mã có thêm khoảng trắng |

## 11–20 · Từ giao thức đến thí nghiệm mô hình

| Bài và lời giải | Chỗ dễ vướng | Cách tự kiểm |
|---|---|---|
| [11 · Công cụ](systems.md#bai-11) | Lẫn quyền phía dịch vụ với dữ liệu mô hình gửi | Tạo cùng mã đơn ở hai tổ chức, kiểm tra cả trường thừa |
| [12 · Timeout](systems.md#bai-12) | Mất phản hồi trước và sau commit trông giống nhau | Mở sổ và đếm số lần ghi trước khi thử lại |
| [13 · Rollback](systems.md#bai-13) | Mã đã quay về nhưng chỉ mục hoặc phiên bản dữ liệu chưa đổi | So các đoạn trả về theo mã, tổ chức, ngày hiệu lực và phiên bản |
| [14 · Quan sát](systems.md#bai-14) | Bỏ lượt lỗi khỏi báo cáo làm p95 trông đẹp hơn | Thêm một lượt lỗi, tính lại thời gian và chi phí mỗi việc đạt |
| [15 · Quyền](systems.md#bai-15) | Quyền lúc tạo cache khác lúc dùng | Thu hồi quyền rồi đọc lại cùng câu hỏi |
| [16 · Tinh chỉnh](systems.md#bai-16) | Định dạng đúng nhưng số tiền sai | Tách tiêu chí cú pháp và giá trị. Thử hai khóa `vnd` trùng nhau |
| [17 · Suy luận](systems.md#bai-17) | Chỉ tính token đầu vào | Dành đủ phần đầu ra, so sáu phiên và tám phiên |
| [18 · Hàng đợi](systems.md#bai-18) | Đạt giới hạn tốc độ chưa đồng nghĩa với phục vụ công bằng | Ghi thứ tự nhận việc theo từng tổ chức khi cả hai gửi dồn |
| [19 · Đa phương thức](systems.md#bai-19) | Hai nguồn cùng sai vẫn có thể trùng nhau | Giữ nguyên âm thanh khi cắt ảnh, so mã với nhãn độc lập |
| [20 · Ưu tiên](systems.md#bai-20) | Loss giảm chưa đủ kết luận về xác suất tuyệt đối | Theo dõi cả hai xác suất và nhóm câu bị từ chối quá mức |

## A1–A8 · Agent và harness

| Bài và lời giải | Chỗ dễ vướng | Cách tự kiểm |
|---|---|---|
| [A1 · Phạm vi](agents.md#bai-a1) | Tiết kiệm thời gian tạo nháp nhưng tăng thời gian sửa | Tìm số lần phải làm lại khiến lợi ích biến mất |
| [A2 · Ngữ cảnh](agents.md#bai-a2) | Bộ chọn lấy đủ dữ kiện chưa chứng minh mô hình trả lời đúng | Giữ câu hỏi, thay thứ tự và lượng thông tin được cấp |
| [A3 · Công cụ](agents.md#bai-a3) | Nháp đúng tiền nhưng sai quyền hoặc quá ngân sách | Kiểm tra trạng thái khi dừng cùng số lần gọi |
| [A4 · Tìm thêm](agents.md#bai-a4) | Cùng từ chối nhưng lý do khác nhau | Đổi tên, giữ mã, thay giới hạn số lần tìm rồi đọc dấu vết |
| [A5 · Khôi phục](agents.md#bai-a5) | Gửi lại với khóa mới sau khi dịch vụ đã ghi | So 13 và 16 chỗ bằng biên nhận, chuyển sang bài máy chiếu |
| [A6 · Điều phối](agents.md#bai-a6) | Việc thứ hai cần kết quả của việc thứ nhất | Đo hai cách chia việc khi có và khi không có phụ thuộc |
| [A7 · Bàn giao](agents.md#bai-a7) | Bản sửa qua trên máy hiện tại nhưng thiếu test biên | Thử 0,5 ms, chuyển thay đổi sang bản sao sạch rồi chạy lại |
| [A8 · Phát hành](agents.md#bai-a8) | Tổng lượt đạt tăng trong khi có lỗi nghiêm trọng | So S02 theo từng lần chạy, kiểm tra tác động của S04 |

## M1–E2 · Sáu cặp bài chuyên sâu

| Bài và lời giải | Chỗ dễ vướng | Cách tự kiểm |
|---|---|---|
| [M1 · Bộ nhớ](advanced.md#bai-m1) | Ngoại lệ của một yêu cầu trở thành mặc định | Lần lượt đổi yêu cầu, tổ chức, thời gian và quyền |
| [M2 · Xóa](advanced.md#bai-m2) | Dọn nội dung đồng thời quên mốc phiên bản | Thử cả sáu thứ tự, dọn ở phút 90, phát lại ở phút 100 |
| [P1 · JSON-RPC](advanced.md#bai-p1) | Ghép nhầm khi phản hồi muộn | Đảo 41 và 42, sau đó gửi lặp và bỏ một phản hồi |
| [P2 · MCP](advanced.md#bai-p2) | Đơn đã gửi chưa chắc đã có ngày giao | Thêm một công cụ, so lỗi công cụ, lỗi giao thức và tra cứu hợp lệ |
| [R1 · RRF](advanced.md#bai-r1) | Làm tròn sớm làm hai điểm khác nhau thành bằng nhau | Đổi B thành Z, giữ nguyên thứ hạng và chạy hai cách tính |
| [R2 · Lọc](advanced.md#bai-r2) | Trùng top 3 chính xác mà vẫn thiếu ngoại lệ | Đẩy B xuống thứ tư rồi tách phép đo thuật toán khỏi chất lượng câu trả lời |
| [W1 · Outbox](advanced.md#bai-w1) | Lấy số việc tồn chia cho toàn bộ công suất | Tính thêm lượng mới mỗi giây rồi đổi công suất về đúng tốc độ nhận |
| [W2 · Inbox](advanced.md#bai-w2) | Trạng thái cuối đúng che một lần hồi sinh tài liệu | Đọc sau từng bước 9, 8, 9 trên hai tổ chức |
| [I1 · Bộ nhớ KV](advanced.md#bai-i1) | Token chung chưa chắc tạo thành khối dùng chung | So 3.071, 3.072 và 3.073 token |
| [I2 · Lập lịch](advanced.md#bai-i2) | Người mới đạt nhưng người đang đọc bị ngắt | Đo hai nhóm riêng và chỉ đếm 575 token sinh thêm |
| [E1 · So sánh](advanced.md#bai-e1) | Lưu lượng lớn che sự suy giảm ở khách nhỏ | Tính theo lượt và theo khách. Kiểm tra khi hai kết luận trái dấu |
| [E2 · Giám khảo](advanced.md#bai-e2) | Giám khảo tự thay đổi dù giữ nguyên vị trí | Lặp cùng thứ tự trước khi đảo, sau đó đối chiếu với bản ghi của kho tệp giả lập |

## Cách đọc kết quả của lần học thử

Ngày 01/01/2027, bốn tác nhân AI chia nhau giải các nhóm 01–10, 11–20, A1–A8 và M1–E2. Sau đó, toàn bộ bài đối chiếu được chạy lại theo đúng thứ tự của bản đồ 40 bài. Bản dùng để học thử đã bỏ các khối đáp án ẩn sau nút mở rộng. Ví dụ có sẵn và các phép kiểm trong bài vẫn nhìn thấy được. Câu trả lời ngắn được ghi trước khi so với ngân hàng. Tất cả 80 câu đều khớp. Kết quả này hữu ích để kiểm tra cách diễn đạt và bộ chấm, chưa cho biết một người mới sẽ nhớ được bao nhiêu sau một tuần.

| Lần thử | Điều quan sát được | Thay đổi trong giáo trình |
|---|---|---|
| Đọc và tự làm | Trả lời đúng câu ngắn vẫn có thể viết sai ca biên | Có đường từ cuối từng bài tới mã, kết quả và phản ví dụ |
| Cố tình gây lỗi | Đổi mặt nạ, bỏ một đạo hàm, ghi log vào stdout hoặc dọn dấu xóa sớm có thể phá từng phần khác nhau | Tách thí nghiệm theo nguyên nhân và chỉ cách khôi phục |
| Đọc chéo | Có lời giải nhận khóa JSON trùng, lẫn hết dữ liệu với JSON null hoặc đổi cả bản chép lời khi cắt ảnh | Thêm kiểm thử hồi quy cho 10, 13, 16, 19 và kiểm tra lại dữ liệu đối chứng |
| Chuyển sang đề khác | Tệp khởi đầu của bài máy chiếu đạt 5/18 và bài phát hành đạt 6/23. Hai cách giải tự viết đạt 18/18 và 23/23 trên bộ công khai | Cho chạy bộ chấm trên bản sao tạm. Tệp người học được giữ nguyên |
| Kiểm tra chính bộ test | Hai ca khởi đầu phát hiện 1/7 lỗi cache. Tám ca tự viết và chín ca tham khảo đều phát hiện 7/7 | Bài mới kiểm tra dự đoán trước rồi mới chấm khả năng tìm lỗi |

**Phạm vi đo.** Vòng học thử 40 bài ở trên dùng dữ liệu giả và các chương trình cục bộ. [Vòng thực nghiệm tiếp theo](../../live/results.md) đã chạy LLM, embedding, MCP SDK, PostgreSQL, pgvector, OCR và ASR trên CPU. Chưa có phép đo khả năng ghi nhớ của người học thật sau bảy ngày, chất lượng trên lưu lượng sản xuất hoặc hiệu năng GPU.

**Cách dùng cho portfolio.** Chọn một lỗi mình từng bỏ sót. Đưa đầu vào tối thiểu, dự đoán ban đầu, lệnh tái hiện, kết quả trước và sau sửa, cùng một trường hợp còn chưa xử lý vào [báo cáo thí nghiệm](../../projects/experiment.md). Một tuần sau, thử lại bằng dữ liệu mới rồi so với bản đầu.

Cách tổ chức này tham khảo [PRIMM](https://computingeducationresearch.org/projects/primm/) về dự đoán, chạy, phân tích, sửa và tự viết chương trình, [hướng dẫn của IES](https://ies.ed.gov/ncee/wwc/PracticeGuide/1) về xen kẽ ví dụ đã giải với bài tự làm và [nghiên cứu của Google về mutation testing](https://research.google/pubs/state-of-mutation-testing-at-google/) về thử độ nhạy của bộ kiểm thử. Các bài tập và ngưỡng trong kho do giáo trình thiết kế.
