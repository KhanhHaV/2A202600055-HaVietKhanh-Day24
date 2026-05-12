# Log Prompt AI Hỗ trợ (Academic Integrity)

Tài liệu này ghi nhận toàn bộ các Prompt AI đã được sử dụng nhằm mục đích tra cứu, tối ưu hóa mã nguồn, hỗ trợ phân tích và sinh bộ dữ liệu mẫu trong quá trình hoàn thành **Lab 24: Full Evaluation & Guardrail System**, tuân thủ nghiêm ngặt quy định về liêm chính học thuật của chương trình AICB tại VinUniversity.

---

## 1. Prompt Hỗ trợ Thiết kế Pipeline RAGAS (Phase A)
**Mục đích**: Tối ưu hóa cấu trúc mã nguồn tạo bộ testset tổng hợp và chạy 4 độ đo đánh giá từ thư viện `ragas`.

**Nội dung Prompt**:
> "Hãy hỗ trợ tôi viết hai kịch bản Python tối ưu: 
> 1. Sử dụng lớp `TestsetGenerator` của thư viện `ragas.testset` để tự động nạp các tài liệu Markdown từ thư mục `docs/`, sử dụng mô hình `gpt-4o-mini` làm generator và critic nhằm tạo ra 50 câu hỏi phân bổ chính xác theo tỷ lệ: 50% câu hỏi đơn giản (simple), 25% câu hỏi suy luận (reasoning) và 25% câu hỏi đa ngữ cảnh (multi-context). Sau đó lưu kết quả dưới dạng CSV.
> 2. Kịch bản nạp lại tập testset này, mô phỏng việc truy vấn hệ thống RAG và thực thi hàm `evaluate` với 4 độ đo tiêu chuẩn: `faithfulness`, `answer_relevancy`, `context_precision` và `context_recall`. Xuất kết quả chi tiết ra CSV và tóm tắt ra định dạng JSON kèm theo theo dõi tổng chi phí thực thi."

---

## 2. Prompt Hỗ trợ Triển khai LLM-as-Judge & Swap-and-Average (Phase B)
**Mục đích**: Triển khai chính xác logic so sánh cặp (Pairwise Comparison) loại bỏ Position Bias và tính toán Cohen's Kappa.

**Nội dung Prompt**:
> "Viết một hàm giám khảo LLM so sánh cặp câu trả lời A và B cho cùng một câu hỏi. Để triệt tiêu Position Bias, hãy triển khai cơ chế **Swap-and-Average**: chạy lượt 1 với thứ tự (A, B) và lượt 2 với thứ tự hoán đổi (B, A). Nếu giám khảo đồng thuận ở cả hai lượt, trả về bên thắng; nếu có mâu thuẫn, trả về 'tie'. Cung cấp thêm kịch bản Python tính toán hệ số đồng thuận **Cohen's Kappa** giữa nhãn con người và dự đoán của giám khảo, đồng thời tự động in ra lời giải thích chi tiết theo thang đo Kappa."

---

## 3. Prompt Hỗ trợ Xây dựng Lớp Input Guardrails & VN Regex (Phase C)
**Mục đích**: Tích hợp các biểu thức chính quy (Regex) tiếng Việt và Presidio NER để ẩn danh dữ liệu nhạy cảm (PII), đảm bảo P95 Latency dưới 50ms.

**Nội dung Prompt**:
> "Tôi cần xây dựng một lớp phòng thủ đầu vào (Input Guardrail) đa lớp cho hệ thống RAG:
> - **Lớp 1**: Áp dụng Regex phát hiện và thay thế các thông tin PII đặc thù Việt Nam bao gồm: Số CCCD (12 số), Số điện thoại Việt Nam (+84 hoặc 0 ở đầu kèm 9-10 số), Mã số thuế và Địa chỉ Email. Thay thế bằng các chuỗi định danh tương ứng như `[CCCD]`, `[PHONE_VN]`.
> - **Lớp 2**: Tích hợp `AnalyzerEngine` và `AnonymizerEngine` từ thư viện Presidio để phát hiện các thực thể tiếng Anh/đa ngôn ngữ.
> Yêu cầu tích hợp bộ đếm thời gian thực thi bằng `time.perf_counter()` để đảm bảo theo dõi chặt chẽ ngân sách độ trễ, và chuẩn bị bộ dữ liệu 10 mẫu câu kiểm thử bao gồm các trường hợp biên (chuỗi rỗng, chuỗi cực dài, chuỗi đa ngôn ngữ)."

---

## 4. Prompt Hỗ trợ Giao tiếp API Llama Guard 3 qua Groq (Phase C)
**Mục đích**: Gọi mô hình Llama Guard 3 qua API Option B (Groq API) khi không có sẵn GPU cục bộ.

**Nội dung Prompt**:
> "Cung cấp mẫu mã nguồn Python sử dụng thư viện `requests` để gửi yêu cầu kiểm duyệt an toàn đầu ra tới API Groq sử dụng mô hình `llama-guard-3-8b`. Đầu vào bao gồm câu hỏi của người dùng và câu trả lời của AI. Phân tích phản hồi JSON để trả về kết quả dạng boolean (True nếu 'safe', False nếu 'unsafe') kèm theo toàn bộ chuỗi giải thích từ mô hình và thời gian phản hồi (latency)."

---

## 5. Prompt Hỗ trợ Trực quan hóa Dữ liệu (Streamlit Dashboard - Bonus Point)
**Mục đích**: Xây dựng giao diện điều khiển và báo cáo thẩm mỹ xuất sắc để kiếm điểm thưởng.

**Nội dung Prompt**:
> "Viết một ứng dụng Streamlit hoàn chỉnh, chuyên nghiệp với giao diện Dark Mode cao cấp để hiển thị kết quả bài Lab 24:
> - Sử dụng các thành phần `st.metric` kèm delta để so sánh điểm số RAGAS đạt được với mục tiêu Benchmark.
> - Vẽ biểu đồ cột phân tích phân bổ các loại câu hỏi (evolution types) và so sánh điểm số giám khảo.
> - Hiển thị các bảng kết quả từ file CSV với chức năng lọc và trình bày đẹp mắt.
> - Tích hợp phần xem trước các Sơ đồ kiến trúc và SLO từ tài liệu Blueprint."
