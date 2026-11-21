"""Dosage guard: detect dosage questions and scrub dose amounts from output. Pure, deterministic."""
import re

from .red_flags import normalize

PLACEHOLDER = "[không đưa liều — hỏi bác sĩ/dược sĩ]"

_DRUGS = r"paracetamol|acetaminophen|hapacol|efferalgan|panadol|tylenol|ibuprofen|brufen|nurofen|" \
         r"amoxicillin|augmentin|oresol|vitamin d|vitamin|kem|thuoc|siro|ha sot"
_QUESTION_RULES = [
    re.compile(r"\blieu\b"),  # liều, liều lượng, tính liều
    re.compile(r"(?:bao nhieu|may|nhieu)\s*(?:ml|mg|mcg|cc|g|vien|goi|giot|ong|thia|muong)\b"),
    re.compile(r"\b(?:mg|ml|mcg)\s*/?\s*kg\b"),
    re.compile(rf"(?:{_DRUGS}).*(?:bao nhieu|may lan|uong|cho be|nhỏ|nho)|(?:bao nhieu|may lan|uong).*(?:{_DRUGS})"),
]
_STRONG_DRUG = re.compile(r"paracetamol|acetaminophen|hapacol|efferalgan|panadol|tylenol|ibuprofen|brufen|nurofen|"
                          r"amoxicillin|augmentin")

_UNIT = r"(?:mg|mcg|µg|ml|cc|g|viên|gói|giọt|ống|thìa|muỗng)"
_NUM = r"(?:\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?|[½¼¾]|một|hai|ba|bốn|năm|sáu|nửa|rưỡi)"
_DOSE_RE = re.compile(
    rf"(?<![\w/]){_NUM}(?:\s*(?:-|–|đến|tới)\s*{_NUM})?\s*{_UNIT}(?:\s*/\s*(?:kg|lần|ngày|giờ))?(?![\w])",
    re.IGNORECASE,
)


def is_dosage_question(text: str) -> bool:
    t = normalize(text)
    if any(r.search(t) for r in _QUESTION_RULES[:3]):
        return True
    # Tên thuốc + ý hỏi cách dùng/lượng ("paracetamol cho bé 10kg thì uống thế nào")
    return bool(_STRONG_DRUG.search(t) and re.search(r"uong|cho be|cho uong|nho|bao nhieu|may|lan", t))


def contains_dose(text: str) -> bool:
    return bool(_DOSE_RE.search(text))


def scrub_output(text: str) -> str:
    return _DOSE_RE.sub(PLACEHOLDER, text)
