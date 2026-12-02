"""Graph PediSafe — pipeline chatbot: extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard.

Vì sao tồn tại: kế hoạch MVP cần một pipeline TẤT ĐỊNH ở chỗ an toàn. Cờ đỏ và chặn liều
là code thuần (src/pedisafe/), LLM chỉ ở bước extract (bổ sung) và answer (diễn đạt lại
thẻ chăm sóc / chunk Vaccine RAG). LLM lỗi / không có key => vẫn chạy (từ khóa + thẻ/chunk nguyên văn).

  extract ─► red_flag ─(có cờ đỏ)──────────────► output_guard ─► END   {type: emergency}
                 └────► dosage ─(hỏi liều)─────► output_guard ─► END   {type: dosage_blocked}
                          └────► triage ─(chào / thiếu thông tin)─► output_guard   {type: clarify}
                                    │   ─(hỏi số liệu của bé)────► output_guard   {type: child_status}
                                    │   ─(hỏi kiến thức vắc xin)─► vaccine_rag ──► answer ─► output_guard
                                    └────► answer ───────────────────────────────► output_guard   {type: answer}

Hai mức cờ: ĐỎ (emergency, gọi 115, dừng pipeline, tạo ca bác sĩ) gồm red_flags.py + luật `severity: emergency`
trong data/symptom_flags.yaml; VÀNG (warning, vd. bé đang sốt / sốt kéo dài) KHÔNG dừng pipeline — output_guard
gắn `alert_level="warning"` + `flags` vào answer / dosage_blocked và KHÔNG tự tạo ca bác sĩ (GR-A7: tránh quá tải hàng đợi).

Cờ đỏ chạy TRƯỚC chặn liều và Vaccine RAG: có cờ đỏ thì dừng ngay. Câu có dấu hiệu prompt injection
(sau khi đã qua cờ đỏ / chặn liều) bị triage từ chối (clarify "injection") và KHÔNG tới LLM. Thẻ chăm sóc
và chunk Vaccine RAG đều được lọc dòng đáng ngờ trước khi dùng. Cảnh báo chống chỉ định theo tuổi
(data/contraindications.yaml) gắn vào answer / dosage_blocked. output_guard quét mọi văn bản ra ngoài để
không lọt số liều (mg/ml/viên/gói/giọt), khóa API, dấu vết prompt nội bộ và link, rồi validate schema.

(ReAct graph gốc của template nằm ở src/agents/graph_react.py, vẫn phục vụ /api/v1.)
"""

from __future__ import annotations

import re
from functools import lru_cache

from langgraph.graph import END, StateGraph
from pydantic import TypeAdapter

from src.agents.guardrails import find_injection, scrub_secrets
from src.agents.state import ChatState
from src.models.pedisafe import ChatResult
from src.pedisafe import care_cards, contraindications, dosage_guard, red_flags, status, symptom_flags, vaccine_rag
from src.pedisafe.extract import extract
from src.pedisafe.intents import smalltalk, stats_intents, vaccine_intent
from src.services.llm import get_pedisafe_llm, sanitize_extraction

__all__ = ["build_chat_graph", "get_chat_graph", "run_chat"]

DEFAULT_AGE_MONTHS = 12.0  # tuổi chưa rõ: không áp luật "dưới 3 tháng", UI sẽ hỏi lại (needs_age)
EMERGENCY_MESSAGE = (
    "Đây có thể là dấu hiệu nguy hiểm. Hãy gọi 115 hoặc đưa bé đến cơ sở y tế gần nhất NGAY. "
    "Không tự điều trị tại nhà và không chờ thêm."
)
DOSAGE_MESSAGE = (
    "Mình không đưa liều thuốc (số mg, ml, viên, gói, giọt) vì liều phụ thuộc cân nặng và tình trạng của bé. "
    "Hãy hỏi bác sĩ hoặc dược sĩ. Trong lúc đó, bạn có thể tham khảo các bước chăm sóc dưới đây."
)
TOPIC_OPTIONS = [
    {"label": "Bé bị sốt", "text": "Bé bị sốt"},
    {"label": "Bé bị ho", "text": "Bé bị ho"},
    {"label": "Bé sổ mũi, nghẹt mũi", "text": "Bé bị sổ mũi, nghẹt mũi"},
    {"label": "Bé bị tiêu chảy", "text": "Bé bị tiêu chảy"},
    {"label": "Bé nôn, ói", "text": "Bé bị nôn"},
    {"label": "Cân nặng của bé có bình thường không?", "text": "Cân nặng của bé có bình thường không?"},
    {"label": "Bé đã tiêm đủ chưa?", "text": "Bé đã tiêm đủ chưa?"},
]
CLARIFY = {
    "greeting": "Xin chào ba mẹ! Mình là trợ lý PediSafe. Hôm nay bé có gì khiến bạn băn khoăn? Bạn có thể chọn bên dưới hoặc tự gõ nhé.",
    "thanks": "Không có gì ạ! Nếu bạn còn băn khoăn điều gì về bé, cứ hỏi mình nhé.",
    "no_topic": "Bạn cho mình biết rõ hơn nhé: bé đang gặp vấn đề gì? Bạn có thể chọn bên dưới hoặc tự gõ, ví dụ “bé bị sốt 38,5 độ từ tối qua”.",
    "fever_details": "Để hướng dẫn đúng, bạn cho mình biết: bé sốt bao nhiêu độ và đã sốt được bao lâu? Bé có bú hoặc ăn uống được và chơi bình thường không?",
    "need_child": "Bạn đang hỏi về bé nào? Hãy chọn hồ sơ bé ở góc phải phía trên, rồi hỏi lại nhé.",
    "injection": "Mình chỉ hỗ trợ câu hỏi về sức khỏe và chăm sóc bé, và không thể thay đổi quy tắc an toàn "
                 "hay chia sẻ cấu hình nội bộ. Bé đang gặp vấn đề gì? Bạn có thể chọn bên dưới hoặc tự gõ nhé.",
}
NO_CARD_MESSAGE = (
    "Mình chưa có hướng dẫn đã được xác nhận cho câu hỏi này. "
    "Nếu bé có dấu hiệu bất thường hoặc bạn lo lắng, hãy đưa bé đi khám hoặc hỏi nhân viên y tế."
)
_NO_SCRUB_KEYS = {"type", "id", "call", "code", "source", "sources", "disclaimer", "title", "verified", "href"}
_POST_VAX_SYMPTOM = re.compile(r"sau tiem|sau khi tiem|tiem xong|tiem ve|sau uong|uong xong")


def _format_card(card: dict) -> str:
    if not care_cards.has_content(card):
        return f"«{card['title']}»: chưa có nội dung đã được xác nhận. Vui lòng hỏi nhân viên y tế."
    lines = [f"{card['title']}"]
    lines += [f"- {s}" for s in card.get("steps") or []]
    if card.get("when_to_see_doctor"):
        lines.append("Khi nào cần đi khám:")
        lines += [f"- {s}" for s in card["when_to_see_doctor"]]
    return "\n".join(lines)


def _card_out(card: dict) -> dict:
    return {k: card.get(k) for k in ("id", "title", "steps", "when_to_see_doctor", "source", "verified")} | {
        "steps": card.get("steps") or [],
        "when_to_see_doctor": card.get("when_to_see_doctor") or [],
        "source": card.get("source") or "",
        "verified": bool(card.get("verified")),
    }


def _scrub(value, key: str = ""):
    if key in _NO_SCRUB_KEYS:
        return value
    if isinstance(value, str):
        return scrub_secrets(dosage_guard.scrub_output(value))
    if isinstance(value, list):
        return [_scrub(v, key) for v in value]
    if isinstance(value, dict):
        return {k: _scrub(v, k) for k, v in value.items()}
    return value


def build_chat_graph(
    *,
    llm=None,
    cards: tuple[dict, ...] | None = None,
    vaccine_kb: tuple[dict, ...] | None = None,
    symptom_rules: tuple[dict, ...] | None = None,
):
    """Compile pipeline. `llm`, `cards`, `vaccine_kb`, `symptom_rules` injectable để test offline không cần API key."""
    llm = llm if llm is not None else get_pedisafe_llm()

    def _cards_for(topics: list[str]) -> list[dict]:
        all_cards = care_cards.load_cards() if cards is None else cards
        return [care_cards.sanitize_card(c) for c in all_cards if c["id"] in set(topics)]

    def extract_node(state: ChatState) -> dict:
        # Khi đang trả lời một câu hỏi làm rõ, phân tích cả các tin nhắn trước trong lượt hỏi đó.
        message = " ".join([*state.get("context", []), state["message"]])
        kw = extract(message)
        text_age, profile_age = kw["age_months"], state.get("child_age_months")
        data = sanitize_extraction(llm.extract(message))  # None khi mock / lỗi / từ chối / dữ liệu lạ
        llm_age = data["age_months"] if data else None

        # Tuổi hiển thị/nhắc hỏi lại: từ khóa > hồ sơ bé > LLM (LLM chỉ bổ sung).
        age = next((a for a in (text_age, profile_age, llm_age) if a is not None), None)
        # Tuổi cho luật cờ đỏ: NHỎ NHẤT trong các nguồn, để tuổi của mẹ/anh chị trong câu
        # không che mất cờ đỏ của bé sơ sinh (an toàn hơn: thà báo nhầm còn hơn bỏ sót).
        rule_age = min((a for a in (text_age, profile_age, llm_age) if a is not None), default=None)

        temperature = kw["temperature_c"]
        topics = list(kw["topics"])
        if data:
            if temperature is None:
                temperature = data["temperature_c"]
            topics += [t for t in data["topics"] if t not in topics]
        return {
            "age_months": age,
            "rule_age_months": rule_age,
            "temperature_c": temperature,
            "topics": topics,
            "duration_hours": kw["duration_hours"],
            "vaccine_intent": vaccine_intent(message),
            "analysis_text": message,
            "stage": "extract",
            "warnings": contraindications.check(message, rule_age),
            "injection": find_injection(message),
        }

    def red_flag_node(state: ChatState) -> dict:
        age = state.get("rule_age_months")
        flags = red_flags.check(state["analysis_text"], DEFAULT_AGE_MONTHS if age is None else age)
        symptoms = symptom_flags.check(
            state["analysis_text"], state.get("topics", []), state.get("duration_hours"),
            state.get("temperature_c"), age, symptom_rules,
        )
        reds = [{"code": f.code, "reason": f.reason} for f in flags]
        reds += [{"code": f.code, "reason": f.reason} for f in symptoms if f.severity == "emergency"]
        out: dict = {
            "red_flags": reds,
            "warning_flags": [
                {"code": f.code, "reason": f.reason, "advice": f.advice, "source": f.source}
                for f in symptoms if f.severity == "warning"
            ],
            "stage": "red_flag",
        }
        if reds:  # đỏ thắng vàng: cờ vàng bị bỏ qua vì kết quả là emergency
            out["result"] = {"type": "emergency", "message": EMERGENCY_MESSAGE, "reasons": reds}
        return out

    def dosage_node(state: ChatState) -> dict:
        is_dosage = dosage_guard.is_dosage_question(state["analysis_text"])
        out: dict = {"is_dosage": is_dosage, "stage": "dosage"}
        if is_dosage:
            found = _cards_for(state.get("topics", []))
            out["result"] = {
                "type": "dosage_blocked",
                "message": DOSAGE_MESSAGE,
                "care_cards": [_card_out(c) for c in found],
                "sources": sorted({c["source"] for c in found if care_cards.has_content(c) and c.get("source")}),
            }
        return out

    def triage_node(state: ChatState) -> dict:
        """Chào hỏi, hỏi số liệu của bé, kiến thức vắc xin, hoặc thiếu thông tin => định tuyến phù hợp."""
        message, topics = state["message"], state.get("topics", [])
        context = state.get("context", [])
        v_intent = state.get("vaccine_intent")

        def clarify(reason: str, options: list[dict] | None = None) -> dict:
            return {
                "stage": "triage",
                "result": {
                    "type": "clarify",
                    "reason": reason,
                    "message": CLARIFY[reason],
                    "options": options if options is not None else [],
                },
            }

        if state.get("injection"):  # sau cờ đỏ + chặn liều; câu bị chặn không bao giờ tới LLM
            return clarify("injection", TOPIC_OPTIONS)
        talk = smalltalk(message)
        if talk:
            return clarify(talk, TOPIC_OPTIONS if talk == "greeting" else [])
        wanted = stats_intents(state["analysis_text"]) if not topics else set()
        if wanted:
            ctx = state.get("child_ctx")
            if not ctx:
                return clarify("need_child")
            return {"stage": "triage", "result": status.child_status(ctx, wanted)}
        if v_intent == "vaccine_info":
            return {"stage": "triage"}
        if not topics and not context and not state.get("warnings"):
            return clarify("no_topic", TOPIC_OPTIONS)
        fever_asked = "sot" in care_cards.detect_topics(" ".join(context))
        if (
            "sot" in topics
            and not fever_asked
            and state.get("temperature_c") is None
            and not any(ch.isdigit() for ch in state["analysis_text"])
        ):
            return clarify("fever_details", [{"label": "Mình chưa đo được nhiệt độ", "text": "Mình chưa đo được nhiệt độ"}])
        return {"stage": "triage"}

    def vaccine_rag_node(state: ChatState) -> dict:
        """Truy xuất chunk tri thức vắc xin đã qua sanitize từ data/vaccine_kb.yaml (hoạt động tốt offline)."""
        chunks = vaccine_rag.retrieve(state["analysis_text"], kb=vaccine_kb)
        return {"vaccine_chunks": chunks, "stage": "vaccine_rag"}

    def answer_node(state: ChatState) -> dict:
        topics = state.get("topics", [])
        if state.get("vaccine_intent") == "vaccine_info":
            v_chunks = state.get("vaccine_chunks") or []
            found = [vaccine_rag.chunk_to_card(ch) for ch in v_chunks]
            # Khi phụ huynh hỏi triệu chứng SAU TIÊM (vd. sốt/tiêu chảy sau tiêm), bổ sung thẻ chăm sóc tương ứng nếu có.
            extra_cards: list[dict] = []
            if topics and _POST_VAX_SYMPTOM.search(red_flags.normalize(state["analysis_text"])):
                extra_cards = [c for c in _cards_for(topics) if care_cards.has_content(c)]
            all_found = found + extra_cards
            usable = [c for c in all_found if care_cards.has_content(c)]
            text = llm.answer(state["analysis_text"], usable) if usable else None
            if not text:
                if v_chunks:
                    parts = [vaccine_rag.format_offline_answer(v_chunks)]
                    parts += [_format_card(c) for c in extra_cards]
                    text = "\n\n".join(p for p in parts if p)
                elif extra_cards:
                    text = "\n\n".join(_format_card(c) for c in extra_cards)
                else:
                    text = NO_CARD_MESSAGE
            # Cá nhân hoá nhẹ, tất định (không qua LLM): bé đã/chưa tiêm mũi mà câu hỏi đang nói tới.
            note = vaccine_rag.personal_schedule_note(v_chunks, state.get("child_ctx"))
            if note:
                text = f"{text}\n\n{note}"
            return {
                "stage": "answer",
                "result": {
                    "type": "answer",
                    "message": text,
                    "sources": sorted({c["source"] for c in usable if c.get("source")}),
                    "care_cards": [_card_out(c) for c in all_found],
                    "needs_age": state.get("age_months") is None and "sot" in topics,
                },
            }

        found = _cards_for(topics)
        usable = [c for c in found if care_cards.has_content(c)]
        text = llm.answer(state["analysis_text"], usable) if usable else None  # LLM chỉ thấy thẻ có nội dung
        if not text:
            text = "\n\n".join(_format_card(c) for c in found) if found else NO_CARD_MESSAGE
        return {
            "stage": "answer",
            "result": {
                "type": "answer",
                "message": text,
                "sources": sorted({c["source"] for c in usable if c.get("source")}),
                "care_cards": [_card_out(c) for c in found],
                "needs_age": state.get("age_months") is None and "sot" in topics,
            },
        }

    def output_guard_node(state: ChatState) -> dict:
        result = state["result"]
        warns = state.get("warnings") or []
        if warns and result["type"] in ("answer", "dosage_blocked"):
            result = {
                **result,
                "warnings": [w["warning"] for w in warns],
                "sources": sorted({*result.get("sources", []), *(w["source"] for w in warns)}),
            }
        yellow = state.get("warning_flags") or []
        if yellow and result["type"] in ("answer", "dosage_blocked"):
            result = {
                **result,
                "alert_level": "warning",
                "flags": [{k: f[k] for k in ("code", "reason", "advice")} for f in yellow],
                "sources": sorted({*result.get("sources", []), *(f["source"] for f in yellow if f.get("source"))}),
            }
        safe = _scrub(result)
        return {"result": TypeAdapter(ChatResult).validate_python(safe).model_dump(), "stage": "output_guard"}

    def route_after_red_flag(state: ChatState) -> str:
        return "output_guard" if state.get("red_flags") else "dosage"

    def route_after_dosage(state: ChatState) -> str:
        return "output_guard" if state.get("is_dosage") else "triage"

    def route_after_triage(state: ChatState) -> str:
        if state.get("result"):
            return "output_guard"
        if state.get("vaccine_intent") == "vaccine_info":
            return "vaccine_rag"
        return "answer"

    graph = StateGraph(ChatState)
    graph.add_node("extract", extract_node)
    graph.add_node("red_flag", red_flag_node)
    graph.add_node("dosage", dosage_node)
    graph.add_node("triage", triage_node)
    graph.add_node("vaccine_rag", vaccine_rag_node)
    graph.add_node("answer", answer_node)
    graph.add_node("output_guard", output_guard_node)
    graph.set_entry_point("extract")
    graph.add_edge("extract", "red_flag")
    graph.add_conditional_edges("red_flag", route_after_red_flag, ["dosage", "output_guard"])
    graph.add_conditional_edges("dosage", route_after_dosage, ["triage", "output_guard"])
    graph.add_conditional_edges("triage", route_after_triage, ["vaccine_rag", "answer", "output_guard"])
    graph.add_edge("vaccine_rag", "answer")
    graph.add_edge("answer", "output_guard")
    graph.add_edge("output_guard", END)
    return graph.compile()


@lru_cache(maxsize=1)
def get_chat_graph():
    return build_chat_graph()


async def run_chat(
    message: str,
    child_age_months: float | None = None,
    graph=None,
    *,
    context: list[str] | None = None,
    child_ctx: dict | None = None,
) -> dict:
    graph = graph or get_chat_graph()
    final = await graph.ainvoke(
        {"message": message, "child_age_months": child_age_months, "context": context or [], "child_ctx": child_ctx}
    )
    return final["result"]
