"""Sao hạn dân gian: kiểm chứng quy tắc tính với bảng đã công bố."""
from fastapi.testclient import TestClient

from api.main import app
from tuvi.chart import Chart, ChartInput
from tuvi.saohan import han_of, hoang_oc_of, kim_lau_of, sao_han_year, star_of, tam_tai_of
from tuvi.vannam import van_nam

# Bảng sao hạn năm 2027 Đinh Mùi (ngaydep.com): năm sinh, sao nam, hạn nam, sao nữ, hạn nữ
TABLE_2027 = [
    (1948, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1960, "Thái Dương", "Thiên La", "Thổ Tú", "Diêm Vương"),
    (1972, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (1984, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1996, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (2008, "Thổ Tú", "Tam Kheo", "Vân Hán", "Thiên Tinh"),
    (1949, "Kế Đô", "Diêm Vương", "Thái Dương", "Thiên La"),
    (1961, "Thái Bạch", "Toán Tận", "Thái Âm", "Huỳnh Tuyền"),
    (1973, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1985, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (1997, "Thái Bạch", "Thiên Tinh", "Thái Âm", "Tam Kheo"),
    (2009, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1950, "Vân Hán", "Địa Võng", "La Hầu", "Địa Võng"),
    (1962, "Thủy Diệu", "Thiên Tinh", "Mộc Đức", "Tam Kheo"),
    (1974, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1986, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (1998, "Thủy Diệu", "Ngũ Mộ", "Mộc Đức", "Ngũ Mộ"),
    (2010, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1951, "Thái Dương", "Thiên La", "Thổ Tú", "Diêm Vương"),
    (1963, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (1975, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1987, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (1999, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (2011, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1952, "Thái Bạch", "Toán Tận", "Thái Âm", "Huỳnh Tuyền"),
    (1964, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1976, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (1988, "Thái Bạch", "Thiên Tinh", "Thái Âm", "Tam Kheo"),
    (2000, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (2012, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (1953, "Thủy Diệu", "Thiên Tinh", "Mộc Đức", "Tam Kheo"),
    (1965, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1977, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (1989, "Thủy Diệu", "Thiên Tinh", "Mộc Đức", "Tam Kheo"),
    (2001, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (2013, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (1954, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (1966, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1978, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (1990, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (2002, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (2014, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (1955, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1967, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (1979, "Thái Bạch", "Toán Tận", "Thái Âm", "Huỳnh Tuyền"),
    (1991, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (2003, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (2015, "Thái Bạch", "Thiên Tinh", "Thái Âm", "Tam Kheo"),
    (1956, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1968, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (1980, "Thủy Diệu", "Thiên Tinh", "Mộc Đức", "Tam Kheo"),
    (1992, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (2004, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (2016, "Thủy Diệu", "Ngũ Mộ", "Mộc Đức", "Ngũ Mộ"),
    (1957, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1969, "Thái Dương", "Thiên La", "Thổ Tú", "Diêm Vương"),
    (1981, "Thổ Tú", "Ngũ Mộ", "Vân Hán", "Ngũ Mộ"),
    (1993, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (2005, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (1946, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1958, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (1970, "Thái Bạch", "Toán Tận", "Thái Âm", "Huỳnh Tuyền"),
    (1982, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1994, "Kế Đô", "Địa Võng", "Thái Dương", "Địa Võng"),
    (2006, "Thái Bạch", "Thiên Tinh", "Thái Âm", "Tam Kheo"),
    (1947, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1959, "Vân Hán", "Địa Võng", "La Hầu", "Địa Võng"),
    (1971, "Thủy Diệu", "Thiên Tinh", "Mộc Đức", "Tam Kheo"),
    (1983, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1995, "Vân Hán", "Thiên La", "La Hầu", "Diêm Vương"),
    (2007, "Thủy Diệu", "Ngũ Mộ", "Mộc Đức", "Ngũ Mộ"),
]

# Bảng năm 2024 (hellobacsi.com)
TABLE_2024 = [
    (2008, "Thái Âm", "Diêm Vương", "Thái Bạch", "Thiên La"),
    (1984, "Thái Dương", "Toán Tận", "Thổ Tú", "Huỳnh Tuyền"),
    (1948, "Thái Dương", "Thiên La", "Thổ Tú", "Diêm Vương"),
    (2012, "Thái Bạch", "Thiên Tinh", "Thái Âm", "Tam Kheo"),
    (1988, "La Hầu", "Tam Kheo", "Kế Đô", "Thiên Tinh"),
    (1980, "Mộc Đức", "Huỳnh Tuyền", "Thủy Diệu", "Toán Tận"),
    (1956, "Vân Hán", "Địa Võng", "La Hầu", "Địa Võng"),
]


def _check(year, table):
    for born, sn, hn, sf, hf in table:
        age = year - born + 1
        assert (star_of(age, True), han_of(age, True)["ten"]) == (sn, hn), (born, "nam")
        assert (star_of(age, False), han_of(age, False)["ten"]) == (sf, hf), (born, "nữ")


def test_matches_published_tables():
    assert len(TABLE_2027) == 71
    _check(2027, TABLE_2027)
    _check(2024, TABLE_2024)


def test_irregular_han_ages():
    # nam Huỳnh Tuyền: 18, 27, …, 81, 89, 90, 98 ; nữ Huỳnh Tuyền: 14, 23, …, 41, 49, 50, 58 ; nữ Toán Tận 98
    for a in (18, 27, 36, 45, 54, 63, 72, 81, 89, 90, 98):
        assert han_of(a, True)["ten"] == "Huỳnh Tuyền"
    for a in (14, 23, 32, 41, 49, 50, 58, 67, 76, 85, 94):
        assert han_of(a, False)["ten"] == "Huỳnh Tuyền"
    for a in (18, 27, 36, 45, 54, 63, 72, 81, 90, 98):
        assert han_of(a, False)["ten"] == "Toán Tận"
    assert han_of(9, True) is None


def test_kim_lau_hoang_oc_tam_tai():
    kl = [a for a in range(12, 76) if kim_lau_of(a)]
    assert kl[:10] == [12, 15, 17, 19, 21, 24, 26, 28, 30, 33]
    assert kim_lau_of(19)["ten"] == "Kim Lâu Thân" and kim_lau_of(21)["ten"] == "Kim Lâu Thê"
    assert kim_lau_of(23) is None  # "đuôi 3" nhưng 23 chia 9 dư 5
    # Hoang Ốc: 10 Nhất Cát, 20 Nhì Nghi, 30 Tam Địa Sát, 34 Nhất Cát, 38 Ngũ Thọ Tử, 60 Lục Hoang Ốc
    for a, name in ((10, "Nhất Cát"), (20, "Nhì Nghi"), (30, "Tam Địa Sát"), (34, "Nhất Cát"),
                    (38, "Ngũ Thọ Tử"), (40, "Tứ Tấn Tài"), (60, "Lục Hoang Ốc"), (70, "Nhất Cát")):
        assert hoang_oc_of(a)["ten"] == name, a
    # Tam Tai: Thân Tý Thìn gặp năm Dần Mão Thìn; Hợi Mão Mùi gặp Tị Ngọ Mùi
    assert [tam_tai_of(0, c) for c in (2, 3, 4, 5)] == [0, 1, 2, None]
    assert tam_tai_of(11, 7) == 2 and tam_tai_of(2, 8) == 0


def test_year_report_and_api():
    c = Chart(ChartInput("A", "nu", 1991, 3, 10, hour=9))  # Tân Mùi → 2027 Đinh Mùi: năm tuổi + Tam Tai năm cuối
    r = sao_han_year(c, 2027, van_nam(c, 2027))
    assert r["tuoi"] == 37 and r["sao"]["ten"] == "Kế Đô" and r["han"]["ten"] == "Thiên Tinh"
    assert r["tam_tai"]["pham"] and r["tam_tai"]["years"] == [2025, 2026, 2027]
    assert r["thai_tue"] and r["tong"]["level"] == 2
    # sao Kế Đô nhắc tiền, hạn Thiên Tinh nhắc việc và sức khỏe: đúng ba mảng ấy được so, mức chấm là mức ở «Vận năm»
    mang = {m["key"]: m for m in van_nam(c, 2027)["mang"]}
    dc = r["doi_chieu"]
    assert {x["key"] for x in dc["dong"]} == {"tien", "cong_viec", "suc_khoe"} and dc["ket"]
    for x in dc["dong"]:
        assert x["score"] == mang[x["key"]]["score"]
        assert x["khop"] == {"thuan": "nguoc", "giu": "cung", "binh": "binh"}[mang[x["key"]]["muc"]]
    assert len(r["outlook"]) == 12 and not r["outlook"][0]["lam_nha_ok"]
    assert any(o["lam_nha_ok"] for o in r["outlook"])
    cl = TestClient(app)
    b = {"gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
    j = cl.post("/api/year", json={"birth": b, "year": 2027}).json()
    assert j["sao_han"]["sao"]["ten"] == "Thổ Tú" and j["sao_han"]["han"]["ten"] == "Ngũ Mộ"


def test_children_and_before_birth():
    c = Chart(ChartInput("Bé", "nam", 2020, 5, 15, hour=8))
    assert sao_han_year(c, 2019)["chua_sinh"]
    r = sao_han_year(c, 2023, van_nam(c, 2023))
    assert not r["nguoi_lon"] and r["outlook"][0]["lam_nha_ok"] is None
    assert not any("làm nhà khi" in t or "vay mượn" in t for t in r["loi_khuyen"])
    j = TestClient(app).post("/api/year", json={"birth": {"gender": "nam", "year": 2020, "month": 5, "day": 15},
                                                "year": 2015}).json()
    assert j["chua_sinh"] and j["year_story"] == [] and j["months"] == []
