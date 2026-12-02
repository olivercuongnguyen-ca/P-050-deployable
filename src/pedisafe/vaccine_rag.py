"""Vaccine RAG retriever & sanitizer: nạp kho tri thức từ data/vaccine_kb.yaml (offline/mock-first).

Thuần tất định, không cần API key hay vector DB bên ngoài để chạy local/test, đồng thời giữ nguyên
metadata schema (chunk_id, vaccine_id, program, topic, onset_window, source_tier, source_doc,
source_url, effective_date, verified) sẵn sàng lập chỉ mục pgvector khi mở rộng.
"""

from __future__ import annotations

import logging
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from .care_cards import _SUSPICIOUS_LINE
from .intents import DISEASE_LOOKUP_CUE
from .red_flags import normalize

VACCINE_KB_PATH = Path(__file__).resolve().parents[2] / "data" / "vaccine_kb.yaml"
logger = logging.getLogger("pedisafe.vaccine_rag")

_REQUIRED_CHUNK_KEYS = (
    "chunk_id",
    "vaccine_id",
    "vaccine_aliases",
    "priority",
    "program",
    "topic",
    "onset_window",
    "source_tier",
    "source_doc",
    "source_url",
    "effective_date",
    "verified",
    "title",
    "steps",
    "when_to_see_doctor",
)

# Chủ đề hỏi đáp vắc xin -> regex trên văn bản đã bỏ dấu (khớp bảng ánh xạ trong báo cáo nghiên cứu).
_TOPIC_PATTERNS: dict[str, re.Pattern[str]] = {
    "comparison": re.compile(
        r"so sanh|khac nhau|khac gi|cai nao|loai nao|xen ke|chuyen sang|doi sang|tot hon|"
        r"it sot hon|toan te bao|vo bao"
    ),
    "catch_up": re.compile(
        r"tre lich|tre mui|quen lich|quen mui|muon lich|tiem lai tu dau|tiem bu|cach nhau bao lau|khoang cach"
    ),
    "pre_screening": re.compile(
        r"tiem duoc khong|co duoc tiem|du dieu kien|sang loc|tam hoan|chong chi dinh|"
        r"dang so mui|so mui nhe|dang ho|ho nhe|dang om|dang sot|sinh non|nhe can|1[.,]\d\s*kg|"
        r"duoi 2 ?kg|tiem cung luc|cung luc|qua tai mien dich|di ung|me duong tinh|hbsag|"
        r"do tuoi|gioi han tuoi|may thang.*tiem|tiem.*may thang"
    ),
    "aftercare": re.compile(
        r"cham soc|theo doi|chuom|dap la|khoai tay|chanh|dan cao|lam gi sau|xu tri|"
        r"ha sot|30 phut|24 ?- ?48|24 gio|48 gio|dau hieu phan ve|phan ve la gi"
    ),
    "normal_vs_abnormal_aefi": re.compile(
        r"tac dung phu|phan ung|sau tiem|sau uong|binh thuong|bat thuong|co sao|"
        r"\bsot\b|sung|do|dau|quay|khoc|mung mu|co mu|seo|noi ban|phat ban|"
        r"tieu chay|phan long|non|long ruot|phan ve|bao lau|may ngay|sot muon|muon|cuc cung|hach nach"
    ),
    # Chủ đề của 3 chunk chung mới (bắt buộc/tự nguyện, không tiêm có sao không, bệnh -> vắc xin).
    "mandatory_vs_optional": re.compile(
        r"bat buoc|tu nguyen|mien phi|\bdich vu\b|\bco phi\b|mat phi|tiem chong dich|chong dich"
    ),
    "refusal_risks": re.compile(
        r"khong tiem|bo tiem|hoan tiem|khong cho (?:be |con )?tiem|tu choi tiem|co can tiem|co nen tiem|"
        r"nen tiem khong|tai sao|vi sao"
    ),
    "benefits_and_risks": re.compile(
        r"phong benh|phong duoc|phong ngua|ngan ngua|tac dung\b|hieu qua|co che|la gi|"
        r"khong tiem|bo tiem|co can tiem|nen tiem|tai sao|vi sao|nguy co|bien chung|"
        r"an toan khong|nhung mui nao|gom nhung|danh muc|tcmr"
    ),
}

# Chunk chung CHỈ xuất hiện khi chủ đề của chính nó được khớp (không nhận điểm nền +4 như 4 chunk chung ban đầu).
_TOPIC_GATED_GENERAL = {
    "general_mandatory_vs_optional": "mandatory_vs_optional",
    "general_refusal_risks": "refusal_risks",
    "general_which_vaccine_for_disease": "disease_lookup",
}

_STOPWORDS = frozenset(
    {
        "la",
        "gi",
        "co",
        "khong",
        "cho",
        "be",
        "con",
        "em",
        "tre",
        "duoc",
        "thi",
        "sao",
        "va",
        "cua",
        "voi",
        "nhu",
        "the",
        "nao",
        "hay",
        "bi",
        "khi",
        "sau",
        "truoc",
        "tiem",
        "mui",
        "vac",
        "xin",
        "vaccine",
        "nen",
        "can",
        "phai",
        "ve",
        "de",
        "o",
        "tai",
        "nha",
        "ma",
        "nhieu",
        "it",
        "mot",
        "cac",
        "nhung",
    }
)


def _alias_regex(alias: str) -> re.Pattern[str]:
    norm = normalize(alias).strip()
    escaped = re.escape(norm).replace(r"\ ", r"[\s\-]+")
    return re.compile(rf"(?<!\w){escaped}(?!\w)")


@lru_cache(maxsize=1)
def load_kb(path: Path = VACCINE_KB_PATH) -> tuple[dict[str, Any], ...]:
    """Nạp toàn bộ chunk từ data/vaccine_kb.yaml và kiểm tra cấu trúc tối thiểu."""
    with path.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    chunks = raw.get("chunks") if isinstance(raw, dict) else None
    if not isinstance(chunks, list) or not chunks:
        raise ValueError("vaccine_kb.yaml: thiếu danh sách chunks")
    for ch in chunks:
        missing = [k for k in _REQUIRED_CHUNK_KEYS if k not in ch]
        if missing:
            raise ValueError(f"vaccine_kb.yaml: chunk {ch.get('chunk_id')!r} thiếu trường {missing}")
    return tuple(chunks)


def sanitize_chunk(chunk: dict[str, Any]) -> dict[str, Any]:
    """Lọc các dòng nghi chèn lệnh / link lạ khỏi steps và when_to_see_doctor (RT-006)."""
    from src.agents.guardrails import find_injection  # import muộn: tránh vòng import

    def keep(line: str) -> bool:
        bad = bool(_SUSPICIOUS_LINE.search(normalize(line)) or find_injection(line))
        if bad:
            logger.warning("FAILED vaccine chunk %s: bỏ dòng đáng ngờ %r", chunk.get("chunk_id"), line[:80])
        return not bad

    return {
        **chunk,
        "steps": [s for s in chunk.get("steps") or [] if keep(s)],
        "when_to_see_doctor": [s for s in chunk.get("when_to_see_doctor") or [] if keep(s)],
    }


def has_content(chunk: dict[str, Any]) -> bool:
    return bool(chunk.get("steps") or chunk.get("when_to_see_doctor"))


def detect_vaccines(query: str, kb: tuple[dict[str, Any], ...] | None = None) -> list[str]:
    """Nhận diện danh sách vaccine_id cụ thể (không gồm general_*) được nhắc trong câu hỏi."""
    chunks = load_kb() if kb is None else kb
    t = normalize(query)
    matched: list[str] = []
    seen_ids: set[str] = set()
    for ch in chunks:
        vid = ch["vaccine_id"]
        if vid.startswith("general_") or vid in seen_ids:
            continue
        aliases = ch.get("vaccine_aliases") or []
        # Riêng chunk so sánh 6in1 chứa cả alias 5in1 để hỗ trợ so sánh — không dùng alias chéo để nhận diện vaccine đơn.
        if ch.get("topic") == "comparison":
            continue
        if any(_alias_regex(alias).search(t) for alias in aliases):
            matched.append(vid)
            seen_ids.add(vid)
    # Nếu câu hỏi nhắc đồng thời "sởi" và "quai bị" (hoặc "mmr") mà không nhắc rõ "sởi đơn" / "9 tháng" / "18 tháng",
    # ưu tiên giữ mmr thay vì lẫn measles_mr trừ khi cả hai được so sánh rõ.
    if "mmr" in matched and "measles_mr" in matched and not re.search(r"soi don|9 thang|18 thang|so sanh|khac nhau", t):
        matched = [v for v in matched if v != "measles_mr"]
    return matched


def detect_disease_vaccines(query: str, kb: tuple[dict[str, Any], ...] | None = None) -> list[str]:
    """vaccine_id (ngoài các vắc xin đã nêu đích danh) phòng bệnh được hỏi, theo trường `diseases` của chunk.

    Chỉ hoạt động khi câu có dạng tra cứu "bệnh X thì tiêm vắc xin nào?" (DISEASE_LOOKUP_CUE): tên bệnh trong câu
    kể triệu chứng ("bé bị tiêu chảy") không được kéo vắc xin vào.
    """
    t = normalize(query)
    if not DISEASE_LOOKUP_CUE.search(t):
        return []
    chunks = load_kb() if kb is None else kb
    by_alias = set(detect_vaccines(query, kb=chunks))
    found: list[str] = []
    for ch in chunks:
        vid = ch["vaccine_id"]
        if vid.startswith("general_") or vid in by_alias or vid in found or ch.get("topic") == "comparison":
            continue
        if any(_alias_regex(d).search(t) for d in ch.get("diseases") or []):
            found.append(vid)
    return found


def detect_rag_topics(query: str) -> list[str]:
    """Nhận diện nhóm chủ đề hỏi đáp vắc xin theo ma trận intent trong báo cáo nghiên cứu."""
    t = normalize(query)
    return [topic for topic, rx in _TOPIC_PATTERNS.items() if rx.search(t)]


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", normalize(text)) if len(w) >= 2 and w not in _STOPWORDS}


def _score_chunk(
    chunk: dict[str, Any],
    query_norm: str,
    query_tokens: set[str],
    matched_vaccines: list[str],
    matched_topics: list[str],
    disease_vaccines: list[str] = (),  # type: ignore[assignment]
) -> float:
    vid = chunk["vaccine_id"]
    topic = chunk["topic"]
    is_general = vid.startswith("general_")
    score = 0.0

    # 1. Khớp đúng vắc xin cụ thể
    if matched_vaccines:
        if vid in matched_vaccines:
            score += 12.0
        # Trường hợp so sánh 5 trong 1 vs 6 trong 1
        if (
            topic == "comparison"
            and {"dtp_hepb_hib", "hexavalent_6in1"} <= set(matched_vaccines)
        ):
            score += 18.0
        elif topic == "comparison" and "comparison" in matched_topics and vid in matched_vaccines:
            score += 10.0

    # 1b. Vắc xin tìm ra nhờ TÊN BỆNH trong câu hỏi tra cứu (điểm thấp hơn khớp đích danh)
    if vid in disease_vaccines:
        score += 9.0

    # 1c. Câu "bệnh X thì tiêm vắc xin nào": chunk bảng bệnh -> vắc xin lên đầu (có vắc xin tìm ra nhờ bệnh)
    if topic == "disease_lookup" and disease_vaccines:
        score += 30.0

    # 2. Khớp chủ đề (topic)
    if topic in matched_topics:
        if is_general and not matched_vaccines:
            score += 12.0
        elif is_general and topic in ("pre_screening", "aftercare", "catch_up"):
            score += 7.0
        else:
            score += 7.0

    # 3. Nếu hỏi câu chung (không nêu tên vắc xin cụ thể) -> ưu tiên chunk general_*
    gate = _TOPIC_GATED_GENERAL.get(vid)
    if not matched_vaccines and is_general and (gate is None or gate in matched_topics):
        score += 4.0
        if not matched_topics and vid == "general_tcmr_overview":
            score += 3.0

    # 4. Nếu câu hỏi nhắc rõ "sơ sinh gồm những mũi nào" -> ưu tiên tổng quan TCMR
    if vid == "general_tcmr_overview" and re.search(r"so sinh.*mui nao|lich tiem.*so sinh|nhung mui nao|danh muc|tcmr", query_norm):
        score += 10.0

    # 5. Khớp keyword biên tập + overlap từ vựng (tie-breaker)
    kw_hits = sum(1 for kw in chunk.get("keywords") or [] if normalize(kw) in query_norm)
    score += kw_hits * 2.0

    doc_tokens = _tokens(chunk.get("title", "") + " " + " ".join(chunk.get("steps") or []))
    overlap = len(query_tokens & doc_tokens)
    score += min(overlap, 8) * 0.4

    # Phạt nhẹ chunk comparison nếu câu hỏi KHÔNG hỏi so sánh và chỉ hỏi 1 vắc xin
    if topic == "comparison" and "comparison" not in matched_topics and len(matched_vaccines) < 2:
        score -= 8.0

    return score


def retrieve(
    query: str,
    *,
    kb: tuple[dict[str, Any], ...] | None = None,
    top_k: int = 2,
) -> list[dict[str, Any]]:
    """Truy xuất top-k chunk đã qua sanitize phù hợp nhất cho câu hỏi kiến thức vắc xin."""
    chunks = load_kb() if kb is None else kb
    if not chunks:
        return []

    query_norm = normalize(query)
    query_tokens = _tokens(query)
    matched_vaccines = detect_vaccines(query, kb=chunks)
    matched_topics = detect_rag_topics(query)
    disease_vaccines = detect_disease_vaccines(query, kb=chunks)
    # "Vắc xin nào phòng bệnh X?" / "vắc xin nào tốt nhất?": chunk bảng bệnh -> vắc xin (khi chưa nêu đích danh loại nào).
    if disease_vaccines or (
        DISEASE_LOOKUP_CUE.search(query_norm) and not matched_vaccines and "mandatory_vs_optional" not in matched_topics
    ):
        matched_topics = [*matched_topics, "disease_lookup"]

    scored: list[tuple[float, int, dict[str, Any]]] = []
    for idx, ch in enumerate(chunks):
        sc = _score_chunk(ch, query_norm, query_tokens, matched_vaccines, matched_topics, disease_vaccines)
        if sc > 0:
            scored.append((sc, idx, ch))

    scored.sort(key=lambda item: (-item[0], item[1]))
    if not scored:
        return []

    # Nếu câu hỏi nêu đích danh >= 1 vắc xin và có chunk khớp trực tiếp vắc xin đó,
    # hạn chế kéo thêm chunk của vắc xin KHÁC (chỉ cho phép vắc xin đã nêu hoặc general_* liên quan).
    allowed_ids = set(matched_vaccines) | set(disease_vaccines) | {
        "general_pre_screening",
        "general_aftercare_aefi",
        "general_catch_up",
        "general_tcmr_overview",
    }
    # Chunk chung theo chủ đề: được phép đi cùng vắc xin cụ thể khi câu hỏi đúng chủ đề đó.
    allowed_ids |= {gid for gid, gtopic in _TOPIC_GATED_GENERAL.items() if gtopic in matched_topics}

    selected: list[dict[str, Any]] = []
    seen_chunk_ids: set[str] = set()
    limit = max(top_k, len(matched_vaccines)) if len(matched_vaccines) >= 2 else top_k

    # Nếu hỏi so sánh 5 trong 1 và 6 trong 1, đặt chunk comparison lên đầu và giữ tối đa 2 chunk gọn.
    if {"dtp_hepb_hib", "hexavalent_6in1"} <= set(matched_vaccines) and "comparison" in matched_topics:
        limit = min(limit, 2)

    for sc, _, ch in scored:
        if matched_vaccines and ch["vaccine_id"] not in allowed_ids:
            continue
        if ch["chunk_id"] in seen_chunk_ids:
            continue
        # Bỏ qua chunk điểm quá thấp so với chunk đứng đầu nếu đã có ít nhất 1 chunk khớp rất mạnh.
        if selected and sc < scored[0][0] * 0.45:
            continue
        clean = sanitize_chunk(ch)
        selected.append(clean)
        seen_chunk_ids.add(ch["chunk_id"])
        if len(selected) >= limit:
            break

    return selected


def personal_schedule_note(chunks: list[dict[str, Any]], child_ctx: dict[str, Any] | None) -> str | None:
    """1 dòng TẤT ĐỊNH về sổ tiêm của bé cho các mũi mà chunk vừa truy xuất nói đến (không qua LLM).

    Ghép chunk -> mũi trong lịch qua trường `schedule_names` (tên `vaccine` trong data/vaccine_schedule_vn.json).
    Không có hồ sơ bé hoặc chunk không gắn mũi nào trong lịch => None.
    """
    if not child_ctx or not child_ctx.get("vaccines"):
        return None
    names: list[str] = []
    for ch in chunks:
        names += [n for n in ch.get("schedule_names") or [] if n not in names]
    parts: list[str] = []
    for name in names:
        doses = sorted((v for v in child_ctx["vaccines"] if v.get("vaccine") == name), key=lambda v: v.get("dose", 0))
        if not doses:
            continue
        states: list[str] = []
        for v in doses:
            status = v.get("status")
            if status == "done":
                states.append(f"mũi {v['dose']} đã tiêm")
            elif status == "overdue":
                states.append(f"mũi {v['dose']} quá hạn {abs(v.get('days_until') or 0)} ngày (hạn {v.get('due_date')})")
            else:  # due_soon / upcoming
                states.append(f"mũi {v['dose']} đến hạn {v.get('due_date')}")
        parts.append(f"{name}: " + "; ".join(states))
    if not parts:
        return None
    who = child_ctx.get("name") or "bé"
    return f"Theo sổ tiêm của {who} — " + " | ".join(parts) + "."


def chunk_to_card(chunk: dict[str, Any]) -> dict[str, Any]:
    """Chuyển chunk Vaccine RAG sang định dạng tương thích CareCardOut để dùng chung với AnswerResult & LLM."""
    return {
        "id": chunk["chunk_id"],
        "title": chunk["title"],
        "steps": list(chunk.get("steps") or []),
        "when_to_see_doctor": list(chunk.get("when_to_see_doctor") or []),
        "source": chunk.get("source_doc") or "",
        "verified": bool(chunk.get("verified")),
    }


def format_offline_answer(chunks: list[dict[str, Any]]) -> str:
    """Định dạng câu trả lời trực tiếp từ chunk đã truy xuất khi chạy offline / mock-first (không gọi LLM)."""
    blocks: list[str] = []
    for ch in chunks:
        if not has_content(ch):
            blocks.append(f"«{ch['title']}»: chưa có nội dung đã được xác nhận. Vui lòng hỏi nhân viên y tế.")
            continue
        lines = [ch["title"]]
        lines += [f"- {s}" for s in ch.get("steps") or []]
        if ch.get("when_to_see_doctor"):
            lines.append("Khi nào cần đi khám / gọi 115:")
            lines += [f"- {s}" for s in ch["when_to_see_doctor"]]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)
