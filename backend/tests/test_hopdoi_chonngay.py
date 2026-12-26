import random
from datetime import date

from fastapi.testclient import TestClient

from api.main import app
from tuvi.chart import Chart, ChartInput
from tuvi.chonngay import PURPOSES, good_hours, pick_days, than_of, tiet_month_chi
from tuvi.hopdoi import compatibility


def _rand(r):
    return Chart(ChartInput("x", r.choice(["nam", "nu"]), r.randint(1950, 2005), r.randint(1, 12),
                            r.randint(1, 28), hour=r.randint(0, 23)))


def test_compat_random_pairs():
    r = random.Random(4)
    for _ in range(80):
        res = compatibility(_rand(r), _rand(r), r.choice(["tinh_cam", "lam_an"]), 2026)
        assert 5 <= res["score"] <= 97 and res["sections"] and len(res["years"]) == 6
        for s in res["sections"]:
            for p in s["paragraphs"]:
                assert "None" not in p["text"]


def test_luc_xung_lowers_score():
    a = Chart(ChartInput("A", "nam", 1990, 6, 1, hour=8))   # Canh Ngọ
    b = Chart(ChartInput("B", "nu", 1996, 6, 1, hour=8))    # Bính Tý — Tý Ngọ xung
    res = compatibility(a, b, "tinh_cam", 2026)
    assert any("Lục xung" in p["text"] for s in res["sections"] for p in s["paragraphs"])


def test_tiet_and_hoang_dao_rules():
    assert tiet_month_chi(date(2026, 2, 3)) == 1 and tiet_month_chi(date(2026, 2, 5)) == 2  # Lập Xuân
    # tháng Dần: Thanh Long khởi ngày Tý; giờ hoàng đạo ngày Dần/Thân: Tý Sửu Thìn Tị Mùi Tuất
    assert than_of(2, 0) == "Thanh Long" and than_of(8, 4) == "Kim Quỹ"
    assert [h["chi"] for h in good_hours(2, [])] == ["Tý", "Sửu", "Thìn", "Tị", "Mùi", "Tuất"]


def test_pick_days_avoids_clash():
    a = Chart(ChartInput("A", "nam", 1990, 6, 1, hour=8))  # tuổi Ngọ
    for purpose in PURPOSES:
        res = pick_days([a], purpose, date(2026, 10, 6), 60)
        assert len(res["days"]) == 60 and res["top"]
        for d in res["top"]:
            assert not d["can_chi"].endswith("Tý")  # ngày Tý xung tuổi Ngọ không được đề xuất
            assert d["hours"] or purpose in ("tinh_cam", "ky_hop_dong")      # hẹn hò chỉ tính buổi tối, ký giấy tờ thứ Bảy chỉ buổi sáng: có hôm không trúng giờ hoàng đạo


def test_api_endpoints():
    c = TestClient(app)
    b1 = {"name": "A", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    b2 = {"name": "B", "gender": "nu", "year": 1993, "month": 9, "day": 2, "hour": 14}
    assert c.post("/api/hop-doi", json={"a": b1, "b": b2}).status_code == 200
    r = c.post("/api/chon-ngay", json={"births": [b1, b2], "purpose": "cuoi_hoi", "start": "2026-10-06", "days": 30})
    assert r.status_code == 200 and len(r.json()["days"]) == 30
    assert c.post("/api/chon-ngay", json={"births": [b1], "purpose": "xyz", "start": "2026-10-06"}).status_code == 400
