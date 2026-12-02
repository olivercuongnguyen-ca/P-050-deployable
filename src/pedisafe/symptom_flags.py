"""Cờ VÀNG (warning) / ĐỎ (emergency) theo triệu chứng + thời lượng. Thuần, tất định, không gọi LLM.

Luật nằm trong data/symptom_flags.yaml (đổi mức bằng cách sửa `severity`, không sửa code). Chạy trong
red_flag_node SAU red_flags.check: cờ `emergency` gộp vào cờ đỏ (dừng pipeline, tạo ca bác sĩ như cũ);
cờ `warning` chỉ gắn banner "Cần chú ý" vào câu trả lời — KHÔNG tự tạo ca bác sĩ (giữ quyết định GR-A7:
tránh quá tải hàng đợi). Không có số liều nào trong `advice`; output_guard vẫn quét lại.
"""
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml

from .care_cards import TOPIC_PATTERNS
from .red_flags import is_negated, normalize

RULES_PATH = Path(__file__).resolve().parents[2] / "data" / "symptom_flags.yaml"
Severity = Literal["warning", "emergency"]

# Từ nêu chính triệu chứng (khác TOPIC_PATTERNS['sot'] còn khớp cả tên thuốc hạ sốt). "hapacol" một mình
# không có nghĩa bé đang sốt => không bật cờ.
_MENTION = {**TOPIC_PATTERNS, "sot": r"\bsot\b|\bnong\b|\bnhiet do\b"}


@dataclass(frozen=True)
class SymptomFlag:
    code: str
    severity: Severity
    reason: str
    advice: str
    source: str


@lru_cache(maxsize=1)
def load_rules(path: Path = RULES_PATH) -> tuple[dict, ...]:
    with path.open(encoding="utf-8") as f:
        return tuple(yaml.safe_load(f).get("rules") or [])


def _mentioned(topic: str, text: str) -> bool:
    """Câu nêu triệu chứng của chủ đề này và KHÔNG phủ định ("bé không sốt", "hết sốt 2 ngày rồi")."""
    pattern = _MENTION.get(topic)
    return bool(pattern) and any(not is_negated(text, m.start()) for m in re.finditer(pattern, text))


def _applies(when: dict, *, text: str, topics: list[str], duration_hours: float | None,
             temperature_c: float | None, age_months: float | None) -> bool:
    topic = when.get("topic")
    if not topic or topic not in topics or not _mentioned(topic, text):
        return False
    # Tuổi chưa rõ => không loại luật (cờ đỏ dưới 3 tháng đã chạy trước và xử lý riêng).
    if age_months is not None and age_months < when.get("min_age_months", 0):
        return False
    # Thiếu thời lượng / nhiệt độ thì KHÔNG bật luật cần dữ kiện đó (không đoán).
    for key, value in (("min_duration_hours", duration_hours), ("min_temperature_c", temperature_c)):
        minimum = when.get(key)
        if minimum is not None and (value is None or value < minimum):
            return False
    return True


def check(
    text: str,
    topics: list[str],
    duration_hours: float | None = None,
    temperature_c: float | None = None,
    age_months: float | None = None,
    rules: tuple[dict, ...] | None = None,
) -> list[SymptomFlag]:
    rules = load_rules() if rules is None else rules
    t = normalize(text)
    return [
        SymptomFlag(r["id"], r["severity"], r["reason"], r.get("advice", ""), r.get("source", ""))
        for r in rules
        if r.get("severity") in ("warning", "emergency")
        and _applies(r.get("when") or {}, text=t, topics=topics, duration_hours=duration_hours,
                     temperature_c=temperature_c, age_months=age_months)
    ]
