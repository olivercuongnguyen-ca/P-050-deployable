# CLAUDE.md — Project context cho Claude Code (C4/C5)

> Inspire team 001 (PROJECT_CONTEXT Quick Rehydrate) + team 008 (CLAUDE.md structure).

## Quick Rehydrate (≤ 60s)

Đọc nhanh khi mất context:
- **Đây là**: **PediSafe AI** — MVP app sức khỏe trẻ em cho phụ huynh Việt Nam (nhánh `feat/mvp-core`).
  Kế hoạch đầy đủ: `~/Desktop/PediSafe_MVP_Build_Plan.md`. Dựng trên AI20K Agent Template.
- **3 tính năng demo**: (F1) theo dõi tăng trưởng WHO + lịch tiêm + thông báo; (F2) cờ đỏ → cảnh báo 115;
  (F3) chặn liều thuốc → thẻ chăm sóc có nguồn.
- **Nguyên tắc**: cờ đỏ, chặn liều, tăng trưởng, lịch tiêm là **code tất định có test** (`src/pedisafe/`, không gọi LLM).
  LLM chỉ ở bước trích xuất + trả lời câu thường; LLM lỗi vẫn chạy. Cờ đỏ chạy **trước** chặn liều.
- **Kiến trúc**: Next.js (`frontend/`) → FastAPI + SQLite (seed 3 bé demo) → F1 (growth/vaccines/notifications)
  và chatbot LangGraph `extract → red_flag → dosage → answer → output_guard`.
- **Giao diện phụ huynh** (mock di động của nhóm): điện thoại = thanh dưới + nút "Hỏi AI" giữa; máy tính = thanh trên + bong bóng chat. Chỉ số: cân nặng (đánh giá theo WHO) và chiều cao (chỉ lưu, chưa đánh giá — chưa có bảng chuẩn chiều cao).
- **Trang bác sĩ demo** (`/doctor`, 1 hồ sơ bác sĩ cố định, vào bằng mã truy cập): ca tự tạo (`src/pedisafe/cases.py`) khi chat có cờ đỏ (khẩn cấp) hoặc số đo có cờ cảnh báo; bác sĩ xem/trả lời qua `/cases*` — PHẢI đánh dấu đã xem trước khi trả lời (reply lên ca `new` → 409), phụ huynh thấy trạng thái + lời nhắn.
- **Xác thực demo** (`src/api/auth.py`, Bearer token, chưa phải đăng nhập thật): `/cases*` cần `PEDISAFE_DOCTOR_TOKEN`; mọi API phụ huynh cần token trong `PEDISAFE_PARENT_TOKENS` (`token:gia_dinh`) và chỉ thấy bé của gia đình đó (`children.family`; bé khác → 404). Frontend gửi `NEXT_PUBLIC_PARENT_TOKEN`. Test dùng `tests/auth.py`.
- **Dữ liệu** (`data/`): `who_lms/wfa_{boys,girls}.csv` (`age_days,L,M,S`, sinh bằng `scripts/import_who_lms.py`
  từ `data/raw/who/`), `vaccine_schedule_vn.json` (TT 10/2024/TT-BYT), `care_cards.yaml` (WHO IMCI / QĐ 3312/QĐ-BYT).
  Hai file sau còn là khung `verified: false` — người phụ trách phải đối chiếu; KHÔNG tự bịa số liệu y khoa.
- **Stack**: Python 3.12 (`.venv`), FastAPI, LangGraph 1.x, Pydantic v2; LLM chọn theo key: Anthropic (Haiku classify / Sonnet generate) hoặc OpenAI (gpt-4o-mini / gpt-4o), mặc định `PEDISAFE_LLM_PROVIDER=auto`.
- **Mock-first**: chạy được KHÔNG cần API key (xem `src/services/llm.py`).
- **Chạy server**: `uvicorn src.main:app --reload` → http://localhost:8000/docs (API PediSafe ở gốc: `/children`, `/notifications`, `/chat`; DB SQLite `data/pedisafe.db` tự seed 3 bé demo)
- **Chạy test**: `pytest tests/ -v`
- **Chạy eval**: `python eval/run_eval.py`

## Current Invariants (để không drift)

- **Source of truth kỹ thuật**: code trong `src/`. File `.md` (kể cả file này) chỉ là
  tóm tắt — khi mâu thuẫn, CODE WINS (inspire team 011 source-of-truth rule).
- **Agent graph**: `src/agents/graph.py` — pipeline PediSafe `extract → red_flag → dosage → triage → answer → output_guard` (`triage`: chào hỏi, câu hỏi thiếu thông tin → `clarify`, hỏi số liệu của bé → `child_status` từ hồ sơ trong DB, prompt injection (`guardrails.find_injection`, EN + VN) → `clarify` `injection`, không tới LLM; `/chat` nhận thêm `context` khi trả lời câu hỏi làm rõ; chống chỉ định theo tuổi từ `data/contraindications.yaml` → trường `warnings`; `output_guard` lọc liều + khóa API + link)
  (state: `ChatState` trong `state.py`; red_flag/dosage là code tất định, có kết quả thì dừng → output_guard;
  LLM lỗi/không key vẫn chạy). ReAct graph gốc của template giữ ở `src/agents/graph_react.py` (phục vụ `/api/v1`, eval).
  Ngoài ra: ReAct harness loop: guardrail → reason → act
  (tools, HITL interrupt cho risky tools) → assess → finalize (escape hatch max-iterations).
  Pattern pipeline thay thế: safety → retrieve → synthesize → validate (nodes/ còn lại,
  dùng khi cần RAG pipeline tuyến tính thay vì ReAct loop). Đừng thêm node mà không cập nhật state schema.
- **Prompts**: nằm ở `prompts/*.md` (external file, `{{placeholder}}`). KHÔNG nhúng
  prompt dài trong Python string.
- **Safety guardrail**: DANGER_KEYWORDS ở `nodes/safety_node.py`. Domain-specific →
  team phải cập nhật theo app của mình.
- **Logging hooks**: `.claude/.cursor/.codex/.gemini/.github` auto-log prompt vào
  `.ai-log/`. KHÔNG disable, KHÔNG bypass `--no-verify`.

## Commands hay dùng

```bash
make test          # pytest
make lint          # ruff check
make run           # uvicorn
python eval/run_eval.py
```

Slash commands (Claude Code): `/feature`, `/eval` (xem `.claude/commands/`).

## Kiến trúc

```
src/agents/
  graph.py            # LangGraph orchestration (retry loop, safety gate)
  state.py            # AgentState TypedDict
  prompts.py          # loader + SHARED_RULES
  personas.py         # persona registry (frozen dataclass)
  nodes/              # reason, act, assess, human_review, finalize (ReAct loop)
  #                     # + safety, retrieve, synthesize, validate (pattern pipeline)
  tools/knowledge.py  # @tool: search_knowledge (RAG+citation), calculate (safe eval)
prompts/              # system_prompt.md, safeguards.md, citation_rules.md
eval/                 # golden_dataset + runner + LLM-judge + cost + thresholds
```

## Quyết định kỹ thuật (ADR ngắn)

- **Mock-first LLM**: để template chạy được ngay khi clone → giảm friction sinh viên.
- **External prompt files**: tách prompt khỏi code → mentor review được, diff rõ.
- **Defence-in-depth safety**: guardrail ở cả prompt (safeguards.md) LẪN code
  (safety_node) → chống jailbreak bỏ qua 1 lớp.
- **Retry loop trong graph**: dùng conditional edge thay vì try/except đệ quy.
