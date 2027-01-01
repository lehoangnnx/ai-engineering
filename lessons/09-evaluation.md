# 09 · Đánh giá AI và quyết định phát hành

**09/40** · [← 08](08-retrieval.md) · [Mục lục](../practice/map.md#chang-2) · [10 →](10-agents.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Có cho bật tính năng sau 11 lần đúng?](#bao-gia)

Nên học sau phân loại và retrieval.

**Mục tiêu.** Từ một lỗi của người dùng, tạo một ca kiểm tra có thể chạy lại. Đọc bảng kết quả mà không bị đánh lừa bởi một chỉ số tổng.

## 1. Đặt tiêu chí trước khi xem kết quả

Một nhóm muốn thay quy tắc phân loại theo từ khóa bằng mô hình phân loại yêu cầu hỗ trợ. Nếu bỏ sót một tranh chấp giao dịch, hậu quả có thể lớn hơn nhiều so với việc chuyển nhầm một câu hỏi thông thường cho nhân viên. Trước khi xem dữ liệu kiểm tra, hãy xác định lỗi nào buộc phải dừng phát hành và mỗi loại sai sót gây thiệt hại bao nhiêu.

1. Chọn đơn vị đánh giá. Bạn đang chấm từng tin nhắn hay cả cuộc hội thoại? Một tác vụ có thể đòi hỏi nhiều lần gọi công cụ.
2. Viết bộ tiêu chí chấm (rubric) đủ rõ để hai người có thể áp dụng độc lập. Thêm ví dụ cho những trường hợp khó phân định.
3. Dùng tập phát triển để điều chỉnh hệ thống. Giữ riêng tập kiểm tra cho đến khi đã chốt cấu hình. Nếu các mẫu có liên hệ với nhau, hãy chia theo cuộc hội thoại, khách hàng hoặc thời gian.
4. So sánh các phương án trên cùng dữ liệu đầu vào và ghi cả những lần chạy bị lỗi. Xem riêng từng nhóm câu hỏi theo độ khó, mức độ đầy đủ của thông tin, ngôn ngữ và mức độ nhạy cảm của thao tác.
5. Giữ lại các trường hợp từng gây lỗi để phát hiện lỗi tái diễn. Dành thêm một tập dữ liệu mới chưa dùng khi sửa lỗi để kiểm tra khả năng xử lý tình huống chưa gặp.

## 2. Ví dụ đọc số để chọn giải pháp

Trong bài toán nhị phân, false negative (FN) là ca cần người mà hệ thống bỏ sót. False positive (FP) là ca tự phục vụ nhưng bị chuyển người. Ví dụ sau dùng các số đếm của [lab A](../labs/ticket-triage-evals/README.md). Không suy rộng chúng thành hiệu quả trên khách hàng thật.

```python
def cost(missed, extra, weight):
    return missed * weight + extra

for weight in (0.25, 0.5, 3):
    rules = cost(11, 1, weight)
    classifier = cost(3, 5, weight)
    print(weight, rules, classifier)
assert cost(11, 1, 0.5) == cost(3, 5, 0.5)
```

Quy ước chi phí của một lần chuyển nhầm là một đơn vị. Nếu mỗi lần bỏ sót tốn 0,5 đơn vị, hai phương án có cùng tổng chi phí. Nếu chi phí bỏ sót cao hơn mức đó, mô hình phân loại gây ít thiệt hại hơn theo giả định của bài. Khi quyết định triển khai, hãy tính thêm chi phí vận hành, thời gian nhân viên xử lý và thời gian khách chờ. Với lỗi như thực hiện giao dịch khi chưa được cấp quyền, nhóm có thể quy định dừng phát hành dù tổng điểm cao.

## 3. Chấm đúng tầng

| Tầng | Chỉ số và mẫu số | Trường hợp dễ đánh giá sai |
|---|---|---|
| Phân loại | Macro-F1 là trung bình F1 của các lớp trong một tập nhãn cố định. Xem thêm recall từng lớp | Tỷ lệ dự đoán đúng có thể cao chỉ vì một lớp chiếm đa số |
| Tìm kiếm | Hit@k đo tỷ lệ câu có đáp án tìm được ít nhất một kết quả đúng trong k vị trí đầu. MRR là trung bình nghịch đảo thứ hạng của kết quả đúng đầu tiên | Đoạn đúng xếp quá thấp nên không được đưa vào ngữ cảnh |
| Trích dẫn | Số câu có đủ bằng chứng và đúng nguồn chia số câu thực sự trả lời | Dẫn đúng tên tài liệu nhưng sai con số |
| Từ chối | Precision trên số lần từ chối, recall trên số câu cần từ chối | Từ chối hết để tránh sai |
| Agent | Tỷ lệ tác vụ đạt đúng trạng thái cuối và số thay đổi ngoài dự kiến | API trả mã 200 nhưng ghi nhầm đối tượng |
| Sản phẩm | Thời gian hoàn tất, tỷ lệ phải xử lý lại, chi phí trên một tác vụ thành công | Số đo thời gian giảm vì công việc được chuyển cho người khác trước khi đo xong |

Xét ba câu hỏi đều có đáp án. Hai câu đầu tìm được tài liệu đúng ở hạng 1 và 2. Câu cuối không có tài liệu đúng trong ba kết quả đầu nên đóng góp 0 vào cả hai phép tính. Ta có Hit@3 = 2/3 và MRR@3 = (1 + 0,5 + 0)/3 = 0,5. Nếu một câu có nhiều tài liệu đúng, Recall@k của câu đó bằng số tài liệu đúng **khác nhau** trong k kết quả đầu chia cho tổng số tài liệu đúng của câu. Nếu mỗi câu chỉ có một tài liệu đúng, Recall@k trung bình bằng Hit@k. Hãy quy định trước cách xử lý câu không có đáp án để tránh chia cho 0.

**Thử một hệ thống thận trọng quá mức.** Trong 10 câu, có 2 câu thiếu nguồn. Hệ thống từ chối cả 2 câu này cùng 3 câu đủ nguồn. Xem “cần từ chối” là lớp dương. Precision từ chối là 2/5, recall từ chối là 2/2. Độ phủ trả lời (coverage) là 5/10 dù chưa biết 5 câu trả lời đúng được bao nhiêu. Nếu hệ thống trả lời hết, precision từ chối [không xác định](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html) vì chưa từng từ chối. Ghi rõ mẫu số và quy ước thay vì âm thầm gán 0 hoặc 1.

## 4. Nếu chạy lại, kết quả có thay đổi không?

Giữ nguyên input và lặp một số lần. Đo riêng tỷ lệ có ít nhất một lần thành công trong k lần và tỷ lệ cả k lần đều thành công. Nếu các lần độc lập, cùng xác suất thành công p = 0,8, ba lượt sẽ có ít nhất một thành công với xác suất 1 − 0,2³ = 0,992. Cả ba đều đúng chỉ đạt 0,8³ = 0,512. Lần chạy thực có thể tương quan. Ước lượng trực tiếp trên nhiều tác vụ thay vì mặc định độc lập.

**Bắt đầu bằng những điều có thể kiểm tra bằng mã.** Đối chiếu cấu trúc đầu ra, mã nguồn tài liệu, quyền thao tác, số lần ghi và trạng thái cuối. Với câu trả lời tự do, hãy để người đánh giá áp dụng bộ tiêu chí đã thống nhất. Nếu muốn dùng LLM làm giám khảo, hãy thử trên một tập đã được người chấm, ẩn tên mô hình, đổi thứ tự hai phương án A và B rồi so kết quả theo từng nhóm lỗi. Tách câu trả lời cần chấm khỏi chỉ dẫn dành cho giám khảo. Ghi lại căn cứ chấm điểm và nhờ người kiểm tra những trường hợp bất đồng nghiêm trọng.

## 5. Từ đánh giá ngoại tuyến đến thử nghiệm với người dùng

```mermaid
flowchart TD
  A["Giả thuyết và tiêu chí"] --> B["Dev và phân tích lỗi"]
  B --> C["Khóa cấu hình và chạy test"]
  C --> D{"Đạt ngưỡng?"}
  D -->|Chưa| E["Lưu ca hồi quy"]
  E --> B
  D -->|Đạt| F["Chạy quan sát hoặc thử hạn chế"]
  F --> G{"Rủi ro trong giới hạn?"}
  G -->|Có| H["Mở rộng có giám sát"]
  G -->|Không| I["Quay về phiên bản cũ"]
```

Khi đã dùng lỗi trong tập kiểm tra để sửa hệ thống, bạn cần một tập mới để đánh giá khả năng xử lý các trường hợp chưa gặp. Có thể thử bản mới ở chế độ chạy song song (shadow mode), chỉ quan sát kết quả và chặn các thao tác ghi của bản mới. Khi thử nghiệm A/B, hãy giữ mỗi đơn vị được chọn, chẳng hạn một tài khoản, trong cùng một nhóm suốt thử nghiệm và đặt trước điều kiện dừng. Nếu một khách gửi nhiều yêu cầu có liên quan, lấy mẫu lại từng yêu cầu như thể chúng độc lập có thể khiến khoảng ước lượng hẹp quá mức. Hãy cân nhắc lấy mẫu lại theo khách hàng (cluster bootstrap) và giữ cùng dữ liệu đầu vào cho hai phương án khi so sánh theo cặp.

## Bài tập

Dùng kết quả của bản BM25 có ngưỡng trong [lab chính sách](../labs/policy-rag-vi/README.md). Bộ kiểm tra có 16 câu, gồm 11 câu trả lời được và 5 câu cần từ chối. Hệ thống trả lời 11 câu, đúng 8 câu. Trong 5 lần từ chối, có 2 lần từ chối đúng. Hãy tính tỷ lệ đúng trong số câu đã trả lời, precision và recall của quyết định từ chối. Bạn có phát hành nếu yêu cầu là mọi câu trả lời đều phải có đủ căn cứ không?

<details><summary>Đáp án và giới hạn</summary>

Trong số các câu hệ thống đã trả lời, tỷ lệ đúng là 8/11. Precision của quyết định từ chối bằng 2/5, còn recall cũng bằng 2/5. Dù có cùng kết quả, mẫu số thứ nhất đếm số lần hệ thống từ chối, còn mẫu số thứ hai đếm số câu lẽ ra phải từ chối. Hệ thống vẫn trả lời 3 câu thiếu bằng chứng nên cần dừng phát hành và phân tích ba lỗi đó. Bộ dữ liệu nhỏ này chưa cho biết lỗi sẽ xảy ra thường xuyên đến đâu khi vận hành thực tế.

</details>

**Qua bài khi** chọn được baseline và ngưỡng trước khi xem test, giải thích một lựa chọn thay đổi theo chi phí sai, chỉ ra giới hạn thống kê và lưu lại được ví dụ thất bại.

## Đọc sâu

- [OpenAI · Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Anthropic · Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Sentence Transformers · Information retrieval evaluation](https://www.sbert.net/docs/package_reference/sentence_transformer/evaluation.html)

<a id="bao-gia"></a>

## Báo giá B2B · Có cho bật tính năng sau 11 lần đúng?

Đọc `projects/quotes/shadow.csv`. A có tám đơn, B và C mỗi bên hai đơn. Bản thử sai một đơn ở C. Nhóm đề nghị phát hành vì đã vượt 90% trên tổng số yêu cầu.

**Bạn sẽ xử lý thế nào?** Tính tỷ lệ theo yêu cầu, trung bình đều theo tài khoản và số phút tiết kiệm từng nhóm. Viết một câu quyết định có tên người chịu trách nhiệm xử lý lỗi.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Trên yêu cầu là 11/12 ≈ 91,7%. Trung bình ba tài khoản là (1 + 1 + 0,5)/3 ≈ 83,3%. A tiết kiệm 44 phút, B tiết kiệm 6, C mất thêm 5. Giữ luồng thủ công. Người phụ trách chất lượng cùng vận hành phải xem bản ghi 11, tái hiện lỗi và chấm lại các ca tương tự chưa dùng để sửa. File chỉ đánh dấu lỗi nặng, chưa đủ để kết luận nguyên nhân.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 10 →](10-agents.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Hệ thống trả lời đúng 8 câu, sai 2 câu và từ chối 10 câu còn lại. Tỷ lệ đúng trong số câu đã trả lời và tỷ lệ được trả lời là bao nhiêu?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**80% và 50%.** Phép đo đầu dùng 8/10, phép đo sau dùng 10/20. Cần xem thêm từng câu bị từ chối để biết hệ thống có quá dè dặt hay không.

</details>

**Bài tự làm** · Viết ba ca không đủ bằng chứng và chấm quyết định từ chối riêng.

[Đối chiếu bài 09 và xem các ca kiểm tra](../practice/solutions/basics.md#bai-09)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 09 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 09`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 09`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Học sâu** · [Chấm theo biên nhận và tác động thật](../agents/08-evals.md)

**Đào sâu** · [Đo độ bất định của chênh lệch giữa hai phiên bản](../deep/evidence.md)

**Chấm một thay đổi** · [Xem lần chạy thực tế](../live/measurements/README.md). Hai hệ thống cùng đạt 23/24 nhưng mắc hai lỗi khác nhau. Tự đặt chi phí, chọn một phương án rồi thử đảo trọng số như trong [bài phân tích](../live/improvement.md).

**Khi mô hình từ chối mọi câu** · Tự tính độ phủ và rủi ro có điều kiện trong [bài kiểm tra chuyển miền](../live/generalization.md). Giải thích vì sao 0 lần trả lời sai trên 0 lần trả lời không cho ta tỷ lệ lỗi bằng 0.

</details>

---

Khi mô hình có thể gọi công cụ ở bài 10, bạn còn phải kiểm tra hành động và trạng thái sau cùng.

**[Bài tiếp theo · 10 · Công cụ và agent →](10-agents.md)**

[← 08](08-retrieval.md) · [Mục lục](../practice/map.md#chang-2) · [Thuật ngữ](../reference/glossary.md) · **09/40**
