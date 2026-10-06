from datetime import date

from fastapi.testclient import TestClient

from api.main import app
from tuvi.cattoc import _folk, pick_haircut
from tuvi.chart import Chart, ChartInput
from tuvi.interpret import kb


def test_sources_complete():
    d = kb()["cat_toc"]
    assert set(d["dan_gian"]) == set(range(1, 31))
    assert all(len(r["phieu"]) == 4 for r in d["dan_gian"].values())
    assert set(d["ngoc_hap"]) == {3, 4, 5, 7, 8, 9, 10, 11, 13, 14, 15, 16, 19, 22, 23, 25, 26, 29}
    assert _folk(1)["bad"] == 4 and _folk(3)["good"] == 4


def test_dinh_days_and_clash_never_recommended():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))  # tuổi Ngọ
    for mode in ("thuong", "doi_kieu", "tre_em"):
        r = pick_haircut(c, mode, date(2026, 10, 6), 90)
        assert len(r["days"]) == 90 and r["top"]
        for d in r["top"]:
            assert not d["can_chi"].startswith("Đinh")
            assert not d["can_chi"].endswith("Tý")
            assert d["hours"]
        dinh = [d for d in r["days"] if d["can_chi"].startswith("Đinh")]
        assert dinh and all(d["avoid"] for d in dinh)


def test_baby_mode_avoids_5_and_30():
    c = Chart(ChartInput("Bé", "nu", 2026, 3, 1, hour=10))
    r = pick_haircut(c, "tre_em", date(2026, 10, 1), 120)
    assert all(d["avoid"] for d in r["days"] if d["lunar_day"] in (5, 30))


def test_api_and_today_integration():
    cl = TestClient(app)
    b = {"gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    r = cl.post("/api/cat-toc", json={"birth": b, "mode": "doi_kieu", "start": "2026-10-06", "days": 30})
    assert r.status_code == 200 and len(r.json()["top"]) <= 5
    t = cl.post("/api/hom-nay", json={"birth": b, "day": "2026-10-06"}).json()
    assert "cat_toc" in t and 5 <= t["cat_toc"]["score"] <= 95
