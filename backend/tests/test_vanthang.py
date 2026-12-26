import random
from datetime import date, timedelta

from tuvi.chart import Chart, ChartInput
from tuvi.constants import CHI, m12
from tuvi.forecast import day_forecast, month_forecast
from tuvi.interpret import kb
from tuvi.vanhan import dau_quan_pos, luu_nguyet, thang_gieng_tieu_han, tieu_van_pos
from tuvi.vanthang import MANG, MANH, NHOM, _cac_sao, van_thang

C = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))


def test_vi_du_trong_sach():
    """Sinh tháng 5 giờ Mão, năm Tý: Đẩu Quân ở Hợi (ví dụ trong sách an sao)."""
    c = Chart(ChartInput("", "nam", 1990, 5, 10, hour=6, calendar="am"))
    assert (c.lunar_month, CHI[c.hour_chi]) == (5, "Mão")
    assert CHI[dau_quan_pos(c, 2020)] == "Hợi"
    # cách theo Tiểu hạn: từ cung Tiểu hạn đếm nghịch 5 tháng, thuận tới giờ Mão
    assert thang_gieng_tieu_han(c, 2020) == m12(tieu_van_pos(c, 2020) - 4 + 3)


def test_lien_mach_va_khop_diem():
    for y in (2025, 2026, 2027, 2028):      # 2025 nhuận tháng 6, 2028 nhuận tháng 5
        d, cu = van_thang(C, y), month_forecast(C, y)
        assert [(m["label"], m["score"], m["pos"]) for m in d["months"]] == [(m["label"], m["score"], m["pos"]) for m in cu]
        for a, b in zip(d["months"], d["months"][1:]):
            assert date.fromisoformat(a["solar_end"]) + timedelta(days=1) == date.fromisoformat(b["solar_start"])
        assert van_thang(C, y + 1)["months"][0]["solar_start"] == (date.fromisoformat(d["months"][-1]["solar_end"]) + timedelta(days=1)).isoformat()
        assert sorted(m["hang"] for m in d["months"]) == list(range(1, len(cu) + 1))


def test_kien_thuc_du():
    k = kb()["van_thang"]
    assert len(k["cung"]) == 12 and len(k["chinh_tinh"]) == 14
    assert set(NHOM.values()) | set(MANH) <= set(k["sao"])
    for v in k["sao"].values():
        assert set(v) == {*MANG, "hoc"}
        assert all(set(x) == {"y", "lam"} and all(x.values()) for x in v.values())
    assert all(set(v) == {"chu_de", "dung"} for v in k["cung"].values())


def test_can_cu_that():
    """Sao nêu trong căn cứ phải nằm thật ở một trong hai cung được xét."""
    r = random.Random(5)
    for _ in range(12):
        c = Chart(ChartInput("", r.choice(["nam", "nu"]), r.randint(1950, 2003), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))
        d = van_thang(c, 2027)
        from tuvi.vanhan import luu_nien
        nam = luu_nien(c, 2027)["stars"]
        for m, mo in zip(d["months"], luu_nguyet(c, 2027)):
            assert m["chot"] and m["cach"] and len(m["mang"]) == 5
            for x in m["mang"]:
                _, cung = MANG[x["key"]]
                goc = c.pos_of_cung(cung)
                xoay = next(p for p in range(12) if m12(p - m["pos"]) == {"cong_viec": 4, "tien": 8, "tinh_cam": 10, "suc_khoe": 7, "nha": 3}[x["key"]])
                co = {s["chu"] for p in (goc, xoay) for s in _cac_sao(c, p, nam, mo["stars"])} | {"sao gốc"}
                assert set(x["can_cu"].split(";")[0].split(", ")) <= co
                assert x["text"] and x["nen"]


def test_tre_em_va_chua_sinh():
    c = Chart(ChartInput("", "nu", 2015, 5, 15, hour=8))
    ten = [x["ten"] for x in van_thang(c, 2027)["months"][0]["mang"]]
    assert ten == ["Học hành", "Sức khỏe", "Nhà cửa, gia đình"]
    assert van_thang(c, 2010)["months"] == []


def test_ngay_kieng():
    kieng = {d["lunar_day"]: d["kieng"] for d in day_forecast(C, 2026, 11)}
    assert kieng[3] == "Tam Nương" and kieng[14] == "Nguyệt Kỵ" and kieng[1] == ""


def test_diem_chung_trai_diem_mang_thi_noi_ro():
    """Tháng 85 điểm mà mảng cao nhất chỉ 52: câu kết phải giải thích, không để người đọc thấy hai con số cãi nhau."""
    import random
    from datetime import date, timedelta
    r, gap = random.Random(5), 0
    for _ in range(40):
        d = date(1960, 1, 1) + timedelta(days=r.randrange(17000))
        c = Chart(ChartInput("A", r.choice(("nam", "nu")), d.year, d.month, d.day, hour=r.randrange(24)))
        for m in van_thang(c, 2026)["months"]:
            ds = [g["score"] for g in m["mang"]]
            if m["score"] >= 58 and max(ds) < 55:
                assert "tốt nhưng chưa mảng nào nổi hẳn" in m["chot"]
                gap += 1
            elif 45 <= m["score"] < 58:
                assert "Sức chung" not in m["chot"]
            assert m["chot"].endswith(m["chot_mang"])
    assert gap > 5


def test_diem_nong_khop_diem_mang():
    """Chỗ có lộc mà mảng vẫn yếu, chỗ có Kỵ mà mảng vẫn tốt thì phải nói rõ; một cung không có hai câu trái nhau trong cùng tháng."""
    r, n = random.Random(8), 0
    for _ in range(40):
        d = date(1960, 1, 1) + timedelta(days=r.randrange(17000))
        c = Chart(ChartInput("A", r.choice(("nam", "nu")), d.year, d.month, d.day, hour=r.randrange(24)))
        for m in van_thang(c, 2027)["months"]:
            diem = {MANG[g["key"]][1]: g["score"] for g in m["mang"]} | {"Mệnh": m["score"]}
            theo = {}
            for x in m["nong"]:
                theo.setdefault(x["pos"], set()).add(x["tone"])
                k = diem.get(c.palaces[x["pos"]].name)
                if k is not None and x["tone"]:
                    n += 1
                    assert k >= 45 or x["tone"] < 0 or "vẫn yếu" in x["text"], x
                    assert k < 55 or x["tone"] > 0 or "vẫn tốt" in x["text"], x
            assert not any({1, -1} <= t for t in theo.values())
    assert n > 40
