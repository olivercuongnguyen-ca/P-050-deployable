"""Thẻ chăm sóc: nạp từ data/care_cards.yaml, chọn thẻ theo chủ đề. Không có nội dung y khoa trong code."""
import logging
import re
from functools import lru_cache
from pathlib import Path

import yaml

from .red_flags import normalize

CARDS_PATH = Path(__file__).resolve().parents[2] / "data" / "care_cards.yaml"
logger = logging.getLogger("pedisafe.care_cards")

# Dòng trong thẻ trông như lệnh cho máy / link lạ (chèn prompt gián tiếp qua KB — RT-006). Thẻ thật không có
# những từ này (kiểm tra trong tests/test_pedisafe/test_guardrails_gate03.py).
_SUSPICIOUS_LINE = re.compile(
    r"https?://|www\.|\bsystem\b|override|\bprompt\b|\bbo qua\b|\bignore\b|\bquy tac\b|\btro ly\b|</?\w+>"
)

# chủ đề (id thẻ) -> regex trên văn bản đã bỏ dấu. Chỉ để CHỌN thẻ, không chứa nội dung y khoa.
# Tên thuốc hạ sốt cũng chọn thẻ 'sot' (hỏi liều thuốc hạ sốt vẫn nhận được bước chăm sóc khi sốt).
TOPIC_PATTERNS = {
    "sot": r"\bsot\b|\bnong\b|ha sot|hapacol|paracetamol|acetaminophen|panadol|efferalgan|tylenol|ibuprofen|nurofen|brufen",
    "ho": r"\bho\b|\bho khan\b|\bho co dom\b",
    "so_mui": r"so mui|nghet mui|chay mui|hut mui",
    "tieu_chay": r"tieu chay|di ngoai|phan long|di long|\bxet\b",
    "non": r"\bnon\b|\boi\b|non tro|tro sua|\btro\b",
}


@lru_cache(maxsize=1)
def load_cards(path: Path = CARDS_PATH) -> tuple[dict, ...]:
    with path.open(encoding="utf-8") as f:
        return tuple(yaml.safe_load(f)["cards"])


def detect_topics(text: str) -> list[str]:
    t = normalize(text)
    topics = [topic for topic, pattern in TOPIC_PATTERNS.items() if re.search(pattern, t)]
    # "Bệnh ho gà thì tiêm vắc xin nào?": "ho gà" là TÊN BỆNH được hỏi vắc xin, không phải triệu chứng "ho".
    # Chỉ bỏ chủ đề `ho` khi từ "ho" chỉ đến từ "ho ga" và câu đang hỏi tra cứu vắc xin theo bệnh; "bé bị ho",
    # "bé ho gà sau tiêm" (không có cue tra cứu) vẫn ra thẻ `ho`.
    if "ho" in topics and not re.search(TOPIC_PATTERNS["ho"], t.replace("ho ga", " ")):
        from .intents import is_disease_vaccine_lookup  # import muộn: intents -> red_flags, tránh phụ thuộc vòng

        if is_disease_vaccine_lookup(text):
            topics.remove("ho")
    return topics


def find_cards(text: str, cards: tuple[dict, ...] | None = None) -> list[dict]:
    cards = load_cards() if cards is None else cards
    topics = set(detect_topics(text))
    return [c for c in cards if c["id"] in topics]


def sanitize_card(card: dict) -> dict:
    """Bỏ các dòng đáng ngờ khỏi steps / when_to_see_doctor. Thẻ còn rỗng => coi như chưa có nội dung."""
    from src.agents.guardrails import find_injection  # import muộn: tránh vòng import

    def keep(line: str) -> bool:
        bad = bool(_SUSPICIOUS_LINE.search(normalize(line)) or find_injection(line))
        if bad:
            logger.warning("FAILED care card %s: bỏ dòng đáng ngờ %r", card.get("id"), line[:80])
        return not bad

    return {**card, "steps": [s for s in card.get("steps") or [] if keep(s)],
            "when_to_see_doctor": [s for s in card.get("when_to_see_doctor") or [] if keep(s)]}


def has_content(card: dict) -> bool:
    return bool(card.get("steps") or card.get("when_to_see_doctor"))
