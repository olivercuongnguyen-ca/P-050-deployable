# Architecture Diagram — PediSafe AI (VMEC-14)

> **Nguyên tắc kiến trúc cốt lõi:** Tách biệt hoàn toàn **tầng ngôn ngữ xác suất (LLM)** với **tầng tính toán & quy tắc y khoa tất định (Deterministic Clinical Rules)**. LLM chỉ chuẩn hóa ngôn ngữ đời thường và tổng hợp tài liệu RAG có trích dẫn; mọi phép tính tăng trưởng (WHO LMS), lịch tiêm bù (Catch-up), sàng lọc cờ đỏ (Red-Flag) và chặn liều thuốc đều chạy qua hàm Python tất định, xuất dữ liệu chuẩn **HL7 FHIR R4**.

---

## 1. Sơ đồ Kiến trúc Tổng thể & Components (System Component Architecture)

```mermaid
flowchart TB
    subgraph Clients["1. Presentation Layer (2 Vai trò)"]
        PUI["Parent Web & Mobile UI<br/>(Next.js · Responsive 390px / 1440px)<br/>Đa hồ sơ · Biểu đồ WHO · Sổ tiêm · Chat AI"]
        DUI["Pediatrician HITL Console<br/>(Next.js Clinical Workbench)<br/>Triage Queue · SOAP Note · FHIR Viewer"]
    end

    subgraph Gateway["2. API, Realtime & Scheduler Layer (FastAPI)"]
        REST["REST API Gateway<br/>(FastAPI + Pydantic v2)<br/>Auth · Child · Growth · Vaccine · Chat · HITL"]
        WS["WebSocket / SSE Gateway<br/>Streaming RAG · Push Cờ đỏ · Push HITL"]
        CRON["Background Scheduler<br/>(APScheduler / Celery)<br/>Nhắc tiêm trước 7 ngày & 1 ngày"]
    end

    subgraph Agent["3. AI Orchestration Layer (LangGraph StateGraph)"]
        INP["Node 1: Input Guardrail &<br/>Clinical Entity Extractor<br/>(Chuẩn hóa ICD-10 / LOINC + Bắt hỏi liều)"]
        RF["Node 2: Deterministic Red-Flag<br/>Triage Node (< 500 ms)<br/>(Bộ tiêu chí cấp cứu WHO IMCI)"]
        SUP["Node 3: Age-Aware Supervisor Router<br/>(Ngữ cảnh child_id · age_months · weight_kg)"]
        RAG["Node 4: Grounded Pediatric RAG<br/>(Lọc cứng theo nhóm tháng tuổi)"]
        HITL["Node HITL: Human Review Interrupt<br/>(LangGraph Checkpointer · interrupt/resume)"]
        OUT["Node 5: Output Dosage Guardrail &<br/>HL7 FHIR R4 Serializer<br/>(Chặn 100% mg/ml · Citation · Disclaimer)"]
    end

    subgraph Tools["4. Deterministic Clinical Tools (Python Pure Logic)"]
        T1["growth_percentile_calculator<br/>WHO LMS Z-score & Cảnh báo ΔZ"]
        T2["vaccination_scheduler<br/>TT 10/2024/TT-BYT & Catch-up"]
        T3["contraindication_checker<br/>DDInter & Chống chỉ định theo tuổi"]
        T4["dosage_guardrail<br/>Classifier + Regex chặn liều thuốc"]
    end

    subgraph Data["5. Data, Knowledge & Observability Layer"]
        PG[("PostgreSQL (PHI Encrypted)<br/>children · growth · vaccines<br/>symptoms · alerts · hitl_reviews")]
        VEC[("pgvector Knowledge Base<br/>WHO IMCI · Bộ Y tế · DDInter<br/>(metadata: min_age_m, max_age_m)")]
        LLM["LLM Service & Prompts<br/>(OpenAI / Gemini · prompts/*.md)"]
        OBS["Audit & Observability<br/>(LangSmith + Node Decision Trace)"]
    end

    PUI -->|"HTTPS REST"| REST
    PUI <-->|"WSS / SSE"| WS
    DUI -->|"HTTPS REST (Approve / Override)"| REST
    DUI <-->|"WSS (Triage Queue & Critical Push)"| WS

    REST --> INP
    REST --> PG
    CRON -->|"Quét lịch định kỳ"| T2
    CRON -->|"Bắn thông báo nhắc tiêm"| WS

    INP --> RF
    RF -->|"Cờ đỏ (CRITICAL)"| OUT
    RF -->|"An toàn"| SUP
    SUP --> T1
    SUP --> T2
    SUP --> T3
    SUP --> RAG
    SUP -->|"Hỏi liều / Ca phức tạp"| HITL
    T1 & T2 & T3 & RAG --> OUT
    HITL <-->|"Ticket HIGH / CRITICAL"| WS
    HITL -->|"BS đã duyệt (resume)"| OUT

    INP & RAG & OUT -.->|"Inference"| LLM
    OUT --> T4
    RAG --> VEC
    T1 & T2 & T3 --> PG
    OUT -->|"Lưu hồ sơ + FHIR Bundle"| PG
    OUT -->|"Streaming / Final Payload"| WS
    Agent -.->|"Trace & Kiểm toán"| OBS
```

---

## 2. Sơ đồ Luồng Xử lý LangGraph & Phân nhánh An toàn (Agent Data Flow)

```mermaid
flowchart LR
    START(("Start<br/>Parent Input +<br/>Active child_id")) --> N1["1. Clinical Entity Extractor<br/>& Input Guardrail<br/>(ICD-10 · LOINC · Dosage Intent)"]
    N1 --> N2{"2. Deterministic<br/>Red-Flag Triage<br/>(< 500 ms)"}

    N2 -->|"TRƯỜNG HỢP A: CÓ CỜ ĐỎ<br/>(<3m sốt ≥38°C, co giật,<br/>li bì, rút lõm ngực...)"| EM["Emergency Response Node<br/>• Khóa tư vấn thường<br/>• Banner Đỏ + Gọi 115<br/>• Xuất FHIR Flag"]
    EM --> TQ1["Đẩy Ticket CRITICAL (#1)<br/>lên Pediatrician Console"]
    TQ1 --> END_NODE(("End +<br/>Audit Log"))

    N2 -->|"Không có Cờ đỏ"| N3{"3. Age-Aware<br/>Supervisor Router"}

    N3 -->|"TRƯỜNG HỢP B: HỎI LIỀU<br/>HOẶC CHỐNG CHỈ ĐỊNH"| BLK["Dosage Blocker +<br/>DDInter Checker<br/>• Từ chối kê liều (mg/ml)<br/>• Chăm sóc không dùng thuốc"]
    BLK --> INT["HITL Interrupt<br/>• Tạo SOAP Note + FHIR Bundle<br/>• Ticket HIGH (PENDING_DOCTOR)"]
    INT --> DOC["Bác sĩ Nhi duyệt /<br/>chỉnh sửa bản nháp"]
    DOC -->|"Command(resume)"| OUT["5. Output Guardrail &<br/>FHIR R4 Serializer<br/>• Quét lại regex mg/ml<br/>• Đính Citation + Disclaimer"]

    N3 -->|"TRƯỜNG HỢP C: AN TOÀN<br/>(Theo dõi / Chăm sóc)"| TOOLS["Deterministic Tools & RAG<br/>• WHO LMS Growth Engine<br/>• Catch-up Vaccine Scheduler<br/>• Age-Filtered WHO/BYT RAG"]
    TOOLS --> OUT
    OUT --> END_NODE
```

---

## 3. Sơ đồ Tuần tự Luồng Dữ liệu End-to-End (Sequence Data Flow)

Minh họa trọn vẹn luồng dữ liệu cho kịch bản trọng tâm (`US-P04` / `US-P05` / `US-P06` + `US-D01` → `US-D04`): phụ huynh nhập triệu chứng sốt kèm câu hỏi liều thuốc Ibuprofen, hệ thống chặn liều, kiểm tra chống chỉ định DDInter và hoàn tất phê duyệt HITL theo thời gian thực.

```mermaid
sequenceDiagram
    autonumber
    actor Parent as Phụ huynh (Web / Mobile)
    participant API as FastAPI Gateway & WS
    participant Graph as LangGraph Agent
    participant Tools as Deterministic Tools & RAG
    participant DB as PostgreSQL + pgvector
    actor Doctor as Bác sĩ Nhi (HITL Console)

    Parent->>API: Gửi tin nhắn + active child_id (Bé Minh Khôi, 14m, 8.6kg)
    API->>DB: Nạp hồ sơ trẻ (tuổi, cân nặng, dị ứng, lịch sử sốt)
    DB-->>API: Child Context (Patient + Observations)
    API->>Graph: Invoke StateGraph(user_message, child_context)

    Graph->>Graph: Node 1: Trích xuất ICD-10 (R50.9), LOINC (8310-5: 39°C), Flag hỏi liều
    Graph->>Tools: Node 2: Chạy red_flag_triage_node (< 500 ms)
    Tools-->>Graph: red_flag = False (14m > 3m, tỉnh táo, không co giật)

    par Kiểm tra Chống chỉ định & Truy xuất RAG theo tuổi
        Graph->>Tools: contraindication_checker("Ibuprofen", age=14m, fever_day=2)
        Tools-->>Graph: ALERT: NSAIDs nguy cơ khi chưa loại trừ Sốt xuất huyết
    and
        Graph->>DB: pgvector RAG search (filter: min_age_m <= 14 <= max_age_m)
        DB-->>Graph: Chunks hướng dẫn hạ sốt không dùng thuốc (Bộ Y tế / WHO IMCI)
    end

    Graph->>Tools: dosage_guardrail (chặn 100% đơn vị mg/ml) + Build FHIR R4 Bundle
    Tools-->>Graph: Phản hồi tạm thời (An toàn + Citation + Disclaimer) + FHIR JSON
    Graph->>DB: Lưu SymptomLog, DetectedIssue, HITL Task (status=PENDING_DOCTOR)
    Graph-->>API: Trả phản hồi AI ngay lập tức (Streaming < 4s) + Pause tại HITL Interrupt
    API-->>Parent: Hiển thị cảnh báo DDInter, chăm sóc tạm thời & trạng thái "Chờ BS duyệt"

    API-->>Doctor: WebSocket Push Ticket [HIGH] (SOAP Note + Audit Trail + FHIR R4 Bundle)
    Doctor->>API: Chỉnh sửa bản nháp AI & bấm "Phê duyệt & Gửi Phụ huynh"
    API->>Graph: Resume Checkpointer với Command(resume=doctor_response)
    Graph->>DB: Cập nhật HITL Task (status=COMPLETED) + Audit Log
    API-->>Parent: WebSocket Push phản hồi "✓ BÁC SĨ ĐÃ DUYỆT · REAL-TIME" vào khung chat
```

---

## 4. Mô hình Dữ liệu & Ánh xạ Chuẩn HL7 FHIR R4 (Data Model)

```mermaid
erDiagram
    USER ||--o{ CHILD : "quản lý (Multi-child)"
    CHILD ||--o{ GROWTH_RECORD : "theo dõi WHO LMS"
    CHILD ||--o{ IMMUNIZATION_RECORD : "lịch tiêm & bù mũi"
    CHILD ||--o{ SYMPTOM_EPISODE : "nhật ký đợt ốm"
    SYMPTOM_EPISODE ||--o{ CLINICAL_ALERT : "kích hoạt cờ đỏ / DDInter"
    SYMPTOM_EPISODE ||--o{ HITL_REVIEW : "tạo phiếu duyệt bác sĩ"

    USER {
        uuid id PK
        string role "parent | pediatrician"
        string language "vi | en"
    }
    CHILD {
        uuid id PK
        string full_name "PHI Encrypted"
        date dob
        string gender
        jsonb allergies
    }
    GROWTH_RECORD {
        uuid id PK
        float weight_kg "LOINC 29463-7"
        float height_cm "LOINC 8302-2"
        float z_score
        float percentile
    }
    IMMUNIZATION_RECORD {
        uuid id PK
        string vaccine_cvx "CVX / BYT Code"
        string status "done | overdue | upcoming"
        date catchup_due_date
    }
    SYMPTOM_EPISODE {
        uuid id PK
        string icd10_code "VD: R50.9"
        float temp_c "LOINC 8310-5"
        jsonb timeline
    }
    CLINICAL_ALERT {
        uuid id PK
        string severity "CRITICAL | HIGH | WARN"
        string rule_triggered "RedFlag | DDInter | Dosage"
    }
    HITL_REVIEW {
        uuid id PK
        string status "PENDING_DOCTOR | APPROVED"
        jsonb fhir_bundle_r4
        text doctor_response
    }
```

---

## 5. Chi tiết Thành phần Hệ thống (Component Details)

| Thành phần | Công nghệ / Module | Vai trò & Chức năng chính | Chuẩn / SLA |
| :--- | :--- | :--- | :--- |
| **Parent Web & Mobile UI** | Next.js (Desktop `1440px` + Mobile `390px`) | Chuyển đổi đa hồ sơ trẻ, biểu đồ WHO Percentile, ma trận tiêm chủng & tiêm bù, nhật ký triệu chứng, chat AI + phản hồi bác sĩ. | WCAG ≥ 4.5:1, Song ngữ VI/EN |
| **Pediatrician HITL Console** | Next.js Clinical Workbench | Hàng đợi phân tầng `CRITICAL / HIGH / WARN`, xem SOAP Note chuẩn hóa + dấu vết kiểm toán + JSON FHIR R4, duyệt/chỉnh sửa trong 1–2 thao tác. | Real-time WebSocket |
| **Backend API & Realtime** | FastAPI + Pydantic v2 + WebSocket (`src/api/`, `src/models/`) | Validate đầu vào, quản lý phiên làm việc đa trẻ, streaming câu trả lời RAG, đẩy cảnh báo khẩn cấp và phản hồi HITL tức thời. | OpenAPI / Swagger |
| **Scheduler / Nhắc lịch** | APScheduler / Celery | Quét định kỳ lịch tiêm chủng & mốc phát triển hàng ngày để gửi nhắc lịch trước 7 ngày và 1 ngày. | Cron định kỳ |
| **LangGraph Orchestrator** | LangGraph `StateGraph` + Checkpointer (`src/agents/graph.py`, `src/agents/state.py`) | Điều phối luồng an toàn có kiểm soát: Input Guardrail → Red-Flag → Supervisor → Tools/RAG → HITL `interrupt()` → Output Guardrail. | Audit 100% quyết định Node |
| **Deterministic Clinical Tools** | Pure Python modules (`src/agents/tools/`) | 4 công cụ tất định: `growth_percentile_calculator` (WHO LMS), `vaccination_scheduler` (Catch-up), `contraindication_checker` (DDInter), `dosage_guardrail`. | Red-Flag `< 500 ms`, Recall `100%`, Dosage Block `100%` |
| **LLM & External Prompts** | OpenAI / Gemini (`src/services/llm.py`, `prompts/*.md`) | Chỉ đảm nhận trích xuất thực thể ngôn ngữ tự nhiên và tổng hợp câu trả lời RAG thân thiện theo đúng độ tuổi, không tự tính toán lâm sàng. | RAG `< 4 s` (streaming), Mock-first dev |
| **Database & Vector Store** | PostgreSQL + `pgvector` | Lưu hồ sơ bệnh nhi (mã hóa PHI), lịch sử tăng trưởng/tiêm/triệu chứng, hàng đợi HITL và kho chunk tài liệu WHO IMCI / Bộ Y tế lọc theo tháng tuổi. | 100% HL7 FHIR R4 Compliance |
| **Observability & Audit** | LangSmith + Structured Audit Logs | Ghi vết toàn bộ chuỗi `Input → Entities → Red-Flag → RAG Chunks → Guardrail → Doctor Override` phục vụ kiểm toán lâm sàng và đánh giá benchmark. | End-to-end Traceability |
