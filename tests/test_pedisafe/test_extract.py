import pytest

from src.pedisafe import extract as ex
from src.pedisafe.red_flags import extract_temperature_c


@pytest.mark.parametrize("text,months", [
    ("bé 2 tháng sốt 38,5 độ", 2),
    ("Bé 14 tháng ho về đêm", 14),
    ("con 3 tuổi bị tiêu chảy", 36),
    ("be 10 ngay tuoi bu it", 0.33),
    ("em bé 2 tuần tuổi", 0.46),
])
def test_age_extraction(text, months):
    assert ex.extract_age_months(text) == pytest.approx(months, abs=0.01)


def test_days_of_illness_not_mistaken_for_age():
    assert ex.extract_age_months("sốt 2 ngày rồi, ho nhiều") is None
    assert ex.extract_age_months("bé sốt 3 ngày") is None


def test_no_age():
    assert ex.extract_age_months("bé sổ mũi nên làm gì?") is None


def test_temperature():
    assert extract_temperature_c("bé sốt 38,5 độ") == 38.5
    assert extract_temperature_c("sốt 39") == 39.0
    assert extract_temperature_c("bé 38 ngày tuổi") is None


def test_topics_and_vaccine_shot_is_not_runny_nose():
    assert ex.extract("bé sổ mũi và ho")["topics"] == ["ho", "so_mui"]
    assert ex.extract("mũi tiêm tiếp theo là khi nào")["topics"] == []


@pytest.mark.parametrize("text", ["bé uống mấy ml hapacol", "paracetamol cho bé 10kg", "liều ibuprofen cho trẻ 2 tuổi"])
def test_antipyretic_drug_name_selects_fever_card(text):
    assert "sot" in ex.extract(text)["topics"]


def test_min_age_when_several_ages_mentioned():
    assert ex.extract_age_months("Mẹ 30 tuổi, bé 2 tháng sốt") == 2
    assert ex.extract_age_months("bé 8 tháng, anh 3 tuổi") == 8


def test_days_of_illness_with_be_prefix_not_age():
    assert ex.extract_age_months("bé 3 ngày nay sốt cao") is None
    assert ex.extract_age_months("con 2 ngày rồi chưa hết sốt") is None
