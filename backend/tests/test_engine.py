import random

import pytest

from tuvi.chart import Chart, ChartInput
from tuvi.constants import m12
from tuvi.forecast import day_forecast, month_forecast, year_forecast
from tuvi.interpret import full_reading
from tuvi.lunar import leap_month_of_year, lunar_to_solar, solar_to_lunar
from tuvi.verify import build_questions, rectify


# ---------------- Lịch âm ----------------
@pytest.mark.parametrize("solar,lunar", [
    ((10, 2, 2024), (1, 1, 2024, False)),   # Tết Giáp Thìn
    ((29, 1, 2025), (1, 1, 2025, False)),   # Tết Ất Tỵ
    ((17, 2, 2026), (1, 1, 2026, False)),   # Tết Bính Ngọ
    ((22, 1, 2023), (1, 1, 2023, False)),   # Tết Quý Mão
    ((22, 3, 2023), (1, 2, 2023, True)),    # mùng 1 tháng 2 nhuận Quý Mão
    ((21, 1, 1985), (1, 1, 1985, False)),   # Tết Ất Sửu ở VN sớm hơn TQ ~1 tháng (GMT+7)
])
def test_known_dates(solar, lunar):
    l = solar_to_lunar(*solar, tz=7)
    assert (l.day, l.month, l.year, l.leap) == lunar


def test_tet_mau_than_1968_vietnam():
    # Việt Nam ăn Tết Mậu Thân ngày 29/1/1968 (GMT+7), sớm hơn Trung Quốc một ngày
    l = solar_to_lunar(29, 1, 1968, 7)
    assert (l.day, l.month) == (1, 1)


@pytest.mark.parametrize("year,leap", [(2017, 6), (2020, 4), (2023, 2), (2025, 6), (2033, 11), (2024, None)])
def test_leap_months(year, leap):
    assert leap_month_of_year(year, 7) == leap


def test_round_trip():
    r = random.Random(0)
    for _ in range(500):
        y, m, d = r.randint(1901, 2099), r.randint(1, 12), r.randint(1, 28)
        l = solar_to_lunar(d, m, y, 7)
        assert lunar_to_solar(l.day, l.month, l.year, l.leap, 7) == (d, m, y)


# ---------------- Tính chất lá số ----------------
def _random_charts(n=300, seed=1):
    r = random.Random(seed)
    for _ in range(n):
        yield Chart(ChartInput("x", r.choice(["nam", "nu"]), r.randint(1930, 2030), r.randint(1, 12),
                               r.randint(1, 28), hour=r.randint(0, 23)))


def test_invariants():
    for c in _random_charts():
        sp = c.star_pos
        # Tử Vi và Thiên Phủ đối xứng qua trục Dần–Thân
        assert m12(sp["Tử Vi"] + sp["Thiên Phủ"]) == 4
        # Lộc Tồn bị kẹp giữa Kình Dương và Đà La
        assert sp["Kình Dương"] == m12(sp["Lộc Tồn"] + 1) and sp["Đà La"] == m12(sp["Lộc Tồn"] - 1)
        # Thất Sát luôn đối Thiên Phủ
        assert sp["Thất Sát"] == m12(sp["Thiên Phủ"] + 6)
        # Đủ 14 chính tinh, 12 cung, Tứ Hóa
        assert len({p.name for p in c.palaces}) == 12
        assert all(h in sp for h in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"))
        # Thiên Thương ở Nô Bộc, Thiên Sứ ở Tật Ách
        assert c.palaces[sp["Thiên Thương"]].name == "Nô Bộc"
        assert c.palaces[sp["Thiên Sứ"]].name == "Tật Ách"
        # Đại vận cung Mệnh bắt đầu bằng số Cục
        assert c.palaces[c.menh].dai_van_start == c.cuc_so


def test_cung_can_ngu_ho_don():
    # Năm Giáp: Dần = Bính, Tý = Bính, Sửu = Đinh
    c = Chart(ChartInput("x", "nam", 1984, 6, 1, hour=8))
    assert c.year_can == 0
    names = {p.pos: p.can for p in c.palaces}
    assert names[2] == 2 and names[0] == 2 and names[1] == 3


def test_scores_balanced():
    vals = [p["score"] for c in _random_charts(150, 7) for p in full_reading(c)["palaces"]]
    mean = sum(vals) / len(vals)
    assert 42 <= mean <= 58


def test_forecasts_and_verify():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    y = year_forecast(c, 2026)
    assert 0 < y["score"] < 100 and y["can_chi"] == "Bính Ngọ"
    months = month_forecast(c, 2026)
    assert len(months) == 12
    days = day_forecast(c, 2026, 1)
    assert 29 <= len(days) <= 30
    qs = build_questions(c, 2026)
    assert 3 <= len(qs) <= 8 and all(q["year"] < 2026 for q in qs)
    res = rectify(c.inp, [{"year": 2015, "kind": "cuoi_hoi"}, {"year": 2019, "kind": "chuyen_nha"}])
    assert len(res) == 12


def test_leap_year_has_13_months():
    c = Chart(ChartInput("A", "nu", 1990, 5, 15, hour=8))
    months = month_forecast(c, 2025)  # năm 2025 nhuận tháng 6
    assert len(months) == 13 and any(m["leap"] for m in months)
