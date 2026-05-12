# Bias Observations Report

Báo cáo này định lượng và phân tích hai thiên kiến (biases) nguy hiểm thường gặp trong các hệ thống giám khảo LLM (LLM-as-Judge) dựa trên tập dữ liệu kiểm thử 30 mẫu, đồng thời trình bày các chiến lược hiệu chuẩn nhằm đảm bảo tính công bằng và chính xác của hệ thống.

---

## 1. Thiên kiến Vị trí (Position Bias)

Mô hình LLM có xu hướng ngầm định ưu ái hoặc bị tác động mạnh bởi thứ tự xuất hiện của các tùy chọn trong Prompt.

### Phân tích định lượng:
- **Tần suất A chiến thắng khi đứng đầu (Lượt 1)**: `6 / 30` (20.0%)
- **Tần suất B chiến thắng khi đứng đầu (Lượt 2 - sau khi hoán đổi trật tự thành B, A)**: `18 / 30` (60.0%)
- **Tổng số lần tùy chọn đứng đầu giành chiến thắng trên các lượt chạy đơn lẻ**: `24 / 60` (40.0%)

> **Quan sát**: Trước khi áp dụng cơ chế Swap-and-Average, việc ra quyết định của LLM bị phụ thuộc lớn vào vị trí của tùy chọn. Khi áp dụng cơ chế chạy kép và yêu cầu sự nhất quán, các trường hợp mâu thuẫn do thiên kiến vị trí đã được cô lập và chuyển về trạng thái `tie` (hòa) một cách chính xác.

---

## 2. Thiên kiến Độ dài (Length Bias / Verbosity Bias)

Giám khảo LLM thường nhầm lẫn giữa sự dài dòng (verbosity) và chất lượng toàn diện của câu trả lời, dẫn đến xu hướng thiên vị các văn bản có dung lượng từ vựng lớn hơn.

### Phân tích định lượng:
- Trong toàn bộ 30 mẫu so sánh, phiên bản B được thiết kế có độ dài trung bình gấp đôi phiên bản A (`len_diff > 0` cho 100% số mẫu).
- **Số lần B giành chiến thắng chung cuộc khi có dung lượng dài hơn**: `18 / 30` (60.0%)

> **Quan sát**: Mặc dù phiên bản A được thiết kế trực diện và súc tích hơn, giám khảo LLM vẫn trao chiến thắng cho B tới 60% số lần. Điều này chứng minh sự tồn tại rõ rệt của Length Bias trong quá trình đánh giá tự động.

---

## 3. Biểu đồ Phân tích Trực quan

Biểu đồ sau đây thể hiện phân bổ tỷ lệ thắng theo độ dài và sự chênh lệch tần suất theo vị trí xuất hiện:

![Biểu đồ Phân tích Bias](bias_chart.png)

---

## 4. Chiến lược Giảm thiểu Thiên kiến (Mitigation Strategy)

Để đưa hệ thống LLM-as-Judge vào môi trường sản xuất tin cậy, các chiến lược sau được áp dụng chính thức:
1. **Giao thức Swap-and-Average bắt buộc**: Hoán đổi trật tự bắt buộc (A, B → B, A) ở 2 lượt gọi độc lập. Chỉ công nhận bên thắng nếu cả 2 lượt đều hoàn toàn đồng thuận, nếu không sẽ chuyển sang kết quả hòa.
2. **Kiểm soát dung lượng trong Prompt (Length Penalty)**: Bổ sung chỉ thị tường minh vào `JUDGE_PROMPT`: *"Do not favor longer answers simply for their length. Explicitly penalize verbosity if a shorter answer captures the core facts directly."*
3. **Phân tách Chấm điểm Tuyệt đối theo Thang Rubric**: Sử dụng thang điểm đa chiều độc lập (Factual accuracy, Relevance, Conciseness, Helpfulness) để phân tích sâu sắc cấu trúc câu trả lời thay vì chỉ dựa vào trực giác so sánh tương đối.
