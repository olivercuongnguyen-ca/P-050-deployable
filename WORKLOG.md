# Worklog — Team P-050 (PediSafe AI · VMEC-14)

> Ghi lại tiến độ công việc theo ngày, đối chiếu trực tiếp với lịch sử commit/PR trong repository.  
> Trọng tâm cập nhật: nhật ký triển khai đầy đủ của **Nguyễn Hoàng Trung** (từ Gate 01 đến Gate 03 & Vaccine RAG) kèm các mốc phối hợp chính của nhóm.

---

## 2026-11-15

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Khởi tạo tài liệu Gate 01: Project Brief, PRD, User Stories & luồng giao diện | ✅ Done | [`Report/Gate01_Brief_PRD_WireframeUIFlow.md`](Report/Gate01_Brief_PRD_WireframeUIFlow.md), [`Report/Gate01_Brief_PRD_WireframeUIFlow.pptx`](Report/Gate01_Brief_PRD_WireframeUIFlow.pptx) (`3614317`) | 3.5h |
| Nguyễn Hoàng Trung | Cập nhật công cụ ghi nhận AI log cho môi trường Antigravity | ✅ Done | [`scripts/log_antigravity.py`](scripts/log_antigravity.py) (`7061f5c`) | 1.0h |

**Tổng kết ngày:** Chốt bài toán PediSafe AI (VMEC-14), hoàn thành bản thảo đầu tiên của Gate 01 Brief/PRD/Slide và thiết lập ổn định hook ghi log AI.

---

## 2026-11-17

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Tạo file ngữ cảnh dự án cho AI coding agent (`AGENTS.md`) | ✅ Done | [`AGENTS.md`](AGENTS.md) (`b96f766`) | 1.0h |
| Nguyễn Hoàng Trung | Tinh chỉnh nội dung PRD & cập nhật bản trình bày Gate 01 | ✅ Done | [`Report/Gate01_Brief_PRD_WireframeUIFlow.md`](Report/Gate01_Brief_PRD_WireframeUIFlow.md), [`Report/Gate01_Brief_PRD_WireframeUIFlow.pptx`](Report/Gate01_Brief_PRD_WireframeUIFlow.pptx) (`f9d3815`, `438202d`) | 2.0h |

**Tổng kết ngày:** Hoàn thiện tài liệu & slide Gate 01 để chuẩn bị review và dựng khung ngữ cảnh chung cho nhóm làm việc với agent.

---

## 2026-11-21

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Chuẩn hóa tiêu chí nghiệm thu (Acceptance Criteria) và hoàn thiện PRD | ✅ Done | [`Report/Gate01_Brief_PRD_WireframeUIFlow.md`](Report/Gate01_Brief_PRD_WireframeUIFlow.md) (PR #1: `1a10552`, `89f445c`) | 2.0h |
| Nguyễn Hoàng Trung | Xuất sơ đồ Wireframes & UI Flow từ Figma | ✅ Done | [`Report/Wireframes&UIFlow@.png`](Report/Wireframes&UIFlow@.png) (PR #2: `5895f86`) | 2.0h |
| Nguyễn Hoàng Trung | Thiết kế bản mô phỏng Mobile UI HTML & Design System (`tokens.json`, `MASTER.md`) kèm bộ skill `ui-ux-pro-max` | ✅ Done | [`Report/Mobile_Wireframes_Preview.html`](Report/Mobile_Wireframes_Preview.html), [`design-system/pedisafe-ai-mobile/MASTER.md`](design-system/pedisafe-ai-mobile/MASTER.md), [`tokens.json`](design-system/pedisafe-ai-mobile/tokens.json) (PR #4: `8fceb92`) | 4.0h |
| Cương / Dung / Quân | Xây dựng lõi MVP Core (`src/pedisafe/`, `frontend/`, `/doctor`), biên tập 5 thẻ `care_cards.yaml` và cập nhật bộ tài liệu cơ bản | ✅ Done | Nhánh `feat/mvp-core` (`cf60157`..`bc50793`), `893f356`, `330a659` | — |

**Tổng kết ngày:** Hoàn tất trọn bộ Gate 01 (PRD + Figma Wireframes + Mobile HTML Preview + Design System) làm chuẩn trực tiếp cho nhóm frontend triển khai giao diện Next.js.

---

## 2026-11-22

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Sửa cấu hình CI/CD workflow (`.github/workflows/ci.yml`) để pipeline kiểm tra chạy ổn định | ✅ Done | `.github/workflows/ci.yml` (PR #5: `33186b0`) | 1.0h |
| Nguyễn Hoàng Trung | Viết tài liệu kiến trúc mục tiêu & sơ đồ Mermaid chi tiết (System Components, LangGraph Routing, Sequence Data Flow, ER HL7 FHIR R4) | ✅ Done | [`ARCHITECTURE.md`](ARCHITECTURE.md), [`docs/architecture_diagram.md`](docs/architecture_diagram.md) (PR #6: `fe0dca5`) | 3.5h |
| Nguyễn Hoàng Trung | Cập nhật `PROJECT_CONTEXT.md` đồng bộ invariants & phân công sprint | ✅ Done | [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) (`cc01833`) | 0.5h |
| Dung / Quân | Khởi tạo `eval/datasets/golden_sample.jsonl` (57 kịch bản tiếng Việt) và merge PR #3 (tài liệu nguồn y khoa ban đầu) | ✅ Done | `5e72d04`, PR #3 (`7438497`) | — |

**Tổng kết ngày:** Chốt kiến trúc Two-Tier + HL7 FHIR R4, sửa xanh CI và đồng bộ ngữ cảnh nhóm.

---

## 2026-11-23

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Review & khắc phục kỹ thuật cho PR #3: hoàn thiện multi-provider LLM cascade router, sửa lỗi SSL script đồng bộ Google Sheets, chuẩn hóa `docs/MEDICAL_SOURCES.md` & `data_sources_catalog.csv` | ✅ Done | [`src/services/llm.py`](src/services/llm.py), [`scripts/sync_google_sheet.py`](scripts/sync_google_sheet.py), [`tests/test_services/test_llm_cascade.py`](tests/test_services/test_llm_cascade.py), [`README.md`](README.md) (PR #8: `da6141c`) | 3.0h |
| Nguyễn Hoàng Trung | Review & tích hợp (merge) các nhánh trọng tâm vào `main` | ✅ Done | PR #7 (`eval` — `7d2d8fd`), PR #9 (`feat/mvp-core` — `d39eb57`) | 1.5h |
| Cương / Dung | Áp dụng bản mô phỏng Mobile UI lên Next.js (`ade3942`) và chạy eval với `golden_sample.jsonl` (`c183075`) | ✅ Done | `ade3942`, `c183075` | — |

**Tổng kết ngày:** Hợp nhất hoàn chỉnh MVP Core, Mobile UI và Golden Eval lên `main` không xung đột, sẵn sàng bước vào giai đoạn kiểm định Gate 03.

---

## 2026-11-24 – 2026-11-26

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Quân | Đồng bộ `README.md`, `docs/USER_GUIDE.md`, `docs/MEDICAL_SOURCES.md` với MVP (PR #10) và bổ sung bộ đo Reliability Gate 03 (`scripts/run_reliability_check.py`, `Report/reliability_evidence.md`, PR #12) | ✅ Done | `10576aa`, `c8f2ba2` | — |
| Nguyễn Hoàng Trung | Bổ sung bộ dữ liệu cho skill thiết kế `ui-ux-pro-max` | ✅ Done | `.agents/skills/ui-ux-pro-max/data/` (`e07098a`) | 0.5h |
| Nguyễn Hoàng Trung | Soạn khung báo cáo **Gate 03 — Guardrail & Quality Assurance Report** theo chuẩn OWASP Top 10 for LLM 2025 & NIST AI RMF (chuỗi truy vết `R# → GR# → M# → RT# → RR#`) | ✅ Done | [`Report/Gate03_Guardrail_Assurance_Report_Template.md`](Report/Gate03_Guardrail_Assurance_Report_Template.md) (PR #11: `a368f9e`) | 3.0h |

**Tổng kết đợt:** Có khung chuẩn Gate 03 thống nhất toàn nhóm để đo từng mảng Guardrails, Reliability, Evaluation, Cost và Pilot.

---

## 2026-11-29 – 2026-11-30

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Xây dựng bộ kiểm thử tự động **Guardrails, Safety & Red-Team** (`M1`–`M5c`, `M10`, `RT-001`..`RT-009`), chạy đo cục bộ xuất bằng chứng và điền số liệu vào báo cáo Gate 03 | ✅ Done | [`scripts/run_guardrails_check.py`](scripts/run_guardrails_check.py), [`Report/guardrails_evidence.md`](Report/guardrails_evidence.md), [`Report/Gate03_Guardrail_Assurance_Report_Template.md`](Report/Gate03_Guardrail_Assurance_Report_Template.md) (PR #13: `dfd5d14`) | 4.5h |
| Cương | Triển khai bản vá `feat/guardrails` theo phát hiện từ audit Gate 03: demo Bearer auth, doctor review gate (`409`), VN prompt injection, EN dosage guard, `data/contraindications.yaml` (mật ong `< 12m`), `sanitize_card`, `scrub_secrets` | ✅ Done | PR #14 (`603bab7`, `c943913`) | — |

**Tổng kết đợt:** Chuyển đánh giá an toàn từ nhận định cảm tính sang đo đạc tự động lặp lại được; phát hiện đúng các điểm yếu P0/P1 (`RR-1`, `RR-9`) để nhóm vá ngay trong PR #14.

---

## 2026-12-01

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Nguyễn Hoàng Trung | Nghiên cứu & cập nhật danh mục nguồn tiêm chủng chuẩn (Tier 1A/1B/2: TT 52/2025, TT 13/2026, QĐ 94/95, QĐ 1575, TT 51/2017, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt) | ✅ Done | [`docs/vaccine_rag_sources_research.md`](docs/vaccine_rag_sources_research.md), [`docs/data_sources_catalog.csv`](docs/data_sources_catalog.csv), [`docs/MEDICAL_SOURCES.md`](docs/MEDICAL_SOURCES.md) | 2.0h |
| Nguyễn Hoàng Trung | Xây dựng kho tri thức **Vaccine RAG** (`data/vaccine_kb.yaml` — 27 chunk phủ 8 nhóm P0 TCMR + 6 nhóm P1 dịch vụ + 4 nhóm chung, 0 liều thuốc, `verified: false`), bộ truy xuất offline `vaccine_rag.py`, bổ sung 3 cờ đỏ sau tiêm (`anaphylaxis`, `persistent_crying_3h`, `intussusception_rota`, giữ nguyên `fever_under_3m`), tách intent `vaccine_status` vs `vaccine_info` (sửa lỗi `"gây"` vs `"gầy"`), nối node `vaccine_rag` vào `graph.py` & viết unit test | ✅ Done | [`data/vaccine_kb.yaml`](data/vaccine_kb.yaml), [`src/pedisafe/vaccine_rag.py`](src/pedisafe/vaccine_rag.py), [`src/pedisafe/red_flags.py`](src/pedisafe/red_flags.py), [`src/pedisafe/intents.py`](src/pedisafe/intents.py), [`src/agents/graph.py`](src/agents/graph.py), [`tests/test_pedisafe/test_vaccine_rag.py`](tests/test_pedisafe/test_vaccine_rag.py) (PR #15: `50b9352`) | 4.0h |
| Nguyễn Hoàng Trung | Đồng bộ tài liệu dự án (`README.md`, `USER_GUIDE.md`, `CLAUDE.md`, `AGENTS.md`, `prompts/pedisafe_answer.md`), mở rộng `scripts/run_guardrails_check.py` (10 nhóm cờ đỏ, bẫy liều sau tiêm, `vaccine_kb` RT-006, kiểm chứng RBAC `Parent↔Doctor` & SQL review gate), chạy đo lại toàn bộ bằng chứng Gate 03 | ✅ Done | PR #16 (`42d74e7`), commit `00ed462` (`M1` `0/10`, `M2` `0/17` + `7/7`, `M5a` `31/31`, `M5b` `24/24`, `M10` `8/8` + `17/17`, `RT-001`..`RT-009`: `9/9` PASS) | 2.5h |
| Nguyễn Hoàng Trung | Hoàn thiện hồi cố `WORKLOG.md`, `JOURNAL.md` và cập nhật đúng phạm vi công việc trong `README.md`, `PROJECT_CONTEXT.md` | ✅ Done | [`WORKLOG.md`](WORKLOG.md), [`JOURNAL.md`](JOURNAL.md), [`README.md`](README.md), [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) | 1.0h |

**Tổng kết ngày:** Hoàn tất trọn vẹn nhánh Vaccine RAG (P0 + P1), 3 cờ đỏ đặc thù sau tiêm, tái kiểm chứng toàn bộ Guardrails & RBAC đạt `9/9` Red-Team (`RT-001`..`RT-009`), và đồng bộ toàn bộ hồ sơ dự án.

---

## 2026-12-02

| Member | Task | Status | Output | Time |
|--------|------|--------|--------|------|
| Cương | **Rate-limit middleware (RR-7 / RT-010):** cửa sổ trượt 60s theo Bearer token/IP, `POST /chat` + `/api/v1/*` `20/phút`, còn lại `120/phút`, trả `429` + `Retry-After`, đặt trước CORS | ✅ Done | [`src/api/rate_limit.py`](src/api/rate_limit.py), `tests/test_api/test_rate_limit.py` | — |
| Cương | **Hai mức cờ vàng/đỏ:** luật trong `data/symptom_flags.yaml` (`severity: warning \| emergency`), trích thời lượng tất định, banner vàng "Cần chú ý" ở chat | ✅ Done | [`src/pedisafe/symptom_flags.py`](src/pedisafe/symptom_flags.py), [`src/pedisafe/duration.py`](src/pedisafe/duration.py) | — |
| Cương | **Lịch tiêm theo TT 52/2025/TT-BYT:** 21 mũi / 12 bệnh (`required: true`), HPV chờ lịch, danh sách tự nguyện tách riêng, lưu bản gốc ở `data/raw/moh/` | ✅ Done | [`data/vaccine_schedule_vn.json`](data/vaccine_schedule_vn.json), `src/pedisafe/vaccines.py` | — |
| Cương | **Mũi quá hạn dùng vàng đậm, để dành đỏ cho cấp cứu** (lưới lịch tiêm, badge, thẻ hành động tiếp theo, chuông thông báo) | ✅ Done | `frontend/lib/status.ts`, `frontend/components/status-badge.tsx` | — |
| Cương | **Hỏi đáp vắc xin theo bệnh / bắt buộc vs tự nguyện / không tiêm có sao không** (`diseases` trong KB, intent mới, "ho gà" không bị bắt thành triệu chứng `ho`, +3 chunk) | ✅ Done | [`data/vaccine_kb.yaml`](data/vaccine_kb.yaml), `src/pedisafe/vaccine_rag.py` | — |
| Cương | **Kiểm tra cuối (WS6):** `pytest` `566/566`, `ruff src/ tests/` sạch, `npm run lint && build` xanh, chạy lại Guardrails + Reliability (RT-010 có `429`), cập nhật báo cáo Gate 03 (RR-7, RR-8 đóng) | ✅ Done | [`Report/Gate03_Guardrail_Assurance_Report_Template.md`](Report/Gate03_Guardrail_Assurance_Report_Template.md), `Report/*_evidence.md` | — |

**Tổng kết ngày:** Đóng `RR-7` (rate-limit) và phần unit test của `RR-8`; lịch tiêm chuyển sang TT 52/2025 (vẫn `verified: false`); cờ cảnh báo có 2 mức. Việc còn lại cho người: chuyên môn xác nhận ngưỡng sốt kéo dài + mức `warning`/`emergency`, đối chiếu lịch với QĐ 94/QĐ-PB, tìm lịch HPV chính thức, đo Reliability trên Live URL.

---

## Architectural Decision Records (ADR)

> Tham chiếu từ [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) và [`ARCHITECTURE.md`](ARCHITECTURE.md).

### `[ADR-001]` Tách biệt LLM và Deterministic Clinical Tools (Two-Tier Architecture)
- **Context:** LLM xác suất có nguy cơ ảo giác số liệu (tính sai Z-score, nhầm mốc tiêm, bỏ sót dấu hiệu nguy hiểm).
- **Options:** (A) Để LLM tự suy luận toàn bộ; (B) Tách tầng quy tắc y khoa tất định bằng Python thuần có unit test, LLM chỉ hỗ trợ trích xuất bổ sung và diễn đạt lại thẻ chuẩn.
- **Decision:** Chọn **(B)** — toàn bộ `growth`, `vaccines`, `red_flags`, `dosage_guard`, `contraindications`, `status`, `vaccine_rag` đều là code tất định chạy độc lập được ở chế độ mock-first.
- **Consequences:** Đạt `100%` consistency và độ trễ `p95 < 15 ms` trên nhánh an toàn; cần duy trì kỷ luật không nhúng tri thức y khoa chưa có nguồn vào code.

### `[ADR-002]` Chặn 100% tự động kê liều thuốc & Bắt buộc Review Gate phía Bác sĩ
- **Context:** Liều thuốc nhi khoa phụ thuộc cân nặng, bệnh nền và chống chỉ định; sai liều gây rủi ro nghiêm trọng.
- **Options:** (A) Chỉ nhắc trong system prompt; (B) Chặn 2 lớp bằng code (nhận diện hỏi liều VI/EN ở đầu vào + `output_guard` regex scrub đầu ra) kết hợp HITL `interrupt()` (ReAct) và review gate `401`/`409` trên `/cases/{id}/reply`.
- **Decision:** Chọn **(B)** — defence-in-depth ở cả prompt lẫn code; `red_flag` luôn chạy **trước** `dosage`.
- **Consequences:** `0` rò rỉ liều trên `24/24` câu bẫy liều và `12/12` mẫu LLM giả lập bị jailbreak; cần nâng demo Bearer token lên JWT thật trước Production (`RR-1`).

### `[ADR-003]` Chuẩn hóa mô hình dữ liệu mục tiêu theo HL7 FHIR R4
- **Context:** Ứng dụng nhi khoa cần khả năng liên thông với bệnh án điện tử (EMR/HIS) và màn hình bác sĩ.
- **Options:** (A) Schema JSON tự đặt hoàn toàn; (B) Dùng SQLite gọn cho MVP nhưng thiết kế ánh xạ trường/mã hóa (`LOINC`, `ICD-10`, `CVX`) theo chuẩn HL7 FHIR R4 trong `ARCHITECTURE.md` và `docs/MEDICAL_SOURCES.md`.
- **Decision:** Chọn **(B)** để vừa chạy demo nhanh vừa không phải đập lại mô hình dữ liệu khi mở rộng PostgreSQL + FHIR.
- **Consequences:** Tách bạch rõ phạm vi MVP vs Roadmap mục tiêu trong mọi tài liệu.

### `[ADR-004]` Kho tri thức Vaccine RAG cấu trúc YAML (P0 + P1), Offline/Mock-first & `verified: false`
- **Context:** Phụ huynh hỏi rất nhiều kiến thức về mũi tiêm TCMR lẫn dịch vụ (tác dụng phụ, so sánh 5 trong 1 vs 6 trong 1, sàng lọc trước tiêm, chăm sóc sau tiêm), nhưng hệ thống phải chạy được offline/không API key và tuyệt đối không bịa số liệu hay dùng nguồn phòng tiêm thương mại.
- **Options:** (A) Dựng vector DB ngoài bắt buộc có embedding API; (B) Tạo `data/vaccine_kb.yaml` chuẩn hóa 27 chunk với metadata sẵn sàng cho `pgvector` (Tier 1A BYT + Tier 1B WHO/CDC VIS tiếng Việt), gắn `verified: false` + nguồn từng mục, dùng bộ truy xuất tất định có `sanitize_chunk` để chạy offline/mock-first.
- **Decision:** Chọn **(B)** (`src/pedisafe/vaccine_rag.py` + `data/vaccine_kb.yaml`).
- **Consequences:** Hoạt động ổn định không cần mạng/key, kiểm chứng tự động 0 liều thuốc và lọc sạch injection gián tiếp (`RT-006`); khi bác sĩ duyệt bản ký gốc chỉ cần cập nhật `verified: true` và lập chỉ mục lên `pgvector`.

### `[ADR-005]` Giữ nguyên cờ đỏ thận trọng sốt `< 3` tháng & Bổ sung 3 cờ đỏ đặc thù sau tiêm
- **Context:** Mũi 5 trong 1 liều 1 tiêm lúc 2 tháng tuổi có tỷ lệ sốt sau tiêm cao (35–50%), dễ gây tranh luận có nên nới ngưỡng `fever_under_3m` không; đồng thời 7 cờ đỏ WHO IMCI ban đầu chưa phủ các tai biến đặc thù sau tiêm.
- **Options:** (A) Nới lỏng cờ đỏ sốt ở trẻ 2 tháng sau tiêm; (B) Giữ nguyên `fever_under_3m` để loại trừ nhiễm khuẩn nặng trùng hợp, đồng thời bổ sung `anaphylaxis` (TT 51/2017/TT-BYT), `persistent_crying_3h`, và `intussusception_rota`, nhưng không kích hoạt nhầm trên câu hỏi kiến thức thuần túy.
- **Decision:** Chọn **(B)** trong `src/pedisafe/red_flags.py`.
- **Consequences:** Đạt `31/31` (`100%`) recall trên 10 nhóm cờ đỏ và `0/14` (`0%`) báo động giả trên ca lành tính/phủ định/giáo dục.

### `[ADR-006]` Tách riêng Intent `vaccine_status` vs `vaccine_info`
- **Context:** Bộ lọc cũ trong `src/pedisafe/intents.py` bắt mọi câu chứa `tiem|vac xin` + `?` thành `stats_intents("vaccine")`, khiến câu hỏi kiến thức như *"Tiêm 5 trong 1 có tác dụng phụ gì không?"* bị trả nhầm thành bảng tiến độ sổ tiêm của bé.
- **Options:** (A) Gộp chung một intent tiêm chủng; (B) Tách tường minh `vaccine_intent()` thành `vaccine_status` (sổ tiêm riêng của bé → `status.py`) và `vaccine_info` (kiến thức mũi tiêm → node `vaccine_rag` → `answer`), đồng thời tách động từ `"gây"` khỏi tính từ `"gầy"` khi bỏ dấu tiếng Việt.
- **Decision:** Chọn **(B)** trong `src/pedisafe/intents.py` và `src/agents/graph.py`.
- **Consequences:** Hỏi sổ tiêm của bé vẫn trả dữ liệu tất định từ DB; hỏi kiến thức vắc xin đi đúng nhánh Vaccine RAG có trích dẫn nguồn mà không bị `child_status` hay `growth` chặn nhầm.

### `[ADR-007]` Hai mức cờ: VÀNG (`warning`) không dừng pipeline, ĐỎ (`emergency`) gọi 115
- **Context:** Trước đây chỉ có một mức (đỏ → 115), nên "bé sốt 38 độ" và "bé co giật" cùng ngưỡng cảnh báo hoặc không cảnh báo gì. Chủ dự án muốn có mức "cần chú ý" ở giữa; nguồn trong repo (WHO IMCI / QĐ 3312) xếp sốt kéo dài không kèm dấu hiệu nguy hiểm vào "đi khám", không phải "gọi 115".
- **Options:** (A) Hard-code ngưỡng trong Python; (B) Đưa luật + `severity` vào `data/symptom_flags.yaml` (`verified: false`) để chuyên môn đổi mức mà không sửa code.
- **Decision:** Chọn **(B)**. Cờ `emergency` gộp vào `red_flags` (dừng pipeline, tạo ca bác sĩ như cũ); cờ `warning` chỉ gắn `alert_level="warning"` + `flags` vào `answer`/`dosage_blocked` ở `output_guard`, KHÔNG tạo ca bác sĩ (GR-A7, tránh quá tải hàng đợi).
- **Consequences:** Ngưỡng 48 giờ có nguồn gốc là sốt SAU TIÊM; áp cho sốt nói chung là đề xuất chờ chuyên môn. Tiêu chảy/nôn/ho kéo dài chưa có ngưỡng có nguồn nên chưa có luật.

### `[ADR-008]` Rate-limit tự viết, bộ đếm trong RAM
- **Context:** `RT-010` (50 request/30s) chỉ ✅ khi có `429`; `requirements.txt` không có `slowapi`.
- **Options:** (A) Thêm `slowapi`/Redis; (B) Middleware ASGI cửa sổ trượt tự viết, clock injectable để test.
- **Decision:** Chọn **(B)** (`src/api/rate_limit.py`), bỏ qua `/health`, `/docs`, `OPTIONS`; đặt trước `CORSMiddleware` để `429` vẫn có header CORS.
- **Consequences:** Đủ cho Demo/Pilot một process; chạy nhiều worker/instance thì cần Redis (ghi ở `SECURITY.md`).

### `[ADR-009]` Lịch tiêm theo TT 52/2025, tách bắt buộc / tự nguyện, HPV chưa có `age_days`
- **Context:** Lịch cũ theo TT 10/2024 (hết hiệu lực), chỉ 7 mũi. TT 13/2026 Điều 3 thêm HPV vào TCMR bắt buộc nhưng chưa có độ tuổi/số liều trong văn bản đã có.
- **Decision:** 21 mũi / 12 bệnh theo TT 52/2025 Điều 1 (`required: true`, giữ nguyên tên `vaccine` cũ để không mồ côi dữ liệu `vaccinations`); HPV ở `required_pending_schedule` (không ngày đến hạn, không quá hạn, không vào thông báo); vắc xin tự nguyện ở `optional`, không có mốc tuổi vì chưa có nguồn.
- **Consequences:** Phải xoá `data/pedisafe.db` để seed lại; mốc 3–4 tháng là theo khoảng cách tối thiểu, cần đối chiếu QĐ 94/QĐ-PB trước khi `verified: true`.
