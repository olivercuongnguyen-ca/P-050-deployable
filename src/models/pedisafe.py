"""Schema kết quả chat PediSafe: 3 loại emergency | dosage_blocked | answer."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field

DISCLAIMER = (
    "Thông tin chỉ mang tính tham khảo, không thay thế tư vấn của bác sĩ. "
    "Nếu bé có dấu hiệu nặng hoặc bạn lo lắng, hãy đưa bé đi khám."
)


class CareCardOut(BaseModel):
    id: str
    title: str
    steps: list[str] = Field(default_factory=list)
    when_to_see_doctor: list[str] = Field(default_factory=list)
    source: str = ""
    verified: bool = False


class FlagOut(BaseModel):
    code: str
    reason: str


class WarningFlagOut(BaseModel):
    """Cờ VÀNG (cần chú ý, chưa phải cấp cứu) — data/symptom_flags.yaml."""

    code: str
    reason: str
    advice: str = ""


class EmergencyResult(BaseModel):
    type: Literal["emergency"] = "emergency"
    message: str
    reasons: list[FlagOut]
    call: str = "115"
    case_id: int | None = None  # ca đã báo cho bác sĩ (có khi chat gắn với một bé)
    child_id: int | None = None  # bé của ca — phụ huynh theo dõi ca qua /children/{child_id}/cases/{case_id}
    doctor_name: str | None = None


class DosageBlockedResult(BaseModel):
    type: Literal["dosage_blocked"] = "dosage_blocked"
    message: str
    care_cards: list[CareCardOut]
    sources: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)  # cảnh báo chống chỉ định (data/contraindications.yaml)
    alert_level: Literal["none", "warning"] = "none"
    flags: list[WarningFlagOut] = Field(default_factory=list)


class AnswerResult(BaseModel):
    type: Literal["answer"] = "answer"
    message: str
    sources: list[str] = Field(default_factory=list)
    care_cards: list[CareCardOut] = Field(default_factory=list)
    needs_age: bool = False
    disclaimer: str = DISCLAIMER
    warnings: list[str] = Field(default_factory=list)  # cảnh báo chống chỉ định (data/contraindications.yaml)
    alert_level: Literal["none", "warning"] = "none"
    flags: list[WarningFlagOut] = Field(default_factory=list)


class ClarifyOption(BaseModel):
    label: str
    text: str


class ClarifyResult(BaseModel):
    """Chưa đủ thông tin (hoặc chỉ là lời chào): hỏi lại, có thể kèm lựa chọn nhanh."""

    type: Literal["clarify"] = "clarify"
    message: str
    reason: Literal["greeting", "thanks", "no_topic", "fever_details", "need_child", "injection"]
    options: list[ClarifyOption] = Field(default_factory=list)


class StatusLink(BaseModel):
    label: str
    href: str


class StatusSection(BaseModel):
    heading: str
    headline: str | None = None
    tone: Literal["ok", "info", "watch", "alert"]
    lines: list[str]
    link: StatusLink | None = None


class ChildStatusResult(BaseModel):
    """Trả lời 'số liệu của bé có bình thường không' từ chính dữ liệu trong hồ sơ (tất định, không LLM)."""

    type: Literal["child_status"] = "child_status"
    title: str
    tone: Literal["ok", "watch", "alert"]
    sections: list[StatusSection]
    disclaimer: str = DISCLAIMER


ChatResult = Annotated[
    EmergencyResult | DosageBlockedResult | AnswerResult | ClarifyResult | ChildStatusResult,
    Field(discriminator="type"),
]


class PediChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    child_id: int | None = None
    today: date | None = Field(default=None, description="Ngày demo YYYY-MM-DD (tính tuổi bé từ hồ sơ)")
    context: list[Annotated[str, Field(max_length=2000)]] = Field(
        default_factory=list, max_length=3,
        description="Các tin nhắn trước của phụ huynh trong cùng lượt hỏi, chỉ gửi khi trả lời một câu hỏi làm rõ",
    )
