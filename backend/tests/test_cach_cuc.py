"""Cách cục ở cung Mệnh: điều kiện theo Toàn Thư và bảng đối chiếu, lời giải nói việc cụ thể."""
import random

from tuvi.analysis import Analyzer
from tuvi.chart import Chart, ChartInput
from tuvi.chotlai import cac_nam
from tuvi.constants import m12
from tuvi.forecast import year_forecast
from tuvi.interpret import kb
from tuvi.patterns import CACH, SAT, detect_patterns


def _mau(n, hat=11):
    r = random.Random(hat)
    for _ in range(n):
        c = Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(1950, 2012), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))
        yield c, {p["id"]: p for p in detect_patterns(Analyzer(c), c.menh)}


def test_moi_cach_co_loi_va_viec_nen_lam():
    k = kb()["cach_cuc"]
    assert set(k["cach"]) == set(CACH)
    mo_ho = ("bản lĩnh", "thử thách", "may mắn", "quý hiển", "tỏa sáng", "tùy", "cân bằng")
    for ma, d in k["cach"].items():
        assert d["ten"] and d["loai"] in (-1, 0, 1), ma
        if "nghia" not in d:
            continue
        assert d["nghia"].endswith(".") and not d["nen"].endswith(".") and d["nen"][0].islower(), ma
        assert not [t for t in mo_ho if t in d["nghia"] + d["nen"]], ma


def test_dieu_kien_tung_cach():
    gap = set()
    for c, co in _mau(1500):
        an = Analyzer(c)
        o = {s: an.where(s) for s in ("Lộc Tồn", "Hóa Kỵ", "Liêm Trinh", "Thái Dương", "Thái Âm", "Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Kình Dương")}
        gap |= set(co)
        for ma, p in co.items():
            assert p["can_cu"] and p["nen"] and p["meaning"], ma
            assert len(p["stars"]) >= len(p["positions"]) >= 1, ma
        if "kinh_da_giap_ky" in co:
            assert o["Lộc Tồn"] == c.menh and (o["Hóa Kỵ"] - c.menh) % 6 == 0
        if o["Lộc Tồn"] == c.menh and (o["Hóa Kỵ"] - c.menh) % 6:                 # chỉ có Lộc Tồn thì không được báo là cách xấu
            assert co["loc_ton_thu_menh"]["polarity"] == 0 and "kinh_da_giap_ky" not in co
        if "co_nguyet_dong_luong" in co:
            assert len(co["co_nguyet_dong_luong"]["stars"]) == 4
        if "hung_tu_trieu_nguyen" in co:
            assert o["Liêm Trinh"] == c.menh and c.menh in (7, 8) and not [s for s in SAT if an.has(c.menh, s)]
        if "nhat_nguyet_tinh_minh" in co:
            assert o["Thái Dương"] != o["Thái Âm"]
        if "tam_hoa_lien_chau" in co:
            assert {o["Hóa Lộc"], o["Hóa Quyền"], o["Hóa Khoa"]} == {m12(c.menh - 1), c.menh, m12(c.menh + 1)}
        if "khoa_quyen_loc_cung" in co:
            assert {m12(o[h] - c.menh) for h in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa")} <= {0, 4, 6, 8}
        if "ma_dau_doi_kiem" in co:
            assert o["Kình Dương"] == c.menh == 6
        assert not {"thien_at_cung_menh", "khoi_viet_hoi"} <= set(co) and not {"loc_ton_thu_menh", "kinh_da_giap_ky"} <= set(co)
    assert len(gap) >= 38


def test_cach_nhieu_sao_ke_dung_sao_dang_co():
    for c, co in _mau(300, 5):
        for ma in ("sat_tinh_hoi_tu", "cat_tinh_hoi_tu"):
            if ma in co:
                assert all(s in co[ma]["meaning"] for s in co[ma]["stars"]) and ";" in co[ma]["nen"]


def test_diem_nam_cung_menh_khop_van_nam():
    """«Chốt lại» của cung Mệnh nói điểm chung của năm, đúng số mà Vận năm và Kinh Dịch đang hiện."""
    for c, _ in _mau(12, 3):
        assert all(d == year_forecast(c, y)["score"] for y, d in cac_nam(c, "Mệnh", 2026))
