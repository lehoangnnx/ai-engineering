# Duy trì website AI Engineering

[Website](https://lehoangnnx.github.io/ai-engineering/) · [Mục lục gốc](../practice/map.md) · [Quy trình xuất bản](../.github/workflows/pages.yml)

Hai mục lục hợp thành khóa học. [40 bài gốc](../practice/map.md) giữ nguyên mã và đường dẫn. [Phần mở rộng](../paths/master/README.md) khai báo H1–H6, D1–D7 và K1–K4, đường dẫn tương đối tính từ thư mục của chính tệp đó. Chỉ các dòng bảng mở đầu bằng liên kết mã bài và dấu · được dùng làm bài học. Không đổi mã nếu muốn giữ tiến độ. Các ví dụ hồi quy trong E2E kiểm tra D1, D2 và tìm HyDE ở H3.

## Muốn sửa một bài

Mở liên kết **Xem bản Markdown trên GitHub** ở cuối trang học. Chỉnh tệp đó và đưa thay đổi vào `main`. Nếu muốn sửa cả tiêu đề hiển thị trong mục lục, sửa cột đầu của [bảng bài học](../practice/map.md). Không sửa HTML trong `web/dist/` vì mỗi lần dựng, chương trình tạo lại thư mục này.

## Tổ chức nội dung

- `practice/map.md` quy định các chặng, thứ tự và tệp nguồn. Dòng `##` mở một chặng. Chặng chỉ xuất hiện khi có bài bên dưới. Mỗi dòng bài có dạng `| [01 · Python](../lessons/01-python.md) | Bài nên ôn | Bài tự làm |`. Đường dẫn tính từ `practice/`. Dùng mã duy nhất gồm chữ Latin, số, dấu gạch nối hoặc gạch dưới.
- Để **đổi tên hoặc di chuyển** một bài, giữ mã, cập nhật đường dẫn ở mục lục và sửa các liên kết đến tệp cũ. Để đổi chặng, chuyển cả dòng. Đường dẫn web và tiến độ đều sử dụng mã, chẳng hạn `A1` có URL `bai-a1.html`. Giữ nguyên cả chữ hoa lẫn chữ thường. Tránh dùng lại mã đã bỏ cho nội dung khác.
- Để **thêm bài**, tạo tệp Markdown, thêm dòng tương ứng rồi kiểm tra bước dựng. Để **gỡ bài khỏi mục lục**, bỏ dòng đó và sửa các liên kết liên quan. Trang chủ tự đếm số chặng, số bài, tính thời gian đọc và tự nối bài kế tiếp. Khi gỡ hẳn tệp, kiểm tra liên kết từ bài khác và cân nhắc giữ một trang chuyển hướng nếu URL đã được chia sẻ.
- Bản GitHub và chương trình ôn bằng Python có kiểm tra riêng cho bộ 40 bài hiện tại. Nếu thay đổi chương trình chính, đồng bộ [ngân hàng câu hỏi](../practice/checkpoints.csv), [mã bài trong CLI](../practice/study.py), [lời giải](../practice/solutions/README.md), thanh điều hướng Markdown và [các kiểm tra giáo trình](../scripts/check.py). Các bài đọc bổ sung có thể chỉ cần một tệp Markdown trong `reference/` và một liên kết từ bài hoặc [thư viện](../RESOURCES.md).

## Minh họa và bài tập

Dùng tiêu đề `##` cho mỗi phần để tạo mục lục bên phải. Code có thể ghi ngôn ngữ `python`, `bash`, `sql` hoặc `json`. Công thức ngắn đặt giữa hai dấu `$`, công thức riêng một khối đặt giữa hai dòng `$$`. Bảng dài có thanh cuộn ngang.

Để chèn ảnh, dùng cú pháp Markdown với mô tả và đường dẫn tương đối tới ảnh nằm trong repo, ví dụ `![Gà con trên chồng sách](../web/cover.svg)` nếu bài đặt trong `lessons/`. Có thể dùng PNG, JPEG, GIF, WebP, AVIF và SVG. Chỉ thêm hình có quyền sử dụng. Ảnh và sơ đồ đều có thể phóng to. Sơ đồ sau minh họa cách website nhận thay đổi.

```mermaid
flowchart TD
  M["Mục lục Markdown"] --> G["Tạo trang HTML"]
  L["Bài học và hình ảnh"] --> G
  G --> T{"Kiểm thử trên trình duyệt"}
  T -->|Đạt| P["GitHub Pages"]
  T -->|Lỗi| H["Giữ bản đang public"]
  P --> B["Trình duyệt người học"]
  B --> S["Tiến độ trên thiết bị"]
```

Dùng `<details>` cùng `<summary>` để ẩn lời giải, chừa một dòng trống trước đoạn Markdown trong khối. Trình dựng chỉ cho phép một số thẻ HTML cần thiết. Không nhúng script hoặc iframe từ nguồn ngoài.

## Chạy tại máy và kiểm tra trước khi phát hành

Dùng Node.js 24 và Python 3. Chạy ở gốc repo.

```bash
npm ci --prefix web --ignore-scripts
npm test --prefix web
npm run build --prefix web
python3 -m http.server 8139 --bind 127.0.0.1 --directory web/dist
```

Mở `http://127.0.0.1:8139/`. Ở terminal thứ hai, cài Chromium của Playwright một lần, hoặc đặt biến `CHROME_PATH` trỏ tới Chrome đã cài rồi bỏ qua lệnh cài đặt.

```bash
node web/node_modules/playwright-core/cli.js install --only-shell chromium
node web/e2e.mjs http://127.0.0.1:8139/
node web/content-e2e.mjs http://127.0.0.1:8139/
python3 -B scripts/check.py
```

`catalog.mjs` đọc mục lục. `render.mjs` chuyển Markdown sang HTML. `views.mjs` dựng trang chủ và bố cục bài học. `build.mjs` viết trang tĩnh, bộ tìm kiếm, phông chữ và thư viện hỗ trợ. Mỗi tệp HTML mở độc lập nên tải lại một bài không cần máy chủ ứng dụng. Thư viện công thức, sơ đồ và tô màu mã được tải trên những trang dùng chúng.

GitHub Actions kiểm tra bản dựng trong đường dẫn con trước khi gửi riêng `web/dist/` lên Pages. Pull request chỉ kiểm tra. Sau khi triển khai từ `main`, quy trình kiểm tra lại URL công khai. Nếu lần kiểm tra sau triển khai thất bại, xem log mục `smoke`, sửa hoặc hoàn nguyên thay đổi bằng commit mới. Bước này không tự quay lui.

## Tiến độ và quyền riêng tư

`app.js` lưu vị trí theo từng khối nội dung, phần đang mở, tỷ lệ đọc xa nhất, dấu trang và trạng thái hoàn thành trong `localStorage` với khóa `ae.v1`. Trình duyệt khôi phục theo khối, sau đó dùng tiêu đề gần nhất hoặc số pixel nếu bài đã chỉnh sửa. Mở liên kết đến một phần cụ thể sẽ ưu tiên phần đó. Hoàn thành là thao tác chủ động sau khi làm bài. Lần sau, nút trên trang chủ ưu tiên bài đang dở hoặc bài chưa hoàn thành tiếp theo.

Dữ liệu chỉ nằm ở trình duyệt hiện tại. Không có tài khoản hay cơ sở dữ liệu tiến độ. Xóa dữ liệu trang hoặc kết thúc phiên riêng tư có thể làm mất tiến độ. Mở **Chuyển tiến độ sang máy khác**, tải tệp JSON rồi nhập ở thiết bị mới. Sau khi xác nhận, dữ liệu nhập sẽ thay thế tiến độ hiện tại. Điểm ôn và tệp đánh dấu của CLI Python là dữ liệu độc lập.
