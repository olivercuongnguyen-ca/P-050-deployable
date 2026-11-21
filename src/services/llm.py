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

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from src.config import get_settings

TaskType = Literal["classify", "generate", "judge"]

_TASK_TO_SETTING = {
    "classify": "model_classify",
    "generate": "model_generate",
    "judge": "model_judge",
}

# Model gợi ý cho từng provider khi .env chưa ghi đè riêng từng model
_PROVIDER_DEFAULTS = {
    "groq": {
        "classify": "openai/gpt-oss-20b",
        "generate": "openai/gpt-oss-120b",
        "judge": "qwen/qwen3.8-27b",
    },
    "gemini": {
        "classify": "gemini-flash-latest",
        "generate": "gemini-3.8-flash",
        "judge": "gemini-flash-lite-latest",
    },
    "google": {
        "classify": "gemini-flash-latest",
        "generate": "gemini-3.8-flash",
        "judge": "gemini-flash-lite-latest",
    },
    "anthropic": {
        "classify": "claude-haiku-4-5",
        "generate": "claude-sonnet-4-6",
        "judge": "claude-haiku-4-5",
    },
}


def get_llm(task_type: TaskType = "generate") -> BaseChatModel:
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

    provider = settings.llm_provider.lower().strip()
    model_name = getattr(settings, _TASK_TO_SETTING[task_type])

    # Judge cần temperature thấp để chấm điểm ổn định, không sáng tạo.
    temperature = 0.0 if task_type in ("classify", "judge") else settings.llm_temperature

    if provider == "groq":
        class GroqChatOpenAI(ChatOpenAI):
            def with_structured_output(self, schema, **kwargs):
                kwargs.setdefault("method", "function_calling")
                return super().with_structured_output(schema, **kwargs)

        api_key = settings.groq_api_key or settings.openai_api_key
        return GroqChatOpenAI(
            model=model_name,
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            temperature=temperature,
        )

    if provider in ("gemini", "google"):
        api_key = settings.google_api_key or settings.openai_api_key
        return ChatOpenAI(
            model=model_name,
            api_key=api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            temperature=temperature,
        )

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        api_key = settings.anthropic_api_key or settings.openai_api_key
        return ChatAnthropic(
            model=model_name,
            api_key=api_key,
            temperature=temperature,
        )

    # Mặc định: OpenAI
    return ChatOpenAI(
        model=model_name,
        api_key=settings.openai_api_key,
        temperature=temperature,
    )
