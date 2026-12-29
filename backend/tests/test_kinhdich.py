"""Mục Kinh Dịch: câu trả lời đủ, đúng hoàn cảnh, không tự mâu thuẫn, tháng khớp với Vận năm."""
import random
import re
from datetime import date, timedelta

import pytest

from tuvi import halac, kinhdich
from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.interpret import kb
from tuvi.vannam import ten_thang, van_nam

NAY = date(2026, 12, 29)
VIEC = ["nhan_vien", "quan_ly", "kinh_doanh", "tu_do", "chua_di_lam", "hoc_sinh", "nghi_huu", None]
DOI = ["doc_than", "dang_yeu", "da_ket_hon", "ly_hon", None]


def nguoi(nam, gioi="nam", thang=5, ngay=15, gio=8):
    return Chart(ChartInput("A", gioi, nam, thang, ngay, hour=gio))


def xem(nam, day=NAY, **ctx):
    return kinhdich.xem(nguoi(nam), day, Context.from_dict(ctx) if ctx else None)


def ngau_nhien(n, hat=7):
    r = random.Random(hat)
    for _ in range(n):
        c = Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randint(1940, 2018), r.randint(1, 12), r.randint(1, 28), hour=r.randint(0, 23)))
        ctx = Context.from_dict({k: v for k, v in (("cong_viec", r.choice(VIEC)), ("hon_nhan", r.choice(DOI))) if v})
        yield c, ctx, NAY + timedelta(days=r.randint(0, 420))


def test_384_vach_deu_co_cach():
    k, que = kb()["kinh_dich_the"], kb()["kinh_dich"]
    assert sorted(k["hao"]) == list(range(1, 65)) and len(k["the"]) == 16
    dung = set()
    for so, chu in k["hao"].items():
        assert len(chu) == 6 and set(chu) <= set(k["the"]), so
        dung |= set(chu)
        for i, c in enumerate(chu):
            tone = int(que[so]["hao"][i].split("|")[0])
            assert not (c == "T" and tone <= 0) and not (c == "D" and tone > 0), (so, i + 1)     # vạch xấu không bảo bước tới, vạch tốt không bảo dừng
    assert dung == set(k["the"])


def test_cau_tra_loi_du_va_de_hieu():
    la = re.compile(r"\b(hào|quẻ|Tiên thiên|Hậu thiên|đại vận|vận hạn|cung|năm nay)\b", re.I)
    for c, t in kb()["kinh_dich_the"]["the"].items():
        assert set(t) == {"ten", "huong", "y", "lam", "tranh", *kinhdich.HOI}, c
        for k in ("ten", "y", "lam", "tranh"):
            assert not la.search(t[k]) and "—" not in t[k], (c, k)
        assert not re.search(r"bây giờ|lúc này|hôm nay", t["y"]), c         # y còn dùng cho chặng đã qua và chặng sau
        for k in kinhdich.HOI:
            m = re.fullmatch(r"(-1|0|1)\|([^.|]{5,64})\. (.{12,150}\.)", t[k])
            assert m and not la.search(t[k].replace("cung cấp", "")) and "—" not in t[k], (c, k, t[k])


def test_hoi_dung_nguoi():
    khoa = lambda r: [q["key"] for q in r["khung"][0]["hoi"]]
    assert khoa(xem(1990, cong_viec="nhan_vien", hon_nhan="da_ket_hon")) == ["viec", "tien", "hop_tac", "tinh.ket_hon", "mau_thuan"]
    assert khoa(xem(1990, cong_viec="kinh_doanh", hon_nhan="ly_hon")) == ["viec.kinh_doanh", "tien", "hop_tac", "tinh.doc_than", "mau_thuan"]
    assert khoa(xem(2002, cong_viec="chua_di_lam", hon_nhan="dang_yeu")) == ["viec.tim_viec", "tien", "hop_tac", "tinh.dang_yeu", "mau_thuan"]
    assert khoa(xem(2005, cong_viec="hoc_sinh", hon_nhan="doc_than")) == ["hoc", "tien", "tinh.doc_than", "mau_thuan"]
    assert khoa(xem(1955, cong_viec="nghi_huu")) == khoa(xem(1955)) == ["nha", "tien", "mau_thuan"]
    tre = xem(2012)
    assert khoa(tre) == ["hoc", "mau_thuan"] and tre["thieu"] is None
    assert all(k["lam"] is None and k["tranh"] is None for k in tre["khung"])
    assert xem(2022)["khung"] == []                                # bé 5 tuổi mụ: chưa có lời khuyên theo năm
    assert xem(1930)["khung"] == [] and not any(v["hien_tai"] for v in xem(1930)["chang"])      # đã qua đủ 12 chặng


def test_hoi_thieu_thong_tin():
    assert xem(1990)["thieu"] == "cong_viec"
    assert xem(1990, cong_viec="nhan_vien")["thieu"] == "hon_nhan"
    assert xem(1990, cong_viec="nhan_vien", hon_nhan="doc_than")["thieu"] is None
    assert xem(1955, cong_viec="nghi_huu")["thieu"] is None


@pytest.mark.parametrize("day, nhan", [
    (date(2026, 6, 1), ["Năm nay, Bính Ngọ", "Năm Đinh Mùi"]),
    (NAY, ["Từ nay tới Tết", "Năm Đinh Mùi"]),
    (date(2027, 2, 5), ["Từ nay tới Tết", "Năm Đinh Mùi"]),    # 29 Tết, ngày cuối năm âm
    (date(2027, 2, 6), ["Năm nay, Đinh Mùi", "Năm Mậu Thân"]),  # mùng 1
])
def test_hai_khung_thoi_gian(day, nhan):
    assert [k["nhan"] for k in xem(1990, day)["khung"]] == nhan


def test_que_dung_nam():
    c = nguoi(1990)
    h, r = halac.compute(c, 2026), kinhdich.xem(c, NAY)
    for q, k in zip((h["nam"], h["nam_toi"]), r["khung"]):
        assert (k["sach"]["que"], k["sach"]["so"], k["nam"]) == (q["ten"], q["hao"]["so"], q["nam"])
        assert k["ten"] == halac.the_cua(q["vach"], q["hao"]["so"])["ten"] == q["hao"]["cach"]


def test_khong_tu_mau_thuan_va_khop_van_nam():
    kem_nhan = {"Tháng nên tránh"} | {x["kem"] for x in kinhdich.HANG_NGAY.values()}
    co_cho = 0
    for c, ctx, day in ngau_nhien(45):
        r = kinhdich.xem(c, day, ctx)
        for i, k in enumerate(r["khung"]):
            vn = van_nam(c, k["nam"], ctx, day)
            mang = {m["key"]: m for m in vn["mang"]}
            for q in k["hoi"]:
                key = kinhdich.HOI[q["key"]][1]
                if not key:
                    assert q["tu_vi"] is None and q["thang"] == []
                    continue
                m = mang[key]
                assert f" {m['score']}/100" in q["tu_vi"]
                dong = {t["nhan"]: t["chu"] for t in q["thang"]}
                tot = [ten_thang([x]) for x in m["nen"]["thang"]]
                kem = [ten_thang([x]) for x in m["tranh"]["thang"]]
                nhan_tot = next(iter(dong))
                assert all(t in dong[nhan_tot] for t in tot)                       # đúng tháng của Vận năm
                assert not any(t in dong[nhan_tot] for t in kem)                   # không khuyên đúng tháng nên tránh
                for n in kem_nhan & set(dong):
                    assert all(t in dong[n] for t in kem)
                if q["loai"] == "quyet" and q["huong"] > 0:
                    assert tot, (c.i, day, q)                                      # đã bảo nên thì phải có tháng để làm
                if q["chon"]:
                    assert q["chon"]["tu"] >= day.isoformat()
                if "Chờ được thì chọn" in dong:                                    # chỉ bảo chờ khi năm tới không bảo «chưa nên»
                    co_cho += 1
                    assert i == 0 and next(x for x in r["khung"][1]["hoi"] if x["key"] == q["key"])["huong"] >= 0
    assert co_cho


def test_chang_doi_ke_nhau():
    for c, _, day in ngau_nhien(30, 3):
        v = kinhdich.xem(c, day)["chang"]
        assert len(v) == 12 and all(a["nam_den"] + 1 == b["nam_tu"] for a, b in zip(v, v[1:]))
        assert all(x["ten"] and x["y"] for x in v)
