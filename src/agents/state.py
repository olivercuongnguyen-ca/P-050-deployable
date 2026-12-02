"""AgentState v2 — supervisor state theo good practice #1 (team 002 DevCoach).

Vì sao tồn tại: state cũ chỉ có query/analysis/response — không có chỗ nào
track vòng lặp ReAct, không biết đang ở stage nào, không có escape hatch.
Bản v2 thêm: iteration_count (chống loop vô hạn), stage Literal (một chỗ
duy nhất merge state), pending_action (HITL interrupt), tool_trace (minh
chứng cho eval + report).
"""

from __future__ import annotations

from typing import Literal, TypedDict

Stage = Literal[
    "guardrail",   # kiểm tra input đầu vào
    "reason",      # LLM quyết định: gọi tool hay trả lời
    "act",         # thực thi tool an toàn
    "human_review",  # HITL interrupt cho tool rủi ro (send_email, delete...)
    "assess",      # self-assessment: đủ dữ kiện chưa? vượt max_iterations?
    "finalize",    # sinh câu trả lời cuối đầy đủ
    "partial",     # sinh câu trả lời với dữ kiện thiếu (escape hatch)
    "refusal",     # từ chối do guardrail chặn input
]


class AgentState(TypedDict, total=False):
    """State schema cho LangGraph agent — mọi node đọc/ghi vào đây.

    total=False cho phép fields optional; node nào cũng có thể đọc bằng
    state.get(...) an toàn.
    """

    # Input
    query: str

    # Vòng lặp ReAct
    iteration_count: int
    max_iterations: int
    stage: Stage

    # Kết quả reason (AgentDecision đã qua guardrail)
    last_decision: dict  # AgentDecision.model_dump()

    # Tool execution trace — minh chứng để eval + debug
    tool_trace: list[dict]  # [{"tool": ..., "args": ..., "output": ...}]

    # HITL: tool rủi ro chờ human phê duyệt
    pending_action: dict | None  # {"tool": ..., "args": ...}
    human_decisions: list[dict]  # [{"tool":..., "decision": "approve"|"reject"}]

    # Output
    response: str
    refusal_reason: str
    error: str
    metadata: dict


# ---------------------------------------------------------------------------
# PediSafe chat pipeline: extract -> red_flag -> dosage -> triage -> [vaccine_rag] -> answer -> output_guard
# ---------------------------------------------------------------------------

ChatStage = Literal["extract", "red_flag", "dosage", "triage", "vaccine_rag", "answer", "output_guard"]


class ChatState(TypedDict, total=False):
    """State của pipeline chatbot PediSafe (src/agents/graph.py)."""

    # Input
    message: str
    child_age_months: float | None  # tuổi từ hồ sơ bé (nếu chat gắn với một bé)
    context: list[str]  # tin nhắn trước trong cùng lượt hỏi (chỉ khi đang trả lời câu hỏi làm rõ)
    child_ctx: dict | None  # dữ liệu của bé đang xem (cân nặng, lịch tiêm) để trả lời "có bình thường không"
    analysis_text: str  # context + message: văn bản dùng để trích xuất / luật cờ đỏ / chặn liều

    # extract
    age_months: float | None  # tuổi hiển thị/nhắc hỏi lại (ưu tiên tuổi trong câu > hồ sơ bé > LLM)
    rule_age_months: float | None  # tuổi NHỎ NHẤT trong các nguồn — dùng cho luật cờ đỏ
    temperature_c: float | None
    topics: list[str]
    duration_hours: float | None  # thời lượng triệu chứng nêu rõ trong câu (src/pedisafe/duration.py), None = không rõ
    vaccine_intent: Literal["vaccine_status", "vaccine_info"] | None

    # red_flag / dosage / vaccine_rag
    warnings: list[dict]  # chống chỉ định theo tuổi [{id, warning, source}] (src/pedisafe/contraindications.py)
    injection: str | None  # loại prompt injection phát hiện được (src/agents/guardrails.find_injection)
    red_flags: list[dict]  # cờ ĐỎ [{"code":..., "reason":...}] (red_flags.py + luật emergency của symptom_flags.yaml)
    warning_flags: list[dict]  # cờ VÀNG [{code, reason, advice, source}] (data/symptom_flags.yaml, severity=warning)
    is_dosage: bool
    vaccine_chunks: list[dict]  # các chunk truy xuất từ data/vaccine_kb.yaml (đã sanitize)

    # Output: dict khớp src/models/pedisafe.py (emergency | dosage_blocked | answer | clarify | child_status)
    stage: ChatStage
    result: dict
