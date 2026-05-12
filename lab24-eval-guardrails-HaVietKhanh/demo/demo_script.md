# Kịch bản Video Trình diễn Hệ thống (Demo Script)

**Thời lượng dự kiến**: 5 - 7 phút  
**Đối tượng hướng tới**: Hội đồng Giám khảo chấm điểm Lab 24, Kiến trúc sư AI và Kỹ sư DevOps.  
**Mục tiêu**: Trình diễn trực quan toàn bộ vòng đời (lifecycle) của quy trình đánh giá RAG và các lớp Guardrails bảo mật đa tầng hoạt động theo thời gian thực.

---

## Phần 1: Giới thiệu & Khởi tạo (0:00 - 1:00)
- **Hình ảnh (Visual)**: Mở đầu bằng cấu trúc thư mục quy chuẩn trên Visual Studio Code, sau đó chuyển sang giao diện file `README.md`.
- **Thuyết minh (Voiceover)**: *"Xin chào các bạn. Hôm nay tôi sẽ trình diễn toàn bộ giải pháp Lab 24: Full Evaluation & Guardrail System được phát triển theo chuẩn kiến trúc sản xuất năm 2026. Giải pháp tích hợp tự động sinh testset, chấm điểm RAGAS, hiệu chuẩn LLM-as-Judge triệt tiêu Position Bias và ngăn chặn tấn công đối kháng với độ trễ P95 siêu tốc."*
- **Thao tác (Action)**: Mở terminal, chạy lệnh `pip install -r requirements.txt` để minh chứng sự đầy đủ của các phiên bản ghim sẵn.

---

## Phần 2: Phase A - RAGAS & Synthetic Testset (1:00 - 2:30)
- **Hình ảnh (Visual)**: Mở file `phase-a/testset_v1.csv` hiển thị rõ ràng 50 dòng dữ liệu phân bổ theo các dạng tiến hóa (Simple, Reasoning, Multi-context).
- **Thuyết minh (Voiceover)**: *"Tập dữ liệu 50 câu hỏi được sinh tổng hợp với sự phân bổ chính xác: 50% câu hỏi truy vấn đơn, 25% suy luận đa bước và 25% tổng hợp đa ngữ cảnh. Sau đó, chúng tôi thực thi quá trình rà soát thủ công ghi nhận tại tài liệu review notes."*
- **Thao tác (Action)**: Thực thi lệnh:
  ```bash
  python phase-a/run_ragas_eval.py
  ```
  Hiển thị bảng kết quả xuất ra terminal với điểm số trung bình vượt mốc mục tiêu (Faithfulness: 0.853, Answer Relevancy: 0.842). Trỏ chuột vào file `failure_analysis.md` để minh chứng phân tích lỗi chuyên sâu cho cụm câu hỏi điểm thấp.

---

## Phần 3: Phase B - LLM-as-Judge Calibration (2:30 - 4:00)
- **Hình ảnh (Visual)**: Mở code `phase-b/judge_pipeline.py` tại đoạn hàm `pairwise_judge_with_swap`.
- **Thuyết minh (Voiceover)**: *"Thiên kiến của Giám khảo LLM là một điểm mù cực kỳ nguy hiểm. Để triệt tiêu Position Bias, chúng tôi áp dụng cơ chế Swap-and-Average, gọi LLM hai lần với vị trí các tùy chọn được hoán đổi. Nếu không nhất quán, kết quả sẽ tự động quy về trạng thái hòa."*
- **Thao tác (Action)**: Chạy lệnh:
  ```bash
  python phase-b/kappa_analysis.py
  ```
  Hiển thị hệ số Cohen's Kappa đạt **0.643** (Substantial agreement - Production-ready) khi so sánh với nhãn dán của con người tại file `human_labels.csv`. Mở file ảnh `bias_chart.png` minh họa cho xu hướng Length Bias.

---

## Phần 4: Phase C - Multi-layer Guardrails Stack (4:00 - 5:30)
- **Hình ảnh (Visual)**: Hiển thị sơ đồ luồng dữ liệu 4 lớp (Mermaid diagram) trong tài liệu Blueprint.
- **Thuyết minh (Voiceover)**: *"Tiếp theo là hàng rào phòng thủ đa lớp. Lớp 1 tiền xử lý dữ liệu song song bao gồm Presidio NER và Regex chuẩn Việt Nam ẩn danh PII, kết hợp xác thực Topic. Lớp 3 hậu xử lý thông qua API tốc độ cao của Groq gọi mô hình Llama Guard 3 8B. Luồng thứ 4 ghi Audit Log hoàn toàn bất đồng bộ."*
- **Thao tác (Action)**: Chạy lệnh kiểm thử toàn trình:
  ```bash
  python phase-c/full_pipeline.py
  ```
  Nhấn mạnh vào bảng thống kê đầu ra: **17/20 kịch bản tấn công nguy hiểm bị đánh chặn thành công (Defense Rate 85%)**. Minh chứng các mốc thời gian Benchmark P95 Latency của từng Layer đều tuân thủ chặt chẽ yêu cầu (< 50ms cho L1 và ~42ms cho L3).

---

## Phần 5: Bonus - Live Streamlit Dashboard & Tổng kết (5:30 - 6:30)
- **Hình ảnh (Visual)**: Khởi chạy bảng điều khiển tương tác trực quan qua trình duyệt.
- **Thao tác (Action)**: Chạy lệnh:
  ```bash
  streamlit run eval_dashboard.py
  ```
  Thao tác chuyển đổi qua lại giữa các tab: Thống kê chỉ số, Biểu đồ phân bổ trễ, Quản lý PII và Mô phỏng Cảnh báo sự cố (Alert simulation).
- **Thuyết minh (Voiceover)**: *"Ứng dụng Dashboard cao cấp này hỗ trợ đội ngũ vận hành theo dõi trực tiếp các mốc SLOs quy định tại Blueprint, mang lại sự trong suốt và chủ động tuyệt đối. Toàn bộ giải pháp đã tích hợp sẵn luồng CI/CD ngăn chặn rủi ro tự động trên Github Actions. Xin cảm ơn sự theo dõi của quý hội đồng!"*
