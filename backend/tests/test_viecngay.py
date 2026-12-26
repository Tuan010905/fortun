"""Việc hôm nay: đúng người, đúng giờ, có ngày cụ thể, và không nói ngược với «Chọn ngày» hay với phần «vì sao»."""
import random
import re
from datetime import date, timedelta

import pytest

from tuvi.chart import Chart, ChartInput
from tuvi.chonngay import PURPOSES, TRUC, ket_luan, pick_days, traditional
from tuvi.combos import CONG_VIEC, HON_NHAN, QUAN_TAM, Context
from tuvi.constants import CUNG, GIO_KHUNG
from tuvi.forecast import LUC_XUNG
from tuvi.interpret import kb
from tuvi.ngaynghi import ngay_nghi
from tuvi.nhac import loi_nhac, nhieu_ngay
from tuvi.today import VIEC_CUA_CUNG, day_summary, today_report
from tuvi.vanthang import van_thang
from tuvi.viecngay import ViecNgay

TU = date(2026, 12, 25)


def _nguoi(n, ctx=None, nam=(1960, 2006), hat=3):
    r = random.Random(hat)
    return [ViecNgay(Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randrange(*nam), r.randrange(1, 13), r.randrange(1, 28),
                                      hour=r.randrange(24))), Context.from_dict(ctx)) for _ in range(n)]


def _cac_ngay(n, buoc=1):
    return [TU + timedelta(days=i) for i in range(0, n, buoc)]


def test_kho_viec_day_du():
    k = kb()["viec_ngay"]
    assert set(k["bo_viec"]) == {"chung", *CONG_VIEC} and set(k["quan_tam"]) <= set(QUAN_TAM)
    dung = {v for b in k["bo_viec"].values() for m in ("chinh", "phu", "nghi") for v in b[m]} | set(k["quan_tam"].values())
    assert dung <= set(k["viec"]) <= set(PURPOSES)
    khoa = {"chung", *CONG_VIEC, *HON_NHAN}
    for v in k["viec"].values():
        cau = [x for m in ("nen", "cho") if m in v for ds in v[m].values() for x in ds]
        assert all(len(x) <= 80 and not x.endswith(".") for x in cau)
        assert all("chung" in v[m] and set(v[m]) <= khoa for m in ("ten", "goi", "nen", "cho") if m in v)
        assert all(len(x) <= 30 for x in v["goi"].values())           # tên ngắn phải vừa thông báo
    assert set(k["gio_cung"]) == set(CUNG) and all({"hop", "tranh"} <= set(v) for v in k["gio_cung"].values())


def test_bang_truc_hop_le():
    """Trực hợp và trực kỵ của một việc không được trùng nhau; ngày Phá không hợp việc lớn nào."""
    for v in PURPOSES.values():
        assert not v["good"] & v["bad"] and v["good"] | v["bad"] <= set(TRUC) and set(v["cung"]) <= set(CUNG)
        assert v.get("nho") or "Phá" in v["bad"]


# (giới, ngày sinh, giờ sinh theo chi, ngày xem, giờ xem theo chi, cung của giờ) do thư viện độc lập iztro tính
IZTRO = [("nam", (1994, 9, 15), 9, (2027, 7, 6), 9, "Phụ Mẫu"), ("nam", (1997, 6, 25), 6, (2026, 5, 1), 7, "Tật Ách"),
         ("nam", (1966, 4, 25), 1, (2026, 6, 15), 5, "Huynh Đệ"), ("nam", (1992, 2, 17), 3, (2027, 11, 27), 3, "Quan Lộc"),
         ("nu", (1982, 9, 13), 4, (2027, 1, 23), 10, "Mệnh"), ("nu", (1991, 10, 24), 0, (2026, 2, 18), 8, "Tử Tức"),
         ("nu", (1970, 8, 8), 3, (2027, 5, 13), 6, "Điền Trạch"), ("nu", (1989, 5, 1), 9, (2026, 11, 9), 11, "Phúc Đức")]


@pytest.mark.parametrize("gioi,sinh,gio_sinh,xem,gio,cung", IZTRO)
def test_van_gio_khop_iztro(gioi, sinh, gio_sinh, xem, gio, cung):
    vn = ViecNgay(Chart(ChartInput("A", gioi, *sinh, hour=gio_sinh * 2)))
    assert next(g["cung"] for g in vn.cac_gio(date(*xem)) if g["h"] == gio) == cung


def test_cung_mot_ket_luan_voi_chon_ngay():
    vn = _nguoi(1, {"cong_viec": "nhan_vien", "hon_nhan": "da_ket_hon"})[0]
    bang = {v: {x["date"]: x for x in pick_days([vn.chart], v, TU, 30)["days"]} for v in ("gap_sep", "ky_hop_dong", "chi_tien", "tinh_cam")}
    for d in _cac_ngay(30):
        for x in (r := vn.viec(d))["nen"] + r["cho"]:
            if x["key"] in bang:
                cn = bang[x["key"]][d.isoformat()]
                assert cn["score"] == x["diem"] and ket_luan(cn) == x["ket"]
                assert (cn["tag"] == "tranh") == (x["ket"] == "cho") and (x["ket"] != "nen" or cn["tag"] in ("tot", "tot_nhat"))


def test_gio_goi_y_dung_duoc():
    for vn in _nguoi(6, {"cong_viec": "nhan_vien", "hon_nhan": "dang_yeu"}):
        xung = GIO_KHUNG[LUC_XUNG[vn.chart.year_chi]]
        for d in _cac_ngay(40):
            r = vn.viec(d, 14)
            for x in r["nen"]:
                g = x["gio"]
                assert g is None or g["khung"] != xung                          # không gợi ý giờ xung tuổi
                assert g is None or g["qua"] or g["h"] >= 7                     # đang 14h thì không gợi ý giờ đã qua
                if x["key"] in ("gap_sep", "ky_hop_dong") and g:
                    assert g["khung"] in ("7h–9h", "9h–11h", "13h–15h", "15h–17h")
                if x["key"] == "tinh_cam" and not r["nghi"]:
                    assert g["khung"] in ("17h–19h", "19h–21h")
            dang = [g for g in vn.gio(d, r, 14) if g["now"]]
            assert [g["khung"] for g in dang] == ["13h–15h"]


def test_moc_gio_trong_ngay():
    """Nửa đêm thì cả ngày còn ở phía trước, 23h thì đã hết ngày."""
    vn = _nguoi(1)[0]
    for gio, qua, dang in ((0, 0, None), (6, 0, "5h–7h"), (7, 1, "7h–9h"), (22, 8, "21h–23h"), (23, 9, None)):
        ds = vn.gio(TU, vn.viec(TU, gio), gio)
        assert sum(g["qua"] for g in ds) == qua and next((g["khung"] for g in ds if g["now"]), None) == dang


def test_ngay_nghi_khong_ru_gap_sep():
    for vn in _nguoi(6, {"cong_viec": "nhan_vien"}):
        for d in (date(2026, 12, 26), date(2026, 12, 27), date(2027, 1, 1), date(2027, 2, 6), date(2027, 4, 30)):   # cuối tuần, Tết, lễ
            r = vn.viec(d)
            assert r["nghi"] and "gap_sep" not in r["ket"] and ("xuat_hanh" in r["ket"] or vn.xuat_hanh(d))
    assert not ngay_nghi(date(2026, 12, 25))


def test_viec_cho_luon_chi_ngay_hop_hon():
    co = tong = 0
    for vn in _nguoi(8, {"cong_viec": "kinh_doanh", "hon_nhan": "doc_than"}):
        for d in _cac_ngay(40):
            for x in vn.viec(d)["cho"]:
                tong += 1
                if not x["ngay"]:
                    continue
                co += 1
                moi = date.fromisoformat(x["ngay"]["date"])
                p = PURPOSES[x["key"]]           # hạn chờ thực tế: việc thường ngày một tuần, khoản chi lớn hai tuần
                assert d < moi <= d + timedelta(days=14 if p.get("lon") else 7 if p.get("nho") else 30) and x["ngay"]["ket"] != "cho" and x["ngay"]["khung"]
                assert x["key"] not in {y["key"] for y in vn.viec(moi)["cho"]}
                nen = {y["key"]: y for y in vn.viec(moi)["nen"]}
                assert x["key"] not in nen or nen[x["key"]]["gio"]["khung"] == x["ngay"]["khung"]     # hẹn giờ nào thì tới ngày vẫn giờ ấy
    assert co / tong > 0.8


def test_dung_hoan_canh():
    """Người nghỉ hưu không bị nhắc chuyện sếp, người độc thân không bị nhắc bạn đời, người chưa có con không bị nhắc con."""
    cam = [({"hon_nhan": "doc_than", "cong_viec": "nhan_vien"}, (1975, 2004), r"bạn đời|người bạn thương|\bvợ\b|\bchồng\b"),
           ({"cong_viec": "nghi_huu"}, (1948, 1966), r"\bsếp|đồng nghiệp|cấp trên|lương|nghỉ việc"),
           ({"cong_viec": "kinh_doanh"}, (1975, 2004), r"\bsếp|đồng nghiệp|cấp trên|nghỉ việc"),
           ({"cong_viec": "chua_di_lam"}, (1985, 2006), r"\bsếp|đồng nghiệp|cấp trên|nghỉ việc"),
           ({"cong_viec": "hoc_sinh"}, (2002, 2007), r"\bsếp|đồng nghiệp|cấp trên|nghỉ việc|bạn đời"),
           ({}, (2011, 2016), r"\bsếp|đồng nghiệp|cấp trên|nghỉ việc|bạn đời|hẹn hò|góp vốn|cho vay"),
           ({"con_cai": "chua_co"}, (1985, 2000), r"con cháu|con mình|của con\b")]
    for ctx, nam, mau in cam:
        for vn in _nguoi(5, ctx, nam):
            for d in _cac_ngay(60):
                s = day_summary(vn.chart, d, vn, vn.ctx)
                for x in [*s["luan"], *s["viec"]["nen"], *s["viec"]["cho"]]:
                    assert not re.search(mau, f"{x['ten']}: {x['lam']}".lower()), (ctx, x["ten"], x["lam"])


def test_khong_noi_nguoc_nhau():
    """Hóa Kỵ của ngày vào đúng cung chủ việc thì việc ấy không được xếp «nên»; phần «vì sao» cùng chiều với danh sách việc."""
    for vn in _nguoi(10, {"cong_viec": "nhan_vien", "hon_nhan": "da_ket_hon"}):
        c = vn.chart
        for d in _cac_ngay(40):
            s = day_summary(c, d, vn, vn.ctx)
            hoa = c.school["tu_hoa"][s["t"]["can"]]
            loc, ky = c.star_pos.get(hoa[0]), c.star_pos.get(hoa[3])
            for v, ket in s["viec"]["ket"].items():
                if PURPOSES[v].get("nho") and loc != ky:
                    goc = c.pos_of_cung(PURPOSES[v]["cung"][0])
                    assert not (ket == "nen" and goc == ky)
                    assert not (ket == "cho" and goc == loc and "xung tuổi bạn" not in s["co"])
            x = next((x for x in s["luan"] if x["loai"] == "cung"), None)
            lien_quan = {s["viec"]["ket"].get(v) for v in VIEC_CUA_CUNG.get(x["cung"], ())} if x else set()
            assert not (x and x["tone"] > 0 and "cho" in lien_quan) and not (x and x["tone"] < 0 and "nen" in lien_quan)


def test_bao_cao_hom_nay_va_tin_nhac_cung_noi_dung():
    vn = _nguoi(1, {"cong_viec": "nhan_vien", "hon_nhan": "da_ket_hon", "con_cai": "co_con"}, hat=8)[0]
    tin = nhieu_ngay(vn.chart, TU, 21, vn.ctx)
    for d in _cac_ngay(21):
        r, m = today_report(vn.chart, d, 7, vn.ctx), tin[d.isoformat()]
        assert r["hoi"] is None and ("Vận riêng" not in m["body"] or f"{r['score']}/100" in m["body"])
        assert len(r["gio"]) == 9 and {x["key"] for x in r["tuan_viec"]} >= {"gap_sep", "ky_hop_dong", "chi_tien"}
        if ": hợp " in m["title"]:
            assert any(x["goi"] in m["title"] and x["gio"]["khung"] in m["title"] for x in r["viec"]["nen"])
        if " để ý " in m["body"]:
            q = r["viec"]["can_than"]
            assert f"{q['khung']} để ý {q['ten']}: {q['lam']}." in m["body"]


def test_hoi_dung_dieu_con_thieu():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    hoi = [today_report(c, TU, None, Context.from_dict(x))["hoi"] for x in
           ({}, {"cong_viec": "tu_do"}, {"cong_viec": "tu_do", "hon_nhan": "da_ket_hon"}, {"cong_viec": "tu_do", "hon_nhan": "doc_than"})]
    assert hoi == ["cong_viec", "hon_nhan", "con_cai", None]
    assert today_report(Chart(ChartInput("A", "nam", 2012, 5, 15, hour=8)), TU)["hoi"] is None


def test_loi_nhac_khong_tu_noi_nguoc():
    """Tiêu đề bảo lùi việc lớn thì thân tin không rủ việc lớn; giờ cần để ý không trùng giờ rủ làm việc; tin nào cũng có điều cụ thể."""
    lon = [kb()["viec_ngay"]["viec"][v]["goi"].values() for v in ("ky_hop_dong", "chi_tien", "xuat_hanh", "khai_truong")]
    lon = {x for ds in lon for x in ds}
    trong = tong = 0
    for ctx in ({"cong_viec": "nhan_vien", "hon_nhan": "da_ket_hon"}, {"cong_viec": "kinh_doanh", "hon_nhan": "doc_than"}, {"cong_viec": "hoc_sinh"}):
        for vn in _nguoi(3, ctx, (2003, 2008) if ctx["cong_viec"] == "hoc_sinh" else (1970, 2001)):
            for d in _cac_ngay(60):
                m, v = loi_nhac(vn.chart, d, None, vn, vn.ctx), vn.viec(d, 7)
                hop = re.search(r"(?:Hợp|Vẫn hợp|Cũng hợp): ([^.]+)\.", m["body"])
                if "việc lớn" in m["title"] and hop:
                    assert not any(x in hop.group(1) for x in lon), m
                q = v["can_than"]
                assert not q or (q["khung"] not in {x["gio"]["khung"] for x in v["nen"] if x["gio"]} and next(g for g in vn.gio(d, v) if g["khung"] == q["khung"])["tranh"])
                tong += 1
                trong += not re.search(r"\d+h–\d+h| tới (T\d|CN|mùng) ", m["title"] + m["body"])
    assert trong / tong < 0.02


def test_gio_vuong_theo_hoa_ky_cua_ngay():
    """Giờ đi vào cung có Hóa Kỵ của ngày không bao giờ được gọi là giờ thuận; «Chỗ dễ vướng» có giờ thì giờ ấy phải là giờ kém."""
    for vn in _nguoi(6):
        for d in _cac_ngay(40):
            hoa = {h: p for h, _, p in vn.lr.ngay(d)[2].tu_hoa(vn.lr.lich(d)["can"])}
            gio = vn.cac_gio(d)
            if hoa.get("Hóa Lộc") != hoa.get("Hóa Kỵ"):
                assert all(g["tone"] <= 0 for g in gio if g["pos"] == hoa.get("Hóa Kỵ"))
            for x in day_summary(vn.chart, d, vn)["luan"]:
                if x["gio"]:
                    assert next(g for g in gio if g["khung"] == x["gio"])["tone"] == (x["tone"] or 1)      # mảng yếu có lộc đỡ: chỉ giờ thuận mới đáng dùng


def test_thang_yeu_thi_khong_ru_viec_lon():
    """«Vận tháng» đã nói tiền bạc yếu thì «Hôm nay» và «Chọn ngày» không được gọi mua món lớn, khai trương là nên."""
    yeu = 0
    for vn in _nguoi(6):
        thang = {m["month"]: {x["key"]: x["score"] for x in m["mang"]} for m in van_thang(vn.chart, 2026)["months"]}
        for d in _cac_ngay(42):
            m = vn.lr.lich(d)["lunar"]
            for v in ("chi_tien", "khai_truong"):
                r = vn.cham(v, d)
                if m.year == 2026:
                    assert r["thang_yeu"] == (thang[m.month]["tien"] < 45)
                assert not (r["thang_yeu"] and ket_luan(r) == "nen")
                yeu += r["thang_yeu"]
    assert yeu


@pytest.mark.parametrize("ngay,truc", [((2026, 3, 5), "Bế"), ((2026, 10, 8), "Chấp"), ((2026, 11, 7), "Khai"), ((2027, 2, 4), "Kiến")])
def test_truc_ngay_giao_tiet(ngay, truc):
    """Tiết tới sau buổi trưa thì ngày ấy vẫn tính trọn vào tháng mới, nên lặp lại trực hôm trước (Hiệp Kỷ quyển 4; khớp xemlicham.com, huangli123.net)."""
    d = date(*ngay)
    assert traditional(d)["truc"] == truc == traditional(d - timedelta(days=1))["truc"]
