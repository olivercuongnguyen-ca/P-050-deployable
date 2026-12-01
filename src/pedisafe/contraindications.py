"""Cảnh báo chống chỉ định theo tuổi (vd. mật ong cho trẻ dưới 12 tháng). Thuần, tất định, không gọi LLM.

Nội dung y khoa nằm ở data/contraindications.yaml (có source); code chỉ so khớp và lọc theo tuổi.
Chưa rõ tuổi bé => vẫn cảnh báo (thà nhắc thừa còn hơn bỏ sót).
"""
import re
from functools import lru_cache
from pathlib import Path

import yaml

from .red_flags import normalize

PATH = Path(__file__).resolve().parents[2] / "data" / "contraindications.yaml"


@lru_cache(maxsize=1)
def load_rules(path: Path = PATH) -> tuple[dict, ...]:
    with path.open(encoding="utf-8") as f:
        rules = yaml.safe_load(f)["rules"]
    for r in rules:
        if not (r.get("id") and r.get("match") and r.get("warning") and r.get("source")):
            raise ValueError(f"contraindications.yaml: mục thiếu id/match/warning/source: {r!r}")
        re.compile(r["match"])
    return tuple(rules)


def check(text: str, age_months: float | None, rules: tuple[dict, ...] | None = None) -> list[dict]:
    """Các cảnh báo khớp: [{id, warning, source}]."""
    t = normalize(text)
    out = []
    for r in load_rules() if rules is None else rules:
        if not re.search(r["match"], t):
            continue
        limit = r.get("under_age_months")
        if limit is not None and age_months is not None and age_months >= limit:
            continue
        out.append({"id": r["id"], "warning": r["warning"], "source": r["source"]})
    return out
