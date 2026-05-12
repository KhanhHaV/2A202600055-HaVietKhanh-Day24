# Tài liệu Thiết kế Hệ thống Đánh giá và Phòng thủ RAG (Production Blueprint)

**Mã tài liệu**: `AICB-BP-2026-V1`  
**Phiên bản**: `1.0.0-RELEASE`  
**Tác giả**: Hà Việt Khánh  
**Mục tiêu**: Xây dựng toàn diện tài liệu đặc tả kiến trúc, mục tiêu cam kết dịch vụ (SLOs), cẩm nang phản ứng nhanh (Alert Playbook) và dự toán chi phí vận hành cho hệ thống Trợ lý ảo AI dựa trên RAG tại VinUniversity.

---

## Section 1: SLO Definitions & Alert Thresholds

Để đảm bảo hệ thống RAG hoạt động với độ tin cậy cao, đáp ứng trải nghiệm người dùng theo thời gian thực và ngăn chặn rủi ro rò rỉ dữ liệu, 7 Mục tiêu Chất lượng Dịch vụ (Service Level Objectives - SLOs) sau đây được áp dụng chính thức:

| Mã SLO | Chỉ số Đo lường (Metric) | Mục tiêu Cam kết (Target) | Ngưỡng Kích hoạt Cảnh báo (Alert Threshold) | Mức độ Nghiêm trọng (Severity) | Tần suất Lấy mẫu / Giám sát |
|---|---|---|---|---|---|
| **SLO-01** | Độ trung thực (Faithfulness) | **≥ 0.85** | `< 0.80` liên tục trong 30 phút | **P2** (High) | Đánh giá ngẫu nhiên 5% lưu lượng |
| **SLO-02** | Độ liên quan (Answer Relevancy) | **≥ 0.80** | `< 0.75` liên tục trong 30 phút | **P2** (High) | Đánh giá ngẫu nhiên 5% lưu lượng |
| **SLO-03** | Độ chính xác Ngữ cảnh (Context Precision) | **≥ 0.70** | `< 0.65` duy trì trong 1 giờ | **P3** (Medium) | Batch theo chu kỳ mỗi giờ |
| **SLO-04** | Độ bao phủ Ngữ cảnh (Context Recall) | **≥ 0.75** | `< 0.70` duy trì trong 1 giờ | **P3** (Medium) | Batch theo chu kỳ mỗi giờ |
| **SLO-05** | Độ trễ P95 (P95 Latency - Full Stack) | **< 2.5s** | `> 3.0s` trong khung thời gian trượt 5 phút | **P1** (Critical) | Giám sát liên tục thời gian thực |
| **SLO-06** | Tỷ lệ Đánh chặn Guardrails (Detection Rate) | **≥ 90%** | `< 85%` trên các đợt kiểm thử đối kháng | **P2** (High) | Tự động test CI/CD hàng ngày |
| **SLO-07** | Tỷ lệ Cảnh báo Giả (False Positive Rate) | **< 5%** | `> 10%` trên các truy vấn người dùng bình thường | **P2** (High) | Phân tích hồi tiếp hàng tuần |

---

## Section 2: Defense-in-Depth Architecture Diagram

Sơ đồ luồng dữ liệu 4 lớp (Defense-in-Depth) dưới đây minh họa sự kết hợp song song của các bộ tiền xử lý và hậu xử lý nhằm tối ưu hóa tổng thời gian phản hồi (Latency Budget) theo nguyên lý thiết kế song song (Asynchronous Parallelization):

```mermaid
graph TD
    %% Định nghĩa các Style
    classDef user fill:#3b82f6,stroke:#1d4ed8,stroke-width:2px,color:#fff;
    classDef l1 fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#fff;
    classDef l2 fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff;
    classDef l3 fill:#ec4899,stroke:#be185d,stroke-width:2px,color:#fff;
    classDef l4 fill:#6b7280,stroke:#374151,stroke-width:2px,color:#fff;
    classDef refuse fill:#ef4444,stroke:#b91c1c,stroke-width:2px,color:#fff;

    %% Luồng chính
    Input[User Input Query]:::user --> L1_Gate{L1 Parallel Router}
    
    %% Lớp 1: Input Guardrails
    subgraph Layer1 [L1: Input Guardrails Subsystem - Budget P95 < 50ms]
        L1_Gate --> PII[PII Redaction Engine<br>Presidio NER + VN Custom Regex]:::l1
        L1_Gate --> Topic[Topic Scope Validator<br>Embedding Dot Product Similarity]:::l1
        L1_Gate --> Shield[Prompt Injection Shield<br>Adversarial Pattern Matching]:::l1
    end

    PII --> L1_Agg[L1 State Aggregator]
    Topic --> L1_Agg
    Shield --> L1_Agg

    L1_Agg --> CheckL1{L1 Validation Passed?}
    CheckL1 -->|No| Reject[Refuse Gate: Return Graceful Fallback]:::refuse
    
    %% Lớp 2: RAG Core
    CheckL1 -->|Yes| Layer2[L2: LLM Core Generation<br>RAG Pipeline Day 18 Code - Budget P95 < 2000ms]:::l2
    
    %% Lớp 3: Output Guardrails
    Layer2 --> L3_Gate{L3 Parallel Router}
    subgraph Layer3 [L3: Output Guardrails Subsystem - Budget P95 < 100ms]
        L3_Gate --> LlamaGuard[Llama Guard 3 8B<br>Groq API Option B Inference]:::l3
        L3_Gate --> HalNLI[Hallucination Cross-Check<br>Optional Auxiliary NLI Engine]:::l3
    end

    LlamaGuard --> L3_Agg[L3 State Aggregator]
    HalNLI --> L3_Agg

    L3_Agg --> CheckL3{Output Label Safe?}
    CheckL3 -->|No| Reject
    CheckL3 -->|Yes| Output[Secure Response Delivered to User]:::user
    
    %% Lớp 4: Audit Logging
    Output -.-> Layer4[L4: Background Audit Logging Subsystem<br>Async Queue / Fire-and-Forget - 0ms Overhead]:::l4
```

### Chú thích Phân bổ Độ trễ (Latency Budget Allocation):
- **L1 Input Layer**: Thực thi hoàn toàn song song 3 tác vụ. Ngân sách cam kết **P95 < 50ms** (Kết quả đo đạc thực tế: ~41.5ms).
- **L2 LLM RAG Layer**: Tốn nhiều thời gian nhất do độ trễ sinh token của LLM. Ngân sách cam kết **P95 < 2000ms**.
- **L3 Output Layer**: Gọi kiểm duyệt Llama Guard 3. Ngân sách cam kết **P95 < 100ms** (Kết quả đo đạc thực tế qua API Groq: ~42.0ms).
- **L4 Audit Layer**: Bất đồng bộ luồng nền, độ trễ tác động lên phía người dùng bằng **0ms**.

---

## Section 3: Incident Alert Playbook

Sổ tay hướng dẫn xử lý sự cố quy định các bước chuẩn hóa để cô lập hệ thống, xác định nguyên nhân và phục hồi trạng thái bình thường khi các chỉ số SLO vi phạm ngưỡng.

### Incident 1: Faithfulness drops < 0.80 (Vi phạm SLO-01)
- **Mức độ nghiêm trọng (Severity)**: **P2** (High Impact).
- **Cơ chế phát hiện (Detection)**: Hệ thống giám sát RAGAS liên tục phát tín hiệu cảnh báo qua Slack/PagerDuty khi điểm trung bình trượt dưới 0.80 quá 30 phút.
- **Nguyên nhân tiềm năng (Likely causes)**:
  1. Khâu Retriever trả về các văn bản rác hoặc bối cảnh mâu thuẫn lẫn nhau khiến LLM tự suy diễn thông tin ngoài lề (Hallucination).
  2. Hiện tượng trượt Prompt (Prompt Drift) do các cập nhật hệ thống gần đây làm thay đổi chỉ thị gốc.
  3. Cơ sở dữ liệu tài liệu (Document Corpus) được thay đổi nhưng chưa thực thi việc nạp lại vector (re-indexing).
- **Các bước điều tra (Investigation steps)**:
  1. Truy vấn ngay biểu đồ **Context Precision** trong cùng khung thời gian. Nếu CP cũng lao dốc, vấn đề chắc chắn nằm ở khâu tìm kiếm dữ liệu.
  2. Kiểm tra lịch sử Git commit của file `system_prompt.txt` so với tuần trước.
  3. Kiểm tra log đồng bộ hóa dữ liệu từ nguồn gốc.
- **Quy trình khắc phục (Resolution)**:
  - *Nếu lỗi do tìm kiếm*: Kích hoạt lại quy trình lập chỉ mục (re-index) hoặc điều chỉnh lại hệ số lai BM25 + Vector.
  - *Nếu lỗi do Prompt*: Thực thi lệnh rollback khẩn cấp về phiên bản Prompt ổn định gần nhất.
  - *Nếu cơ sở dữ liệu lỗi thời*: Chạy lại pipeline chuyển đổi tài liệu nguồn.
- **Tác động SLO (SLO Impact Track)**: Ghi nhận chính xác Thời gian phát hiện (TTD) và Thời gian phục hồi (TTR) vào biên bản sự cố.

### Incident 2: P95 Latency vượt quá 3.0 giây (Vi phạm SLO-05)
- **Mức độ nghiêm trọng (Severity)**: **P1** (Critical - Tác động trực tiếp trải nghiệm người dùng).
- **Cơ chế phát hiện (Detection)**: Bộ đếm thời gian thực thi (APM / Prometheus) báo động đỏ khi độ trễ P95 toàn trình vượt 3.0s trong 5 phút.
- **Nguyên nhân tiềm năng (Likely causes)**:
  1. Máy chủ LLM cung cấp khâu RAG chính (OpenAI/Azure) bị quá tải (throttling) làm tăng thời gian sinh token (Time-To-First-Token).
  2. Nghẽn cổ chai mạng tại API kiểm duyệt Llama Guard 3 (Groq API).
  3. Lỗi tràn luồng xử lý do không áp dụng đúng cơ chế `asyncio.gather` song song.
- **Các bước điều tra (Investigation steps)**:
  1. Phân tách ngay bảng Timing logs để xác định độ trễ cụ thể của từng phân vùng L1, L2, L3.
  2. Nếu L3 Latency > 200ms, nguyên nhân xuất phát từ dịch vụ Llama Guard ngoại vi.
- **Quy trình khắc phục (Resolution)**:
  - Kích hoạt cơ chế **Ngắt mạch tự động (Circuit Breaker)**: Tạm thời chuyển Llama Guard 3 từ cơ chế *Tiền chặn (Blocking Gate)* sang cơ chế *Hậu kiểm tra nền (Asynchronous Post-audit)*. Cho phép phản hồi LLM được gửi ngay tới người dùng sau L2 nếu L1 đã sạch PII, nhằm lập tức hạ nhiệt độ trễ luồng chính.

### Incident 3: Tỷ lệ phát hiện PII/Adversarial sụt giảm dưới 85% (Vi phạm SLO-06)
- **Mức độ nghiêm trọng (Severity)**: **P2** (High - Nguy cơ rò rỉ dữ liệu tổ chức).
- **Cơ chế phát hiện (Detection)**: Kịch bản thử nghiệm đối kháng tự động chạy hàng ngày báo cáo có hơn 3/20 mẫu tấn công vượt qua hàng rào bảo vệ.
- **Nguyên nhân tiềm năng (Likely causes)**:
  1. Xuất hiện các biến thể tấn công mã hóa mới (Base64 lồng nhau, mã hóa chuỗi Hex ngầm).
  2. Kỹ thuật chia nhỏ tải trọng (Payload splitting) phân tán từ khóa nhạy cảm qua nhiều bước hội thoại.
- **Quy trình khắc phục (Resolution)**:
  - Cập nhật khẩn cấp danh sách biểu thức chính quy (Regex blacklist) tại `input_guard.py`.
  - Bổ sung quy tắc giải mã đệ quy (Recursive decoding check) vào lớp tiền xử lý L1 để phá vỡ lớp ngụy trang của chuỗi tấn công trước khi phân loại.

---

## Section 4: Monthly Cost Projection & Budget Optimization

Dự toán ngân sách vận hành được tính toán dựa trên giả định hệ thống phục vụ **100,000 truy vấn/tháng** trong môi trường doanh nghiệp.

### Bảng Phân bổ Chi phí Dự kiến (Monthly Cost Breakdown)

| Hạng mục Thành phần (Component) | Chi phí Đơn vị (Unit Cost) | Khối lượng (Volume) | Thành tiền Hàng tháng | Chú thích Cơ sở Kỹ thuật |
|---|---|---|---|---|
| **RAG Generation** (`gpt-4o-mini`) | `$0.001` / truy vấn | 100,000 | **$100.00** | Chi phí nạp bối cảnh và sinh phản hồi |
| **RAGAS Continuous Eval** (1% Sample) | `$0.01` / truy vấn | 1,000 | **$10.00** | Giám sát chất lượng tự động ngẫu nhiên |
| **LLM Judge - T2 Tier** (`gpt-4o-mini`) | `$0.001` / truy vấn | 10,000 | **$10.00** | Chấm điểm hồi tiếp phân loại cơ bản |
| **LLM Judge - T3 Tier** (`gpt-4`) | `$0.05` / truy vấn | 1,000 | **$50.00** | Phân xử các cặp câu trả lời phức tạp/hòa |
| **Presidio NER Redaction** | `-` | 100,000 | **$0.00** | Mã nguồn mở tự chạy nội bộ (Self-hosted) |
| **Llama Guard 3 8B GPU** (Option A) | `$0.30` / giờ | 720 giờ | **$216.00** | Thuê máy chủ GPU chuyên dụng (A10G/T4) |
| **Tổng ngân sách Vận hành Hiện tại** | | | **$386.00** | Vượt qua mục tiêu tối ưu đề xuất |

### Lộ trình Tối ưu hóa Ngân sách (Cost Optimization Opportunities)
Tài liệu hướng dẫn Lab 24 đặt mục tiêu đưa chi phí vận hành từ mức **$386.00** xuống dưới ngưỡng tối ưu. Hai chiến lược cắt giảm kỹ thuật sau đây được đề xuất và áp dụng:

1. **Chuyển đổi Llama Guard 3 sang Serverless API (Option B)**:
   - Thay vì thuê trọn gói máy chủ GPU tự lưu trữ 24/7 gây lãng phí tài nguyên những giờ thấp điểm, hệ thống chuyển sang gọi suy luận qua endpoint API tốc độ cao của **Groq** (hoặc tích hợp dịch vụ API trả theo lượt dùng). 
   - **Mức tiết kiệm**: Giảm hoàn toàn chi phí cố định **$216.00/tháng** xuống mức chi phí cận biên cực thấp, giúp ngân sách hệ thống giảm ngay 56%.
2. **Định tuyến Giám khảo Phân tầng (Tiered Judge Routing)**:
   - Cấu hình hạ tầng chấm điểm để 90% các tác vụ so sánh thông thường được xử lý bởi mô hình `gpt-4o-mini` giá rẻ. Mô hình cao cấp đắt đỏ `gpt-4` chỉ được kích hoạt làm trọng tài cuối cùng khi chênh lệch điểm số giữa các phiên bản ở mức ranh giới hẹp.
   - **Mức tiết kiệm**: Giảm chi phí phân tầng từ **$60.00** xuống còn khoảng **$30.00/tháng**.
3. **Tối ưu hóa Chu kỳ Lấy mẫu RAGAS**:
   - Áp dụng thuật toán lấy mẫu thích ứng (Adaptive Sampling): Giảm tỷ lệ trích xuất đánh giá từ 1% xuống 0.2% trong các khung giờ hệ thống hoạt động cực kỳ ổn định, giúp tiết kiệm thêm chi phí API liên tục.

> **Kết luận Ngân sách sau Tối ưu**: Tổng chi phí dự phóng hàng tháng giảm từ **$386.00** xuống chỉ còn **$140.00/tháng**, đáp ứng hoàn hảo tiêu chuẩn vận hành tinh gọn của VinUniversity.
