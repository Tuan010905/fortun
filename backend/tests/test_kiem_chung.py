"""Mục Kiểm chứng phải công bằng: đoán bừa thì không được khen, và không lộ đáp án trước khi trả lời."""
import random

from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.forecast import diem_nam
from tuvi.verify import CHENH, HOI, build_questions, score_answers
from tuvi.vannam import van_nam


def _chart(r, a=1960, b=2000):
    return Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(a, b), r.randint(1, 12), r.randint(1, 28), hour=2 * r.randint(0, 11)))


def _dap(c, q):
    """Đáp án của lá số, tính lại từ điểm từng năm."""
    key, chieu, _ = q["id"].split(":")
    a, b = (y["year"] for y in q["years"])
    da, db = (diem_nam(c, HOI[key][1], y) for y in (a, b))
    assert abs(da - db) >= CHENH
    return a if (da > db) == (chieu == "kha") else b


def test_cau_hoi_ro_va_khong_lo_dap_an():
    r = random.Random(6)
    for _ in range(40):
        c = _chart(r, 1950, 2012)
        qs = build_questions(c, 2026)
        assert len({q["id"] for q in qs}) == len(qs)
        for q in qs:
            assert set(q) == {"id", "mang", "question", "years"} and q["question"].startswith("Năm nào")
            assert [y["year"] for y in q["years"]] == sorted(y["year"] for y in q["years"]) and all(2015 <= y["year"] <= 2026 for y in q["years"])
            tuoi = [y["tuoi"] for y in q["years"]]
            if q["mang"] in ("Công việc", "Tiền bạc", "Tình cảm", "Nhà cửa"):
                assert min(tuoi) >= 19, q
            if q["mang"] == "Học hành":
                assert max(tuoi) <= 18, q
        if c.lunar_year <= 1995:
            assert len(qs) >= 10
    nghi = build_questions(Chart(ChartInput("A", "nam", 1955, 3, 3, hour=8)), 2026, Context.from_dict({"cong_viec": "nghi_huu"}))
    assert nghi and all(q["mang"] != "Công việc" for q in nghi)


def test_cham_dung_theo_van_nam():
    r = random.Random(9)
    for _ in range(12):
        c = _chart(r)
        qs = build_questions(c, 2026)
        dung = score_answers(c, 2026, None, {q["id"]: str(_dap(c, q)) for q in qs})
        assert dung["hits"] == dung["answered"] == len(qs) and dung["level"] == "ro"
        sai = score_answers(c, 2026, None, {q["id"]: str(next(y["year"] for y in q["years"] if y["year"] != _dap(c, q))) for q in qs})
        assert sai["hits"] == 0 and sai["level"] == "kem"
        # con số trong lời giải thích là đúng con số ở Vận năm
        d = next(x for x, q in zip(dung["detail"], qs) if q["id"].startswith("tien"))
        nam = int(d["text"].split("Lá số chọn ")[1][:4])
        assert f"{next(m['score'] for m in van_nam(c, nam)['mang'] if m['key'] == 'tien')}/100" in d["text"]
        assert score_answers(c, 2026, None, {q["id"]: "khong_nho" for q in qs})["level"] == "thieu"


def test_doan_bua_khong_duoc_khen():
    r, khen, n = random.Random(2), 0, 0
    for _ in range(150):
        c = _chart(r)
        qs = build_questions(c, 2026)
        muc = score_answers(c, 2026, None, {q["id"]: str(r.choice(q["years"])["year"]) for q in qs})["level"]
        khen, n = khen + (muc == "ro"), n + 1
    assert khen / n <= 0.06
