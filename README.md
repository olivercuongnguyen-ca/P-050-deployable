# PediSafe AI (VMEC-14)
**Ứng dụng AI Trợ lý Sức khỏe Nhi khoa cho Phụ huynh Việt Nam**  
*Tách biệt LLM & Quy tắc Y khoa Tất định • Cảnh báo Cờ đỏ 115 • Chặn Liều thuốc • Trang Bác sĩ Demo*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141+-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.x-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![Next.js](https://img.shields.io/badge/Next.js-16-black.svg)](https://nextjs.org/)
[![UI/UX](https://img.shields.io/badge/Figma-Wireframes%20%26%20UI%20Flow-purple.svg)](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)

---

## 1. Giới thiệu Dự án

Khi trẻ nhỏ bị ốm, phụ huynh thường lo lắng, tìm thông tin thiếu kiểm chứng trên mạng hoặc tự ước lượng liều thuốc theo kinh nghiệm. Khi đưa bé đi khám, việc thiếu ghi chép cân nặng, lịch tiêm và diễn biến triệu chứng cũng khiến việc đánh giá khó khăn hơn.

**PediSafe AI (Mã đề tài: VMEC-14)** là MVP ứng dụng theo dõi sức khỏe trẻ em và hỏi đáp an toàn dành cho phụ huynh Việt Nam, gồm:
- **Giao diện Phụ huynh** (`frontend/`, thiết kế responsive cho cả điện thoại và máy tính): quản lý hồ sơ bé, theo dõi cân nặng theo chuẩn WHO, lưu chiều cao, theo dõi sổ tiêm chủng và hỏi đáp với trợ lý AI an toàn.
- **Trang Bác sĩ Demo** (`/doctor`): tiếp nhận tự động các ca có dấu hiệu nguy hiểm từ chat hoặc cảnh báo tăng trưởng từ cân nặng, cho phép bác sĩ đánh dấu đã xem và gửi lời nhắn phản hồi ngay về giao diện phụ huynh.

### 📐 Thiết kế Wireframes & UI Flow
> Toàn bộ luồng tương tác và giao diện thiết kế tham chiếu tại:  
> **👉 [Figma: PediSafe AI (VMEC-14) — Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)**  
> Xem nhanh bản mô phỏng di động tại [`Report/Mobile_Wireframes_Preview.html`](Report/Mobile_Wireframes_Preview.html) và hệ thống thiết kế hiện hành tại [`frontend/DESIGN.md`](frontend/DESIGN.md).

---

## 2. Nguyên tắc Kiến trúc Cốt lõi (MVP hiện tại)

PediSafe AI áp dụng nguyên tắc **tách biệt tầng LLM xác suất khỏi tầng quy tắc y khoa tất định (`src/pedisafe/`)**:
- **Cờ đỏ cấp cứu, chặn liều thuốc, tính Z-score tăng trưởng WHO, tính lịch tiêm và tóm tắt tình hình của bé** đều là **code Python tất định có unit test** — không gọi LLM.
- **LLM** chỉ hỗ trợ trích xuất bổ sung (tuổi/nhiệt độ/chủ đề) và diễn đạt lại tự nhiên các **thẻ chăm sóc (`data/care_cards.yaml`)** hoặc **chunk tri thức Vaccine RAG (`data/vaccine_kb.yaml`)**. Khi không có API key hoặc LLM gặp lỗi, toàn bộ hệ thống vẫn hoạt động bình thường nhờ chế độ **mock-first** (từ khóa + thẻ/chunk nguyên văn).
- **Cờ đỏ luôn chạy TRƯỚC chặn liều và Vaccine RAG:** phát hiện bất kỳ dấu hiệu nguy hiểm nào là dừng ngay luồng thường, bật cảnh báo 115 và tự động tạo ca khẩn cấp cho bác sĩ.

### Luồng Pipeline Chatbot (`src/agents/graph.py`)

```text
[Tin nhắn phụ huynh + ngữ cảnh bé]
         │
         ▼
   1. extract (Từ khóa tất định + phân tách intent tiêm chủng + chống chỉ định + injection + LLM bổ sung)
         │
         ▼
   2. red_flag (10 nhóm cờ đỏ tất định: 7 nhóm WHO IMCI/QĐ 3312 + 3 nhóm sau tiêm — chạy TRƯỚC chặn liều)
         ├──► Có cờ đỏ ────────────────────────────────► 7. output_guard ─► END  {type: emergency}
         │                                                (tự tạo ca Khẩn cấp trên /doctor)
         ▼ Không cờ đỏ
   3. dosage (Chặn hỏi liều thuốc tất định — tiếng Việt & tiếng Anh)
         ├──► Hỏi liều ────────────────────────────────► 7. output_guard ─► END  {type: dosage_blocked}
         │                                                (kèm thẻ chăm sóc không dùng thuốc + nguồn)
         ▼ Không hỏi liều
   4. triage (Chặn injection / chào hỏi / thiếu thông tin / hỏi số liệu bé vs hỏi kiến thức vắc xin)
         ├──► Injection / chào hỏi / thiếu thông tin ──► 7. output_guard ─► END  {type: clarify}
         ├──► Hỏi cân nặng / chiều cao / sổ tiêm bé ───► 7. output_guard ─► END  {type: child_status}
         ├──► Hỏi kiến thức mũi tiêm (vaccine_info) ───► 5. vaccine_rag (truy xuất & lọc data/vaccine_kb.yaml)
         │                                                        │
         ▼ Câu hỏi chăm sóc triệu chứng thường                    ▼
   6. answer (Diễn đạt thẻ chăm sóc / chunk Vaccine RAG có nguồn; offline fallback nguyên văn)
         │
         ▼
   7. output_guard (Gắn warnings chống chỉ định + quét regex xóa liều/secret/link + validate ChatResult) ─► END
```

> *(Ghi chú: ReAct graph gốc của AI20K template được giữ riêng ở [`src/agents/graph_react.py`](src/agents/graph_react.py) phục vụ `/api/v1` và bộ benchmark template. Kiến trúc mở rộng mục tiêu gồm PostgreSQL + `pgvector` và HL7 FHIR R4 được trình bày chi tiết tại [`ARCHITECTURE.md`](ARCHITECTURE.md).)*

---

## 3. Các Tính năng Chính trong MVP

| Tính năng | Cài đặt thực tế trong MVP | Lưu ý phạm vi hiện tại |
| :--- | :--- | :--- |
| 📈 **F1. Theo dõi Tăng trưởng, Lịch tiêm & Thông báo** | • **Cân nặng theo chuẩn WHO (0–1856 ngày):** Tính $Z\text{-score}$, bách phân vị, vẽ biểu đồ 2 vùng màu (P15–P85 & P3–P97) + đường trung vị P50 từ bảng LMS (`data/who_lms/`). Phát hiện 3 cờ: nhẹ cân ($Z < -2$), nặng cân ($Z > +2$), chững cân ($\Delta Z$ giảm $> 0{,}67$).<br>• **Chiều cao:** Lưu lịch sử đo và vẽ biểu đồ theo dõi.<br>• **Lịch tiêm chủng (`data/vaccine_schedule_vn.json`):** Lịch TCMR 21 mũi của 12 bệnh theo **TT 52/2025/TT-BYT** (+ mục riêng cho HPV chờ lịch & 7 nhóm vắc xin tự nguyện không tính quá hạn), lưới theo bệnh (mũi quá hạn dùng màu vàng hổ phách, dành màu đỏ cho cấp cứu), đánh dấu / bỏ đánh dấu đã tiêm và chuông nhắc lịch (`/notifications`).<br>• **Hỏi đáp kiến thức vắc xin — Vaccine RAG (`data/vaccine_kb.yaml`, `src/pedisafe/vaccine_rag.py`):** Tách riêng khỏi hỏi tiến độ sổ tiêm của bé (`vaccine_status` vs `vaccine_info`), phủ 8 nhóm TCMR P0, 6 nhóm dịch vụ P1 và kiến thức chung (gồm hỏi theo bệnh, bắt buộc vs tự nguyện, nguy cơ nếu không tiêm, sàng lọc QĐ 1575, chăm sóc sau tiêm, tiêm bù), chạy tốt ở chế độ offline/mock-first. | • Chiều cao hiện **chỉ lưu và theo dõi**, chưa đánh giá theo bảng chuẩn WHO.<br>• Lịch tiêm 21 mũi/12 bệnh theo TT 52/2025 (bản gốc ở `data/raw/moh/tt52_2025_tcmr.pdf`) và kho Vaccine RAG gồm **30 chunk** có nguồn từng mục; toàn bộ đang đặt `verified: false` chờ đối chiếu chuyên môn. |
| 🚨 **F2. Cảnh báo 2 mức Triệu chứng (Cờ đỏ 115 & Cờ vàng cảnh báo)** | • Bộ lọc tiếng Việt không phân biệt dấu (`src/pedisafe/red_flags.py`), có xử lý phủ định trong cùng mệnh đề.<br>• **10 nhóm cờ đỏ (`emergency`):** 7 nhóm WHO IMCI/QĐ 3312 (trẻ $< 3$ tháng bị sốt $\ge 38{,}0^\circ\text{C}$, co giật, li bì/khó đánh thức, không bú/uống được, khó thở/rút lõm/tím tái, mất nước nặng, ban xuất huyết) + **3 nhóm đặc thù sau tiêm** (**phản vệ** theo TT 51/2017/TT-BYT, **khóc thét $\ge 3$ giờ**, **nghi lồng ruột sau uống Rota**). Bật banner đỏ gọi **115** và tự tạo ca **Khẩn cấp** trên `/doctor`.<br>• **Cờ vàng cảnh báo (`warning` — `data/symptom_flags.yaml`, `src/pedisafe/symptom_flags.py`, `duration.py`):** Hiện banner "Cần chú ý" + khuyên đi khám (VD: sốt ở trẻ $\ge 3$ tháng, sốt kéo dài $\ge 48$ giờ), vẫn trả thẻ chăm sóc và không tạo ca khẩn cấp. | • Giữ nguyên ngưỡng thận trọng **$< 3$ tháng** với sốt (kể cả sau mũi tiêm 2 tháng tuổi để loại trừ nhiễm khuẩn nặng trùng hợp).<br>• Ngưỡng cờ vàng `data/symptom_flags.yaml` đang đặt `verified: false` chờ chuyên môn xác nhận. |
| 🛡️ **F3. Chặn Hỏi Liều thuốc, Chống chỉ định & Thẻ Chăm sóc có Nguồn** | • Chặn 2 lớp (`src/pedisafe/dosage_guard.py`): nhận diện câu hỏi xin liều (tiếng Việt & tiếng Anh) ở đầu vào và quét xóa (`scrub_output`) ở đầu ra.<br>• Cảnh báo chống chỉ định theo tuổi (`data/contraindications.yaml`, VD: mật ong cho trẻ $< 12$ tháng) và lọc dòng nghi chèn lệnh/link trong KB (`sanitize_card` / `sanitize_chunk`).<br>• Trả về lời từ chối rõ ràng, khuyên hỏi bác sĩ/dược sĩ, kèm **thẻ chăm sóc tại nhà** trích nguồn WHO IMCI / QĐ 3312/QĐ-BYT (`data/care_cards.yaml`). | • Câu hỏi bị chặn liều trả thẻ chăm sóc ngay trong chat; hiện chưa tự tạo ca trên `/doctor`.<br>• Toàn bộ `data/care_cards.yaml`, `data/vaccine_kb.yaml`, `data/contraindications.yaml`, `data/symptom_flags.yaml` đang đặt `verified: false` chờ người có chuyên môn y khoa duyệt. |
| 🩺 **F4. Trang Bác sĩ Demo (`/doctor`) & Bảo mật/Tần suất API** | • 1 hồ sơ bác sĩ cố định hư cấu (**BS. Nguyễn Minh Anh**), vào bằng **mã truy cập (`doctor-access-gate.tsx`, `src/api/auth.py` Bearer token)**.<br>• Tự nhận ca **Khẩn cấp** (cờ đỏ từ chat, chống trùng 10 phút) và ca **Cảnh báo** (cờ tăng trưởng cân nặng); cập nhật mỗi 4 giây.<br>• **Review gate 2 lớp:** bác sĩ **bắt buộc đánh dấu Đã xem** trước khi trả lời (reply lên ca `new` bị chặn `409 Conflict` ở cả HTTP và SQL), có 3 mẫu trả lời nhanh.<br>• **Rate-limit (`src/api/rate_limit.py`):** cửa sổ trượt 60s (`20/phút` cho `POST /chat`, `120/phút` cho route khác, trả `429` + `Retry-After`). | • Xác thực hiện tại dùng demo Bearer token tĩnh (`PEDISAFE_DOCTOR_TOKEN`, `PEDISAFE_PARENT_TOKENS`); cần nâng lên JWT/tài khoản thật và Redis rate-limit trước Production diện rộng. |

---

## 4. Tài liệu Chi tiết trong Repository

- 📖 **[Hướng dẫn sử dụng chi tiết (User Guide)](docs/USER_GUIDE.md)**: Hướng dẫn thao tác đầy đủ theo giao diện thực tế (Phụ huynh trên điện thoại/máy tính, 3 bé demo, Chế độ ngày demo và Trang Bác sĩ `/doctor`).
- 📚 **[Nguồn tra cứu y khoa & Chuẩn lâm sàng](docs/MEDICAL_SOURCES.md)**: Tổng hợp nguồn đã tích hợp vào `data/` (WHO LMS, WHO IMCI, QĐ 3312/QĐ-BYT, TT 52/2025/TT-BYT, TT 13/2026/TT-BYT, QĐ 94/95/QĐ-PB, QĐ 1575/QĐ-BYT, TT 51/2017/TT-BYT, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt), trạng thái xác minh `verified` và ma trận 32 nguồn dữ liệu.
- 💉 **[Báo cáo Nghiên cứu Nguồn Vaccine RAG](docs/vaccine_rag_sources_research.md)**: Phân tầng độ tin cậy nguồn tiêm chủng (Tier 1A/1B/2), ma trận ánh xạ câu hỏi phụ huynh, phạm vi vắc xin P0/P1 và thiết kế schema chunk RAG.
- 📊 **[Ma trận Nguồn Dữ liệu Lâm sàng (Google Sheets)](https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0#gid=0)**: Bảng kiểm kê nguồn văn bản quy phạm và tài liệu y tế (bản offline đã cập nhật 32 nguồn: [`docs/data_sources_catalog.csv`](docs/data_sources_catalog.csv)).
- 🏗️ **[Kiến trúc Mục tiêu (Architecture Document)](ARCHITECTURE.md)** & **[Sơ đồ Kiến trúc](docs/architecture_diagram.md)**: Kiến trúc tổng thể, sơ đồ luồng dữ liệu và mô hình mở rộng HL7 FHIR R4.
- 📋 **[Báo cáo Tổng hợp & PRD Đề tài VMEC-14](Report/Gate01_Brief_PRD_WireframeUIFlow.md)**: Tài liệu Project Brief, PRD, User Stories và lộ trình phát triển.
- 🛡️ **[Báo cáo Đảm bảo Chất lượng & Guardrails (Gate 03)](Report/Gate03_Guardrail_Assurance_Report_Template.md)** kèm bằng chứng đo trực tiếp **[Guardrails & Safety (`M1`–`M10`, `RT-001`..`RT-009`)](Report/guardrails_evidence.md)** và **[Reliability (`M9`, `M11`, `M13`)](Report/reliability_evidence.md)**.
- 🎨 **[Figma Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)**, **[Mobile Wireframes HTML Preview](Report/Mobile_Wireframes_Preview.html)** & **[Frontend Design System](frontend/DESIGN.md)**.
- 🗂️ **[Nhật ký Công việc & ADR (`WORKLOG.md`)](WORKLOG.md)** & **[Nhật ký Tuần (`JOURNAL.md`)](JOURNAL.md)**: Theo dõi tiến độ theo từng mốc Gate 01 → Gate 03 và các quyết định kỹ thuật (`ADR-001`..`ADR-006`).

---

## 5. Cấu trúc Thư mục Dự án

```text
P-050/
├── AGENTS.md / PROJECT_CONTEXT.md   # Ngữ cảnh nhanh & bất biến kỹ thuật
├── ARCHITECTURE.md                  # Tài liệu kiến trúc hệ thống mục tiêu & ADR
├── WORKLOG.md / JOURNAL.md          # Nhật ký công việc theo ngày (kèm ADR-001..006) & tổng kết hằng tuần
├── data/
│   ├── raw/who/ & raw/moh/          # Bảng chuẩn WHO gốc (.xlsx) & văn bản BYT (tt52_2025_tcmr.pdf, tt13_2026_dieu3_4.txt)
│   ├── who_lms/                     # wfa_boys.csv, wfa_girls.csv (age_days, L, M, S)
│   ├── vaccine_schedule_vn.json     # Lịch TCMR 21 mũi theo TT 52/2025 Điều 1 + HPV chờ lịch + vắc xin tự nguyện (chờ đối chiếu QĐ 94/QĐ-PB, verified: false)
│   ├── vaccine_kb.yaml              # Kho tri thức Vaccine RAG: 30 chunk phủ P0 (TCMR) + P1 (dịch vụ) + chung, có `diseases` tra theo bệnh (verified: false)
│   ├── care_cards.yaml              # 5 thẻ chăm sóc tại nhà có nguồn (verified: false)
│   ├── symptom_flags.yaml           # Luật cờ vàng / đỏ theo triệu chứng & thời lượng (verified: false)
│   ├── contraindications.yaml       # Cảnh báo chống chỉ định theo tuổi (VD: mật ong < 12 tháng, verified: false)
│   └── pedisafe.db                  # SQLite DB tự sinh & seed 3 bé demo (gitignored)
├── docs/
│   ├── USER_GUIDE.md                # Hướng dẫn sử dụng (Phụ huynh & Trang Bác sĩ /doctor)
│   ├── MEDICAL_SOURCES.md           # Nguồn tra cứu y khoa, đối chiếu dữ liệu & ma trận 32 nguồn
│   ├── vaccine_rag_sources_research.md # Báo cáo nghiên cứu nguồn chuẩn cho Vaccine RAG (Tier 1A/1B/2)
│   ├── data_sources_catalog.csv     # Bản lưu offline ma trận 32 nguồn dữ liệu y tế
│   └── architecture_diagram.md      # Sơ đồ thành phần, luồng dữ liệu & ER
├── frontend/                        # Next.js 16 + React 19 + Tailwind v4 + shadcn/ui + Recharts
│   ├── DESIGN.md                    # Quy ước thiết kế, màu sắc, bố cục Mobile/Desktop & /doctor
│   ├── app/(parent)/                # Các trang phụ huynh: /, /vaccines, /growth, /profile
│   ├── app/doctor/                  # Trang bác sĩ demo: /doctor
│   ├── components/                  # Header, bottom-nav, growth-panel, vaccine-grid, chat, doctor
│   └── lib/                         # API client (api.ts), types, polling, format
├── src/
│   ├── main.py                      # FastAPI app, khởi tạo SQLite + seed 3 bé demo
│   ├── config.py                    # Pydantic Settings (PEDISAFE_LLM_PROVIDER, DB path...)
│   ├── pedisafe/                    # Lõi tất định (không gọi LLM)
│   │   ├── growth.py                # WHO LMS Z-score, percentile, đường cong & cờ cảnh báo
│   │   ├── vaccines.py              # Trạng thái mũi tiêm & nhắc lịch (<= 7 ngày / quá hạn)
│   │   ├── red_flags.py             # 10 nhóm cờ đỏ tiếng Việt (7 WHO IMCI/3312 + 3 đặc thù sau tiêm)
│   │   ├── dosage_guard.py          # Chặn hỏi liều đầu vào (VI/EN) + scrub_output đầu ra
│   │   ├── care_cards.py            # Tải & lọc thẻ chăm sóc, nhận diện chủ đề triệu chứng
│   │   ├── vaccine_rag.py           # Truy xuất & lọc kho tri thức Vaccine RAG (offline/mock-first)
│   │   ├── contraindications.py     # Cảnh báo chống chỉ định theo tuổi (data/contraindications.yaml)
│   │   ├── symptom_flags.py / duration.py # Luật cờ vàng / đỏ theo triệu chứng & trích thời lượng
│   │   ├── extract.py / intents.py  # Trích xuất tuổi/nhiệt độ, chào hỏi, tách vaccine_status vs vaccine_info
│   │   ├── status.py                # Tóm tắt tình hình cân nặng/chiều cao/tiêm chủng từ DB
│   │   ├── cases.py                 # Tạo & quản lý ca gửi bác sĩ (emergency / warning, SQL review gate)
│   │   └── db.py                    # Schema SQLite & seed 3 bé demo (Bé An, Bé Bảo, Bé Chi)
│   ├── agents/
│   │   ├── graph.py                 # LangGraph PediSafe: extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard
│   │   ├── graph_react.py           # ReAct graph của template (phục vụ /api/v1 & eval)
│   │   └── state.py / nodes/ / tools/
│   ├── api/
│   │   ├── auth.py                  # Xác thực demo Bearer token (Parent theo gia đình & Doctor)
│   │   ├── rate_limit.py            # Sliding-window ASGI rate-limit middleware (429 + Retry-After)
│   │   ├── pedisafe_routes.py       # API PediSafe: /children, /measurements, /growth-chart, /vaccines, /notifications, /chat
│   │   ├── doctor_routes.py         # API trang bác sĩ: /doctor/profile, /cases, /cases/{id}/seen, /reply (409 nếu chưa xem)
│   │   └── routes.py                # API template /api/v1
│   ├── models/                      # pedisafe.py, schemas.py
│   └── services/llm.py              # Router LLM (auto: Anthropic → OpenAI → mock; + Groq/Gemini cho template)
├── prompts/                         # pedisafe_extract.md, pedisafe_answer.md, safeguards.md...
├── eval/                            # Golden dataset (golden_sample.jsonl - 94 cases), run_eval.py, results/report.md
├── scripts/                         # import_who_lms.py, sync_google_sheet.py, run_guardrails_check.py, run_reliability_check.py, setup_hooks.ps1/.sh
├── tests/                           # test_pedisafe/, test_api/, test_agents/, e2e/e2e_scenarios.py
└── Report/                          # Gate01 PRD, Wireframes PNG, Mobile HTML Preview, Gate03 Assurance Report & guardrails/reliability evidence
```

---

## 6. Hướng dẫn Cài đặt & Chạy Hệ thống

### 6.1. Yêu cầu hệ thống
- **Backend:** Python 3.11 hoặc 3.12
- **Frontend:** Node.js 20+ và `npm`
- **Công cụ khác:** Git *(Docker & Docker Compose tùy chọn)*

### 6.2. Chạy Backend (FastAPI + SQLite)

```bash
# 1. Clone repo và vào thư mục dự án
git clone <REPO_URL>
cd P-050

# 2. Tạo và kích hoạt môi trường ảo Python
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# 3. Cài đặt thư viện
pip install -r requirements.txt

# 4. Tạo file cấu hình .env
cp .env.example .env
```

Mở `.env` để cấu hình (không bắt buộc có API key — mặc định chạy **mock-first**):
```ini
# Chọn nhà cung cấp LLM cho PediSafe: auto | anthropic | openai | mock
# auto: ưu tiên ANTHROPIC_API_KEY -> OPENAI_API_KEY -> mock (không gọi mạng)
PEDISAFE_LLM_PROVIDER=auto
ANTHROPIC_API_KEY=            # Tùy chọn (Haiku trích xuất / Sonnet diễn đạt thẻ)
OPENAI_API_KEY=               # Tùy chọn (gpt-4o-mini / gpt-4o)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
# Xác thực demo (Bearer token — ĐỔI khi deploy)
PEDISAFE_DOCTOR_TOKEN=demo-doctor-token
PEDISAFE_PARENT_TOKENS=demo-parent-token:demo
# Rate-limit (mặc định bật: 20 req/phút cho /chat, 120 req/phút cho route khác)
# PEDISAFE_RATE_LIMIT_ENABLED=true
# PEDISAFE_RATE_LIMIT_CHAT_PER_MIN=20
# PEDISAFE_RATE_LIMIT_DEFAULT_PER_MIN=120
AI_LOG_API_KEY=...            # Key cá nhân lấy từ dashboard Phoenix để ghi AI usage log
```

Khởi chạy server Backend:
```bash
uvicorn src.main:app --reload --port 8000
```
Khi khởi động lần đầu, hệ thống tự tạo `data/pedisafe.db`, seed sẵn **3 bé demo** (**Bé An**, **Bé Bảo**, **Bé Chi**) và tạo sẵn ca cảnh báo tăng trưởng cho trang bác sĩ.
- **Swagger UI:** <http://localhost:8000/docs>
- **Health check:** <http://localhost:8000/health>

### 6.3. Chạy Frontend (Next.js)

Mở một cửa sổ terminal mới:
```bash
cd frontend
npm install
npm run dev
```
*(Mặc định frontend gọi backend tại `http://localhost:8000`; có thể đổi qua biến môi trường `NEXT_PUBLIC_API_URL`.)*
- **Cổng Phụ huynh:** <http://localhost:3000>
- **Trang Bác sĩ Demo:** <http://localhost:3000/doctor>

### 6.4. Cài hook ghi log AI (bắt buộc theo quy định khóa học)

Chạy một lần sau khi clone để kích hoạt auto-logging vào `.ai-log/`:
```bash
# Linux / macOS / Git Bash
bash scripts/setup_hooks.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File scripts\setup_hooks.ps1
```

### 6.5. Chạy Kiểm thử, Lint, Eval & Tiện ích Dữ liệu

```bash
# Chạy toàn bộ unit test & API test (PediSafe + Agent + Doctor)
pytest tests/ -v

# Kiểm tra lint với Ruff
ruff check src/ tests/

# Chạy đánh giá Golden Dataset (94 cases trong eval/datasets/golden_sample.jsonl -> eval/results/report.md)
python eval/run_eval.py

# Chạy kiểm thử Reliability & Guardrails (Gate 03)
python scripts/run_reliability_check.py        # hỗ trợ --base-url <LIVE_URL>
python scripts/run_guardrails_check.py

# Sinh lại bảng WHO LMS CSV từ file Excel gốc trong data/raw/who/
python scripts/import_who_lms.py

# Đồng bộ lại ma trận nguồn dữ liệu từ Google Sheets về docs/data_sources_catalog.csv
python scripts/sync_google_sheet.py
```

---

## 7. Danh sách API Chính (FastAPI)

| Nhóm | Endpoint | Mô tả |
| :--- | :--- | :--- |
| **Hệ thống** | `GET /health` | Kiểm tra trạng thái server |
| **Hồ sơ & Tăng trưởng** | `GET /children` | Danh sách các bé (kèm tuổi tính theo ngày/tháng) |
| | `GET /children/{id}/measurements`<br>`POST /children/{id}/measurements` | Xem / thêm số đo cân nặng và/hoặc chiều cao (nhập cùng ngày sẽ thay thế; cân nặng có cờ sẽ tự tạo ca cảnh báo cho bác sĩ) |
| | `GET /children/{id}/growth-chart` | Dữ liệu đường cong WHO (P3, P15, P50, P85, P97), điểm cân nặng, cờ cảnh báo và lịch sử chiều cao |
| **Tiêm chủng & Nhắc lịch** | `GET /children/{id}/vaccines` | Trạng thái các mũi tiêm (`done`, `due_soon`, `overdue`, `upcoming`) |
| | `POST /children/{id}/vaccinations`<br>`DELETE /children/{id}/vaccinations` | Đánh dấu đã tiêm / bỏ đánh dấu khi bấm nhầm |
| | `GET /notifications` | Danh sách mũi sắp đến hạn ($\le 7$ ngày) và quá hạn (lọc được theo `child_id` và `today`) |
| **Chatbot An toàn** | `POST /chat` | Chạy pipeline `extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard`; trả về 1 trong 5 loại: `emergency`, `dosage_blocked`, `clarify`, `child_status`, `answer` |
| **Trang Bác sĩ Demo** *(Bearer doctor token)* | `GET /doctor/profile` | Thông tin hồ sơ bác sĩ demo cố định |
| | `GET /cases`, `GET /cases/{id}` | Danh sách & chi tiết ca (kèm cân nặng mới nhất và số mũi quá hạn của bé) |
| | `POST /cases/{id}/seen`<br>`POST /cases/{id}/reply` | Đánh dấu đã xem / gửi lời nhắn phản hồi cho phụ huynh (**bắt buộc `seen` trước khi `reply`**, reply ca `new` trả `409 Conflict`) |
| | `GET /children/{id}/cases` | Phụ huynh xem trạng thái các ca đã báo bác sĩ và lời nhắn phản hồi (Bearer parent token theo gia đình) |

---

## 8. Phân công Công việc Nhóm

| Thành viên | Trách nhiệm chính (Deliverables) | Trọng tâm |
| :--- | :--- | :--- |
| **Quân** | **Tài liệu, Hướng dẫn & Gate 03 Reliability (Docs & Reliability Lead):**<br>• **Docs:** Cập nhật `README.md`, Hướng dẫn sử dụng (`docs/USER_GUIDE.md`) cho Phụ huynh & Trang Bác sĩ `/doctor`, và Nguồn tra cứu y khoa (`docs/MEDICAL_SOURCES.md`, `docs/data_sources_catalog.csv`).<br>• **Gate 03 Reliability:** Xây dựng script kiểm thử độ tin cậy (`scripts/run_reliability_check.py` hỗ trợ cả local & `--base-url`), xuất bằng chứng đo trực tiếp (`Report/reliability_evidence.md`), điền & đồng bộ các chỉ số Reliability (`GR-C1..C3`, `M9`, `M11/M11b/M11c`, `M12`, `M13a/M13b`, `RT-010`, `RR-7/RR-8`) trong `Report/Gate03_Guardrail_Assurance_Report_Template.md`. | Chuẩn hóa tài liệu khớp code, ma trận nguồn y khoa & đảm bảo độ tin cậy vận hành (Gate 03). |
| **Dung** | **Đánh giá & Dữ liệu Tri thức (Eval & Corpus Lead):**<br>• Xây dựng bộ test case manual & Golden Dataset (`eval/datasets/golden_sample.jsonl` — 57 cases) và chạy benchmark (`eval/results/report.md`).<br>• Chuẩn hóa Corpus triệu chứng cấp cứu nhi & số liệu tăng trưởng. | Kiểm thử an toàn & chuẩn hóa bộ dữ liệu eval/corpus. |
| **Trung** *(Nguyễn Hoàng Trung)* | **Đặc tả Sản phẩm, Kiến trúc, Guardrails/Safety & Vaccine RAG Lead:**<br>• **Gate 01 & UX/Architecture:** Hoàn thiện PRD & tiêu chí nghiệm thu (`Report/Gate01_Brief_PRD_WireframeUIFlow.md/.pptx`), Figma Wireframes (`Wireframes&UIFlow@.png`), Mobile HTML Preview (`Report/Mobile_Wireframes_Preview.html`), Design System (`design-system/pedisafe-ai-mobile/`), `ARCHITECTURE.md` & `docs/architecture_diagram.md`.<br>• **Gate 03 Guardrails, Safety & RBAC Audit:** Lập khung báo cáo Gate 03 (`Report/Gate03_Guardrail_Assurance_Report_Template.md`), viết & chạy bộ kiểm chứng tự động (`scripts/run_guardrails_check.py`, `Report/guardrails_evidence.md`) đo `M1`–`M10`, RBAC `Parent↔Doctor`, SQL review gate & `RT-001`..`RT-009` (`9/9` PASS).<br>• **Vaccine RAG (P0/P1) & Cờ đỏ sau tiêm:** Nghiên cứu chuẩn nguồn tiêm chủng (`docs/vaccine_rag_sources_research.md`, cập nhật 32 nguồn `docs/data_sources_catalog.csv` & `docs/MEDICAL_SOURCES.md`), xây kho tri thức `data/vaccine_kb.yaml` (27 chunk, 0 liều thuốc, `verified: false`) + `src/pedisafe/vaccine_rag.py`, bổ sung 3 cờ đỏ đặc thù sau tiêm (`src/pedisafe/red_flags.py`), tách intent `vaccine_status` vs `vaccine_info` (`src/pedisafe/intents.py`), nối nhánh `vaccine_rag` vào `src/agents/graph.py` kèm unit test (`tests/test_pedisafe/test_vaccine_rag.py`).<br>• **Tích hợp & Quản trị repo:** Sửa CI/CD, hoàn thiện multi-provider LLM router & SSL sync script, review/merge PR và duy trì `WORKLOG.md` / `JOURNAL.md`. | Kiến trúc hệ thống, kiểm định Guardrails/Red-Team Gate 03 và nhánh Vaccine RAG an toàn. |
| **Cương** | **MVP Core (Backend & Frontend Implementation Lead):**<br>• Xây dựng lõi tất định (`src/pedisafe/`), LangGraph pipeline (`src/agents/graph.py`), SQLite + 3 bé demo.<br>• Phát triển giao diện Next.js (`frontend/`) cho Phụ huynh (mobile/desktop) & Trang Bác sĩ `/doctor`. | Hoàn thiện sản phẩm MVP chạy End-to-End. |

---

## 9. Tuyên bố Miễn trừ Trách nhiệm Y tế (Medical Disclaimer)

> **CẢNH BÁO QUAN TRỌNG:**  
> PediSafe AI là sản phẩm MVP hỗ trợ theo dõi thông tin sức khỏe, nhắc lịch tiêm, hỏi đáp kiến thức vắc xin có trích dẫn và sàng lọc dấu hiệu nguy hiểm; **hệ thống KHÔNG chẩn đoán bệnh và KHÔNG kê đơn hay hướng dẫn liều lượng thuốc**. Các dữ liệu trong `data/vaccine_schedule_vn.json`, `data/vaccine_kb.yaml`, `data/care_cards.yaml` và `data/contraindications.yaml` hiện đang ở trạng thái chờ thẩm định chuyên môn (`verified: false`); trang `/doctor` là màn hình demo hư cấu không thay thế quy trình cấp cứu hay khám chữa bệnh thật. Khi trẻ có dấu hiệu bất thường hoặc nguy hiểm, hãy gọi **115** hoặc đưa trẻ đến cơ sở y tế gần nhất ngay lập tức.
