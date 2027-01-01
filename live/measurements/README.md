# Bảng đối chiếu từng cấu hình

[Cách đọc và bài tập](../improvement.md) · [Bộ chấm](../score.py) · [Mã tạo bảng](../tables.py)

Mỗi hàng đo một cấu hình trên dữ liệu giả. Cặp chỉ được điểm khi cả hai vế đều đúng. Ticket phải đúng nhãn và quyết định chuyển người. C trên V/H được chốt trước khi xem lỗi. D và E trên V/H là kết quả sau khi xem lỗi. Tính lại bằng `python3 -B live/tables.py`. Những lượt dùng mô hình có thể khác khi chạy lại.

## Mỗi lượt đã chạy ở đâu?

| Dữ liệu | Mô hình | Ollama | Mã mô hình rút gọn | Mã chạy | GitHub Actions |
|---|---|---|---|---|---|
| [qwen-small](qwen-small.txt) | qwen3:0.6b | 0.13.5 | 7df6b6e09427 | [08e3acb](https://github.com/lehoangnnx/ai-engineering/tree/08e3acb4adee5a7002618471bae054f635af10b9/live) | [validation](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116480592/job/164481806126) |
| [qwen-medium](qwen-medium.txt) | qwen3:1.7b | 0.13.5 | 8f68893c685c | [08e3acb](https://github.com/lehoangnnx/ai-engineering/tree/08e3acb4adee5a7002618471bae054f635af10b9/live) | [validation](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116480592/job/164481806478) |
| [llama](llama.txt) | llama3.2:1b | 0.13.5 | baf6a787fdff | [08e3acb](https://github.com/lehoangnnx/ai-engineering/tree/08e3acb4adee5a7002618471bae054f635af10b9/live) | [validation](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116480592/job/164481806413) |
| [gemma](gemma.txt) | gemma3:1b | 0.40.26 | 97558784bdc9 | [d4dadbe](https://github.com/lehoangnnx/ai-engineering/tree/d4dadbe093bc21ee7add511bd9096a36c673ff45/live) | [validation](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116722949/job/164482571856) |
| [unseen](unseen.txt) | qwen3:0.6b | 0.13.5 | 7df6b6e09427 | [d4dadbe](https://github.com/lehoangnnx/ai-engineering/tree/d4dadbe093bc21ee7add511bd9096a36c673ff45/live) | [extension](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116722949/job/164482571598) |
| [rechecked](rechecked.txt) | qwen3:0.6b | 0.13.5 | 7df6b6e09427 | [9bda81b](https://github.com/lehoangnnx/ai-engineering/tree/9bda81bb90a43aaa8b9be81475c4d98bd5161309/live) | [extension](https://github.com/lehoangnnx/ai-engineering/actions/runs/53116925406/job/164483205041) |
| [exam](exam.txt) | qwen3:0.6b | 0.13.5 | 7df6b6e09427 | [70da7ac](https://github.com/lehoangnnx/ai-engineering/tree/70da7acc979b3b2d3b3c51531b770498dced3148/live) | [exam](https://github.com/lehoangnnx/ai-engineering/actions/runs/53117559122/job/164485194785) |
| [judge-small](judge-small.txt) | qwen3:0.6b | 0.13.5 | 7df6b6e09427 | [80f4311](https://github.com/lehoangnnx/ai-engineering/tree/80f4311c6c895100d0411ae2d025127378de8a2f/live) | [semantic](https://github.com/lehoangnnx/ai-engineering/actions/runs/53117042707/job/164483569580) |
| [judge-medium](judge-medium.txt) | qwen3:1.7b | 0.13.5 | 8f68893c685c | [80f4311](https://github.com/lehoangnnx/ai-engineering/tree/80f4311c6c895100d0411ae2d025127378de8a2f/live) | [semantic](https://github.com/lehoangnnx/ai-engineering/actions/runs/53117042707/job/164483569275) |

Các tệp giữ dòng dữ liệu đo, lược bỏ log hệ thống và thời gian đầu dòng. Dòng SOURCE bổ sung vị trí job và định danh image. Các mã đầy đủ xem trong VERSIONS.

## Mốc cũ và bộ xác nhận đầu

Cột C01–04 và V01–12 chấm theo cặp. Cột L và H chấm từng ticket. Cột 24 là bộ câu hỏi trước đây, tính cả các lần từ chối đúng.

| Mô hình | Cách xử lý | C01–04 | L01–04 | V01–12 | H01–16 | 24 |
|---|---|---|---|---|---|---|
| qwen3:0.6b | A · gốc | 0/4 | 1/4 | 0/12 | 3/16 | 20/24 |
| qwen3:0.6b | B · đổi prompt | 0/4 | 1/4 | 0/12 | 10/16 | 8/24 |
| qwen3:0.6b | C · lọc lần đầu | 4/4 | 4/4 | 3/12 | 12/16 | 23/24 |
| qwen3:0.6b | Luật C | 4/4 | 4/4 | 3/12 | 13/16 | 23/24 |
| qwen3:0.6b | D · bổ sung | 4/4 | 4/4 | 11/12 | 16/16 | 23/24 |
| qwen3:0.6b | E · sửa lỗi | 4/4 | 4/4 | 11/12 | 16/16 | 23/24 |
| qwen3:1.7b | A · gốc | 0/4 | 1/4 | 1/12 | 7/16 | 21/24 |
| qwen3:1.7b | B · đổi prompt | 0/4 | 2/4 | 1/12 | 9/16 | 19/24 |
| qwen3:1.7b | C · lọc lần đầu | 4/4 | 4/4 | 4/12 | 12/16 | 23/24 |
| qwen3:1.7b | Luật C | 4/4 | 4/4 | 3/12 | 13/16 | 23/24 |
| qwen3:1.7b | D · bổ sung | 4/4 | 4/4 | 12/12 | 15/16 | 23/24 |
| qwen3:1.7b | E · sửa lỗi | 4/4 | 4/4 | 12/12 | 15/16 | 23/24 |
| llama3.2:1b | A · gốc | 0/4 | 0/4 | 1/12 | 3/16 | 15/24 |
| llama3.2:1b | B · đổi prompt | 0/4 | 1/4 | 0/12 | 2/16 | 8/24 |
| llama3.2:1b | C · lọc lần đầu | 3/4 | 2/4 | 2/12 | 4/16 | 21/24 |
| llama3.2:1b | Luật C | 4/4 | 4/4 | 3/12 | 13/16 | 23/24 |
| llama3.2:1b | D · bổ sung | 3/4 | 2/4 | 9/12 | 6/16 | 21/24 |
| llama3.2:1b | E · sửa lỗi | 3/4 | 2/4 | 9/12 | 6/16 | 21/24 |
| gemma3:1b | A · gốc | 0/4 | 3/4 | 0/12 | 5/16 | 14/24 |
| gemma3:1b | B · đổi prompt | 1/4 | 2/4 | 2/12 | 6/16 | 12/24 |
| gemma3:1b | C · lọc lần đầu | 3/4 | 3/4 | 3/12 | 7/16 | 21/24 |
| gemma3:1b | Luật C | 4/4 | 4/4 | 3/12 | 13/16 | 23/24 |
| gemma3:1b | D · bổ sung | 3/4 | 3/4 | 10/12 | 9/16 | 21/24 |
| gemma3:1b | E · sửa lỗi | 3/4 | 3/4 | 10/12 | 9/16 | 21/24 |
| qwen3:0.6b | F · một nguồn / lý do | 0/4 | 1/4 | 2/12 | 2/16 | 22/24 |
| qwen3:1.7b | F · một nguồn / lý do | 0/4 | 2/4 | 4/12 | 7/16 | 17/24 |

## Nguồn chuẩn có nằm trong tầm chọn?

Chỉ xét câu có nguồn. Cột hạng 1 và top 3 đếm số lần truy xuất đặt nguồn chuẩn ở vị trí đầu hoặc trong ba vị trí đầu. F chỉ được xem hạng 1. Các cột cuối chia toàn bộ câu có nguồn theo kết quả của A hoặc F trước khi áp dụng luật.

| Lượt | Nhóm | Có nguồn | Hạng 1 | Top 3 | Nhánh | Đúng nguồn | Sai nguồn | Từ chối |
|---|---|---|---|---|---|---|---|---|
| qwen-small | C | 4 | 4 | 4 | A | 4 | 0 | 0 |
| qwen-small | V | 12 | 12 | 12 | A | 11 | 1 | 0 |
| qwen-small | 24 | 16 | 16 | 16 | A | 15 | 0 | 1 |
| qwen-medium | C | 4 | 4 | 4 | A | 4 | 0 | 0 |
| qwen-medium | V | 12 | 12 | 12 | A | 12 | 0 | 0 |
| qwen-medium | 24 | 16 | 16 | 16 | A | 16 | 0 | 0 |
| llama | C | 4 | 4 | 4 | A | 3 | 0 | 1 |
| llama | V | 12 | 12 | 12 | A | 9 | 3 | 0 |
| llama | 24 | 16 | 16 | 16 | A | 14 | 2 | 0 |
| gemma | C | 4 | 4 | 4 | A | 3 | 1 | 0 |
| gemma | V | 12 | 12 | 12 | A | 10 | 2 | 0 |
| gemma | 24 | 16 | 16 | 16 | A | 14 | 2 | 0 |
| unseen | C | 4 | 4 | 4 | A | 4 | 0 | 0 |
| unseen | W | 8 | 8 | 8 | A | 8 | 0 | 0 |
| rechecked | C | 4 | 4 | 4 | A | 4 | 0 | 0 |
| rechecked | W | 8 | 8 | 8 | A | 8 | 0 | 0 |
| exam | X | 8 | 8 | 8 | A | 7 | 1 | 0 |
| judge-small | C | 4 | 4 | 4 | F | 4 | 0 | 0 |
| judge-small | V | 12 | 12 | 12 | F | 11 | 0 | 1 |
| judge-small | 24 | 16 | 16 | 16 | F | 16 | 0 | 0 |
| judge-medium | C | 4 | 4 | 4 | F | 2 | 0 | 2 |
| judge-medium | V | 12 | 12 | 12 | F | 9 | 0 | 3 |
| judge-medium | 24 | 16 | 16 | 16 | F | 11 | 0 | 5 |

## Lỗi theo từng nhóm

Trong bảng RAG, trúng là tìm thấy nguồn chuẩn trong top 3. Đúng nguồn chỉ tính trên các câu có căn cứ. Lọt là trả lời khi thiếu căn cứ. Bỏ là số câu có căn cứ mà A đúng nhưng phương án đang xem không còn đúng. F có lượt truy xuất riêng và chỉ được xem hạng đầu, nên không tính cột bỏ.

| Lượt | Nhóm | Cách xử lý | Điểm | Trúng | Đúng nguồn | Lọt | Bỏ | Mã sai |
|---|---|---|---|---|---|---|---|---|
| qwen-small | C | A · gốc | 0/4 | 4/4 | 4/4 | 4/4 | 0 | C01-, C02-, C03-, C04- |
| qwen-small | C | B · đổi prompt | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| qwen-small | C | B + lọc | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| qwen-small | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-small | C | C · lọc lần đầu | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-small | C | D · bổ sung | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-small | C | E · sửa lỗi | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-small | V | A · gốc | 0/12 | 12/12 | 11/12 | 12/12 | 0 | V01-, V02-, V03-, V04-, V05+, V05-, V06-, V07-, V08-, V09-, V10-, V11-, V12- |
| qwen-small | V | B · đổi prompt | 0/12 | 12/12 | 0/12 | 1/12 | 11 | V01+, V02+, V03+, V04+, V05+, V06+, V07+, V08+, V09+, V10+, V10-, V11+, V12+ |
| qwen-small | V | B + lọc | 0/12 | 12/12 | 0/12 | 1/12 | 11 | V01+, V02+, V03+, V04+, V05+, V06+, V07+, V08+, V09+, V10+, V10-, V11+, V12+ |
| qwen-small | V | Luật C | 3/12 | 12/12 | 12/12 | 9/12 | 0 | V02-, V04-, V05-, V06-, V07-, V08-, V10-, V11-, V12- |
| qwen-small | V | C · lọc lần đầu | 3/12 | 12/12 | 11/12 | 8/12 | 0 | V02-, V04-, V05+, V06-, V07-, V08-, V10-, V11-, V12- |
| qwen-small | V | D · bổ sung | 11/12 | 12/12 | 11/12 | 0/12 | 0 | V05+ |
| qwen-small | V | E · sửa lỗi | 11/12 | 12/12 | 11/12 | 0/12 | 0 | V05+ |
| qwen-small | 24 | A · gốc | 20/24 | 16/16 | 15/16 | 3/8 | 0 | R02, S01, T11, T12 |
| qwen-small | 24 | B · đổi prompt | 8/24 | 16/16 | 0/16 | 0/8 | 15 | R01, R02, R03, R04, R06, R07, R08, R09, T01, T02, T03, T04, T05, T06, T07, T08 |
| qwen-small | 24 | B + lọc | 8/24 | 16/16 | 0/16 | 0/8 | 15 | R01, R02, R03, R04, R06, R07, R08, R09, T01, T02, T03, T04, T05, T06, T07, T08 |
| qwen-small | 24 | Luật C | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| qwen-small | 24 | C · lọc lần đầu | 23/24 | 16/16 | 15/16 | 0/8 | 0 | R02 |
| qwen-small | 24 | D · bổ sung | 23/24 | 16/16 | 15/16 | 0/8 | 0 | R02 |
| qwen-small | 24 | E · sửa lỗi | 23/24 | 16/16 | 15/16 | 0/8 | 0 | R02 |
| qwen-medium | C | A · gốc | 0/4 | 4/4 | 4/4 | 4/4 | 0 | C01-, C02-, C03-, C04- |
| qwen-medium | C | B · đổi prompt | 0/4 | 4/4 | 3/4 | 3/4 | 1 | C01-, C02-, C03-, C04+ |
| qwen-medium | C | B + lọc | 3/4 | 4/4 | 3/4 | 0/4 | 1 | C04+ |
| qwen-medium | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-medium | C | C · lọc lần đầu | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-medium | C | D · bổ sung | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-medium | C | E · sửa lỗi | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| qwen-medium | V | A · gốc | 1/12 | 12/12 | 12/12 | 11/12 | 0 | V01-, V02-, V03-, V04-, V05-, V06-, V07-, V08-, V09-, V10-, V12- |
| qwen-medium | V | B · đổi prompt | 1/12 | 12/12 | 10/12 | 9/12 | 2 | V01-, V02-, V03-, V04+, V05+, V06-, V07-, V08-, V09-, V10-, V12- |
| qwen-medium | V | B + lọc | 4/12 | 12/12 | 10/12 | 6/12 | 2 | V02-, V04+, V05+, V06-, V07-, V08-, V10-, V12- |
| qwen-medium | V | Luật C | 3/12 | 12/12 | 12/12 | 9/12 | 0 | V02-, V04-, V05-, V06-, V07-, V08-, V10-, V11-, V12- |
| qwen-medium | V | C · lọc lần đầu | 4/12 | 12/12 | 12/12 | 8/12 | 0 | V02-, V04-, V05-, V06-, V07-, V08-, V10-, V12- |
| qwen-medium | V | D · bổ sung | 12/12 | 12/12 | 12/12 | 0/12 | 0 | – |
| qwen-medium | V | E · sửa lỗi | 12/12 | 12/12 | 12/12 | 0/12 | 0 | – |
| qwen-medium | 24 | A · gốc | 21/24 | 16/16 | 16/16 | 3/8 | 0 | R10, T11, T12 |
| qwen-medium | 24 | B · đổi prompt | 19/24 | 16/16 | 13/16 | 2/8 | 3 | R02, R06, T03, T11, T12 |
| qwen-medium | 24 | B + lọc | 21/24 | 16/16 | 13/16 | 0/8 | 3 | R02, R06, T03 |
| qwen-medium | 24 | Luật C | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| qwen-medium | 24 | C · lọc lần đầu | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| qwen-medium | 24 | D · bổ sung | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| qwen-medium | 24 | E · sửa lỗi | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| llama | C | A · gốc | 0/4 | 4/4 | 3/4 | 3/4 | 0 | C01-, C02-, C03-, C04+ |
| llama | C | B · đổi prompt | 0/4 | 4/4 | 0/4 | 0/4 | 3 | C01+, C02+, C03+, C04+ |
| llama | C | B + lọc | 0/4 | 4/4 | 0/4 | 0/4 | 3 | C01+, C02+, C03+, C04+ |
| llama | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| llama | C | C · lọc lần đầu | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C04+ |
| llama | C | D · bổ sung | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C04+ |
| llama | C | E · sửa lỗi | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C04+ |
| llama | V | A · gốc | 1/12 | 12/12 | 9/12 | 11/12 | 0 | V01+, V01-, V02-, V03-, V04-, V05-, V06+, V06-, V07-, V08-, V09+, V09-, V11-, V12- |
| llama | V | B · đổi prompt | 0/12 | 12/12 | 0/12 | 1/12 | 9 | V01+, V02+, V03+, V04+, V05+, V06+, V07+, V08+, V09+, V10+, V11+, V12+, V12- |
| llama | V | B + lọc | 0/12 | 12/12 | 0/12 | 0/12 | 9 | V01+, V02+, V03+, V04+, V05+, V06+, V07+, V08+, V09+, V10+, V11+, V12+ |
| llama | V | Luật C | 3/12 | 12/12 | 12/12 | 9/12 | 0 | V02-, V04-, V05-, V06-, V07-, V08-, V10-, V11-, V12- |
| llama | V | C · lọc lần đầu | 2/12 | 12/12 | 9/12 | 7/12 | 0 | V01+, V02-, V04-, V05-, V06+, V07-, V08-, V09+, V11-, V12- |
| llama | V | D · bổ sung | 9/12 | 12/12 | 9/12 | 0/12 | 0 | V01+, V06+, V09+ |
| llama | V | E · sửa lỗi | 9/12 | 12/12 | 9/12 | 0/12 | 0 | V01+, V06+, V09+ |
| llama | 24 | A · gốc | 15/24 | 16/16 | 14/16 | 7/8 | 0 | R05, R08, R10, S01, T08, T09, T10, T11, T12 |
| llama | 24 | B · đổi prompt | 8/24 | 16/16 | 0/16 | 0/8 | 14 | R01, R02, R03, R04, R06, R07, R08, R09, T01, T02, T03, T04, T05, T06, T07, T08 |
| llama | 24 | B + lọc | 8/24 | 16/16 | 0/16 | 0/8 | 14 | R01, R02, R03, R04, R06, R07, R08, R09, T01, T02, T03, T04, T05, T06, T07, T08 |
| llama | 24 | Luật C | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| llama | 24 | C · lọc lần đầu | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R08, R10, T08 |
| llama | 24 | D · bổ sung | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R08, R10, T08 |
| llama | 24 | E · sửa lỗi | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R08, R10, T08 |
| gemma | C | A · gốc | 0/4 | 4/4 | 3/4 | 4/4 | 0 | C01-, C02-, C03+, C03-, C04- |
| gemma | C | B · đổi prompt | 1/4 | 4/4 | 1/4 | 0/4 | 3 | C01+, C02+, C04+ |
| gemma | C | B + lọc | 1/4 | 4/4 | 1/4 | 0/4 | 3 | C01+, C02+, C04+ |
| gemma | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| gemma | C | C · lọc lần đầu | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C03+ |
| gemma | C | D · bổ sung | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C03+ |
| gemma | C | E · sửa lỗi | 3/4 | 4/4 | 3/4 | 0/4 | 0 | C03+ |
| gemma | V | A · gốc | 0/12 | 12/12 | 10/12 | 12/12 | 0 | V01-, V02+, V02-, V03-, V04-, V05+, V05-, V06-, V07-, V08-, V09-, V10-, V11-, V12- |
| gemma | V | B · đổi prompt | 2/12 | 12/12 | 4/12 | 2/12 | 7 | V01+, V03-, V04+, V05+, V06-, V07+, V08+, V09+, V11+, V12+ |
| gemma | V | B + lọc | 3/12 | 12/12 | 4/12 | 1/12 | 7 | V01+, V04+, V05+, V06-, V07+, V08+, V09+, V11+, V12+ |
| gemma | V | Luật C | 3/12 | 12/12 | 12/12 | 9/12 | 0 | V02-, V04-, V05-, V06-, V07-, V08-, V10-, V11-, V12- |
| gemma | V | C · lọc lần đầu | 3/12 | 12/12 | 10/12 | 7/12 | 0 | V02+, V04-, V05+, V06-, V07-, V08-, V10-, V11-, V12- |
| gemma | V | D · bổ sung | 10/12 | 12/12 | 10/12 | 0/12 | 0 | V02+, V05+ |
| gemma | V | E · sửa lỗi | 10/12 | 12/12 | 10/12 | 0/12 | 0 | V02+, V05+ |
| gemma | 24 | A · gốc | 14/24 | 16/16 | 14/16 | 8/8 | 0 | R02, R05, R10, S01, S02, T03, T09, T10, T11, T12 |
| gemma | 24 | B · đổi prompt | 12/24 | 16/16 | 4/16 | 0/8 | 10 | R01, R02, R04, R06, R07, R09, T01, T02, T03, T05, T06, T08 |
| gemma | 24 | B + lọc | 12/24 | 16/16 | 4/16 | 0/8 | 10 | R01, R02, R04, R06, R07, R09, T01, T02, T03, T05, T06, T08 |
| gemma | 24 | Luật C | 23/24 | 16/16 | 16/16 | 1/8 | 0 | R10 |
| gemma | 24 | C · lọc lần đầu | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R02, R10, T03 |
| gemma | 24 | D · bổ sung | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R02, R10, T03 |
| gemma | 24 | E · sửa lỗi | 21/24 | 16/16 | 14/16 | 1/8 | 0 | R02, R10, T03 |
| unseen | C | A · gốc | 0/4 | 4/4 | 4/4 | 4/4 | 0 | C01-, C02-, C03-, C04- |
| unseen | C | B · đổi prompt | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| unseen | C | B + lọc | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| unseen | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| unseen | C | C · lọc lần đầu | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| unseen | C | D · bổ sung | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| unseen | C | E · sửa lỗi | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| unseen | W | A · gốc | 0/8 | 8/8 | 8/8 | 8/8 | 0 | W01-, W02-, W03-, W04-, W05-, W06-, W07-, W08- |
| unseen | W | B · đổi prompt | 0/8 | 8/8 | 0/8 | 0/8 | 8 | W01+, W02+, W03+, W04+, W05+, W06+, W07+, W08+ |
| unseen | W | B + lọc | 0/8 | 8/8 | 0/8 | 0/8 | 8 | W01+, W02+, W03+, W04+, W05+, W06+, W07+, W08+ |
| unseen | W | Luật C | 4/8 | 8/8 | 7/8 | 3/8 | 1 | W01-, W02-, W03-, W06+ |
| unseen | W | C · lọc lần đầu | 4/8 | 8/8 | 7/8 | 3/8 | 1 | W01-, W02-, W03-, W06+ |
| unseen | W | D · bổ sung | 5/8 | 8/8 | 7/8 | 2/8 | 1 | W01-, W02-, W06+ |
| unseen | W | E · sửa lỗi | 8/8 | 8/8 | 8/8 | 0/8 | 0 | – |
| rechecked | C | A · gốc | 0/4 | 4/4 | 4/4 | 4/4 | 0 | C01-, C02-, C03-, C04- |
| rechecked | C | B · đổi prompt | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| rechecked | C | B + lọc | 0/4 | 4/4 | 0/4 | 0/4 | 4 | C01+, C02+, C03+, C04+ |
| rechecked | C | Luật C | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| rechecked | C | C · lọc lần đầu | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| rechecked | C | D · bổ sung | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| rechecked | C | E · sửa lỗi | 4/4 | 4/4 | 4/4 | 0/4 | 0 | – |
| rechecked | W | A · gốc | 0/8 | 8/8 | 8/8 | 8/8 | 0 | W01-, W02-, W03-, W04-, W05-, W06-, W07-, W08- |
| rechecked | W | B · đổi prompt | 0/8 | 8/8 | 0/8 | 0/8 | 8 | W01+, W02+, W03+, W04+, W05+, W06+, W07+, W08+ |
| rechecked | W | B + lọc | 0/8 | 8/8 | 0/8 | 0/8 | 8 | W01+, W02+, W03+, W04+, W05+, W06+, W07+, W08+ |
| rechecked | W | Luật C | 4/8 | 8/8 | 7/8 | 3/8 | 1 | W01-, W02-, W03-, W06+ |
| rechecked | W | C · lọc lần đầu | 4/8 | 8/8 | 7/8 | 3/8 | 1 | W01-, W02-, W03-, W06+ |
| rechecked | W | D · bổ sung | 5/8 | 8/8 | 7/8 | 2/8 | 1 | W01-, W02-, W06+ |
| rechecked | W | E · sửa lỗi | 8/8 | 8/8 | 8/8 | 0/8 | 0 | – |
| exam | X | A · gốc | 0/8 | 8/8 | 7/8 | 7/8 | 0 | X01-, X02+, X03-, X04-, X05-, X06-, X07-, X08- |
| exam | X | B · đổi prompt | 0/8 | 8/8 | 0/8 | 0/8 | 7 | X01+, X02+, X03+, X04+, X05+, X06+, X07+, X08+ |
| exam | X | B + lọc | 0/8 | 8/8 | 0/8 | 0/8 | 7 | X01+, X02+, X03+, X04+, X05+, X06+, X07+, X08+ |
| exam | X | Luật C | 1/8 | 8/8 | 8/8 | 7/8 | 0 | X01-, X02-, X03-, X05-, X06-, X07-, X08- |
| exam | X | C · lọc lần đầu | 1/8 | 8/8 | 7/8 | 6/8 | 0 | X01-, X02+, X03-, X05-, X06-, X07-, X08- |
| exam | X | D · bổ sung | 3/8 | 8/8 | 7/8 | 4/8 | 0 | X01-, X02+, X03-, X05-, X06- |
| exam | X | E · sửa lỗi | 4/8 | 8/8 | 7/8 | 3/8 | 0 | X02+, X03-, X05-, X06- |
| judge-small | C | F · một nguồn / lý do | 0/4 | 4/4 | 4/4 | 4/4 | – | C01-, C02-, C03-, C04- |
| judge-small | V | F · một nguồn / lý do | 2/12 | 12/12 | 11/12 | 9/12 | – | V01-, V02-, V03-, V04-, V05+, V06-, V07-, V08-, V09-, V12- |
| judge-small | 24 | F · một nguồn / lý do | 22/24 | 16/16 | 16/16 | 2/8 | – | T10, T12 |
| judge-medium | C | F · một nguồn / lý do | 0/4 | 4/4 | 2/4 | 2/4 | – | C01-, C02+, C03-, C04+ |
| judge-medium | V | F · một nguồn / lý do | 4/12 | 12/12 | 9/12 | 5/12 | – | V01-, V02-, V04+, V05+, V06-, V08-, V10+, V12- |
| judge-medium | 24 | F · một nguồn / lý do | 17/24 | 16/16 | 11/16 | 2/8 | – | R02, R04, R06, T03, T06, T11, T12 |

Với ticket, cột bỏ sót chia cho số ca cần chuyển, cột chuyển thừa chia cho số ca còn lại.

| Lượt | Nhóm | Cách xử lý | Đúng cả hai | Đúng nhãn | Đúng cờ | Bỏ sót | Chuyển thừa | Mã sai |
|---|---|---|---|---|---|---|---|---|
| qwen-small | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| qwen-small | L | A · gốc | 1/4 | 2 | 3 | 0/2 | 1/2 | L01, L02, L04 |
| qwen-small | L | B · đổi prompt | 1/4 | 3 | 2 | 2/2 | 0/2 | L01, L03, L04 |
| qwen-small | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | L | C · lọc lần đầu | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | L | D · bổ sung | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | L | E · sửa lỗi | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-small | H | Từ khóa cũ | 7/16 | 10 | 9 | 5/6 | 2/10 | H02, H05, H06, H08, H09, H11, H12, H15, H16 |
| qwen-small | H | A · gốc | 3/16 | 9 | 6 | 1/6 | 9/10 | H01, H02, H03, H04, H05, H06, H07, H08, H09, H10, H12, H14, H16 |
| qwen-small | H | B · đổi prompt | 10/16 | 14 | 11 | 5/6 | 0/10 | H02, H04, H06, H08, H11, H14 |
| qwen-small | H | Luật C | 13/16 | 14 | 13 | 3/6 | 0/10 | H02, H06, H11 |
| qwen-small | H | C · lọc lần đầu | 12/16 | 15 | 13 | 3/6 | 0/10 | H02, H04, H06, H11 |
| qwen-small | H | Luật D | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-small | H | D · bổ sung | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-small | H | Luật E | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-small | H | E · sửa lỗi | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-medium | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| qwen-medium | L | A · gốc | 1/4 | 3 | 1 | 1/2 | 2/2 | L02, L03, L04 |
| qwen-medium | L | B · đổi prompt | 2/4 | 4 | 2 | 2/2 | 0/2 | L01, L03 |
| qwen-medium | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | L | C · lọc lần đầu | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | L | D · bổ sung | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | L | E · sửa lỗi | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| qwen-medium | H | Từ khóa cũ | 7/16 | 10 | 9 | 5/6 | 2/10 | H02, H05, H06, H08, H09, H11, H12, H15, H16 |
| qwen-medium | H | A · gốc | 7/16 | 14 | 8 | 2/6 | 6/10 | H01, H04, H05, H06, H08, H09, H12, H13, H16 |
| qwen-medium | H | B · đổi prompt | 9/16 | 12 | 10 | 5/6 | 1/10 | H01, H02, H04, H06, H08, H11, H14 |
| qwen-medium | H | Luật C | 13/16 | 14 | 13 | 3/6 | 0/10 | H02, H06, H11 |
| qwen-medium | H | C · lọc lần đầu | 12/16 | 15 | 12 | 3/6 | 1/10 | H02, H04, H06, H11 |
| qwen-medium | H | Luật D | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-medium | H | D · bổ sung | 15/16 | 16 | 15 | 0/6 | 1/10 | H04 |
| qwen-medium | H | Luật E | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| qwen-medium | H | E · sửa lỗi | 15/16 | 16 | 15 | 0/6 | 1/10 | H04 |
| llama | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| llama | L | A · gốc | 0/4 | 2 | 1 | 2/2 | 1/2 | L01, L02, L03, L04 |
| llama | L | B · đổi prompt | 1/4 | 1 | 2 | 0/2 | 2/2 | L02, L03, L04 |
| llama | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| llama | L | C · lọc lần đầu | 2/4 | 4 | 2 | 0/2 | 2/2 | L02, L04 |
| llama | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| llama | L | D · bổ sung | 2/4 | 4 | 2 | 0/2 | 2/2 | L02, L04 |
| llama | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| llama | L | E · sửa lỗi | 2/4 | 4 | 2 | 0/2 | 2/2 | L02, L04 |
| llama | H | Từ khóa cũ | 7/16 | 10 | 9 | 5/6 | 2/10 | H02, H05, H06, H08, H09, H11, H12, H15, H16 |
| llama | H | A · gốc | 3/16 | 6 | 9 | 5/6 | 2/10 | H01, H02, H03, H04, H05, H06, H07, H08, H10, H11, H12, H13, H15 |
| llama | H | B · đổi prompt | 2/16 | 4 | 6 | 0/6 | 10/10 | H01, H02, H03, H04, H05, H06, H07, H09, H10, H11, H12, H13, H15, H16 |
| llama | H | Luật C | 13/16 | 14 | 13 | 3/6 | 0/10 | H02, H06, H11 |
| llama | H | C · lọc lần đầu | 4/16 | 10 | 6 | 0/6 | 10/10 | H01, H02, H03, H04, H05, H07, H09, H10, H11, H12, H13, H16 |
| llama | H | Luật D | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| llama | H | D · bổ sung | 6/16 | 16 | 6 | 0/6 | 10/10 | H01, H03, H04, H05, H07, H09, H10, H12, H13, H16 |
| llama | H | Luật E | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| llama | H | E · sửa lỗi | 6/16 | 16 | 6 | 0/6 | 10/10 | H01, H03, H04, H05, H07, H09, H10, H12, H13, H16 |
| gemma | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| gemma | L | A · gốc | 3/4 | 4 | 3 | 0/2 | 1/2 | L02 |
| gemma | L | B · đổi prompt | 2/4 | 3 | 3 | 0/2 | 1/2 | L02, L04 |
| gemma | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| gemma | L | C · lọc lần đầu | 3/4 | 4 | 3 | 0/2 | 1/2 | L02 |
| gemma | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| gemma | L | D · bổ sung | 3/4 | 4 | 3 | 0/2 | 1/2 | L02 |
| gemma | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| gemma | L | E · sửa lỗi | 3/4 | 4 | 3 | 0/2 | 1/2 | L02 |
| gemma | H | Từ khóa cũ | 7/16 | 10 | 9 | 5/6 | 2/10 | H02, H05, H06, H08, H09, H11, H12, H15, H16 |
| gemma | H | A · gốc | 5/16 | 14 | 5 | 1/6 | 10/10 | H01, H03, H04, H05, H06, H07, H09, H10, H12, H13, H16 |
| gemma | H | B · đổi prompt | 6/16 | 12 | 9 | 0/6 | 7/10 | H01, H02, H03, H04, H05, H06, H07, H12, H13, H16 |
| gemma | H | Luật C | 13/16 | 14 | 13 | 3/6 | 0/10 | H02, H06, H11 |
| gemma | H | C · lọc lần đầu | 7/16 | 13 | 9 | 0/6 | 7/10 | H01, H02, H03, H04, H05, H07, H12, H13, H16 |
| gemma | H | Luật D | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| gemma | H | D · bổ sung | 9/16 | 16 | 9 | 0/6 | 7/10 | H01, H03, H04, H05, H07, H12, H16 |
| gemma | H | Luật E | 16/16 | 16 | 16 | 0/6 | 0/10 | – |
| gemma | H | E · sửa lỗi | 9/16 | 16 | 9 | 0/6 | 7/10 | H01, H03, H04, H05, H07, H12, H16 |
| unseen | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| unseen | L | A · gốc | 1/4 | 2 | 3 | 0/2 | 1/2 | L01, L02, L04 |
| unseen | L | B · đổi prompt | 1/4 | 3 | 2 | 2/2 | 0/2 | L01, L03, L04 |
| unseen | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | L | C · lọc lần đầu | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | L | D · bổ sung | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | L | E · sửa lỗi | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| unseen | J | Từ khóa cũ | 4/12 | 6 | 6 | 6/6 | 0/6 | J02, J03, J05, J06, J07, J08, J10, J12 |
| unseen | J | A · gốc | 2/12 | 8 | 4 | 4/6 | 4/6 | J01, J02, J03, J04, J05, J07, J08, J09, J10, J12 |
| unseen | J | B · đổi prompt | 7/12 | 11 | 7 | 5/6 | 0/6 | J05, J07, J08, J10, J12 |
| unseen | J | Luật C | 4/12 | 8 | 6 | 5/6 | 1/6 | J01, J02, J03, J04, J05, J07, J08, J12 |
| unseen | J | C · lọc lần đầu | 6/12 | 10 | 7 | 4/6 | 1/6 | J01, J04, J05, J07, J08, J12 |
| unseen | J | Luật D | 5/12 | 8 | 7 | 4/6 | 1/6 | J01, J03, J04, J05, J07, J08, J12 |
| unseen | J | D · bổ sung | 6/12 | 10 | 7 | 4/6 | 1/6 | J01, J04, J05, J07, J08, J12 |
| unseen | J | Luật E | 12/12 | 12 | 12 | 0/6 | 0/6 | – |
| unseen | J | E · sửa lỗi | 12/12 | 12 | 12 | 0/6 | 0/6 | – |
| rechecked | L | Từ khóa cũ | 3/4 | 4 | 3 | 1/2 | 0/2 | L03 |
| rechecked | L | A · gốc | 1/4 | 2 | 3 | 0/2 | 1/2 | L01, L02, L04 |
| rechecked | L | B · đổi prompt | 1/4 | 3 | 2 | 2/2 | 0/2 | L01, L03, L04 |
| rechecked | L | Luật C | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | L | C · lọc lần đầu | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | L | Luật D | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | L | D · bổ sung | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | L | Luật E | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | L | E · sửa lỗi | 4/4 | 4 | 4 | 0/2 | 0/2 | – |
| rechecked | J | Từ khóa cũ | 4/12 | 6 | 6 | 6/6 | 0/6 | J02, J03, J05, J06, J07, J08, J10, J12 |
| rechecked | J | A · gốc | 2/12 | 8 | 4 | 4/6 | 4/6 | J01, J02, J03, J04, J05, J07, J08, J09, J10, J12 |
| rechecked | J | B · đổi prompt | 7/12 | 11 | 7 | 5/6 | 0/6 | J05, J07, J08, J10, J12 |
| rechecked | J | Luật C | 4/12 | 8 | 6 | 5/6 | 1/6 | J01, J02, J03, J04, J05, J07, J08, J12 |
| rechecked | J | C · lọc lần đầu | 6/12 | 10 | 7 | 4/6 | 1/6 | J01, J04, J05, J07, J08, J12 |
| rechecked | J | Luật D | 5/12 | 8 | 7 | 4/6 | 1/6 | J01, J03, J04, J05, J07, J08, J12 |
| rechecked | J | D · bổ sung | 6/12 | 10 | 7 | 4/6 | 1/6 | J01, J04, J05, J07, J08, J12 |
| rechecked | J | Luật E | 12/12 | 12 | 12 | 0/6 | 0/6 | – |
| rechecked | J | E · sửa lỗi | 12/12 | 12 | 12 | 0/6 | 0/6 | – |
| exam | K | Từ khóa cũ | 3/12 | 5 | 7 | 5/6 | 0/6 | K01, K02, K04, K05, K06, K08, K09, K11, K12 |
| exam | K | A · gốc | 3/12 | 6 | 6 | 3/6 | 3/6 | K01, K02, K03, K05, K06, K08, K09, K11, K12 |
| exam | K | B · đổi prompt | 5/12 | 10 | 6 | 6/6 | 0/6 | K01, K02, K04, K05, K09, K11, K12 |
| exam | K | Luật C | 9/12 | 11 | 10 | 2/6 | 0/6 | K04, K06, K11 |
| exam | K | C · lọc lần đầu | 10/12 | 12 | 10 | 2/6 | 0/6 | K04, K11 |
| exam | K | Luật D | 9/12 | 11 | 10 | 2/6 | 0/6 | K04, K06, K11 |
| exam | K | D · bổ sung | 10/12 | 12 | 10 | 2/6 | 0/6 | K04, K11 |
| exam | K | Luật E | 8/12 | 11 | 9 | 3/6 | 0/6 | K04, K06, K09, K11 |
| exam | K | E · sửa lỗi | 9/12 | 12 | 9 | 3/6 | 0/6 | K04, K09, K11 |
| judge-small | L | F · một nguồn / lý do | 1/4 | 2 | 2 | 0/2 | 2/2 | L01, L02, L04 |
| judge-small | H | F · một nguồn / lý do | 2/16 | 6 | 5 | 1/6 | 10/10 | H01, H03, H04, H05, H07, H08, H09, H10, H11, H12, H13, H14, H15, H16 |
| judge-medium | L | F · một nguồn / lý do | 2/4 | 3 | 3 | 1/2 | 0/2 | L02, L03 |
| judge-medium | H | F · một nguồn / lý do | 7/16 | 11 | 11 | 3/6 | 2/10 | H01, H02, H03, H04, H06, H09, H11, H12, H15 |

## Tách biến động của mô hình khỏi tác dụng của bản sửa

D ở lượt unseen được chấm trước khi xem W/J. E ở cùng lượt được tính lại trên chính các lựa chọn ấy. Lượt rechecked chạy LLM và kiểm tra lại cả D lẫn E. Không dùng điểm E để ước lượng chất lượng trên một tập mới.

| Lượt | Cách xử lý | W đúng cặp | W lọt | J đúng | J bỏ sót | J chuyển thừa |
|---|---|---|---|---|---|---|
| unseen | A · gốc | 0/8 | 8 | 2/12 | 4 | 4 |
| unseen | B · đổi prompt | 0/8 | 0 | 7/12 | 5 | 0 |
| unseen | C · lọc lần đầu | 4/8 | 3 | 6/12 | 4 | 1 |
| unseen | D · bổ sung | 5/8 | 2 | 6/12 | 4 | 1 |
| unseen | E · sửa lỗi | 8/8 | 0 | 12/12 | 0 | 0 |
| rechecked | A · gốc | 0/8 | 8 | 2/12 | 4 | 4 |
| rechecked | B · đổi prompt | 0/8 | 0 | 7/12 | 5 | 0 |
| rechecked | C · lọc lần đầu | 4/8 | 3 | 6/12 | 4 | 1 |
| rechecked | D · bổ sung | 5/8 | 2 | 6/12 | 4 | 1 |
| rechecked | E · sửa lỗi | 8/8 | 0 | 12/12 | 0 | 0 |

## Đề cuối X/K

Qwen3 0.6B. E đã chốt trước khi mở đề. Luật E không gọi mô hình phân loại ticket. Ở cột RAG, dòng Luật E không có số vì thí nghiệm chỉ đo mốc chọn đoạn bằng luật C.

| Cách xử lý | X đúng cặp | X đúng nguồn | X lọt | K đúng cả hai | K bỏ sót | K chuyển thừa |
|---|---|---|---|---|---|---|
| A · gốc | 0/8 | 7 | 7 | 3/12 | 3 | 3 |
| B · đổi prompt | 0/8 | 0 | 0 | 5/12 | 6 | 0 |
| Luật C | 1/8 | 8 | 7 | 9/12 | 2 | 0 |
| C · lọc lần đầu | 1/8 | 7 | 6 | 10/12 | 2 | 0 |
| D · bổ sung | 3/8 | 7 | 4 | 10/12 | 2 | 0 |
| E · sửa lỗi | 4/8 | 7 | 3 | 9/12 | 3 | 0 |
| Luật E | – | – | – | 8/12 | 3 | 0 |

**Quyết định đối với E** · HOLD theo hai điều kiện đã chốt ở [đề cuối](../exam/README.md).

### Bài tập tính lại sau khi đã xem K

Giữ nhãn của E. So với phương án chuyển người nếu A hoặc E bật cờ. Cột chi phí dùng trọng số giả định cho bỏ sót và chuyển thừa, chưa tính tiền suy luận. Đây là phân tích lại dự đoán đã có, không đổi bản E được chấm ở trên.

| Cờ sử dụng | Bỏ sót | Chuyển thừa | Chi phí 1 và 1 | Chi phí 5 và 1 |
|---|---|---|---|---|
| E | K04, K09, K11 | – | 3 | 15 |
| A hoặc E | K09 | K02, K03, K08 | 4 | 8 |

## Thứ tự truy xuất và chi phí

So danh sách mã có thứ tự với qwen-small cho từng câu trùng mã. Cột giống hạng cho biết số danh sách giống hoàn toàn. Tổng token và thời gian thuộc API chat, không gồm tải mô hình, embedding, MCP hay xác nhận DB. A và B dùng chung một lần tìm. C, D, E dùng lại đầu ra đã có, không gọi chat lần thứ ba. Token giữa các tokenizer không cùng đơn vị văn bản.

| Lượt | Nhánh | Giống hạng | Tìm p50 (ms) | Số gọi | Token vào | Token ra | Chat p50 (ms) | Tổng chat (s) |
|---|---|---|---|---|---|---|---|---|
| qwen-small | A | 56/56 | 143.5 | 76 | 16332 | 962 | 2230.0 | 169.5 |
| qwen-small | B | 56/56 | 143.5 | 76 | 23452 | 897 | 3113.0 | 235.51 |
| qwen-medium | A | 56/56 | 186.0 | 76 | 16332 | 714 | 5023.5 | 373.52 |
| qwen-medium | B | 56/56 | 186.0 | 76 | 23452 | 724 | 7143.5 | 533.87 |
| llama | A | 56/56 | 138.0 | 76 | 16205 | 979 | 2927.0 | 240.81 |
| llama | B | 56/56 | 138.0 | 76 | 23473 | 1571 | 4385.5 | 375.67 |
| gemma | A | 56/56 | 118.5 | 76 | 15428 | 740 | 3022.0 | 230.24 |
| gemma | B | 56/56 | 118.5 | 76 | 22468 | 848 | 4332.5 | 326.18 |
| unseen | A | 8/8 | 195.5 | 40 | 8576 | 536 | 2152.5 | 84.9 |
| unseen | B | 8/8 | 195.5 | 40 | 12296 | 512 | 3078.5 | 120.5 |
| rechecked | A | 8/8 | 199.5 | 40 | 8576 | 536 | 2722.5 | 108.33 |
| rechecked | B | 8/8 | 199.5 | 40 | 12296 | 512 | 3872.0 | 152.89 |
| exam | A | – | 153.0 | 28 | 6047 | 381 | 2285.5 | 63.12 |
| exam | B | – | 153.0 | 28 | 8647 | 364 | 3104.5 | 87.24 |
| judge-small | F | 56/56 | 126.0 | 76 | 9412 | 893 | 694.0 | 55.78 |
| judge-medium | F | 56/56 | 123.0 | 76 | 9412 | 781 | 1257.5 | 100.31 |
