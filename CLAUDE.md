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
  và chatbot LangGraph `extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard`.
- **Giao diện phụ huynh** (mock di động của nhóm): điện thoại = thanh dưới + nút "Hỏi AI" giữa; máy tính = thanh trên + bong bóng chat. Chỉ số: cân nặng (đánh giá theo WHO) và chiều cao (chỉ lưu, chưa đánh giá — chưa có bảng chuẩn chiều cao).
- **Trang bác sĩ demo** (`/doctor`, 1 hồ sơ bác sĩ cố định, vào bằng mã truy cập): ca tự tạo (`src/pedisafe/cases.py`) khi chat có cờ đỏ (khẩn cấp) hoặc số đo có cờ cảnh báo; bác sĩ xem/trả lời qua `/cases*` — PHẢI đánh dấu đã xem trước khi trả lời (reply lên ca `new` → 409), phụ huynh thấy trạng thái + lời nhắn.
- **Xác thực demo** (`src/api/auth.py`, Bearer token, chưa phải đăng nhập thật): `/cases*` cần `PEDISAFE_DOCTOR_TOKEN`; mọi API phụ huynh cần token trong `PEDISAFE_PARENT_TOKENS` (`token:gia_dinh`) và chỉ thấy bé của gia đình đó (`children.family`; bé khác → 404). Frontend gửi `NEXT_PUBLIC_PARENT_TOKEN`. Test dùng `tests/auth.py`.
- **Hai mức cờ** (`src/pedisafe/symptom_flags.py` + `duration.py`, luật ở `data/symptom_flags.yaml`, `verified: false`): ĐỎ = `emergency` (gọi 115, dừng pipeline, tạo ca bác sĩ) gồm `red_flags.py` + luật `severity: emergency`; VÀNG = `warning` (vd. bé ≥ 3 tháng đang sốt, sốt ≥ 48 giờ) KHÔNG dừng pipeline, KHÔNG tạo ca bác sĩ (GR-A7) — `output_guard` gắn `alert_level="warning"` + `flags` vào `answer`/`dosage_blocked`, frontend hiện banner vàng "Cần chú ý". Đổi mức bằng sửa `severity` trong YAML, không sửa code. Ngưỡng 48 giờ nguồn gốc là sốt SAU TIÊM (`vac_general_aftercare_aefi_01`), áp cho sốt nói chung là ĐỀ XUẤT chờ chuyên môn; tiêu chảy/nôn/ho kéo dài chưa có ngưỡng có nguồn nên chưa có luật.
- **Dữ liệu** (`data/`): `who_lms/wfa_{boys,girls}.csv` (`age_days,L,M,S`, sinh bằng `scripts/import_who_lms.py`
  từ `data/raw/who/`), `vaccine_schedule_vn.json` (lịch TCMR 21 mũi / 12 bệnh theo TT 52/2025 Điều 1, `required: true`; HPV ở `required_pending_schedule` vì chưa có lịch; vắc xin tự nguyện ở `optional` — không ngày đến hạn, không quá hạn, không vào thông báo; bản gốc ở `data/raw/moh/`), `vaccine_kb.yaml` (30 chunk Vaccine RAG phủ P0 TCMR + P1 dịch vụ + kiến thức chung gồm bắt buộc/tự nguyện, không tiêm có sao không, bản đồ bệnh→vắc xin; mỗi chunk vắc xin có `diseases` để truy xuất theo bệnh; nguồn từ TT 52/2025, TT 13/2026, QĐ 94/95, QĐ 1575, TT 51/2017, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt), `care_cards.yaml` (WHO IMCI / QĐ 3312/QĐ-BYT), `contraindications.yaml` (chống chỉ định theo tuổi).
  Các file tri thức y khoa đều giữ `verified: false` cho đến khi chuyên môn đối chiếu bản gốc; KHÔNG tự bịa số liệu y khoa và KHÔNG chứa liều thuốc.
- **Rate limit** (`src/api/rate_limit.py`, RR-7): cửa sổ trượt 60s theo Bearer token/IP; `POST /chat` + `/api/v1/*` 20/phút, còn lại 120/phút → 429 + `Retry-After`; đếm trong RAM theo process (scale cần Redis); env `PEDISAFE_RATE_LIMIT_*`, test suite tắt qua `tests/__init__.py`; thêm TRƯỚC CORS trong `main.py` để 429 vẫn có header CORS.
- **Stack**: Python 3.12 (`.venv`), FastAPI, LangGraph 1.x, Pydantic v2; LLM chọn theo key: Anthropic (Haiku classify / Sonnet generate) hoặc OpenAI (gpt-4o-mini / gpt-4o), mặc định `PEDISAFE_LLM_PROVIDER=auto`.
- **Mock-first**: chạy được KHÔNG cần API key (xem `src/services/llm.py`).
- **Chạy server**: `uvicorn src.main:app --reload` → http://localhost:8000/docs (API PediSafe ở gốc: `/children`, `/notifications`, `/chat`; DB SQLite `data/pedisafe.db` tự seed 3 bé demo)
- **Chạy test**: `pytest tests/ -v`
- **Chạy eval**: `python eval/run_eval.py`

## Current Invariants (để không drift)

- **Source of truth kỹ thuật**: code trong `src/`. File `.md` (kể cả file này) chỉ là
  tóm tắt — khi mâu thuẫn, CODE WINS (inspire team 011 source-of-truth rule).
- **Agent graph**: `src/agents/graph.py` — pipeline PediSafe `extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard` (`red_flag`: cờ vàng/đỏ từ `data/symptom_flags.yaml` chạy cùng node — xem "Hai mức cờ"; 10 nhóm cờ đỏ gồm 7 nhóm WHO IMCI/QĐ 3312 giữ nguyên `fever_under_3m` + 3 nhóm sau tiêm `anaphylaxis`, `persistent_crying_3h`, `intussusception_rota`; `triage`: prompt injection EN+VN → `clarify` `injection`, chào hỏi/thiếu thông tin → `clarify`, hỏi số liệu/sổ tiêm của bé `vaccine_status` → `child_status` từ DB, hỏi kiến thức mũi tiêm `vaccine_info` → `vaccine_rag` truy xuất & sanitize `data/vaccine_kb.yaml` chạy tốt offline/mock-first (câu "bệnh X thì tiêm vắc xin nào" tra theo `diseases`, "ho gà" không bị bắt thành triệu chứng `ho`; có `child_ctx` thì thêm 1 dòng sổ tiêm tất định); `/chat` nhận thêm `context`; chống chỉ định theo tuổi từ `data/contraindications.yaml` → trường `warnings`; `output_guard` lọc liều + khóa API + link)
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
