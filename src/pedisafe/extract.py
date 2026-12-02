"""Trích xuất bằng từ khóa (tất định): tuổi (tháng), nhiệt độ, chủ đề. LLM chỉ bổ sung khi thiếu."""
import re

from .care_cards import detect_topics
from .duration import extract_duration_hours
from .red_flags import extract_temperature_c, normalize

_DAYS_PER_MONTH = 30.4375
_PREFIX = r"(?:be|con|em|chau|tre)"
# "bé 2 tháng", "con 3 tuổi", "10 ngày tuổi" ; ngày/tuần cần tiền tố hoặc "tuổi" để không nhầm với "sốt 2 ngày"
_AGE_WITH_PREFIX = re.compile(rf"\b{_PREFIX}\s*(?:duoc\s*)?(\d{{1,3}})\s*(thang|tuan|ngay|tuoi|nam)\b(?!\s*(?:nay|roi|qua|truoc|lien tuc))")
_AGE_MONTH_YEAR = re.compile(r"\b(\d{1,3})\s*(thang|tuoi)(?:\s*tuoi)?\b")
_AGE_DAYS_WEEKS_TUOI = re.compile(r"\b(\d{1,3})\s*(ngay|tuan)\s*tuoi\b")
_UNIT_MONTHS = {"thang": 1.0, "tuoi": 12.0, "nam": 12.0, "tuan": 7 / _DAYS_PER_MONTH, "ngay": 1 / _DAYS_PER_MONTH}


def extract_age_months(text: str) -> float | None:
    """Tuổi (tháng) nhỏ nhất trong các cụm tuổi của câu. Câu có thể nhắc nhiều tuổi ("mẹ 30 tuổi,
    bé 2 tháng"); lấy nhỏ nhất để không bỏ sót cờ đỏ của trẻ nhỏ."""
    t = normalize(text)
    ages = [
        int(m.group(1)) * _UNIT_MONTHS[m.group(2)]
        for rx in (_AGE_WITH_PREFIX, _AGE_DAYS_WEEKS_TUOI, _AGE_MONTH_YEAR)
        for m in rx.finditer(t)
    ]
    return round(min(ages), 2) if ages else None


def extract(text: str) -> dict:
    return {
        "age_months": extract_age_months(text),
        "temperature_c": extract_temperature_c(text),
        "duration_hours": extract_duration_hours(text),
        "topics": detect_topics(text),
    }
