"""Bát tự Hà Lạc: khớp các ví dụ trong sách và trang tham khảo (docs/KIEM_DUYET.md mục 12)."""
import random

from tuvi import halac as hl
from tuvi.chart import Chart, ChartInput
from tuvi.interpret import kb


def ten(q):
    return kb()["kinh_dich"][hl.so_que(q)]["ten"]


def test_so_can_chi_vi_du():
    # Nhâm Tuất, Mậu Thân, Kỷ Sửu, Kỷ Tị → thiên 45, địa 32 (hlcul)
    assert hl.tong_so([(8, 10), (4, 8), (5, 1), (5, 5)]) == (45, 32)


def test_rut_so():
    assert [hl._rut(n, 25) for n in (17, 25, 31, 35, 50)] == [7, 5, 6, 1, 5]
    assert [hl._rut(n, 30) for n in (14, 29, 30, 43, 50)] == [4, 9, 3, 3, 2]


def test_lap_que():
    assert ten(hl.lap_que(31, 34, 1984, True, True)) == "Thiên Phong Cấu"
    assert ten(hl.lap_que(31, 34, 1984, False, True)) == "Phong Thiên Tiểu Súc"
    assert ten(hl.lap_que(38, 28, 1988, True, True)) == "Lôi Sơn Tiểu Quá"
    assert ten(hl.lap_que(25, 38, 1961, True, False)) == "Sơn Địa Bác"      # âm nam trung nguyên, số 5 → Khôn
    assert ten(hl.lap_que(15, 33, 1982, False, True)) == "Lôi Địa Dự"       # dương nữ trung nguyên


def test_nguyen_duong_va_hau_thien():
    tq = "001100"
    assert ten(tq) == "Lôi Sơn Tiểu Quá" and hl.nguyen_duong(tq, 11, True, False) == 4
    assert ten(hl.hau_thien(tq, 4, True)[0]) == "Sơn Địa Bác"
    assert hl.nguyen_duong("000001", 6, True, False) == 1
    kt = "101010"
    q, h = hl.hau_thien(kt, 5, True)
    assert ten(q) == "Hỏa Địa Tấn" and h == 2


def test_bang_nguyen_duong():
    """Bảng 12 giờ theo số hào dương (yi958), vd 2 hào dương: dương 1,2,1,2 rồi âm 1,2; âm 1–4 rồi dương 1,2."""
    q = "110000"
    assert [hl.nguyen_duong(q, g, True, False) for g in range(12)] == [1, 2, 1, 2, 3, 4, 3, 4, 5, 6, 1, 2]
    q = "111110"
    assert [hl.nguyen_duong(q, g, True, False) for g in range(12)] == [1, 2, 3, 4, 5, 6, 6, 6, 1, 2, 3, 4]
    assert [hl.nguyen_duong("111111", g, True, False) for g in range(12)] == [1, 2, 3, 1, 2, 3, 4, 5, 6, 4, 5, 6]
    assert [hl.nguyen_duong("111111", g, False, False) for g in range(12)] == [6, 5, 4, 6, 5, 4, 3, 2, 1, 3, 2, 1]
    assert [hl.nguyen_duong("000000", g, True, True) for g in range(12)] == [6, 5, 4, 6, 5, 4, 3, 2, 1, 3, 2, 1]


def test_tam_chi_ton():
    am = [ten(hl.hau_thien(q, 5, False)[0]) for q in hl.CHI_TON]
    duong = [ten(hl.hau_thien(q, 5, True)[0]) for q in hl.CHI_TON]
    assert am == ["Địa Thủy Sư", "Địa Lôi Phục", "Địa Sơn Khiêm"]
    assert duong == ["Thủy Địa Tỷ", "Lôi Địa Dự", "Sơn Địa Bác"]
    assert [ten(hl.hau_thien(q, 6, False)[0]) for q in hl.CHI_TON] == ["Thủy Phong Tỉnh", "Lôi Phong Hằng", "Sơn Phong Cổ"]
    assert [ten(hl.hau_thien(q, 6, True)[0]) for q in hl.CHI_TON] == ["Phong Thủy Hoán", "Phong Lôi Ích", "Phong Sơn Tiệm"]


def test_van_ky_te_tan():
    v = hl.cac_van("101010", 5, *hl.hau_thien("101010", 5, True))
    assert [(x["hao"], x["tu"], x["den"]) for x in v] == [
        (5, 1, 9), (6, 10, 15), (1, 16, 24), (2, 25, 30), (3, 31, 39), (4, 40, 45),
        (2, 46, 51), (3, 52, 57), (4, 58, 66), (5, 67, 72), (6, 73, 81), (1, 82, 87)]


def test_que_nam_dong_nhan():
    q = "101111"
    am = [ten(hl.que_nam(q, 2, k, True)[0]).split()[-1] for k in range(1, 7)]
    assert am == ["Càn", "Lý", "Phu", "Tổn", "Lâm", "Sư"]
    d = [ten(hl.que_nam(q, 3, k, True)[0]).split()[-1] for k in range(1, 10)]
    assert d == ["Nhân", "Cách", "Tùy", "Truân", "Phục", "Di", "Bác", "Mông", "Cổ"]
    assert ten(hl.que_nam(q, 3, 1, False)[0]) == "Thiên Lôi Vô Vọng"


def test_tru_theo_tiet_khi():
    p = lambda y, m, d, h: hl.compute(Chart(ChartInput("A", "nam", y, m, d, hour=h)), 2026)["tru"]
    assert p(1990, 5, 15, 8) == {"nam": "Canh Ngọ", "thang": "Tân Tị", "ngay": "Canh Thìn", "gio": "Canh Thìn"}
    assert p(1990, 2, 3, 12)["nam"] == "Kỷ Tị" and p(1990, 2, 5, 12)["nam"] == "Canh Ngọ"   # Lập Xuân 4/2/1990


def test_du_lieu_va_chay_ngau_nhien():
    k, h = kb()["kinh_dich"], kb()["kinh_dich_han"]
    assert len(k) == len(h) == 64 and len(hl._lookup()) == 64
    assert all(len(x["hao"]) == 6 for x in (*k.values(), *h.values()))
    random.seed(3)
    for _ in range(150):
        c = Chart(ChartInput("A", random.choice(["nam", "nu"]), random.randint(1930, 2024), random.randint(1, 12),
                             random.randint(1, 28), hour=random.randint(0, 23)))
        r = hl.compute(c, 2026)
        assert len(r["van"]) == 12 and sum(v["hien_tai"] for v in r["van"]) <= 1
