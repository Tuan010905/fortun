"""Bản đồ sao: đối chiếu NASA JPL Horizons, múi giờ lịch sử Việt Nam, phẩm chất Ptolemy, API."""
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from api.main import app
from tuvi.bandosao import mc_asc, placidus, ramc, tz_offset
from tuvi.bandosao_luan import dignity, natal, places
from tuvi.interpret import kb
from tuvi.saobang import do_nghieng, kinh_do, ngay_tt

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
    for d, key, ref in HORIZONS:
        lon = kinh_do(key, ngay_tt(datetime.fromisoformat(d).replace(tzinfo=timezone.utc)))
        assert abs((lon - ref + 180) % 360 - 180) * 3600 < 2, (d, key, lon, ref)


def test_ascendant_is_on_eastern_horizon():
    """Kiểm độc lập: điểm hoàng đạo ở Cung Mọc phải có độ cao 0° và ở phía đông; MC có góc giờ 0."""
    import math
    for (y, m, d, h, lat, lon) in [(1990, 5, 15, 1, 21.03, 105.85), (2001, 12, 1, 14, 10.78, 106.70),
                                   (1975, 3, 3, 22, 48.86, 2.35), (2020, 7, 7, 7, -33.87, 151.21)]:
        t = ngay_tt(datetime(y, m, d, h, tzinfo=timezone.utc))
        eps, rm = do_nghieng(t), ramc(t, lon)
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
    # chưa chọn nơi sinh: không được đoán Cung Mọc theo Hà Nội
    captured.clear()
    assert TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "Cung Mọc của tôi nói gì?"}).status_code == 200
    ba = captured["ban_do_sao"]["bo_ba"]
    assert len(ba) == 3 and "chưa chọn nơi sinh" in ba[2] and not any(x.startswith("Cung Mọc") for x in ba)


def test_goc_chieu_noi_rieng_tung_cap():
    """Mỗi cặp hành tinh có câu riêng, không còn một khuôn cho mọi góc; góc của cả lứa sinh cùng thời xếp sau và nói rõ là chung."""
    import random
    from datetime import timedelta

    from tuvi.bandosao_luan import LON, loi_goc
    r, khuon = random.Random(3), ("tài năng sẵn có", "thành động lực lớn", "năng lượng tập trung")
    for _ in range(60):
        n = natal(datetime(1950, 1, 1) + timedelta(minutes=r.randrange(60 * 525960)), r.uniform(9, 23), r.uniform(103, 109), "Asia/Ho_Chi_Minh")
        rieng = [a["y"] for a in n["aspects"] if a["nhom"] == "rieng"]
        assert rieng and len(rieng) == len(set(rieng))                            # không câu nào lặp trong một lá
        assert not [t for t in rieng + n["overview"] if any(k in t for k in khuon)]
        thu = [("rieng", "cham", "the_he").index(a["nhom"]) for a in n["aspects"]]
        assert thu == sorted(thu)
        assert all((a["a"] in LON and a["b"] in LON) == (a["nhom"] == "the_he") for a in n["aspects"])
    # mọi cặp có thể gặp đều có câu, kể cả cặp hiếm
    hanh_tinh = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
    khong_the = {("sun", "mercury"), ("sun", "venus")}                            # Thủy, Kim không bao giờ xa Mặt Trời tới 60°
    for i, x in enumerate(hanh_tinh):
        for y in hanh_tinh[i + 1:] + ["asc", "mc", "node"]:
            loai = ["hop"] if (x, y) in khong_the else ["hop", "luc_hop"] if (x, y) == ("mercury", "venus") else \
                ["hop", "doi"] if y == "node" else ["hop", "luc_hop", "vuong", "tam_hop", "doi"]
            for k in loai:
                t, _nhom = loi_goc({"a": x, "b": y, "loai": k})
                assert t[0].isupper() and t.endswith(".") and ".." not in t, (x, y, k, t)


def test_loi_cung_nha_noi_viec_cu_the():
    """12 cung, 12 nhà mỗi sao một câu riêng, không còn câu hiểu sao cũng được."""
    k = kb()
    cu = ("Bài học về", "huyển hóa", "ổi mới về", "ý tưởng về", "tỏa sáng", "ăng lượng", "Phát triển nhờ", "Bài học")
    for ten in ("bando_sao_cung", "bando_sao_nha"):
        for sao, ds in k[ten].items():
            if sao == "the_he":
                continue
            assert len(ds) == 12 and len({str(x) for x in ds}) == 12, (ten, sao)
            assert not [x for x in ds for t in cu if t in str(x)], (ten, sao)
            if sao != "node":
                assert all(x.startswith(("Bạn", "Người", "Nhà", "Tiền", "Trong", "Cơ hội", "Đây", "Chuyện", "Dễ", "Nghề", "Chỗ", "Tâm", "Vui", "Mẹ", "Việc",
                                         "Đồng", "Tình", "Cấp", "Lúc", "Ý", "Lời", "Một", "Có", "Vài")) and x.count(".") >= 2 for x in ds), (ten, sao)


def test_nhom_bang_diem_thi_noi_du():
    """Hai nguyên tố cùng cao nhất thì phải kể cả hai (trước đây chỉ kể nhóm đứng trước)."""
    bang = 0
    for i in range(60):
        r = natal(datetime(1980 + i % 30, 1 + i % 12, 1 + i % 27, (i * 7) % 24, 0), 21.03, 105.85, "Asia/Ho_Chi_Minh")
        for ds in (r["elements"], r["modes"]):
            cao = [x["ten"] for x in ds if x["diem"] == max(y["diem"] for y in ds)]
            cau = [o for o in r["overview"] if "ổi trội" in o and all(t in o.split(":")[0] for t in cao)]
            assert len(cau) == 1, (cao, r["overview"])
            bang += len(cao) > 1
        assert not any(t in p["vi"] for p in r["planets"] for t in ("thiên Vương", "hải Vương", "diêm Vương"))
    assert bang > 5


def test_cum_hanh_tinh_co_it_nhat_hai_sao_rieng():
    """Thiên Vương, Hải Vương, Diêm Vương đi chậm: cụm chỉ có một sao riêng thì cả lứa tuổi đều gần như thế."""
    import random
    from tuvi import bandosao_luan as bl
    from tuvi.chart import Chart, ChartInput
    r, dem = random.Random(4), 0
    for _ in range(60):
        x = Chart(ChartInput("A", "nam", r.randint(1965, 2008), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))
        for t in bl.natal_tai(x.solar, x.inp.hour, 0, {"id": "ha_noi"}, "placidus")["overview"]:
            if "hành tinh tụ ở" in t:
                dem += 1
                assert len([s for s in t.split("(")[1].split(")")[0].split(", ") if s not in ("Sao Thiên Vương", "Sao Hải Vương", "Sao Diêm Vương")]) >= 2, t
    assert dem > 20

