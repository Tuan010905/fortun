"""Hỏi AI đúng trọng tâm: nhận diện chủ đề, gói căn cứ chọn lọc, nhận định sơ bộ, tự kiểm tên sao."""
import json
from datetime import date

from fastapi.testclient import TestClient

from api.main import app
from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.hoidap import build_pack, check_answer, detect

C = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))


def test_detect_topics_and_accent_traps():
    assert detect("Năm nay tôi có nên nghỉ việc để ra kinh doanh riêng không?")["topics"] == ["kinh_doanh", "su_nghiep"]
    assert detect("Khi nào tôi lấy vợ?")["topics"] == ["tinh_duyen"] and detect("Khi nào tôi lấy vợ?")["thoi_diem"]
    assert detect("Bao giờ tôi mua được nhà?")["topics"] == ["nha_cua"]
    assert detect("Bỏ việc lúc này có ổn không?")["topics"] == ["su_nghiep"]
    # bẫy bỏ dấu: «cuối năm» không phải «cưới», «đầu tư» không phải «đau», «thì» không phải «thi»
    assert "tinh_duyen" not in detect("Cuối năm có nên đầu tư vàng không?")["topics"]
    assert "suc_khoe" not in detect("Cuối năm có nên đầu tư vàng không?")["topics"]
    assert "hoc_tap" not in detect("Nếu vậy thì tôi nên làm gì với công việc?")["topics"]
    assert detect("Năm nay tôi gặp sao gì, có phạm Tam Tai không?")["he_khac"] == ["sao_han"]
    assert detect("Còn tháng nào tốt nữa?", "Có nên đổi việc không?")["topics"] == ["su_nghiep"]   # câu hỏi tiếp nối


def test_pack_is_focused_and_smaller():
    r = build_pack(C, Context.from_dict(None), "Năm nay tôi có nên nghỉ việc để ra kinh doanh riêng không?",
                   2026, date(2026, 10, 8))
    p = r["pack"]
    assert [x["cung"] for x in p["cung_chinh"]] == ["Tài Bạch", "Quan Lộc"]
    assert {x["cung"] for x in p["tam_phuong_tu_chinh"]} == {"Mệnh", "Phúc Đức", "Phu Thê"}   # tam phương tứ chính
    assert set(p["van_nam"]["diem_linh_vuc_duoc_hoi"]) == {"Tài lộc", "Công danh"}
    assert len(p["12_thang_toi"]) == 12 and all("năm" in m["thang"] and m["tu_ngay"] for m in p["12_thang_toi"])
    assert r["verdict"]["ket_luan"].split(" —")[0] in ("NÊN", "CHƯA NÊN VỘI", "CÓ THỂ, NẾU CÓ ĐIỀU KIỆN")
    assert "sao_han_dan_gian" not in p and "ban_do_sao" not in p          # không lan sang hệ khác
    assert len(json.dumps(p, ensure_ascii=False)) < 16000                  # trước đây ~24 000 ký tự
    q = build_pack(C, Context.from_dict(None), "Tôi hợp làm nghề gì?", 2026, date(2026, 10, 8))
    assert q["verdict"]["ket_luan"].startswith("ĐÁNH GIÁ")
    h = build_pack(C, Context.from_dict(None), "Năm nay có nên xây nhà không?", 2026, date(2026, 10, 8),
                   extra={"sao_han_nam_nay": {"sao": "Thổ Tú"}})
    assert h["pack"]["sao_han_dan_gian"] == {"sao": "Thổ Tú"}             # làm nhà → xét Kim Lâu/Hoang Ốc/Tam Tai


def test_check_answer_flags_wrong_palace():
    where = {st.name: p.name for p in C.palaces for st in p.stars}
    star = "Thiên Phủ"
    right = where[star]
    wrong = next(c for c in ("Mệnh", "Quan Lộc", "Tài Bạch", "Phu Thê") if c != right)
    assert check_answer(f"Vì {star} tại {right} nên…", C, 2026) is None
    w = check_answer(f"Vì {star} tại cung {wrong} nên…", C, 2026)
    assert w and f"thực tế ở {right}" in w
    luu = {}
    from tuvi.forecast import year_forecast
    for s in year_forecast(C, 2026)["luu_stars"]:
        luu[s["base"]] = C.palaces[s["pos"]].name
    real = luu["Đà La"]
    bad = next(c for c in ("Điền Trạch", "Tật Ách", "Mệnh") if c != real)
    assert check_answer(f"Lưu Đà La vào cung {real} gây chậm trễ.", C, 2026) is None
    assert "lưu Đà La" in check_answer(f"Lưu Đà La vào cung {bad} gây chậm trễ.", C, 2026)


def test_chat_endpoint_uses_focused_pack(monkeypatch):
    import api.main as m
    seen = {}

    async def fake_answer(pack, history, message):
        seen.update(pack)
        yield "ok"
    monkeypatch.setattr(m.ai, "enabled", lambda: True)
    monkeypatch.setattr(m.ai, "stream_answer", fake_answer)
    b = {"name": "A", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    r = TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "Khi nào tôi nên đổi việc?"})
    assert r.status_code == 200 and seen["nhan_dinh_so_bo_cua_he_thong"]["thang_thuan_nhat"]
    r2 = TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "Hôm nay tôi nên làm gì?"})
    assert seen["hom_nay"]["diem"] >= 0


def test_check_answer_reverse_pattern_and_pack_allowance():
    where = {}
    for p in C.palaces:
        for st in p.stars:
            where.setdefault(st.name, set()).add(p.name)
    star = "Thiên Đồng"
    right = sorted(where[star])[0]
    wrong = next(c for c in ("Mệnh", "Quan Lộc", "Tài Bạch", "Phu Thê") if c not in where[star])
    assert check_answer(f"Cung {right} có {star} nên…", C, 2026) is None
    assert f"{star} ở {wrong}" in check_answer(f"Cung {wrong} có {star} hãm địa nên…", C, 2026)
    pack = {"12_thang_toi": [{"tin_hieu": [f"− {star} tại {wrong}"]}]}           # có trong gói (sao lưu tháng)
    assert check_answer(f"Cung {wrong} có {star} nên…", C, 2026, pack) is None


def test_timing_questions_answer_by_year_and_respect_context():
    r = build_pack(C, Context.from_dict({"hon_nhan": "doc_than"}), "Khi nào tôi lấy vợ?", 2026, date(2026, 10, 8))
    t = r["verdict"]["tra_loi_thoi_diem"]
    assert "NĂM" in t and "2026" in t
    tranh = [x for m in r["pack"]["12_thang_toi"] for x in m["tranh"] + m["nen"]]
    assert not any("chia tay" in x.lower() or "gia đình đôi bên" in x.lower() for x in tranh)
    assert "tra_loi_thoi_diem" not in build_pack(C, Context.from_dict(None), "Có nên đổi việc không?",
                                                 2026, date(2026, 10, 8))["verdict"]
