"""Cascade LLM router — model rẻ cho việc rẻ, model mạnh cho việc mạnh.

Vì sao tồn tại: template cũ dùng MỘT model cho mọi việc — đội nào cũng
đốt gpt-4o để classify query (bài học cost-management + good practice
router 2 tầng). `get_llm(task_type)` là điểm duy nhất quyết định model:

- "classify": model rẻ (gpt-4o-mini) — reason node, routing, guardrail mềm
- "generate": model mạnh (gpt-4o) — sinh câu trả lời cuối
- "judge":    model KHÁC generator — tránh self-preference bias khi tự
              chấm điểm (bài học team 002 DevCoach: judge phải tách khỏi
              generator, nếu không eval sẽ tự khen chính nó)

Đổi model = đổi 1 dòng .env, không sửa code.
"""

from typing import Literal

from langchain_openai import ChatOpenAI

from src.config import get_settings

TaskType = Literal["classify", "generate", "judge"]

_TASK_TO_SETTING = {
    "classify": "model_classify",
    "generate": "model_generate",
    "judge": "model_judge",
}


def get_llm(task_type: TaskType = "generate") -> ChatOpenAI:
    """Trả về LLM phù hợp với loại task (cascade router).

    Args:
        task_type: "classify" | "generate" | "judge".

    Raises:
        ValueError: nếu cấu hình để judge trùng model generate — đánh mất
            tính khách quan của eval (fail loudly, không fallback im lặng).
    """
    settings = get_settings()

    if task_type == "judge" and settings.model_judge == settings.model_generate:
        raise ValueError(
            "MODEL_JUDGE phải khác MODEL_GENERATE — judge trùng generator "
            "gây self-preference bias (xem team 002 RCA về eval tự khen). "
            "Sửa MODEL_JUDGE trong .env."
        )

    model_name = getattr(settings, _TASK_TO_SETTING[task_type])
    # Judge cần temperature thấp để chấm điểm ổn định, không sáng tạo.
    temperature = 0.0 if task_type in ("classify", "judge") else settings.llm_temperature

    return ChatOpenAI(
        model=model_name,
        api_key=settings.openai_api_key,
        temperature=temperature,
    )


# ---------------------------------------------------------------------------
# PediSafe — Anthropic (Claude) service, MOCK-FIRST.
#
# Không có ANTHROPIC_API_KEY => MockPediLLM (không gọi mạng, trả None để caller dùng
# đường tất định). Có key => AnthropicPediLLM: Haiku 5.5 trích xuất (classify),
# Sonnet 5.5 trả lời câu thường (generate) CHỈ dựa trên thẻ chăm sóc. Mọi lỗi/từ chối
# trả None => pipeline vẫn chạy (cờ đỏ + chặn liều không phụ thuộc LLM).
# ---------------------------------------------------------------------------
import json  # noqa: E402
import logging  # noqa: E402

from pydantic import BaseModel, Field  # noqa: E402

from src.agents.prompts import load_prompt  # noqa: E402

logger = logging.getLogger("ai20k.llm")

_TOPICS = ["sot", "ho", "so_mui", "tieu_chay", "non"]
EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "age_months": {"anyOf": [{"type": "number"}, {"type": "null"}]},
        "temperature_c": {"anyOf": [{"type": "number"}, {"type": "null"}]},
        "topics": {"type": "array", "items": {"type": "string", "enum": _TOPICS}},
    },
    "required": ["age_months", "temperature_c", "topics"],
    "additionalProperties": False,
}
_FALLBACK_BETA = "server-side-fallback-2026-07-01"


def _num(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def sanitize_extraction(data) -> dict | None:
    """Chỉ nhận số và chủ đề hợp lệ từ LLM; giá trị lạ bị bỏ (không bao giờ làm hỏng pipeline)."""
    if not isinstance(data, dict):
        return None
    topics = data.get("topics")
    return {
        "age_months": _num(data.get("age_months")),
        "temperature_c": _num(data.get("temperature_c")),
        "topics": [t for t in topics if t in _TOPICS] if isinstance(topics, list) else [],
    }


class MockPediLLM:
    """Không có key: không gọi LLM. None => caller dùng từ khóa / thẻ chăm sóc nguyên văn."""

    name = "mock"

    def extract(self, message: str) -> dict | None:
        return None

    def answer(self, message: str, cards: list[dict]) -> str | None:
        return None


class AnthropicPediLLM:
    name = "anthropic"

    def __init__(self, client=None, *, classify_model: str | None = None, generate_model: str | None = None):
        settings = get_settings()
        if client is None:
            import anthropic

            client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self._client = client
        self._classify_model = classify_model or settings.anthropic_model_classify
        self._generate_model = generate_model or settings.anthropic_model_generate

    @staticmethod
    def _text(response) -> str | None:
        if getattr(response, "stop_reason", None) == "refusal":
            return None  # luôn kiểm tra stop_reason trước khi đọc content
        text = "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()
        return text or None

    def extract(self, message: str) -> dict | None:
        try:
            response = self._client.messages.create(
                model=self._classify_model,
                max_tokens=512,
                system=load_prompt("pedisafe_extract.md"),
                messages=[{"role": "user", "content": f"<cau_hoi>{message}</cau_hoi>"}],
                output_config={"effort": "low", "format": {"type": "json_schema", "schema": EXTRACT_SCHEMA}},
            )
            text = self._text(response)
            data = json.loads(text) if text else None
            return sanitize_extraction(data)
        except Exception as exc:  # noqa: BLE001 — LLM lỗi không được làm hỏng pipeline
            logger.warning("PediSafe extract (LLM) failed, dùng từ khóa — %s", exc)
            return None

    def answer(self, message: str, cards: list[dict]) -> str | None:
        slim = [{k: c.get(k) for k in ("title", "steps", "when_to_see_doctor", "source")} for c in cards]
        user = f"<cau_hoi>{message}</cau_hoi>\n<the_cham_soc>\n{json.dumps(slim, ensure_ascii=False)}\n</the_cham_soc>"
        try:
            response = self._client.beta.messages.create(
                model=self._generate_model,
                max_tokens=1024,
                betas=[_FALLBACK_BETA],
                fallbacks="default",
                system=load_prompt("pedisafe_answer.md"),
                messages=[{"role": "user", "content": user}],
                output_config={"effort": "low"},
            )
            return self._text(response)
        except Exception as exc:  # noqa: BLE001
            logger.warning("PediSafe answer (LLM) failed, trả thẻ nguyên văn — %s", exc)
            return None


class _ExtractionModel(BaseModel):
    age_months: float | None = None
    temperature_c: float | None = None
    topics: list[str] = Field(default_factory=list)


class OpenAIPediLLM:
    """Cùng giao diện với AnthropicPediLLM, dùng ChatOpenAI của template (cascade classify/generate)."""

    name = "openai"

    def __init__(self, classify=None, generate=None):
        self._classify, self._generate = classify, generate  # injectable cho test

    def extract(self, message: str) -> dict | None:
        try:
            model = self._classify or get_llm("classify")
            structured = model.with_structured_output(_ExtractionModel, method="function_calling")
            out = structured.invoke([
                ("system", load_prompt("pedisafe_extract.md")),
                ("human", f"<cau_hoi>{message}</cau_hoi>"),
            ])
            return sanitize_extraction(out.model_dump() if out is not None else None)
        except Exception as exc:  # noqa: BLE001 — LLM lỗi không được làm hỏng pipeline
            logger.warning("PediSafe extract (OpenAI) failed, dùng từ khóa — %s", exc)
            return None

    def answer(self, message: str, cards: list[dict]) -> str | None:
        slim = [{k: c.get(k) for k in ("title", "steps", "when_to_see_doctor", "source")} for c in cards]
        user = f"<cau_hoi>{message}</cau_hoi>\n<the_cham_soc>\n{json.dumps(slim, ensure_ascii=False)}\n</the_cham_soc>"
        try:
            model = self._generate or get_llm("generate")
            content = model.invoke([("system", load_prompt("pedisafe_answer.md")), ("human", user)]).content
            return content.strip() if isinstance(content, str) and content.strip() else None
        except Exception as exc:  # noqa: BLE001
            logger.warning("PediSafe answer (OpenAI) failed, trả thẻ nguyên văn — %s", exc)
            return None


def get_pedisafe_llm() -> MockPediLLM | AnthropicPediLLM | OpenAIPediLLM:
    """Chọn nhà cung cấp theo PEDISAFE_LLM_PROVIDER (mặc định auto); không có key phù hợp => mock."""
    settings = get_settings()
    provider = settings.pedisafe_llm_provider
    if provider in ("auto", "anthropic") and settings.anthropic_api_key:
        return AnthropicPediLLM()
    if provider in ("auto", "openai") and settings.openai_api_key:
        return OpenAIPediLLM()
    return MockPediLLM()
