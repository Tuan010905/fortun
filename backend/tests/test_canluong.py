"""Cân lượng: bảng số đã đối chiếu nhiều nguồn (knowledge/can_luong.yaml)."""
from tuvi.canluong import compute, luong_chi
from tuvi.chart import Chart, ChartInput
from tuvi.interpret import kb


def test_tables_complete_and_in_range():
    k = kb()["can_luong"]
    assert len(k["nam"]) == 60 and len(k["thang"]) == 12 and len(k["ngay"]) == 30 and len(k["gio"]) == 12
    lo = min(k["nam"].values()) + min(k["thang"]) + min(k["ngay"]) + min(k["gio"])
    hi = max(k["nam"].values()) + max(k["thang"]) + max(k["ngay"]) + max(k["gio"])
    assert round(lo, 1) == 2.1 and round(hi, 1) == 7.1
    # mọi tổng có thể xảy ra đều có lời giải
    for t in range(21, 72):
        assert f"{t / 10:.1f}" in k["giai"], t


def test_classic_example_giap_ty():
    # Ví dụ kinh điển trong các sách: năm Giáp Tý, tháng Giêng, mùng 1, giờ Tý = 1.2 + 0.6 + 0.5 + 1.6 = 3 lượng 9 chỉ.
    # 1984 = Giáp Tý; mùng 1 tháng Giêng Giáp Tý = 02/02/1984 dương lịch; giờ Tý (0h)
    r = compute(Chart(ChartInput("A", "nam", 1984, 2, 2, hour=0)))
    assert [p["luong"] for p in r["parts"]] == [1.2, 0.6, 0.5, 1.6]
    assert r["tong"] == 3.9 and r["tong_chu"] == "3 lượng 9 chỉ" and r["giai"]


def test_disputed_cells_follow_chinese_sources():
    n = kb()["can_luong"]["nam"]
    assert (n["Giáp Tuất"], n["Kỷ Sửu"], n["Quý Sửu"], n["Quý Hợi"]) == (1.5, 0.7, 0.7, 0.6)
    assert kb()["can_luong"]["thang"][9] == 0.8 and kb()["can_luong"]["ngay"][19] == 1.5


def test_format():
    assert luong_chi(0.5) == "5 chỉ" and luong_chi(1.0) == "1 lượng" and luong_chi(4.7) == "4 lượng 7 chỉ"


def test_glossary_covers_all_palaces():
    from fastapi.testclient import TestClient
    from api.main import app
    from tuvi.chart import Chart, ChartInput
    d = TestClient(app).get("/api/thuat-ngu").json()
    names = {p.name for p in Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8)).palaces}
    assert names <= set(d["cung"]) and all(d["cung"][n]["y"] and d["cung"][n]["hoi"] for n in names)
    keys = {t["k"] for t in d["thuat_ngu"]}
    assert {"Tứ Hóa", "Tuần / Triệt", "Cân lượng", "Đại vận", "Miếu / Vượng / Đắc / Bình / Hãm"} <= keys
