import random
from datetime import date

import pytest

from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.constants import CUNG, m12
from tuvi.forecast import CUNG_CUA_MANG, year_forecast
from tuvi.hoidap import build_pack
from tuvi.interpret import kb
from tuvi.saohan import sao_han_year
from tuvi.vanhan import luu_nien
from tuvi.vannam import ke_nam, van_nam
from tuvi.vanthang import MANG, MANH, NHOM, van_thang

NGUOI = [{"cong_viec": "nhan_vien", "hon_nhan": "da_ket_hon", "con_cai": "co_con"}, {"cong_viec": "kinh_doanh", "hon_nhan": "doc_than"},
         {"cong_viec": "chua_di_lam", "hon_nhan": "dang_yeu"}, {"cong_viec": "nghi_huu", "hon_nhan": "ly_hon", "con_cai": "co_con"}, {}]


def _nguoi(n, nam=(1955, 2001), hat=3):
    r = random.Random(hat)
    for i in range(n):
        yield (Chart(ChartInput("", r.choice(["nam", "nu"]), r.randint(*nam), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23))),
               Context.from_dict(NGUOI[i % len(NGUOI)]))


def _la(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _la(v)
    elif isinstance(x, list):
        for v in x:
            yield from _la(v)
    else:
        yield x


def test_kien_thuc_du():
    k = kb()["van_nam"]
    assert set(k["cung_khac"]) | {c for _, c in MANG.values()} == set(CUNG)
    assert all({"ten", "loc", "quyen", "khoa", "ky", "va", "cham", "dong"} <= set(v) for v in k["cung_khac"].values())
    for key in MANG:
        assert all(set(x) == {"thuan", "binh", "giu"} for x in k["viec"][key]["lam"].values()) and "chung" in k["viec"][key]["tranh"]
    assert all("chung" in bang for nhom in k["sao"].values() for bang in nhom.values())
    assert all(isinstance(x, str) and x and len(x) <= 90 and x[-1] not in ".;," for x in _la(k))
    rieng = kb()["van_thang"]["rieng"]
    assert all(set(v) <= set(NHOM.values()) | set(MANH) for bang in rieng.values() for v in bang.values())


def test_diem_mang_mot_con_so_o_moi_noi():
    """Vận năm, Hợp đôi và Hỏi AI phải cùng một điểm cho cùng một mảng."""
    mang_cua = {cung: key for key, (_, cung) in MANG.items()}
    for c, ctx in _nguoi(6):
        fc, vn = year_forecast(c, 2027), van_nam(c, 2027, ctx)
        diem = {m["key"]: m["score"] for m in vn["mang"]}
        for linh_vuc, cung in CUNG_CUA_MANG.items():
            assert fc["domains"][linh_vuc]["score"] == diem[mang_cua[cung]]


def test_thang_nen_lam_khop_van_thang():
    """Tháng gợi ý phải đúng là tháng mảng ấy cao nhất (thấp nhất) ở «Vận tháng», và năm đang sống thì không gợi ý tháng đã qua."""
    nay = date(2027, 8, 20)
    for c, ctx in _nguoi(8):
        vt = {m["label"]: m for m in van_thang(c, 2027, ctx)["months"]}
        for hom_nay in (None, nay):
            vn = van_nam(c, 2027, ctx, hom_nay)
            con = [m for m in vt.values() if hom_nay is None or m["solar_end"] >= hom_nay.isoformat()]
            assert vn["con_lai"] == (hom_nay is not None)
            for m in vn["mang"]:
                diem = lambda t: next(g["score"] for g in vt[t["label"]]["mang"] if g["key"] == m["key"])
                cua = sorted((next(g["score"] for g in t["mang"] if g["key"] == m["key"]) for t in con), reverse=True)
                assert [t["score"] for t in m["nen"]["thang"]] == ([] if m["key"] == "suc_khoe" else [x for x in cua[:2] if x >= 50])
                assert [t["score"] for t in m["tranh"]["thang"]] == [x for x in cua[::-1][:2] if x < 50]
                for t in m["nen"]["thang"] + m["tranh"]["thang"]:
                    assert t["score"] == diem(t) and (hom_nay is None or t["solar_end"] >= hom_nay.isoformat())


def test_dung_hoan_canh():
    """Câu chữ hợp người đọc: người độc thân không bị nói chuyện vợ chồng, chủ hàng không bị khuyên giữ hòa khí với sếp, trẻ em không có tiền bạc và tình duyên."""
    for c, ctx in _nguoi(20):
        van = " ".join(p["text"] for p in ke_nam(van_nam(c, 2027, ctx)))
        if ctx.hon_nhan in ("doc_than", "ly_hon"):
            assert not any(x in van for x in ("vợ chồng", "bạn đời", "Cùng chốt một kế hoạch chung"))
        if ctx.cong_viec not in (None, "nhan_vien", "quan_ly"):
            assert "sếp" not in van
        assert "—" not in van and "None" not in van and ".." not in van
    for c, _ in _nguoi(4, (2010, 2016)):
        vn = van_nam(c, 2027)
        assert [m["ten"] for m in vn["mang"]] == ["Học hành", "Sức khỏe", "Nhà cửa, gia đình"]
        assert not any(m["dan_gian"] for m in vn["mang"])


def test_can_cu_dung_cung():
    """Sao lưu năm nêu ở «chuyện khác» phải thật sự đóng ở cung ấy; tứ hóa của năm không bị bỏ sót."""
    for c, ctx in _nguoi(8):
        for nam in (2026, 2027, 2028):
            vn, ln = van_nam(c, nam, ctx), luu_nien(c, nam)
            for x in vn["khac"]:
                co = [s for s in ln["stars"] if s["pos"] == x["pos"]]
                assert c.palaces[x["pos"]].name == x["cung"] and any((s.get("target") or s["base"]) in x["can_cu"] for s in co)
            trong_mang = {c.pos_of_cung(cung) for _, cung in MANG.values()} | {m12(ln["thai_tue_pos"] + CUNG.index(cung)) for _, cung in MANG.values()}
            for s in ln["stars"]:
                if s["base"].startswith("Hóa"):
                    assert s["pos"] in trong_mang or any(x["pos"] == s["pos"] for x in vn["khac"])


def test_kham_benh_khong_cho_thang_tot():
    k = kb()["van_nam"]["viec"]["suc_khoe"]["lam"]
    assert all("ngay" in v["giu"] for v in k.values())
    for c, ctx in _nguoi(10):
        assert next(m for m in van_nam(c, 2027, ctx)["mang"] if m["key"] == "suc_khoe")["nen"]["thang"] == []


@pytest.mark.parametrize("nam_sinh,gioi", [(1991, "nu"), (1990, "nam"), (1985, "nam"), (1997, "nu"), (1968, "nam")])
def test_doi_chieu_sao_han_noi_that(nam_sinh, gioi):
    """Chỉ nói khớp hay trái ở mảng mà cả hai bên đều lên tiếng; không còn câu «không báo điều gì trái nhau» khi chưa so."""
    c = Chart(ChartInput("", gioi, nam_sinh, 3, 10, hour=9))
    for nam in range(2025, 2031):
        vn = van_nam(c, nam)
        dc = sao_han_year(c, nam, vn)["doi_chieu"]
        muc = {m["key"]: m["muc"] for m in vn["mang"]}
        for x in dc["dong"]:
            assert x["khop"] == "binh" or muc[x["key"]] != "binh"
        co = {x["khop"] for x in dc["dong"]}
        assert ("trái nhau" in dc["ket"]) == ("nguoc" in co)


def test_hoi_ai_dung_diem_cua_van_thang():
    """Tháng Hỏi AI khuyên phải là tháng mảng ấy cao điểm ở «Vận tháng»."""
    for c, ctx in _nguoi(3):
        p = build_pack(c, ctx, "Khi nào tôi nên nói chuyện tiền bạc?", 2027, date(2027, 2, 10))["pack"]
        diem = {m["label"]: m for m in van_thang(c, 2027, ctx)["months"]}
        for r in p["12_thang_toi"]:
            ten, nam = r["thang"].split(" âm lịch")[0], r["thang"].split(" (")[0].split()[-1]
            if nam == "2027":
                assert r["diem_chu_de"] == next(g["score"] for g in diem[ten]["mang"] if g["key"] == "tien")


def test_thuy_dieu_khong_hua_tien_cho_nu():
    """Sao Thủy Diệu theo lời truyền lợi tài lộc cho nam; với nữ chỉ dặn giữ lời, nên không được nói «Thủy Diệu nói tốt» về tiền."""
    for gioi, nam_sinh in (("nu", 1992), ("nam", 1998)):
        c = Chart(ChartInput("", gioi, nam_sinh, 8, 21, hour=9))
        r = sao_han_year(c, 2027, van_nam(c, 2027))
        assert r["sao"]["ten"] == "Thủy Diệu"
        assert any("Thủy Diệu nói tốt" in x["text"] for x in r["doi_chieu"]["dong"]) == (gioi == "nam")


def test_nam_am_co_ngay_bat_dau_va_ket_thuc():
    """Năm trong Tử Vi tính từ Tết, nên màn hình phải nói rõ từ ngày nào tới ngày nào."""
    from datetime import date, timedelta
    c = Chart(ChartInput("A", "nam", 1998, 3, 14, hour=22))
    a, b = van_nam(c, 2026), van_nam(c, 2027)
    assert (a["tu"], a["den"]) == ("2026-02-17", "2027-02-05") and b["tu"] == "2027-02-06"
    assert date.fromisoformat(a["den"]) + timedelta(days=1) == date.fromisoformat(b["tu"])
