"""Phần «Chốt lại»: mỗi cung một kết luận, không trái với điểm, và không lặp giữa người này với người khác."""
import random

from tuvi.chart import Chart, ChartInput
from tuvi.hoidap import build_pack
from tuvi.combos import Context
from tuvi.narrative import detailed_reading


def _chart(r):
    return Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(1965, 2005), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))


def test_chot_lai_dung_dau_va_khop_diem():
    r = random.Random(5)
    thay = []
    for _ in range(12):
        for p in detailed_reading(_chart(r), 2026)["palaces"]:
            s = p["sections"][0]
            assert s["key"] == "chot_lai" and 2 <= len(s["paragraphs"]) <= 4
            q = s["paragraphs"][0]
            diem = int(q["text"].split("/100")[0].split()[-1])
            assert ("được nhiều hơn vướng" in q["text"]) == (diem >= 55) == (q["tone"] == 1)
            assert ("vướng nhiều hơn được" in q["text"]) == (diem < 45) == (q["tone"] == -1)
            thay.append(q["text"])
    assert len(set(thay)) >= len(thay) * 0.98


def test_goi_ai_co_que():
    from datetime import date
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    pack = build_pack(c, Context(), "Năm nay tôi có nên đổi việc không?", 2026, date(2026, 12, 23))["pack"]
    k = pack["kinh_dich_ha_lac"]
    assert "que_nam" in k and "hào" in k["van_hien_tai"] and len(str(k)) < 900


def test_nam_duoc_hoi():
    from datetime import date
    from tuvi.hoidap import asked_year
    t = date(2026, 12, 23)
    dung = {"Năm tới tôi có nên nghỉ việc?": 2027, "Sang năm cưới được không": 2027, "năm 2029 thế nào": 2029, "Năm nay ra sao": None,
            "5 năm tới của tôi": None, "những năm tới": None, "Tôi sinh năm 2001 thì sao": None, "Tôi hợp nghề gì": None}
    assert {k: asked_year(k, t) for k in dung} == dung
