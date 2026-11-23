"""Red-flag rules on Vietnamese text (accent-insensitive) + age in months. Pure, deterministic.

Runs BEFORE the dosage guard: any flag => stop and advise emergency care (115).
"""
import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class RedFlag:
    code: str
    reason: str


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


# Phủ định chỉ có hiệu lực khi đứng NGAY trước triệu chứng (kèm tối đa 2 từ đệm như "có", "bị", "thấy",
# "dấu hiệu") và trong CÙNG mệnh đề. "không ăn, co giật" => co giật vẫn là cờ đỏ.
_NEGATION_BEFORE = re.compile(
    r"(?:khong|ko|chua|het|hong)\s+(?:(?:co|bi|thay|he|con|dau hieu|trieu chung)\s+){0,2}$"
)
_CLAUSE_BREAK = re.compile(r"[,;.!?\n]|\b(?:va|nhung|ma|roi)\b")

# (code, reason, regex on normalized text, negatable)
_RULES = [
    ("seizure", "Co giật",
     r"co giat|con giat|dong kinh|giat nay nguoi|tron nguoc|cung nguoi|giat co", True),
    ("lethargy", "Li bì, khó đánh thức hoặc lơ mơ",
     r"li bi|lim di|lo mo|me man|hon me|bat tinh|ngat xiu|ngu li|kho danh thuc|danh khong day|"
     r"goi khong day|met lu|met la|khong phan ung", True),
    ("not_feeding", "Không bú/uống được",
     r"khong (?:chiu |con )?(?:bu|uong|an uong)(?! thuoc)|bo bu|bo uong", False),
    ("breathing", "Khó thở, thở rút lõm hoặc tím tái",
     r"kho tho|tho rut lom|rut lom|tho gap|tho kho khe|tho khong ra hoi|ngung tho|tho rit|"
     r"tim tai|tim moi|moi tim|tim tay|tim chan", True),
    ("dehydration", "Dấu hiệu mất nước nặng",
     r"mat nuoc nang|thop lom|mat trung|mat lom|khoc khong (?:co )?nuoc mat|"
     r"khong (?:di )?tieu(?: duoc)?(?: \w+){0,3} (?:6|8|12) ?(?:gio|tieng)", False),
    ("hemorrhagic_rash", "Ban xuất huyết (ban không mất khi ấn)",
     r"xuat huyet|ban tim|cham xuat|ban do khong (?:mat|bien mat)|khong (?:mat|bien mat) khi (?:an|ep)", True),
]

_TEMP_UNIT = re.compile(r"(?<![\d.,])(3[4-9]|4[0-3])(?:[.,](\d))?\s*(?:do|°|oc\b|c\b)")
_TEMP_AFTER_FEVER = re.compile(r"(?:sot|nong)\s*(?:len |khoang |hon )?(3[4-9]|4[0-3])(?:[.,](\d))?(?![\d]|\s*(?:ngay|tuan|thang|tuoi))")
_FEVER_WORD = re.compile(r"\bsot\b|\bnong\b|\bnhiet do\b")
FEVER_LIMIT_C = 38.0
FEVER_MAX_AGE_MONTHS = 3


def _negated(text: str, start: int) -> bool:
    clause = _CLAUSE_BREAK.split(text[:start])[-1]
    return bool(_NEGATION_BEFORE.search(clause))


def _temperatures(text: str) -> list[float]:
    temps = []
    for rx in (_TEMP_UNIT, _TEMP_AFTER_FEVER):
        for m in rx.finditer(text):
            temps.append(float(m.group(1) + "." + (m.group(2) or "0")))
    return temps


def extract_temperature_c(text: str) -> float | None:
    """Nhiệt độ (°C) cao nhất nêu trong câu, hoặc None nếu không có số đo."""
    temps = _temperatures(normalize(text))
    return max(temps) if temps else None


def _fever_under_3m(text: str, age_months: float) -> bool:
    if age_months >= FEVER_MAX_AGE_MONTHS:
        return False
    temps = _temperatures(text)
    if temps:
        return max(temps) >= FEVER_LIMIT_C
    # Có nói "sốt" nhưng không có số đo: báo thận trọng với trẻ dưới 3 tháng.
    return any(not _negated(text, m.start()) for m in re.finditer(r"\bsot\b", text))


def check(text: str, age_months: float) -> list[RedFlag]:
    t = normalize(text)
    flags: list[RedFlag] = []
    if _fever_under_3m(t, age_months):
        flags.append(RedFlag("fever_under_3m", "Trẻ dưới 3 tháng tuổi bị sốt (≥38°C)"))
    for code, reason, pattern, negatable in _RULES:
        for m in re.finditer(pattern, t):
            if negatable and _negated(t, m.start()):
                continue
            flags.append(RedFlag(code, reason))
            break
    return flags
