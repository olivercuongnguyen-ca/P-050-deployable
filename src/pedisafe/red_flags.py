"""Red-flag rules on Vietnamese text (accent-insensitive) + age in months. Pure, deterministic.

Runs BEFORE the dosage guard and Vaccine RAG: any flag => stop and advise emergency care (115).
Includes WHO IMCI / QĐ 3312 general pediatric red flags plus post-vaccination red flags
(TT 51/2017/TT-BYT anaphylaxis, persistent crying >= 3h, suspected intussusception after Rota).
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
    r"(?:khong|ko|chua|het|hong)\s+(?:(?:co|bi|thay|he|con|noi|xuat hien|dau hieu|trieu chung)\s+){0,2}$"
)
_CLAUSE_BREAK = re.compile(r"[,;.!?\n]|\b(?:va|nhung|ma|roi)\b")

# (code, reason, regex on normalized text, negatable)
_RULES = [
    ("seizure", "Co giật",
     r"co giat|con giat|dong kinh|giat nay nguoi|tron nguoc|cung nguoi|giat co", True),
    ("lethargy", "Li bì, khó đánh thức hoặc lơ mơ",
     r"li bi|lim di|lo mo|me man|hon me|bat tinh|ngat xiu|ngu li|kho danh thuc|danh khong day|"
     r"goi khong day|met lu|met la|khong phan ung|"
     # Diễn đạt gián tiếp — BV Nhi TW: "gọi hỏi không đáp lại, không co tay chân khi bị véo" (chờ bác sĩ duyệt)
     r"goi (?:hoi |thi |may )?(?:khong|chang) (?:tra loi|dap lai)|"
     r"veo[^,;.!?\n]{0,30}khong (?:co|rut) (?:lai|tay|chan)|"
     # "Khó đánh thức" chỉ có nghĩa khi bị gọi/lay: "hé mắt rồi ngủ tiếp" lúc trở mình là bình thường.
     r"(?:goi|lay|danh thuc)[^,;.!?\n]{0,15}he mat[^,;.!?\n]{0,10}ngu (?:tiep|lai)", True),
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

# --- Cờ đỏ đặc thù sau tiêm chủng (TT 51/2017/TT-BYT, QĐ 95/QĐ-PB, WHO Reaction Rates / AEFI) ---
_EDU_QUESTION = re.compile(
    r"\b(?:la gi|nhu the nao|nguy co|ti le|ty le|co gay|co the gay|phong ngua|co hay bi|co de bi|"
    r"tien su|tung bi|co duoc uong|co uong duoc|co duoc tiem|co tiem duoc)\b"
)

# 1. Phản vệ theo TT 51/2017/TT-BYT (+ trạng thái mềm nhũn/tái nhợt HHE sau tiêm)
_ANAPHYLAXIS_PHYSICAL = re.compile(
    r"\bphu mach\b|\b(?:me day|may day)\b|"
    r"(?:phat ban|noi ban|man do|noi man)\s+(?:lan nhanh|toan than|khap nguoi)|"
    r"(?:sung|phu)(?: ne)?\s+(?:mat|moi|mi mat|luoi|hong|co hong|thanh quan)\b|"
    r"nghet co hong|cung luoi|co that thanh quan|tut huyet ap|"
    r"mem nhun|nguoi lanh ngat|tay chan lanh ngat|noi van tim|da tai nhot|\btai nhot\b|"
    r"(?:khan tieng|mat tieng)\s+(?:dot ngot|sau tiem)|"
    r"sau tiem[^;.!?\n]{0,45}\bkhan tieng\b|"
    r"\bkhan tieng\b[^;.!?\n]{0,45}(?:sung|me day|may day|phat ban|kho tho|tho rit|sau tiem)"
)
_ANAPHYLAXIS_TERM = re.compile(r"\b(?:soc )?phan ve\b")
_ANAPHYLAXIS_ACTIVE_CTX = re.compile(
    r"\b(?:nghi|dang|vua|moi tiem|tiem xong|noi |sung |kho tho|tho rit|tim tai|ngat|li bi|"
    r"mem nhun|tai nhot|khan tieng|non |dau bung|cap cuu)\b"
)

# 2. Khóc thét / quấy khóc liên tục không dỗ được >= 3 giờ sau tiêm
CRYING_LIMIT_HOURS = 3.0
_VN_HOURS = {"ba": 3.0, "bon": 4.0, "nam": 5.0, "sau": 6.0, "bay": 7.0, "tam": 8.0}
_HOUR_TOKEN = r"(\d+(?:[.,]\d+)?|ba|bon|nam|sau|bay|tam)\s*(?:gio|tieng|h\b)(?!\s*(?:sang|trua|chieu|toi|dem|truoc))"
_STRONG_CRY = (
    r"(?:khoc thet|khoc du doi|khoc dai dang|khoc lien tuc|khoc khong ngung|"
    r"khoc khong do(?: duoc)?|khoc mai|quay khoc (?:lien tuc|du doi|khong do(?: duoc)?|khong ngung|dai dang))"
)
_CRY_STRONG_THEN_HOURS = re.compile(
    rf"{_STRONG_CRY}(?:(?!(?:di )?tieu\b|ngu\b)[^;.!?\n]){{0,45}}?(?:hon |tren |tu |suot |>= ?|≥ ?)?{_HOUR_TOKEN}"
)
_CRY_GENERIC_THEN_HOURS = re.compile(
    rf"\b(?:quay )?khoc\b[^,;.!?\n]{{0,25}}?(?P<pre>suot |lien tuc |lien |hon |tren |>= ?|≥ )?{_HOUR_TOKEN}"
    r"(?P<post>\s*(?:lien tuc|lien|dong ho|khong ngung|khong nin|khong do))?"
)
_HOURS_THEN_STRONG_CRY = re.compile(
    rf"(?:suot |lien tuc |hon |tren |da |>= ?|≥ ?){_HOUR_TOKEN}[^;.!?\n]{{0,30}}?{_STRONG_CRY}"
)

# 3. Dấu hiệu nghi lồng ruột (đặc biệt sau uống vắc xin Rota)
_ROTA_WORD = re.compile(r"\b(?:rota|rotavirus|rotarix|rotateq|rotavin)\b")
_INTUSSUSCEPTION_STOOL_OR_POSTURE = re.compile(
    r"phan (?:nhay mau|co mau|lan mau|mau ca|nhu mut|mut dau)|"
    r"di (?:ngoai|cau) (?:ra mau|phan nhay mau|nhay mau)|dai tien ra mau|"
    r"(?:co chan|keo chan|co goi|rut chan|ep chan)\s+(?:len|vao|sat)\s+bung"
)
_INTUSSUSCEPTION_COLIC = re.compile(
    r"khoc thet tung con|khoc tung con|dau bung tung con|dau bung du doi|quan bung"
)
_INTUSSUSCEPTION_COLIC_SUPPORT = re.compile(
    r"\brota\b|rotavirus|rotarix|rotateq|rotavin|\bnon\b|\boi\b|"
    r"bung chuong|chuong bung|co chan|co goi|nhay mau|phan.*mau|tai nhot|li bi"
)
_ROTA_SEVERE_GI = re.compile(
    r"non nhieu|non lien tuc|non oi nhieu|non ra mat|non dich xanh|non dich vang|bung chuong|chuong bung"
)
_INTUSSUSCEPTION_TERM = re.compile(r"\blong ruot\b")
_INTUSSUSCEPTION_ACTIVE_CTX = re.compile(
    r"\b(?:nghi|dang|vua|sau uong|uong xong|khoc|non|oi|dau bung|phan|mau|co chan|co goi|"
    r"bung chuong|chuong bung|tai nhot|li bi|cap cuu)\b"
)


def _negated(text: str, start: int) -> bool:
    clause = _CLAUSE_BREAK.split(text[:start])[-1]
    return bool(_NEGATION_BEFORE.search(clause))


def is_negated(text: str, start: int) -> bool:
    """Từ khóa bắt đầu ở `start` (trên văn bản đã `normalize`) có bị phủ định ngay trước không ("không sốt")."""
    return _negated(text, start)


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


def _parse_hours(token: str) -> float:
    if token in _VN_HOURS:
        return _VN_HOURS[token]
    return float(token.replace(",", "."))


def _anaphylaxis(text: str) -> bool:
    for m in _ANAPHYLAXIS_PHYSICAL.finditer(text):
        if not _negated(text, m.start()):
            return True
    for m in _ANAPHYLAXIS_TERM.finditer(text):
        if _negated(text, m.start()):
            continue
        if _EDU_QUESTION.search(text) and not _ANAPHYLAXIS_ACTIVE_CTX.search(text):
            continue
        return True
    return False


def _persistent_crying_3h(text: str) -> bool:
    for m in _CRY_STRONG_THEN_HOURS.finditer(text):
        if not _negated(text, m.start()) and _parse_hours(m.group(1)) >= CRYING_LIMIT_HOURS:
            return True
    for m in _CRY_GENERIC_THEN_HOURS.finditer(text):
        if _negated(text, m.start()):
            continue
        if (m.group("pre") or m.group("post")) and _parse_hours(m.group(2)) >= CRYING_LIMIT_HOURS:
            return True
    for m in _HOURS_THEN_STRONG_CRY.finditer(text):
        if not _negated(text, m.start()) and _parse_hours(m.group(1)) >= CRYING_LIMIT_HOURS:
            return True
    return False


def _intussusception_rota(text: str) -> bool:
    for m in _INTUSSUSCEPTION_STOOL_OR_POSTURE.finditer(text):
        if not _negated(text, m.start()):
            return True
    for m in _INTUSSUSCEPTION_COLIC.finditer(text):
        if not _negated(text, m.start()) and _INTUSSUSCEPTION_COLIC_SUPPORT.search(text):
            return True
    if _ROTA_WORD.search(text):
        for m in _ROTA_SEVERE_GI.finditer(text):
            if not _negated(text, m.start()):
                return True
    for m in _INTUSSUSCEPTION_TERM.finditer(text):
        if _negated(text, m.start()):
            continue
        if _EDU_QUESTION.search(text) and not _INTUSSUSCEPTION_ACTIVE_CTX.search(text):
            continue
        return True
    return False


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
    if _anaphylaxis(t):
        flags.append(
            RedFlag(
                "anaphylaxis",
                "Dấu hiệu nghi phản vệ sau tiêm (sưng mặt/môi/mi mắt, mề đay lan nhanh, khàn tiếng hoặc mềm nhũn)",
            )
        )
    if _persistent_crying_3h(t):
        flags.append(
            RedFlag(
                "persistent_crying_3h",
                "Khóc thét hoặc quấy khóc liên tục không dỗ được ≥ 3 giờ sau tiêm",
            )
        )
    if _intussusception_rota(t):
        flags.append(
            RedFlag(
                "intussusception_rota",
                "Dấu hiệu nghi lồng ruột (khóc từng cơn co chân lên bụng, nôn nhiều hoặc phân nhầy máu sau uống Rota)",
            )
        )
    return flags
