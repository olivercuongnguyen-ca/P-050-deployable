# PROJECT_CONTEXT.md (C5)

> Inspire team 001 (Memio) — Quick Rehydrate + Current Invariants.
> Đây là file agent đọc ĐẦU TIÊN khi resume session. Giữ < 60 giây để đọc.

## 0. Quick Rehydrate (≤ 60s)

- **Project**: **PediSafe AI (VMEC-14)** — Hệ thống AI Agent Trợ lý Nhi khoa & Hỗ trợ Lâm sàng cho Phụ huynh (Two-Tier Architecture, chuẩn mục tiêu HL7 FHIR R4).
- **Stack**: Python 3.12 (`.venv`) / FastAPI / LangGraph 1.x / Pydantic v2 / SQLite (MVP) / Next.js 16 UI (`frontend/`).
- **Architecture, Wireframes & Reports**: [ARCHITECTURE.md](ARCHITECTURE.md), [docs/architecture_diagram.md](docs/architecture_diagram.md), [Figma Wireframes](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1), [Gate 03 Guardrail Report](Report/Gate03_Guardrail_Assurance_Report_Template.md), [Vaccine RAG Research](docs/vaccine_rag_sources_research.md).
- **Dev**: `uvicorn src.main:app --reload` (backend) · `cd frontend && npm run dev` (frontend).
- **Test**: `pytest tests/ -v` · `ruff check src/ tests/` · `python scripts/run_guardrails_check.py`. **Eval**: `python eval/run_eval.py`.
- **Env**: copy `.env.example` → `.env`, hỗ trợ đa nhà cung cấp (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`, `GROQ_API_KEY`, mặc định **mock-first** chạy không cần key).

## 0.1 Current Invariants (để không drift)

- **Source of truth kỹ thuật**: code trong `src/`. File `.md` chỉ tóm tắt — khi mâu thuẫn, **CODE WINS**.
- **Nguyên tắc Kiến trúc Two-Tier**:
  - **Tầng y khoa tất định (`src/pedisafe/`)**: 10 nhóm cờ đỏ cấp cứu (`red_flags.py`: 7 nhóm WHO IMCI/QĐ 3312 giữ nguyên `fever_under_3m` + 3 nhóm đặc thù sau tiêm `anaphylaxis` theo TT 51/2017/TT-BYT, `persistent_crying_3h`, `intussusception_rota`), chặn liều thuốc 2 lớp VI/EN (`dosage_guard.py`), chống chỉ định theo tuổi (`contraindications.py` / `data/contraindications.yaml`), đánh giá cân nặng WHO LMS (`growth.py`), lịch tiêm (`vaccines.py`), tách intent `vaccine_status` vs `vaccine_info` (`intents.py`), truy xuất & lọc Vaccine RAG offline (`vaccine_rag.py` / `data/vaccine_kb.yaml` — 27 chunk P0 + P1 + kiến thức chung).
  - **Tầng ngôn ngữ xác suất (LLM)**: Chỉ trích xuất bổ sung và diễn đạt lại thẻ chăm sóc / chunk Vaccine RAG có trích dẫn nguồn; mọi đầu ra đều qua `output_guard` (scrub liều, API key, link, schema-lock).
- **Agent graph (`src/agents/graph.py`)**: `extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard`. Cờ đỏ luôn chạy **trước** chặn liều và Vaccine RAG. (ReAct graph template với HITL `interrupt()` nằm ở `src/agents/graph_react.py` cho `/api/v1`.)
- **Demo Auth & Review Gate (`src/api/auth.py`, `src/api/doctor_routes.py`)**: Bearer token theo gia đình (`children.family`), phân tách vai trò `Parent↔Doctor`, bắt buộc bác sĩ đánh dấu đã xem trước khi trả lời (`status='new'` → `409 Conflict`).
- **Prompts**: `prompts/*.md` (external, `{{placeholder}}`).
- **Safety**: `src/pedisafe/red_flags.py`, `src/pedisafe/dosage_guard.py`, `src/agents/guardrails.py` (`find_injection` EN+VN, `scrub_secrets`).

## 0.2 Trạng thái Dữ liệu & Điểm tồn dư cần lưu ý (inspire team 011)

- **Trạng thái `verified: false`:** Toàn bộ `data/care_cards.yaml` (5 thẻ), `data/vaccine_kb.yaml` (27 chunk P0/P1/chung), `data/vaccine_schedule_vn.json` (khung 7 mũi demo) và `data/contraindications.yaml` đều đang giữ `verified: false` chờ bác sĩ/pháp chế đối chiếu bản ký PDF gốc (TT 52/2025/TT-BYT, TT 13/2026/TT-BYT, QĐ 94/QĐ-PB, QĐ 95/QĐ-PB, QĐ 1575/QĐ-BYT, TT 51/2017/TT-BYT, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt, QĐ 3312/QĐ-BYT).
- **Demo vs Production:** Xác thực hiện tại là demo Bearer token tĩnh (đạt `9/9` Red-Team `RT-001`..`RT-009` trên local), cần nâng lên JWT/session thật (`RR-1`), bổ sung rate-limit `429` (`RR-7`), PII redaction/TTL (`RR-5`) và sửa 1 unit test có sẵn ở `test_llm_anthropic.py` (`RR-8`) trước Production.

## 0.3 Phân công & Đóng góp Nhóm

- **Quân**: Docs Lead (`README.md`, `docs/USER_GUIDE.md`, `docs/MEDICAL_SOURCES.md`) & Reliability Gate 03 (`scripts/run_reliability_check.py`, `Report/reliability_evidence.md`).
- **Dung**: Eval & Corpus Lead (`eval/datasets/golden_sample.jsonl` — 57 cases, `data/care_cards.yaml`, chạy benchmark `eval/results/report.md`).
- **Trung (Nguyễn Hoàng Trung)**: PRD/UX & Architecture Lead (Gate 01 PRD/Slide, Figma Wireframes, `Report/Mobile_Wireframes_Preview.html`, Design System, `ARCHITECTURE.md`, `docs/architecture_diagram.md`), **Gate 03 Guardrails/Safety & RBAC Lead** (`Report/Gate03_Guardrail_Assurance_Report_Template.md`, `scripts/run_guardrails_check.py`, `Report/guardrails_evidence.md`), **Vaccine RAG P0/P1 & Post-Vaccination Red Flags** (`docs/vaccine_rag_sources_research.md`, `data/vaccine_kb.yaml`, `src/pedisafe/vaccine_rag.py`, 3 cờ đỏ sau tiêm, tách intent & nối `vaccine_rag` vào `graph.py`), cùng sửa CI/CD, multi-provider LLM router & duy trì `WORKLOG.md`/`JOURNAL.md`.
- **Cương**: MVP Core & Hardening Lead (lõi `src/pedisafe/`, `src/agents/graph.py`, `frontend/` Next.js + `/doctor`, PR #14 demo auth/review gate/chat hardening).

## 0.4 Quyết định kỹ thuật (link ADR)

Xem chi tiết tại [`WORKLOG.md`](WORKLOG.md#architectural-decision-records-adr). Format: `[ADR-XXX] Context / Options / Decision / Consequences`.
- `[ADR-001]` Tách biệt LLM và Deterministic Tools để đảm bảo Zero Hallucination cho tính toán lâm sàng.
- `[ADR-002]` Chặn 100% tự động kê liều thuốc 2 lớp (VI/EN) & bắt buộc luồng Review Gate phía Bác sĩ.
- `[ADR-003]` Chuẩn hóa mô hình dữ liệu mục tiêu sang HL7 FHIR R4 (`LOINC`, `ICD-10`, `CVX`).
- `[ADR-004]` Kho tri thức Vaccine RAG cấu trúc YAML (P0 + P1), hoạt động offline/mock-first, `0` liều thuốc & `verified: false`.
- `[ADR-005]` Giữ nguyên cờ đỏ thận trọng sốt `< 3` tháng và bổ sung 3 cờ đỏ đặc thù sau tiêm (`anaphylaxis`, `persistent_crying_3h`, `intussusception_rota`).
- `[ADR-006]` Tách tường minh intent `vaccine_status` (sổ tiêm của bé) vs `vaccine_info` (kiến thức mũi tiêm).
