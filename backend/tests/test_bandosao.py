"""Bản đồ sao: đối chiếu NASA JPL Horizons, múi giờ lịch sử Việt Nam, phẩm chất Ptolemy, API."""
from datetime import datetime

from fastapi.testclient import TestClient

from api.main import app
from tuvi.bandosao import _sky, ecl_of_date, mc_asc, obliquity_true, placidus, ramc, tz_offset, PLANETS
from tuvi.bandosao_luan import dignity, natal, places

# Kinh độ hoàng đạo biểu kiến (ecliptic of date) từ JPL Horizons, QUANTITIES=31, tâm Trái Đất (500@399), giờ UT
HORIZONS = [
    ("1990-05-15 01:00", "sun", 53.954126),
    ("1990-05-15 01:00", "moon", 291.522803),
    ("1990-05-15 01:00", "mercury", 38.075458),
    ("1990-05-15 01:00", "mars", 347.993386),
    ("1990-05-15 01:00", "pluto", 226.180096),
    ("2024-02-10 18:45", "sun", 321.516257),
    ("2024-02-10 18:45", "moon", 333.193442),
    ("2024-02-10 18:45", "venus", 292.717965),
    ("2024-02-10 18:45", "saturn", 337.584535),
    ("2090-11-30 23:00", "neptune", 147.559375)
]


def test_positions_match_jpl_horizons():
    ts, eph = _sky()
    code = {k: c for k, _, _, c in PLANETS}
    for d, key, ref in HORIZONS:
        if ref is None:
            continue
        y, mo, da = map(int, d[:10].split("-"))
        hh, mm = map(int, d[11:].split(":"))
        lon, _ = ecl_of_date(ts.utc(y, mo, da, hh, mm), eph[code[key]])
        assert abs((lon - ref + 180) % 360 - 180) * 3600 < 2, (d, key, lon, ref)


def test_ascendant_is_on_eastern_horizon():
    """Kiểm độc lập: điểm hoàng đạo ở Cung Mọc phải có độ cao 0° và ở phía đông; MC có góc giờ 0."""
    import math
    ts, _ = _sky()
    for (y, m, d, h, lat, lon) in [(1990, 5, 15, 1, 21.03, 105.85), (2001, 12, 1, 14, 10.78, 106.70),
                                   (1975, 3, 3, 22, 48.86, 2.35), (2020, 7, 7, 7, -33.87, 151.21)]:
        t = ts.utc(y, m, d, h)
        eps, rm = obliquity_true(t), ramc(t, lon)
        mc, asc = mc_asc(rm, eps, lat)
        e = math.radians(eps)
        for lam, want in ((asc, "asc"), (mc, "mc")):
            l = math.radians(lam)
            ra = math.degrees(math.atan2(math.sin(l) * math.cos(e), math.cos(l))) % 360
            dec = math.asin(math.sin(e) * math.sin(l))
            H = math.radians((rm - ra + 540) % 360 - 180)
            alt = math.degrees(math.asin(math.sin(math.radians(lat)) * math.sin(dec)
                                         + math.cos(math.radians(lat)) * math.cos(dec) * math.cos(H)))
            if want == "asc":
                assert abs(alt) < 1e-6 and H < 0      # trên chân trời, phía đông (góc giờ âm)
            else:
                assert abs(H) < 1e-6
        cus = placidus(rm, eps, lat)
        assert abs((cus[0] - asc + 180) % 360 - 180) < 1e-9 and abs((cus[9] - mc + 180) % 360 - 180) < 1e-9


def test_vietnam_historical_time_zones():
    hcm, hn = 10.78, 21.03
    assert tz_offset(datetime(1965, 6, 1, 8), "Asia/Ho_Chi_Minh", hcm).total_seconds() == 8 * 3600
    assert tz_offset(datetime(1965, 6, 1, 8), "Asia/Ho_Chi_Minh", hn).total_seconds() == 7 * 3600
    assert tz_offset(datetime(1945, 3, 20, 8), "Asia/Ho_Chi_Minh", hn).total_seconds() == 9 * 3600
    assert tz_offset(datetime(1990, 5, 15, 8), "Asia/Ho_Chi_Minh", hcm).total_seconds() == 7 * 3600
    assert tz_offset(datetime(1990, 7, 1, 8), "Europe/Paris").total_seconds() == 2 * 3600   # giờ mùa hè
    assert tz_offset(datetime(1990, 7, 1, 8), "+05:30").total_seconds() == 5.5 * 3600


def test_ptolemy_dignities():
    assert [dignity("sun", s) for s in (4, 0, 10, 6)] == ["nha", "vuong", "ham", "tu"]
    assert dignity("moon", 1) == "vuong" and dignity("moon", 9) == "ham"
    assert dignity("saturn", 9) == dignity("saturn", 10) == "nha" and dignity("saturn", 6) == "vuong"
    assert dignity("mars", 9) == "vuong" and dignity("jupiter", 3) == "vuong" and dignity("venus", 11) == "vuong"
    assert dignity("uranus", 10) is None


def test_natal_report_and_api():
    assert sum(1 for p in places().values() if p["nhom"] == "Việt Nam") == 63
    r = natal(datetime(1990, 5, 15, 8, 0), 21.028, 105.854, "Asia/Ho_Chi_Minh")
    assert r["points"]["asc"]["cung_ten"] == "Cự Giải" and r["bodies"][0]["cung_ten"] == "Kim Ngưu"
    merc = next(b for b in r["bodies"] if b["key"] == "mercury")
    assert merc["nghich_hanh"]                       # Sao Thủy nghịch hành 23/4–17/5/1990
    assert len(r["planets"]) == 11 and r["aspects"] and r["overview"]
    assert sum(e["phan_tram"] for e in r["elements"]) in (99, 100, 101)
    cl = TestClient(app)
    b = {"name": "A", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8, "minute": 0}
    j = cl.post("/api/ban-do-sao", json={"birth": b, "place": {"id": "ha_noi"}}).json()
    assert j["offset"] == 7 and j["noi_sinh"]["ten"] == "Hà Nội"
    j2 = cl.post("/api/ban-do-sao", json={"birth": {**b, "year": 1965}, "place": {"id": "tp_hcm"}}).json()
    assert j2["offset"] == 8
    jw = cl.post("/api/ban-do-sao", json={"birth": b, "place": {"id": "ha_noi"}, "house_system": "whole"}).json()
    assert all(c["lon"] % 30 == 0 for c in jw["cusps"])
    polar = cl.post("/api/ban-do-sao", json={"birth": b, "place": {"lat": 78.2, "lon": 15.6, "tz": "Europe/Oslo"}}).json()
    assert polar["he_nha"] == "porphyry" and polar["ghi_chu_nha"]
    assert cl.post("/api/ban-do-sao", json={"birth": b, "place": {"lat": 10, "lon": 106, "tz": "../etc"}}).status_code == 400
    assert len(cl.get("/api/ban-do-sao/noi-sinh").json()["places"]) == 94


def test_ai_chat_gets_natal_summary(monkeypatch):
    import api.main as m
    captured = {}

    async def fake_answer(pack, history, message):
        captured.update(pack)
        yield "ok"
    monkeypatch.setattr(m.ai, "enabled", lambda: True)
    monkeypatch.setattr(m.ai, "stream_answer", fake_answer)
    b = {"name": "A", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    r = TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "Cung Mọc của tôi nói gì?",
                                                   "natal_place": {"id": "ha_noi"}})
    assert r.status_code == 200
    assert captured["ban_do_sao"]["bo_ba"][2].startswith("Cung Mọc Cự Giải")
