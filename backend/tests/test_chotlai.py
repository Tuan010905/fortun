"""Phần «Chốt lại»: mỗi cung một kết luận, không trái với điểm, và không lặp giữa người này với người khác."""
import random

from tuvi.chart import Chart, ChartInput
from tuvi.hoidap import build_pack
from tuvi.combos import Context
from tuvi.interpret import kb
from tuvi.narrative import detailed_reading
from tuvi.stars import CHINH_TINH
from tuvi.vannam import van_nam
from tuvi.vanthang import MANG
from tuvi.viecngay import HoanCanh


def _nguoi(r, n):
    """Lá số và hoàn cảnh ngẫu nhiên, đủ kiểu người."""
    for _ in range(n):
        ctx = Context.from_dict({"cong_viec": r.choice([None, "hoc_sinh", "nhan_vien", "quan_ly", "kinh_doanh", "tu_do", "chua_di_lam", "nghi_huu"]),
                                 "hon_nhan": r.choice([None, "doc_than", "dang_yeu", "da_ket_hon", "ly_hon"]), "con_cai": r.choice([None, "chua_co", "co_con"])})
        c = Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(1955, 2016), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))
        yield c, ctx, HoanCanh.cua(c, 2026, ctx)


def test_bang_cau_du_va_tu_dung_duoc():
    import re
    for cung, k in kb()["la_so"].items():
        assert set(k["chinh"]) == set(CHINH_TINH) and len(k["phu"]) == 15 and k["triet"], cung
        assert all(len(v) == 2 for v in [*k["chinh"].values(), *k["phu"].values()])
        for n, (y, lam) in k["phu"].items():
            assert max(len(y), len(lam)) <= 90 and not y.endswith(".") and not lam.endswith("."), (cung, n)
            # việc nên làm hay đứng một mình, nên không được nhắc «họ», «người đó» mà không rõ ai
            assert not re.search(r"\bhọ\b(?! hàng)|người đó", lam), (cung, n, lam)


def test_chot_lai_dung_dau_va_khop_diem():
    thay = []
    for c, ctx, _hc in _nguoi(random.Random(5), 25):
        for p in detailed_reading(c, 2026, ctx, 2027)["palaces"]:
            s = p["sections"][0]
            chu = [x["text"] for x in s["paragraphs"]]
            assert s["key"] == "chot_lai" and 4 <= len(chu) <= 7
            assert any(t.startswith("**Nên:**") for t in chu) and any(t.startswith("**6 năm tới (2027–2032):**") for t in chu)
            diem = int(chu[0].split("/100")[0].split()[-1])
            assert ("được nhiều hơn vướng" in chu[0]) == (diem >= 55) == (s["paragraphs"][0]["tone"] == 1)
            assert ("vướng nhiều hơn được" in chu[0]) == (diem < 45) == (s["paragraphs"][0]["tone"] == -1)
            # phía nào thắng thì phía ấy được nói trước
            if diem < 45 and any(t.startswith("**Vướng") for t in chu):
                assert chu[1].startswith("**Vướng")
            thay.append(chu[0] + chu[1])
    assert len(set(thay)) >= len(thay) * 0.98


def test_diem_tung_nam_khop_van_nam():
    """«6 năm tới», phần theo hoàn cảnh và «Vận năm» phải nói cùng một con số cho cùng một năm."""
    import re
    cung_cua = {cung: key for key, (_, cung) in MANG.items()}
    dem = 0
    for c, ctx, _hc in _nguoi(random.Random(8), 6):
        van = {y: {m["key"]: m["score"] for m in van_nam(c, y, ctx)["mang"]} for y in range(max(2027, c.lunar_year), 2035)}
        for p in detailed_reading(c, 2026, ctx, 2027)["palaces"]:
            if p["cung"] not in cung_cua:
                continue
            for s in p["sections"]:
                for x in s["paragraphs"] if s["key"] in ("chot_lai", "boi_canh") else []:
                    for y, d in re.findall(r"\*\*(20\d\d)\*\* \((\d+)/100", x["text"]):
                        assert van[int(y)][cung_cua[p["cung"]]] == int(d), (p["cung"], y, x["text"])
                        dem += 1
                        if x["tone"] == 1 and s["key"] == "boi_canh":
                            assert int(d) >= 50, x["text"]
    assert dem > 80


def test_khong_khuyen_sai_nguoi():
    """Trẻ đi học không bị khuyên chuyện vốn vay, cưới hỏi; người chưa có con không bị khuyên dạy con."""
    import re
    lon = re.compile(r"góp vốn|vay|bảo lãnh|hợp đồng|cưới|lái xe|doanh thu|khách quen|thế chấp|đặt cọc|cấp dưới")
    tre = khong_con = 0
    for c, ctx, hc in _nguoi(random.Random(12), 120):
        for p in detailed_reading(c, 2026, ctx, 2027)["palaces"]:
            nen = next(x["text"] for x in p["sections"][0]["paragraphs"] if x["text"].startswith("**Nên"))
            if hc.tre:
                tre += 1
                assert not lon.search(nen), (p["cung"], nen)
            if p["cung"] == "Tử Tức" and hc.con is False:
                khong_con += 1
                assert not re.search(r"\bcon\b", nen.replace("mong con", "")), nen
    assert tre > 100 and khong_con > 20


def test_khong_con_cau_sao():
    """Những câu ai đọc cũng thấy đúng, và những câu đổ tính xấu của sao lên người thân, không được quay lại."""
    sao = ("tốt xấu đan xen", "có hậu thuẫn tốt", "hay chịu áp lực từ bên ngoài", "chế ngự được lĩnh vực", "có thể gặp hoặc mang những hạn chế",
           "gia đạo", "quan hệ & xuất ngoại", "có cung vô chính diệu", "Lời khuyên:", "gặp quý nhân.")
    for c, ctx, _hc in _nguoi(random.Random(3), 40):
        d = detailed_reading(c, 2026, ctx, 2027)
        chu = [x["text"] for p in d["palaces"] for s in p["sections"] for x in s["paragraphs"]] + [x["text"] for x in d["dai_van"] + d["personal"]]
        for t in chu:
            assert not any(x in t for x in sao), t
            assert "None" not in t and "{" not in t and ".." not in t and " ;" not in t and ".;" not in t and " ." not in t, t


def test_dai_van_theo_tung_doan_doi():
    for c, ctx, _hc in _nguoi(random.Random(21), 40):
        dv = detailed_reading(c, 2026, ctx, 2027)["dai_van"]
        assert sum(d["current"] for d in dv) <= 1 and [d["from"] for d in dv] == sorted(d["from"] for d in dv)
        for d in dv:
            if d["from"] + 5 < 19:      # lúc nhỏ thì nói học hành, không nói tiền bạc hay tình cảm
                assert not any(x in d["text"] for x in ("là công việc", "là tiền bạc", "là tình cảm")), d["text"]
            if d["current"]:
                assert "Đoạn này đã qua" not in d["text"]


def test_truoc_tet_van_la_nam_am_cu():
    """Từ 1/1 dương tới Tết vẫn tính tuổi mụ của năm âm cũ, còn «6 năm tới» thì nhìn từ năm mới."""
    import json
    from datetime import date
    from tuvi.ban_tinh import goi
    from tuvi.lunar import nam_am
    assert [nam_am(date(2026, 9, 1)), nam_am(date(2026, 12, 26)), nam_am(date(2027, 1, 10)), nam_am(date(2027, 2, 6))] == [(2026, 2026), (2026, 2027), (2026, 2027), (2027, 2027)]
    b = json.dumps({"name": "A", "gender": "nu", "year": 1992, "month": 8, "day": 21, "hour": 9, "minute": 0})
    doc = lambda ngay: json.loads(goi("/api/chart", b, ngay))["ok"]
    truoc, sau = doc("2027-01-10"), doc("2027-02-10")
    assert truoc["detailed"]["personal"][0]["text"].startswith("Bạn 35 tuổi mụ") and sau["detailed"]["personal"][0]["text"].startswith("Bạn 36 tuổi mụ")
    assert truoc["year"]["year"] == 2026 and "(2027–2032)" in json.dumps(truoc["detailed"], ensure_ascii=False)


def test_loi_kinh_dich_de_hieu():
    """Lời Kinh Dịch ở mục Lá số là lời thường: không tên quẻ, không hình ảnh trong sách, không nói như chuyện của riêng hôm nay."""
    import re
    anh = re.compile(r"\b(quẻ|hào|rồng|cọp|chim|giếng|gàu|vạc|sấm|gió|mây|mưa|núi|đầm|lửa|trời|sương|băng|hàng rào|húc|múc|mâm)\b|—|lúc này|bây giờ|năm nay", re.I)
    for n, q in kb()["kinh_dich"].items():
        for k in ("nguoi", "viec", "tien", "tinh"):
            assert 15 <= len(q[k]) <= 150 and not anh.search(q[k]) and not q[k].endswith("."), (n, k, q[k])
    co = 0
    for c, ctx, hc in _nguoi(random.Random(5), 40):
        for p in detailed_reading(c, 2026, ctx, 2027)["palaces"]:
            ds = [x["text"] for s in p["sections"] for x in s["paragraphs"] if "Kinh Dịch" in x["text"] or "quẻ" in x["text"]]
            assert len(ds) == (p["cung"] == "Mệnh" or not hc.hoc and p["cung"] in ("Quan Lộc", "Tài Bạch", "Phu Thê")), (p["cung"], ds)
            assert all(x.startswith("**Kinh Dịch nói thêm:** ") for x in ds)
            co += len(ds)
    assert co > 100


def test_goi_ai_co_que():
    from datetime import date
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    pack = build_pack(c, Context(), "Năm nay tôi có nên đổi việc không?", 2026, date(2026, 12, 23))["pack"]
    k = pack["kinh_dich_ha_lac"]
    assert "que_nam" in k and "hào" in k["van_hien_tai"] and len(str(k)) < 900


def test_nam_duoc_hoi():
    from datetime import date
    from tuvi.hoidap import asked_year
    t = date(2026, 12, 23)
    dung = {"Năm tới tôi có nên nghỉ việc?": 2027, "Sang năm cưới được không": 2027, "năm 2029 thế nào": 2029, "Năm nay ra sao": None,
            "5 năm tới của tôi": None, "những năm tới": None, "Tôi sinh năm 2001 thì sao": None, "Tôi hợp nghề gì": None}
    assert {k: asked_year(k, t) for k in dung} == dung
