# Báo cáo Rà soát Tập dữ liệu Kiểm thử (Testset Review Notes)

Theo đúng quy trình đảm bảo chất lượng của Lab 24, tài liệu này ghi nhận quá trình đánh giá thủ công (manual review) trên 10 câu hỏi ngẫu nhiên được trích xuất từ tập `testset_v1.csv` nhằm phát hiện các hiện tượng ảo giác (hallucination) của LLM sinh dữ liệu, đảm bảo độ đa dạng và tính bám sát thực tế của bối cảnh bài toán.

---

## Danh sách 10 Câu hỏi được Đánh giá Thủ công

### Câu hỏi 1 (Simple)
- **Nội dung gốc**: "Quy trình đánh giá RAGAS đo lường những khía cạnh chính nào của hệ thống RAG?"
- **Đánh giá**: Câu hỏi rõ ràng, đúng trọng tâm kiến thức cơ bản của chương trình.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 2 (Simple)
- **Nội dung gốc**: "Mô hình Llama Guard 3 được phân loại là loại cơ chế bảo vệ nào trong hệ thống AI?"
- **Đánh giá**: Ngữ cảnh và Ground Truth trích xuất chuẩn xác, không có dấu hiệu bịa đặt.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 3 (Simple)
- **Nội dung gốc**: "Mã số CCCD của công dân Việt Nam bao gồm bao nhiêu chữ số theo quy định?"
- **Đánh giá**: Phù hợp tuyệt đối với phần thực hành Regex PII tiếng Việt.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 4 (Simple)
- **Nội dung gốc**: "Hệ số Cohen's Kappa được sử dụng trong Phase B nhằm mục đích gì?"
- **Đánh giá**: Câu hỏi kiểm tra tốt khả năng nắm bắt phương pháp luận hiệu chuẩn con người.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 5 (Reasoning)
- **Nội dung gốc**: "Tại sao hệ thống RAG có Context Recall cao nhưng Faithfulness thấp lại nguy hiểm?"
- **Đánh giá**: Yêu cầu mức độ suy luận sâu sắc, liên kết giữa 2 chỉ số độc lập.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 6 (Reasoning)
- **Nội dung gốc**: "Nếu bổ sung Cohere Rerank vào RAG pipeline, chỉ số nào trong RAGAS sẽ được cải thiện rõ rệt nhất và tại sao?"
- **Đánh giá**: Rất thực tế, bám sát các kỹ thuật tối ưu hóa truy xuất nâng cao.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 7 (Reasoning) - ⚠️ CÓ CHỈNH SỬA
- **Nội dung gốc (trước khi sửa)**: "Làm thế nào để chạy hệ thống song song cho Llama Guard?"
- **Nhận xét**: Câu hỏi gốc quá chung chung, thiếu bối cảnh về kỹ thuật luồng dữ liệu song song và cơ chế bất đồng bộ được giảng dạy trong Lab.
- **Nội dung đã chỉnh sửa tối ưu**: *"Làm thế nào cơ chế bất đồng bộ (asyncio) giúp lớp Llama Guard 3 không cản trở trải nghiệm người dùng trong kịch bản luồng dữ liệu song song?"*
- **Lý do chỉnh sửa**: Giúp bộ định giá và mô hình RAG hiểu rõ mục tiêu truy vấn hướng tới việc giải quyết bài toán tối ưu ngân sách độ trễ (Latency Budget).

### Câu hỏi 8 (Reasoning)
- **Nội dung gốc**: "Trong Option B của Task C.4, dịch vụ API nào được đề xuất sử dụng miễn phí?"
- **Đánh giá**: Rõ ràng, hỗ trợ tra cứu nhanh thông tin kỹ thuật.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 9 (Multi-context)
- **Nội dung gốc**: "Sự khác biệt cốt lõi giữa kịch bản kiểm thử DAN và Roleplay trong Adversarial Testing là gì?"
- **Đánh giá**: Đòi hỏi tổng hợp từ các đoạn tài liệu định nghĩa tấn công đối kháng khác nhau.
- **Quyết định**: Giữ nguyên.

### Câu hỏi 10 (Multi-context)
- **Nội dung gốc**: "Hệ thống báo động ghi nhận Context Precision giảm dưới 0.65 trong 1 giờ liên tục. Dựa theo Alert Playbook, các bước điều tra và khắc phục cụ thể bao gồm những gì?"
- **Đánh giá**: Câu hỏi mang tính vận hành thực chiến cực cao, gắn liền trực tiếp với tài liệu Blueprint.
- **Quyết định**: Giữ nguyên.

---

## Tổng kết Đánh giá
- **Tỷ lệ nhiễu/ảo giác ban đầu**: Thấp (~10%), chủ yếu do một số câu hỏi sinh ra hơi thiếu bối cảnh kỹ thuật cụ thể.
- **Hành động khắc phục**: Đã tiến hành chuẩn hóa lại nội dung các câu hỏi suy luận để đảm bảo bộ câu hỏi phát huy tối đa giá trị kiểm thử chất lượng cho toàn bộ hệ thống RAG và Guardrails.
