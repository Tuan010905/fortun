"""Bản chạy trong trình duyệt phải trả đúng như API máy chủ, và không kéo theo thư viện ngoài."""
import json
import random
import subprocess
import sys
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from tuvi.ban_tinh import DUONG_DAN, goi
from tuvi.nhac import DAI, DAI_TIEU_DE
from tuvi.verify import EVENT_KINDS

HOM_NAY = date.today().isoformat()
NHO = [{"id": "1", "loai": "gio", "ten": "ông nội", "lich": "am", "ngay": 10, "thang": 5, "nam": 2026, "nhac": [0, 1, 3]},
       {"id": "2", "loai": "sinh_nhat", "ten": "Lan", "lich": "duong", "ngay": 29, "thang": 2, "nam": 1996, "nhac": [0, 1]},
       {"id": "3", "loai": "viec", "ten": "Nộp tiền nhà", "lich": "duong", "ngay": 31, "lap": "thang", "nhac": [0]}]


def _ho_so(r):
    return {"name": r.choice(["", "Nguyễn Thử", "Lê B"]), "gender": r.choice(["nam", "nu"]), "year": r.randint(1935, 2000), "month": r.randint(1, 12),
            "day": r.randint(1, 28), "hour": r.randint(0, 23), "minute": r.randint(0, 59), "calendar": r.choice(["duong", "am"]),
            "school": r.choice(["nam_phai", "thien_luong", "trung_chau"]),
            "context": r.choice([None, {"hon_nhan": "da_ket_hon", "quan_tam": ["tai_chinh"]}, {"cong_viec": "kinh_doanh", "muc_tieu": "mở quán"}])}


def _tra_loi(a, r):
    hoi = json.loads(goi("/api/verify/questions", json.dumps(a), HOM_NAY))["ok"]["questions"]
    return {q["id"]: str(r.choice([*(y["year"] for y in q["years"]), "nhu_nhau", "khong_nho"])) for q in hoi}


def test_khop_api():
    cl, r = TestClient(app), random.Random(7)
    for _ in range(6):
        a, b = _ho_so(r), _ho_so(r)
        ca = [("/api/chart", a), ("/api/year", {"birth": a, "year": 2027}), ("/api/year", {"birth": a, "year": a["year"] - 3}), ("/api/thang", {"birth": a, "year": 2028}), ("/api/thang", {"birth": a, "year": a["year"] - 3}),
              ("/api/days", {"birth": a, "year": 2027, "month": 3, "leap": False}), ("/api/days", {"birth": a, "year": 2027, "month": 3, "leap": True}),
              ("/api/hom-nay", {"birth": a, "day": "2027-02-09", "hour": 9}), ("/api/hom-nay", {"birth": a}), ("/api/kinh-dich", {"birth": a, "day": "2026-12-29"}), ("/api/kinh-dich", {"birth": a}),
              ("/api/hom-nay", {"birth": a, "day": "2027-03-09", "hour": 7, "nho": [{**NHO[0], "ten": " "}, {
                  "id": "g", "loai": "viec", "ten": "Gặp khách 9h–11h", "lich": "duong", "ngay": 9, "thang": 3, "nam": 2027, "lap": "mot_lan", "nhac": []}]}),
              ("/api/cat-toc", {"birth": a, "mode": "thuong", "start": "2027-01-05", "days": 30}),
              ("/api/hop-doi", {"a": a, "b": b, "kind": "tinh_cam"}), ("/api/hop-doi", {"a": a, "b": b, "kind": "lam_an"}),
              ("/api/chon-ngay", {"births": [a, b], "purpose": "ky_hop_dong", "start": "2027-01-05", "days": 30}),
              ("/api/than-so-hoc", {"birth": a, "year": 2027}), ("/api/ban-do-sao", {"birth": a, "place": {"id": r.choice(["ha_noi", "tp_hcm", "paris"])}}),
              ("/api/ban-do-sao", {"birth": a, "place": {"lat": 78.2, "lon": 15.6, "tz": "Europe/Oslo", "ten": "Bắc cực"}, "house_system": r.choice(["placidus", "whole", "equal"])}),
              ("/api/ban-do-sao", {"birth": a, "place": {"lat": 10, "lon": 106, "tz": "../etc"}}), ("/api/ban-do-sao", {"birth": a, "place": {}}),
              ("/api/lich", {"birth": a, "year": 2028, "month": 6, "nho": NHO}), ("/api/lich", {"birth": a, "year": a["year"], "month": a["month"]}),
              ("/api/ngay-nho", {"nho": NHO}), ("/api/ngay-nho", {"nho": [{**NHO[0], "ten": " "}]}), ("/api/ngay-nho", {"nho": [{**NHO[1], "ngay": 31}]}),
              ("/api/tet", {"birth": a, "day": "2027-01-05", "hour": 9}), ("/api/tet", {"birth": a}), ("/api/tet", {"birth": {**a, "year": 2090}}),
              ("/api/xong-dat", {"chu": a, "nha": [a, b]}), ("/api/xong-dat", {"nam": 1990}), ("/api/xong-dat", {"nam": 2050}), ("/api/xong-dat", {}),
              ("/api/doi-ngay", {"lich": "duong", "ngay": 3, "thang": 8, "nam": 2025}), ("/api/doi-ngay", {"lich": "am", "ngay": 30, "thang": 2, "nam": 2026}),
              ("/api/verify/questions", a), ("/api/verify/score", {"birth": a, "answers": _tra_loi(a, r)}),
              ("/api/rectify", {"birth": a, "buoi": r.choice([None, "sang", "toi"]), "events": [{"year": a["year"] + 20 + i, "kind": k} for i, k in enumerate(r.choice([list(EVENT_KINDS)[:5], ["cuoi_hoi", "khong_co"]]))]})]
        for path, body in ca:
            http = cl.post(path, json=body)
            web = json.loads(goi(path, json.dumps(body), HOM_NAY))
            if http.status_code == 200:
                assert web.get("ok") == http.json(), path
            else:
                assert http.status_code == 400 and web.get("loi") == http.json()["detail"], (path, http.text, web)
    for path in ("/api/thuat-ngu", "/api/tarot/cards", "/api/ban-do-sao/noi-sinh"):
        assert json.loads(goi(path, "", HOM_NAY))["ok"] == cl.get(path).json(), path
    m = json.loads(goi("/api/meta", "", HOM_NAY))["ok"]
    bo_ai = lambda d: {k: v for k, v in d.items() if not k.startswith("ai_")}
    assert bo_ai(m) == bo_ai(cl.get("/api/meta").json())


def test_bao_loi():
    xau = {"gender": "nam", "year": 1990, "month": 2, "day": 31, "hour": 8}
    assert "không hợp lệ" in json.loads(goi("/api/chart", json.dumps(xau), HOM_NAY))["loi"]
    assert "loi" in json.loads(goi("/api/chart", json.dumps({**xau, "year": 1500}), HOM_NAY))
    assert "loi" in json.loads(goi("/api/ai/chat", "{}", HOM_NAY))
    assert not any("ai/" in p for p in DUONG_DAN)


def test_khong_keo_thu_vien_ngoai():
    ma = ("import sys, tuvi.ban_tinh; "
          "print([m for m in ('yaml','fastapi','pydantic','numpy','skyfield','httpx','tuvi.ai') if m in sys.modules])")
    out = subprocess.run([sys.executable, "-c", ma], cwd=Path(__file__).parent.parent, capture_output=True, text=True)
    assert out.stdout.strip() == "[]", out.stdout + out.stderr


def test_goi_da_dong_du_tep(tmp_path):
    """Chạy trên đúng gói sẽ đưa lên mạng (đã bỏ bớt tệp), so với kết quả của mã đầy đủ."""
    import importlib.util
    import io
    import zipfile
    f = Path(__file__).parents[2] / "scripts" / "dung_ban_tinh.py"
    spec = importlib.util.spec_from_file_location("dung_ban_tinh", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for goi_nen in (m.goi_tuvi(), m.goi_sao()):
        zipfile.ZipFile(io.BytesIO(goi_nen)).extractall(tmp_path)
    r = random.Random(3)
    a, b = _ho_so(r), _ho_so(r)
    viec = [["/api/meta", {}], ["/api/thuat-ngu", {}], ["/api/chart", a], ["/api/year", {"birth": a, "year": 2027}],
            ["/api/days", {"birth": a, "year": 2027, "month": 3}], ["/api/hom-nay", {"birth": a, "day": "2027-02-09", "hour": 9}],
            ["/api/cat-toc", {"birth": a, "start": "2027-01-05", "days": 30}], ["/api/hop-doi", {"a": a, "b": b, "kind": "lam_an"}],
            ["/api/chon-ngay", {"births": [a], "purpose": "ky_hop_dong", "start": "2027-01-05", "days": 30}], ["/api/verify/questions", a],
            ["/api/than-so-hoc", {"birth": a}], ["/api/tarot/cards", {}], ["/api/ban-do-sao/noi-sinh", {}],
            ["/api/tarot/doc", {"spread": "ba_la", "question": "Thử", "cards": [{"id": f"m{i:02}", "reversed": i == 1} for i in range(3)]}],
            *[["/api/ban-do-sao", {"birth": {**a, "year": n}, "place": {"id": p}}] for n in (1943, 1965, 1990) for p in ("ha_noi", "tp_hcm", "paris", "new_york")],
            ["/api/rectify", {"birth": a, "events": [{"year": a["year"] + 25, "kind": k} for k in list(EVENT_KINDS)[:2]]}]]
    ma = ("import sys, json; from tuvi.ban_tinh import goi\n"
          "for p, b in json.load(sys.stdin): print(goi(p, json.dumps(b), sys.argv[1]))")
    out = subprocess.run([sys.executable, "-c", ma, HOM_NAY], cwd=tmp_path, input=json.dumps(viec), capture_output=True, text=True,
                         env={"PYTHONTZPATH": "", "PATH": "/usr/bin"})      # như trình duyệt: không có múi giờ của hệ điều hành
    assert out.returncode == 0, out.stderr[-800:]
    for (p, body), dong in zip(viec, out.stdout.splitlines(), strict=True):
        assert json.loads(dong) == json.loads(goi(p, json.dumps(body), HOM_NAY)), p


def test_nhac_rieng_tung_la_so():
    """Lời nhắc tính sẵn: đủ ngày, vừa khung thông báo, nói đúng việc của mục Hôm nay, mỗi người một khác."""
    from datetime import timedelta
    r = random.Random(11)
    a = {**_ho_so(r), "name": "Nguyễn Văn An"}
    ra = json.loads(goi("/api/nhac", json.dumps({"birth": a, "days": 60}), "2026-12-25"))["ok"]["ngay"]
    rb = json.loads(goi("/api/nhac", json.dumps({"birth": {**_ho_so(r), "name": ""}, "days": 60}), "2026-12-25"))["ok"]["ngay"]
    assert list(ra) == [(date(2026, 12, 25) + timedelta(i)).isoformat() for i in range(60)]
    dau = ("T2", "T3", "T4", "T5", "T6", "T7", "CN", "Giao thừa", "Mùng ")
    assert all(n["title"].startswith(("An, ", *dau)) and len(n["title"]) <= DAI_TIEU_DE and len(n["body"]) <= DAI for n in ra.values())
    assert sum(n["title"].startswith("An, ") for n in ra.values()) >= 20 and all(n["title"].startswith(dau) for n in rb.values())
    for ngay in list(ra)[::9]:
        hn = json.loads(goi("/api/hom-nay", json.dumps({"birth": a, "day": ngay}), "2026-12-25"))["ok"]
        if ": hợp " in ra[ngay]["title"]:
            assert any(x["goi"] in ra[ngay]["title"] for x in hn["viec"]["nen"])
        assert "Vận riêng" not in ra[ngay]["body"] or f"Vận riêng {hn['score']}/100" in ra[ngay]["body"]
    assert ra["2027-01-08"]["body"].startswith("Sang tháng 12 âm, cả tháng: ")
    assert sum(ra[k]["body"] == rb[k]["body"] for k in ra) <= 6


def test_tarot():
    a = json.loads(goi("/api/tarot/draw", json.dumps({"spread": "celtic", "question": "Thử", "reversals": True}), HOM_NAY))["ok"]
    la = [{"id": p["card"]["id"], "reversed": p["card"]["nguoc_la"]} for p in a["positions"]]
    assert len({x["id"] for x in la}) == 10
    assert json.loads(goi("/api/tarot/doc", json.dumps({"spread": "celtic", "question": "Thử", "cards": la}), HOM_NAY))["ok"] == a
    assert "loi" in json.loads(goi("/api/tarot/draw", json.dumps({"spread": "ba_la", "picks": [1, 1, 1]}), HOM_NAY))
    assert "loi" in json.loads(goi("/api/tarot/doc", json.dumps({"spread": "khong_co", "cards": la}), HOM_NAY))
