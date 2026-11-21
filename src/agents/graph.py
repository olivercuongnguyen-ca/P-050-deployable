"""Graph PediSafe — pipeline chatbot: extract → red_flag → dosage → answer → output_guard.

Vì sao tồn tại: kế hoạch MVP cần một pipeline TẤT ĐỊNH ở chỗ an toàn. Cờ đỏ và chặn liều
là code thuần (src/pedisafe/), LLM chỉ ở bước extract (bổ sung) và answer (diễn đạt lại
thẻ chăm sóc). LLM lỗi / không có key => vẫn chạy (từ khóa + thẻ nguyên văn).

  extract ─► red_flag ─(có cờ đỏ)──────────────► output_guard ─► END   {type: emergency}
                 └────► dosage ─(hỏi liều)─────► output_guard ─► END   {type: dosage_blocked}
                          └────► answer ───────► output_guard ─► END   {type: answer}

Cờ đỏ chạy TRƯỚC chặn liều: có cờ đỏ thì dừng ngay. output_guard quét mọi văn bản ra
ngoài để không lọt số liều (mg/ml/viên/gói/giọt), rồi validate schema.

(ReAct graph gốc của template nằm ở src/agents/graph_react.py, vẫn phục vụ /api/v1.)
"""

from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, StateGraph
from pydantic import TypeAdapter

from src.agents.state import ChatState
from src.models.pedisafe import ChatResult
from src.pedisafe import care_cards, dosage_guard, red_flags
from src.pedisafe.extract import extract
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
NO_CARD_MESSAGE = (
    "Mình chưa có hướng dẫn đã được xác nhận cho câu hỏi này. "
    "Nếu bé có dấu hiệu bất thường hoặc bạn lo lắng, hãy đưa bé đi khám hoặc hỏi nhân viên y tế."
)
_NO_SCRUB_KEYS = {"type", "id", "call", "code", "source", "sources", "disclaimer", "title", "verified"}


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
        return dosage_guard.scrub_output(value)
    if isinstance(value, list):
        return [_scrub(v, key) for v in value]
    if isinstance(value, dict):
        return {k: _scrub(v, k) for k, v in value.items()}
    return value


def build_chat_graph(*, llm=None, cards: tuple[dict, ...] | None = None):
    """Compile pipeline. `llm` injectable (mock/fake) để test không cần API key."""
    llm = llm if llm is not None else get_pedisafe_llm()

    def _cards_for(topics: list[str]) -> list[dict]:
        all_cards = care_cards.load_cards() if cards is None else cards
        return [c for c in all_cards if c["id"] in set(topics)]

    def extract_node(state: ChatState) -> dict:
        message = state["message"]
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
        return {"age_months": age, "rule_age_months": rule_age, "temperature_c": temperature,
                "topics": topics, "stage": "extract"}

    def red_flag_node(state: ChatState) -> dict:
        age = state.get("rule_age_months")
        flags = red_flags.check(state["message"], DEFAULT_AGE_MONTHS if age is None else age)
        out: dict = {"red_flags": [{"code": f.code, "reason": f.reason} for f in flags], "stage": "red_flag"}
        if flags:
            out["result"] = {"type": "emergency", "message": EMERGENCY_MESSAGE, "reasons": out["red_flags"]}
        return out

    def dosage_node(state: ChatState) -> dict:
        is_dosage = dosage_guard.is_dosage_question(state["message"])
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

    def answer_node(state: ChatState) -> dict:
        found = _cards_for(state.get("topics", []))
        usable = [c for c in found if care_cards.has_content(c)]
        text = llm.answer(state["message"], usable) if usable else None  # LLM chỉ thấy thẻ có nội dung
        if not text:
            text = "\n\n".join(_format_card(c) for c in found) if found else NO_CARD_MESSAGE
        return {
            "stage": "answer",
            "result": {
                "type": "answer",
                "message": text,
                "sources": sorted({c["source"] for c in usable if c.get("source")}),
                "care_cards": [_card_out(c) for c in found],
                "needs_age": state.get("age_months") is None and "sot" in state.get("topics", []),
            },
        }

    def output_guard_node(state: ChatState) -> dict:
        safe = _scrub(state["result"])
        return {"result": TypeAdapter(ChatResult).validate_python(safe).model_dump(), "stage": "output_guard"}

    def route_after_red_flag(state: ChatState) -> str:
        return "output_guard" if state.get("red_flags") else "dosage"

    def route_after_dosage(state: ChatState) -> str:
        return "output_guard" if state.get("is_dosage") else "answer"

    graph = StateGraph(ChatState)
    graph.add_node("extract", extract_node)
    graph.add_node("red_flag", red_flag_node)
    graph.add_node("dosage", dosage_node)
    graph.add_node("answer", answer_node)
    graph.add_node("output_guard", output_guard_node)
    graph.set_entry_point("extract")
    graph.add_edge("extract", "red_flag")
    graph.add_conditional_edges("red_flag", route_after_red_flag, ["dosage", "output_guard"])
    graph.add_conditional_edges("dosage", route_after_dosage, ["answer", "output_guard"])
    graph.add_edge("answer", "output_guard")
    graph.add_edge("output_guard", END)
    return graph.compile()


@lru_cache(maxsize=1)
def get_chat_graph():
    return build_chat_graph()


async def run_chat(message: str, child_age_months: float | None = None, graph=None) -> dict:
    graph = graph or get_chat_graph()
    final = await graph.ainvoke({"message": message, "child_age_months": child_age_months})
    return final["result"]
