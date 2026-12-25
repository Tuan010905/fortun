"""Ngày nghỉ và ngày Tết: không khuyên việc không làm được hoặc trái tục, không bảo chờ tới ngày ấy."""
import random
import re
from datetime import date, timedelta

import pytest

from tuvi.cattoc import HaircutPicker, haircut_today
from tuvi.chart import Chart, ChartInput
from tuvi.chonngay import HY_THAN, PURPOSES, VIEC_NHO, Picker, pick_days, traditional
from tuvi.combos import CONG_VIEC, Context
from tuvi.interpret import kb
from tuvi.lunar import solar_to_lunar
from tuvi.ngaynghi import mua_tet, mung_mot, ngay_le, ngay_nghi, ten_ngay, vuong
from tuvi.nhac import DAI, nhieu_ngay
from tuvi.today import day_summary, trai_viec, viec_kem
from tuvi.viecngay import ViecNgay, chon_ngay

MOT = timedelta(days=1)
TET = date(2027, 2, 6)
VAN_PHONG = r"\bsếp|đồng nghiệp|cấp trên|cuộc họp|nộp hồ sơ|chữ ký|thủ tục|thầy cô"


def _nguoi(viec, n=4, doi=None, nam=(1962, 2004), hat=5):
    r = random.Random(f"{hat}{viec}{doi}")
    return [ViecNgay(Chart(ChartInput("An", r.choice(["nam", "nu"]), r.randrange(*nam), r.randrange(1, 13), r.randrange(1, 28), hour=r.randrange(24))),
                     Context.from_dict({"cong_viec": viec, "hon_nhan": doi})) for _ in range(n)]


def test_lich_nghi_chinh_thuc():
    le = ngay_le(2027)
    assert [d for d, t in sorted(le.items()) if t == "Tết Nguyên đán"] == [date(2027, 2, 4) + MOT * i for i in range(7)]      # 11483/TB-BNV
    assert le[date(2027, 9, 2)] == le[date(2027, 9, 3)] == "Quốc khánh" and le[date(2027, 5, 3)] == "Nghỉ bù lễ 1/5"
    assert le[date(2027, 4, 16)] == "Giỗ Tổ Hùng Vương" and le[date(2027, 11, 24)] == "Ngày Văn hóa Việt Nam"
    # các năm trước, tính theo luật phải ra đúng những ngày trong tuần đã được nghỉ
    trong_tuan = lambda y, ten: [d for d, t in sorted(ngay_le(y).items()) if ten in t and d.weekday() < 5]    # noqa: E731
    assert trong_tuan(2025, "Tết Nguyên đán") == [date(2025, 1, 27) + MOT * i for i in range(5)]
    assert trong_tuan(2026, "Tết Nguyên đán") == [date(2026, 2, 16) + MOT * i for i in range(5)]
    assert trong_tuan(2025, "Quốc khánh") == [date(2025, 9, 1), date(2025, 9, 2)] and date(2025, 11, 24) not in ngay_le(2025)
    assert not ngay_nghi(date(2026, 12, 25)) and ngay_nghi(date(2026, 12, 26)) and ten_ngay(date(2027, 1, 1)) == "Tết Dương lịch"


def test_mua_tet_theo_lich_am():
    for y in range(2024, 2041):
        m = mung_mot(y)
        assert [(solar_to_lunar(d.day, d.month, d.year).day, solar_to_lunar(d.day, d.month, d.year).month) for d in (m, m + MOT * 9)] == [(1, 1), (10, 1)]
        assert solar_to_lunar((m - MOT).day, (m - MOT).month, (m - MOT).year).month == 12
        dau = next(d for d in (m - MOT * i for i in range(12, 0, -1)) if mua_tet(d))
        assert (solar_to_lunar(dau.day, dau.month, dau.year).day, mua_tet(dau), mua_tet(m - MOT)) == (23, "cuoi_nam", "giao_thua")
        assert [mua_tet(m + MOT * i) for i in (0, 2, 3, 9, 10)] == ["tet", "tet", "khai_xuan", "khai_xuan", None]
        assert ten_ngay(m) == "Mùng 1 Tết" and ten_ngay(m - MOT) == "Giao thừa"


@pytest.mark.parametrize("viec", [None, *CONG_VIEC])
def test_ba_ngay_tet_khong_trai_tuc(viec):
    """Mùng 1 tới mùng 3 không khuyên quét dọn, đòi nợ, ký tá, mua lớn; ngày nào cũng có giờ và hướng xuất hành."""
    cam = re.compile(VAN_PHONG + r"|báo giá|hóa đơn|đòi nợ|nhắc nợ|đặt cọc|quét nhà", re.I)
    for vn in _nguoi(viec) + _nguoi(viec, 2, "da_ket_hon"):
        for i in range(3):
            d = TET + MOT * i
            s = day_summary(vn.chart, d, vn)
            v = s["viec"]
            assert set(v["ket"]) <= {"gap_go", "tinh_cam", "khai_truong", "hoc_tap"} and v["nghi"] and s["le"] == f"Mùng {i + 1} Tết"
            assert v["xuat_hanh"]["huong"] == HY_THAN[s["t"]["can"]] and 5 <= int(v["xuat_hanh"]["khung"].split("h")[0]) <= 15
            chu = " ".join([x["lam"] for x in s["luan"]] + [x["lam"] + x["ten"] for x in v["nen"] + v["cho"]] + [g["nhan"] for g in vn.gio(d, v)])
            assert not cam.search(chu), (viec, cam.search(chu).group(), chu)
            assert all(int(x["gio"]["khung"].split("h")[0]) >= 9 for x in v["nen"] if x["key"] == "gap_go" and x["gio"])


@pytest.mark.parametrize("viec", [None, "nhan_vien", "quan_ly", "hoc_sinh", "chua_di_lam", "nghi_huu"])
def test_ngay_nghi_khong_noi_chuyen_cho_lam(viec):
    cam = re.compile(VAN_PHONG, re.I)
    for vn in _nguoi(viec):
        for d in (date(2026, 12, 26) + MOT * i for i in range(45)):
            if ngay_nghi(d):
                s = day_summary(vn.chart, d, vn)
                chu = " | ".join([x["ten"] + ": " + x["lam"] for x in s["luan"]] + [x["ten"] + ": " + x["lam"] for x in s["viec"]["nen"] + s["viec"]["cho"]])
                assert not cam.search(chu), (viec, d, cam.search(chu).group(), chu)


@pytest.mark.parametrize("viec", ["nhan_vien", "kinh_doanh", "nghi_huu"])
def test_khong_hen_vao_ngay_kho_lam(viec):
    for vn in _nguoi(viec, 3):
        for d in (date(2026, 12, 20) + MOT * i for i in range(60)):
            v = vn.viec(d)
            for x in v["nen"] + v["cho"]:
                assert vn.lam_duoc(x["key"], d)
                if x["ngay"]:
                    toi = date.fromisoformat(x["ngay"]["date"])
                    assert vn.lam_duoc(x["key"], toi), (x["key"], toi)
                    if x["key"] == "ky_hop_dong":
                        assert toi.weekday() != 6 and not ten_ngay(toi)
                        assert toi.weekday() != 5 or x["ngay"]["khung"] in ("7h–9h", "9h–11h")       # thứ Bảy chỉ hẹn buổi sáng
            for x in vn.tuan(d):
                assert not x["ngay"] or vn.lam_duoc(x["key"], date.fromisoformat(x["ngay"]["date"]))


def test_chon_ngay_bo_ngay_nghi_khoi_top():
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    for viec in PURPOSES:
        r = pick_days([c], viec, date(2026, 12, 25), 60)
        assert r["top"] and all(not d["vuong"] for d in r["top"]) and all(d["tag"] != "tot" for d in r["days"] if d["vuong"])
        assert next(d for d in r["days"] if d["date"] == "2027-01-01")["le"] == "Tết Dương lịch"
    ky = {d["date"]: d for d in pick_days([c], "ky_hop_dong", date(2026, 12, 25), 60)["days"]}
    assert "công chứng" in ky["2027-01-01"]["vuong"] and "Chủ Nhật" in ky["2026-12-27"]["vuong"] and ky["2026-12-28"]["vuong"] is None
    assert vuong("don_nha", TET) and not vuong("don_nha", TET + MOT * 3) and not vuong("xuat_hanh", TET)
    assert set(VIEC_NHO) < set(PURPOSES) and "cuoi_hoi" not in VIEC_NHO


def test_loi_nhac_dip_tet_va_ngay_vuong():
    """Tin sáng ngày Tết nói theo mùng, có giờ và hướng xuất hành; việc nên chờ thì phải có ngày hoặc có cách làm."""
    for viec in (None, *CONG_VIEC):
        for vn in _nguoi(viec, 2):
            tin = nhieu_ngay(vn.chart, date(2027, 1, 25), 30, vn.ctx)
            for d, m in tin.items():
                assert len(m["body"]) <= DAI and "Nên chờ: ;" not in m["body"]
                cho = re.search(r"Nên chờ: ([^.]+)\.", m["body"])
                assert not cho or all("(tới " in x for x in cho.group(1).split("; ")), m["body"]
            m = tin[TET.isoformat()]
            assert "mùng 1 Tết" in m["title"] and "Giờ xuất hành đẹp:" in m["body"] and "hướng " in m["body"]


def test_van_tot_ma_viec_khong_hop_thi_noi_ro():
    """Điểm cao mà không việc nào hợp: phải nói vì lịch chung, không để người đọc thấy hai điều trái nhau."""
    gap = 0
    for vn in _nguoi("nhan_vien", 6):
        for d in (date(2026, 12, 25) + MOT * i for i in range(60)):
            s = day_summary(vn.chart, d, vn)
            if s["score"] >= 58 and not s["viec"]["noi"]:
                gap += 1
                assert "nhưng theo lịch thì vướng " in s["chot"] or "nhưng chưa việc nào nổi hẳn lên" in s["chot"]
    assert gap


def test_ngay_kieng_khong_goi_viec_lon_la_nen():
    """Tam Nương, Nguyệt Kỵ: không gợi ý ký kết, mở hàng, mua món lớn, đi xa; «Chọn ngày» cũng không xếp vào ngày tốt."""
    lon = {"ky_hop_dong", "khai_truong", "chi_tien", "xuat_hanh"}
    kieng = 0
    for vn in _nguoi("kinh_doanh", 6) + _nguoi("nhan_vien", 6):
        for d in (date(2026, 12, 25) + MOT * i for i in range(60)):
            t = vn.lr.lich(d)
            if t["tam_nuong"] or t["nguyet_ky"]:
                kieng += 1
                v = vn.viec(d)
                assert not lon & {x["key"] for x in v["nen"]} and all(vn.cham(x, d)["score"] < 65 for x in lon)
            assert all(not vn.cham(x["key"], date.fromisoformat(x["ngay"]["date"]))["kieng"] for x in vn.viec(d)["cho"] if x["ngay"])
    assert kieng > 100
    c = Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8))
    for viec in ("cuoi_hoi", "khai_truong", "ky_hop_dong", "chi_tien"):
        assert not any(r["kieng"] for r in pick_days([c], viec, date(2026, 12, 25), 60)["top"])


def test_toi_ngay_hen_thi_nhac_lai():
    """Đã bảo chờ tới ngày nào thì tới ngày ấy việc đó phải có trong mục nên làm."""
    co = tong = 0
    for vn in _nguoi(None, 3) + _nguoi("kinh_doanh", 3) + _nguoi("hoc_sinh", 3, nam=(2003, 2008)):
        for d in (date(2026, 12, 25) + MOT * i for i in range(40)):
            for x in vn.viec(d)["cho"]:
                if x["ngay"]:
                    toi = {y["key"]: y for y in vn.viec(date.fromisoformat(x["ngay"]["date"]))["nen"]}
                    tong += 1
                    co += x["key"] in toi and toi[x["key"]]["hen"]
    assert co / tong > 0.98, (co, tong)


def test_kho_cau_ngay_nghi():
    k = kb()["van_ngay"]
    assert set(k["tet"]["cung"]) == set(k["cung"]) and set(k["nghi"]) == {"Quan Lộc", "Phụ Mẫu", "Nô Bộc"}
    for b in [*k["tet"]["cung"].values(), *k["tet"]["rieng"].values(), *k["nghi"].values()]:
        assert b["o"] and b["ngan"] and all(b[m] and all(c[0].isupper() and not c.endswith(".") and len(c) <= 90 for c in b[m]) for m in ("thuan", "binh", "giu"))


def test_cau_khuyen_khong_trai_voi_viec():
    """«Nên chờ: ký giấy tờ» thì ba câu bên dưới không được khuyên đi ký; «nên gặp sếp» thì không bảo hẹn sếp hôm khác."""
    for vn in _nguoi("nhan_vien", 5) + _nguoi("kinh_doanh", 5) + _nguoi(None, 3):
        for d in (date(2026, 12, 25) + MOT * i for i in range(60)):
            s = day_summary(vn.chart, d, vn)
            ket = s["viec"]["ket"]
            kem = viec_kem(vn, d, ket)
            for x in s["luan"]:
                assert not trai_viec(x["lam"], "giu" if x["tone"] < 0 else "thuan", {v for v in ket if ket[v] == "nen"}, kem), (d, x["lam"], ket)


def test_nguoi_da_ket_hon_khong_nhan_cau_cua_nguoi_dang_yeu():
    cam = re.compile(r"người ấy|người bạn thương|buổi hẹn|gặp mặt|người bạn để ý")
    for vn in _nguoi("nhan_vien", 8, "da_ket_hon"):
        for d in (date(2026, 12, 25) + MOT * i for i in range(60)):
            s = day_summary(vn.chart, d, vn)
            chu = " | ".join([x["lam"] for x in s["luan"] if x["cung"] == "Phu Thê"] + [g["nhan"] for g in vn.gio(d, s["viec"])])
            assert not cam.search(chu), (d, chu)


def test_cat_toc_khong_noi_nguoc():
    """Nguồn nào cũng kiêng, hoặc tiệm nghỉ Tết, thì không ghi là ngày bình thường."""
    for c in (Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8)), Chart(ChartInput("B", "nu", 1985, 9, 3, hour=20))):
        for i in range(60):
            r = haircut_today(c, date(2027, 1, 10) + MOT * i)
            assert r["avoid"] or "nguồn đều kiêng" not in r["reason"] or "Ngọc Hạp Ký" in r["reason"]
        assert all(haircut_today(c, TET + MOT * i)["avoid"] and "Tết" in haircut_today(c, TET + MOT * i)["reason"] for i in range(3))


def test_ngay_tot_nhat_khong_roi_vao_ngay_van_thap():
    """Trang Chọn ngày ghi rõ: vận riêng dưới 40 thì không xếp vào «tốt nhất». Phải đúng với mọi loại việc, cả ngày được hẹn ở Hôm nay."""
    for vn in _nguoi("nhan_vien", 3) + _nguoi("kinh_doanh", 3):
        tu = date(2026, 12, 25)
        for viec in PURPOSES:
            top = pick_days([vn.chart], viec, tu, 60, hc=vn.hoan_canh(tu))["top"]
            assert top and all(r["van_rieng"] >= 40 for r in top), (viec, [(r["date"], r["van_rieng"]) for r in top])
        for i in range(30):
            d = tu + MOT * i
            hen = [x["ngay"] for x in vn.viec(d)["cho"] if x["ngay"]] + [x["ngay"] for x in vn.tuan(d) if x["ngay"] and x["ngay"]["date"] != d.isoformat()]
            for x in hen:
                assert day_summary(vn.chart, date.fromisoformat(x["date"]), vn)["score"] >= 40, (d, x)


def test_khai_truong_ba_ngay_tet():
    """Người đi làm không được gợi ý khai trương lúc khách còn nghỉ Tết; nhà buôn bán thì mở hàng lấy ngày, có ghi rõ."""
    lam, buon = _nguoi("nhan_vien", 1)[0], _nguoi("kinh_doanh", 1)[0]
    for i in range(3):
        assert vuong("khai_truong", TET + MOT * i, lam.hoan_canh(TET)) and vuong("khai_truong", TET + MOT * i) and not vuong("khai_truong", TET + MOT * i, buon.hoan_canh(TET))
        assert "lấy ngày" in Picker([buon.chart], "khai_truong", hc=buon.hoan_canh(TET)).score_day(TET + MOT * i)["luu_y"]
    assert Picker([buon.chart], "khai_truong").score_day(TET + MOT * 5)["luu_y"] is None


def test_ly_do_cat_toc_cung_chieu_voi_ket_luan():
    for c in (Chart(ChartInput("A", "nam", 1990, 5, 15, hour=8)), Chart(ChartInput("B", "nu", 1985, 9, 3, hour=20)), Chart(ChartInput("C", "nu", 1992, 8, 21, hour=9))):
        for i in range(120):
            d = date(2026, 12, 1) + MOT * i
            r, day_du = haircut_today(c, d), HaircutPicker(c).score_day(d)
            chieu = {x["text"]: x["tone"] for x in day_du["reasons"]}.get(r["reason"], 0)
            assert r["reason"], d
            if r["avoid"]:
                assert chieu < 0 or not any(x["tone"] < 0 for x in day_du["reasons"]), (d, r)
            elif r["score"] >= 62:
                assert chieu > 0, (d, r)


def test_chon_ngay_gio_lam_duoc_va_trung_voi_hom_nay():
    """Không gợi ý ký hợp đồng lúc 1h sáng; giờ hợp nhất của một ngày phải đúng giờ «Hôm nay» nêu vào chính ngày ấy."""
    tu, trung = date(2026, 12, 25), 0
    for vn in _nguoi("nhan_vien", 3) + _nguoi("kinh_doanh", 2) + _nguoi(None, 1):
        for viec in PURPOSES:
            for r in chon_ngay([vn.chart], viec, tu, 60, vn.ctx)["top"]:
                assert r["gio"] and all(5 <= int(h["khung"].split("h")[0]) <= 21 for h in r["hours"]), (viec, r["hours"])
                nen = {x["key"]: x["gio"]["khung"] for x in vn.viec(date.fromisoformat(r["date"]))["nen"] if x["gio"]}
                if viec in nen:
                    trung += 1
                    assert nen[viec] == r["gio"], (viec, r["date"], nen, r["gio"])
    assert trung > 40


def test_ngay_diem_thap_khong_goi_la_tot_nhat():
    for vn in _nguoi("nhan_vien", 6):
        for viec in PURPOSES:
            top = pick_days([vn.chart], viec, date(2026, 12, 25), 30, hc=vn.hoan_canh(date(2026, 12, 25)))["top"]
            assert top and (len(top) == 1 or min(r["score"] for r in top) >= 50), (viec, [r["score"] for r in top])


def test_ngay_co_thu_dan_tranh_dung_viec_thi_khong_goi_la_tot_nhat():
    """Bành Tổ bách kỵ: Giáp không xuất tiền, Tỵ không đi xa, Dậu không hội khách, Hợi không cưới gả."""
    ky = {"chi_tien": ("can", 0), "xuat_hanh": ("chi", 5), "gap_go": ("chi", 9), "cuoi_hoi": ("chi", 11)}
    gap = 0
    for nam, thang, gio in ((1992, 8, 9), (1985, 3, 20), (2001, 11, 4)):
        c = Chart(ChartInput("A", "nu", nam, thang, 21, hour=gio))
        for viec, (loai, gt) in ky.items():
            kq = pick_days([c], viec, date(2026, 12, 25), 90)
            dinh = [r for r in kq["days"] if traditional(date.fromisoformat(r["date"]))[loai] == gt]
            gap += len(dinh)
            assert dinh and all(r["kieng"] and r["score"] < 65 for r in dinh)
            assert not {r["date"] for r in dinh} & {r["date"] for r in kq["top"]}
        # «hội khách» là đãi khách, không áp cho chuyện hẹn hò hay chuyện vợ chồng
        assert not any("kiêng họp khách" in x["ngan"] for r in pick_days([c], "tinh_cam", date(2026, 12, 25), 60)["days"] for x in r["reasons"])
    assert gap > 60


def test_viec_kem_hop_luon_kem_ly_do():
    for viec in ("nhan_vien", "kinh_doanh", "hoc_sinh"):
        for vn in _nguoi(viec, 2):
            for i in range(20):
                d = date(2026, 12, 25) + i * MOT
                assert all(re.search(r" \(.+\)$", x) for x in vn.viec(d)["kem"]), (d, vn.viec(d)["kem"])
