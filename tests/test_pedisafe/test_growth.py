import math

import pytest

from src.pedisafe import growth


def test_lms_loaded_from_who_data():
    L, M, S = growth.get_lms("boys", 0)
    assert (L, M, S) == pytest.approx((0.3487, 3.3464, 0.14602))
    assert growth.get_lms("girls", 1856)[1] == pytest.approx(17.7, abs=1.0)


def test_age_out_of_range_raises():
    with pytest.raises(ValueError):
        growth.get_lms("boys", 1857)
    with pytest.raises(ValueError):
        growth.get_lms("boys", -1)
    with pytest.raises(ValueError):
        growth.get_lms("other", 10)


def test_z_at_median_is_zero_and_percentile_50():
    L, M, S = growth.get_lms("boys", 365)
    z = growth.z_score(M, L, M, S)
    assert z == pytest.approx(0)
    assert growth.percentile(z) == pytest.approx(50)


def test_z_matches_who_published_sd_line():
    # Đối chiếu bảng WHO expanded: bé trai ngày 0, SD2neg = 2.4593 kg (kiểm tra toàn bộ
    # 1857 ngày x 5 đường SD: lệch tối đa 0.0005 kg do làm tròn của WHO)
    L, M, S = growth.get_lms("boys", 0)
    assert growth.z_score(2.4593, L, M, S) == pytest.approx(-2.0, abs=0.002)


def test_z_score_log_branch_when_l_is_zero():
    z = growth.z_score(12.0, 0.0, 10.0, 0.1)
    assert z == pytest.approx(math.log(1.2) / 0.1)
    # L rất nhỏ cũng dùng log, không chia cho 0
    assert growth.z_score(12.0, 1e-12, 10.0, 0.1) == pytest.approx(z)


def test_weight_at_z_roundtrip():
    for L in (0.3, 0.0, -0.35):
        for z in (-3, -1.5, 0, 2.2):
            w = growth.weight_at_z(z, L, 10.0, 0.12)
            assert growth.z_score(w, L, 10.0, 0.12) == pytest.approx(z, abs=1e-9)


def test_percentile_known_values():
    assert growth.percentile(0) == pytest.approx(50)
    assert growth.percentile(1.6449) == pytest.approx(95, abs=0.05)
    assert growth.percentile(-1.8808) == pytest.approx(3, abs=0.05)


def test_five_percentile_curves():
    curves = growth.percentile_curves("girls", [0, 30, 365])
    assert sorted(curves) == [3, 15, 50, 85, 97]
    for i in range(3):
        vals = [curves[p][i] for p in (3, 15, 50, 85, 97)]
        assert vals == sorted(vals)
    L, M, S = growth.get_lms("girls", 365)
    assert curves[50][2] == pytest.approx(M)


def _weight(sex, age, z):
    return growth.weight_at_z(z, *growth.get_lms(sex, age))


def test_flags_underweight_and_overweight():
    low = growth.assess("boys", [(426, _weight("boys", 426, -2.3))])
    assert "underweight" in low["flags"]
    high = growth.assess("boys", [(426, _weight("boys", 426, 2.4))])
    assert "overweight" in high["flags"]
    ok = growth.assess("boys", [(426, _weight("boys", 426, 0.5))])
    assert ok["flags"] == []


def test_boundary_exactly_minus2_is_not_flagged():
    r = growth.assess("boys", [(426, _weight("boys", 426, -2.0))])
    assert "underweight" not in r["flags"]


def test_growth_faltering_when_z_drops_more_than_067():
    pts = [(300, _weight("boys", 300, 0.0)), (426, _weight("boys", 426, -0.8))]
    assert "faltering" in growth.assess("boys", pts)["flags"]
    pts = [(300, _weight("boys", 300, 0.0)), (426, _weight("boys", 426, -0.6))]
    assert "faltering" not in growth.assess("boys", pts)["flags"]


def test_assess_sorts_points_and_reports_z_and_percentile():
    pts = [(426, _weight("girls", 426, 0.0)), (300, _weight("girls", 300, 0.0))]
    r = growth.assess("girls", pts)
    assert [p["age_days"] for p in r["points"]] == [300, 426]
    assert r["points"][1]["percentile"] == pytest.approx(50, abs=0.1)
    assert r["points"][1]["z"] == pytest.approx(0, abs=1e-6)


def test_assess_empty():
    assert growth.assess("boys", []) == {"points": [], "flags": []}
