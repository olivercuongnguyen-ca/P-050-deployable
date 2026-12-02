"""Nhận diện ý định không phải triệu chứng (tất định, bỏ dấu): chào hỏi, cảm ơn, hỏi số liệu của bé,
và tách riêng hai luồng tiêm chủng:
  - `vaccine_status`: hỏi tiến độ / lịch tiêm riêng của bé trong hồ sơ DB (tất định, status.py).
  - `vaccine_info`: hỏi kiến thức mũi tiêm, tác dụng phụ, sàng lọc trước tiêm, chăm sóc sau tiêm (Vaccine RAG).
"""
import re
from typing import Literal

from .red_flags import normalize

VaccineIntent = Literal["vaccine_status", "vaccine_info"]

_GREET = re.compile(r"^(?:xin )?chao(?: ban| bot| ad| em| anh| chi| bac si)?$|^(?:hello|hi|hey|alo)(?: ban| bot)?$")
_THANKS = re.compile(r"^(?:cam on|camon|thanks|thank you)(?: ban| bot| nhieu| ban nhieu)?$")

# \b ở hai đầu: "gay" (gầy) không được khớp trong "ngay mai" hoặc động từ "gây" ("gây sốt", "gây lồng ruột"...).
_GROWTH_WORDS = re.compile(
    r"\b(?:can nang|tang can|giam can|sut can|chung can|tang truong|phat trien|beo|thap coi|"
    r"nang bao nhieu|nhe can|nang can)\b|"
    r"(?<!nguy co )(?<!co the )\bgay\b(?!\s+(?:ra|benh|sot|dau|ho|non|sung|long ruot|phan ve|"
    r"bien chung|nguy|tac dung|di ung|tu vong|co giat|hai|nhiem|viem|liet|doc|ban))"
)
_HEIGHT_WORDS = re.compile(r"\b(?:chieu cao|cao bao nhieu|cao qua|thap qua|cao chua|cao du|cao nhu the nao)\b")
_GROWTH_EVAL = re.compile(
    r"binh thuong|on khong|co on|co sao|chuan|du can|qua nhe|qua nang|nhe qua|nang qua|tot khong|"
    r"co van de|dat chuan|the nao|ra sao|duoc khong|cham|\?"
)

# Ngữ cảnh liên quan đến tiêm chủng / vắc xin (tránh bắt nhầm bệnh đang mắc như "bé bị cúm/thủy đậu").
_SPECIFIC_VACCINE = re.compile(
    r"\b(?:bcg|5 trong 1|5-trong-1|5in1|6 trong 1|6-trong-1|6in1|dpt|dtap|dtwp|combe five|quinvaxem|"
    r"infanrix hexa|hexaxim|opv|ipv|polio|rota|rotavirus|rotarix|rotateq|rotavin|mmr|priorix|"
    r"jev|jevax|imojev|pcv|pcv10|pcv13|pcv15|pcv20|synflorix|prevenar|phe cau|varicella|varivax|varilrix|"
    r"vaxigrip|influvac|nao mo cau|meningococcal|mengoc|menactra|menquadfi|bexsero|havax|avaxim|hepa|hepb|hbsag)\b"
)
_VACCINE_CONTEXT = re.compile(
    r"\b(?:tiem|vac xin|vaccine|mui tiem|tiem chung|tcmr|so tiem|qua han mui|mui nao|mui dau|mui tiep|"
    r"mui bat buoc|bat buoc tiem)\b|"
    + _SPECIFIC_VACCINE.pattern
)

# Ý định hỏi KIẾN THỨC mũi tiêm (Vaccine RAG) — tách khỏi hỏi tiến độ sổ tiêm của bé.
_VACCINE_INFO_CUES = re.compile(
    r"tac dung phu|phan ung|sau tiem|sau khi tiem|tiem xong|tiem ve|sau uong|uong xong|"
    r"vet tiem|cho tiem|mung mu|co mu|len seo|seo lao|sung do|sung dau|cuc cung|not san|"
    r"noi ban|phat ban|sot muon|co binh thuong|binh thuong khong|co sao khong|"
    r"(?:hay |co )?(?:bi |gay )?(?:sot|sung|dau|quay|noi ban|long ruot|phan ve)|"
    r"chuom|dap la|khoai tay|chanh|dan cao|cham soc|theo doi|lam gi sau|non tro|bi tro|long ruot|phan ve|"
    r"phong benh|phong duoc|phong ngua|ngan ngua|tac dung\b|hieu qua|co che|la gi|"
    r"khong tiem|bo tiem|co can tiem|nen tiem|tai sao|vi sao|nguy co|bien chung|an toan khong|"
    r"tiem roi|co chac|van bi benh|van mac|qua tai mien dich|"
    r"gom nhung mui|nhung mui nao|cho tre so sinh|danh muc tcmr|do tuoi|gioi han tuoi|"
    r"(?:may|bao nhieu)\s*(?:thang|tuoi)\s*(?:thi |moi |se )?(?:tiem|uong)|"
    r"(?:tiem|uong)(?:\s+\S+){0,3}\s*(?:luc |tu )?(?:may|bao nhieu)\s*(?:thang|tuoi)|"
    r"(?:tiem|uong)(?:\s+\S+){0,3}\s+duoc khong|co duoc (?:tiem|uong)|du dieu kien|sang loc|tam hoan|chong chi dinh|"
    r"tiem cung luc|cung luc|tiem xen ke|xen ke|doi sang|chuyen sang|so sanh|khac nhau|khac gi|"
    r"cai nao|loai nao|it sot hon|tot hon|toan te bao|vo bao|"
    r"tiem lai tu dau|tiem bu|quen lich|quen mui|"
    r"(?:tre lich|tre mui)[^,;.!?\n]{0,25}(?:co sao|thi sao|lam sao|co phai|co mat|tiem lai|tiem bu)|"
    r"me duong tinh|hbsag|sinh non|duoi 2 ?kg|30 phut|24 ?- ?48|hach nach"
)

# Cue "yếu" hỏi kiến thức vắc xin theo chương trình / bệnh ("vắc xin nào", "bắt buộc", "miễn phí"...). Chỉ xét SAU cue
# tiến độ sổ tiêm để câu như "mũi nào sắp đến hạn" vẫn là vaccine_status.
_VACCINE_INFO_CUES_WEAK = re.compile(
    r"\bbat buoc\b|\btu nguyen\b|mien phi|\bdich vu\b|\bco phi\b|mat phi|"
    r"vac xin nao|loai vac xin|tiem gi\b|tiem nao\b|tiem nhung (?:mui|vac xin|loai)|"
    r"co vac xin|co mui tiem|vac xin (?:phong|cho benh)\b"
)

# Hỏi "bệnh X thì tiêm vắc xin nào" — dùng để (1) truy xuất theo bệnh trong vaccine_rag, (2) không bắt nhầm tên bệnh
# ("ho gà") thành chủ đề triệu chứng ("ho") trong care_cards.detect_topics.
DISEASE_LOOKUP_CUE = re.compile(
    r"vac xin nao|loai vac xin|mui nao|loai nao|tiem gi\b|tiem nao\b|tiem nhung (?:mui|vac xin|loai)|"
    r"co vac xin|co mui tiem|vac xin (?:phong|cho benh)\b|phong (?:duoc |ngua |tranh )?benh|tot nhat|nen chon"
)

# Ý định hỏi TIẾN ĐỘ / LỊCH TIÊM RIÊNG CỦA BÉ trong hồ sơ DB (status.py).
_VACCINE_STATUS_CUES = re.compile(
    r"du chua|da tiem du|tiem du|dung lich|qua han|sap toi|sap den|tiep theo|ke tiep|con thieu|thieu mui|"
    r"da tiem\s+(?:bao nhieu|may|nhung|mui)|da tiem[^,;.!?\n]{0,25}chua|tiem may mui roi|"
    r"can tiem mui nao|mui nao\s*(?:sap|can|chua|qua|tre)|tre lich[^,;.!?\n]{0,20}mui nao|"
    r"(?:khi nao|bao gio)\s+(?:be |con |em |chau )?(?:den lich |phai |can |se )?tiem|"
    r"lich tiem(?: chung)? cua (?:be|con|em|chau)|so tiem|tien do tiem|kiem tra lich tiem"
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


def vaccine_intent(text: str) -> VaccineIntent | None:
    """Phân tách ý định tiêm chủng: 'vaccine_status' (lịch/sổ tiêm của bé) vs 'vaccine_info' (kiến thức mũi tiêm)."""
    t = normalize(text)
    if not _VACCINE_CONTEXT.search(t):
        return None
    if _VACCINE_INFO_CUES.search(t):
        return "vaccine_info"
    if _VACCINE_STATUS_CUES.search(t):
        return "vaccine_status"
    if _VACCINE_INFO_CUES_WEAK.search(t) or _SPECIFIC_VACCINE.search(t):
        return "vaccine_info"
    return None


def is_disease_vaccine_lookup(text: str) -> bool:
    """True khi câu hỏi dạng "bệnh X thì tiêm vắc xin nào?" (có ngữ cảnh vắc xin + cue tra cứu theo bệnh)."""
    t = normalize(text)
    return bool(_VACCINE_CONTEXT.search(t) and DISEASE_LOOKUP_CUE.search(t))


def is_vaccine_info_intent(text: str) -> bool:
    """True khi phụ huynh hỏi kiến thức về mũi tiêm / tác dụng phụ / sàng lọc / chăm sóc sau tiêm."""
    return vaccine_intent(text) == "vaccine_info"


def stats_intents(text: str) -> set[str]:
    """Tập {'growth','height','vaccine'}: phụ huynh hỏi số liệu của chính bé (cân nặng, lịch tiêm...) có ổn không."""
    t = normalize(text)
    found: set[str] = set()
    if _GROWTH_WORDS.search(t) and _GROWTH_EVAL.search(t):
        found.add("growth")
    if _HEIGHT_WORDS.search(t) and _GROWTH_EVAL.search(t):
        found.add("height")
    if vaccine_intent(text) == "vaccine_status":
        found.add("vaccine")
    if _EVERYTHING.search(t) and _EVERYTHING_EVAL.search(t):
        found |= {"growth", "height_if_any", "vaccine"}  # "mọi thứ ổn không": chỉ thêm mục chiều cao khi bé có số đo
    return found
