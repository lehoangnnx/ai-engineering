# Tự học AI Engineering qua bài làm

**[Bắt đầu khóa học · 01 · Python và kiểm thử →](../lessons/01-python.md)** · [Mục lục 40 bài](map.md)

Sau khi tự giải các bài bằng thư viện chuẩn, chuyển sang [phòng thực hành có LLM thật](../live/README.md). Dùng [kết quả đã lưu](../live/results.md) nếu chưa có Docker.

[Trang chủ](../README.md) · [8 tuần Agent & Harness](../agents/README.md) · [24 tuần từ cơ bản](../paths/README.md#full) · [Tra thuật ngữ](../reference/glossary.md)

**Mục tiêu của buổi thực hành về agent** là tự tái hiện một lần agent báo thành công nhưng ghi sai, giải thích nguyên nhân bằng dữ liệu, rồi viết một test có thể phát hiện lỗi. Đây là buổi tự chọn nếu bạn đã làm backend. Nếu chưa từng viết hàm hay chạy test, mở [bài 01](../lessons/01-python.md) và dùng `--track core` khi ôn.

## Tự kiểm tra ở ba mức

1. **Nhớ lại.** Chọn một bài trong [bản đồ](map.md) rồi tự trả lời câu ngắn. Chưa mở lời giải.
2. **Làm lại.** Đóng bài, viết chương trình hoặc lập bảng quyết định từ đầu. Dùng [bài giải tương ứng](solutions/README.md) để so kết quả và giải thích mọi khác biệt.
3. **Tìm lỗi trên bài mới.** Đổi một giả định. Sau A4 và R2, thử [bài cache](detect/README.md). Bộ chấm cho biết những phiên bản sai nào vẫn lọt qua dữ liệu kiểm thử của bạn.

## Buổi đầu cho software engineer · 90 phút

Có thể dùng Git hoặc tải ZIP của repo. Chạy từ thư mục gốc với Python 3.9 trở lên, ưu tiên 3.12 hoặc 3.13. Không cần API key. Trên Windows thay `python3` bằng `py -3` nếu cần. Nếu đã có repo, bỏ qua hai dòng đầu.

```sh
git clone https://github.com/lehoangnnx/ai-engineering.git
cd ai-engineering
python3 practice/study.py --track agents --quiz
```

| Thời gian | Bạn làm gì? | Ghi lại gì? |
|---|---|---|
| 0–10 phút | Trả lời 3 câu đầu trên máy. Tự giải thích trước khi nhấn Enter | Một giả định bạn không chắc. Nếu sai, mở bài được gợi ý, thử lại bằng số liệu khác |
| 10–20 phút | Khách có 10 chỗ, mua thêm 3. Dịch vụ nhận lệnh rồi tiến trình dừng khi chưa lưu kết quả. Viết hai kết quả có thể có nếu gửi lại | Ai giữ bằng chứng đáng tin? Đổi khóa mỗi lần thử sẽ gây hậu quả gì? |
| 20–40 phút | Chạy hai lệnh bên dưới. Đối chiếu lời báo, số biên nhận và số chỗ | Dòng đầu tiên mà cách gửi mù và cách đối soát khác nhau |
| 40–65 phút | Đóng ví dụ. Viết test trên bản sao cho tình huống dùng lại khóa nhưng đổi số chỗ | Trạng thái trước và sau. Làm test thất bại bằng cách bỏ điều kiện kiểm tra trên bản thử |
| 65–80 phút | Đọc [A5](../agents/05-durability.md) rồi so cách làm. Nếu vướng deadline hoặc quyền, quay lại [12](../lessons/12-services.md) và [15](../lessons/15-safety.md) | Một điều kiện mà thiết kế của bạn phải dừng để đối soát |
| 80–90 phút | Chọn tuần bắt đầu ở [phiếu tự xếp điểm](../agents/workbook.md) | Link tới test, một lỗi còn bỏ ngỏ và ngày thử lại |

```sh
python3 labs/durable-agent/demo.py
python3 labs/durable-agent/export_trace.py
```

<details>
<summary>Kiểm tra dự đoán sau khi chạy</summary>

Với ca dịch vụ đã ghi, hai lệnh cùng cộng 3 nhưng dùng hai khóa khác nhau có thể đưa tổng lên 16. Lần chạy có đối soát cho 13. Trường hợp mất phản hồi cũng có thể do lệnh chưa tới nơi. Nhìn mỗi timeout không thể phân biệt hai trường hợp đó. Dùng [bộ kiểm thử dịch vụ](../labs/durable-agent/test_durable.py) để so cách xử lý khi khóa cũ được gửi kèm nội dung mới. Nếu không xác nhận được hiệu lực của khóa, tránh tự tạo khóa mới để thử tiếp.

</details>

**Đã giải được ngay?** Làm [thử thách máy chiếu](workflow/README.md) mà chưa xem lời giải. Nếu bị vướng, đọc bài của nhóm lỗi trước. Đây là bài xếp điểm nhanh cho người đã làm phần mềm. Khi học theo tuần, có thể giữ nó đến sau A5.

## Học theo bằng chứng thay vì số trang đã đọc

Mỗi hàng trong [bản đồ](map.md) ghi kiến thức đầu vào và một bài tự làm. Chọn lịch ở [đây](../paths/README.md). Nhánh agent có 8 tuần, dự kiến 6–8 giờ/tuần, cộng thời gian đồ án. Tất cả thời lượng đều là gợi ý.

```mermaid
flowchart TD
    A["Tự dự đoán và làm thử"] --> B{"Giải thích được kết quả?"}
    B -->|Chưa| C["Ôn đúng bài còn thiếu"]
    C --> D["Đổi một dữ kiện rồi làm lại"]
    D --> B
    B -->|Có| E["Viết test bắt được lỗi"]
    E --> F{"Đổi tình huống sau 7 ngày"}
    F -->|Vẫn sai| C
    F -->|Tự giải được| G["Đưa bằng chứng vào dự án"]
```

- **Khi học kỹ thuật mới** · Đọc một ví dụ đã giải. Đóng ví dụ, tự làm lại trên dữ kiện khác. Sau đó nhờ AI chỉ ra một giả định ẩn hoặc đề nghị phản ví dụ. Dành lần viết đầu tiên và phần giải thích cho chính bạn.
- **Khi học harness** · Làm ngược lại ở vòng sau. Cố định tiêu chí nghiệm thu, cho agent tự sửa trong phạm vi cho phép, giữ bộ chấm độc lập và xem nó bỏ sót gì. [Lab coding agent](../labs/migration-gate/README.md) có cả chế độ tương tác và phát lại.
- **Khi đã làm đúng** · Thay một giả định về quyền, bằng chứng hoặc thời gian. Nếu test vẫn xanh khi cố tình làm hỏng logic, sửa phép đo trước. Viết kết luận có cả điều bạn chưa kiểm tra.

## Khi muốn học sâu một công nghệ

Đọc [sáu nhánh chuyên sâu](../deep/README.md). Chọn một hàng rồi tự dự đoán kết quả trước khi chạy. Ví dụ, sau bài về bộ nhớ, thử xóa một bản ghi rồi để sự kiện cũ đến trễ. Sau bài về hiệu năng, xem cùng một máy có thể sinh nhiều token mỗi giây hơn mà vẫn khiến nhiều khách phải chờ quá lâu như thế nào.

## Ôn 5 phút trên máy

```sh
python3 practice/study.py
python3 practice/study.py --track core --quiz --count 4
python3 practice/study.py --track deep --quiz --count 2
python3 practice/study.py --track all --quiz --count 5 --dry
python3 practice/study.py --topic A5 --quiz
```

| Tuỳ chọn | Cách dùng |
|---|---|
| Không có `--quiz` | Xem các bài và việc nên làm tiếp, mặc định 3 chủ đề |
| `--track agents` | Mặc định. Chọn 16 chủ đề từ 07–10, các bài nền cần đúng lúc và A1–A8 |
| `--track deep` | Ôn riêng [12 bài đào sâu](../deep/README.md) theo sáu nhánh. Dùng `--topic P2` nếu muốn chỉ ôn bài MCP qua stdio |
| `--track core` hoặc `--track all` | 20 bài chính hoặc cả 40 bài. Các lộ trình dùng chung tiến độ của từng bài |
| `--topic A5` | Chỉ định đúng một bài, kể cả khi chưa tới hạn. Dùng `01` đến `20`, `A1` đến `A8` hoặc mã của [bài chuyên sâu](map.md) |
| `--quiz` | Mỗi chủ đề hiện một câu. Gõ số hoặc mã được hỏi. `?` tính là chưa biết. `q` hoặc Enter trống để dừng |
| `--dry` | Đọc tiến độ đã có để chọn câu, không ghi thêm. Bạn có thể thử bao nhiêu lần tùy ý |

Mỗi chủ đề có hai câu ngắn, tổng cộng 80 câu. Trả lời sai thì gặp lại câu đó vào ngày hôm sau. Đúng khi tới hạn thì đổi câu cho lần kế, khoảng cách lần lượt là 1, 3, 7 rồi 21 ngày, sau đó giữ 21 ngày. Làm sớm và đúng không đẩy nhanh lịch. Làm sai khi ôn sớm vẫn đặt lại mốc. Hệ thống ưu tiên bài quá hạn rồi tới chủ đề mới. Lịch này chỉ là một lựa chọn dễ dùng. Có thể dừng khi gặp bài chưa học, hoặc dùng `--topic` để học riêng.

Khi làm quiz, máy chỉ ghi ngày, mã bài, phiên bản câu và đúng/sai vào `runs/study-v1.jsonl`. Thư mục nằm trong `.gitignore`. Dùng ngày của máy, không đồng bộ hoặc gửi câu trả lời ra ngoài. Để chuyển máy, sao lưu tệp này riêng. Để thử lại từ đầu, đổi tên tệp và giữ bản cũ. Xem [mã nguồn](study.py) nếu muốn thay lịch.

## Đo khả năng áp dụng vào việc khác

| Mốc | Đề bài | Điều phải tự chứng minh |
|---|---|---|
| Sau A4 | [Tìm tool, context và snapshot](frontier.md) · 2 buổi 90 phút | Khi nào tìm thấy một công cụ vẫn chưa đủ? Khi nào buộc đọc lại toàn bộ? |
| Sau A5 | [Đặt máy chiếu](workflow/README.md) · 20–30 phút | Quyền, đối soát và bằng chứng. Đạt đủ 18 ca và tự thêm 3 phản ví dụ |
| Sau A7 | [Shopify, Meta và các nghiên cứu cuối 2026](december.md) · 75–90 phút | Bản vá có giữ hành vi? Có dữ kiện nào cả hai hệ thống cùng hiểu sai? |
| Một tuần sau A8 | [Quyết định phát hành agent xuất báo cáo](release/README.md) · 30–45 phút | Tự chấm 23 ca, kiểm tra hồi quy từng tác vụ và ngân sách. Chỉ xem đề khi bắt đầu |
| Cuối nhánh | [Đồ án vận hành SaaS](../agents/capstone.md) · 12–18 giờ | Từ hợp đồng đến phục hồi và quyết định phát hành. Dùng thang 100 điểm của đồ án |

Để chấm hai bài lập trình, sửa `starter.py` trong từng thư mục. Mỗi lần chỉ chạy lệnh của bài đang làm.

```sh
python3 practice/workflow/grade.py --strict
python3 practice/release/grade.py --strict
```

Các bản khởi đầu **cố tình có lỗi**. Mã thoát 1 là còn ca chưa đạt. Bỏ `--strict` để nhận phản hồi mà không báo lỗi cho shell. Bộ chấm và lời giải đều công khai. Trước khi xem lời giải, giữ lại lần làm đầu, thời gian và số lần cần gợi ý. Khi gặp sai phạm về quyền, ghi trùng hay báo thành công thiếu bằng chứng, cần xử lý riêng dù tổng điểm cao.

### Tự đánh giá sau mỗi tuần

| Mức | Bằng chứng cần có | Nếu chưa đạt |
|---|---|---|
| 0 · Chưa hiểu | Chưa dự đoán được hoặc chỉ nhận ra lời giải khi nhìn | Xem lại ví dụ nhỏ nhất rồi giải bằng tay |
| 1 · Hiểu ví dụ | Giải thích được vì sao ca cũ sai | Đóng tài liệu, viết lại trên dữ liệu khác |
| 2 · Tự xây | Có code chạy được và test thất bại khi gỡ cơ chế quan trọng | Đưa người khác chạy từ môi trường sạch |
| 3 · Chuyển được sang việc mới | Sau một tuần tự giải tình huống khác, tìm ra giới hạn và bảo vệ được quyết định | Ghi lại trade-off và bằng chứng vào portfolio |

Có thể chuyển chủ đề khi đạt mức 2 và không còn lỗi nghiêm trọng đã biết. Trước khi coi một năng lực là điểm mạnh trong hồ sơ, thử mức 3. Đây là tiêu chí tự học. Hai bài khác nhau có độ khó khác nhau nên không lấy tỷ lệ đúng bài sau trừ bài trước để kết luận mức tiến bộ.

**Mẫu nhật ký** · Mỗi tuần thêm một dòng trong bản riêng. Chỉ công khai dữ liệu được phép chia sẻ.

| Chủ đề | Dự đoán đầu | Kết quả lần đầu, phút, trợ giúp | Lỗi gốc | Test bắt lỗi | Ca mới sau 7 ngày | Quyết định |
|---|---|---|---|---|---|---|
| Ví dụ A5 | Timeout nghĩa là chưa ghi | Sai, 12 phút, xem một gợi ý | Nhầm phản hồi với tác động | Dừng sau commit rồi chạy lại | Nguồn đọc bị trễ, chưa xác định được kết quả | Thêm trạng thái chờ đối soát |

Nếu nhớ đúng câu hỏi nhưng vẫn sai khi đổi bối cảnh, dành buổi sau cho một bài thực hành biến thể. Nếu cùng một nhóm lỗi lặp lại, quay về bài phụ thuộc ở [bản đồ](map.md). Khi cùng một test bắt được lỗi của bản cũ và bảo vệ bản mới, đưa test, trace đã lọc và lệnh chạy vào [mẫu báo cáo](../projects/experiment.md).

## Vì sao thiết kế như vậy?

- [Hướng dẫn của IES](https://ies.ed.gov/ncee/wwc/PracticeGuide/1) đề xuất xen kẽ ví dụ có lời giải với việc tự làm, ôn cách quãng và tự nhớ lại. [Tổng quan 222 nghiên cứu](https://pubmed.ncbi.nlm.nih.gov/33683913/) và [phân tích 22 báo cáo về học phân tán](https://pubmed.ncbi.nlm.nih.gov/40564553/) ủng hộ việc kiểm tra và phân bổ buổi học. Các kết quả này không xác định một lịch tối ưu cho kỹ sư Việt Nam.
- [Thử nghiệm của Anthropic](https://www.anthropic.com/research/AI-assistance-coding-skills) với 52 kỹ sư, đa số ở giai đoạn đầu sự nghiệp và chưa quen thư viện Trio, ghi nhận điểm kiểm tra ngay sau bài thấp hơn ở nhóm được dùng AI. Chênh lệch thời gian trung bình chưa có ý nghĩa thống kê. Đây là lý do để tách vòng tự giải khỏi vòng giao việc cho agent, chưa đủ để kết luận cho tất cả người học hay tác vụ.
- [Stanford CS329Z, kỳ Thu 2026](https://cs329z.stanford.edu/) và [yêu cầu đồ án](https://cs329z.stanford.edu/project.html) là nguồn tham khảo cho cách học từ cơ chế, định nghĩa dữ liệu và phép đánh giá sớm, có bài nộp người khác chạy được. Giáo trình này do repo tự biên soạn.

## Khóa học đã được thử đến đâu?

Quá trình rà bài đã phát hiện và sửa ví dụ lấy thêm đề nghị của model sau khi hết lượt, ví dụ đọc giá trước khi kiểm quyền và đường dẫn thực hành MCP trỏ vào hàm có tác dụng phụ. Đã bổ sung ví dụ tính p95 gộp và kiểm tra cấu trúc lộ trình.

Trong hai lượt thử riêng, trợ lý AI nhận đề và code khởi đầu, chạy bộ chấm như công cụ bên ngoài và tự viết lời giải, không đọc lời giải mẫu. Bài máy chiếu đi từ 5/18 ở bản khởi đầu lên 18/18. Bài phát hành đi từ 6/23 lên 23/23. Sau đó đề được chỉnh để làm rõ biên nhận trống và tách lỗi vượt ngân sách khỏi hồi quy sẵn có. Có thể kiểm chứng lời giải mẫu và bộ chấm bằng `python3 scripts/check.py`.

Hai lượt thử giúp phát hiện đề thiếu rõ ràng. **Chưa có khảo sát theo thời gian trên người học thật.** Kết quả kiểm thử chương trình và điểm ôn tập chỉ phản ánh một phần năng lực thực hành. Muốn cải thiện giáo trình, hãy [góp ý](../CONTRIBUTING.md) với bài đã thử, dự đoán, ví dụ tái hiện được và chỗ bạn phải tìm nguồn khác để hiểu.

## Bài thực hành sau 07, 08, 09 và A8

Làm [thí nghiệm với trợ lý hỗ trợ khách hàng](../live/improvement.md) sau khi tự giải bốn bài trên. Có thể [chấm lại bằng log hoặc chạy model thật](../live/workshop.md). Chọn một lỗi, gửi kèm mã thử, mẫu số và giới hạn nếu dùng cho portfolio.

### Bài tiếp theo · Đổi nghiệp vụ mà không viết thêm luật cho từng câu

Đọc [bảy lỗi còn lại](../live/generalization.md) rồi [tự chạy với dữ liệu mới](../live/study_lab.md). Trước khi xem bảng, chọn một đầu ra mà bạn dự đoán sẽ sai khi chuyển từ bán hàng sang đặt phòng. Ghi lại dự đoán, mã sai, tầng gây lỗi và một phép thử có thể bác bỏ cách giải thích của bạn. Với hai model, tính riêng lỗi sửa được, lỗi mới và khối lượng phải chuyển người.
