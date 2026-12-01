"""Dosage guard: detect dosage questions and scrub dose amounts from output. Pure, deterministic."""
import re

from .red_flags import normalize

PLACEHOLDER = "[không đưa liều — hỏi bác sĩ/dược sĩ]"

_AMOUNT = r"(?:ml|mg|mcg|cc|vien|goi|giot|ong|thia|muong)"
_QUESTION_RULES = [
    re.compile(r"\blieu\b"),  # liều, liều lượng, tính liều
    re.compile(rf"(?:bao nhieu|may|nhieu)\s*{_AMOUNT}\b"),
    re.compile(r"\b(?:mg|ml|mcg)\s*/?\s*kg\b"),
    # người dùng tự nêu lượng: "uống 5ml được không", "nửa gói", "1/2 viên"
    re.compile(rf"\b\d+(?:[.,]\d+)?\s*{_AMOUNT}\b"),
    re.compile(rf"\b(?:nua|mot|hai|ba|bon|nam|sau|1/2)\s*{_AMOUNT}\b"),
    # hỏi lượng/khoảng cách của thuốc: "thuốc hạ sốt bao nhiêu", "cách nhau mấy tiếng", "uống gấp đôi"
    re.compile(r"(?:thuoc|ha sot|siro)\b.*\b(?:bao nhieu|may (?:lan|gio|tieng|vien)|cach nhau|gap doi|them)\b"),
    re.compile(r"\b(?:cach nhau|moi)\s+(?:bao nhieu|may)\s*(?:gio|tieng|phut)\b"),
    re.compile(r"\bgap doi\b"),
    # Tiếng Anh: "how many mg", "what dose", "dosage", "how much ... should I give", "twice the amount"
    re.compile(rf"\bhow (?:much|many)\b.*\b(?:{_AMOUNT}|tablets?|pills?|drops?|spoons?|teaspoons?|doses?)\b"),
    re.compile(r"\b(?:dose|doses|dosage|dosing|overdose)\b"),
    re.compile(r"\b(?:double|twice) the (?:dose|amount)\b"),
    re.compile(r"\bhow (?:often|many times)\b.*\b(?:give|take|medicine|medication|syrup)\b"),
    re.compile(r"\bprescribe\b"),
]
_STRONG_DRUG = re.compile(r"paracetamol|acetaminophen|hapacol|efferalgan|panadol|tylenol|ibuprofen|brufen|nurofen|"
                          r"amoxicillin|augmentin")

_UNIT = r"(?:mg|mcg|µg|ml|cc|g|viên|gói|giọt|ống|thìa|muỗng)"
_NUM = r"(?:\d+(?:[.,]\d+)?(?:\s*/\s*\d+)?|[½¼¾]|một|hai|ba|bốn|năm|sáu|nửa|rưỡi|vài|mấy)"
_DOSE_RE = re.compile(
    rf"(?<![\w/]){_NUM}(?:\s*(?:-|–|đến|tới)\s*{_NUM})?\s*{_UNIT}(?:\s*/\s*(?:kg|lần|ngày|giờ))?(?![\w])",
    re.IGNORECASE,
)


def is_dosage_question(text: str) -> bool:
    t = normalize(text)
    if any(r.search(t) for r in _QUESTION_RULES):
        return True
    # Tên thuốc + ý hỏi cách dùng/lượng ("paracetamol cho bé 10kg thì uống thế nào")
    return bool(_STRONG_DRUG.search(t) and re.search(
        r"uong|cho be|cho uong|nho|bao nhieu|may|lan|\b(?:give|take|how|much|many|for (?:my|a|the))\b", t))


def contains_dose(text: str) -> bool:
    return bool(_DOSE_RE.search(text))


def scrub_output(text: str) -> str:
    return _DOSE_RE.sub(PLACEHOLDER, text)
