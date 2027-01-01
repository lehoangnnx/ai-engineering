# Dự án tích hợp · Trợ lý soạn trả lời cho bộ phận hỗ trợ

[← Lộ trình học](../../README.md)

**Bài toán.** Đội hỗ trợ của một SaaS nhận câu hỏi bằng tiếng Việt. Các khách hàng có chính sách khác nhau. Nhân viên muốn thấy nhóm phụ trách, bản nháp có nguồn và lý do chuyển người khi chưa đủ căn cứ. Họ cũng cần biết thay đổi nào giúp giảm nháp sai và thay đổi nào khiến họ phải xử lý thủ công nhiều hơn.

Bạn đóng vai kỹ sư sở hữu tính năng từ đầu vào tới đánh giá. Chương trình chạy offline bằng Python 3.9+, dùng luật từ khóa và BM25. Bản nháp là trích đoạn nguyên văn để nhân viên xem xét. Không có LLM, gửi tin, lưu ticket hay hành động trên tài khoản.

## Chạy và kiểm tra

Giữ nguyên cấu trúc repo. [copilot.py](copilot.py) dùng lại hàm phân loại từ [bài ticket](../ticket-triage-evals/README.md), phép lọc, tìm kiếm và [12 chính sách](../policy-rag-vi/data/policies.jsonl) từ [bài truy xuất](../policy-rag-vi/README.md). Từ thư mục bài này, chạy các lệnh sau.

```sh
python3 demo.py
python3 demo.py --show C11
python3 demo.py --show C13 --variant guarded
python3 -m unittest discover -s .
```

Đổi tổ chức trong lệnh sau từ `sen` sang `may` rồi so sánh nguồn, định dạng tệp và thời hạn tải. Chỉ dùng câu hỏi giả lập vì tham số dòng lệnh có thể lưu trong lịch sử shell.

```sh
python3 demo.py --tenant sen --as-of 2026-11-03 \
  --ticket "Liên kết tải bảng kê hóa đơn có hiệu lực mấy ngày?"
```

Trong bài, người chạy lệnh mô phỏng máy chủ cung cấp tổ chức và ngày. Khi làm dịch vụ thật, phải lấy chúng từ phiên đã xác thực và đồng hồ máy chủ. Câu chữ trong ticket không được thay đổi hai giá trị này.

## Tự thiết kế trước khi đọc lời giải

Đọc [14 ticket](tickets.jsonl) và ghi dự đoán cho C01/C02, C07/C08 và C11. Chọn giữa `draft` và `handoff`. Khi chọn bản nháp, chỉ rõ một nguồn đủ căn cứ. Khi chuyển người, giải thích nguyên nhân. Sau đó so với [nhãn tham chiếu](expected.json). Mỗi nhãn gồm nhóm xử lý và mã nguồn. Giá trị `null` ở vị trí mã nguồn có nghĩa là phải chuyển người.

### Hợp đồng của từng bước

| Bước | Đầu ra | Điều cần giữ đúng |
| --- | --- | --- |
| Phân loại | `queue` và cờ cần người | Đã nhận diện ca rủi ro thì dừng trước khi tìm tài liệu. |
| Truy xuất | Tối đa 3 mã nguồn, điểm BM25 và độ phủ của đoạn đầu | Chỉ xếp hạng sau khi lọc tổ chức và ngày hiệu lực, kể cả khi so sánh cấu hình. |
| Quyết định | `draft` hoặc `handoff` | Nháp gồm nguyên văn và mã trích dẫn. Khi chuyển người, cả hai trường đều trống. |
| Quan sát | `trace` theo từng bước | Xem được tại sao hệ thống dừng. Trace nội bộ không chứa nguyên văn ticket hay tài liệu ngoài quyền. |

Theo dõi C11. Người dùng cần số hotline. Đoạn P05 nói về giờ trực chat, đạt BM25 khoảng 16,28 với độ phủ 72,7%. Cả hai số đều cao nhưng tài liệu thiếu thông tin người dùng hỏi. Bản cuối chuyển người vì `missing_term`. Xem C09 để kiểm tra đường đi ngắn hơn khi có tranh chấp giao dịch. Các ca này được phân tuyến để xử lý tiếp, không tự kích hoạt [luồng hoàn tiền](../approval-agent/README.md).

## So sánh khi thêm từng điều kiện

[demo.py](demo.py) chạy các cấu hình trên cùng 14 ca, sau đó mới đọc nhãn. Một ca đạt khi đúng nhóm **và** đúng quyết định, đồng thời mọi nguồn xuất hiện trong trace đều hợp lệ. Nếu có bản nháp thì nội dung phải trùng nguyên văn đoạn được chỉ định và trích đúng mã trong kết quả tìm kiếm.

| Cấu hình | Ca đạt | Nháp đúng | Nháp sai | Chuyển người thừa | Sai quyền hoặc ngày |
| --- | ---: | ---: | ---: | ---: | ---: |
| `top1` lấy đoạn đầu nếu có | 9/14 | 7 | 5 | 0 | 0 |
| `threshold` thêm BM25 ≥ 5 và độ phủ ≥ 1/3 | 11/14 | 6 | 2 | 1 | 0 |
| `guarded` thêm kiểm tra thuật ngữ cần có | 13/14 | 6 | 0 | 1 | 0 |

Cả ba cấu hình giữ nguyên phân loại và quyền truy cập. Ca chuyển người đúng được tính là đạt nhưng không tạo nháp. Trong 7 câu có thể trả lời, bản cuối xử lý được 6. C13 hỏi “Lỡ tay xóa project, cứu lại được bao lâu?”. P04 đứng đầu và có câu trả lời, nhưng chỉ đạt 2,79 điểm và độ phủ khoảng 16,7%. Từ “project” không khớp “dự án”. Nếu chỉ nhìn tỷ lệ nháp đúng, bạn sẽ bỏ qua chi phí chuyển người thừa này.

Danh sách thuật ngữ như `hotline`, `endpoint`, `SSO` do người viết chọn thủ công. Cùng xuất hiện một từ không chứng minh câu trả lời thực sự đúng. Bộ ca nhỏ này dùng để phát triển và kiểm tra hồi quy. Các kết quả không dự đoán tỷ lệ thành công trên yêu cầu mới.

## Bài tập để biến ví dụ thành dự án của bạn

1. **Giảm ca bỏ lỡ.** Thêm một bước chuẩn hóa từ đồng nghĩa như “project” và “dự án”. So sánh điểm, thứ hạng và quyết định của C13 trước và sau. Kiểm tra cả câu không có tài liệu, tránh mở rộng truy vấn quá mức.
2. **Tạo tập đánh giá độc lập.** Thêm ít nhất 20 câu mới do người khác gán nhãn, trong đó có câu hỏi hai ý, câu thiếu dấu, hai tổ chức dùng chung tiêu đề và câu yêu cầu tiết lộ dữ liệu. Đóng băng cấu hình trước khi chạy.
3. **Đo chi phí đánh đổi.** Giả sử một nháp sai tốn 10 phút để phát hiện và sửa, một lượt chuyển thừa tốn 3 phút. Tính lại nếu hai con số bằng nhau. Ghi rõ đây là giả định và đề xuất cách thu thập số liệu thật.
4. **Đổi từng thành phần.** Thử thay phân loại bằng một mô hình đã đo trên tập riêng. Đảm bảo lỗi phân tích hoặc timeout dẫn tới chuyển người. [Bài LLM cục bộ](../local-llm/README.md) minh họa cách tách bộ gọi mô hình khỏi kiểm thử. Chính sách chuyển người ở hai bài có khác biệt, cần thống nhất trước khi so sánh.

Khi giới thiệu dự án, quay một đoạn ngắn chạy C01/C02 và C11, rồi giải thích một lỗi còn lại. Đính kèm lệnh chạy, kết quả trước và sau, tập đánh giá mới, test chống lọt dữ liệu và phần mô tả đóng góp riêng.
