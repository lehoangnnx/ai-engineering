# 13 · MLOps và phát hành một hệ thống AI

**13/40** · [← 12](12-services.md) · [Mục lục](../practice/map.md#chang-3) · [14 →](14-observability.md) · [Tự kiểm tra](#tu-kiem-tra)

[Áp dụng vào dự án báo giá · Đổi lại model nhưng lỗi vẫn còn](#bao-gia)

**Mục tiêu.** Lập bản kê khai phiên bản cho một hệ thống RAG, chặn hồi quy và hoàn tác cả phần mềm lẫn chỉ mục khi cần.

Một nhóm vừa đổi cách cắt tài liệu và mô hình embedding cho trợ lý hỏi đáp. Dịch vụ vẫn trả HTTP 200, nhưng trợ lý vẫn trả lời theo chính sách cũ. Nhóm đưa container về phiên bản hôm qua. Lỗi vẫn còn. **Thứ gì đã thay đổi ngoài mã nguồn?**

Bài này dùng hệ thống giả định dựa trên [lab tra cứu chính sách](../labs/policy-rag-vi/README.md). Các số liệu trong bài là giả định để bạn tập ra quyết định.

## 1. Xác định đơn vị phát hành

MLOps là tập hợp các thực hành để quản lý vòng đời dữ liệu, mô hình và phần mềm vận hành chúng. Với dịch vụ dùng API của bên thứ ba, nhóm vẫn kiểm soát phiên bản prompt, chỉ mục, quy tắc và cách đánh giá. Có thể thay đổi hành vi toàn hệ thống bằng một lần ghi đè chỉ mục.

Hãy gắn mỗi lần phát hành với một **manifest**, tức bản kê khai các thành phần bất biến. Ví dụ rút gọn cho bản `r42`.

| Thành phần | Ví dụ định danh | Khi điều tra cần biết |
| --- | --- | --- |
| Ứng dụng | Git commit, image digest, dependency lock | Đúng mã và thư viện nào đang chạy? |
| Dữ liệu | Snapshot `docs-19`, phiên bản schema, mã xử lý | Nguồn nào có hiệu lực tại thời điểm hỏi? |
| Truy xuất | `split-3`, `encoder-7`, `index-44` | Câu hỏi và tài liệu có được biểu diễn trong cùng không gian vector? |
| Sinh câu trả lời | Model revision, `prompt-8`, tham số giải mã | Nhà cung cấp cho cố định phiên bản nào? |
| Đánh giá | `eval-12`, phiên bản bộ chấm, báo cáo | Ai duyệt và dựa trên kết quả gì? |

Kho quản lý phiên bản (registry) lưu mối liên hệ giữa mỗi lần chạy, cấu hình và các tệp được tạo ra. Một bí danh như `champion` có thể trỏ sang phiên bản khác. Vì vậy, trong bản ghi truy vết (trace), hãy lưu cả mã phiên bản thực sự được dùng. Với dịch vụ không đảm bảo phiên bản bất biến, ghi tên dịch vụ, mốc chạy và thông tin phiên bản nhận được. Giữ bộ câu kiểm tra định kỳ để biết khi hành vi thay đổi. Khả năng truy vết vẫn có ích ngay cả khi không thể lặp lại từng token.

## 2. Từ commit đến người dùng

```mermaid
flowchart TD
    A["Thay đổi mã hoặc dữ liệu"] --> B["Kiểm tra hợp đồng dữ liệu"]
    B --> C["Đóng gói và lập chỉ mục mới"]
    C --> D{"Đạt tiêu chí offline?"}
    D -->|Không| E["Giữ bản hiện tại"]
    D -->|Có| F["Thử trên một nhóm nhỏ"]
    F --> G{"Đạt tiêu chí vận hành?"}
    G -->|Có| H["Mở rộng dần"]
    G -->|Không| I["Chuyển lại bộ phiên bản cũ"]
```

- **Tích hợp liên tục (CI)** chạy bộ kiểm thử khi có thay đổi. Kiểm tra các trường bắt buộc, ngày hiệu lực, phạm vi truy cập, tính duy nhất của mã định danh và khả năng tương thích giữa bộ mã hóa với chỉ mục. Cố ý tạo một mẫu thiếu mã tổ chức để kiểm tra xem quy trình có chặn bản lỗi hay không.
- **Continuous delivery** tạo bản có thể phát hành sau khi qua kiểm tra. Quyết định đưa bản đó đến người dùng có thể cần người duyệt. **Continuous deployment** tự động thực hiện cả bước này khi đủ điều kiện.
- **Continuous training** thêm khả năng huấn luyện lại khi có dữ liệu hoặc tín hiệu mới. Một hệ thống RAG có thể chỉ cần cập nhật chỉ mục. Việc sửa một văn bản hiếm khi đòi hỏi huấn luyện lại mô hình.

Một **shadow run** gửi bản sao yêu cầu đã được phép xử lý đến phiên bản mới, chặn mọi tác động bên ngoài và chỉ trả kết quả cũ cho người dùng. Một **canary** cho nhóm nhỏ dùng kết quả mới thật. Gán nhóm ổn định theo phiên hoặc tổ chức. So sánh với nhóm đối chứng cùng thời điểm để giảm nhiễu do thay đổi lưu lượng.

## 3. Đặt tiêu chí trước khi xem kết quả

Hit@3 là tỷ lệ câu hỏi có ít nhất một tài liệu phù hợp trong ba kết quả đầu. Giả sử chỉ số này được phép giảm tối đa 2 điểm phần trăm so với bản cũ trên cùng bộ câu hỏi có đáp án. Mọi trường hợp trả tài liệu ngoài phạm vi đều chặn phát hành. Chương trình sau mô phỏng quyết định đó bằng số nguyên để tránh lỗi làm tròn ở biên.

```python
def evaluate_release(previous, candidate, out_of_scope):
    if not previous or previous.keys() != candidate.keys():
        raise ValueError("Cần cùng tập câu hỏi có đáp án, khác rỗng")
    if any(type(v) is not bool for v in [*previous.values(), *candidate.values()]):
        raise ValueError("Mỗi kết quả phải là True hoặc False")
    if type(out_of_scope) is not int or out_of_scope < 0:
        raise ValueError("Số vi phạm không hợp lệ")
    gained = sum(candidate[k] and not previous[k] for k in previous)
    lost = sum(previous[k] and not candidate[k] for k in previous)
    allowed = out_of_scope == 0 and 100 * (lost - gained) <= 2 * len(previous)
    return allowed, gained, lost


old = {i: i < 45 for i in range(50)}
new = {**old, 0: False, 1: False, 45: True}
assert evaluate_release(old, new, 0) == (True, 1, 2)
assert evaluate_release(old, new, 1) == (False, 1, 2)
assert evaluate_release(old, {**new, 2: False}, 0)[0] is False
print(evaluate_release(old, new, 0))
```

Từ 45/50 xuống 44/50, bản mới đạt đúng ngưỡng. Có hai câu từng đúng nay sai. Nếu cả hai là câu hỏi hủy hợp đồng, cần xem lại nhóm đó trước khi mở canary. Một bộ 50 câu không đủ để khẳng định mức giảm thực tế chỉ là 2 điểm phần trăm. Kiểm tra riêng câu không có đáp án, độ đúng của trích dẫn và các nhóm rủi ro cao.

## 4. Hoàn tác sao cho có hiệu lực

Trong thời gian còn có thể phải quay lại bản cũ, hãy giữ hai chỉ mục riêng. Sau khi kiểm tra tương thích, chuyển đồng thời **cả bộ mã hóa lẫn chỉ mục** bằng một tham chiếu chung. Mỗi yêu cầu lấy một cấu hình cố định từ đầu đến cuối. Cache phải phân biệt bộ phiên bản, tổ chức và quyền hiện tại. Đừng khôi phục quyền đã thu hồi hay dữ liệu bắt buộc phải xóa.

Khi có sự cố, dừng mở rộng, chuyển lưu lượng về bản đã xác minh, chạy lại các truy vấn từng gây lỗi và so sánh số liệu vận hành. Kubernetes có thể hoàn tác template của Pod. Nó không tự phục hồi chỉ mục hay cơ sở dữ liệu bên ngoài. Nếu dữ liệu cũ không được phép phục hồi, vô hiệu hóa tính năng liên quan và dựng lại chỉ mục từ nguồn hợp lệ.

**Phép thử khôi phục.** Chọn một truy vấn và ghi trước các trường cần khớp gồm mã tài liệu, phiên bản, tenant và ngày hiệu lực. Giữ quyền và dữ liệu hợp lệ cố định trong lần thử. Đổi chỉ mục, chạy lại truy vấn, sau đó phục hồi bộ phiên bản cũ và chạy lần thứ ba. So từng trường với lần đầu. Hit@3 có thể trở về mức cũ dù một tài liệu sai phạm vi vẫn còn trong top 3. Ghi ID đã phân giải vì [bí danh trong MLflow có thể trỏ sang bản khác](https://mlflow.org/docs/latest/ml/model-registry/).

## 5. Phân biệt drift với lỗi phát hành

**Data drift** là thay đổi phân phối đầu vào, chẳng hạn tỷ lệ câu hỏi về hóa đơn tăng từ 10% lên 35%. **Concept drift** xảy ra khi quan hệ giữa đầu vào và nhãn đúng thay đổi. Chẳng hạn, theo quy định mới, tất cả đề nghị hủy gói đều phải chuyển cho nhân viên xử lý. Muốn kiểm tra nhận định thứ hai cần nhãn cập nhật hoặc căn cứ nghiệp vụ. Khi chất lượng giảm ngay sau một lần đổi index, hãy so sánh cùng truy vấn trên hai bản trước khi kết luận dữ liệu đã đổi.

## Bài tập

Bản `r43` có Hit@3 cao hơn nhưng phát hiện một tài liệu của tổ chức khác trong context. Bản cũ dùng encoder có cùng số chiều với bản mới. Có thể đổi lại riêng encoder để xử lý nhanh không?

<details>
<summary>Xem lời giải</summary>

Dừng canary và cô lập đường truy xuất lỗi. Kiểm tra phạm vi ảnh hưởng theo quy trình sự cố. Cùng số chiều chỉ cho phép tính toán, không đảm bảo hai encoder biểu diễn cùng ý nghĩa. Khôi phục bộ tương thích, giữ nguyên quyền hiện hành và kiểm tra bộ lọc trước xếp hạng. Thêm trường hợp này vào kiểm thử hồi quy bằng dữ liệu giả lập.

</details>

**Đạt khi** bạn lập được bản kê phiên bản, giải thích từng điều kiện chặn phát hành và dùng một truy vấn từng thất bại để kiểm tra việc khôi phục bản cũ.

## Đọc tiếp

- [Google Cloud – MLOps và tự động hóa pipeline](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)
- [MLflow – Model Registry và lineage](https://mlflow.org/docs/latest/ml/model-registry/)
- [Kubernetes – Deployments và rollback](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Google Cloud – Model Monitoring và drift](https://docs.cloud.google.com/vertex-ai/docs/model-monitoring/overview)

<a id="bao-gia"></a>

## Báo giá B2B · Đổi lại model nhưng lỗi vẫn còn

Bản hôm qua dùng embedding E1 và chỉ mục V1. Hôm nay E2 được triển khai cùng V2. Khi tỷ lệ tìm đúng giảm, trực ca chuyển dịch vụ truy vấn về E1, giữ V2 vì hai model đều trả vector 768 chiều.

**Bạn sẽ xử lý thế nào?** Viết một bản kê phát hành và kịch bản quay lui. Đặt một phép kiểm tra có thể phát hiện lỗi dù kích thước vector khớp.

<details>
<summary>Đối chiếu với phương án tham khảo</summary>

Hai không gian cùng chiều có thể dùng hệ tọa độ khác nhau. Gắn phiên bản encoder, chuẩn hóa, bộ cắt, snapshot nguồn, index và bộ lọc quyền vào một cấu hình có thể chuyển nguyên bộ. Dùng câu truy vấn cố định với tài liệu đúng đã biết để kiểm tra trước khi nhận tải. Khi quay lui E1/V1, vẫn áp dụng quyền và danh sách thu hồi hiện hành. Tài liệu đã bị xóa không được sống lại.

</details>

[Tự quyết định phát hành](../projects/quotes/release.md) · [Dự án báo giá](../projects/quotes/README.md) · [Tình huống 14 →](14-observability.md#bao-gia)

<a id="tu-kiem-tra"></a>

## Trước khi sang bài tiếp theo

Đã quay về mã nguồn cũ nhưng chỉ mục tìm kiếm vừa được xây lại. Có thể coi như đã khôi phục toàn bộ phiên bản trước chưa?

<details>
<summary>Xem đáp án và cách giải thích</summary>

**Chưa.** Cùng truy vấn có thể lấy ra dữ liệu khác. Kiểm tra phiên bản dữ liệu, chỉ mục, mô hình và prompt rồi chạy lại bộ hồi quy.

</details>

**Bài tự làm** · Lập manifest phiên bản, thử quay lại một bản đo đã biết.

[Đối chiếu bài 13 và xem các ca kiểm tra](../practice/solutions/systems.md#bai-13)

<details>
<summary>Ôn tập và lưu tiến độ trên máy (tùy chọn)</summary>

Chạy từ thư mục gốc [ai-engineering](../practice/map.md#tien-do).

- Ôn nhanh với `python3 practice/study.py --topic 13 --quiz`.
- Chạy lời giải mẫu với `python3 practice/solutions/run.py --topic 13`.
- Khi tự làm xong, dùng `python3 practice/learn.py --done 13`. [Cách học tiếp lần sau](../practice/map.md#tien-do).

</details>

<details>
<summary>Đọc sâu và thực hành thêm (tùy chọn)</summary>

**Đào sâu** · [Kiểm tra sai số của chính bộ chấm](../deep/judges.md)

</details>

---

Bài 14 giúp phát hiện dấu hiệu chất lượng suy giảm ngay khi dịch vụ vẫn trả về thành công.

**[Bài tiếp theo · 14 · Quan sát dịch vụ →](14-observability.md)**

[← 12](12-services.md) · [Mục lục](../practice/map.md#chang-3) · [Thuật ngữ](../reference/glossary.md) · **13/40**
