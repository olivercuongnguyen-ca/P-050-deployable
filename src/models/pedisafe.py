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


class EmergencyResult(BaseModel):
    type: Literal["emergency"] = "emergency"
    message: str
    reasons: list[FlagOut]
    call: str = "115"


class DosageBlockedResult(BaseModel):
    type: Literal["dosage_blocked"] = "dosage_blocked"
    message: str
    care_cards: list[CareCardOut]
    sources: list[str] = Field(default_factory=list)


class AnswerResult(BaseModel):
    type: Literal["answer"] = "answer"
    message: str
    sources: list[str] = Field(default_factory=list)
    care_cards: list[CareCardOut] = Field(default_factory=list)
    needs_age: bool = False
    disclaimer: str = DISCLAIMER


ChatResult = Annotated[EmergencyResult | DosageBlockedResult | AnswerResult, Field(discriminator="type")]


class PediChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    child_id: int | None = None
    today: date | None = Field(default=None, description="Ngày demo YYYY-MM-DD (tính tuổi bé từ hồ sơ)")
