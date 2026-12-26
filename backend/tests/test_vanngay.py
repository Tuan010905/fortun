"""Vận ngày: lời khuyên theo từng cung, từng sao; không lặp đi lặp lại; điểm ngày có tính Tứ Hóa của ngày."""
import collections
import random
from datetime import date, timedelta

from tuvi.analysis import Analyzer
from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.constants import CUNG
from tuvi.forecast import DiemNgay, _merge, _overlay
from tuvi.interpret import kb
from tuvi.ngaynghi import ngay_nghi
from tuvi.nhac import nhieu_ngay
from tuvi.schools import SCHOOLS
from tuvi.today import NHAC_VIEC, day_summary, trai_viec
from tuvi.viecngay import ViecNgay

TU = date(2026, 12, 24)


def _nguoi(n, lon=(1960, 2006)):
    r = random.Random(3)
    return [Chart(ChartInput("A", r.choice(["nam", "nu"]), r.randrange(*lon), r.randrange(1, 13), r.randrange(1, 28),
                             hour=r.randrange(24))) for _ in range(n)]


def test_kho_du_cung_du_sao():
    k = kb()["van_ngay"]
    cau = [x for v in k["cung"].values() for m in ("thuan", "binh", "giu") for x in v[m]]
    for loai, i in (("loc", 0), ("ky", 3)):
        assert {x[i] for s in SCHOOLS.values() for x in s["tu_hoa"]} <= set(k[loai])
        for sao in k[loai].values():
            assert set(sao["cung"]) == set(CUNG)
            cau += sao["cung"].values()
    assert set(k["cung"]) == set(CUNG) and len(cau) == len(set(cau)) and max(map(len, cau)) <= 80
    for b in k["rieng"].values():           # câu viết riêng cho từng hoàn cảnh, thay cho câu chung của đúng một cung
        assert b["cung"] in CUNG and {"o", "ngan", "thuan", "binh", "giu"} <= set(b)
        rieng = [x for m in ("thuan", "binh", "giu") for x in b[m]]
        for loai in ("loc", "ky"):
            assert loai not in b or b.get("sua") or set(b[loai]) == set(k[loai])
            rieng += b.get(loai, {}).values()
        cung_khac = {x for c, v in k["cung"].items() if c != b["cung"] for m in ("thuan", "binh", "giu") for x in v[m]}
        assert len(rieng) == len(set(rieng)) and max(map(len, rieng)) <= 80 and not set(rieng) & cung_khac


def test_khong_nhac_mai_mot_cau():
    """Trước đây một câu về cha mẹ hiện tới 62% số ngày, có khi 6 ngày liền."""
    lien = 0
    for c in _nguoi(12):
        vn = ViecNgay(c)
        ngay = [day_summary(c, TU + timedelta(days=i), vn) for i in range(60)]
        dem = collections.Counter(x["lam"] for s in ngay for x in s["luan"])
        assert dem.most_common(1)[0][1] <= 7 and len(dem) >= 50
        lien += sum(bool({x["lam"] for x in a["luan"]} & {x["lam"] for x in b["luan"]}) for a, b in zip(ngay, ngay[1:]))
        tin = [t["body"] for t in nhieu_ngay(c, TU, 60).values()]
        assert max(map(len, tin)) <= 210 and all(a != b for a, b in zip(tin, tin[1:]))
    assert lien <= 2            # hai ngày liền trùng một câu: gần như không có (1 trong khoảng 700 cặp ngày)


def test_luan_dung_sao_dung_cung():
    for c in _nguoi(8):
        for i in range(0, 60, 7):
            s = day_summary(c, TU + timedelta(days=i))
            can = s["t"]["can"]
            for x in s["luan"]:
                assert c.palaces[x["pos"]].name == x["cung"]
                if x["loai"] != "cung":
                    sao = c.school["tu_hoa"][can][0 if x["loai"] == "loc" else 3]
                    assert c.star_pos[sao] == x["pos"] and sao in x["can_cu"]
                    if ngay_nghi(TU + timedelta(days=i)):
                        continue            # ngày nghỉ, ngày Tết có bộ câu riêng (test_ngaynghi.py)
                    if x["nhan"] == "Yếu nhưng có lộc đỡ":
                        assert x["loai"] == "loc" and x["tone"] == 0
                        continue            # mảng đang yếu thì không khuyên theo câu thuận của sao
                    k = kb()["van_ngay"]
                    rieng = k["rieng"].get(ViecNgay(c).hoan_canh(TU + timedelta(days=i)).cau_rieng(x["cung"]) or "", {})
                    dung = rieng.get(x["loai"], {}).get(sao, k[x["loai"]][sao]["cung"][x["cung"]])
                    ket = s["viec"]["ket"]              # câu của sao chỉ bị thay khi trái với kết luận của việc nó nhắc tới
                    assert x["lam"] == dung or trai_viec(dung, "giu" if x["loai"] == "ky" else "thuan", {v for v in ket if ket[v] == "nen"}, set(NHAC_VIEC))


def test_diem_ngay_khop_analyzer():
    """Cộng nhanh Tứ Hóa của ngày phải bằng cách phủ thẳng bốn sao ấy lên lá số."""
    for c in _nguoi(4):
        dn = DiemNgay(c, 2026, 11)
        for can in range(10):
            hoa = [{"name": f"D.{h}", "pos": p} for h, _, p in dn.tu_hoa(can)]
            a = Analyzer(c, _merge(_overlay(dn.nam), _overlay(dn.thang), _overlay(hoa)))
            assert [dn.diem(can, p) for p in range(12)] == [Analyzer.quy_diem(a.raw_score(p), "day") for p in range(12)]


def test_nguoi_con_di_hoc():
    """Chưa đủ 19 tuổi: không khuyên chuyện tiền bạc, đôi lứa, sếp."""
    for c in _nguoi(6, (2010, 2018)):
        for i in range(40):
            s = day_summary(c, TU + timedelta(days=i))
            assert not {x["cung"] for x in s["luan"]} & {"Tài Bạch", "Phu Thê", "Tử Tức"}
            assert not any("sếp" in (x["lam"] + x["ten"]).lower() or "nghỉ việc" in x["lam"] for x in s["luan"])
            assert {m["key"] for m in s["mang"]} == {"cong_viec", "suc_khoe", "nha"}


def test_cho_thuan_cho_vuong_khop_diem_mang():
    """Không khen mảng đang yếu, không dọa mảng đang tốt, và không bảo «đừng làm lớn» vào ngày app vừa khuyên làm việc."""
    from tuvi.vanthang import MANG
    r, do = random.Random(21), 0
    for _ in range(14):
        d = date(1960, 1, 1) + timedelta(days=r.randrange(17000))
        c = Chart(ChartInput("A", r.choice(("nam", "nu")), d.year, d.month, d.day, hour=r.randrange(24)))
        ctx = Context.from_dict({"cong_viec": r.choice(("nhan_vien", "kinh_doanh", "tu_do")), "hon_nhan": r.choice(("doc_than", "ket_hon"))})
        vn = ViecNgay(c, ctx)
        for i in range(40):
            s = day_summary(c, date(2026, 12, 26) + timedelta(days=i), vn, ctx)
            diem = {MANG[x["key"]][1]: x["score"] for x in s["mang"]}
            for x in s["luan"]:
                k = diem.get(x["cung"])
                if k is None or x["nhan"] == "Vừa thuận vừa vướng":
                    continue
                do += 1
                assert k >= 45 or x["tone"] <= 0, (x, k)
                assert k < 55 or x["tone"] >= 0 or f"vẫn tốt ({k} điểm)" in x["y"], (x, k)
            assert not (s["viec"]["nen"] and "giữ nhịp đều" in s["tom_mang"])
    assert do > 300
