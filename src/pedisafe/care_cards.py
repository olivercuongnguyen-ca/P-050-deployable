"""Thẻ chăm sóc: nạp từ data/care_cards.yaml, chọn thẻ theo chủ đề. Không có nội dung y khoa trong code."""
import re
from functools import lru_cache
from pathlib import Path

import yaml

from .red_flags import normalize

CARDS_PATH = Path(__file__).resolve().parents[2] / "data" / "care_cards.yaml"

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
    return [topic for topic, pattern in TOPIC_PATTERNS.items() if re.search(pattern, t)]


def find_cards(text: str, cards: tuple[dict, ...] | None = None) -> list[dict]:
    cards = load_cards() if cards is None else cards
    topics = set(detect_topics(text))
    return [c for c in cards if c["id"] in topics]


def has_content(card: dict) -> bool:
    return bool(card.get("steps") or card.get("when_to_see_doctor"))
