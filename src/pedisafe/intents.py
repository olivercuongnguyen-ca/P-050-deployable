"""Nhận diện ý định không phải triệu chứng (tất định, bỏ dấu): chào hỏi, cảm ơn, hỏi về số liệu của bé."""
import re

from .red_flags import normalize

_GREET = re.compile(r"^(?:xin )?chao(?: ban| bot| ad| em| anh| chi| bac si)?$|^(?:hello|hi|hey|alo)(?: ban| bot)?$")
_THANKS = re.compile(r"^(?:cam on|camon|thanks|thank you)(?: ban| bot| nhieu| ban nhieu)?$")

# \b ở hai đầu: "gay" (gầy) không được khớp trong "ngay mai", "beo" không khớp trong từ khác.
_GROWTH_WORDS = re.compile(
    r"\b(?:can nang|tang can|giam can|sut can|chung can|tang truong|phat trien|beo|gay|thap coi|"
    r"nang bao nhieu|nhe can|nang can)\b"
)
_HEIGHT_WORDS = re.compile(r"\b(?:chieu cao|cao bao nhieu|cao qua|thap qua|cao chua|cao du|cao nhu the nao)\b")
_GROWTH_EVAL = re.compile(
    r"binh thuong|on khong|co on|co sao|chuan|du can|qua nhe|qua nang|nhe qua|nang qua|tot khong|"
    r"co van de|dat chuan|the nao|ra sao|duoc khong|cham|\?"
)
_VACCINE_WORDS = re.compile(r"\b(?:tiem|vac xin|vaccine|qua han|mui nao|mui dau|mui tiep)")
_VACCINE_EVAL = re.compile(
    r"du chua|dung lich|tre|qua han|sap toi|sap den|tiep theo|ke tiep|mui nao|can tiem|da tiem|thieu|"
    r"khi nao|bao gio|lich|chua|\?"
)
_EVERYTHING = re.compile(r"moi thu|tong quan|tinh hinh|suc khoe cua be|be (?:co )?khoe|tat ca|nhin chung")
_EVERYTHING_EVAL = re.compile(r"binh thuong|on khong|co on|the nao|ra sao|\?")


def smalltalk(text: str) -> str | None:
    """'greeting' | 'thanks' | None. Chỉ khi cả câu là lời chào/cảm ơn (câu dài hơn là câu hỏi thật)."""
    t = normalize(text).strip(" .!?,~")
    if _THANKS.match(t):
        return "thanks"
    if _GREET.match(t):
        return "greeting"
    return None


def stats_intents(text: str) -> set[str]:
    """Tập {'growth','height','vaccine'}: phụ huynh hỏi số liệu của chính bé (cân nặng, lịch tiêm...) có ổn không."""
    t = normalize(text)
    found: set[str] = set()
    if _GROWTH_WORDS.search(t) and _GROWTH_EVAL.search(t):
        found.add("growth")
    if _HEIGHT_WORDS.search(t) and _GROWTH_EVAL.search(t):
        found.add("height")
    if _VACCINE_WORDS.search(t) and _VACCINE_EVAL.search(t):
        found.add("vaccine")
    if _EVERYTHING.search(t) and _EVERYTHING_EVAL.search(t):
        found |= {"growth", "height_if_any", "vaccine"}  # "mọi thứ ổn không": chỉ thêm mục chiều cao khi bé có số đo
    return found
