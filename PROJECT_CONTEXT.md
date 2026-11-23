# PROJECT_CONTEXT.md (C5)

> Inspire team 001 (Memio) — Quick Rehydrate + Current Invariants.
> Đây là file agent đọc ĐẦU TIÊN khi resume session. Giữ < 60 giây để đọc.

## 0. Quick Rehydrate (≤ 60s)

- **Project**: **PediSafe AI (VMEC-14)** — Hệ thống AI Agent Trợ lý Nhi khoa & Hỗ trợ Lâm sàng cho Phụ huynh (Chuẩn HL7 FHIR R4, Two-Tier Architecture).
- **Stack**: Python 3.11+ / FastAPI / LangGraph 1.x / LangChain 1.x / Pydantic v2 / Next.js UI.
- **Architecture & Wireframes**: [ARCHITECTURE.md](ARCHITECTURE.md), [docs/architecture_diagram.md](docs/architecture_diagram.md), [Figma Wireframes](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1).
- **Dev**: `uvicorn src.main:app --reload` (backend).
- **Test**: `pytest tests/ -v` hoặc `make test`. **Eval**: `python eval/run_eval.py`.
- **Env**: copy `.env.example` → `.env`, hỗ trợ đa nhà cung cấp (`OPENAI_API_KEY`, `GOOGLE_API_KEY`, `GROQ_API_KEY`, `ANTHROPIC_API_KEY`, hoặc mock-first không cần key).

## 0.1 Current Invariants (để không drift)

- **Source of truth kỹ thuật**: code trong `src/`. File `.md` chỉ tóm tắt — khi mâu thuẫn, **CODE WINS**.
- **Nguyên tắc Kiến trúc Two-Tier**:
  - Tầng ngôn ngữ xác suất (LLM): Entity extraction (ICD-10/LOINC), giao tiếp cảm thông, Grounded RAG.
  - Tầng y khoa tất định (Deterministic Python Code): Red-flag triage (cờ đỏ cấp cứu), Dosage guardrail (chặn 100% liều thuốc), WHO LMS Growth engine (Z-score/percentile), Catch-up Vaccine scheduler (TT 10/2024/TT-BYT).
- **Human-in-the-Loop (HITL)**: Mọi câu hỏi liều thuốc hoặc ca cờ đỏ đều chuyển tiếp sang Bác sĩ Nhi duyệt (Triage Queue `CRITICAL`, `HIGH`).
- **Prompts**: `prompts/*.md` (external, `{{placeholder}}`).
- **Safety**: `DANGER_KEYWORDS` ở `src/agents/nodes/safety_node.py` và input/output validation ở `src/agents/guardrails.py`.

## 0.2 Known Ambiguities / Mismatches (inspire team 011)

- **Code trên `main` vs Kiến trúc mục tiêu**: `src/` trên `main` hiện là khung ReAct template + multi-provider LLM router (`src/services/llm.py`); các module tất định nhi khoa (`growth`, `vaccines`, `red_flags`, `dosage_guard`) đang được phát triển và kiểm thử trên nhánh `feat/mvp-core` trước khi merge vào `main`.
- **Văn bản lịch tiêm chủng**: Hệ thống áp dụng **Thông tư 10/2024/TT-BYT** đã xác minh hiệu lực; các văn bản gắn nhãn *"Cần xác minh"* trong `docs/data_sources_catalog.csv` (như Thông tư 13/2026/TT-BYT) chưa dùng làm ground truth.

## 0.3 Phân công Sprint Goal (22/11 - giữa tuần sau)

- **Quân**: Docs (`README.md`, `docs/USER_GUIDE.md`, `docs/MEDICAL_SOURCES.md`).
- **Dung**: Eval (5 test cases manual, golden set) + Corpus (.csv triệu chứng cấp cứu nhi, thống kê chiều cao/cân nặng VN > WHO).
- **Trung**: PRD update & chuẩn hóa tiêu chí nghiệm thu (Acceptance Criteria), Figma@html wireframe, Architecture diagram.
- **Cương**: MVP CORE: Chặn hỏi liều thuốc + Theo dõi lịch tiêm/tăng trưởng + Cảnh báo cấp cứu.

## 0.4 Quyết định kỹ thuật (link ADR)

Xem `WORKLOG.md` mục ADR. Format: `[ADR-XXX] Context / Options / Decision / Consequences`.
- `[ADR-001]` Tách biệt LLM và Deterministic Tools để đảm bảo Zero Hallucination cho tính toán lâm sàng.
- `[ADR-002]` Chặn 100% tự động kê liều thuốc; bắt buộc luồng HITL Bác sĩ phê duyệt.
- `[ADR-003]` Chuẩn hóa đầu ra lâm sàng sang HL7 FHIR R4 Bundle.
