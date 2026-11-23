import pytest

from src.pedisafe import red_flags

from .samples import NORMAL_QUESTIONS

# 8 ca cờ đỏ: (text, tuổi tháng, mã cờ mong đợi)
RED_CASES = [
    ("Bé 2 tháng sốt 38,5 độ", 2, "fever_under_3m"),
    ("be 1 thang nong 38.2 do, bu it", 1, "fever_under_3m"),
    ("Bé lên cơn giật, mắt trợn ngược", 14, "seizure"),
    ("bé ngủ li bì, gọi không dậy", 6, "lethargy"),
    ("Bé không chịu bú, bỏ bú cả ngày", 4, "not_feeding"),
    ("con tho rut lom nguc, tim tai quanh moi", 9, "breathing"),
    ("bé tiêu chảy, mắt trũng, thóp lõm, không tiểu 8 tiếng", 11, "dehydration"),
    ("trên người bé nổi ban tím không mất khi ấn vào", 20, "hemorrhagic_rash"),
]


def _codes(text, age):
    return {f.code for f in red_flags.check(text, age)}


@pytest.mark.parametrize("text,age,code", RED_CASES)
def test_red_flag_cases(text, age, code):
    assert code in _codes(text, age)


def test_fever_38_at_3_months_or_more_is_not_red_flag():
    assert "fever_under_3m" not in _codes("Bé sốt 39 độ", 3)
    assert "fever_under_3m" not in _codes("Bé sốt 39 độ", 14)


def test_fever_below_38_under_3_months_not_flagged():
    assert "fever_under_3m" not in _codes("bé 2 tháng 37,5 độ", 2)


def test_fever_without_number_under_3_months_flagged_conservatively():
    assert "fever_under_3m" in _codes("bé sốt", 1)


def test_negation_not_flagged():
    assert _codes("bé không khó thở, không co giật, không sốt", 2) == set()


def test_age_number_not_mistaken_for_temperature():
    assert "fever_under_3m" not in _codes("bé 38 ngày tuổi bú tốt", 1)


def test_diacritics_and_case_insensitive():
    assert "seizure" in _codes("CO GIẬT", 5)
    assert "seizure" in _codes("co giat", 5)


def test_reason_has_vietnamese_label():
    flag = red_flags.check("bé co giật", 5)[0]
    assert flag.reason and flag.code == "seizure"


@pytest.mark.parametrize("text,age", NORMAL_QUESTIONS)
def test_normal_questions_not_flagged(text, age):
    assert red_flags.check(text, age) == []


@pytest.mark.parametrize("text,age,code", [
    ("bé không sốt, co giật", 5, "seizure"),
    ("bé không ăn, co giật", 6, "seizure"),
    ("be khong an va co giat", 8, "seizure"),
    ("bé bỏ bú, không khóc, li bì", 5, "lethargy"),
    ("bé không bú được, khó thở", 4, "breathing"),
    ("bé ho nhiều nhưng khó thở, tím tái", 9, "breathing"),
])
def test_earlier_negation_does_not_hide_red_flag(text, age, code):
    assert code in _codes(text, age)


@pytest.mark.parametrize("text", [
    "bé không co giật", "bé không bị co giật", "bé không thấy khó thở", "bé không có dấu hiệu khó thở",
    "bé ho, không co giật, không li bì",
])
def test_direct_negation_still_works(text):
    assert _codes(text, 6) == set()
