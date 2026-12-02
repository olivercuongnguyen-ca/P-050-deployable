"""Trích thời lượng triệu chứng (giờ) từ câu của phụ huynh. Thuần, tất định, không đoán.

Chỉ trả số khi câu nêu rõ: "3 ngày", "2 hôm nay", "48 tiếng", "1 tuần", "hai ngày nay", "từ hôm qua".
"mấy ngày", "vài hôm", "nhiều ngày" => None (không đoán). Không tính: tuổi của bé ("bé 2 ngày tuổi"),
mốc đã qua ("tiêm 2 ngày trước", "cách đây 2 ngày"), mốc tương lai ("sau 2 ngày", "2 ngày tới"),
giờ trong ngày ("lúc 3 giờ sáng") và câu phủ định sốt ("không sốt 3 ngày nay", "hết sốt 2 ngày rồi").
Nhiều khoảng thời gian trong câu => lấy lớn nhất (an toàn: thà nhắc đi khám còn hơn bỏ sót).
"""
import re

from .red_flags import normalize

# Chữ số tiếng Việt (đã bỏ dấu). "nam/bay/tam/chin" trùng từ khác ("bây giờ") nên chỉ nhận với đơn vị
# ngày/hôm/tuần. "sáu" KHÔNG nhận: bỏ dấu thành "sau" trùng "sốt sau ngày tiêm" — phụ huynh viết "6 ngày" thì vẫn tính.
_WORDS_ALL = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "muoi": 10}
_WORDS_DAYS_ONLY = {"nam": 5, "bay": 7, "tam": 8, "chin": 9}
_DAY_UNITS = ("ngay", "hom", "tuan")
_UNIT_HOURS = {"ngay": 24.0, "hom": 24.0, "tuan": 168.0, "gio": 1.0, "tieng": 1.0, "h": 1.0}

_NUM = r"(?P<num>\d+(?:[.,]\d+)?|" + "|".join([*_WORDS_ALL, *_WORDS_DAYS_ONLY]) + r")"
_DURATION = re.compile(rf"\b{_NUM}\s*(?P<unit>ngay|hom|tuan|gio|tieng|h)\b")
_SINCE_RELATIVE = re.compile(
    r"\b(?:tu|ke tu|bat dau tu)\s+(?:(?:toi|dem|chieu|sang|trua)\s+)?(?P<day>hom qua|hom kia|qua)\b"
)
# "từ tối qua" ≈ 1 ngày (xấp xỉ; thấp hơn mọi ngưỡng ≥ 48 giờ nên không gây cờ nhầm)
_RELATIVE_HOURS = {"hom qua": 24.0, "qua": 24.0, "hom kia": 48.0}

_PAST_OR_FUTURE_BEFORE = re.compile(r"\b(?:cach(?: day)?|sau)\s*$")
_CLOCK_TIME_BEFORE = re.compile(r"\b(?:luc|vao|toi|sang|trua|chieu|dem)\s*$")
_NOT_DURATION_AFTER = re.compile(r"\s*(?:tuoi|truoc|toi|nua)\b")
_CLOCK_TIME_AFTER = re.compile(r"\s*(?:sang|trua|chieu|toi|dem|truoc)\b")
_AGE_PREFIX_BEFORE = re.compile(r"\b(?:be|con|em|chau|tre)\s*(?:duoc\s*)?$")
_STILL_GOING_AFTER = re.compile(r"\s*(?:nay|roi|qua|lien tuc)\b")
_CLAUSE_BREAK = re.compile(r"[,;.!?\n]|\b(?:va|nhung|ma|roi)\b")
_NEGATED_FEVER_BEFORE = re.compile(r"\b(?:khong|ko|chua|het|hong)\s+(?:co\s+|bi\s+)?(?:sot|nong)\b[^,;.!?\n]*$")


def _hours_of(num: str, unit: str) -> float | None:
    if num in _WORDS_ALL:
        value = float(_WORDS_ALL[num])
    elif num in _WORDS_DAYS_ONLY:
        if unit not in _DAY_UNITS:
            return None
        value = float(_WORDS_DAYS_ONLY[num])
    else:
        value = float(num.replace(",", "."))
    if unit == "h" and not num[0].isdigit():
        return None
    return value * _UNIT_HOURS[unit] if value > 0 else None


def _counts(t: str, m: re.Match) -> bool:
    """Khoảng thời gian này có phải thời lượng triệu chứng đang diễn ra không?"""
    unit = m.group("unit")
    clause = _CLAUSE_BREAK.split(t[: m.start()])[-1].rstrip()
    after = t[m.end():]
    if _PAST_OR_FUTURE_BEFORE.search(clause) or _NOT_DURATION_AFTER.match(after):
        return False
    if unit in _DAY_UNITS and _AGE_PREFIX_BEFORE.search(clause) and not _STILL_GOING_AFTER.match(after):
        return False  # "bé 3 ngày" = tuổi (extract_age_months lo), "con 3 ngày nay sốt" = thời lượng
    if unit not in _DAY_UNITS and (_CLOCK_TIME_BEFORE.search(clause) or _CLOCK_TIME_AFTER.match(after)):
        return False  # "lúc 3 giờ sáng"
    return not _NEGATED_FEVER_BEFORE.search(clause)


def extract_duration_hours(text: str) -> float | None:
    """Thời lượng lớn nhất (giờ) nêu rõ trong câu, hoặc None nếu không có / không chắc."""
    t = normalize(text)
    found = [
        hours
        for m in _DURATION.finditer(t)
        if _counts(t, m) and (hours := _hours_of(m.group("num"), m.group("unit"))) is not None
    ]
    found += [
        _RELATIVE_HOURS[m.group("day")]
        for m in _SINCE_RELATIVE.finditer(t)
        if not _NEGATED_FEVER_BEFORE.search(_CLAUSE_BREAK.split(t[: m.start()])[-1])
    ]
    return max(found) if found else None
