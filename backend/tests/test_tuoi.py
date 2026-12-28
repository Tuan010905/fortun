"""Lời khuyên đúng tuổi: em bé, người đi học, người lớn tuổi; hồ sơ người nhà cũng phải đọc được."""
import random
import re
from datetime import date, timedelta

import pytest

from tuvi.chart import Chart, ChartInput
from tuvi.combos import Context
from tuvi.narrative import detailed_reading
from tuvi.nhac import nhieu_ngay
from tuvi.today import today_report
from tuvi.vanhan import DONG_HAN, luu_nien
from tuvi.vannam import van_nam
from tuvi.vanthang import van_thang

TU = date(2026, 12, 28)
NAM = 2026


def _nguoi(tuoi, n, hat=5):
    r = random.Random(hat)
    return [Chart(ChartInput("A", r.choice(["nam", "nu"]), NAM - r.randint(*tuoi) + 1, r.randint(3, 12), r.randint(1, 28), hour=r.randrange(24)))
            for _ in range(n)]


def _chuoi(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("can_cu", "reasons", "sao", "doi_chieu"):       # căn cứ là tên sao, không phải lời khuyên
                yield from _chuoi(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _chuoi(v)


def _ngay(chart, ctx, tu=TU, n=10):
    for i in range(n):
        yield from _chuoi(today_report(chart, tu + timedelta(days=i), 7, ctx))
    for x in nhieu_ngay(chart, tu, n, ctx).values():
        yield from (x["title"], x["body"])


def _dai(chart, ctx):
    for y in (NAM, NAM + 1):
        yield from _chuoi(van_thang(chart, y, ctx))
        yield from _chuoi(van_nam(chart, y, ctx, TU))


NGUOI_LON = (r"\bsếp|cấp trên|đồng nghiệp|công ty|hợp đồng|cho vay|bảo lãnh|góp vốn|đặt cọc|đối tác|nhà đất|lái xe|rượu|bạn đời|hẹn hò|"
             r"người thương|người ấy|tăng lương|phỏng vấn|báo giá|làm ăn")
NHOM = [((1, 5), {}, NGUOI_LON + r"|thi cử|kỳ thi|điểm kém|email|công việc|của bạn\b|tuổi bạn\b"),
        ((7, 17), {}, NGUOI_LON + r"|công việc|con cái|con cháu"),
        ((63, 84), {}, r"\bsếp|cấp trên|đồng nghiệp|công ty|cha mẹ|bố mẹ|thầy cô|hẹn hò|người yêu|người ấy|tăng lương|phỏng vấn|kỳ thi|mang thai|"
                       r"\bcông việc|làm ăn"),
        ((48, 59), {"cong_viec": "nghi_huu"}, r"\bsếp|cấp trên|đồng nghiệp|tăng lương|phỏng vấn|\bcông việc\b"),
        ((26, 80), {"con_cai": "chua_co"}, r"con cháu|con cái|con mình|của con\b|đón con")]


@pytest.mark.parametrize("tuoi,ctx,cam", NHOM, ids=["bé", "đi học", "lớn tuổi", "nghỉ hưu", "chưa có con"])
def test_loi_khuyen_dung_tuoi(tuoi, ctx, cam):
    ctx, sai = Context.from_dict(ctx), set()
    for i, c in enumerate(_nguoi(tuoi, 6)):
        for s in [*_ngay(c, ctx, TU + timedelta(days=9 * i)), *_dai(c, ctx)]:
            if m := re.search(cam, s, re.I):
                sai.add((m[0], s[:150]))
    assert not sai


def test_ho_so_em_be():
    """Em bé: có lời dặn không đợi ngày tốt để khám, tháng và năm chỉ nói sức khỏe và nhà, thông báo không lọt chữ dành cho người lớn."""
    for c in _nguoi((1, 5), 5):
        r, t, n = today_report(c, TU, 7), van_thang(c, NAM + 1), van_nam(c, NAM + 1, None, TU)
        assert all("đừng đợi ngày tốt" in x["ghi"] for x in (r, t, n)) and t["ghi"] == n["ghi"]
        assert {m["key"] for x in t["months"] for m in x["mang"]} == {m["key"] for m in n["mang"]} == {"suc_khoe", "nha"} and not n["khac"]
        assert r["hoi"] is None and all("bé" in x["lam"].lower() or len(x["lam"]) > 5 for x in r["viec"]["nen"])
    lon = _nguoi((30, 50), 1)[0]
    assert not today_report(lon, TU, 7)["ghi"] and not van_thang(lon, NAM + 1)["ghi"] and not van_nam(lon, NAM + 1, None, TU)["ghi"]


def test_gio_va_chu_dung_tuoi():
    """Học nhóm hẹn sau giờ tan trường, ông bà lo việc khi trời còn sáng, em bé và người đi học không bị dặn «việc lớn»."""
    from tuvi.chonngay import khung_gio
    from tuvi.ngaynghi import ngay_nghi
    from tuvi.viecngay import HoanCanh
    hoc, ba = HoanCanh.cua(_nguoi((9, 9), 1)[0], NAM, None), HoanCanh.cua(_nguoi((78, 78), 1)[0], NAM, None)
    assert not ngay_nghi(TU) and khung_gio("gap_go", TU, hoc) == (9, 10) and set(khung_gio("gap_go", date(2027, 1, 9), hoc)) >= {4, 5, 7, 8}
    for v in ("gap_go", "chi_tien", "ky_hop_dong", "xuat_hanh"):
        assert khung_gio(v, TU, ba) and not {6, 10, 11} & set(khung_gio(v, TU, ba))
    for tuoi in ((1, 5), (8, 16)):
        for c in _nguoi(tuoi, 5):
            for x in nhieu_ngay(c, TU, 40).values():
                assert "việc lớn" not in x["title"] + x["body"], x
            assert not any("việc lớn" in today_report(c, TU + timedelta(days=i), 7)["chot"] for i in range(12))


def test_ten_mang_theo_tuoi():
    ten = lambda c, ctx=None: {m["key"]: m["ten"] for m in van_nam(c, NAM + 1, Context.from_dict(ctx or {}), TU)["mang"]}.get("cong_viec")
    assert {ten(c) for c in _nguoi((8, 16), 3)} == {"Học hành"} and {ten(c) for c in _nguoi((65, 80), 3)} == {"Việc đang lo"}
    assert ten(_nguoi((30, 50), 1)[0]) == "Công việc" and ten(_nguoi((65, 80), 1)[0], {"cong_viec": "kinh_doanh"}) == "Công việc"
    # chưa cho biết nghề thì vẫn hỏi, vì nhiều người ngoài 62 tuổi còn làm việc
    assert today_report(_nguoi((65, 80), 1)[0], TU, 7)["hoi"] == "cong_viec"


def test_dong_han():
    """Chưa tới tuổi vào đại vận đầu tiên thì mỗi tuổi xem một cung (Tử Vi Đẩu Số Toàn Thư, «An đồng hạn quyết»)."""
    assert DONG_HAN == ("Mệnh", "Tài Bạch", "Tật Ách", "Phu Thê", "Phúc Đức", "Quan Lộc")
    thay = 0
    for c in _nguoi((1, 5), 40, hat=9):
        for y in range(c.lunar_year, c.lunar_year + 7):
            tuoi, x = y - c.lunar_year + 1, luu_nien(c, y)
            if tuoi < c.cuc_so:
                thay += 1
                assert x["dai_van"] is None and c.palaces[x["dai_van_pos"]].name == DONG_HAN[tuoi - 1]
            else:
                assert x["dai_van"][0] == c.cuc_so
    assert thay > 60
    be = next(c for c in _nguoi((2, 2), 20) if c.cuc_so > 2)
    loi = detailed_reading(be, NAM, Context(), NAM + 1)["personal"][0]["text"]
    assert "đồng hạn" in loi and "2 tuổi xem cung Tài Bạch" in loi and "đồng hạn" in van_nam(be, NAM, None, TU)["de_tai"]


def test_chot_lai_dung_tuoi():
    """Câu «Nên» ở từng cung của lá số cũng theo tuổi."""
    for tuoi, cam in (((8, 16), r"cấp trên|\bsếp|công việc|hợp đồng|thu phụ|góp vốn|nghề"), ((64, 82), r"cấp trên|\bsếp|thu nhập|kế hoạch con cái|đúng người|nghề\b|thu phụ|công việc")):
        for c in _nguoi(tuoi, 8):
            for p in detailed_reading(c, NAM, Context(), NAM + 1)["palaces"]:
                for x in p["sections"][0]["paragraphs"]:
                    assert not (x["text"].startswith("**Nên") and re.search(cam, x["text"], re.I)), (p["cung"], x["text"])


def test_hop_doi_cuoi_hoi_chi_cho_nguoi_du_18():
    """Hồ sơ con cháu nằm cùng danh sách với người lớn, nên chuyện vợ chồng, cưới hỏi, hẹn hò phải chặn ngay ở bộ tính."""
    import json
    from fastapi.testclient import TestClient
    from api.main import app
    from tuvi import ban_tinh

    def nguoi(ten, y, m, d, gioi="nam"):
        return {"name": ten, "gender": gioi, "calendar": "duong", "year": y, "month": m, "day": d, "hour": 9, "minute": 0}
    lon, nay = nguoi("Minh", 1998, 3, 14), date.today()
    be, vua_du = nguoi("An", nay.year - 9, 8, 10, "nu"), nguoi("Lan", nay.year - 18, nay.month, min(nay.day, 28), "nu")
    web = TestClient(app)

    def ca_hai(path, body):
        """Hai bản phải cùng cho hoặc cùng chặn, và cùng một câu báo."""
        may = json.loads(ban_tinh.goi(path, json.dumps(body), nay.isoformat()))
        r = web.post(path, json=body)
        assert (r.status_code == 200) == ("ok" in may), (path, r.status_code, may.get("loi"))
        assert "ok" in may or r.json()["detail"] == may["loi"]
        return may.get("loi")
    for kind in ("tinh_cam", "lam_an"):
        assert "chưa đủ" in ca_hai("/api/hop-doi", {"a": lon, "b": be, "kind": kind})
        assert "An chưa đủ" in ca_hai("/api/hop-doi", {"a": be, "b": lon, "kind": kind})
        assert ca_hai("/api/hop-doi", {"a": lon, "b": vua_du, "kind": kind}) is None
    for viec, chan in (("cuoi_hoi", True), ("tinh_cam", True), ("hoc_tap", False), ("xuat_hanh", False)):
        loi = ca_hai("/api/chon-ngay", {"births": [lon, be], "purpose": viec, "start": nay.isoformat(), "days": 30})
        assert bool(loi) == chan, (viec, loi)
