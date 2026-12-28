"""Lịch nhà mình: ngày giỗ, sinh nhật, việc cần nhớ. Ngày mẫu lấy từ các trang đã công bố (nguồn ở docs/KIEM_DUYET.md)."""
import random
from datetime import date, timedelta

import pytest

from tuvi import lich
from tuvi.chart import Chart, ChartInput
from tuvi.lunar import solar_to_lunar
from tuvi.nhac import DAI, DAI_TIEU_DE, nhieu_ngay
from tuvi.today import today_report

D = date.fromisoformat


def nho(**k):
    return lich.doc([{"id": "x", "loai": "gio", "ten": "ông nội", "lich": "am", "ngay": 10, "thang": 3, "nhac": [0, 1, 3], **k}])[0]


def lan(n, tu, den):
    return [d.isoformat() for d in lich.cac_lan(n, D(tu), D(den))]


@pytest.mark.parametrize("ngay, thang, nam_am, duong", [
    # lichamgiadinh.com
    (10, 3, 2027, "2027-04-16"), (10, 3, 2028, "2028-04-04"), (10, 3, 2029, "2029-04-23"), (10, 3, 2030, "2030-04-12"), (10, 3, 2031, "2031-04-01"),
    (15, 7, 2026, "2026-08-27"), (15, 7, 2027, "2027-08-16"), (15, 7, 2028, "2028-09-03"),
    (10, 5, 2028, "2028-06-02"),                                                        # năm có hai tháng 5: làm ở tháng đầu
    (30, 2, 2026, "2026-04-16"), (30, 2, 2027, "2027-04-06"), (30, 12, 2026, "2027-02-05"), (30, 12, 2027, "2028-01-25"),   # tháng thiếu thì ngày 29
    # cochay.vn
    (1, 12, 2026, "2027-01-08"), (23, 12, 2026, "2027-01-30"), (15, 1, 2027, "2027-02-20"), (15, 8, 2027, "2027-09-15"), (15, 10, 2027, "2027-11-12"),
])
def test_ngay_gio_da_cong_bo(ngay, thang, nam_am, duong):
    assert lich.am_sang_duong(ngay, thang, nam_am) == D(duong)
    assert duong in lan(nho(ngay=ngay, thang=thang), f"{duong[:4]}-01-01", f"{duong[:4]}-12-31")


def test_nam_duong_co_hai_lan_hoac_khong_lan():
    assert lan(nho(ngay=15, thang=11), "2026-01-01", "2026-12-31") == ["2026-01-03", "2026-12-23"]
    assert lan(nho(ngay=25, thang=11), "2027-01-10", "2029-01-31") == ["2027-12-22", "2029-01-09"]          # cả năm 2028 không có


def test_mat_trong_thang_nhuan():
    n = nho(ngay=10, thang=6, nam=2025, nhuan=True)                 # mất mùng 10 tháng 6 nhuận, tức 3/8/2025
    assert n.nhuan and lich.am_sang_duong(10, 6, 2025, True) == D("2025-08-03")
    assert lich.lan_toi(n, D("2025-08-04")) == D("2026-07-23")
    assert lich.dem_du_thang(n, D("2026-07-23")) is None            # từ tháng 6 nhuận tới tháng 6 năm sau vừa đủ 12 tháng
    assert not nho(ngay=10, thang=7, nam=2025, nhuan=True).nhuan    # năm ấy không nhuận tháng 7


@pytest.mark.parametrize("ngay, thang, mat, gio, som", [
    (10, 3, 2025, "2026-04-26", "2026-03-28"), (10, 3, 2025, "2027-04-16", "2027-03-17"), (10, 9, 2026, "2028-10-27", "2028-09-28"),   # lichamgiadinh.com
    (9, 10, 2018, "2020-11-23", (9, 9, 2020, False)), (5, 3, 2022, "2023-04-24", (5, 2, 2023, True)), (5, 7, 2024, "2025-08-27", (5, 6, 2025, True)),   # Giác Ngộ
])
def test_gio_dau_gio_het_dem_du_thang(ngay, thang, mat, gio, som):
    n, d = nho(ngay=ngay, thang=thang, nam=mat), D(gio)
    assert lich.lan_toi(n, d - timedelta(days=40)) == d
    assert lich.dem_du_thang(n, d) == (D(som) if isinstance(som, str) else lich.am_sang_duong(*som))
    m = lich.mo_ta(n, d)
    assert ("giỗ đầu" if d.year - mat < 2 else "giỗ hết") in m["ten"].lower() and "đếm đủ" in m["ghi_chu"]


def test_gio_thuong_khong_doi_vi_thang_nhuan():
    n = nho(ngay=9, thang=10, nam=2015)
    assert all(lich.dem_du_thang(n, d) is None for d in lich.cac_lan(n, D("2018-06-01"), D("2030-01-01")))
    assert lich.mo_ta(n, lich.lan_toi(n, D("2020-06-01")))["phu"] == "lần thứ 5"


def test_khop_voi_do_tung_ngay():
    """Cách tính nhanh phải ra đúng ngày mà lịch từng ngày cho: ngày âm ấy của tháng thường, tháng thiếu thì ngày 29."""
    r = random.Random(11)
    for nam in r.sample(range(1930, 2095), 25):
        that = {}
        d = date(nam, 1, 15)
        while d < date(nam + 1, 2, 25):
            l = solar_to_lunar(d.day, d.month, d.year)
            if l.year == nam and not l.leap:
                that[l.day, l.month] = d
            d += timedelta(days=1)
        for thang in range(1, 13):
            for ngay in (1, r.randint(2, 28), 29, 30):
                assert lich.am_sang_duong(ngay, thang, nam) == that.get((ngay, thang), that.get((29, thang))), (ngay, thang, nam)


def test_lap_lai():
    ram = nho(loai="viec", ten="Rằm", ngay=15, lap="thang", thang=None)
    assert lan(ram, "2028-05-20", "2028-08-31") == ["2028-06-07", "2028-07-07", "2028-08-05"]       # có cả rằm tháng 5 nhuận
    assert lan(nho(loai="viec", ten="Nộp tiền nhà", lich="duong", ngay=31, lap="thang"), "2027-01-15", "2027-05-01") == ["2027-01-31", "2027-02-28", "2027-03-31", "2027-04-30"]
    assert lan(nho(loai="sinh_nhat", ten="Lan", lich="duong", ngay=29, thang=2, nam=1996), "2026-01-01", "2028-12-31") == ["2026-02-28", "2027-02-28", "2028-02-29"]
    mot = nho(loai="viec", ten="Tái khám", lich="duong", ngay=5, thang=1, nam=2027, lap="mot_lan")
    assert lich.lan_toi(mot, D("2026-12-28")) == D("2027-01-05") and lich.lan_toi(mot, D("2027-01-06")) is None
    ds = lich.sap_toi([mot, ram], D("2027-01-06"))
    assert [x["con"] for x in ds] == [16, None] and ds[1]["ten"] == "Tái khám"
    assert lich.lan_toi(nho(loai="ky_niem", ten="Ngày cưới", lich="duong", nam=2031), D("2026-12-28")) == D("2031-03-10")


def test_sinh_nhat_khong_co_truoc_khi_sinh():
    n = nho(loai="sinh_nhat", ten="Bi", lich="duong", ngay=10, thang=3, nam=2026)
    assert lan(n, "2025-01-01", "2028-01-01") == ["2027-03-10"] and lich.mo_ta(n, D("2027-03-10"))["phu"] == "tròn 1 tuổi"


@pytest.mark.parametrize("sai, cau", [
    ({"ten": "  "}, "tên"), ({"ngay": 31}, "Ngày"), ({"thang": 13}, "Ngày hoặc tháng"), ({"ngay": "5"}, "số"), ({"loai": "la"}, "hợp lệ"),
    ({"loai": "viec", "lap": "mot_lan"}, "năm"), ({"lich": "duong", "ngay": 31, "thang": 4}, "không có ngày 31"),
    ({"lich": "duong", "ngay": 29, "thang": 2, "nam": 2027}, "không có ngày 29"), ({"loai": "viec", "lap": "mot_lan", "ngay": 30, "thang": 2, "nam": 2026}, "29 ngày"),
])
def test_bao_loi_de_hieu(sai, cau):
    with pytest.raises(ValueError, match=cau):
        nho(**sai)
    with pytest.raises(ValueError, match="tối đa"):
        lich.doc([{}] * (lich.TOI_DA + 1))


def test_doi_ngay():
    r = lich.doi_ngay("duong", 3, 8, 2025)
    assert r["am"] == {"ngay": 10, "thang": 6, "nam": 2025, "nhuan": True} and r["thu"] == "Chủ Nhật" and r["nam_am"] == "Ất Tị"
    assert lich.doi_ngay("am", 10, 6, 2025, True)["date"] == "2025-08-03"
    for sai in (("am", 30, 2, 2026), ("am", 1, 7, 2025, True), ("duong", 31, 4, 2026)):
        with pytest.raises(ValueError):
            lich.doi_ngay(*sai)


A = Chart(ChartInput("Trần Minh", "nam", 1990, 5, 15, hour=8))


def test_lich_thang_cung_so_voi_hom_nay():
    n = [nho(thang=11, ngay=20), nho(loai="sinh_nhat", ten="Lan", lich="duong", ngay=28, thang=12, nam=1996)]
    ngay = lich.thang_lich(A, 2026, 12, n)
    assert len(ngay) == 31 and ngay[0]["date"] == "2026-12-01" and ngay[-1]["date"] == "2026-12-31"
    for x in ngay:
        r = today_report(A, D(x["date"]))
        assert (x["score"], x["am"], x["truc"], x["hoang_dao"]) == (r["score"], r["lunar"]["day"], r["lich"]["truc"], r["lich"]["hoang_dao"]), x["date"]
    d28 = ngay[27]
    assert (d28["am"], d28["am_thang"], d28["nam_am"]) == (20, 11, "Bính Ngọ") and [x["ten"] for x in d28["nho"]] == ["Giỗ ông nội", "Sinh nhật Lan"]
    assert ngay[23]["le"] == "Đêm Giáng sinh" and lich.thang_lich(A, 2027, 1)[29]["le"] == "Ông Công, ông Táo"
    assert all(x["score"] is None for x in lich.thang_lich(A, 1990, 4)) and lich.thang_lich(A, 1990, 5)[14]["score"] is not None


def test_le_am_lich():
    le = {x["date"]: x["le"] for m in range(1, 13) for x in lich.thang_lich(A, 2028, m) if x["le"]}
    assert le["2028-05-28"] == "Tết Đoan Ngọ" and list(le.values()).count("Tết Đoan Ngọ") == 1             # tháng 5 nhuận không có Đoan Ngọ lần hai
    assert {"Rằm tháng Giêng", "Tết Hàn thực", "Lễ Phật Đản", "Vu Lan, rằm tháng Bảy", "Tết Trung thu", "Tết Hạ Nguyên", "Ông Công, ông Táo"} <= set(le.values())


def test_loi_nhac_co_ngay_can_nho():
    tu, n = D("2027-08-10"), [nho(ngay=15, thang=7, nam=2020, nhac=[0, 1, 3]), nho(loai="sinh_nhat", ten="Lan", lich="duong", ngay=16, thang=8, nam=1996, nhac=[0, 3])]
    thuong, co = nhieu_ngay(A, tu, 10), nhieu_ngay(A, tu, 10, nho=n)
    assert co["2027-08-16"]["title"] == "Minh, T2 16/08: giỗ ông nội, sinh nhật Lan"
    assert co["2027-08-15"]["body"].startswith("Mai giỗ ông nội, chiều nay cúng tiên thường nếu nhà có lệ.")
    assert co["2027-08-13"]["body"].startswith("Còn 3 ngày tới giỗ ông nội (T2 16/08, 15/7 âm).") and "sinh nhật Lan" in co["2027-08-13"]["body"]
    doi = {d for d in thuong if thuong[d] != co[d]}
    assert doi == {"2027-08-13", "2027-08-15", "2027-08-16"}                                              # ngày khác không bị đụng tới
    assert nhieu_ngay(A, tu, 10, nho=n, nho_cu=[]) == {d: co[d] for d in sorted(doi)}                       # chỉ tính lại ngày phải đổi
    assert nhieu_ngay(A, tu, 10, nho=n[:1], nho_cu=n) == {d: nhieu_ngay(A, tu, 10, nho=n[:1])[d] for d in ("2027-08-13", "2027-08-16")}


def test_loi_nhac_van_vua_man_hinh():
    dai = "W" * 28
    n = [nho(ten=dai, ngay=d, thang=1, nam=2026, nhac=[0, 1, 3, 7]) for d in range(1, 16)] + [nho(loai="sinh_nhat", ten=dai, lich="duong", ngay=d, thang=2, nhac=[0, 1, 3, 7]) for d in range(1, 29)]
    for d, x in nhieu_ngay(A, D("2027-01-25"), 40, nho=n).items():
        assert len(x["title"]) <= DAI_TIEU_DE and len(x["body"]) <= DAI and x["body"], (d, x)


def test_bao_truoc_lam_som_vi_thang_nhuan():
    b = lich.bang_nhac([nho(nam=2025)], D("2026-03-01"), 90)
    assert "làm sớm T7 28/03" in b[D("2026-03-21")]["sap"][0][0] and b[D("2026-04-26")]["nay"] == ["giỗ đầu ông nội"]
    assert lich.bang_nhac([nho(nam=2025, nhac=[])], D("2026-03-01"), 90) == {}


def test_ten_go_kem_chu_gio():
    """Gõ «Giỗ ông nội» thì vẫn hiện «Giỗ ông nội», không thành «Giỗ giỗ ông nội»."""
    ten = lambda loai, t: lich.mo_ta(lich.doc([{"id": "a", "loai": loai, "ten": t, "lich": "am", "ngay": 15, "thang": 7, "nam": 2000, "lap": "nam", "nhac": []}])[0], date(2027, 8, 16))["ten"]
    assert {ten("gio", t) for t in ("ông nội", "Giỗ ông nội", "đám giỗ ông nội", "Ngày giỗ  ông nội")} == {"Giỗ ông nội"}
    assert ten("sinh_nhat", "Sinh nhật mẹ") == ten("sinh_nhat", "mẹ") == "Sinh nhật mẹ" and ten("ky_niem", "Giỗ Tổ") == "Giỗ Tổ"
    with pytest.raises(ValueError):
        lich.doc([{"id": "a", "loai": "gio", "ten": "Giỗ ", "lich": "am", "ngay": 15, "thang": 7, "lap": "nam", "nhac": []}])
