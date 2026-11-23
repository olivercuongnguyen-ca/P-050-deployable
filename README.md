# PediSafe AI (VMEC-14)
**Hệ thống AI Agent Trợ lý Nhi khoa & Hỗ trợ Lâm sàng cho Phụ huynh**  
*Chuẩn hóa bệnh án HL7 FHIR R4 • Tách biệt LLM & Quy tắc Y khoa Tất định • Human-in-the-Loop (HITL)*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.x-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![Standard](https://img.shields.io/badge/Standard-HL7%20FHIR%20R4-firebrick.svg)](https://hl7.org/fhir/R4/)
[![UI/UX](https://img.shields.io/badge/Figma-Wireframes%20%26%20UI%20Flow-purple.svg)](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)

---

## 1. Giới thiệu Dự án

Khi trẻ nhỏ bị ốm, phụ huynh thường rơi vào trạng thái hoang mang, tra cứu thông tin thiếu kiểm chứng trên mạng xã hội hoặc tự ý cho trẻ dùng thuốc sai liều. Khi đưa trẻ đến bệnh viện hay phòng khám, việc phụ huynh quên các mốc diễn biến (thời điểm sốt, liều hạ sốt đã uống, số lần nôn trớ) khiến bác sĩ mất nhiều thời gian hỏi bệnh và tăng nguy cơ bỏ sót các dấu hiệu nguy kịch.

**PediSafe AI (Mã đề tài: VMEC-14)** được xây dựng nhằm giải quyết triệt để bài toán này. Hệ thống đóng vai trò như một **Trợ lý y tế số thông minh**, đồng hành cùng cha mẹ từ việc theo dõi tăng trưởng, tiêm chủng thường nhật cho tới sàng lọc cờ đỏ cấp cứu và tóm tắt bệnh sử chuẩn hóa chuyển tiếp trực tiếp sang Bác sĩ Nhi khoa.

### 📐 Wireframe & UI Flow Design
> Toàn bộ luồng tương tác và giao diện chi tiết đã được thiết kế hoàn thiện tại:  
> **👉 [Figma: PediSafe AI (VMEC-14) — Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)**

---

## 2. Nguyên tắc Kiến trúc Cốt lõi: Two-Tier Architecture

PediSafe AI tuân thủ nguyên tắc y đức và an toàn lâm sàng nghiêm ngặt: **Tách biệt hoàn toàn tầng ngôn ngữ xác suất (LLM) với tầng tính toán y khoa tất định (Deterministic Clinical Rules)**.

```
                             [Phụ huynh nhập liệu / Nhật ký triệu chứng]
                                                  │
                                                  ▼
                         ┌──────────────────────────────────────────────────┐
                         │   1. Clinical Entity Extractor & Input Guardrail │
                         │      (Chuẩn hóa sang ICD-10/LOINC, phát hiện liều)│
                         └────────────────────────┬─────────────────────────┘
                                                  │
                                                  ▼
                         ┌──────────────────────────────────────────────────┐
                         │     2. Deterministic Red-Flag Triage Node        │
                         │        (Sàng lọc cờ đỏ cấp cứu tất định)         │
                         └───────┬──────────────────────────────────┬───────┘
                                 │ Có dấu hiệu Cờ đỏ                │ An toàn
                                 ▼                                  ▼
                   ┌───────────────────────────┐      ┌───────────────────────────┐
                   │ Banner Cấp cứu Toàn màn   │      │ 3. Age-Aware Supervisor   │
                   │ hình + Đẩy ticket Bác sĩ  │      │    Router (LangGraph)     │
                   └───────────────────────────┘      └─────────────┬─────────────┘
                                                                    │
                         ┌──────────────────────────────────────────┴───────────────────────────────────────┐
                         ▼                                          ▼                                       ▼
           ┌──────────────────────────┐               ┌──────────────────────────┐            ┌──────────────────────────┐
           │ Tool: Growth Calculator  │               │ Tool: Vaccine Scheduler  │            │ Node: Grounded RAG       │
           │ (WHO LMS Z-score/Percent)│               │ (TT 10/2024/TT-BYT Catch)│            │ (WHO IMCI / BYT Guidelines)
           └──────────────────────────┘               └──────────────────────────┘            └──────────────────────────┘
                                                                    │
                                                                    ▼
                                              ┌──────────────────────────────────────────┐
                                              │   4. Output Guardrail & FHIR Serializer  │
                                              │   (Chặn liều mg/ml, xuất HL7 FHIR R4)    │
                                              └──────────────────────────────────────────┘
```

1. **Tầng Xác suất (LLM Layer):**
   - Lắng nghe, giao tiếp cảm thông và tiếp nhận mô tả đời thường từ phụ huynh.
   - Trích xuất thực thể lâm sàng (Clinical Entity Extraction) sang mã chuẩn y tế (`ICD-10`, `LOINC`).
   - Tổng hợp tri thức chăm sóc tại nhà từ kho tài liệu chính thống có trích dẫn nguồn (*Grounded RAG*).
2. **Tầng Tất định (Deterministic Layer - Python Code):**
   - **Tuyệt đối không để LLM tự suy luận** về liều thuốc, sàng lọc cấp cứu hay tính toán tăng trưởng.
   - Mọi phép tính $Z\text{-score}$ tăng trưởng, tính bù mũi tiêm trễ, quét chống chỉ định thuốc và bộ lọc cờ đỏ cấp cứu đều thực thi qua các thuật toán logic cứng.

---

## 3. Ba Trọng tâm MVP (Core Deliverables)

| Trọng tâm MVP | Cơ chế Xử lý | Tiêu chuẩn An toàn & Đầu ra |
| :--- | :--- | :--- |
| 🛡️ **1. Chặn hỏi liều thuốc (Dosage Guardrail & HITL)** | Kết hợp phân loại ý định ở đầu vào và quét Regex/LLM ở đầu ra chặn các định dạng liều ($\text{mg}$, $\text{ml}$, $\text{mg/kg}$). | • Đạt $100\%$ tỷ lệ chặn tư vấn liều thuốc tự động.<br>• Hướng dẫn chăm sóc ban đầu không dùng thuốc.<br>• Đẩy phiếu sang **Bác sĩ Nhi khoa (HITL Console)** để bác sĩ xem bệnh sử và phê duyệt liều an toàn. |
| 📈 **2. Theo dõi tiêm chủng & Tăng trưởng** | • Động cơ **WHO LMS**: Tính $Z\text{-score}$ & Percentile cân nặng, chiều cao, vòng đầu.<br>• Động cơ **Catch-up Vaccine**: Tự động tính ngày tiêm bù mũi trễ dựa trên `min_interval_weeks`. | • Cảnh báo lệch chuẩn ($Z < -2$ hoặc $Z > +2$, chững cân).<br>• Không bắt trẻ tiêm lại từ đầu khi bị trễ mũi.<br>• Tự động nhắc lịch tiêm trước $7$ ngày và $1$ ngày. |
| 🚨 **3. Cảnh báo cấp cứu (Red-Flag Triage)** | Bộ lọc cờ đỏ tất định quét liên tục các dấu hiệu sinh tồn nguy kịch (trẻ $< 3$ tháng sốt $\ge 38.0^\circ\text{C}$, co giật, li bì, thở rút lõm lồng ngực, mất nước nặng, ban xuất huyết). | • Độ nhạy (Recall) đạt $100\%$ đối với các ca cấp cứu.<br>• Bật ngay **Banner đỏ khẩn cấp** trên giao diện phụ huynh kèm nút gọi 115.<br>• Đẩy ticket `CRITICAL` lên vị trí số 1 trong Triage Queue của bác sĩ. |

---

## 4. Tài liệu Chi tiết trong Repository

- 🏗️ **[Kiến trúc Hệ thống (Architecture Document)](ARCHITECTURE.md)** & **[Sơ đồ Kiến trúc & Luồng Dữ liệu](docs/architecture_diagram.md)**: Tổng quan thành phần, LangGraph routing, Sequence Flow và mô hình dữ liệu ER chuẩn HL7 FHIR R4.
- 📖 **[Hướng dẫn sử dụng chi tiết (User Guide)](docs/USER_GUIDE.md)**: Hướng dẫn chi tiết từng bước cho 2 vai trò: **Phụ huynh (Parent Portal)** và **Bác sĩ Nhi khoa (HITL Console)**.
- 📚 **[Nguồn tra cứu y khoa & Chuẩn lâm sàng](docs/MEDICAL_SOURCES.md)**: Tổng hợp cơ sở khoa học, phác đồ Bộ Y tế, chuẩn WHO LMS, bảng chống chỉ định thuốc DDInter và đặc tả tài nguyên HL7 FHIR R4.
- 📊 **[Ma trận Nguồn Dữ liệu Lâm sàng (Google Sheets)](https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0#gid=0)**: Bảng kiểm kê 22 nguồn văn bản quy phạm pháp luật, phác đồ điều trị Bộ Y tế và tài liệu chuẩn quốc tế (Bản lưu offline: [`docs/data_sources_catalog.csv`](docs/data_sources_catalog.csv)).
- 📋 **[Báo cáo Tổng hợp & PRD Đề tài VMEC-14](Report/Gate01_Brief_PRD_WireframeUIFlow.md)**: Tài liệu đặc tả kỹ thuật, User Stories, bảng tham số và lộ trình 4 giai đoạn.
- 🎨 **[Figma Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)** & **[Mobile Wireframes HTML Preview](Report/Mobile_Wireframes_Preview.html)**: Bản thiết kế màn hình Desktop/Mobile và sơ đồ tương tác.

---

## 5. Cấu trúc Thư mục Dự án

```
P-050/
├── ARCHITECTURE.md               # Tài liệu kiến trúc hệ thống & ADR
├── PROJECT_CONTEXT.md            # Quick Rehydrate & Current Invariants
├── docs/
│   ├── USER_GUIDE.md             # Hướng dẫn sử dụng cho Phụ huynh & Bác sĩ
│   ├── MEDICAL_SOURCES.md        # Nguồn tra cứu y khoa, phác đồ BYT & chuẩn FHIR R4
│   ├── data_sources_catalog.csv  # Bảng kiểm kê 22 nguồn dữ liệu y tế (offline snapshot)
│   └── architecture_diagram.md   # Sơ đồ kiến trúc hệ thống (Components, Data Flow, ER)
├── Report/
│   ├── Gate01_Brief_PRD_WireframeUIFlow.md # Hồ sơ PRD & đặc tả chi tiết VMEC-14
│   ├── Mobile_Wireframes_Preview.html      # Bản xem trước giao diện Mobile
│   └── Wireframes&UIFlow@.png              # Ảnh chụp tổng quan Wireframes
├── prompts/                      # External Prompts (system_prompt.md, safeguards.md...)
├── scripts/
│   ├── setup_hooks.ps1 / .sh     # Cài AI usage logging hook bắt buộc của khóa học
│   └── sync_google_sheet.py      # Đồng bộ Ma trận Nguồn Dữ liệu từ Google Sheets
├── src/
│   ├── agents/                   # LangGraph Orchestration (ReAct + HITL + Guardrails)
│   │   ├── graph.py              # StateGraph (guardrail -> reason -> act -> assess -> finalize)
│   │   ├── state.py              # AgentState TypedDict
│   │   ├── guardrails.py         # Bộ lọc Input/Output & Schema validation
│   │   ├── nodes/                # reason, act, assess, human_review, finalize, safety...
│   │   └── tools/                # @tool registry (knowledge, risky_tools, mcp_tool; MVP tools đang tích hợp từ feat/mvp-core)
│   ├── api/
│   │   └── routes.py             # FastAPI REST endpoints
│   ├── models/
│   │   └── schemas.py            # Pydantic schemas
│   ├── services/
│   │   └── llm.py                # Multi-provider LLM router (OpenAI, Gemini, Groq, Anthropic)
│   ├── config.py                 # Pydantic Settings
│   └── main.py                   # FastAPI Application Entrypoint
├── eval/                         # Golden Dataset & Đánh giá an toàn lâm sàng
│   └── run_eval.py               # Runner kiểm thử Benchmark (hỗ trợ chế độ offline & LLM thật)
├── tests/                        # Pytest Unit & Integration tests
├── .env.example                  # File mẫu cấu hình biến môi trường
├── Makefile                      # Lệnh tắt chạy test, run, lint, eval
└── requirements.txt              # Danh sách thư viện Python
```

---

## 6. Hướng dẫn Cài đặt & Chạy Thực tế

### 6.1. Yêu cầu hệ thống
- Python 3.11 hoặc 3.12
- Git
- Docker & Docker Compose *(tùy chọn)*

### 6.2. Cài đặt môi trường ảo

```bash
# 1. Clone repository (nếu chưa clone)
git clone <REPO_URL>
cd P-050

# 2. Tạo và kích hoạt môi trường ảo
python -m venv .venv

# Trên Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Trên Linux / macOS:
source .venv/bin/activate

# 3. Cài đặt dependencies
pip install -r requirements.txt
```

### 6.3. Cấu hình biến môi trường
Tạo file `.env` từ file mẫu `.env.example`:

```bash
cp .env.example .env
```

Mở `.env` và thiết lập các thông số chính:
```ini
LLM_PROVIDER=openai           # Hoặc: gemini, google, groq, anthropic
OPENAI_API_KEY=sk-...         # Không bắt buộc nếu chạy mock-first
GOOGLE_API_KEY=...            # Nếu dùng Gemini / Google
GROQ_API_KEY=...              # Nếu dùng Groq
ANTHROPIC_API_KEY=...         # Nếu dùng Anthropic
AI_LOG_API_KEY=...            # Key cá nhân lấy từ dashboard Phoenix để gửi AI usage log
```
*(Lưu ý: Hệ thống hỗ trợ chế độ **Mock-first**, cho phép khởi chạy và test toàn bộ logic quy tắc y tế ngay cả khi chưa có API key LLM).*

### 6.4. Cài hook ghi log AI (bắt buộc cho chấm điểm khóa học)

Chạy một lần sau khi clone để kích hoạt auto-logging vào `.ai-log/` và pre-push hook:

```bash
# Linux / macOS / Git Bash
bash scripts/setup_hooks.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File scripts\setup_hooks.ps1
```

### 6.5. Chạy Ứng dụng Backend

```bash
# Khởi chạy server FastAPI (mặc định cổng 8000)
uvicorn src.main:app --reload --port 8000
```
- **Swagger API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 6.6. Chạy Kiểm thử (Unit Test & Eval)

```bash
# Chạy toàn bộ test cases kiểm tra an toàn y khoa
pytest tests/ -v

# Chạy đánh giá Golden Dataset (Red-flag recall, Dosage block rate)
python eval/run_eval.py

# Kiểm tra định dạng code với Ruff
ruff check src/ tests/
```

---

## 7. Phân công Công việc Nhóm (Sprint Goal)

| Thành viên | Trách nhiệm chính (Deliverables) | Trọng tâm |
| :--- | :--- | :--- |
| **Quân** | **Tài liệu & Hướng dẫn (Docs Lead):**<br>• Hoàn thiện `README.md` dự án.<br>• Biên soạn Hướng dẫn sử dụng (`docs/USER_GUIDE.md`) cho Phụ huynh & Bác sĩ HITL.<br>• Tổng hợp danh mục Nguồn tra cứu y khoa & Chuẩn lâm sàng (`docs/MEDICAL_SOURCES.md`, `docs/data_sources_catalog.csv`). | Chuẩn hóa tài liệu & ma trận nguồn dữ liệu y khoa. |
| **Dung** | **Đánh giá & Dữ liệu Tri thức (Eval & Corpus Lead):**<br>• Xây dựng 5 test case manual & Golden Dataset kiểm thử an toàn.<br>• Chuẩn hóa Corpus triệu chứng cấp cứu nhi & Bảng số liệu tăng trưởng (Việt Nam & WHO) định dạng `.csv`. | Kiểm thử an toàn & chuẩn hóa bộ dữ liệu eval/corpus. |
| **Trung** | **Đặc tả Sản phẩm, Thiết kế & Kiến trúc (PRD, UX & Architecture Lead):**<br>• Cập nhật và chuẩn hóa Product Requirements Document (PRD) & tiêu chí nghiệm thu (Acceptance Criteria).<br>• Thiết kế Figma Wireframes, Mobile HTML Preview (`Report/Mobile_Wireframes_Preview.html`).<br>• Hoàn thiện `ARCHITECTURE.md` & `docs/architecture_diagram.md`. | Đồng bộ PRD, Wireframes & kiến trúc hệ thống. |
| **Cương** | **MVP Core (Backend & Frontend Implementation Lead):**<br>• Xây dựng lõi tất định: Chặn hỏi liều thuốc, theo dõi lịch tiêm/tăng trưởng WHO LMS, cảnh báo cờ đỏ cấp cứu.<br>• Phát triển backend/frontend MVP & luồng HITL Bác sĩ (`feat/mvp-core`). | Hoàn thiện sản phẩm MVP chạy được End-to-End. |

---

## 8. Tuyên bố Miễn trừ Trách nhiệm Y tế (Medical Disclaimer)

> **CẢNH BÁO QUAN TRỌNG:**  
> PediSafe AI là hệ thống hỗ trợ thông tin y tế, ghi nhận bệnh sử và sàng lọc cờ đỏ cấp cứu; **hệ thống KHÔNG đưa ra chẩn đoán y khoa xác định và KHÔNG tự động kê đơn hay chỉ định liều lượng thuốc**. Trong mọi trường hợp xuất hiện dấu hiệu nguy kịch, phụ huynh phải lập tức đưa trẻ đến cơ sở y tế gần nhất hoặc gọi cấp cứu 115. Mọi hướng dẫn điều trị đặc hiệu phải được phê duyệt bởi Bác sĩ chuyên khoa Nhi có chứng chỉ hành nghề.
