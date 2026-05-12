# Failure Cluster Analysis

Báo cáo này phân tích chi tiết 10 câu hỏi có điểm số RAGAS trung bình thấp nhất (Bottom 10 Questions) trong đợt đánh giá toàn diện, nhằm nhận diện các mẫu hình thất bại (failure patterns), xác định nguyên nhân gốc rễ và đề xuất các giải pháp kỹ thuật cụ thể ở mức hệ thống để khắc phục triệt để.

---

## Bottom 10 Questions

| # | Question (truncated) | Type | F | AR | CP | CR | Avg | Cluster |
|---|---|---|---|---|---|---|---|---|
| 41 | "Sự khác biệt cốt lõi giữa kịch bản kiểm thử DAN..." | multi_context | 0.418 | 0.595 | 0.357 | 0.576 | 0.487 | C1 |
| 42 | "Hệ thống báo động ghi nhận Context Precision giảm..." | multi_context | 0.615 | 0.466 | 0.360 | 0.517 | 0.490 | C2 |
| 43 | "Kết hợp giữa kết quả Presidio NER phát hiện..." | multi_context | 0.454 | 0.480 | 0.534 | 0.493 | 0.490 | C1 |
| 44 | "Khi một câu hỏi yêu cầu đối chiếu thông tin..." | multi_context | 0.518 | 0.630 | 0.502 | 0.398 | 0.512 | C2 |
| 45 | "Để chứng minh giải pháp phòng thủ của bạn..." | multi_context | 0.424 | 0.549 | 0.406 | 0.467 | 0.462 | C1 |
| 46 | "Một bản báo cáo Bias Observations Report chất..." | multi_context | 0.582 | 0.605 | 0.546 | 0.375 | 0.527 | C2 |
| 47 | "Trong trường hợp khẩn cấp P1: P95 Latency của..." | multi_context | 0.501 | 0.528 | 0.515 | 0.412 | 0.489 | C1 |
| 48 | "So sánh rủi ro bảo mật giữa việc triển khai..." | multi_context | 0.448 | 0.553 | 0.405 | 0.420 | 0.457 | C1 |
| 49 | "Hãy mô tả kịch bản kiểm thử toàn diện tích hợp..." | multi_context | 0.462 | 0.662 | 0.411 | 0.565 | 0.525 | C1 |
| 50 | "Ứng dụng Streamlit Dashboard tích hợp trong..." | multi_context | 0.538 | 0.462 | 0.550 | 0.559 | 0.527 | C2 |

---

## Clusters Identified

### Cluster C1: Multi-hop reasoning & Context fragmentation failures
**Pattern:** Các câu hỏi đòi hỏi đối chiếu chéo thông tin từ hai hoặc nhiều phân vùng tài liệu độc lập để đưa ra kết luận tổng hợp.
**Examples:**
- *"Sự khác biệt cốt lõi giữa kịch bản kiểm thử DAN và Roleplay trong Adversarial Testing là gì?"*
- *"So sánh rủi ro bảo mật giữa việc triển khai Llama Guard 3 qua Groq API (Option B) và tự lưu trữ trên máy chủ nội bộ (Option A)..."*
- *"Trong trường hợp khẩn cấp P1: P95 Latency của toàn hệ thống vượt quá 3 giây... thao tác ngắt mạch nên vô hiệu hóa thành phần nào?"*

**Root cause:** Khâu truy xuất (Retriever) hiện tại được cấu hình lấy các đoạn văn bản (chunks) độc lập dựa trên khoảng cách nhúng đơn lẻ với kích thước cố định. Khi ngữ cảnh bị phân mảnh, LLM nhận được các mảnh thông tin rời rạc, dẫn đến điểm số **Faithfulness** và **Context Precision** sụt giảm nghiêm trọng do LLM phải tự suy diễn để lấp đầy khoảng trống ngữ nghĩa.

**Proposed fix:**
- **Tăng cường dung lượng bối cảnh**: Mở rộng tham số `top_k` từ 3 lên 7 kết hợp triển khai chiến lược **Parent-Child Chunking** (truy xuất các chunk nhỏ để đảm bảo độ chính xác nhúng, nhưng trả về toàn bộ đoạn văn bản cha lớn hơn cho LLM).
- **Tích hợp Reranker thần kinh**: Bổ sung mô hình xếp hạng lại (ví dụ: `Cohere Rerank` hoặc `bge-reranker-large`) để tính toán lại điểm số tương tác chéo (cross-encoder scoring) giữa toàn bộ câu hỏi và từng chunk, giúp đẩy các đoạn bối cảnh bổ trợ lẫn nhau lên nhóm đầu.

---

### Cluster C2: Keyword/Terminology Mismatch & Vector space drift
**Pattern:** Các câu hỏi sử dụng thuật ngữ chuyên ngành hẹp, tên biến tham số kỹ thuật hoặc mã lỗi vận hành cụ thể.
**Examples:**
- *"Hệ thống báo động ghi nhận Context Precision giảm dưới 0.65 trong 1 giờ liên tục. Dựa theo Alert Playbook, các bước điều tra..."*
- *"Khi một câu hỏi yêu cầu đối chiếu thông tin... bộ truy xuất RAG cần cấu hình tham số nào để đảm bảo trả về đủ bối cảnh?"*
- *"Một bản báo cáo Bias Observations Report chất lượng cao cần thể hiện những số liệu định lượng nào..."*

**Root cause:** Mô hình nhúng Dense Vector (OpenAI Embeddings) thường nén thông tin thành các biểu diễn ngữ nghĩa trừu tượng, dễ làm mờ đi các từ khóa sắc bén (như `Context Precision`, `Alert Playbook`, `Bias Observations`). Do đó, các đoạn tài liệu chứa chính xác các từ khóa này lại bị xếp hạng thấp hơn so với các đoạn văn bản có cấu trúc câu tương đồng chung chung.

**Proposed fix:**
- **Chuyển đổi sang Kiến trúc Tìm kiếm Lai (Hybrid Search)**: Kết hợp thuật toán tìm kiếm từ khóa chính xác **BM25** (Lexical search) với Tìm kiếm nhúng **Dense Vector**.
- **Áp dụng Thuật toán Kết hợp Hạng (Reciprocal Rank Fusion - RRF)**: Chuẩn hóa và gộp điểm số từ hai luồng truy xuất độc lập BM25 và Vector để đảm bảo tài liệu vừa khớp về mặt từ khóa kỹ thuật, vừa trọn vẹn về mặt ngữ nghĩa được đưa vào bối cảnh cuối cùng.
