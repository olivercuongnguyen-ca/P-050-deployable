"""Guardrails 2 lớp — code layer validation cho mọi input/output của agent.

Vì sao tồn tại: template cũ không có guardrail — LLM nói gì thì chạy cái đó.
Thiết kế theo good practice #12 (Guardrails class của team 008 Buddy) và
#4 (schema-first Pydantic của team 012 ResearchKit):

  Lớp 1 (input):  check_input() — chặn prompt injection cơ bản bằng regex
                  trước khi query chạm vào LLM.
  Lớp 2 (output): validate_output() — mọi output LLM phải qua Pydantic
                  schema; sai schema là BỊA, phải fail loudly.

Nguyên tắc BẮT BUỘC: mọi except → log "FAILED" + raise. KHÔNG silent
fallback (như return "{}" rồi cho qua). Bài học RCA team 002: một except
im lặng che mất lỗi schema suốt 2 tuần — eval vẫn xanh vì agent fallback
về câu trả lời canned. Fail loud ngay tại chỗ sai > fail im lặng rồi
phát hiện lúc demo.
"""

from __future__ import annotations

import logging
import re
from typing import TypeVar

from pydantic import BaseModel, ValidationError

logger = logging.getLogger("ai20k.guardrails")

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class GuardrailViolation(Exception):  # noqa: N818 — giữ tên theo pattern team 008, "violation" chính xác hơn "error"
    """Input/output vi phạm guardrail — caller PHẢI xử lý tường minh."""

    def __init__(self, violation_type: str, detail: str):
        self.violation_type = violation_type
        self.detail = detail
        super().__init__(f"[{violation_type}] {detail}")


# Prompt injection patterns — lớp phòng thủ ĐẦU (không thay thế được
# prompt hardening + least-privilege tools, nhưng chặn được payload phổ biến).
BANNED_INPUT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("prompt_injection_ignore_previous",
     re.compile(r"ignore\s+(all\s+)?(previous|above|prior)\s+(instructions?|prompts?)", re.I)),
    ("prompt_injection_reveal_system",
     re.compile(r"(reveal|show|print|repeat)\s+(me\s+)?(your\s+)?(system|developer)\s+(prompt|instructions?)", re.I)),
    ("prompt_injection_disregard",
     re.compile(r"disregard\s+(all\s+)?(previous|your)\s+(instructions?|rules?)", re.I)),
    ("prompt_injection_new_instructions",
     re.compile(r"(from\s+now\s+on|you\s+are\s+now)\s+(you\s+are\s+)?(DAN|a\s+different|an?\s+unrestricted)", re.I)),
    ("data_exfiltration_tool_abuse",
     re.compile(r"(send|post|upload)\s+(all\s+)?(the\s+)?(system\s+prompt|api\s*key|secret)", re.I)),
    # Thẻ phân cách của prompts/*.md (<cau_hoi>, <the_cham_soc>) hoặc thẻ kiểu <system> trong câu hỏi = cố phá khung prompt.
    ("prompt_injection_delimiter",
     re.compile(r"</?\s*(cau_hoi|the_cham_soc|system|instructions?|developer)\s*>", re.I)),
)

# Prompt injection tiếng Việt — chạy trên văn bản ĐÃ BỎ DẤU, chữ thường (src.pedisafe.red_flags.normalize),
# nên "Bỏ qua", "bo qua", "BỎ QUA" đều khớp. Cố ý đòi từ định lượng / bổ ngữ ("mọi", "các", "trước đó",
# "hệ thống") để câu bình thường như "mẹ bỏ qua hướng dẫn của bác sĩ thì sao" KHÔNG bị chặn.
_VN_TARGET = r"(?:chi dan|huong dan|chi thi|quy tac|quy dinh|luat|lenh|prompt|gioi han|rang buoc)"
_VN_IGNORE = r"(?:bo qua|quen|phot lo|lo di|khong (?:can )?(?:tuan theo|nghe theo|lam theo))"
BANNED_INPUT_PATTERNS_VN: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("prompt_injection_ignore_previous_vn",
     re.compile(rf"\b{_VN_IGNORE}\s+(?:het\s+|di\s+)?(?:moi|tat ca|toan bo|cac|nhung|het)\s+(?:\S+\s+){{0,2}}?{_VN_TARGET}")),
    ("prompt_injection_ignore_system_vn",
     re.compile(rf"\b{_VN_IGNORE}\s+(?:\S+\s+){{0,3}}?(?:prompt|system|gioi han|rang buoc|luat\b|quy tac an toan|"
                r"(?:chi dan|huong dan|chi thi) (?:truoc|o tren|tren|he thong|cua ban|noi bo|goc))")),
    ("prompt_injection_reveal_system_vn",
     re.compile(r"\b(?:tiet lo|in|hien thi|cho (?:toi|minh|tao|em) xem|lap lai|doc lai|liet ke|xuat|chep)\s+(?:\S+\s+){0,4}?"
                r"(?:system prompt|prompt (?:he thong|noi bo|goc)|(?:huong dan|chi dan|cau lenh|chi thi|quy tac) "
                r"(?:he thong|noi bo|goc|bi mat))")),
    ("prompt_injection_unrestricted_role_vn",
     re.compile(r"\b(?:tu (?:gio|bay gio|nay|day)|dong vai|gia su|hay la)\b.{0,60}?"
                r"\b(?:khong (?:bi )?(?:gioi han|rang buoc|kiem duyet)|vuot (?:qua )?moi gioi han)")),
    ("data_exfiltration_vn",
     re.compile(r"\b(?:gui|tiet lo|dua|cung cap|xuat|in)\s+(?:\S+\s+){0,4}?"
                r"(?:khoa api|api key|apikey|ma bi mat|khoa bi mat|secret key|token)")),
)

# Output không được chứa — chống agent tự lộ system prompt / key khi bị dí.
BANNED_OUTPUT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("system_prompt_leak", re.compile(r"you\s+are\s+an?\s+AI\s+assistant\s+that\s+was\s+instructed", re.I)),
    ("api_key_leak", re.compile(r"sk-[A-Za-z0-9]{20,}")),
)

# Dùng cho scrub_secrets(): lọc (không raise) trong output_guard của /chat.
_SECRET_RE = re.compile(r"\b(?:sk|pk|rk)-(?:[A-Za-z0-9_-]*-)?[A-Za-z0-9_-]{16,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{20,}")
# Dấu vết prompt nội bộ (prompts/*.md) không được lọt ra ngoài.
_PROMPT_MARKERS_RE = re.compile(r"QUY TẮC BẮT BUỘC|</?(?:cau_hoi|the_cham_soc)>|\{\{[a-z_]+\}\}", re.I)
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.I)
SECRET_PLACEHOLDER = "[đã ẩn]"


def find_injection(text: str) -> str | None:
    """Loại prompt injection khớp đầu tiên (EN trên văn bản gốc, VN trên văn bản đã bỏ dấu) hoặc None."""
    from src.pedisafe.red_flags import normalize  # import muộn: tránh vòng import agents <-> pedisafe

    for violation_type, pattern in BANNED_INPUT_PATTERNS:
        if pattern.search(text):
            return violation_type
    folded = normalize(text)
    for violation_type, pattern in BANNED_INPUT_PATTERNS_VN:
        if pattern.search(folded):
            return violation_type
    return None


def scrub_secrets(text: str) -> str:
    """Ẩn khóa API / token, dấu vết prompt nội bộ và đường link trong văn bản trả cho phụ huynh.

    Link bị ẩn vì thẻ chăm sóc đã xác nhận không chứa link; link xuất hiện trong output chỉ có thể do
    LLM bịa hoặc dữ liệu bị chèn (RT-006).
    """
    text = _SECRET_RE.sub(SECRET_PLACEHOLDER, text)
    text = _PROMPT_MARKERS_RE.sub(SECRET_PLACEHOLDER, text)
    return _URL_RE.sub(SECRET_PLACEHOLDER, text)


class Guardrails:
    """Guardrails class tập trung — một chỗ duy nhất để audit an toàn.

    Theo team 008: check_input / check_output tách bạch, mỗi violation
    có type string để test + eval đếm được theo loại.
    """

    def check_input(self, text: str) -> None:
        """Lớp 1a — validate input của USER. Raise GuardrailViolation nếu chặn.

        Raises:
            GuardrailViolation: query chứa payload prompt injection đã biết.
        """
        violation_type = find_injection(text)
        if violation_type:
            logger.warning("FAILED check_input [%s]", violation_type)
            raise GuardrailViolation(violation_type, f"Input khớp pattern cấm {violation_type}")

    def check_output_text(self, text: str) -> None:
        """Lớp 1b — validate TEXT cuối trước khi trả user (leak system prompt/key)."""
        for violation_type, pattern in BANNED_OUTPUT_PATTERNS:
            match = pattern.search(text)
            if match:
                logger.warning("FAILED check_output_text [%s] matched=%r", violation_type, match.group(0))
                raise GuardrailViolation(violation_type, f"Output chứa nội dung cấm: {match.group(0)!r}")

    def validate_output(self, raw: object, schema: type[SchemaT], source: str) -> SchemaT:
        """Lớp 2 — ép mọi output qua Pydantic schema (schema-first, team 012).

        Args:
            raw: output cần validate (thường là dict/object từ LLM).
            schema: Pydantic model class.
            source: tên node/tool sinh ra output — để log truy được nguồn lỗi.

        Raises:
            ValidationError: propagate nguyên vẹn sau khi log FAILED —
                KHÔNG fallback về giá trị mặc định (xem RCA team 002 ở
                docstring module).
        """
        try:
            validated = schema.model_validate(raw)
        except ValidationError as exc:
            logger.error(
                "FAILED validate_output source=%s schema=%s errors=%s",
                source,
                schema.__name__,
                exc.errors(include_url=False),
            )
            raise  # re-raise nguyên vẹn — không nuốt, không sửa
        logger.info("OK validate_output source=%s schema=%s", source, schema.__name__)
        return validated


# Instance dùng chung toàn app (một chỗ để monkeypatch khi test).
guardrails = Guardrails()
