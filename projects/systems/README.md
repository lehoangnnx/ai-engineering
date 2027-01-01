# Bảy bài tập lập trình dành cho AI Software Engineer

[Bản đồ kiến thức](../../paths/master/README.md) · [Tệp cần sửa](starter.py) · [Bộ chấm](grade.py) · [Lời giải tham khảo](reference.py)

**Muốn dùng công nghệ thật?** [Chạy dự án D1–D7](../field/README.md) · [Xem log đã đo](../field/results.md). Bộ bài ở đây dành cho bước luyện logic trước khi tích hợp.

## Chạy lần đầu

Dùng Python 3.9 trở lên, không cần thư viện ngoài, GPU hoặc khóa API. Nếu chưa có repo, chạy hai lệnh đầu. Nếu đã có bản mới nhất, mở terminal ở gốc repo và bắt đầu với lệnh thứ ba.

```sh
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
python3 -B projects/systems/grade.py --part D1
```

Chọn một bài bên dưới. Ghi đầu vào nhỏ nhất làm lộ lỗi, tự sửa đúng hàm trong `starter.py` và chạy lại với `--strict`. Lệnh có cờ này trả mã thoát khác 0 khi còn ca sai. Lệnh mặc định in chênh lệch để học. Không sửa bộ chấm để lấy điểm. Đây là dữ liệu giả và kiểm thử công khai, không phải một bộ đánh giá độc lập trên khách hàng thật.

| Bài | Hàm cần viết | Ban đầu | Giới hạn của bài |
|---|---|---|---|
| [D1 · RAG](../../paths/master/D1.md) | evidence | 3/5 | Đã có cạnh, chưa trích đồ thị bằng LLM |
| [D2 · Agent](../../paths/master/D2.md) | refund | 1/6 | Sự kiện tuần tự, chưa kết nối cổng tiền |
| [D3 · Hóa đơn](../../paths/master/D3.md) | invoice | 2/7 | Dữ liệu sau OCR, chưa ghi ERP |
| [D4 · SQL](../../paths/master/D4.md) | sales | 3/6 | SQLite trong bộ nhớ, một chỉ số |
| [D5 · Coding](../../paths/master/D5.md) | review | 2/6 | Giả định đã có kết quả từ runner tin cậy |
| [D6 · Voice](../../paths/master/D6.md) | playout | 2/6 | Chỉ kiểm tra vòng đời lượt, không có cuộc gọi |
| [D7 · Gợi ý](../../paths/master/D7.md) | rank | 1/6 | Nhận điểm có sẵn, chưa huấn luyện ranker |

```sh
python3 -B projects/systems/grade.py --part D1 --strict
python3 -B projects/systems/grade.py --strict
python3 -B projects/systems/grade.py --reference --strict
```

Lệnh hai kiểm tra cả bảy hàm của người học. Lệnh cuối chỉ chấm lời giải tham khảo. Tệp `reference.py` phải được giữ riêng khi giao nhiệm vụ cho coding agent nếu muốn tự đo khả năng giải bài. Với bài thử tích hợp [LLM, MCP SDK, PostgreSQL và pgvector](../../live/README.md), làm theo hướng dẫn môi trường riêng.

<a id="bao-ve"></a>

## Bảo vệ dự án

Chọn một bài đã làm, đổi bối cảnh nghiệp vụ, giữ cùng nguyên lý. Ví dụ chuyển quyền xem linh kiện thành quyền đọc hồ sơ nhân sự giả. Thêm ba ca mới trước khi sửa, gồm một ca hợp lệ, một ca phải dừng và một cặp chỉ khác thời điểm hoặc quyền.

| Hạng mục | 0 điểm | 1 điểm | 2 điểm |
|---|---|---|---|
| Nhu cầu | Chưa rõ người dùng | Có mô tả | Đo cách làm hiện tại và tác hại khi sai |
| Cơ chế | Chỉ nêu công cụ | Vẽ được luồng | Giải thích từng điểm kiểm tra và giới hạn |
| Thực thi | Không chạy được | Qua bộ công khai | Người khác chạy được từ môi trường sạch |
| Tổng quát hóa | Chỉ có ví dụ cũ | Có ca mới | Có ca riêng chưa dùng lúc sửa và báo cả lỗi |
| Vận hành | Chỉ có đường thành công | Có log và cảnh báo | Tái hiện sự cố, phục hồi, xác minh trạng thái |

Mục tiêu tự học là 8/10. Nếu còn lộ dữ liệu, ghi trùng hoặc thực thi ngoài quyền, dừng triển khai dù điểm cao. Trong README portfolio, ghi rõ số liệu mô phỏng, lần chạy thật, phần chưa kiểm chứng và lệnh tái hiện. [Mẫu báo cáo](../experiment.md) · [Thử thách phát hành](../../practice/release/README.md)
