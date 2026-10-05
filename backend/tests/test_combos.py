import random

from fastapi.testclient import TestClient

from api.main import app
from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.constants import CUNG
from tuvi.interpret import kb
from tuvi.narrative import detailed_reading
from tuvi.stars import CHINH_TINH, STAR_INFO

KEYS = {"id", "cung", "chinh", "sang", "co", "co_bat_ky", "chieu", "chieu_bat_ky", "it_nhat", "khong", "sao_hoa",
        "vcd", "tuan_triet", "gioi", "luan", "tone", "muc_do", "boi_canh", "bo_qua_neu"}


def test_rule_file_is_valid():
    """Bảo vệ khi chuyên gia sửa file YAML: tên sao, tên cung, khóa điều kiện đều phải hợp lệ."""
    rules = kb()["to_hop_sau"]
    ids = [r["id"] for r in rules]
    assert len(ids) == len(set(ids)), "trùng id luật"
    for r in rules:
        assert set(r) <= KEYS, f"{r['id']}: khóa lạ {set(r) - KEYS}"
        assert r["cung"] and all(c in CUNG for c in r["cung"]), r["id"]
        assert all(s in CHINH_TINH for s in r.get("chinh", [])), r["id"]
        stars = r.get("co", []) + r.get("co_bat_ky", []) + r.get("chieu", []) + r.get("chieu_bat_ky", []) + \
            r.get("khong", []) + (r["it_nhat"][1] if "it_nhat" in r else [])
        for s in stars:
            assert s == "__THAN__" or s in STAR_INFO, f"{r['id']}: sao không tồn tại '{s}'"
        for spec in r.get("sao_hoa", []):
            star, hoa = spec.split(":")
            assert star in STAR_INFO and hoa in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"), r["id"]
        assert r.get("sang") in (None, "tot", "xau") and r.get("tone", 0) in (-1, 0, 1), r["id"]
        assert set(r.get("bo_qua_neu", [])) <= set(ids), r["id"]


def test_rules_fire_on_most_charts():
    r = random.Random(9)
    fired = 0
    for _ in range(200):
        c = Chart(ChartInput("x", r.choice(["nam", "nu"]), r.randint(1940, 2010), r.randint(1, 12),
                             r.randint(1, 28), hour=r.randint(0, 23)))
        d = detailed_reading(c, 2026)
        fired += any(s["key"] == "to_hop" for p in d["palaces"] for s in p["sections"])
    assert fired >= 190


def test_context_changes_reading():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    plain = detailed_reading(c, 2026)
    ctx = detailed_reading(c, 2026, Context.from_dict({"hon_nhan": "doc_than", "cong_viec": "kinh_doanh",
                                                       "quan_tam": ["tai_chinh"]}))
    assert plain["personal"] and len(ctx["personal"]) > len(plain["personal"])
    phu = next(p for p in ctx["palaces"] if p["cung"] == "Phu Thê")
    assert any(s["key"] == "boi_canh" for s in phu["sections"])
    assert any("độc thân" in x["text"] for s in phu["sections"] for x in s["paragraphs"])


def test_context_saved_with_profile_and_validated():
    c = TestClient(app)
    b = {"gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8,
         "context": {"hon_nhan": "da_ket_hon", "quan_tam": ["tinh_cam"]}}
    assert c.post("/api/chart", json=b).status_code == 200
    bad = {**b, "context": {"hon_nhan": "xyz"}}
    assert c.post("/api/chart", json=bad).status_code == 422
