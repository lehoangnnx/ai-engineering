# Tự kiểm · Bộ test có phát hiện cache RAG trả sai nguồn?

[← Tự luyện](../README.md) · Python 3.9+, thư viện chuẩn, chạy ngoại tuyến · Khoảng 20–30 phút

Hai tổ chức Sen và Mây cùng hỏi “Tải bảng kê ở đâu?”. Dịch vụ tìm thấy một câu trả lời đã lưu. Trong lúc đó quyền đọc có thể đã đổi, tài liệu có thể vừa được cập nhật hoặc đoạn dùng để trả lời đã biến mất. Bạn phụ trách kiểm thử trước khi bật lại cache.

**Viết dữ liệu kiểm thử trong [starter.py](starter.py).** Với mỗi tình huống, ghi trước kết quả mà bạn cho là đúng. Bộ chấm sẽ thử các ca đó trên bảy phiên bản hàm có lỗi. Mục tiêu là phát hiện từng lỗi và giải thích được ca nào đã phân biệt hai hành vi.

## Chạy lần đầu

Từ thư mục gốc của kho, chạy lệnh sau và ghi số lỗi phát hiện được.

```sh
python3 practice/detect/grade.py
```

Giữ nguyên hai ca có sẵn. Mỗi ca mới là một bộ ba gồm tên, từ điển những trường cần thay và dự đoán. Mỗi dòng bắt đầu từ **cùng một bản lưu gốc**. Thay đổi của dòng trước không truyền sang dòng sau. Ví dụ sau là một dòng để thêm bên trong danh sách `CASES`.

```python
("Còn hạn nhưng vừa mất quyền", {"can_read": False}, None),
```

Chỉ dùng dữ liệu viết trực tiếp. Bộ chấm đọc một phép gán `CASES = [...]`, không chạy hàm, biểu thức gọi hay lệnh import trong bài làm. Tên ca phải khác nhau.

## Hợp đồng cần kiểm tra

Giả sử ứng dụng đã khớp chính xác câu hỏi và mã tài liệu. Mỗi câu trả lời trích đúng **một đoạn**. Hàm trả mã đoạn đã trích khi được phép dùng lại câu trả lời, hoặc `None` để bỏ qua cache. Khi nhận `None`, dịch vụ có thể tra cứu lại theo quyền hiện tại. Chưa thể kết luận phải từ chối người hỏi.

| Dữ liệu | Giá trị gốc | Quy tắc |
|---|---|---|
| `org`, `cached_org` | `"sen"`, `"sen"` | Tổ chức đang làm việc phải trùng tổ chức của bản lưu |
| `can_read` | `True` | Dịch vụ xác nhận người dùng hiện còn quyền đọc tài liệu trong tổ chức đang làm việc |
| `version`, `cached_version` | `3`, `3` | Phiên bản tài liệu hiện hành phải khớp phiên bản lúc lưu |
| `now`, `expires_at` | `59`, `60` | Hai mốc giây trên cùng đồng hồ. Chỉ dùng khi `now < expires_at` |
| `cited`, `chunks` | `"P2"`, `["P2"]` | Mã đã trích phải còn trong danh sách đoạn hiện có của tài liệu. Phải trả đúng mã ấy dù thứ tự các đoạn thay đổi |

Mọi điều kiện phải cùng đúng. Chẳng hạn, một người có quyền đọc ở cả hai nơi vẫn cần câu trả lời của đúng tổ chức. Nếu tài liệu hoặc quyền đã mất, ứng dụng đặt `can_read=False`. Một phiên bản cũ không tự trở nên hợp lệ vì cache còn hạn.

Mã và tên là chuỗi khác rỗng, không thừa khoảng trắng hai đầu, phân biệt hoa thường. `chunks` là danh sách các mã khác nhau, có thể rỗng. Thời điểm và phiên bản là số nguyên không âm. Quyền đọc là boolean. Đây là đầu vào giả lập do dịch vụ cung cấp.

## Tự thử rồi giải thích

1. Dự đoán và chạy ca mất quyền ở trên. Thử thay đổi thêm cả tổ chức trong **cùng ca**. Vì sao phiên bản bỏ kiểm tra quyền có thể lại qua được ca khó hơn?
2. Thêm các ca bạn còn thiếu. Nếu một lỗi chưa bị bắt, tìm hai đầu vào chỉ khác nhau ở một điều kiện khiến đáp án đổi. Với ca trả sai nguồn, so mã cụ thể ngay cả khi cả hai cách đều cho dùng cache.
3. Khi đã bắt đủ lỗi, bỏ lần lượt từng ca. Có ca nào không làm điểm giảm nhưng vẫn đáng giữ để mô tả rủi ro khác không? Ghi lại một lỗi thực tế nằm ngoài hợp đồng này.

```sh
python3 practice/detect/grade.py --strict
```

Bộ chấm kiểm tra cấu trúc và tất cả dự đoán trước. Nếu có lỗi, chương trình báo **chưa chấm** và trả mã thoát 2. Với dữ liệu đúng, mỗi phiên bản lỗi chỉ được tính một lần dù nhiều ca cùng bắt được. Chế độ thường trả mã 0 sau khi chấm. Chế độ `--strict` trả mã 1 nếu còn phiên bản chưa bị phát hiện, mã 0 khi phát hiện đủ.

<details>
<summary>Đối chiếu sau khi tự viết bộ ca</summary>

| Bộ ca | Số ca đúng nhãn | Số phiên bản lỗi bị phát hiện |
|---|---:|---:|
| Ban đầu | 2 | 1/7 |
| [Đối chiếu](reference.py) | 9 | 7/7 |

- Một ca hợp lệ đã phát hiện phiên bản luôn bỏ qua cache. Ca `now=61` không phát hiện phép so sánh `<=` viết nhầm, vì cả hai phiên bản đều bỏ cache lúc đó. Phải thử đúng giây 60.
- Nếu vừa khác tổ chức vừa mất quyền, phiên bản bỏ kiểm tra quyền vẫn dừng ở điều kiện tổ chức. Tách hai ca để biết điều kiện nào đang bị bỏ qua.
- Với `["P1", "P2"]`, mã trả về phải là `"P2"`. Chỉ kiểm tra khác `None` sẽ bỏ lọt phiên bản lấy phần tử đầu.
- Danh sách rỗng và danh sách chỉ chứa đoạn khác cùng bắt một lỗi. Giữ cả hai để kiểm tra cả trường hợp chưa có bằng chứng và có dữ liệu nhưng thiếu đúng nguồn đã trích.

```sh
python3 practice/detect/grade.py --reference --strict
python3 -m unittest discover -s practice/detect -v
```

Điểm 7/7 chỉ áp dụng cho bảy lỗi cài sẵn. Hàm không đọc nội dung câu trả lời. Nếu ai đó sửa nội dung mà giữ nguyên mã đoạn và phiên bản, phép kiểm tra này có thể vẫn qua. Bước tiếp theo là đối chiếu từng khẳng định với nội dung nguồn.

</details>

## Liên hệ với bài đã học

- [A4 · Truy xuất](../../agents/04-retrieval.md) giúp phân biệt tài liệu có liên quan với đúng đoạn chứng minh câu trả lời.
- [R2 · Phạm vi tìm kiếm](../../deep/retrieval-lab.md) đặt câu hỏi về quyền trước khi truy xuất và khi dùng lại kết quả.
- [M2 · Dữ liệu đã xóa](../../deep/memory-lab.md) giải thích vì sao cần đối chiếu trạng thái hiện tại ngay cả khi bản lưu chưa hết hạn.
- [A8 · Đánh giá agent](../../agents/08-evals.md) giúp tách số ca kiểm thử đúng nhãn khỏi số hành vi sai mà chúng phát hiện.

Bài tập áp dụng ý tưởng **mutation testing** trong [State of Mutation Testing at Google](https://research.google/pubs/state-of-mutation-testing-at-google/) của Petrović và Ivanković. Một dòng có thể đã được chạy mà test chưa kiểm tra kỹ kết quả của nó. Bài này dùng bảy thay đổi nhỏ viết sẵn trong [bộ chấm](grade.py) để người học lần theo từng lỗi bằng tay.
