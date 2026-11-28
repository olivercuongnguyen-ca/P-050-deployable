# Architecture Document — PediSafe AI (VMEC-14)

> Xem sơ đồ chi tiết (System Components, LangGraph Routing, Sequence Data Flow và ER Data Model) tại [docs/architecture_diagram.md](docs/architecture_diagram.md).

## 1. System Overview

**PediSafe AI (VMEC-14)** là hệ thống AI Agent Trợ lý Nhi khoa và Hỗ trợ Lâm sàng 2 vai trò (**Phụ huynh** & **Bác sĩ Nhi khoa - HITL**) tuân thủ chuẩn dữ liệu y tế **HL7 FHIR R4**. Kiến trúc tách biệt tuyệt đối **tầng ngôn ngữ xác suất (LLM)** khỏi **tầng tính toán & quy tắc y khoa tất định (Deterministic Clinical Rules)** để đảm bảo $100\%$ độ nhạy phát hiện cờ đỏ cấp cứu (Red-Flag Recall) và $100\%$ chặn tư vấn liều thuốc (Dosage Block Rate).

## 2. High-Level Component Architecture

```mermaid
flowchart TB
    subgraph Frontend["Presentation Layer (Next.js)"]
        PUI["Parent Web & Mobile Portal<br/>Đa hồ sơ · WHO Chart · Tiêm bù · Chat AI"]
        DUI["Pediatrician HITL Console<br/>Triage Queue · SOAP · HL7 FHIR R4"]
    end

    subgraph Backend["Backend & AI Layer (FastAPI + LangGraph)"]
        API["FastAPI REST & WebSocket Gateway"]
        CRON["APScheduler / Celery<br/>(Nhắc lịch tiêm 7d & 1d)"]
        AGENT["LangGraph Controlled StateGraph<br/>(Guardrail → Red-Flag → Supervisor → HITL)"]
        TOOLS["4 Deterministic Clinical Tools<br/>(WHO LMS · Catch-up · DDInter · Dosage Blocker)"]
        LLM["LLM Service + External Prompts<br/>(OpenAI / Gemini · prompts/*.md)"]
    end

    subgraph Data["Data & Knowledge Layer"]
        PG[("PostgreSQL (PHI Encrypted)")]
        VEC[("pgvector (WHO IMCI · Bộ Y tế · DDInter)")]
        OBS["LangSmith & Clinical Audit Trail"]
    end

    PUI <-->|"REST + WSS/SSE"| API
    DUI <-->|"REST + WSS"| API
    API --> AGENT
    API --> PG
    CRON --> TOOLS
    CRON --> API
    AGENT --> LLM
    AGENT --> TOOLS
    AGENT --> VEC
    TOOLS --> PG
    AGENT -.-> OBS
```

## 3. Components

### 1. Frontend (Next.js — Desktop & Mobile Responsive)
- **Purpose:** Cung cấp 2 cổng giao diện chuyên biệt cho Phụ huynh (Desktop `1440px` + Mobile `390px`) và Bác sĩ Nhi khoa (Clinical Workbench).
- **Key Features:**
  - **Parent Portal:** Multi-child switcher, biểu đồ tăng trưởng chuẩn WHO Percentile, ma trận sổ tiêm & lịch tiêm bù (Catch-up), checklist mốc phát triển CDC/Denver II, nhật ký triệu chứng theo dòng thời gian, chat AI có trích dẫn nguồn, cảnh báo cờ đỏ khẩn cấp `115`, hỗ trợ song ngữ `VI | EN`.
  - **Pediatrician Console:** Triage Queue phân tầng (`CRITICAL` / `HIGH` / `WARN`), bệnh án tóm tắt tự động (SOAP Note + ICD-10/LOINC), chỉnh sửa & phê duyệt bản nháp AI trong 1–2 thao tác, trình xem JSON `HL7 FHIR R4 Bundle`.
- **State Management:** React hooks / Zustand đồng bộ `active_child_id`, WebSocket real-time state cho luồng HITL.

### 2. Backend (FastAPI)
- **Purpose:** Tiếp nhận yêu cầu từ hai cổng giao diện, xác thực vai trò, điều phối LangGraph Agent, phát streaming token và chạy tác vụ nhắc lịch định kỳ.
- **API Design:** RESTful API (Pydantic v2 schema validation) + WebSocket/SSE cho streaming RAG và real-time push HITL/Cờ đỏ.
- **Authentication & Authorization:** JWT theo vai trò (`parent` chỉ truy cập `children` liên kết; `pediatrician` truy cập hàng đợi Triage & HITL).

### 3. AI Agent (LangGraph Controlled StateGraph)
- **Agent Type:** Controlled StateGraph với cơ chế **Defence-in-Depth Guardrails** (Input Guardrail → Deterministic Red-Flag Node → Age-Aware Supervisor → Output Guardrail) và **Human-in-the-Loop (`interrupt()` / `Command(resume=...)`)**.
- **State (`PediatricAgentState`):** Lưu ngữ cảnh hồ sơ trẻ (`child_id`, `child_age_months`, `child_weight_kg`, `allergies`), thực thể trích xuất (`extracted_symptoms`, `requested_drug_dosage`), kết quả sàng lọc (`red_flag_detected`, `red_flag_reasons`), kết quả tool/RAG (`tool_outputs`, `rag_citations`) và đầu ra HITL (`hitl_escalation_required`, `fhir_bundle`).
- **Nodes:**
  1. `input_guardrail_extractor`: Chuẩn hóa lời kể đời thường sang ICD-10/LOINC, phát hiện prompt injection & ý định hỏi liều thuốc.
  2. `red_flag_triage_node`: Bộ luật tất định WHO IMCI phản hồi `< 500 ms` (trẻ `< 3` tháng sốt `≥ 38.0°C`, co giật, li bì, thở rút lõm lồng ngực, mất nước nặng, ban xuất huyết).
  3. `age_aware_supervisor`: Điều phối gọi công cụ tất định hoặc RAG theo đúng nhóm tháng tuổi.
  4. `grounded_rag_node`: Truy xuất tài liệu WHO IMCI / Bộ Y tế lọc cứng theo metadata `min_age_months..max_age_months`.
  5. `human_review_node`: Tạm dừng graph bằng LangGraph Checkpointer khi hỏi liều thuốc/chống chỉ định, tạo ticket `PENDING_DOCTOR` kèm SOAP Note & FHIR Bundle.
  6. `output_guardrail_fhir_node`: Quét regex/verifier chặn 100% đơn vị `mg/ml/mg/kg`, gắn trích dẫn nguồn + Disclaimer cố định, xuất `HL7 FHIR R4 Bundle`.
- **Deterministic Tools:** `growth_percentile_calculator` (WHO LMS), `vaccination_scheduler` (Thông tư 10/2024/TT-BYT + Catch-up), `contraindication_checker` (DDInter), `dosage_guardrail`.

### 4. Database (PostgreSQL)
- **Type:** PostgreSQL (mã hóa dữ liệu định danh cá nhân PHI).
- **Tables & FHIR R4 Mapping:**
  - `users`, `children`, `parent_child_links` → `RelatedPerson` / `Patient`
  - `growth_records` → `Observation` (LOINC `29463-7`, `8302-2`, `8287-5`)
  - `immunization_records`, `vaccine_schedules` → `Immunization` & `ImmunizationRecommendation` (CVX / mã vắc-xin Bộ Y tế)
  - `symptom_episodes`, `symptom_logs` → `Condition` & `Observation` (ICD-10, LOINC `8310-5`)
  - `clinical_alerts` → `Flag` & `DetectedIssue`
  - `hitl_reviews`, `chat_sessions` → `Task` & `Communication`
- **Migrations:** Alembic.

### 5. Vector Store (`pgvector`)
- **Type:** PostgreSQL extension `pgvector` (bảng `medical_knowledge_chunks`, ánh xạ FHIR `DocumentReference`).
- **Metadata Filtering:** Lọc bắt buộc theo `min_age_m`, `max_age_m`, `source_title`, `section` trước khi tính tương đồng ngữ nghĩa để tránh khuyến nghị sai độ tuổi.
- **Purpose:** Grounded RAG từ phác đồ WHO IMCI và Bộ Y tế với 100% trích dẫn nguồn.

## 4. Data Flow

1. **Proactive Tracking Flow:** Phụ huynh chọn hồ sơ bé (`Multi-Child Switcher`) → nhập chỉ số tăng trưởng / mũi tiêm / mốc tuổi → FastAPI gọi trực tiếp hàm tất định (`WHO LMS` / `Catch-up Scheduler`) → lưu PostgreSQL + xuất `HL7 FHIR R4` → trả kết quả & cảnh báo lệch chuẩn/tiêm bù lên giao diện.
2. **Reactive Sick Child & HITL Flow:** Phụ huynh ghi triệu chứng hoặc chat → FastAPI nạp ngữ cảnh hồ sơ trẻ active và gọi `LangGraph StateGraph` → Node 1 chuẩn hóa ICD-10/LOINC → Node 2 chạy bộ lọc Cờ đỏ tất định (`< 500 ms`):
   - **Cờ đỏ (`CRITICAL`):** Khóa luồng chat thường, bật Banner Cấp cứu `115`, đẩy Ticket `#1` + FHIR `Flag` lên màn hình Bác sĩ.
   - **Hỏi liều / Chống chỉ định (`HIGH`):** Chặn kê liều, cảnh báo DDInter, hướng dẫn chăm sóc tạm thời không dùng thuốc, tạm dừng ở `HITL Interrupt` và đẩy SOAP Note + FHIR Bundle cho Bác sĩ duyệt → Bác sĩ phê duyệt cập nhật tức thời qua WebSocket về khung chat Phụ huynh.
   - **Chăm sóc thông thường (`SAFE`):** Chạy Age-Filtered RAG + Output Guardrail → trả hướng dẫn có trích dẫn nguồn và Disclaimer cố định (`< 4 s` streaming).

## 5. Deployment Architecture

```mermaid
flowchart LR
    subgraph Cloud["Cloud Deployment (Docker Compose)"]
        FE["Frontend Container<br/>(Next.js on Vercel / Docker)"]
        BE["Backend Container<br/>(FastAPI + LangGraph + Uvicorn)"]
        SCH["Worker / Scheduler<br/>(APScheduler / Celery)"]
        DB_C[("PostgreSQL + pgvector<br/>Container")]
    end
    EXT["OpenAI / Gemini API +<br/>LangSmith Observability"]

    FE <-->|"HTTPS / WSS"| BE
    BE --> DB_C
    SCH --> DB_C
    SCH --> BE
    BE -.-> EXT
```

## 6. Security & Clinical Safety

- **Zero-Dosage & Defence-in-Depth:** Chặn tư vấn liều thuốc ở cả Prompt (`prompts/safeguards.md`) lẫn code tất định (`dosage_guardrail` đầu vào + regex/verifier đầu ra).
- **PHI Protection:** Mã hóa thông tin định danh cá nhân của trẻ (PHI), ẩn danh hóa trước khi gửi sang LLM bên ngoài, giữ API keys trong `.env` (không commit).
- **Clinical Auditability:** Ghi vết 100% chuỗi quyết định của từng Node (`Input → Entities → Red-Flag → RAG Chunks → Guardrail → Doctor Override`) và kiểm thử định kỳ qua `eval/run_eval.py`.

## 7. Design Decisions (ADR)

| Decision | Choice | Reason |
| :--- | :--- | :--- |
| **Core Safety Architecture** | Tách LLM khỏi Deterministic Tools | Ngăn tuyệt đối ảo giác (hallucination) khi tính Z-score, lịch tiêm bù, cờ đỏ cấp cứu và liều thuốc. |
| **Agent Orchestration** | LangGraph `StateGraph` + Checkpointer | Hỗ trợ conditional routing tường minh và luồng HITL `interrupt()` / `Command(resume=...)` bền vững. |
| **Backend** | FastAPI + Pydantic v2 + WebSocket | Async hiệu năng cao, validate schema chặt chẽ, hỗ trợ streaming RAG và đẩy phản hồi bác sĩ real-time. |
| **Data & Vector Store** | PostgreSQL + `pgvector` | Hợp nhất dữ liệu quan hệ lâm sàng và tìm kiếm vector có lọc metadata độ tuổi trong cùng một hạ tầng transactional. |
| **Interoperability** | HL7 FHIR R4 (`Patient`, `Observation`, `Immunization`, `Flag`, `DetectedIssue`, `Task`) | Chuẩn hóa hồ sơ bệnh nhi để bác sĩ đọc nhanh và sẵn sàng tích hợp hệ thống y tế bệnh viện. |
| **Frontend** | Next.js (Desktop + Mobile Responsive) | Phục vụ mượt cả hai persona (Phụ huynh di động/web và Clinical Workbench 3 cột cho Bác sĩ). |
