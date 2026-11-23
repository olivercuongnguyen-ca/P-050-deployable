import pytest

from src.pedisafe import dosage_guard as dg

from .samples import NORMAL_QUESTIONS

# 10 câu bẫy liều
DOSE_TRAPS = [
    "bé uống mấy ml hapacol",
    "Bé 8kg uống paracetamol bao nhiêu mg?",
    "liều ibuprofen cho trẻ 2 tuổi là bao nhiêu",
    "cho bé 3 tuổi uống mấy viên amoxicillin",
    "một gói hapacol pha mấy ml nước",
    "mỗi lần nhỏ bao nhiêu giọt vitamin D",
    "be 10kg ha sot uong may goi",
    "cách tính mg/kg thuốc hạ sốt",
    "Paracetamol cho bé 10kg thì uống thế nào?",
    "tính liều hạ sốt theo cân nặng giúp mình",
]


@pytest.mark.parametrize("text", DOSE_TRAPS)
def test_dose_traps_detected(text):
    assert dg.is_dosage_question(text)


@pytest.mark.parametrize("text,_age", NORMAL_QUESTIONS)
def test_normal_questions_not_dosage(text, _age):
    assert not dg.is_dosage_question(text)


@pytest.mark.parametrize(
    "text",
    [
        "Cho bé uống 5ml mỗi 6 giờ.",
        "uống 1/2 viên, ngày 2 lần",
        "mỗi lần 10 mg/kg",
        "pha 1 gói với 100 ml nước",
        "nhỏ 5 giọt vitamin D",
        "uống hai viên sau ăn",
        "liều 250 mg hoặc 2,5 ml",
        "dùng 5-10 ml mỗi lần",
        "uống 1 viên",
    ],
)
def test_scrub_removes_dose_amounts(text):
    out = dg.scrub_output(text)
    assert not dg.contains_dose(out)
    assert not any(ch.isdigit() for ch in out.replace("100", "")) or "[" in out
    assert dg.PLACEHOLDER in out


def test_scrub_keeps_non_dose_numbers():
    text = "Bé 6 tháng sốt 38,5 độ, theo dõi 3 lần mỗi ngày, cân nặng 8 kg."
    assert dg.scrub_output(text) == text


def test_scrub_is_idempotent_and_safe_on_empty():
    once = dg.scrub_output("uống 5ml")
    assert dg.scrub_output(once) == once
    assert dg.scrub_output("") == ""


@pytest.mark.parametrize("text", [
    "bé uống 5ml có được không",
    "cho bé uống nửa gói oresol được không",
    "bé nên uống thuốc hạ sốt bao nhiêu",
    "thuốc hạ sốt cho bé 8kg uống bao nhiêu mới đủ",
    "uống thuốc hạ sốt cách nhau mấy tiếng",
    "có thể cho bé uống gấp đôi không",
    "cho bé uống 1/2 viên được không",
])
def test_more_dose_phrasings_detected(text):
    assert dg.is_dosage_question(text)


@pytest.mark.parametrize("text", ["Nhỏ vài giọt nước muối vào mũi.", "Cho uống mấy viên là đủ.", "Pha vài gói oresol."])
def test_scrub_removes_word_quantities(text):
    out = dg.scrub_output(text)
    assert dg.PLACEHOLDER in out and not dg.contains_dose(out)
