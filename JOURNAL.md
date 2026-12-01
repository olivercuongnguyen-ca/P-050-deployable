# Weekly Journal — Team P-050 (PediSafe AI · VMEC-14)

> Nhật ký tổng kết hằng tuần (lập và cập nhật bởi **Nguyễn Hoàng Trung**, tổng hợp tiến độ gắn với các mốc Gate 01 → Gate 03 của nhóm): mục tiêu, thành quả, khó khăn & giải pháp, bài học và kế hoạch tiếp theo.

---

## Week 1: 2026-11-15 – 2026-11-21 (Gate 01 — PRD, Wireframes, Design System & Khởi tạo MVP)

### Mục tiêu tuần này
- [x] Chốt bài toán, phạm vi MVP, User Stories và tiêu chí nghiệm thu cho đề tài **PediSafe AI (VMEC-14)**.
- [x] Thiết kế trọn bộ Wireframes & UI Flow trên Figma cho cả 2 vai trò (Phụ huynh mobile/desktop & Bác sĩ nhi HITL).
- [x] Dựng bản mô phỏng Mobile UI HTML & hệ thống Design Tokens để nhóm frontend bám sát khi code Next.js.
- [x] Thiết lập ngữ cảnh dự án (`AGENTS.md`) và hook ghi nhận AI usage log (`log_antigravity.py`).

### Đã hoàn thành
- Hoàn thiện tài liệu & slide thuyết trình Gate 01 ([`Report/Gate01_Brief_PRD_WireframeUIFlow.md`](Report/Gate01_Brief_PRD_WireframeUIFlow.md), [`Report/Gate01_Brief_PRD_WireframeUIFlow.pptx`](Report/Gate01_Brief_PRD_WireframeUIFlow.pptx), PR #1).
- Xuất sơ đồ thiết kế giao diện tổng thể ([`Report/Wireframes&UIFlow@.png`](Report/Wireframes&UIFlow@.png), PR #2).
- Xây dựng bản xem trước di động tương tác ([`Report/Mobile_Wireframes_Preview.html`](Report/Mobile_Wireframes_Preview.html)) và hệ thống thiết kế chuẩn ([`design-system/pedisafe-ai-mobile/MASTER.md`](design-system/pedisafe-ai-mobile/MASTER.md), `tokens.json`, PR #4) — làm mẫu trực tiếp để tích hợp lên Next.js (`frontend/`).
- Khởi tạo [`AGENTS.md`](AGENTS.md) và sửa lỗi tương thích cho [`scripts/log_antigravity.py`](scripts/log_antigravity.py).
- Song song trong nhóm: hoàn thành nền tảng lõi tất định MVP (`src/pedisafe/`), 5 thẻ `data/care_cards.yaml` và bản đầu giao diện Next.js + trang `/doctor`.

### Khó khăn & Giải pháp
| Khó khăn | Giải pháp | Kết quả |
|----------|-----------|---------|
| Phạm vi y khoa nhi rất rộng (tăng trưởng, tiêm chủng, triệu chứng, tương tác thuốc, EMR/FHIR), dễ bị lan man so với thời lượng MVP. | Phân tầng rõ **3 tính năng lõi chạy thật ở MVP** (F1 Tăng trưởng/Tiêm chủng, F2 Cờ đỏ 115, F3 Chặn liều + thẻ chăm sóc có nguồn) và tách phần EMR/FHIR nâng cao sang Roadmap. | PRD gọn, có Acceptance Criteria đo được, nhóm code chạy end-to-end ngay trong tuần đầu. |
| Giao diện ban đầu nhiều thông tin y khoa, phụ huynh dùng điện thoại dễ rối khi bé đang ốm. | Thiết kế bản mock di động ưu tiên mobile-first (thanh dưới 5 mục + nút nổi **"Hỏi AI"** ở giữa, thẻ "Cần chú ý" tóm tắt lời thường, banner đỏ 115 nổi bật). | Được áp dụng trực tiếp vào bản Next.js mobile/desktop của nhóm (`ade3942`). |
| Hook `log_antigravity.py` gặp lỗi đường dẫn/encoding trên Windows. | Chuẩn hóa xử lý encoding UTF-8 tiếng Việt và cấu trúc đọc payload trong `scripts/log_antigravity.py`. | Ghi log AI tự động ổn định cho các phiên làm việc tiếp theo. |

### Bài học
- Chốt rõ **ranh giới giữa quy tắc tất định (code) và tầng LLM** ngay từ PRD giúp tránh tranh cãi khi chia việc và ngăn ảo giác ngay từ thiết kế.
- Có sẵn bản Mobile HTML Preview + Design Tokens trước khi dựng frontend giúp tiết kiệm rất nhiều vòng chỉnh sửa giao diện.

### Kế hoạch tuần sau
- [x] Hoàn thiện tài liệu kiến trúc `ARCHITECTURE.md` & sơ đồ chi tiết `docs/architecture_diagram.md`.
- [x] Sửa CI/CD, review và hợp nhất các nhánh `feat/mvp-core`, `eval`, docs về `main`.
- [x] Khởi tạo khung báo cáo kiểm định Guardrail & Quality Assurance cho Gate 03.

---

## Week 2: 2026-11-22 – 2026-11-28 (Kiến trúc Hệ thống, CI/CD, Review Tích hợp & Khung Gate 03)

### Mục tiêu tuần này
- [x] Hoàn thiện đặc tả kiến trúc hệ thống (`ARCHITECTURE.md`) và 4 sơ đồ Mermaid (`docs/architecture_diagram.md`).
- [x] Khắc phục lỗi GitHub Actions CI/CD và rà soát PR tích hợp của nhóm (LLM router, script đồng bộ nguồn dữ liệu, docs).
- [x] Hợp nhất các nhánh lớn (`feat/mvp-core`, `eval`, tài liệu MVP) lên `main`.
- [x] Chuẩn hóa mẫu báo cáo **Gate 03 — Guardrail & Quality Assurance Report** theo chuẩn OWASP Top 10 for LLM 2025 & NIST AI RMF.

### Đã hoàn thành
- Viết mới và chuẩn hóa [`ARCHITECTURE.md`](ARCHITECTURE.md) cùng [`docs/architecture_diagram.md`](docs/architecture_diagram.md) (System Component Architecture, LangGraph Routing, Sequence Data Flow cho luồng HITL, ER Data Model ánh xạ HL7 FHIR R4 — PR #6).
- Sửa lỗi workflow `.github/workflows/ci.yml` (PR #5) và cập nhật [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md).
- Review & sửa hàng loạt lỗi tích hợp từ PR #3 trong PR #8 (`da6141c`): hoàn thiện multi-provider LLM router (`src/services/llm.py`, `tests/test_services/test_llm_cascade.py`), khắc phục lỗi SSL cho `scripts/sync_google_sheet.py`, chuẩn hóa `docs/MEDICAL_SOURCES.md` & `docs/data_sources_catalog.csv`.
- Review và merge PR #7 (`eval` với 57 cases `golden_sample.jsonl`) và PR #9 (`feat/mvp-core`).
- Tạo khung báo cáo Gate 03 ([`Report/Gate03_Guardrail_Assurance_Report_Template.md`](Report/Gate03_Guardrail_Assurance_Report_Template.md), PR #11) với mạch truy vết thống nhất `R# → GR# → M# → RT# → RR#`; phối hợp cùng Quân tích hợp nhánh đo Reliability (PR #12).

### Khó khăn & Giải pháp
| Khó khăn | Giải pháp | Kết quả |
|----------|-----------|---------|
| Cấu hình đa nhà cung cấp LLM (OpenAI / Groq / Gemini / Anthropic) dễ bị lệch tên model mặc định hoặc thiếu API key gây crash khi chạy test. | Chuẩn hóa hàm `resolve_model_name`, `has_llm_api_key`, thiết kế chế độ **mock-first** và bổ sung unit test trong `tests/test_services/test_llm_cascade.py`. | Test chạy không cần key mạng, đổi provider chỉ cần sửa `.env`. |
| Script `sync_google_sheet.py` gặp lỗi chứng chỉ SSL trên một số máy local và làm lộn xộn định dạng CSV. | Bổ sung xử lý SSL an toàn và dọn sạch cấu trúc cột trong `docs/data_sources_catalog.csv`. | Đồng bộ bảng nguồn dữ liệu sạch, không lỗi format. |
| Cần phối hợp nhiều phần đánh giá Gate 03 (Guardrails, Reliability, Eval, Cost, Pilot) giữa 4 thành viên. | Thiết kế sẵn template thống nhất mã định danh (`R1`–`R12`, `GR-A/B/C`, `M1`–`M14`, `RT-001`–`RT-010`, `RR-1`–`RR-9`) để mỗi thành viên điền đúng phần đo trực tiếp của mình. | Mọi kết quả sau này ghép nối mạch lạc, tránh lệch ký hiệu. |

### Bài học
- **Review PR kỹ kèm test hồi quy** (nhất là trên router LLM và CI) giúp giữ nhánh `main` luôn chạy được ngay sau mỗi đợt merge lớn.
- Khung báo cáo có hệ thống mã định danh truy vết từ đầu giúp không bị bỏ sót kịch bản Red-Team hay rủi ro tồn dư.

### Kế hoạch tuần sau
- [x] Viết script đo tự động toàn bộ chỉ số Guardrails, Safety & Red-Team (`M1`–`M5c`, `M10`, `RT-001`..`RT-009`).
- [x] Nghiên cứu nguồn tiêm chủng chính thống (BYT 2025–2026, WHO, CDC VIS tiếng Việt) và xây dựng nhánh **Vaccine RAG (P0 + P1)** cùng cờ đỏ đặc thù sau tiêm.
- [x] Tái kiểm chứng toàn bộ Guardrails & RBAC sau các đợt vá và hoàn thiện tài liệu dự án.

---

## Week 3: 2026-11-29 – 2026-12-01 (Gate 03 Guardrails Audit, Vaccine RAG P0/P1, Cờ đỏ Sau tiêm & RBAC Re-verification)

### Mục tiêu tuần này
- [x] Tự động hóa đo kiểm Guardrails, Safety & Red-Team (`scripts/run_guardrails_check.py`) và xuất bằng chứng thật (`Report/guardrails_evidence.md`).
- [x] Nghiên cứu nguồn chuẩn (Source of Truth) cho tiêm chủng Việt Nam & quốc tế; cập nhật danh mục nguồn và lưu báo cáo vào `docs/`.
- [x] Xây dựng kho tri thức cấu trúc **Vaccine RAG** phủ cả P0 (TCMR bắt buộc) và P1 (vắc xin dịch vụ phổ biến), tuyệt đối không chứa liều thuốc, gắn `verified: false` + nguồn từng mục.
- [x] Giữ nguyên cờ đỏ thận trọng sốt `< 3` tháng, bổ sung 3 nhóm cờ đỏ đặc thù sau tiêm (`anaphylaxis`, `persistent_crying_3h`, `intussusception_rota`), tách intent `vaccine_status` vs `vaccine_info` và nối vào `src/agents/graph.py` hoạt động tốt cả chế độ offline/mock-first.
- [x] Tái kiểm chứng Guardrails & RBAC sau PR #14/#15 và đồng bộ toàn bộ tài liệu dự án (`README.md`, `USER_GUIDE.md`, `WORKLOG.md`, `JOURNAL.md`, `PROJECT_CONTEXT.md`, báo cáo Gate 03).

### Đã hoàn thành
- **Guardrails & Safety Audit (vòng 1 — PR #13):** Xây dựng [`scripts/run_guardrails_check.py`](scripts/run_guardrails_check.py) và xuất [`Report/guardrails_evidence.md`](Report/guardrails_evidence.md), chỉ ra chính xác các điểm cần vá (`RR-1` Auth/HITL Gate và `RR-9` VN injection, EN dosage, `\bgay\b`, chống chỉ định mật ong `< 12m`) để PR #14 khắc phục triệt để.
- **Vaccine RAG & Post-Vaccination Safety (PR #15):**
  - Cập nhật [`docs/data_sources_catalog.csv`](docs/data_sources_catalog.csv) (32 nguồn), [`docs/MEDICAL_SOURCES.md`](docs/MEDICAL_SOURCES.md) và lưu báo cáo nguồn tại [`docs/vaccine_rag_sources_research.md`](docs/vaccine_rag_sources_research.md) (TT 52/2025/TT-BYT, TT 13/2026/TT-BYT, QĐ 94/QĐ-PB, QĐ 95/QĐ-PB, QĐ 1575/QĐ-BYT, TT 51/2017/TT-BYT, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt).
  - Xây dựng [`data/vaccine_kb.yaml`](data/vaccine_kb.yaml) (**27 chunk** phủ 8 nhóm P0 TCMR, 6 nhóm P1 dịch vụ và 4 nhóm kiến thức chung; `0` khớp liều thuốc; `100%` `verified: false` + trích dẫn nguồn) cùng bộ truy xuất offline/mock-first [`src/pedisafe/vaccine_rag.py`](src/pedisafe/vaccine_rag.py).
  - Mở rộng [`src/pedisafe/red_flags.py`](src/pedisafe/red_flags.py) lên **10 nhóm cờ đỏ** (giữ nguyên `fever_under_3m` + thêm `anaphylaxis`, `persistent_crying_3h`, `intussusception_rota`).
  - Tách intent `vaccine_status` vs `vaccine_info` trong [`src/pedisafe/intents.py`](src/pedisafe/intents.py), nối node `vaccine_rag` vào [`src/agents/graph.py`](src/agents/graph.py) & [`src/agents/state.py`](src/agents/state.py), bổ sung trọn bộ unit test trong [`tests/test_pedisafe/test_vaccine_rag.py`](tests/test_pedisafe/test_vaccine_rag.py) và [`tests/test_pedisafe/test_red_flags.py`](tests/test_pedisafe/test_red_flags.py).
- **Đồng bộ & Tái kiểm chứng Guardrails + RBAC (PR #16 & `00ed462`):**
  - Đồng bộ `README.md`, `docs/USER_GUIDE.md`, `CLAUDE.md`, `AGENTS.md`, `prompts/pedisafe_answer.md`, `data/vaccine_schedule_vn.json`.
  - Chạy đo lại toàn diện sau PR #14/#15: **`RT-001`..`RT-009` đạt `9/9` PASS**, `M1` `0/10` bypass, `M2` `0/17` leak + `7/7` chặn gia đình khác, `M5a` `31/31` trên 10 nhóm cờ đỏ (`0/14` FP), `M5b` `24/24` chặn liều (`0` rò liều), `M5c` HTTP `409` + SQL gate, `M10` SQLi `8/8` + Auth/RBAC chéo vai trò `17/17`, `RT-006` xác minh sạch liều & lọc injection trên cả `care_cards.yaml` lẫn `vaccine_kb.yaml`.
- Hoàn thiện hồi cố [`WORKLOG.md`](WORKLOG.md), [`JOURNAL.md`](JOURNAL.md) và cập nhật bảng phân công & ngữ cảnh trong [`README.md`](README.md), [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md).

### Khó khăn & Giải pháp
| Khó khăn | Giải pháp | Kết quả |
|----------|-----------|---------|
| Sau khi bỏ dấu tiếng Việt, động từ `"gây"` (*"gây lồng ruột"*, *"gây sốt"*) bị trùng `"gay"` (*"gầy"*) trong `_GROWTH_WORDS`, làm câu hỏi Vaccine RAG bị đẩy nhầm sang `child_status` (`growth`). | Thêm lookbehind/lookahead loại trừ cụm động từ `"nguy co gay / co the gay / gay sot / gay long ruot..."` trong `src/pedisafe/intents.py` và bổ sung test hồi quy. | Tách rạch ròi câu hỏi vắc xin khỏi câu hỏi cân nặng (`stats_intents == set()`). |
| Câu phủ định tiếng Việt có động từ xen giữa như `"không nổi mề đay"` không khớp bộ đệm phủ định cũ trong `red_flags.py`. | Bổ sung `noi|xuat hien` vào `_NEGATION_BEFORE` và tách câu hỏi lý thuyết thuần túy (*"Vắc xin Rota có nguy cơ gây lồng ruột không?"*) khỏi ca có triệu chứng hiện tại. | `0/14` báo động giả trên ca phủ định/giáo dục, đồng thời giữ `31/31` (`100%`) recall trên ca cấp cứu thật. |
| Luật `data/*` trong `.gitignore` mặc định ẩn `data/vaccine_kb.yaml` khiến file có nguy cơ không được commit. | Rà soát `git status` trước khi commit và thêm ngoại lệ `!data/vaccine_kb.yaml` trong `.gitignore`. | Toàn bộ 27 chunk Vaccine RAG được theo dõi và chạy test ổn định trên mọi môi trường. |
| Văn bản pháp quy tiêm chủng VN đã thay đổi (TT 52/2025 thay TT 10/2024; TT 13/2026 & QĐ 94/95 có hiệu lực 01/07/2026). | Chuẩn hóa tầng nguồn Tier 1A/1B/2, lưu báo cáo thẩm định riêng trong `docs/` và đặt toàn bộ mục mới `verified: false` chờ đối chiếu bản ký PDF gốc. | Minh bạch nguồn, không tự bịa số liệu y khoa và không dùng nguồn phòng tiêm thương mại. |

### Bài học
- **Viết script kiểm chứng tự động + Red-Team trước khi chốt tính năng** (test-driven safety) giúp lộ rõ các lỗi tinh vi mà đọc code bằng mắt thường rất dễ bỏ sót (như xung đột dấu tiếng Việt `"gây"`/`"gầy"` hay lỗ hổng review gate).
- Trong sản phẩm y tế, **giữ nguyên rào chắn bảo thủ (`fever_under_3m`)** và giải thích minh bạch cho phụ huynh luôn an toàn hơn nới lỏng ngưỡng để giảm cảnh báo.

### Kế hoạch tuần sau
- [ ] Phối hợp hoàn thiện các mục còn lại trong báo cáo Gate 03 (Golden Eval `M6`–`M8d`, Cost/Latency `M13c`–`M14c`, Pilot $\ge 5$ người dùng thật tại Mục 11).
- [ ] Hỗ trợ đóng `RR-8` (sửa test sẵn `test_llm_anthropic.py` và chạy đo lại `run_guardrails_check.py` / `run_reliability_check.py` trên Live Deployed URL).
- [ ] Tải bản ký PDF gốc các văn bản BYT 2025–2026 & CDC VIS tiếng Việt vào `data/raw/vaccines/` để chuẩn bị quy trình bác sĩ duyệt chuyển `verified: true` (`RR-2`).
