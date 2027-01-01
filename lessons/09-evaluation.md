# 09 · Đánh giá AI và quyết định phát hành

**Học sâu** · [Chấm theo biên nhận và tác động thật](../agents/08-evals.md)

[Trang chủ](../README.md) · Nên học sau phân loại và retrieval.

**Mục tiêu.** Từ một lỗi của người dùng, tạo một ca kiểm tra có thể chạy lại. Đọc bảng kết quả mà không bị đánh lừa bởi một chỉ số tổng.

## 1. Viết quyết định cần đưa ra

Giả sử nhóm muốn chuyển từ luật từ khóa sang model phân loại ticket. Một ca lẽ ra phải chuyển người nhưng bị bỏ qua gây hậu quả khác với việc chuyển thừa một câu hỏi thông thường. Trước khi mở test, định nghĩa điều kiện bắt buộc và giá của từng loại sai.

1. Xác định đơn vị tính. Một hội thoại có nhiều tin nhắn, một lần chạy có thể gồm nhiều tool call.
2. Tạo **rubric**, tức bộ tiêu chí mà hai người có thể áp dụng độc lập. Có ví dụ cho trường hợp ranh giới.
3. Tạo dev để thiết kế và test để kiểm tra sau khi khóa cấu hình. Tách theo hội thoại, khách hoặc thời gian nếu dữ liệu có liên hệ.
4. So cùng input, ghi cả lần lỗi. Chấm theo nhóm dễ, khó, thiếu thông tin, khác ngôn ngữ và thao tác nhạy cảm.
5. Giữ một bộ hồi quy gồm lỗi cũ. Dành thêm tập mới chưa dùng trong quá trình sửa lỗi để kiểm tra khả năng khái quát.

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

Tại giá bỏ sót bằng 0,5 lần giá chuyển nhầm, hai cách hòa. Nếu một lần bỏ sót đắt hơn mức đó thì phương án thứ hai có tổng tổn thất thấp hơn theo giả định này. Để ra quyết định thực tế phải cộng chi phí chạy, chi phí nhân sự, thời gian chờ và các điều kiện không được đánh đổi. Với giao dịch trái quyền, có thể quy định chặn phát hành dù tổng điểm cao.

## 3. Chấm đúng tầng

| Tầng | Metric và mẫu số | Ca dễ bị đánh giá sai |
|---|---|---|
| Phân loại | Macro-F1 trung bình trên tập nhãn cố định, recall từng nhóm | Lớp phổ biến làm accuracy cao |
| Tìm kiếm | Hit@k trên câu có đáp án, MRR lấy trung bình nghịch đảo hạng kết quả đúng đầu tiên | Có đoạn đúng ở hạng thấp nhưng không vào context |
| Trích dẫn | Số câu có đủ bằng chứng và đúng nguồn chia số câu thực sự trả lời | Dẫn đúng tên tài liệu nhưng sai con số |
| Từ chối | Precision trên số lần từ chối, recall trên số câu cần từ chối | Từ chối hết để tránh sai |
| Agent | Tác vụ đạt trạng thái cuối đúng / tổng tác vụ, số side effect ngoài dự kiến | Tool trả 200 nhưng ghi nhầm đối tượng |
| Sản phẩm | Thời gian hoàn tất, tỷ lệ xử lý lại, chi phí trên một tác vụ thành công | Đẩy việc sang người khác để giảm latency đo được |

Với hạng tài liệu đúng đầu tiên là 1, 2 và không tìm thấy trong top 3, Hit@3 = 2/3 và MRR@3 = (1 + 0,5 + 0)/3 = 0,5. Khi có nhiều tài liệu liên quan, Recall@k từng câu là số tài liệu đúng **khác nhau** trong top k chia cho tổng số tài liệu đúng của câu. Khi chỉ có một tài liệu gold, Recall@k bằng Hit@k. Để tránh mẫu số 0 hãy quy định trước cách xử lý câu không có đáp án.

## 4. Model và agent có tính ngẫu nhiên

Giữ nguyên input và lặp một số lần. Đo riêng tỷ lệ có ít nhất một lần thành công trong k lần và tỷ lệ cả k lần đều thành công. Nếu các lần độc lập, cùng xác suất thành công p = 0,8, ba lượt sẽ có ít nhất một thành công với xác suất 1 − 0,2³ = 0,992. Cả ba đều đúng chỉ đạt 0,8³ = 0,512. Lần chạy thực có thể tương quan. Ước lượng trực tiếp trên nhiều tác vụ thay vì mặc định độc lập.

**Chấm bằng code trước.** Kiểm schema, ID nguồn, quyền, số lần ghi và trạng thái cuối bằng điều kiện xác định được. Với câu trả lời diễn đạt tự do, dùng người chấm và rubric. Khi muốn dùng LLM làm giám khảo, lấy một tập do người chấm, ẩn tên model, đảo vị trí A/B và so từng nhóm lỗi. Đừng đưa đầu ra chưa tin cậy vào vai chỉ dẫn của giám khảo. Lưu lý do cho từng quyết định chấm và xử lý bất đồng nghiêm trọng bằng người kiểm tra.

## 5. So offline và online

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

Ở mỗi vòng lặp sau khi đã dùng lỗi test để sửa, cần một tập xác nhận mới nếu muốn tuyên bố tổng quát. Shadow mode bỏ qua hành động ghi của bản mới. A/B test cần phân nhóm ổn định ở đơn vị phù hợp, ví dụ tài khoản, và quy tắc dừng đã xác định. Nếu nhiều ticket đến từ một khách thì bootstrap từng ticket độc lập có thể làm khoảng bất định quá hẹp. Cân nhắc lấy mẫu theo cụm khách và so chênh lệch ghép cặp.

## Bài tập

Một bộ 16 câu có 11 câu trả lời được và 5 câu cần từ chối. Hệ thống trả lời 11 câu, đúng 8 câu, từ chối 5 câu, trong đó 2 lần từ chối đúng. Tính ba chỉ số và quyết định có phát hành.

<details><summary>Đáp án và giới hạn</summary>

Tỷ lệ câu đã trả lời mà đúng bằng 8/11. Precision từ chối = 2/5 và recall từ chối = 2/5. Còn 3 câu không có bằng chứng mà hệ thống vẫn trả lời. Nếu yêu cầu không trả lời thiếu căn cứ trên bộ kiểm tra này, dừng và phân tích ba lỗi. Tỷ lệ trên vài mẫu chưa đủ để đánh giá mức hiếm của lỗi production.

</details>

**Qua bài khi** chọn được baseline và ngưỡng trước khi xem test, giải thích một lựa chọn thay đổi theo chi phí sai, chỉ ra giới hạn thống kê và lưu lại được ví dụ thất bại.

## Đọc sâu

- [OpenAI · Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Anthropic · Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Sentence Transformers · Information retrieval evaluation](https://www.sbert.net/docs/package_reference/sentence_transformer/evaluation.html)

<!-- nav -->

---

[← Bài 08](08-retrieval.md) · [Lộ trình](../paths/README.md) · [Thuật ngữ](../reference/glossary.md) · [Bài 10 →](10-agents.md)

**Kiểm tra sau bài** · Viết ba ca không đủ bằng chứng và chấm quyết định từ chối riêng. [Tự ôn 09](../practice/README.md) với lệnh `python3 practice/study.py --topic 09 --quiz` từ gốc repo.
