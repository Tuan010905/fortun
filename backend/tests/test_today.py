from datetime import date

from fastapi.testclient import TestClient

from api.main import app
from tuvi.chart import Chart, ChartInput
from tuvi.today import today_report


def test_today_report_shape():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))  # tuổi Canh Ngọ
    r = today_report(c, date(2026, 10, 6), 9)
    assert 5 <= r["score"] <= 95 and r["reasons"] and len(r["week"]) == 7
    assert r["lunar"]["text"] and r["can_chi"] and r["lich"]["truc"]
    assert all(h["chi"] != "Tý" for h in r["hours"])  # giờ Tý xung tuổi Ngọ không được gợi ý
    assert sum(h["now"] for h in r["hours"]) <= 1


def test_clash_day_flagged():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))  # tuổi Ngọ
    # tìm một ngày Tý trong 12 ngày tới → phải có cảnh báo xung và không gợi ý việc
    for i in range(12):
        d = date(2026, 10, 6 + i) if 6 + i <= 31 else date(2026, 11, 6 + i - 31)
        r = today_report(c, d)
        if r["can_chi"].endswith("Tý"):
            assert any("xung" in x["text"] for x in r["reasons"]) and "xung tuổi bạn" in r["chot"]
            assert not {"ky_hop_dong", "xuat_hanh", "khai_truong"} & {x["key"] for x in r["viec"]["nen"]}
            return
    raise AssertionError("không tìm thấy ngày Tý")


def test_api_today():
    r = TestClient(app).post("/api/hom-nay", json={"birth": {"gender": "nu", "year": 1995, "month": 3, "day": 8,
                                                             "hour": 6}, "day": "2026-10-06", "hour": 14})
    assert r.status_code == 200 and r.json()["weekday"] == "Thứ Ba"
