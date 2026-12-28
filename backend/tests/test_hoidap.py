"""Hỏi AI đúng trọng tâm: nhận diện chủ đề, gói căn cứ chọn lọc, nhận định sơ bộ, tự kiểm tên sao."""
import json
from datetime import date, timedelta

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


def test_asked_when_parses_dates_and_ranges():
    from tuvi.hoidap import asked_when
    T = date(2026, 10, 11)      # Chủ Nhật

    def one(q):
        w = asked_when(q, T)
        return w and w.get("ngay")
    assert one("mai tôi định đầu tư lớn thì có dễ thành công không") == date(2026, 10, 12)
    assert one("Sáng mai ký hợp đồng được không?") == date(2026, 10, 12)
    assert one("Ngày kia khai trương có tốt không?") == date(2026, 10, 13)
    assert one("12/10/2026 tôi đầu tư có ổn không") == date(2026, 10, 12)
    assert one("12/10/206 đầu tư được không") == date(2026, 10, 12)          # năm gõ thiếu → hiểu là gần nhất
    assert one("ngày 5/1 có nên mở cửa hàng") == date(2027, 1, 5)              # đã qua trong năm → năm sau
    assert one("Ngày 20 tháng 11 năm 2026 ký hợp đồng") == date(2026, 11, 20)
    assert one("ngày 15 có nên đầu tư không") == date(2026, 10, 15)
    assert one("ngày 3 có nên đầu tư không") == date(2026, 11, 3)
    # sóc tháng 10 âm Bính Ngọ: trăng mới 9/11/2026 → rằm = 23/11/2026
    assert one("ngày 15 tháng 10 âm khai trương được không") == date(2026, 11, 23)
    # «mãi», «mái», «mai mối», «mai sau» không phải ngày mai
    for q in ("Sao tôi làm mãi không giàu?", "Có nên sửa mái nhà?", "Ai mai mối cho tôi?", "Mai sau tôi có giàu không?"):
        assert asked_when(q, T) is None, q

    w = asked_when("ngày nào trong tháng nên đầu tư mạnh dễ gặp may", T)
    assert (w["tu"], w["den"]) == (T, T + timedelta(days=29))
    w = asked_when("Tháng này ngày nào nên đầu tư?", T)
    assert (w["tu"], w["den"]) == (T, date(2026, 10, 31))
    w = asked_when("tháng sau chọn ngày nào ký hợp đồng", T)
    assert (w["tu"], w["den"]) == (date(2026, 11, 1), date(2026, 11, 30))
    w = asked_when("Tháng 12 ngày nào tốt để khai trương?", T)
    assert (w["tu"], w["den"]) == (date(2026, 12, 1), date(2026, 12, 31))
    w = asked_when("tuần sau ngày nào đẹp để đầu tư", T)
    assert (w["tu"], w["den"]) == (date(2026, 10, 12), date(2026, 10, 18))
    w = asked_when("tháng 10 âm ngày nào tốt để khai trương", T)
    assert w["tu"] == date(2026, 11, 9) and w["den"] == date(2026, 12, 8)


def test_asked_day_and_day_verdict(monkeypatch):
    d = detect("mai tôi định đầu tư lớn thì có dễ thành công không")
    assert d["topics"] == ["kinh_doanh"] and d["quyet_dinh"] and d["ngay"] == 1

    import api.main as m
    seen = {}

    async def fake_answer(pack, history, message):
        seen.clear()
        seen.update(pack)
        yield "ok"
    monkeypatch.setattr(m.ai, "enabled", lambda: True)
    monkeypatch.setattr(m.ai, "stream_answer", fake_answer)
    b = {"name": "A", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    r = TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "mai tôi định đầu tư lớn thì có dễ thành công không"})
    assert r.status_code == 200
    assert (date.today() + timedelta(days=1)).strftime("%d/%m/%Y") in seen["ngay_duoc_hoi"]["ngay"]
    assert seen["ngay_duoc_hoi"]["viec"] == "Ký hợp đồng, giao dịch" and seen["ngay_duoc_hoi"]["gio_tot"]
    v = seen["nhan_dinh_so_bo_cua_he_thong"]
    assert "ngay_cu_the" in v and not v["ket_luan"].startswith("ĐÁNH GIÁ")
    TestClient(app).post("/api/ai/chat", json={"birth": b, "message": "ngày nào trong tháng nên đầu tư mạnh dễ gặp may"})
    assert len(seen["chon_ngay"]["ngay_tot_nhat"]) == 5 and "chon_ngay" in seen["nhan_dinh_so_bo_cua_he_thong"]
    assert "tra_loi_thoi_diem" not in seen["nhan_dinh_so_bo_cua_he_thong"]


def test_day_table_printed_verbatim():
    from tuvi.hoidap import day_table
    r = build_pack(C, Context.from_dict(None), "ngày nào trong tháng nên đầu tư mạnh", 2026, date(2026, 10, 11))
    t = day_table(r["pack"])
    assert "Bảng chọn ngày" in t and 1 <= t.split("Nên tránh")[0].count("\n- ") <= 5      # ngày dưới 50 điểm thì không nêu
    r = build_pack(C, Context.from_dict(None), "12/10/2026 tôi đầu tư lớn có thành công không", 2026, date(2026, 10, 11))
    t = day_table(r["pack"])
    assert "12/10/2026" in t and "Tam Nương" in t
    assert day_table(build_pack(C, Context.from_dict(None), "Năm nay có nên đầu tư?", 2026, date(2026, 10, 11))["pack"]) is None


def test_bad_day_overrides_conclusion_and_headline():
    from tuvi.hoidap import day_headline
    r = build_pack(C, Context.from_dict(None), "12/10/2026 tôi định đầu tư lớn có dễ thành công không", 2026, date(2026, 10, 11))
    assert r["verdict"]["ket_luan"].startswith("KHÔNG NÊN LÀM VÀO NGÀY ĐÓ")      # 12/10/2026 là Tam Nương, Hắc đạo
    h = day_headline(r["pack"])
    # trong tuần không có ngày hợp hơn cho việc ký kết → phải chỉ ra ngày cụ thể trong tháng tới; 19/10 vận riêng thấp nên không nêu
    assert "12/10/2026" in h and "không nên" in h and "28/10/2026" in h and "19/10/2026" not in h
    r = build_pack(C, Context.from_dict(None), "ngày nào trong tháng nên đầu tư", 2026, date(2026, 10, 11))
    assert "06/11/2026" in day_headline(r["pack"])


def test_purpose_from_words():
    from tuvi.hoidap import _purpose
    assert _purpose([], "19/10/2026 ký hợp đồng được không") == "ky_hop_dong"
    assert _purpose([], "ngày nào khai trương cửa hàng") == "khai_truong"
    assert _purpose([], "cuối năm chuyển nhà ngày nào") == "nhap_trach"
    assert _purpose([], "cuối tháng ngày nào tốt") is None


def test_today_and_picker_agree():
    """Tab «Hôm nay» và «Chọn ngày» không được nói ngược nhau: vận riêng là cùng một số,
    và ngày vận riêng thấp không lọt vào «ngày tốt nhất»."""
    from tuvi.chonngay import PERSONAL_FLOOR, Picker
    from tuvi.today import today_report
    pk = Picker([C], "ky_hop_dong")
    res = pk.run(date(2026, 10, 11), 60)
    for r in res["days"]:
        d = date.fromisoformat(r["date"])
        assert r["van_rieng"] == today_report(C, d)["score"], r["date"]
    assert all(r["van_rieng"] >= PERSONAL_FLOOR for r in res["top"])
    d19 = next(r for r in res["days"] if r["date"] == "2026-10-19")      # lịch đẹp nhưng vận riêng 31
    assert d19["van_rieng_thap"] and d19["score"] <= 55 and d19 not in res["top"]


def test_caution_for_money_health():
    from tuvi.hoidap import caution
    assert "tiền bạc" in caution(["kinh_doanh"], "mai tôi đầu tư lớn được không")
    assert "chứng khoán" not in (caution([], "có nên mua chứng khoán") or "") and caution([], "có nên mua chứng khoán")
    assert "bác sĩ" in caution(["suc_khoe"], "sức khỏe năm nay thế nào")
    assert caution(["tinh_duyen"], "khi nào tôi lấy vợ") is None


def test_scrub_name_before_sending_to_ai():
    from tuvi.hoidap import scrub
    r = build_pack(Chart(ChartInput("Nguyễn Thử", "nam", 1990, 5, 15, hour=8)), Context.from_dict(None),
                   "ngày nào trong tháng nên đầu tư", 2026, date(2026, 10, 11))
    assert "Nguyễn Thử" in json.dumps(r["pack"], ensure_ascii=False)
    assert "Nguyễn Thử" not in json.dumps(scrub(r["pack"], "Nguyễn Thử"), ensure_ascii=False)


def test_gemini_falls_back_when_busy(monkeypatch):
    import asyncio
    from tuvi import ai
    tried = []

    async def fake(messages, max_tokens, rules, temperature, model):
        tried.append(model)
        if model == "a":
            raise RuntimeError("503 UNAVAILABLE")
        yield "ok"
        yield f" từ {model}"
    monkeypatch.setattr(ai, "PROVIDER", "gemini")
    monkeypatch.setitem(ai.MODELS, "gemini", "a")
    monkeypatch.setattr(ai, "GEMINI_FALLBACK", ["b"])
    monkeypatch.setattr(ai, "_stream_gemini", fake)

    async def run():
        return "".join([t async for t in ai._stream([{"role": "user", "content": "x"}], 10)])
    assert asyncio.run(run()) == "ok từ b" and tried == ["a", "b"]


def test_chain_goes_gemini_then_groq_then_ollama(monkeypatch):
    import asyncio
    from tuvi import ai
    tried = []

    async def bad_gemini(messages, max_tokens, rules, temperature, model):
        tried.append(model)
        raise RuntimeError("503 UNAVAILABLE")
        yield ""

    async def groq(messages, max_tokens, rules, temperature, model=None):
        tried.append(model)
        if model == "g1":
            raise RuntimeError("Groq 429")
        yield "từ groq"

    monkeypatch.setattr(ai, "PROVIDER", "gemini")
    monkeypatch.setitem(ai.MODELS, "gemini", "a")
    monkeypatch.setattr(ai, "GEMINI_FALLBACK", ["b"])
    monkeypatch.setattr(ai, "_stream_gemini", bad_gemini)
    monkeypatch.setattr(ai, "_stream_groq", groq)
    monkeypatch.setattr(ai, "GROQ_KEY", "khoa-thu")
    monkeypatch.setattr(ai, "GROQ_MODELS", ["g1", "g2"])

    async def run():
        return "".join([t async for t in ai._stream([{"role": "user", "content": "x"}], 10)])
    assert asyncio.run(run()) == "từ groq" and tried == ["a", "b", "g1", "g2"]   # Groq model 1 hết lượt → model 2

    async def bad_groq(messages, max_tokens, rules, temperature, model=None):
        raise RuntimeError("Groq 429")
        yield ""

    async def ollama(messages, max_tokens, rules, temperature):
        yield "từ ollama"

    async def up():
        return True
    monkeypatch.setattr(ai, "_stream_groq", bad_groq)
    monkeypatch.setattr(ai, "_stream_ollama", ollama)
    monkeypatch.setattr(ai, "_ollama_up", up)
    assert asyncio.run(run()) == "từ ollama"


def test_hoi_tet():
    """Hỏi chuyện Tết: gói căn cứ có đúng ngày, giờ, tuổi của trang Tết, và «xông nhà» không bị hiểu là chuyện nhà đất."""
    from tuvi import tet
    for q in ("Tết này tuổi nào xông nhà tôi thì hợp?", "Mùng 1 Tết xuất hành giờ nào?", "Hóa vàng ngày nào đẹp"):
        d = detect(q)
        assert d["he_khac"] == ["tet"] and not d["topics"], q
    assert "tet" not in detect("Năm sau tôi có nên mua nhà không?")["he_khac"]
    c, nay, ctx = Chart(ChartInput("Trần Bình", "nam", 1990, 5, 15, hour=8)), date(2026, 12, 28), Context.from_dict({"cong_viec": "kinh_doanh"})
    du = tet.cho_ai(c, nay, ctx)
    pack = build_pack(c, ctx, "Tết này tuổi nào xông nhà tôi thì hợp?", 2026, nay, extra={"tet": du})["pack"]
    assert pack["tet"] is du and "06/02/2027" in du["nam_moi"]
    viec, trang = " ".join(du["viec_cua_nguoi_hoi"]), tet.ke_hoach(c, nay, None, ctx)["viec"]
    assert len(du["viec_cua_nguoi_hoi"]) == len(trang) and all(x["khung"] in viec for x in trang if x["khung"])
    assert all(z["khung"] in viec for x in trang for z in x.get("dong", ()))
    xd = du["xong_dat_neu_nguoi_hoi_la_gia_chu"]
    assert xd["tuoi_hop_xep_tu_hop_nhat"] and all("Sửu" not in t and "Tý" not in t.split()[1] for t in xd["tuoi_hop_xep_tu_hop_nhat"])
    assert "xong_dat_neu_nguoi_hoi_la_gia_chu" not in tet.cho_ai(Chart(ChartInput("An", "nu", 2014, 9, 3, hour=10)), nay)
