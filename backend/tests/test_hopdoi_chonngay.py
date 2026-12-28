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


def test_hop_doi_luon_ra_mot_ket_qua():
    """Cùng một cặp phải ra cùng điểm, cùng câu ở mọi lần mở app (bản trước lệch tới 12 điểm vì lấy phần tử đầu của một tập không thứ tự)."""
    import os
    import subprocess
    import sys
    ma = ("import random, hashlib, json\nfrom tuvi.chart import Chart, ChartInput\nfrom tuvi.hopdoi import compatibility\n"
          "r = random.Random(9); c = lambda: Chart(ChartInput('x', r.choice(('nam','nu')), r.randint(1955,2005), r.randint(1,12), r.randint(1,28), hour=r.randrange(24)))\n"
          "print(hashlib.md5(json.dumps([compatibility(c(), c(), k, 2027) for _ in range(12) for k in ('tinh_cam','lam_an')], ensure_ascii=False).encode()).hexdigest())")
    chay = [subprocess.Popen([sys.executable, "-c", ma], stdout=subprocess.PIPE, env={**os.environ, "PYTHONHASHSEED": str(h)}) for h in (0, 1, 2)]
    ra = [p.communicate()[0] for p in chay]
    assert ra[0] and ra[0] == ra[1] == ra[2]


def test_hop_doi_noi_dung_chuyen_cua_cung():
    """Mỗi cung một chuyện riêng (con cái không gộp với cha mẹ), làm ăn không nói chuyện yêu, và lời khuyên khớp các mục khác."""
    from tuvi.constants import CUNG
    from tuvi.interpret import kb
    from tuvi.saohan import sao_han_year
    from tuvi.vannam import van_nam
    k = kb()["hop_doi"]
    for nhom in ("loc", "ky", "quyen", "vi_tri"):
        assert set(k[nhom]) == set(CUNG) and all(len(v) == 2 for v in k[nhom].values())
    for t in [v[1] for n in ("loc", "ky") for v in k[n].values()] + [v[1][1] for v in k["vi_tri"].values()]:
        assert not any(x in t for x in ("yêu", "vợ", "chồng", "hẹn hò", "cha mẹ")), t
    r = random.Random(12)
    for i in range(14):
        a, b = _rand(r), _rand(r)
        res = compatibility(a, b, ("tinh_cam", "lam_an")[i % 2], 2027)
        chu = " ".join(p["text"] for s in res["sections"] for p in s["paragraphs"]) + " ".join(res["advice"])
        assert not any(x in chu for x in ("cha mẹ, anh em, con cái", "hình mẫu", "tôn trọng không gian", "sinh con trong năm", "{", "None"))
        for y in res["years"][:2]:                                  # điểm từng năm đúng bằng điểm mảng ấy ở Vận năm
            for c, d in ((a, y["a"]), (b, y["b"])):
                mang = {g["key"]: g["score"] for g in van_nam(c, y["year"])["mang"]}
                assert mang["tinh_cam" if i % 2 == 0 else "tien"] == d
        tot = max(res["years"], key=lambda y: y["both"])
        if any("thuận nhất cho cả hai" in x for x in res["advice"]):        # «thuận cho cả hai» thì không ai được dưới mức cần giữ
            assert min(tot["a"], tot["b"]) >= 45
        kl = [x for x in res["advice"] if "Kim Lâu" in x]
        assert bool(kl) == (i % 2 == 0 and a.is_male != b.is_male)
        if kl:
            nam = max(res["years"], key=lambda y: y["both"])["year"]
            assert ("không phạm" in kl[0]) == (not sao_han_year(a if not a.is_male else b, nam)["kim_lau"]["pham"])


def test_hop_doi_giu_chu_hoa_cua_ten():
    """Tên đủ họ («Nguyễn Minh») đứng sau dấu hai chấm không bị viết thường."""
    r = random.Random(11)
    ngay = lambda: (r.randint(1960, 2004), r.randint(1, 12), r.randint(1, 28))
    dau_cau = 0
    for i in range(40):
        a = Chart(ChartInput("Nguyễn Minh", "nam", *ngay(), hour=r.randrange(24)))
        b = Chart(ChartInput("Trần Lan", "nu", *ngay(), hour=r.randrange(24)))
        chu = " ".join(compatibility(a, b, ("tinh_cam", "lam_an")[i % 2], 2027)["advice"])
        assert "nguyễn Minh" not in chu and "trần Lan" not in chu, chu
        dau_cau += ": Nguyễn Minh" in chu or ": Trần Lan" in chu
    assert dau_cau > 10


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
