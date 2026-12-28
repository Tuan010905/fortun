"""Trang Tết: tuổi xông đất, lịch việc cần làm, lời nhắc lễ Tết."""
import re
from datetime import date, timedelta
from random import Random

import pytest

from tuvi import lich, tet, xongdat
from tuvi.chart import Chart, ChartInput, nam_sinh_am
from tuvi.combos import Context
from tuvi.constants import CHI, GIO_KHUNG
from tuvi.interpret import kb
from tuvi.ngaynghi import mung_mot, ngay_nghi, ong_tao
from tuvi.nhac import DAI, nhieu_ngay
from tuvi.today import today_report
from tuvi.viecngay import ViecNgay, gio_da_ghi, tu_gio
from tuvi.xongdat import MUC, Tuoi, quan_he_can, quan_he_chi, quan_he_menh, xet

MOT, M1 = timedelta(days=1), date(2027, 2, 6)
VIEC = {"chot_viec": "gap_sep", "ky_don": "ky_hop_dong", "nop_ho_so": "phong_van", "thu_tien": "thu_tien", "nhap_hang": "chi_tien", "mua_lon": "chi_tien",
        "bieu_tet": "gap_go", "don_nha": "don_nha", "ve_que": "xuat_hanh", "lay_ngay": "khai_truong", "mo_ban": "khai_truong", "de_xuat": "gap_sep",
        "tim_viec": "phong_van", "hop_mat": "gap_go", "hoc_lai": "hoc_tap"}
LE = {"ong_tao", "tao_mo", "giao_thua", "hoa_vang", "than_tai", "ram_gieng"}


def _nguoi(y, viec=None, thang=5, ngay=15, gio=8, gt="nam", **them):
    c = Chart(ChartInput("Trần Văn Thử", gt, y, thang, ngay, hour=gio))
    return c, Context.from_dict({"cong_viec": viec, **them} if viec or them else None)


def _ds(y, viec=None, nay=date(2026, 12, 28), gio=9, **kw):
    c, ctx = _nguoi(y, viec, **kw)
    return {x["key"]: x for x in tet.ke_hoach(c, nay, gio, ctx)["viec"]}


# ---------------- Ngày Tết ----------------
def test_ngay_tet_va_30_tet():
    # báo Việt Nam đều ghi: từ 2025 tới 2032 không có ngày 30 Tết, 2033 có lại
    chap = {n: lich._am(mung_mot(n) - MOT).day for n in range(2024, 2034)}
    assert chap == {2024: 30, **{n: 29 for n in range(2025, 2033)}, 2033: 30}
    assert [mung_mot(n).isoformat() for n in (2026, 2027, 2028, 2030)] == ["2026-02-17", "2027-02-06", "2028-01-26", "2030-02-02"]
    assert ong_tao(2027) == date(2027, 1, 30)


def test_nam_tet_doi_sau_ram():
    assert tet.nam_tet(date(2026, 12, 28)) == 2027 and tet.nam_tet(M1 + 14 * MOT) == 2027 and tet.nam_tet(M1 + 15 * MOT) == 2028
    assert tet.tom_tat(date(2026, 12, 8))["hien"] and not tet.tom_tat(date(2026, 12, 7))["hien"] and not tet.tom_tat(date(2027, 5, 1))["hien"]
    t = tet.tom_tat(date(2026, 12, 28))
    assert (t["ten"], t["con"], t["mung_mot"]) == ("Đinh Mùi", 40, "2027-02-06")


def test_dau_trang():
    c, ctx = _nguoi(1998, "nhan_vien")
    t = tet.ke_hoach(c, date(2026, 12, 28), 9, ctx)["tet"]
    assert t["menh"] == "Thiên Hà Thủy" and t["chi"] == "Mùi" and t["giao_thua"] == {"date": "2027-02-05", "thu": "Thứ Sáu", "chap": 29}
    assert t["nghi"] == {"tu": "2027-02-04", "den": "2027-02-10", "so": 7, "chinh_thuc": True}
    assert not tet.ke_hoach(c, date(2027, 12, 28), 9, ctx)["tet"]["nghi"]["chinh_thuc"]


# ---------------- Xông đất ----------------
# Bảng của xemlicham.com cho Tết Đinh Mùi 2027, người sinh 1950–2008: (rất hợp, hợp, cũng chọn được)
MAU = {
    1962: ([1954, 1966, 1970, 1971, 1982, 1983, 1990, 2007], [1959, 2002], [1952, 1962, 1974, 1975, 2000, 2005]),
    1970: ([1954, 1962, 1963, 1966, 1975, 1990], [1950, 1974, 1998, 1999, 2002], [1982, 1992]),
    1979: ([1951, 1954, 1959, 1978, 1990, 2002], [1966, 1987, 1995, 1999, 2007], [1950, 1964, 1980, 1988, 1989]),
    1985: ([1953, 1960, 1984, 1993, 1996, 2005], [1969, 1972, 1977, 2001], [1962, 1974, 1975, 1992, 2004]),
    1988: ([1980, 1981, 1996, 2005], [1956, 1957, 1972, 1993, 2004, 2008], [1950, 1953, 1959, 1966, 1983, 1988, 1989, 2002]),
    1989: ([1980, 1981, 2004], [1956, 1957, 1992, 2005], [1952, 1964, 1966, 1972, 1982, 1988, 1989, 2002]),
    1990: ([1962, 1970], [1950, 1982, 1986, 1998], [1965, 1992, 1995, 2000]),
    1992: ([1952, 1953, 1977, 1984, 2000, 2001], [1960, 1972, 1976, 1989, 1996], [1954, 1975, 1982, 1992, 2004, 2005]),
    1998: ([1954, 1970, 1971, 1978, 1990], [1959, 1966, 1983, 1995, 2002, 2006, 2007], [1963, 1993, 2000]),
}


@pytest.mark.parametrize("chu", sorted(MAU))
def test_xong_dat_khop_bang_tham_khao(chu):
    r = {y: xet(Tuoi(y), Tuoi(chu), Tuoi(2027))["muc"] for y in range(1950, 2009)}
    assert tuple([y for y in r if r[y] == m] for m in ("rat_hop", "hop", "duoc")) == MAU[chu]
    # nên tránh: xung tuổi gia chủ, xung năm Mùi (Sửu), đang năm tuổi (Mùi)
    xung = CHI[(CHI.index(Tuoi(chu).ten.split()[1]) + 6) % 12]
    assert {Tuoi(y).ten.split()[1] for y in r if r[y] == "tranh"} == {xung, "Sửu", "Mùi"}


def test_quan_he():
    ten = lambda a, b: quan_he_chi(CHI.index(a), CHI.index(b))[0]
    assert [ten(*x) for x in (("Tý", "Ngọ"), ("Tý", "Sửu"), ("Tý", "Thìn"), ("Tý", "Mùi"), ("Tý", "Mão"), ("Tý", "Dậu"), ("Tý", "Tý"), ("Tý", "Dần"))] == \
        ["xung", "lục hợp", "tam hợp", "hại", "hình", "phá", "", ""]
    assert ten("Tị", "Thân") == ten("Dần", "Hợi") == "lục hợp"          # vừa hợp vừa hình, phá thì tính là hợp
    assert ten("Sửu", "Mùi") == ten("Dần", "Thân") == "xung"
    for a in range(12):
        for b in range(12):
            assert quan_he_chi(a, b) == quan_he_chi(b, a)
    can = "Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý".split()
    for a, b in (("Giáp", "Kỷ"), ("Ất", "Canh"), ("Bính", "Tân"), ("Đinh", "Nhâm"), ("Mậu", "Quý")):
        assert quan_he_can(can.index(a), can.index(b)) == ("hợp", 1)
    for a, b in (("Giáp", "Mậu"), ("Canh", "Giáp"), ("Nhâm", "Bính"), ("Đinh", "Tân"), ("Quý", "Đinh")):
        assert quan_he_can(can.index(a), can.index(b)) == ("khắc", -1)
    # mệnh nào của ai phải nói đúng
    assert quan_he_menh("Kim", "Thủy", "gia chủ") == ("mệnh Kim sinh cho mệnh Thủy của gia chủ", 1)
    assert quan_he_menh("Thủy", "Kim", "gia chủ") == ("mệnh Kim của gia chủ sinh cho mệnh Thủy", 1)
    assert quan_he_menh("Hỏa", "Kim", "gia chủ") == ("mệnh Hỏa khắc mệnh Kim của gia chủ", -1)
    assert quan_he_menh("Kim", "Hỏa", "gia chủ") == ("mệnh Hỏa của gia chủ khắc mệnh Kim", -1)
    ly = [x["text"] for x in xet(Tuoi(1982), Tuoi(1990), Tuoi(2027))["ly_do"]]
    assert ly == ["tuổi Tuất tam hợp với tuổi Ngọ của gia chủ", "mệnh Thổ của gia chủ khắc mệnh Thủy", "tuổi Tuất kỵ nhẹ với năm Mùi (tương hình)",
                  "cùng mệnh Thủy với năm Mùi", "can Nhâm hợp can Đinh của năm Mùi"]
    # can nào khắc can nào cũng vậy: Giáp khắc Mậu, Canh khắc Giáp
    can = lambda khach, chu: [x["text"] for x in xet(Tuoi(khach), Tuoi(chu), Tuoi(2027))["ly_do"] if x["text"].startswith("can ") and "gia chủ" in x["text"]]
    assert can(1988, 1964) == ["can Giáp của gia chủ khắc can Mậu"] and can(1990, 1964) == ["can Canh khắc can Giáp của gia chủ"]


def test_xong_dat_ca_nha():
    r = tet.xong_dat(1990, date(2026, 12, 28), [("Lan", 1992), ("Bố", 1960), ("Con", 2027)])
    assert [(x["ho_ten"], x["muc"]) for x in r["nha"]] == [("Lan", "duoc"), ("Bố", "tranh")]        # chưa sinh trước Tết thì không kể
    assert r["nha"][1]["tranh"] == ["xung tuổi Ngọ của gia chủ"] and r["chu"]["ban_than"] == []
    assert r["gio"] == ["7h–9h", "9h–11h"] and set(r["muc"]) == set(MUC)
    assert r["goi_y"]["rat_hop"][0] == 1962 and all(18 <= 2027 - y + 1 <= 80 for ds in r["goi_y"].values() for y in ds)
    assert {x["nam"] for x in r["bang"]} == set(range(2027 - xongdat.TUOI_BANG, 2027))
    assert tet.xong_dat(1979, date(2026, 12, 28))["chu"]["ban_than"] == ["đang năm tuổi Mùi"]
    assert tet.xong_dat(1985, date(2026, 12, 28))["chu"]["ban_than"] == ["tuổi Sửu xung năm Mùi"]
    with pytest.raises(ValueError):
        tet.xong_dat(2027, date(2026, 12, 28))


def test_ly_do_khong_noi_nguoc_xep_hang():
    for chu in range(1950, 2005, 3):
        for x in tet.xong_dat(chu, date(2026, 12, 28))["bang"]:
            tot = sum(1 for y in x["ly_do"] if y["tone"] > 0)
            assert x["muc"] in MUC and bool(x["tranh"]) == (x["muc"] == "tranh")
            if x["muc"] in ("rat_hop", "hop"):
                assert tot and any(y["tone"] > 0 and y["chu"] and "hợp với tuổi" in y["text"] for y in x["ly_do"]), x


def test_nam_sinh_am_khop_la_so():
    r = Random(3)
    for _ in range(80):
        i = ChartInput("A", "nam", r.randint(1930, 2025), r.randint(1, 12), r.randint(1, 28), hour=r.choice([0, 9, 23]), calendar=r.choice(["duong", "am"]))
        assert nam_sinh_am(i) == Chart(i).lunar_year


# ---------------- Lịch Tết ----------------
@pytest.mark.parametrize("hat", range(6))
def test_lich_tet_khong_tu_mau_thuan(hat):
    r = Random(hat)
    for _ in range(4):
        y = r.choice([1950, 1962, 1975, 1985, 1990, 1998, 2002, 2010, 2016, 2022])
        c, ctx = _nguoi(y, r.choice([None, "nhan_vien", "quan_ly", "kinh_doanh", "tu_do", "chua_di_lam", "nghi_huu"]) if y < 2006 else None,
                        r.randint(1, 12), r.randint(1, 28), r.randint(0, 23), r.choice(["nam", "nu"]))
        vn, m1 = ViecNgay(c, ctx), mung_mot(nam := r.choice([2026, 2027, 2028, 2030]))
        for lech in (-40, -9, -3, 0, 4, 14):
            nay, gio = m1 + lech * MOT, r.choice([None, 7, 14, 20])
            ds, da, ve = tet.ke_hoach(c, nay, gio, ctx)["viec"], set(), None
            tet_ngay = {x["date"]: [z for z in x["dong"] if not z["de_y"]] for x in ds if x["key"].startswith("mung")}
            for x in ds:
                d = date.fromisoformat(x["date"])
                assert d >= nay and -36 <= (d - m1).days <= 30 and (not x["ghi"] or len(x["ghi"]) <= 30), x
                if x["key"].startswith("mung"):
                    h = [GIO_KHUNG.index(z["khung"]) for z in x["dong"]]
                    assert h == sorted(set(h)), x
                    di = [next((i for i, z in enumerate(x["dong"]) if t in z["ten"].lower()), None) for t in ("ra khỏi nhà", "chúc tết")]
                    assert None in di or di[0] <= di[1], x
                    continue
                if x["khung"]:
                    k = x["date"], x["khung"].split(" hoặc ")[0]
                    assert k not in da, x
                    da.add(k)
                    if x["key"] == "lay_ngay":          # ra khỏi nhà rồi mới mở hàng, và không trùng giờ đi chúc Tết
                        h = GIO_KHUNG.index(x["khung"])
                        assert all(GIO_KHUNG.index(z["khung"]) != h and (GIO_KHUNG.index(z["khung"]) < h or "khỏi nhà" not in z["ten"]) for z in tet_ngay[x["date"]]), x
                if v := VIEC.get(x["key"]):
                    tu = tu_gio(gio) if d == nay else 0
                    co = vn._chon_viec(d, tu)[1].get(v)
                    assert vn.lam_duoc(v, d) and (not co or x["khung"] in (co["khung"], None)), x
                    assert "không có ngày thật hợp" in x["vi"] or vn.dung_duoc(v, d), x
                else:
                    assert x["key"] in LE | {"cat_toc"}
                if x["key"] == "ve_que":
                    ve = x["date"]
            if ve and lech == -40:
                assert all(x["date"] <= ve for x in ds if x["key"] in ("don_nha", "cat_toc", "bieu_tet", "thu_tien", "tao_mo"))


def test_dung_viec_cua_tung_nguoi():
    nv, bb, huu, hs, be, tv = (_ds(*a) for a in ((1998, "nhan_vien"), (1990, "kinh_doanh"), (1955,), (2012,), (2023,), (2001, "chua_di_lam")))
    assert {"chot_viec", "de_xuat", "thu_tien"} <= set(nv) and not {"mo_ban", "lay_ngay", "nhap_hang", "than_tai"} & set(nv)
    assert {"nhap_hang", "ky_don", "mo_ban", "than_tai"} <= set(bb) and not {"chot_viec", "de_xuat", "mua_lon"} & set(bb)
    assert "hop_mat" in huu and not {"chot_viec", "de_xuat", "thu_tien", "tim_viec"} & set(huu)
    assert {"nop_ho_so", "tim_viec"} <= set(tv) and not {"mua_lon", "thu_tien", "chot_viec"} & set(tv)
    assert "hoc_lai" in hs and "don_nha" in hs and not (LE | {"mua_lon", "thu_tien", "bieu_tet"}) & set(hs)
    # người còn nhỏ: giờ đi lại theo bố mẹ, không có ngày về quê, giờ xuất hành riêng
    assert all(x["tom"] == "Đi theo giờ của bố mẹ" and not x["ghi"] for k, x in {**be, **hs}.items() if k.startswith("mung"))
    assert not any("khỏi nhà" in z["ten"] or "chúc Tết" in z["ten"] for x in (*be.values(), *hs.values()) for z in x.get("dong", ()))
    assert set(be) == {"cat_toc", "mung_1", "mung_2", "mung_3"} and "ve_que" not in hs and be["cat_toc"]["ten"] == "Cắt tóc cho bé"
    assert int(be["cat_toc"]["khung"].split("h")[0]) < 17
    assert all(ngay_nghi(date.fromisoformat(nv[k]["date"])) for k in ("bieu_tet", "ve_que", "don_nha"))
    c, ctx = _nguoi(2012)
    assert "hồ sơ người lớn" in tet.ke_hoach(c, date(2026, 12, 28), 9, ctx)["ghi"]


def test_mo_hang():
    bb = _ds(1990, "kinh_doanh")
    assert M1 + 3 * MOT <= date.fromisoformat(bb["mo_ban"]["date"]) <= M1 + 11 * MOT
    # cả tháng Giêng tiền bạc của người này yếu: nói thẳng, kèm cách làm
    assert "không có ngày thật hợp" in bb["mo_ban"]["vi"] and "nhập ít một" in bb["mo_ban"]["luu_y"] and "mùng 9" in bb["mo_ban"]["luu_y"]
    quen = {x["ngay"]: x for x in bb["mo_ban"]["quen"]}
    assert quen["Mùng 9"]["vi"] == "ngày xung tuổi bạn" and quen["Mùng 9"]["ket"] == "cho" and all(x["vi"] for x in quen.values())
    td = _ds(1986, "tu_do")
    assert td["mo_ban"]["ten"] == "Nhận việc trở lại"


def test_mo_app_sat_ngay():
    # chiều 30 Tết: việc đã qua không còn hiện, việc hôm nay chỉ nêu giờ còn kịp
    ds = _ds(1998, "nhan_vien", M1 - MOT, 14)
    assert "ong_tao" not in ds and "chot_viec" not in ds and ds["giao_thua"]["date"] == "2027-02-05"
    assert all(not x["khung"] or int(x["khung"].split("h")[0]) >= 13 for x in ds.values() if x["date"] == "2027-02-05")
    assert not {"mung_1", "mung_2", "giao_thua"} & set(_ds(1998, "nhan_vien", M1 + 2 * MOT, 9))
    assert set(_ds(1998, "nhan_vien", M1 + 14 * MOT, 20)) == {"de_xuat"}
    with pytest.raises(ValueError):
        tet.ke_hoach(_nguoi(2027)[0], date(2026, 12, 28))


def test_cau_chu_du():
    k = kb()["tet"]
    assert len(k["hanh_khien"]) == 12 and len(k["mung"]) == 3 and set(k["viec"]) == set(VIEC) | LE | {"cat_toc"}
    assert "Tống Vương" in _ds(1998)["giao_thua"]["lam"] and "Mùi" in _ds(1998)["giao_thua"]["lam"]
    assert all({"ten", "ghi", "lam"} <= set(v) and all("chung" in v[x] for x in v) for v in k["viec"].values())


# ---------------- Lời nhắc ----------------
def test_nhac_le_khop_trang_tet():
    c, ctx = _nguoi(1990, "kinh_doanh")
    tin, ds = nhieu_ngay(c, date(2027, 1, 28), 26, ctx), _ds(1990, "kinh_doanh")
    for ngay, key in (("2027-01-29", "ong_tao"), ("2027-01-30", "ong_tao"), ("2027-02-14", "than_tai"), ("2027-02-19", "ram_gieng")):
        assert ds[key]["khung"] in tin[ngay]["body"], (ngay, tin[ngay])
    assert "Đêm nay giao thừa" in tin["2027-02-05"]["body"] and all(len(x["body"]) <= DAI for x in tin.values())
    # đã tự ghi vào Lịch thì không báo hai lần; người còn nhỏ thì không nhắc chuyện cúng
    nho = lich.doc([{"id": "1", "loai": "viec", "ten": "Cúng ông Táo 11h–13h", "lich": "duong", "ngay": 30, "thang": 1, "nam": 2027, "lap": "mot_lan", "nhac": [0, 1]}])
    assert all("nhà cúng ông Táo" not in x["body"] for x in nhieu_ngay(c, date(2027, 1, 29), 2, ctx, 7, nho).values())
    assert all("cúng" not in x["body"] for x in nhieu_ngay(_nguoi(2012)[0], date(2027, 1, 29), 22).values())


def test_ba_ngay_tet_ra_khoi_nha_roi_moi_chuc_tet():
    r = Random(1)
    for _ in range(12):
        c, ctx = _nguoi(r.choice([1955, 1980, 1998, 2012]), None, r.randint(1, 12), r.randint(1, 28), r.randint(0, 23))
        vn = ViecNgay(c, ctx)
        for i in range(3):
            for gio in (None, 9, 13, 16, 19):
                xh, g = vn.xuat_hanh(M1 + i * MOT, tu_gio(gio)), vn.gio_viec("gap_go", M1 + i * MOT, tu_gio(gio))
                assert not xh or not g or g["qua"] or CHI.index(xh["chi"]) <= g["h"]
                ct = vn.viec(M1 + i * MOT, gio)["can_than"]             # giờ xuất hành không thể vừa là giờ phải để ý
                assert not xh or not ct or ct["khung"] != xh["khung"]


def test_ghi_ca_lich_tet_khong_trung_gio():
    """Bấm «Ghi cả vào Lịch»: Hôm nay không xếp việc khác vào giờ đã ghi, lời nhắc không nói hai lần, cũng không nói ngược lại việc đã ghi."""
    r, nay = Random(3), M1 - 40 * MOT
    for _ in range(10):
        c, ctx = _nguoi(r.choice([1955, 1965, 1975, 1985, 1992, 2000]), r.choice(["nhan_vien", "kinh_doanh", "tu_do", "nghi_huu"]), r.randint(1, 12), r.randint(1, 28), r.randint(0, 23),
                        r.choice(["nam", "nu"]), hon_nhan=r.choice(["doc_than", "da_ket_hon"]))
        ke = [x for x in tet.ke_hoach(c, nay, None, ctx)["viec"] if x["ghi"]]
        ds = lich.doc([{"id": str(i), "loai": "viec", "ten": x["ghi"], "lich": "duong", "ngay": (d := date.fromisoformat(x["date"])).day, "thang": d.month, "nam": d.year,
                        "lap": "mot_lan", "nhac": [1, 0]} for i, x in enumerate(ke)])
        tin = nhieu_ngay(c, nay, 75, ctx, 7, ds)
        for ngay in sorted({x["date"] for x in ke}):
            theo = [x for x in ke if x["date"] == ngay]
            kin = {h for x in theo for h in gio_da_ghi(x["ghi"])}
            rep = today_report(c, date.fromisoformat(ngay), 7, ctx, ds)["viec"]
            assert not any(x["gio"] and x["gio"]["h"] in kin and not x["ghi"] for x in rep["nen"]), (ngay, theo)
            assert not rep["can_than"] or CHI.index(rep["can_than"]["chi"]) not in kin, (ngay, theo)
            t = tin[ngay]["title"] + ". " + re.sub(r"Mai «[^»]*»\.|Nên chờ:[^.]*\.", "", tin[ngay]["body"])
            assert len(re.findall(r"xuất hành", t, re.I)) <= 1 and len(tin[ngay]["body"]) <= DAI, (ngay, tin[ngay])
            if any(x["key"] in ("mua_lon", "ky_don", "chot_viec", "nhap_hang", "mo_ban", "de_xuat") for x in theo):
                assert not re.search(r"chưa hợp việc lớn|giữ là chính", t), (ngay, tin[ngay])
