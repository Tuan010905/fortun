"""Định giờ sinh: việc bịa thì phải nói «chưa phân biệt được», việc hợp lá số thì phải tìm ra giờ thật."""
import random

import pytest

from tuvi.chart import Chart, ChartInput
from tuvi.forecast import diem_nam
from tuvi.verify import BUOI, EVENT_KINDS, rectify


@pytest.mark.parametrize("k", [5, 7])
def test_dinh_gio_sinh(k):
    r = random.Random(k)
    ro = tim = 0
    for i in range(14):
        c = Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(1968, 1995), r.randint(1, 12), r.randint(1, 28), hour=2 * r.randint(0, 11)))
        nam = range(max(c.lunar_year + 18, 2004), 2027)
        kinds = r.sample(list(EVENT_KINDS), k)
        bua = rectify(c.inp, [{"year": r.choice(nam), "kind": x} for x in kinds], 2026)
        ro += bua["level"] == "ro"
        # việc xảy ra đúng vào những năm lá số chấm mạnh thì phải tìm ra giờ thật
        that = [{"kind": x, "year": max(nam, key=lambda y: EVENT_KINDS[x][1] * diem_nam(c, EVENT_KINDS[x][0], y))} for x in kinds]
        kq = rectify(c.inp, that, 2026)
        assert len(kq["results"]) == 12 and sum(x["current"] for x in kq["results"]) == 1
        tim += [x["current"] for x in kq["results"]].index(True) == 0
    assert ro <= 2 and tim >= 11


def test_dinh_gio_thieu_viec_va_theo_buoi():
    c = Chart(ChartInput("A", "nu", 1990, 5, 15, hour=8))
    it = rectify(c.inp, [{"year": 2015, "kind": "cuoi_hoi"}, {"year": 2018, "kind": "sinh_con"}], 2026)
    assert it["level"] == "thieu" and "ít nhất 4" in it["label"]
    assert rectify(c.inp, [{"year": 1992, "kind": "om_dau"}, {"year": 2040, "kind": "om_dau"}], 2026)["results"] == []
    viec = [{"year": 2012 + i, "kind": k} for i, k in enumerate(list(EVENT_KINDS)[:5])]
    assert {x["hour_chi"] for x in rectify(c.inp, viec, 2026, "sang")["results"]} == set(BUOI["sang"])
