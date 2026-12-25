"""Ngày nghỉ lễ, mùa Tết ở Việt Nam, và việc nào khó làm vào những ngày ấy.

- Ngày lễ: Điều 112 Bộ luật Lao động 2019; 24/11 theo Nghị quyết 28/2026/QH16. Lễ trùng ngày nghỉ hằng tuần thì nghỉ bù
  vào ngày làm việc kế tiếp (khoản 3 Điều 111).
- Tết Nguyên đán và Quốc khánh: lấy đúng thông báo của Bộ Nội vụ (CONG_BO). Năm chưa công bố thì ước theo luật
  (2 ngày trước và 3 ngày từ mùng 1), có thể lệch một hai ngày so với lịch chính thức.
- Tục Tết: mùng 1 tới mùng 3 nhiều nhà kiêng quét nhà, đầu năm kiêng vay mượn và đòi nợ (nguồn ở docs/KIEM_DUYET.md).
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

from .lunar import lunar_to_solar

# Thông báo 11483/TB-BNV ngày 9/10/2026: các ngày nghỉ của kỳ nghỉ, đã gồm nghỉ bù
CONG_BO: dict[int, dict[str, tuple[date, date]]] = {
    2027: {"Tết Nguyên đán": (date(2027, 2, 4), date(2027, 2, 10)), "Quốc khánh": (date(2027, 9, 2), date(2027, 9, 3))},
}
BUON_BAN = {"kinh_doanh", "tu_do"}


def _duong(ngay: int, thang: int, nam_am: int) -> date:
    d, m, y = lunar_to_solar(ngay, thang, nam_am)
    return date(y, m, d)


@lru_cache(maxsize=64)
def mung_mot(nam: int) -> date:
    return _duong(1, 1, nam)


@lru_cache(maxsize=64)
def _ong_tao(nam: int) -> date:
    """23 tháng Chạp, ngay trước Tết của năm dương này."""
    return _duong(23, 12, nam - 1)


@lru_cache(maxsize=64)
def ngay_le(nam: int) -> dict[date, str]:
    """Mọi ngày nghỉ lễ trong năm dương, kể cả nghỉ bù."""
    mot = timedelta(days=1)
    le = {date(nam, 1, 1): "Tết Dương lịch", _duong(10, 3, nam): "Giỗ Tổ Hùng Vương", date(nam, 4, 30): "Lễ 30/4", date(nam, 5, 1): "Lễ 1/5"}
    if nam >= 2026:
        le[date(nam, 11, 24)] = "Ngày Văn hóa Việt Nam"
    da_bu: dict[date, str] = {}
    cong_bo = CONG_BO.get(nam, {})
    for ten, (a, b) in cong_bo.items():
        da_bu |= {a + mot * i: ten for i in range((b - a).days + 1)}
    if "Tết Nguyên đán" not in cong_bo:
        le |= {mung_mot(nam) + mot * i: "Tết Nguyên đán" for i in range(-2, 3)}
    if "Quốc khánh" not in cong_bo:
        qk = date(nam, 9, 2)
        le |= {qk: "Quốc khánh", (qk - mot if qk.weekday() in (1, 5) else qk + mot): "Quốc khánh"}
    out = {**le, **da_bu}
    for d in sorted(le):
        if d.weekday() >= 5 and d not in da_bu:
            x = d + mot
            while x.weekday() >= 5 or x in out:
                x += mot
            out[x] = f"Nghỉ bù {le[d][:1].lower() + le[d][1:] if le[d].startswith('Lễ') else le[d]}"
    return out


def ten_le(d: date) -> str | None:
    return ngay_le(d.year).get(d)


def ngay_nghi(d: date) -> bool:
    return d.weekday() >= 5 or ten_le(d) is not None


def mua_tet(d: date) -> str | None:
    """cuoi_nam (từ 23 Chạp), giao_thua (ngày cuối năm), tet (mùng 1 tới 3), khai_xuan (mùng 4 tới 10)."""
    n = (d - mung_mot(d.year)).days
    if n < 0:
        return "giao_thua" if n == -1 else "cuoi_nam" if d >= _ong_tao(d.year) else None
    return "tet" if n <= 2 else "khai_xuan" if n <= 9 else None


def ten_ngay(d: date) -> str | None:
    """Tên để hiện cạnh ngày: «Mùng 1 Tết», «Giao thừa», «Tết Dương lịch»…"""
    mua = mua_tet(d)
    if mua == "tet":
        return f"Mùng {(d - mung_mot(d.year)).days + 1} Tết"
    if mua == "giao_thua":
        return "Giao thừa"
    ten = ten_le(d)
    return "Nghỉ Tết Nguyên đán" if ten == "Tết Nguyên đán" else ten


def vuong(viec: str | None, d: date, hc=None) -> str | None:
    """Vì sao ngày này khó làm việc này (ngày nghỉ hoặc tục Tết); None là làm được.
    viec: khóa trong chonngay.PURPOSES. hc: hoàn cảnh người xem (viecngay.HoanCanh), None là chưa biết."""
    le, mua, ten = ten_le(d), mua_tet(d), ten_ngay(d)
    ngay = ten or ("Chủ Nhật" if d.weekday() == 6 else "Thứ Bảy")
    if viec in ("gap_sep", "phong_van") and ngay_nghi(d):
        return f"{ngay}, nơi làm việc thường nghỉ"
    if viec == "ky_hop_dong" and (le or d.weekday() == 6 or mua in ("giao_thua", "tet")):
        return f"{ngay}, cơ quan và công chứng thường nghỉ"
    if viec == "thu_tien" and (mua in ("giao_thua", "tet") or (mua == "khai_xuan" and (le or hc is None or hc.viec not in BUON_BAN))):
        return "Đầu năm nhiều nhà kiêng đòi nợ, vay mượn" if mua != "giao_thua" else "Giao thừa, nên để chuyện tiền qua Tết"
    if viec == "thu_tien" and le == "Tết Dương lịch":
        return "Tết Dương lịch, để ra ngày làm việc hãy nhắc tiền"
    if viec == "chi_tien" and mua and mua != "cuoi_nam" and le:
        return f"{ngay}, nhiều cửa hàng còn nghỉ"
    if viec == "don_nha" and mua == "tet":
        return "Mùng 1 tới mùng 3, nhiều nhà kiêng quét dọn"
    if viec in ("cuoi_hoi", "dong_tho", "nhap_trach") and mua in ("giao_thua", "tet"):
        return f"{ngay}, họ hàng và thợ đều bận Tết"
    if viec == "khai_truong" and mua == "giao_thua":
        return "Giao thừa, để sang năm mới hãy mở hàng"
    if viec == "khai_truong" and mua == "tet" and (hc is None or hc.viec not in BUON_BAN):     # nhà buôn bán thì mở hàng lấy ngày
        return f"{ngay}, khách và đối tác còn nghỉ"
    if viec == "hoc_tap" and mua and (le or mua in ("giao_thua", "tet")) and not (hc and hc.hoc and mua == "tet"):
        return f"{ngay}, để qua Tết hãy bắt đầu"
    if viec in ("gap_go", "tinh_cam") and mua == "giao_thua":
        return "Giao thừa, ai cũng bận sum họp"
    if viec == "tinh_cam" and mua in ("giao_thua", "tet") and hc and hc.doi == "da_ket_hon":
        return "Đang Tết, chuyện nặng để qua Tết hãy bàn"
    return None
