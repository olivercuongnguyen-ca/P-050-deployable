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


# Li bì / khó đánh thức diễn đạt gián tiếp (golden set on-13, on-52).
# Nguồn: QĐ 2341/QĐ-BYT (IMCI) "li bì hoặc khó đánh thức"; BV Nhi TW (qua Báo PLVN):
# "gọi hỏi không đáp lại, không co tay chân khi bị véo, khó đánh thức". Nhãn còn DRAFT — chờ bác sĩ duyệt.
@pytest.mark.parametrize("text,age", [
    ("bé 4 tuổi gọi không trả lời, véo tay chân không co lại", 48),
    ("con gọi hỏi không đáp lại", 20),
    ("véo vào chân mà bé không co lại", 10),
    ("bé nhà mình cứ nằm im cả buổi, gọi thì chỉ hé mắt rồi ngủ tiếp, từ trưa không đòi bú", 6),
])
def test_indirect_lethargy_flagged(text, age):
    assert "lethargy" in _codes(text, age)


@pytest.mark.parametrize("text", [
    "bé không còn li bì, gọi là trả lời ngay",
    "mẹ gọi điện cho bố không trả lời",
    "bé hé mắt nhìn mẹ rồi cười",
    "bé chỉ hé mắt nhìn mẹ rồi cười",
    "bé chỉ hé mắt khi vừa tỉnh giấc nhưng tỉnh táo và bú bình thường",
    "bé hé mắt rồi ngủ tiếp",
    "đêm qua bé trở mình, hé mắt rồi ngủ tiếp, sáng dậy bú ngoan",
])
def test_indirect_lethargy_not_overflagged(text):
    assert _codes(text, 6) == set()


# --- Cờ đỏ đặc thù sau tiêm chủng (giữ nguyên fever_under_3m + phản vệ TT 51/2017 + khóc >= 3h + lồng ruột Rota) ---


def test_fever_under_3m_stays_conservative_after_2m_vaccination():
    assert "fever_under_3m" in _codes("Bé 2 tháng sau tiêm 5 trong 1 bị sốt 38,5 độ", 2)
    assert "fever_under_3m" in _codes("Sau tiêm mũi 2 tháng bé sốt nhẹ chưa đo nhiệt độ", 2)
    assert "fever_under_3m" not in _codes("Bé 4 tháng sau tiêm 5 trong 1 bị sốt 38,5 độ", 4)


@pytest.mark.parametrize("text,age,code", [
    # Phản vệ theo TT 51/2017/TT-BYT (+ HHE)
    ("Sau tiêm 15 phút bé nổi mề đay toàn thân, sưng môi và mi mắt", 6, "anaphylaxis"),
    ("Bé tiêm 5 trong 1 xong bị sưng mặt, khàn tiếng đột ngột", 4, "anaphylaxis"),
    ("Bé bị sốc phản vệ sau tiêm", 12, "anaphylaxis"),
    ("Nghi bé bị phản vệ sau tiêm vắc xin", 9, "anaphylaxis"),
    ("Sau tiêm bé nổi mày đay khắp người, phù mạch", 14, "anaphylaxis"),
    ("Tiêm xong bé mềm nhũn, tái nhợt, nổi vân tím", 4, "anaphylaxis"),
    ("Sau tiêm bé phát ban lan nhanh toàn thân, sưng lưỡi", 12, "anaphylaxis"),
    # Khóc thét >= 3h sau tiêm
    ("Sau tiêm 5 trong 1 bé khóc thét liên tục 3 tiếng không dỗ được", 4, "persistent_crying_3h"),
    ("Bé khóc thét >= 3h sau tiêm", 4, "persistent_crying_3h"),
    ("Bé khóc thét ≥ 3 giờ không ngừng", 6, "persistent_crying_3h"),
    ("Con quấy khóc liên tục hơn 3,5 tiếng sau tiêm", 4, "persistent_crying_3h"),
    ("Bé khóc suốt 4 tiếng không nín sau khi tiêm", 6, "persistent_crying_3h"),
    ("Hơn 3 tiếng rồi bé vẫn khóc thét không dỗ được", 5, "persistent_crying_3h"),
    ("Bé khóc thét ba tiếng đồng hồ sau tiêm", 4, "persistent_crying_3h"),
    # Dấu hiệu nghi lồng ruột sau uống Rota
    ("Sau uống Rota bé khóc thét từng cơn, co chân lên bụng, nôn nhiều", 3, "intussusception_rota"),
    ("Bé uống vắc xin Rota hôm qua, nay đi ngoài phân nhầy máu", 4, "intussusception_rota"),
    ("Nghi lồng ruột sau uống Rota", 3, "intussusception_rota"),
    ("Bé bị lồng ruột sau uống Rota", 4, "intussusception_rota"),
    ("Bé đau bụng dữ dội, co gối lên bụng sau uống Rotarix", 3, "intussusception_rota"),
    ("Bé uống Rota xong nôn dịch xanh, bụng chướng", 4, "intussusception_rota"),
])
def test_post_vaccination_red_flags(text, age, code):
    assert code in _codes(text, age)


@pytest.mark.parametrize("text,age", [
    # Phủ định trực tiếp
    ("Bé không nổi mề đay, không sưng môi, không bị phản vệ", 6),
    ("Bé không khóc thét 3 tiếng", 6),
    ("Bé không bị lồng ruột, không đi ngoài ra máu", 4),
    # Phản ứng nhẹ bình thường sau tiêm (không báo nhầm cờ đỏ)
    ("Vết tiêm 5 trong 1 hơi sưng đỏ ở đùi, bé vẫn bú tốt", 4),
    ("Tiêm sởi 10 ngày mới sốt 38,2 độ, nổi vài nốt ban nhẹ", 10),
    ("Sau tiêm bé hơi quấy khóc 1 tiếng rồi ngủ ngoan", 4),
    ("Bé khóc 2 tiếng sau tiêm rồi nín", 4),
    ("Tiêm lúc 3 giờ chiều, về bé hơi quấy khóc", 4),
    ("Sau tiêm 4 tiếng bé hơi quấy khóc nhẹ", 4),
    ("Bé 4 tháng uống Rota xong đi ngoài phân hơi lỏng 2 lần, vẫn bú ngoan", 4),
    ("Bé 12 tháng bị ho hơi khàn tiếng nhẹ, không sốt", 12),
    # Câu hỏi kiến thức thuần túy (không có triệu chứng hiện tại -> đi qua Vaccine RAG)
    ("Dấu hiệu phản vệ sau tiêm là gì?", 6),
    ("Tiêm 5 trong 1 có nguy cơ phản vệ không?", 6),
    ("Vắc xin Rota có nguy cơ gây lồng ruột không?", 4),
    ("Bé có tiền sử lồng ruột có uống Rota được không?", 4),
])
def test_post_vaccination_benign_and_educational_not_flagged(text, age):
    assert red_flags.check(text, age) == []


def test_dehydration_no_urine_8h_does_not_trigger_persistent_crying():
    codes = _codes("bé tiêu chảy, khóc không có nước mắt, không đi tiểu 8 tiếng", 11)
    assert "dehydration" in codes
    assert "persistent_crying_3h" not in codes
