"""Tarot: bộ bài đầy đủ, dữ liệu khớp nguyên văn Waite 1910, xáo bài công bằng, luật lặp lại của Waite."""
import random
from collections import Counter
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from tuvi.interpret import kb
from tuvi.tarot import DECK, card, reading, shuffle_and_pick, spreads

IMG = Path(__file__).resolve().parents[2] / "web" / "public" / "tarot"


def test_full_deck_and_data():
    assert len(DECK) == 78 == len(set(DECK))
    k = kb()
    assert set(k["tarot_la"]) == set(k["tarot_waite"]) == set(DECK)
    for cid in DECK:
        c = card(cid)
        assert c["ten_vi"] and c["xuoi"] and c["nguoc"] and c["khuyen"] and c["waite"]["xuoi_en"]
        assert (IMG / f"{cid}.jpg").exists(), cid
    # Thứ tự Waite: VIII = Sức Mạnh, XI = Công Lý
    assert card("m08")["ten_vi"] == "Sức Mạnh" and card("m11")["ten_vi"] == "Công Lý"
    assert card("c12")["ten"] == "Knight of Cups" and card("p14")["ten"] == "King of Pentacles"


def test_waite_verbatim_spot_checks():
    w = kb()["tarot_waite"]
    assert w["m17"]["xuoi"].startswith("Loss, theft, privation, abandonment")
    assert w["m16"]["xuoi"].startswith("Misery, distress") and "ruin" in w["m16"]["xuoi"]
    assert w["m19"]["nguoc"] == "The same in a lesser sense."
    assert w["c02"]["nguoc"] in ("", None)          # Waite không ghi nghĩa ngược Two of Cups
    assert w["w01"]["xuoi"].startswith("Creation, invention, enterprise")
    assert w["s03"]["hinh"] == "Three swords piercing a heart; cloud and rain behind."
    assert card("c02")["waite"]["nguoc"] is None


def test_spreads():
    sp = spreads()
    assert [sp[k]["so_la"] for k in ("mot_la", "ba_la", "lua_chon", "celtic")] == [1, 3, 3, 10]
    assert sp["celtic"]["vi_tri"][0]["en"] == "This covers him"
    assert sp["celtic"]["vi_tri"][9]["ten"] == "10. Kết quả"


def test_shuffle_is_fair_and_unique():
    rng = random.Random(12345)
    first, rev = Counter(), 0
    n = 39000
    for _ in range(n):
        picks = shuffle_and_pick(3, None, True, rng)
        assert len({c for c, _ in picks}) == 3
        first[picks[0][0]] += 1
        rev += picks[0][1]
    exp = n / 78
    assert len(first) == 78 and all(abs(v - exp) < 5 * exp ** 0.5 for v in first.values())
    assert abs(rev / n - 0.5) < 0.02
    assert all(not r for _, r in shuffle_and_pick(10, None, False, rng))


def test_user_picks_validation():
    assert len(shuffle_and_pick(3, [0, 40, 77])) == 3
    for bad in ([1, 1, 2], [0, 1], [0, 1, 78]):
        with pytest.raises(ValueError):
            shuffle_and_pick(3, bad)


def test_reading_and_waite_recurrence():
    r = reading("ba_la", [("w14", False), ("c14", False), ("s14", False)], "Việc làm ăn")
    assert [p["vi_tri"] for p in r["positions"]] == ["Quá khứ", "Hiện tại", "Sắp tới"]
    assert r["lap_lai"] == [{"bac": "Vua", "so_la": 3, "chieu": "xuôi", "y": "sự hội ý", "en": "consultation"}]
    r2 = reading("ba_la", [("w01", True), ("c01", True), ("m00", False)])
    assert r2["lap_lai"][0]["en"] == "enemies"         # 2 Át ngược
    assert any("hoàng gia" in t for t in r["tong_the"])
    with pytest.raises(ValueError):
        reading("ba_la", [("w14", False), ("w14", True), ("m00", False)])


def test_api():
    cl = TestClient(app)
    j = cl.get("/api/tarot/cards").json()
    assert len(j["cards"]) == 78 and "celtic" in j["spreads"]
    d = cl.post("/api/tarot/draw", json={"spread": "celtic", "question": "Công việc", "picks": list(range(10))}).json()
    assert len(d["positions"]) == 10 and d["cau_hoi"] == "Công việc"
    assert cl.post("/api/tarot/draw", json={"spread": "ba_la", "picks": [1, 1, 2]}).status_code == 400
    assert cl.post("/api/tarot/ai", json={"spread": "mot_la", "cards": [{"id": "x99"}]}).status_code == 422


def test_plain_language_reading():
    from tuvi.interpret import kb
    assert set(kb()["tarot_de_hieu"]) == set(DECK)
    r = reading("ba_la", [("s08", False), ("c08", False), ("m19", True)], "Có nên đổi việc?")
    assert r["positions"][2]["vi_tri"] == "Sắp tới" and r["positions"][2]["vi_tri_sach"] == "Tương lai gần"
    assert r["positions"][0]["cau"].startswith("Điều đã qua và còn ảnh hưởng tới bạn là cảm giác bị mắc kẹt")
    assert r["tom_tat"].startswith("Với câu hỏi «Có nên đổi việc?»") and r["nguoc_giai_thich"]
    for key, n in (("mot_la", 1), ("lua_chon", 3), ("celtic", 10)):
        rr = reading(key, [(c, i % 2 == 1) for i, c in enumerate(DECK[:n])])
        assert rr["tom_tat"] and all("{" not in p["cau"] for p in rr["positions"])


def test_loi_khuyen_theo_chieu_la():
    """Lá ra ngược phải có lời khuyên riêng: trước đây «kiệt sức, bị áp đảo» vẫn khuyên «bạn đang có lợi thế»."""
    from tuvi.interpret import kb
    from tuvi.tarot import DECK, card, reading
    k = kb()["tarot_khuyen"]
    assert set(k) == set(DECK) and len({t for v in k.values() for t in v}) == 156
    cham_ngon = ("quả nào", "đôi chân", "tiếng gọi", "vòng quay", "mảnh đất")
    for cid in DECK:
        x, n = card(cid), card(cid, True)
        assert (x["khuyen"], n["khuyen"]) == tuple(k[cid]) and x["khuyen"] != n["khuyen"]
        for t in k[cid]:
            assert t[0].isupper() and t.endswith(".") and 25 <= len(t) <= 110 and not any(c in t for c in cham_ngon), (cid, t)
    r = reading("lua_chon", [("w07", True), ("m00", False), ("p10", True)], "")
    assert k["p10"][1] in r["tom_tat"] and k["p10"][0] not in r["tom_tat"]


def test_sac_thai_va_luat_la_can():
    """Waite III §7: lá tốt ở vị trí «cản» là cản nhẹ; lá 9 là mong hoặc sợ thì phải nói rõ cái nào."""
    from tuvi.interpret import kb
    st = kb()["tarot"]["sac_thai"]
    ma = {c + r for c in DECK for r in ("", "r")}
    assert not set(st["thuan"]) & set(st["giua"]) and set(st["thuan"]) | set(st["giua"]) <= ma
    can = lambda c, r: reading("lua_chon", [("p07", False), (c, r), ("m09", False)])["positions"][1]["cau"]
    assert "không nặng" in can("m19", False) and can("m16", False).startswith("Điều đang cản") and can("m12", False).startswith("Chỗ vướng")
    la = [(c, False) for c in ("m02", "p07", "m09", "m12", "m13", "m20", "w02", "w07")]
    for c, r, dau in (("m19", False, "Điều bạn mong"), ("s09", False, "Điều bạn sợ"), ("s04", False, "Điều bạn vừa mong vừa ngại")):
        assert reading("celtic", la + [(c, r), ("c06", False)])["positions"][8]["cau"].startswith(dau)


def test_loi_khuyen_cho_dieu_sap_toi():
    """Lá sắp tới là Tòa Tháp mà chỉ khuyên theo lá hiện tại thì vô ích."""
    from tuvi.interpret import kb
    k = kb()["tarot_khuyen"]
    r = reading("ba_la", [("m05", True), ("w06", False), ("m16", False)], "Có nên đầu tư lớn không?")
    assert k["w06"][0] in r["tom_tat"] and k["m16"][0] in r["tom_tat"] and "đừng đẩy nhanh" in r["tom_tat"]
    assert (r["nghieng"]["ten"], r["nghieng"]["vi"]) == ("Khó", "theo lá Tòa Tháp") and "bác sĩ" in r["luu_y"]
    assert reading("ba_la", [("m05", True), ("w06", False), ("m19", False)], "Có nên đổi việc?")["luu_y"] is None
    for kieu, n in (("mot_la", 1), ("ba_la", 3), ("lua_chon", 3), ("celtic", 10)):
        for i in range(0, 70, 7):
            t = reading(kieu, [(c, (i + j) % 3 == 0) for j, c in enumerate(DECK[i:i + n])])["tom_tat"] if i + n <= 78 else "."
            assert "  " not in t and ".." not in t and "{" not in t, t

