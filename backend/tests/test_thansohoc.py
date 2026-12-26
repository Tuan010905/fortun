"""Thần số học: kiểm tra với chính các ví dụ trong sách Phillips (1992) và ví dụ của Hans Decoz."""
from datetime import date

from fastapi.testclient import TestClient

from api.main import app
from tuvi.thansohoc import (_date_digits, arrows, chart_counts, compatibility, day_number, decoz, isolated,
                            name_numbers, personal_year, pyramid, report, ruling_number)


def test_ruling_numbers_from_book():
    # Phillips ch.7 (ngày Mỹ tháng/ngày/năm)
    cases = [((1940, 5, 1), 2), ((1940, 5, 2), 3), ((1949, 5, 3), 4), ((1949, 5, 4), 5), ((1949, 5, 5), 6),
             ((1949, 5, 6), 7), ((1949, 5, 7), 8), ((1949, 5, 8), 9), ((1949, 5, 9), 10), ((1949, 5, 1), 11),
             ((1940, 5, 3), 22), ((1960, 1, 3), 2)]
    for d, exp in cases:
        assert ruling_number(date(*d))[1] == exp, d
    assert ruling_number(date(1932, 5, 5))[1] == 7   # tổng 25
    # không có số chủ đạo 1; 33 không phải số bậc thầy
    assert ruling_number(date(1999, 9, 6))[1] == 7     # 6+9+1+9+9+9 = 43 → 7
    for y in range(1950, 2030):
        for m in (1, 6, 12):
            for dd in (1, 15, 29):
                assert ruling_number(date(y, m, dd))[1] in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 22)


def test_day_numbers():
    assert [day_number(x) for x in (1, 10, 11, 19, 20, 22, 28, 29, 31)] == [1, 10, 11, 10, 2, 22, 10, 11, 4]


def test_arrows_from_book_examples():
    ex = {"Mũi tên Quyết tâm": (1950, 3, 31), "Mũi tên Trì hoãn": (2002, 4, 3), "Mũi tên Tâm linh": (1953, 7, 6),
          "Mũi tên Hoài nghi (Người tìm hiểu)": (1981, 2, 20), "Mũi tên Trí tuệ": (1960, 3, 7),
          "Mũi tên Trí nhớ kém": (2007, 8, 15), "Mũi tên Cân bằng cảm xúc": (1980, 5, 23),
          "Mũi tên Nhạy cảm": (1971, 6, 1), "Mũi tên Thực tế": (1987, 4, 23), "Mũi tên Thiếu trật tự": (2002, 2, 2),
          "Mũi tên Kế hoạch": (1991, 3, 12), "Mũi tên Ý chí": (1952, 4, 26),
          "Mũi tên Uất giận (Thất vọng)": (1973, 12, 21), "Mũi tên Hoạt động": (1989, 7, 8)}
    for name, d in ex.items():
        assert name in [a["ten"] for a in arrows(chart_counts(_date_digits(date(*d))))], name
    assert arrows(chart_counts(_date_digits(date(1960, 7, 12)))) == []   # sách: "Birth Charts with no Arrows"
    # 1/1/2000 → Mũi tên Thụ động (trống 7-8-9)
    assert "Mũi tên Thụ động" in [a["ten"] for a in arrows(chart_counts(_date_digits(date(2000, 1, 1))))]


def test_isolated_numbers():
    iso = [x["so"] for x in isolated(chart_counts(_date_digits(date(1983, 9, 13))))]  # 1,3,9,8 → không 2,4,5,6
    assert 1 in iso and 3 in iso


def test_pyramid_queen_elizabeth():
    d = date(1926, 4, 21)
    p = pyramid(d, ruling_number(d)[1])
    assert [x["so"] for x in p] == [7, 3, 10, 4]
    assert [x["tuoi"] for x in p] == [29, 38, 47, 56] and p[0]["nam"] == 1955
    # tuổi đỉnh 1 luôn nằm trong 25–34
    assert pyramid(date(1949, 5, 1), 11)[0]["tuoi"] == 25 and pyramid(date(1940, 5, 3), 22)[0]["tuoi"] == 32


def test_personal_year_from_book():
    assert [personal_year(date(1998, 12, 27), y) for y in range(2002, 2006)] == [7, 8, 9, 1]


def test_name_numbers_from_book():
    a = name_numbers("Abraham")
    assert (a["linh_hon"]["tong"], a["bieu_dat"]["tong"], a["ten"]["tong"], a["ten"]["so"]) == (3, 23, 26, 8)
    e = name_numbers("Elizabeth")
    assert (e["linh_hon"]["tong"], e["bieu_dat"]["tong"], e["ten"]["so"]) == (20, 23, 7)
    assert name_numbers("John")["ten"]["so"] == 2
    assert name_numbers("Shirley")["linh_hon"]["so"] == 5   # Y là phụ âm
    assert name_numbers("Lyn")["linh_hon"]["so"] == 7       # Y là nguyên âm khi không có nguyên âm khác
    assert name_numbers("Robert")["linh_hon"]["so"] == 11
    assert name_numbers("Nguyễn Thị Thúy Vy")["chu"] == "NGUYEN THI THUY VY"
    assert name_numbers("Đặng")["chu"] == "DANG"


def test_decoz_examples():
    assert decoz(date(1990, 8, 12))["duong_doi"] == 3
    assert decoz(date(1983, 11, 22))["duong_doi"] == 9
    assert [x["so"] for x in decoz(date(1998, 10, 15))["no_nghiep"]] == [16]
    t = decoz(date(1950, 5, 29))["thu_thach"]   # ví dụ Decoz: 5, 2, 6 → 3, 4, 1, 1
    assert [x["so"] for x in t] == [3, 4, 1, 1]


def test_report_and_api():
    r = report("Nguyễn Văn An", date(1990, 5, 15), 2026, date(2026, 10, 6))
    assert r["so_chu_dao"]["label"] == "3" and r["so_chu_dao"]["tong"] == 30
    assert r["ten"]["chu"] == "NGUYEN VAN AN" and r["ten"]["ten_goi"]["chu"] == "AN"
    assert len(r["kim_tu_thap"]) == 4 and len(r["nam_ca_nhan"]["thang"]) == 12
    cp = compatibility("A", date(1990, 5, 15), "B", date(1992, 8, 20), 2026)
    assert cp["paragraphs"] and cp["kieu"] in ("bo_sung", "tuong_dong")
    cl = TestClient(app)
    b = {"name": "Nguyễn Văn An", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    j = cl.post("/api/than-so-hoc", json={"birth": b, "year": 2026}).json()
    assert j["so_chu_dao"]["so"] == 3 and j["ten"]["so_ten"]["label"]
    # nhập âm lịch → phải đổi sang dương lịch trước khi tính
    bl = {**b, "calendar": "am", "year": 1990, "month": 4, "day": 21}   # 21/4 âm 1990 = 15/5/1990
    assert cl.post("/api/than-so-hoc", json={"birth": bl, "year": 2026}).json()["ngay_sinh"] == "1990-05-15"


def test_names_without_vowels_or_consonants():
    for nm in ("A", "Y", "Nh", "Ê"):
        r = report(nm, date(1990, 5, 15), 2026)
        assert r["ten"]["linh_hon"]["y"] and r["ten"]["bieu_dat"]["y"]
    assert report("A", date(1990, 5, 15), 2026)["ten"]["bieu_dat"]["label"] == "—"


def test_dinh_so_8_noi_dung_so_chu_dao():
    """Sách tách đỉnh số 8 theo số chủ đạo chẵn hay lẻ: app phải tự chọn vế, không để người đọc tự suy."""
    from datetime import date, timedelta
    thay = set()
    for i in range(0, 9000, 7):
        d = date(1980, 1, 1) + timedelta(days=i)
        rn = ruling_number(d)[1]
        for p in pyramid(d, rn):
            assert "nếu" not in p["y"]
            if p["so"] == 8:
                assert ("tiền bạc" in p["y"]) == (rn % 2 == 0)
                thay.add(rn % 2)
    assert thay == {0, 1}


def test_cau_chu_noi_viec_lam():
    """Số thiếu, năm và chặng đỉnh phải kèm một việc làm được; tháng cá nhân phải nói hợp việc gì, không chỉ hiện con số."""
    from tuvi.interpret import kb
    k = kb()["than_so_hoc"]
    assert all("Tập:" in k["bieu_do"][n][0] for n in range(1, 10))
    assert all("Nên " in v["y"] for v in k["nam_ca_nhan"].values()) and all("Nên " in v for v in k["dinh_cao"].values())
    r = report("Nguyễn Văn A", date(1998, 3, 14), 2026)
    thang = [m["y"] for m in r["nam_ca_nhan"]["thang"]]
    assert len(set(thang)) == 9 and all("," in y for y in thang)             # mỗi tháng vài việc làm được


def test_khong_con_cau_hieu_sao_cung_duoc():
    """Mỗi số trong biểu đồ và mỗi mũi tên: điều hay gặp + một việc nên làm, không bắt người đọc tự xét «nếu …»."""
    from tuvi.interpret import kb
    k = kb()["than_so_hoc"]
    chu = [v for n in range(1, 10) for q, v in k["bieu_do"][n].items() if q != "y"]
    chu += [a[x]["y"] for a in k["mui_ten"] for x in ("manh", "trong") if a[x]] + [v["luu_y"] for v in k["so_chu_dao"].values()]
    assert len(chu) == 46 + 15 + 11
    for c in chu:
        assert c.count(".") >= 2 and not [t for t in ("cân bằng", "tích cực", "trải nghiệm", "tỏa sáng", "bài học", "chiều sâu", " nếu ") if t in c.lower()], c
    # nhiều số 1 mà hàng Tâm hồn trống thì sách nói khác: app tự chọn, không để người đọc tự dò
    r = report("A", date(1971, 1, 4), 2026)["bieu_do"]["so"][0]
    assert r["lan"] == 3 and "trầm" in r["y"]
    r = report("A", date(1981, 1, 2), 2026)["bieu_do"]["so"][0]
    assert r["lan"] == 3 and "Hoạt ngôn" in r["y"]

