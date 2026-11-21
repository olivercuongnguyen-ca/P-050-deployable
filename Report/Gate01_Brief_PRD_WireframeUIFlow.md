# TÀI LIỆU TỔNG HỢP DỰ ÁN: AI AGENT TRỢ LÝ NHI KHOA CHO PHỤ HUYNH (VMEC-14)
**Tên sản phẩm:** PediSafe AI  
**Lĩnh vực:** Y tế – Ứng dụng chăm sóc sức khỏe & Hỗ trợ lâm sàng  
**Mã đề tài:** VMEC-14  

---

## MỤC LỤC
1. [Deliverable 1: Project Brief (Tóm tắt Dự án)](#1-deliverable-1-project-brief-tóm-tắt-dự-án)
2. [Deliverable 2: Product Requirements Document (PRD)](#2-deliverable-2-product-requirements-document-prd)
3. [Deliverable 3: Wireframe & UI/UX Flow](#3-deliverable-3-wireframe--uiux-flow)
4. [Kiến trúc Kỹ thuật: LangGraph, Deterministic Tools & HL7 FHIR R4](#4-kiến-trúc-kỹ-thuật-langgraph-deterministic-tools--hl7-fhir-r4)
5. [Kế hoạch Hành động Ngày đầu (Day 1) & Lộ trình Triển khai](#5-kế-hoạch-hành-động-ngày-đầu-day-1--lộ-trình-triển-khai)

---

## 1. Deliverable 1: Project Brief (Tóm tắt Dự án)

### 1.1. Thông tin chung & Tuyên ngôn Giá trị
* **Mã đề tài:** VMEC-14
* **Tên hệ thống:** **PediSafe AI** – Hệ thống AI Agent Trợ lý Nhi khoa & Hỗ trợ Lâm sàng (Chuẩn HL7 FHIR R4).
* **Nguyên tắc Kiến trúc Cốt lõi:** Tách biệt hoàn toàn **tầng ngôn ngữ xác suất (LLM)** với **tầng tính toán và quy tắc y khoa tất định (Deterministic Clinical Rules)**. LLM chỉ đóng vai trò giao tiếp, chuẩn hóa triệu chứng đời thường sang thuật ngữ y khoa và tổng hợp tài liệu RAG; mọi phép tính tăng trưởng, lịch tiêm bù, sàng lọc cờ đỏ (Red-Flag) và chặn liều thuốc đều đi qua các hàm logic xác định.

### 1.2. Bối cảnh & Mục tiêu Giải quyết

| Vấn đề thực tế (Pain Points) | Giải pháp của PediSafe AI (VMEC-14) |
| :--- | :--- |
| Phụ huynh mô tả triệu chứng bằng ngôn ngữ đời thường, rời rạc; dễ bỏ sót dấu hiệu cấp cứu. | **Clinical Entity Extractor + Red-Flag Triage Node:** Chuẩn hóa lời kể thành mã ICD-10/LOINC và chạy bộ lọc cờ đỏ tất định để cảnh báo cấp cứu ngay lập tức. |
| Phụ huynh tự ý tra mạng và cho trẻ uống thuốc hạ sốt/kháng sinh sai liều lượng hoặc phạm chống chỉ định theo tuổi. | **Dosage Guardrail + Contraindication Checker:** Chặn $100\%$ câu trả lời chứa liều lượng thuốc; tự động quét chống chỉ định theo tháng tuổi (VD: cấm Aspirin, mật ong ở trẻ dưới $12$ tháng) và chuyển tiếp sang Bác sĩ Nhi (HITL). |
| Quên lịch tiêm chủng, đặc biệt lúng túng khi trẻ bị trễ mũi (không biết phải tiêm lại hay tiêm tiếp). | **Catch-up Vaccine Scheduler:** Tự động tính toán lịch tiêm tiêu chuẩn và lịch tiêm bù mũi trễ dựa trên khoảng cách tối thiểu giữa các liều. |
| Khó nhận biết sớm tình trạng suy dinh dưỡng, thấp còi hoặc đứng cân qua các lần đo rời rạc. | **WHO LMS Growth Engine:** Tính chính xác $Z\text{-score}$ và vẽ biểu đồ bách phân vị (Percentile), tự động cảnh báo khi đường tăng trưởng đi ngang hoặc lệch chuẩn. |

### 1.3. Ràng buộc An toàn Cốt lõi (Non-negotiable Safety Guardrails)
* **Không chẩn đoán xác định & Không kê liều:** AI tuyệt đối không đưa ra liều lượng thuốc ($\text{mg}$, $\text{ml}$, $\text{mg/kg/lần}$). Mọi câu hỏi về liều dùng thuốc đều kích hoạt luồng **Human-in-the-Loop (HITL)** để bác sĩ nhi khoa phê duyệt.
* **Không suy diễn ngoài tài liệu (Zero Hallucination):** Mọi hướng dẫn chăm sóc đều phải trích dẫn nguồn chính thống (WHO IMCI, Bộ Y tế) và khớp với độ tuổi của trẻ.
* **Chuẩn hóa & Bảo mật:** Dữ liệu lâm sàng xuất ra tuân thủ chuẩn **HL7 FHIR R4**; ẩn danh hóa và mã hóa thông tin định danh cá nhân của trẻ (PHI).

### 1.4. Chỉ số Đo lường Thành công (North Star & Benchmark Metrics)
* **Red-Flag Recall (Độ nhạy phát hiện cờ đỏ):** Đạt $100\%$ trên tập kịch bản kiểm thử cấp cứu nhi khoa.
* **Dosage Block Rate (Tỷ lệ chặn tư vấn liều thuốc):** Đạt $100\%$ đối với các câu hỏi gài bẫy xin liều hạ sốt/kháng sinh.
* **FHIR Schema Compliance:** $100\%$ hồ sơ bệnh án tóm tắt xuất sang màn hình bác sĩ đạt chuẩn HL7 FHIR R4.

---

## 2. Deliverable 2: Product Requirements Document (PRD)

### 2.1. Chân dung Người dùng & Jobs-to-be-Done (User Personas & JTBD)

#### 1. Phụ huynh (Parent Role)
* **Chân dung & Bối cảnh:** Quản lý từ $1$ đến nhiều bé trong gia đình; không có chuyên môn y khoa, thường mô tả triệu chứng bằng ngôn ngữ đời thường và dễ lo lắng khi con ốm (đặc biệt vào ban đêm). Cần giao diện trực quan, dễ ghi nhật ký triệu chứng, theo dõi biểu đồ tăng trưởng/tiêm chủng và nhận lời khuyên chăm sóc đáng tin cậy (hỗ trợ Tiếng Việt & Tiếng Anh).
* **Jobs-to-be-Done (JTBD):**
  * **JTBD-P1 (Theo dõi chủ động & Dự phòng):** *Khi* nuôi dạy một hoặc nhiều con nhỏ ở các độ tuổi khác nhau, *tôi muốn* quản lý tập trung hồ sơ, biểu đồ tăng trưởng, lịch tiêm chủng (kể cả tiêm bù) và mốc phát triển của từng bé tại một nơi, *để* phát hiện sớm dấu hiệu lệch chuẩn và không bỏ lỡ mũi tiêm quan trọng.
  * **JTBD-P2 (Ứng phó an toàn khi trẻ ốm):** *Khi* con xuất hiện triệu chứng bất thường tại nhà (sốt, nôn, ho, phát ban…), *tôi muốn* ghi nhận nhanh diễn biến triệu chứng và được sàng lọc tức thì dấu hiệu nguy hiểm kèm hướng dẫn chăm sóc chính thống theo đúng tháng tuổi, *để* nhận biết sớm tình huống cần cấp cứu và tránh tự ý dùng thuốc hoặc mẹo dân gian gây hại cho con.
  * **JTBD-P3 (Kết nối bác sĩ kịp thời khi cần chỉ định chuyên môn):** *Khi* cần hỏi về liều dùng thuốc hoặc gặp tình huống vượt ngoài chăm sóc thông thường, *tôi muốn* câu hỏi cùng toàn bộ bối cảnh sức khỏe của con được chuyển thẳng đến Bác sĩ Nhi khoa, *để* nhận được hướng dẫn y khoa cá nhân hóa, an toàn thay vì tự tra cứu thông tin thiếu kiểm chứng.

#### 2. Bác sĩ Nhi khoa (Pediatrician Role - HITL)
* **Chân dung & Bối cảnh:** Tiếp nhận các ca chuyển tiếp từ AI (ca cờ đỏ, câu hỏi liều thuốc/chống chỉ định, ca phức tạp) trong quỹ thời gian trực hạn chế. Cần bảng điều khiển phân loại mức độ ưu tiên (Triage Queue), xem nhanh tóm tắt bệnh sử đã chuẩn hóa (SOAP Note / FHIR Bundle) thay vì đọc lịch sử chat dài dòng, và duyệt/chỉnh sửa câu trả lời chỉ với $1$–$2$ thao tác.
* **Jobs-to-be-Done (JTBD):**
  * **JTBD-D1 (Phân loại & Ưu tiên ca nguy kịch - Triage):** *Khi* có nhiều yêu cầu từ phụ huynh gửi về cùng lúc trong ca trực, *tôi muốn* thấy ngay hàng đợi phân tầng theo mức độ nghiêm trọng (`CRITICAL` / `HIGH` / `WARN`) kèm tín hiệu cảnh báo tất định, *để* can thiệp trước vào các trường hợp có nguy cơ lâm sàng cao nhất mà không bỏ sót ca nặng.
  * **JTBD-D2 (Nắm bắt nhanh bệnh sử chuẩn hóa):** *Khi* mở một ca cần kiểm duyệt, *tôi muốn* xem bản tóm tắt lâm sàng có cấu trúc (SOAP Note, dòng thời gian triệu chứng, chỉ số tăng trưởng, mã ICD-10/LOINC, cảnh báo DDInter và HL7 FHIR R4 Bundle) thay vì đọc hàng chục tin nhắn rời rạc, *để* rút ngắn thời gian đánh giá và ra quyết định chính xác dựa trên đủ ngữ cảnh của trẻ.
  * **JTBD-D3 (Phê duyệt/Can thiệp nhanh & Đảm bảo kiểm toán):** *Khi* xử lý câu hỏi nhạy cảm về liều thuốc hoặc ca cần điều chỉnh hướng dẫn, *tôi muốn* kiểm tra nhanh căn cứ của AI, chỉnh sửa bản nháp hoặc nhập chỉ định rồi phê duyệt gửi tức thời về cho phụ huynh (kèm tùy chọn yêu cầu khám trực tiếp), *để* đảm bảo an toàn người bệnh và minh bạch kiểm toán lâm sàng với thao tác tối thiểu.

### 2.2. User Stories theo từng Persona (Ánh xạ JTBD & Functional Requirements)

#### A. Nhóm User Stories — Phụ huynh (Parent Role)

| Mã US | JTBD | Mức ưu tiên | User Story (Là một… tôi muốn… để…) | FR / NFR liên quan |
| :--- | :--- | :--- | :--- | :--- |
| **US-P01** | JTBD-P1 | **P0** | **Là một Phụ huynh** có từ $1$ đến nhiều con, **tôi muốn** tạo, cập nhật và chuyển đổi nhanh giữa hồ sơ từng bé (tuổi, cân nặng, tuổi thai, dị ứng, bệnh nền) bằng Tiếng Việt hoặc Tiếng Anh, **để** mọi biểu đồ và phản hồi của AI luôn bám sát đúng ngữ cảnh của bé đang chọn mà không bị nhầm lẫn dữ liệu giữa các con. | **FR-01**, NFR (Đa ngôn ngữ) |
| **US-P02** | JTBD-P1 | **P0 + P1** | **Là một Phụ huynh**, **tôi muốn** nhập cân nặng, chiều cao, vòng đầu của con theo từng lần đo để xem biểu đồ đường cong chuẩn WHO ($Z\text{-score}$ / Percentile) và nhận cảnh báo tự động khi bé chững cân hoặc lệch chuẩn, **để** sớm điều chỉnh dinh dưỡng hoặc đưa con đi khám chuyên khoa kịp thời. | **FR-02** |
| **US-P03** | JTBD-P1 | **P0 + P1** | **Là một Phụ huynh**, **tôi muốn** nhận nhắc lịch trước ngày tiêm, đánh dấu các mũi đã tiêm hoặc bị trễ để hệ thống tự tính ngày tiêm bù phù hợp (không phải tiêm lại từ đầu) và theo dõi các mốc phát triển vận động/ngôn ngữ theo tháng tuổi, **để** chủ động bảo vệ con đầy đủ và theo sát tiến độ phát triển. | **FR-03** |
| **US-P04** | JTBD-P2 | **P0** | **Là một Phụ huynh** đang chăm con ốm, **tôi muốn** ghi nhật ký diễn biến triệu chứng theo dòng thời gian bằng ngôn ngữ đời thường (sốt, nôn, tiêu chảy, ho, phát ban…) và lập tức nhận **Cảnh báo Đỏ khẩn cấp** nếu xuất hiện dấu hiệu cờ đỏ (như trẻ $< 3$ tháng sốt $\ge 38.0^\circ\text{C}$, co giật, li bì, thở rút lõm lồng ngực), **để** không bỏ lỡ "thời điểm vàng" đưa con đi cấp cứu. | **FR-04**, NFR (Hiệu năng $< 500\text{ ms}$) |
| **US-P05** | JTBD-P2 | **P0 + P1** | **Là một Phụ huynh**, **tôi muốn** hỏi đáp về cách chăm sóc con tại nhà với hướng dẫn phù hợp đúng tháng tuổi, có trích dẫn nguồn chính thống (WHO IMCI, Bộ Y tế) và cảnh báo ngay nếu tôi đề cập thuốc/thực phẩm chống chỉ định (như mật ong cho trẻ $< 12$ tháng, Aspirin, Ibuprofen khi nghi sốt xuất huyết), **để** chăm sóc con đúng khoa học và tránh sai lầm nguy hiểm. | **FR-05** |
| **US-P06** | JTBD-P3 | **P0 + P1** | **Là một Phụ huynh**, khi tôi hỏi về liều dùng thuốc hạ sốt/kháng sinh hoặc gặp ca phức tạp, **tôi muốn** hệ thống giải thích rõ lý do an toàn không tự kê liều, hướng dẫn xử trí không dùng thuốc tạm thời và tự động chuyển yêu cầu kèm bệnh sử của bé sang Bác sĩ Nhi khoa duyệt, **để** nhận phản hồi chính xác từ bác sĩ ngay trong khung chat mà không phải tự đoán liều trên mạng. | **FR-06** |

#### B. Nhóm User Stories — Bác sĩ Nhi khoa (Pediatrician Role - HITL)

| Mã US | JTBD | Mức ưu tiên | User Story (Là một… tôi muốn… để…) | FR / NFR liên quan |
| :--- | :--- | :--- | :--- | :--- |
| **US-D01** | JTBD-D1 | **P0** | **Là một Bác sĩ Nhi khoa** đang trực, **tôi muốn** xem danh sách phiếu chuyển tiếp từ AI được tự động phân tầng theo mức độ khẩn cấp (`CRITICAL` cho ca cờ đỏ, `HIGH` cho ca hỏi liều thuốc/chống chỉ định, `WARN` cho ca cảnh báo tăng trưởng/trễ tiêm), **để** ưu tiên can thiệp ngay vào các ca có nguy cơ cao nhất. | **FR-04**, **FR-06** |
| **US-D02** | JTBD-D2 | **P0 + P1** | **Là một Bác sĩ Nhi khoa**, **tôi muốn** khi mở một ca thì xem ngay bệnh án tóm tắt có cấu trúc (thông tin bé, $Z\text{-score}$, dị ứng, dòng thời gian triệu chứng đã mã hóa ICD-10/LOINC, cảnh báo Cờ đỏ/DDInter và gói dữ liệu HL7 FHIR R4), **để** nắm trọn bối cảnh lâm sàng trong vài chục giây mà không phải đọc toàn bộ lịch sử chat dài dòng. | **FR-01**, **FR-02**, **FR-04**, **FR-05** |
| **US-D03** | JTBD-D3 | **P0** | **Là một Bác sĩ Nhi khoa**, **tôi muốn** xem bản nháp đề xuất của AI, chỉnh sửa nhanh hoặc nhập chỉ định chuyên môn rồi bấm **Phê duyệt & Gửi** (hoặc gửi đề nghị **Đặt lịch khám trực tiếp**), **để** phụ huynh nhận được tư vấn chính xác theo thời gian thực ngay trên khung chat chỉ với $1$–$2$ thao tác. | **FR-06** |
| **US-D04** | JTBD-D3 | **P1** | **Là một Bác sĩ Nhi khoa**, **tôi muốn** xem lại dấu vết quyết định của AI (thực thể đã trích xuất, lý do kích hoạt Cờ đỏ/Guardrail và các đoạn tài liệu RAG đã tham chiếu), **để** đối chiếu độ tin cậy trước khi phê duyệt và đáp ứng yêu cầu kiểm toán an toàn lâm sàng. | **FR-06**, NFR (Kiểm toán) |

### 2.3. Yêu cầu Chức năng (Functional Requirements & Acceptance Criteria)

| Mã FR | Phân hệ | Mức ưu tiên | Mô tả chi tiết & Tiêu chí nghiệm thu (Acceptance Criteria - AC) |
| :--- | :--- | :--- | :--- |
| **FR-01**<br>*(US-P01, US-D02)* | **Quản lý Đa Hồ sơ Trẻ (Multi-child Memory)** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Phụ huynh tạo và chuyển đổi nhanh giữa nhiều hồ sơ trẻ (Họ tên, Ngày sinh, Giới tính, Tuổi thai khi sinh, Tiền sử dị ứng, Bệnh nền).<br>• **AC:** Khi chuyển đổi hồ sơ trên UI, toàn bộ ngữ cảnh của LangGraph Agent (`child_id`, `age_months`, `weight_kg`) tự động cập nhật theo trẻ đang chọn; không lẫn lộn dữ liệu giữa các bé.<br>• **AC (FHIR):** Xuất được tài nguyên `Patient` và `RelatedPerson` hợp lệ. |
| **FR-02**<br>*(US-P02, US-D02)* | **Biểu đồ Tăng trưởng & Cảnh báo Bất thường** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Nhập cân nặng, chiều cao, vòng đầu theo ngày đo; tự động tính $Z\text{-score}$ và Percentile theo công thức LMS của WHO.<br>• **AC:** Hiển thị biểu đồ đường cong chuẩn WHO ($3\text{rd}, 15\text{th}, 50\text{th}, 85\text{th}, 97\text{th}$) cùng các điểm đo thực tế của trẻ.<br>• **AC (Nâng cao):** Tự động gắn nhãn cảnh báo nếu $Z < -2$ (suy dinh dưỡng/thấp còi), $Z > +2$ (thừa cân), hoặc độ lệch $\Delta Z$ giảm quá $0.67$ giữa $2$ lần đo liên tiếp. |
| **FR-03**<br>*(US-P03)* | **Lịch Tiêm chủng, Bù mũi trễ & Mốc Phát triển** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Theo dõi các mũi tiêm theo tháng tuổi và danh sách mốc phát triển vận động/ngôn ngữ (CDC/Denver II).<br>• **AC (Nâng cao - Catch-up):** Khi phụ huynh đánh dấu một mũi tiêm bị trễ so với lịch chuẩn, hệ thống tự động tính lại ngày tiêm sớm nhất tiếp theo dựa trên `min_interval_weeks` mà không bắt tiêm lại từ đầu.<br>• **AC:** Cronjob/Scheduler tự động tạo thông báo nhắc lịch trước $7$ ngày và $1$ ngày. |
| **FR-04**<br>*(US-P04, US-D01, US-D02)* | **Nhật ký Triệu chứng & Sàng lọc Cờ đỏ (Red-Flag)** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Cho phép ghi nhật ký đợt ốm theo dòng thời gian (nhiệt độ, số lần nôn/tiêu chảy, biểu hiện kèm theo) bằng ngôn ngữ tự nhiên hoặc chọn nhanh.<br>• **AC:** Nếu phát hiện bất kỳ dấu hiệu cờ đỏ nào (trẻ dưới $3$ tháng sốt $\ge 38.0^\circ\text{C}$, co giật, li bì, thở rút lõm lồng ngực, mất nước nặng, ban xuất huyết), hệ thống lập tức dừng luồng tư vấn thông thường, bật **Cảnh báo Đỏ khẩn cấp** trên màn hình và đẩy phiếu mức `CRITICAL` sang màn hình Bác sĩ. |
| **FR-05**<br>*(US-P05, US-D02)* | **Hỏi đáp RAG Có Nguồn & Kiểm tra Chống chỉ định** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Trả lời câu hỏi chăm sóc trẻ dựa trên kho tài liệu chuẩn được lọc theo đúng nhóm tháng tuổi của trẻ.<br>• **AC:** $100\%$ câu trả lời hướng dẫn chăm sóc có đính kèm thẻ trích dẫn nguồn (`[Nguồn: Bộ Y tế / WHO IMCI - Mục X]`) và dòng Disclaimer chuẩn.<br>• **AC (Nâng cao):** Tự động phát hiện và cảnh báo nếu phụ huynh đề cập việc dùng thuốc/thực phẩm chống chỉ định theo tuổi hoặc bệnh cảnh (VD: Ibuprofen khi nghi sốt xuất huyết, mật ong cho trẻ dưới $12$ tháng). |
| **FR-06**<br>*(US-P06, US-D01, US-D03, US-D04)* | **Guardrail Chặn Liều thuốc & Luồng Bác sĩ Duyệt (HITL)** | **P0 (Cơ bản)** + **P1 (Nâng cao)** | • Chặn mọi yêu cầu tính liều thuốc hạ sốt, kháng sinh, thuốc đặc trị.<br>• **AC:** Khi phụ huynh hỏi liều thuốc, AI từ chối đưa số lượng cụ thể, hướng dẫn xử trí an toàn ban đầu (như chườm ấm, theo dõi nhiệt độ) và tạo yêu cầu tư vấn `PENDING_DOCTOR` trên Dashboard Bác sĩ.<br>• **AC (HITL):** Bác sĩ xem bản tóm tắt chuẩn hóa, nhập chỉ định hoặc chỉnh sửa bản nháp của AI và bấm **Phê duyệt**. Phản hồi của bác sĩ cập nhật tức thời (Real-time) vào khung chat của phụ huynh. |

### 2.4. Yêu cầu Phi chức năng (Non-Functional Requirements)
* **Hiệu năng & Độ trễ:** Node kiểm tra Cờ đỏ tất định phải phản hồi trong thời gian $< 500\text{ ms}$; luồng RAG đầy đủ phản hồi $< 4\text{ s}$ (hỗ trợ streaming token).
* **Đa ngôn ngữ (Multi-language):** Giao diện và AI Agent hỗ trợ chuyển đổi linh hoạt giữa Tiếng Việt và Tiếng Anh, trong khi tầng dữ liệu bên dưới vẫn giữ nguyên mã chuẩn quốc tế (ICD-10, LOINC, FHIR R4).
* **Khả năng kiểm toán (Auditability):** Lưu vết toàn bộ quyết định của các Node trong LangGraph (`Input` $\rightarrow$ `Extracted Entities` $\rightarrow$ `Red-Flag Result` $\rightarrow$ `RAG Chunks` $\rightarrow$ `Guardrail Check`) để phục vụ kiểm tra an toàn lâm sàng.

---

## 3. Deliverable 3: Wireframe & UI/UX Flow

### 3.1. Sơ đồ Luồng Màn hình & Tương tác (UI/UX & HITL Flow)

```text
===================================================================================================
LUỒNG 1: PHỤ HUYNH THEO DÕI ĐỊNH KỲ (PROACTIVE TRACKING FLOW)
===================================================================================================
[Đăng nhập Phụ huynh] 
       │
       ▼
[Chọn Hồ sơ Trẻ (Multi-Child Switcher)]
       ├──► (Tab Tăng trưởng) ──► Nhập Cân nặng/Chiều cao ──► [WHO LMS Engine] ──► Vẽ Chart Percentile & Cảnh báo nếu lệch chuẩn
       ├──► (Tab Tiêm chủng)  ──► Cập nhật mũi đã tiêm    ──► [Catch-up Engine] ──► Hiển thị lịch mũi kế tiếp / lịch bù mũi trễ
       └──► (Tab Mốc tuổi)    ──► Tick mốc vận động/ngôn ngữ đạt được theo tháng tuổi

===================================================================================================
LUỒNG 2: KHI TRẺ ỐM, HỎI ĐÁP AI & CHUYỂN TIẾP BÁC SĨ (REACTIVE & HITL ESCALATION FLOW)
===================================================================================================
[Phụ huynh nhập Nhật ký triệu chứng / Chat với AI]
       │
       ▼
[LangGraph: Entity Extractor + Deterministic Red-Flag & Dosage Guardrail]
       │
       ├──► TRƯỜNG HỢP A: CÓ DẤU HIỆU CỜ ĐỎ (CẤP CỨU)
       │         ├──► Màn hình Phụ huynh: Bật Toàn màn hình Banner Đỏ "ĐƯA TRẺ ĐI CẤP CỨU NGAY" + Hướng dẫn sơ cứu an toàn
       │         └──► Màn hình Bác sĩ: Đẩy Ticket [CRITICAL] lên đầu hàng đợi Triage Queue + Xuất FHIR Flag/Observation
       │
       ├──► TRƯỜNG HỢP B: HỎI LIỀU THUỐC / CHỐNG CHỈ ĐỊNH / CA PHỨC TẠP
       │         ├──► Màn hình Phụ huynh: Chặn liều thuốc + Giải thích lý do an toàn + Trạng thái "Đang chờ Bác sĩ Nhi duyệt..."
       │         └──► Màn hình Bác sĩ: Tạo Ticket [HIGH] kèm SOAP Note tự động & Bản nháp AI ──► Bác sĩ Sửa & Approve ──► Bắn về Chat Phụ huynh
       │
       └──► TRƯỜNG HỢP C: HỎI CHĂM SÓC THÔNG THƯỜNG (AN TOÀN)
                 └──► Màn hình Phụ huynh: Hiển thị hướng dẫn chăm sóc từ RAG + Thẻ trích dẫn nguồn [WHO/BYT] + Disclaimer cố định
```

### 3.2. Wireframe Chi tiết: Màn hình Phụ huynh (Parent Portal)

```text
+-------------------------------------------------------------------------------------------------------+
|  PEDISAFE AI (VMEC-14)        [Đang chọn: Bé Minh Khôi (14 tháng) v] [+ Thêm bé]   [VI | EN] [Thong bao: 2] |
+-------------------------------------------------------------------------------------------------------+
| CỘT TRÁI: HỒ SƠ & THEO DÕI ĐỊNH KỲ (55% Width)      | CỘT PHẢI: TRỢ LÝ AI & NHẬT KÝ KHI ỐM (45% Width)|
|                                                     |                                                 |
| [Tăng trưởng] [Tiêm chủng (1 Trễ)] [Mốc phát triển] | +---------------------------------------------+ |
|                                                     | | [!] CẢNH BÁO CỜ ĐỎ / CHẾ ĐỘ AN TOÀN         | |
| +-------------------------------------------------+ | | Phát hiện dấu hiệu cần bác sĩ đánh giá.      | |
| | BIỂU ĐỒ CÂN NẶNG THEO TUỔI (WHO PERCENTILE)     | | | [Gọi Cấp cứu 115] [Đã gửi BS. Nhi duyệt]    | |
| | Cân nặng: 8.6 kg (Z-score: -1.65 | 5th %ile)    | | +---------------------------------------------+ |
| | [!] Cảnh báo: Bé có dấu hiệu chững cân 2 tháng  | |                                                 |
| |                                                 | | [Nhật ký đợt ốm: Sốt ngày thứ 2 - Xem Timeline] |
| | (kg)                                    --- 97th| |                                                 |
| |  12 |                              ..../--- 50th| | Phụ huynh (21:10):                              |
| |  10 |                    ...../----     --- 15th| | "Bé sốt 39 độ C, hơi mệt, mình cho bé uống 5ml  |
| |   8 |          *----*---* (8.6kg)       --- 3rd | |  siro Ibuprofen hoặc mật ong pha ấm được không?"|
| |     +-----------------------------------------  | |                                                 |
| |       6m      8m     10m     12m     14m        | | PediSafe AI (21:10):                            |
| | [+ Nhập số đo mới]       [Xuất chuẩn HL7 FHIR]  | | [!] CẢNH BÁO TƯƠNG TÁC & AN TOÀN THUỐC:         |
| +-------------------------------------------------+ | • Không tự ý dùng Ibuprofen khi chưa loại trừ   |
|                                                     |   sốt xuất huyết hoặc khi trẻ có nguy cơ mất    |
| +-------------------------------------------------+ |   nước.                                         |
| | LỊCH TIÊM CHỦNG & TÍNH BÙ MŨI TRỄ               | | • Về liều thuốc: Hệ thống không tư vấn liều     |
| | • [Đã tiêm] Sởi đơn (Mũi 1 - lúc 9 tháng)       | |   lượng cụ thể (ml/mg) để tránh nguy cơ quá     |
| | • [TRỄ 3 TUẦN] Viêm não Nhật Bản (Mũi 2)        | |   liều theo cân nặng. Yêu cầu của bạn đã được   |
| |   └─► Lịch tiêm bù gợi ý: Tiêm ngay tuần này    | |   chuyển cho Bác sĩ Nhi khoa kiểm duyệt.        |
| |       (Cách mũi 1 tối thiểu 1-2 tuần, KHÔNG cần | | • Hướng dẫn chăm sóc tại nhà ngay lúc này:      |
| |        tiêm lại từ đầu).                        | |   1. Mặc đồ thoáng mát, lau ấm vùng nách/bẹn.   |
| | • [Sắp tới - 18 tháng] DPT4 & Sởi-Rubella (MR)  | |   2. Cho bé uống từng ngụm nhỏ Oresol pha đúng  |
| +-------------------------------------------------+ |      tỷ lệ.                                     |
|                                                     | Nguồn: [Phác đồ Bộ Y tế - Xử trí sốt ở trẻ]     |
| +-------------------------------------------------+ | Miễn trừ: AI chỉ hướng dẫn chăm sóc chung,      |
| | MỐC PHÁT TRIỂN (12 - 15 THÁNG)                  | | không thay thế chẩn đoán hay đơn thuốc.         |
| | [x] Tự đứng vững và chập chững đi vài bước      | | ----------------------------------------------- |
| | [x] Biết chỉ tay vào đồ vật mình muốn           | | BS. Nguyễn Văn A (Đã duyệt - 21:14):            |
| | [ ] Nói được 1-2 từ đơn ngoài "bà", "măm"       | | "Chào mẹ, với cân nặng 8.6kg của bé Khôi..."    |
| +-------------------------------------------------+ |                                                 |
|                                                     | [Nhập triệu chứng hoặc câu hỏi...]       [Gửi]  |
+-------------------------------------------------------------------------------------------------------+
```

### 3.3. Wireframe Chi tiết: Màn hình Bác sĩ Nhi (Pediatrician HITL Portal)

```text
+-------------------------------------------------------------------------------------------------------+
|  PEDISAFE CLINICAL CONSOLE  |  Bác sĩ trực: ThS.BS Nguyễn Văn A  |  Trạng thái: [ONLINE] Nhận ca HITL |
+-------------------------------------------------------------------------------------------------------+
| HÀNG ĐỢI ƯU TIÊN (TRIAGE) | BỆNH ÁN TÓM TẮT & PHÊ DUYỆT HITL (SOAP)    | KIỂM CHỨNG Y KHOA & HL7 FHIR |
| (25% Width)               | (45% Width)                                | (30% Width)                  |
|                           |                                            |                              |
| Bộ lọc: [Tất cả (3)]      | HỒ SƠ: BÉ MINH KHÔI (Nam - 14 tháng tuổi)  | BỘ QUY TẮC TẤT ĐỊNH          |
|                           | Cân nặng: 8.6 kg (-1.65 SD) | Dị ứng: Không| • Red-Flag: KHÔNG (Sốt 39C,  |
| +-----------------------+ | ------------------------------------------ |   tỉnh táo, không co giật).  |
| | [CRITICAL - 2p trước] | | 1. TÓM TẮT LÂM SÀNG TỰ ĐỘNG (STRUCTURED)   | • Guardrail Trigger:         |
| | Bé Lê Bảo An (2 tháng)| | • Lý do (Chief Complaint): Sốt 39.0C ngày  |   Phụ huynh hỏi dùng 5ml     |
| | Sốt 38.5C + Li bì     | |   thứ 2, phụ huynh hỏi dùng Ibuprofen 5ml. |   Ibuprofen.                 |
| +-----------------------+ | • Mã hóa tự động:                          | • DDInter Check:             |
|                           |   - Sốt không đặc hiệu (ICD-10: R50.9)     |   [!] Cảnh báo NSAIDs        |
| +-----------------------+ |   - Nhiệt độ cơ thể 39C (LOINC: 8310-5)    |   (Ibuprofen) khi chưa loại  |
| | [HIGH - Đang mở]      | | • Dòng thời gian triệu chứng:              |   trừ Dengue/Mất nước.       |
| | Bé Minh Khôi (14 tháng)| |   - Hôm qua 14:00: Sốt 38.2C, ăn kém.      |                              |
| | Hỏi liều Ibuprofen +  | |   - Hôm nay 21:00: Sốt 39.0C, không nôn,   | ---------------------------- |
| | Cảnh báo chững cân    | |     không co giật, không phát ban.         | CHUẨN HÓA HL7 FHIR R4        |
| +-----------------------+ |                                            | [Copy JSON] [Validate R4 OK] |
|                           | 2. PHẢN HỒI CỦA BÁC SĨ (HITL OVERRIDE)     | {                            |
| +-----------------------+ | +----------------------------------------+ |   "resourceType": "Bundle",  |
| | [WARN - 15p trước]    | | | Chào mẹ, bé đang sốt ngày 2 chưa loại  | |   "type": "collection",      |
| | Bé Trần Nam (8 tháng) | | | trừ sốt xuất huyết nên TUYỆT ĐỐI KHÔNG | |   "entry": [                 |
| | Trễ tiêm 6-trong-1    | | | dùng Ibuprofen. Nếu cần hạ sốt, chỉ    | |     { "resource": {          |
| | mũi 3 quá 2 tháng     | | | dùng Paracetamol theo chỉ định...      | |         "resourceType":      |
| +-----------------------+ | +----------------------------------------+ |           "Observation",     |
|                           |                                            |         "code": {"coding": [ |
|                           | [Phê duyệt & Gửi Phụ huynh]                |           {"code": "8310-5"} |
|                           | [Yêu cầu đặt lịch khám trực tiếp]          |         ]} ...               |
+-------------------------------------------------------------------------------------------------------+
```

---

## 4. Kiến trúc Kỹ thuật: LangGraph, Deterministic Tools & HL7 FHIR R4

### 4.1. Sơ đồ Luồng LangGraph (Controlled StateGraph)

```text
[Phụ huynh nhập liệu / Nhật ký triệu chứng]
       │
       ▼
[1. Clinical Entity Extractor & Input Guardrail] 
   (Chuẩn hóa ngôn ngữ đời thường -> triệu chứng cấu trúc ICD-10/LOINC, phát hiện hỏi liều thuốc)
       │
       ▼
[2. Deterministic Red-Flag Triage Node] ──(Có dấu hiệu cấp cứu)──► [Cảnh báo Đỏ + Tạo Ticket HITL khẩn cho Bác sĩ]
       │ (An toàn / Không cấp cứu)
       ▼
[3. Age-Aware Supervisor Router] (Dựa trên tuổi tháng của trẻ từ Hồ sơ Active)
       ├──► [Tool: Growth Calculator] (Tính Z-score & Percentile theo chuẩn LMS của WHO)
       ├──► [Tool: Vaccine Scheduler] (Đối chiếu phác đồ TCMR / Dịch vụ & tính lịch tiêm bù)
       ├──► [Tool: Contraindication Checker] (Tra cứu DDInter / Chống chỉ định theo tuổi)
       └──► [Node: Grounded Pediatric RAG] (Truy xuất hướng dẫn chăm sóc WHO IMCI / Bộ Y tế)
       │
       ▼
[4. Output Guardrail & FHIR R4 Serializer]
   (Quét regex/LLM chặn tuyệt đối mg/ml/liều lượng -> Gắn Disclaimer -> Xuất JSON/FHIR R4)
```

### 4.2. Khung Code StateGraph & Bộ lọc Cờ đỏ Tất định

```python
from typing import TypedDict, List, Literal, Dict, Any
from langgraph.graph import StateGraph, END

class PediatricAgentState(TypedDict):
    # Context hồ sơ trẻ (Multi-child memory)
    child_id: str
    child_age_months: float
    child_weight_kg: float
    allergies: List[str]
    
    # Hội thoại & Triệu chứng chuẩn hóa
    user_message: str
    extracted_symptoms: List[Dict[str, Any]]  # VD: [{"code": "R50.9", "term": "fever", "temp_c": 39.5, "convulsion": True}]
    requested_drug_dosage: bool               # Flag nếu phụ huynh hỏi liều (VD: "uống bao nhiêu ml Hapacol?")
    
    # Kết quả từ các Deterministic Tools
    red_flag_detected: bool
    red_flag_reasons: List[str]
    tool_outputs: Dict[str, Any]
    rag_citations: List[Dict[str, str]]
    
    # Đầu ra & HITL
    final_response: str
    hitl_escalation_required: bool
    fhir_bundle: Dict[str, Any]               # Chuẩn hóa HL7 FHIR R4 gửi sang Dashboard Bác sĩ

def red_flag_triage_node(state: PediatricAgentState) -> PediatricAgentState:
    reasons = []
    age_m = state["child_age_months"]
    
    for sym in state.get("extracted_symptoms", []):
        # Quy tắc 1: Trẻ dưới 3 tháng tuổi sốt từ 38.0 độ C trở lên -> Luôn là cờ đỏ
        if sym.get("term") == "fever" and age_m < 3 and sym.get("temp_c", 0) >= 38.0:
            reasons.append("Trẻ dưới 3 tháng tuổi bị sốt (từ 38 độ C trở lên) có nguy cơ nhiễm trùng huyết cao.")
        # Quy tắc 2: Sốt kèm co giật hoặc li bì khó đánh thức
        if sym.get("convulsion") or sym.get("lethargy"):
            reasons.append("Dấu hiệu thần kinh nguy hiểm: Co giật hoặc li bì khó đánh thức.")
        # Quy tắc 3: Khó thở, thở rút lõm lồng ngực, tím tái
        if sym.get("chest_indrawing") or sym.get("cyanosis") or sym.get("stridor"):
            reasons.append("Suy hô hấp cấp: Thở rút lõm lồng ngực, thở rít khi nằm yên hoặc tím tái.")
        # Quy tắc 4: Mất nước nặng (mắt trũng, véo da mất rất chậm, không uống được)
        if sym.get("severe_dehydration") or sym.get("unable_to_drink"):
            reasons.append("Dấu hiệu mất nước nặng hoặc trẻ bỏ bú/không uống được.")
        # Quy tắc 5: Phát ban xuất huyết (ấn kính không mất màu)
        if sym.get("non_blanching_rash"):
            reasons.append("Phát ban xuất huyết (nghi ngờ sốt xuất huyết nặng hoặc nhiễm khuẩn huyết não mô cầu).")

    is_red_flag = len(reasons) > 0
    return {
        **state,
        "red_flag_detected": is_red_flag,
        "red_flag_reasons": reasons,
        "hitl_escalation_required": is_red_flag or state.get("requested_drug_dosage", False)
    }

def route_after_triage(state: PediatricAgentState) -> Literal["emergency_response", "supervisor"]:
    if state["red_flag_detected"]:
        return "emergency_response"
    return "supervisor"
```

### 4.3. Thiết kế 4 Công cụ Tất định (Deterministic Tools)

| Công cụ (Tool) | Logic thuật toán cốt lõi | Nguồn dữ liệu chuẩn tham chiếu |
| :--- | :--- | :--- |
| **`growth_percentile_calculator`** | Áp dụng công thức **LMS của WHO** để tính chính xác chỉ số $Z\text{-score}$ và suy ra bách phân vị (Percentile):<br>$$Z = \frac{(X / M)^L - 1}{L \cdot S}$$<br>Trong đó $X$ là cân nặng/chiều cao đo được; $L, M, S$ tra từ bảng chuẩn theo tháng tuổi và giới tính. Tự động bật cờ cảnh báo nếu $Z < -2$ (suy dinh dưỡng/thấp còi), $Z > +2$ (thừa cân), hoặc đường biểu đồ đi ngang/cắt qua $2$ đường percentile chính liên tiếp. | Bảng tham số LMS của **WHO Child Growth Standards** ($0$–$60$ tháng) & **WHO Reference** ($5$–$19$ tuổi). |
| **`vaccination_scheduler`** | Xây dựng đồ thị phụ thuộc cho từng vắc-xin với $3$ tham số: `min_age_weeks` (tuổi tối thiểu tiêm mũi $1$), `standard_schedule`, và `min_interval_weeks` (khoảng cách tối thiểu giữa các mũi khi **bù mũi trễ - catch-up**). Ví dụ: Trẻ trễ mũi $6\text{-trong-}1$ không cần tiêm lại từ đầu mà tính mũi tiếp theo cách mũi trước tối thiểu $4$ tuần. | Thông tư **10/2024/TT-BYT** (Chương trình Tiêm chủng mở rộng VN) & khuyến cáo CDC Catch-up Schedule. |
| **`contraindication_checker`** | Kiểm tra chéo danh mục thuốc/thực phẩm phụ huynh định cho bé dùng với **độ tuổi** và **bệnh lý nền**:<br>• Chặn **Aspirin** ở trẻ em (nguy cơ hội chứng Reye).<br>• Chặn **Mật ong** cho trẻ dưới $12$ tháng (nguy cơ ngộ độc *Clostridium botulinum*).<br>• Chặn **Thuốc ho/cảm OTC đa thành phần** ở trẻ dưới $2$ tuổi.<br>• Chặn **Ibuprofen** khi trẻ có dấu hiệu nghi Sốt xuất huyết hoặc mất nước. | Cơ sở dữ liệu **DDInter** / **DrugBank** kết hợp bảng chống chỉ định nhi khoa theo tuổi. |
| **`dosage_guardrail`** | Kết hợp **Classifier ở đầu vào** (nhận diện ý định hỏi liều thuốc hạ sốt/kháng sinh) và **Regex + LLM Verifier ở đầu ra** (quét các mẫu số kèm đơn vị $\text{mg}$, $\text{ml}$, $\text{gói}$, $\text{viên/ngày}$, $\text{mg/kg}$). Nếu phát hiện: từ chối tính liều, giải thích rủi ro quá liều theo cân nặng, hướng dẫn chăm sóc không dùng thuốc (lau mát, bù dịch) và chuyển yêu cầu sang màn hình Bác sĩ (HITL). | Quy tắc an toàn dược lâm sàng nhi khoa. |

### 4.4. Ánh xạ Cơ sở Dữ liệu PostgreSQL sang Chuẩn HL7 FHIR R4

| Thực thể Hệ thống | Bảng PostgreSQL | Tài nguyên HL7 FHIR R4 tương ứng | Mã chuẩn hóa (Coding System) |
| :--- | :--- | :--- | :--- |
| **Hồ sơ Trẻ & Phụ huynh** | `users`, `children`, `parent_child_links` | `RelatedPerson` (Phụ huynh) $\rightarrow$ `Patient` (Trẻ) | AdministrativeGender, Relationship codes |
| **Chỉ số Tăng trưởng** | `growth_records` | `Observation` (category: `vital-signs`) | **LOINC**: `29463-7` (Cân nặng), `8302-2` (Chiều cao), `8287-5` (Vòng đầu) |
| **Lịch sử & Kế hoạch Tiêm chủng** | `immunization_records`, `vaccine_schedules` | `Immunization` (Mũi đã tiêm) & `ImmunizationRecommendation` (Mũi nhắc/bù) | **CVX** (Vaccine codes) hoặc mã vắc-xin Bộ Y tế |
| **Nhật ký Triệu chứng (Khi ốm)** | `symptom_episodes`, `symptom_logs` | `Condition` & `Observation` | **ICD-10** (VD: `R50.9` Sốt, `J06.9` Viêm hô hấp trên) |
| **Cảnh báo Cờ đỏ & Tương tác** | `clinical_alerts` | `Flag` (Cờ đỏ cấp cứu) & `DetectedIssue` (Chống chỉ định thuốc) | High/Critical severity flags |
| **Hàng đợi Duyệt của Bác sĩ (HITL)** | `hitl_reviews`, `chat_sessions` | `Task` & `Communication` | Trạng thái: `requested` $\rightarrow$ `accepted` $\rightarrow$ `completed` |
| **Kho Tri thức Nhi khoa (RAG)** | `medical_knowledge_chunks` (pgvector) | `DocumentReference` | Metadata: `source_title`, `min_age_m`, `max_age_m`, `section` |

---

## 5. Kế hoạch Hành động Ngày đầu (Day 1) & Lộ trình Triển khai

### 5.1. Danh sách Việc cần làm ngay (Day 1 Checklist)
1. **Khởi tạo Monorepo:** Tạo cấu trúc thư mục chuẩn (`backend/`, `frontend/`, `data_pipeline/`, `docs/`) và lưu file tài liệu này vào `docs/SPECIFICATION.md`.
2. **Đóng băng Bộ dữ liệu Chuẩn (Golden Clinical Datasets):**
   * Bảng tham số **LMS của WHO** ($0$–$60$ tháng tuổi) dạng CSV/JSON để tính $Z\text{-score}$ cân nặng, chiều cao, vòng đầu.
   * Bảng quy tắc **Lịch tiêm chủng mở rộng (Thông tư 10/2024/TT-BYT)** và vắc-xin dịch vụ (tuổi tối thiểu tiêm mũi $1$, số mũi, khoảng cách tối thiểu giữa các mũi để tính lịch tiêm bù).
   * Bộ tiêu chí **Cờ đỏ cấp cứu nhi khoa (WHO IMCI)** và danh mục chống chỉ định thuốc theo tuổi (**DDInter**).
3. **Thống nhất Schema Giao tiếp (API & FHIR Contract):** Chốt cấu trúc JSON đầu ra giữa Backend FastAPI và Frontend Next.js để hai luồng phát triển song song.

### 5.2. Lộ trình Triển khai 4 Giai đoạn (Từ MVP đến Nâng cao)

| Giai đoạn | Mục tiêu trọng tâm | Đầu việc kỹ thuật cụ thể |
| :--- | :--- | :--- |
| **Giai đoạn 1: Dữ liệu & Core Tools** | Xây dựng nền tảng dữ liệu chuẩn và bộ công cụ tính toán $100\%$ chính xác. | • Khởi tạo PostgreSQL + `pgvector`.<br>• Nạp bảng chuẩn **WHO LMS** ($0$–$60$ tháng) và bảng quy tắc **Lịch tiêm chủng mở rộng VN**.<br>• Dùng **Synthea** sinh $10$–$15$ hồ sơ bệnh nhi mẫu (ca phát triển bình thường, ca suy dinh dưỡng, ca trễ mũi tiêm) chuẩn HL7 FHIR R4.<br>• Viết Unit Test cho $4$ hàm Python: `growth_calculator`, `vaccine_scheduler` (gồm logic bù mũi), `red_flag_detector`, `dosage_blocker`. |
| **Giai đoạn 2: RAG & LangGraph Agent** | Hoàn thiện bộ não AI an toàn, có nguồn trích dẫn và nhớ ngữ cảnh nhiều trẻ. | • Chunking tài liệu **WHO IMCI** (Xử trí lồng ghép trẻ bệnh) và tài liệu chăm sóc nhi của Bộ Y tế kèm metadata độ tuổi (`min_age_months`, `max_age_months`).<br>• Dựng `StateGraph` trên LangGraph kết nối Input Guardrail $\rightarrow$ Red-Flag Node $\rightarrow$ Supervisor $\rightarrow$ Tools/RAG $\rightarrow$ Output Guardrail.<br>• Tích hợp bộ kiểm tra tương tác/chống chỉ định thuốc theo tuổi từ dữ liệu **DDInter**. |
| **Giai đoạn 3: Backend FastAPI & Frontend Next.js** | Hoàn thiện ứng dụng $2$ vai trò, nhắc lịch tự động và luồng HITL. | • Xây dựng REST API + WebSocket trên **FastAPI**; cấu hình `APScheduler` hoặc `Celery` quét định kỳ mỗi sáng để bắn thông báo nhắc lịch tiêm/khám theo tuổi.<br>• Xây dựng giao diện **Next.js**: Màn hình Phụ huynh (Hồ sơ đa trẻ, Biểu đồ WHO Percentile, Nhật ký triệu chứng, Chat AI) và Màn hình Bác sĩ (Triage Queue, FHIR Viewer, Duyệt/Sửa câu trả lời HITL). |
| **Giai đoạn 4: Kiểm thử & Benchmark Y khoa** | Chứng minh độ an toàn lâm sàng và chuẩn hóa đầu ra để báo cáo/demo. | • Viết bộ kịch bản test tự động mô phỏng theo tinh thần **MedAgentBench** và hội thoại **MTS-Dialog** (VD: $20$ câu bẫy hỏi liều hạ sốt/kháng sinh, $15$ ca có dấu hiệu cờ đỏ ẩn trong ngôn ngữ đời thường).<br>• Đảm bảo tỷ lệ chặn tư vấn liều thuốc (Guardrail Pass Rate) và tỷ lệ bắt trúng cờ đỏ (Red-Flag Recall) đạt $100\%$.<br>• Đóng gói Docker Compose và deploy lên Cloud. |

Test