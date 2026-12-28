"""Lịch nhà mình: lịch tháng dương kèm ngày âm và vận riêng từng ngày, ngày giỗ, sinh nhật, việc cần nhớ.

Cách tính ngày giỗ hằng năm (nguồn ở docs/KIEM_DUYET.md):
- theo ngày, tháng âm của ngày mất, làm ở tháng chính: năm nhuận thì là tháng đứng trước, mất trong tháng nhuận cũng vậy;
- mất ngày 30 mà năm ấy tháng chỉ có 29 ngày thì làm ngày 29.
Giỗ đầu, giỗ hết mà ở giữa có tháng nhuận thì có nơi đếm đủ 12, 24 tháng, sớm hơn một tháng: nêu cả hai ngày.
"""
from __future__ import annotations

import re
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache

from .chart import Chart
from .chonngay import THU, LichRieng, personal_day_score
from .constants import CAN, CHI
from .forecast import LUC_XUNG
from .lunar import leap_month_of_year, lunar_to_solar, solar_to_lunar
from .ngaynghi import ngay_nghi, ten_ngay
from .vanhan import year_can_chi

LOAI, LAP, NHAC = ("gio", "sinh_nhat", "ky_niem", "viec"), ("nam", "thang", "mot_lan"), (0, 1, 3, 7)
TOI_DA, DAI_TEN = 60, 30            # số ngày cần nhớ tối đa; tên dài hơn thì tiêu đề thông báo bị cắt
MOT = timedelta(days=1)
THU_GON = ("T2", "T3", "T4", "T5", "T6", "T7", "CN")

GIO_GHI = re.compile(r"(?<!\d)(\d{1,2})(?:h|:(?=\d\d))(?:\d\d)?(?:\s*[–-]\s*(\d{1,2})(?:h|:(?=\d\d))(\d\d)?)?(?:\s*(chiều|tối|đêm)\b)?")

# Ngày lễ theo âm lịch và ngày kỷ niệm dương lịch không được nghỉ; ngày nghỉ lễ thì ngaynghi.ten_ngay đã có
LE_AM = {(15, 1): "Rằm tháng Giêng", (3, 3): "Tết Hàn thực", (15, 4): "Lễ Phật Đản", (5, 5): "Tết Đoan Ngọ", (15, 7): "Vu Lan, rằm tháng Bảy",
         (15, 8): "Tết Trung thu", (15, 10): "Tết Hạ Nguyên", (23, 12): "Ông Công, ông Táo"}
LE_DUONG = {(14, 2): "Lễ Tình nhân", (8, 3): "Quốc tế Phụ nữ", (1, 6): "Quốc tế Thiếu nhi", (20, 10): "Phụ nữ Việt Nam",
            (20, 11): "Nhà giáo Việt Nam", (24, 12): "Đêm Giáng sinh"}


def gio_da_ghi(ten: str) -> list[int]:
    """«Cúng hóa vàng 9h–11h» → [5], «Họp 14h–17h» → [7, 8], «Ăn tối 7h tối» → [10]: các chi giờ mà một mục trong Lịch đã chiếm."""
    ra = []
    for dau, cuoi, phut, buoi in GIO_GHI.findall(ten):
        them = 12 if buoi and int(dau) < 12 else 0
        a = int(dau) + them
        b = int(cuoi) + them + (int(phut or 0) > 0) if cuoi else a + 1
        if a < 24:
            ra += range((a + 1) // 2, max((a + 1) // 2, (min(b, 24) if b > a else 24) // 2) + 1)
    return sorted(set(ra))


def _gio_dau(ten: str) -> int:
    """Để xếp các mục cùng ngày: việc cả ngày (giỗ, sinh nhật) đứng trước, rồi theo giờ ghi trong tên."""
    return min(gio_da_ghi(ten), default=-1)


@dataclass(frozen=True)
class NgayNho:
    id: str
    loai: str
    ten: str
    lich: str                       # am | duong
    ngay: int
    thang: int
    nam: int | None = None          # năm mất, năm sinh, năm bắt đầu; việc một lần thì là năm làm (năm âm nếu lịch âm)
    nhuan: bool = False
    lap: str = "nam"
    nhac: tuple[int, ...] = ()      # báo trước mấy ngày; 0 là đúng ngày


CHU_THUA = {"gio": re.compile(r"^(ngày |đám )?giỗ( đầu| hết)?( |$)", re.I), "sinh_nhat": re.compile(r"^(ngày )?sinh nhật( của)?( |$)", re.I)}


def doc(ds) -> list[NgayNho]:
    """Đọc danh sách từ máy người dùng; sai thì ValueError kèm câu để hiện."""
    if not isinstance(ds, list) or len(ds) > TOI_DA:
        raise ValueError(f"Chỉ lưu được tối đa {TOI_DA} ngày cần nhớ")
    return [_doc_mot(x) for x in ds]


def doc_duoc(ds) -> list[NgayNho]:
    """Như doc nhưng bỏ qua mục hỏng: một mục sai không được làm hỏng cả mục Hôm nay."""
    ra = []
    for x in (ds if isinstance(ds, list) else [])[:TOI_DA]:
        try:
            ra.append(_doc_mot(x))
        except ValueError:
            pass
    return ra


def _doc_mot(x) -> NgayNho:
    if not isinstance(x, dict) or x.get("loai") not in LOAI or x.get("lich") not in ("am", "duong"):
        raise ValueError("Ngày cần nhớ không hợp lệ")
    ten = " ".join(str(x.get("ten") or "").split())
    if x["loai"] in CHU_THUA:            # người dùng hay gõ «Giỗ ông nội»; tên loại đã có sẵn nên bỏ chữ lặp
        ten = CHU_THUA[x["loai"]].sub("", ten)
    ten = ten[:DAI_TEN].strip()
    if not ten:
        raise ValueError("Bạn chưa nhập tên")
    lap = x.get("lap") if x["loai"] == "viec" else "nam"
    if lap not in LAP:
        raise ValueError("Cách lặp lại không hợp lệ")
    am, ngay, thang, nam = x["lich"] == "am", x.get("ngay"), 1 if lap == "thang" else x.get("thang"), x.get("nam") if lap != "thang" else None
    if any(v is not None and (not isinstance(v, int) or isinstance(v, bool)) for v in (ngay, thang, nam)):
        raise ValueError("Ngày tháng phải là số")
    if ngay is None or not 1 <= ngay <= (30 if am else 31) or thang is None or not 1 <= thang <= 12:
        raise ValueError("Ngày hoặc tháng không hợp lệ")
    if nam is None and lap == "mot_lan":
        raise ValueError("Việc làm một lần thì cần chọn năm")
    if nam is not None and not (1901 if lap == "mot_lan" else 1700) <= nam <= 2098:
        raise ValueError("Năm không hợp lệ")
    if not am and lap != "thang" and ngay > monthrange(nam or 2000, thang)[1]:
        raise ValueError(f"Tháng {thang}{f'/{nam}' if nam else ''} không có ngày {ngay}")
    nhuan = bool(x.get("nhuan")) and am and nam is not None and nam >= 1901 and _nhuan(nam) == thang
    if lap == "mot_lan" and am and ngay > so_ngay_am(thang, nam, nhuan):
        raise ValueError(f"Tháng {thang} âm năm {nam} chỉ có 29 ngày")
    return NgayNho(str(x.get("id") or "")[:40], x["loai"], ten, x["lich"], ngay, thang, nam, nhuan, lap,
                   tuple(sorted({k for k in x.get("nhac") or [] if k in NHAC and not isinstance(k, bool)})))


# ---------------- Đổi ngày ----------------
@lru_cache(maxsize=512)
def _dau_thang(thang: int, nam: int, nhuan: bool = False) -> date:
    d, m, y = lunar_to_solar(1, thang, nam, nhuan)
    return date(y, m, d)


@lru_cache(maxsize=256)
def _nhuan(nam: int) -> int | None:
    return leap_month_of_year(nam)


def _am(d: date):
    return solar_to_lunar(d.day, d.month, d.year)


@lru_cache(maxsize=512)
def so_ngay_am(thang: int, nam: int, nhuan: bool = False) -> int:
    return 30 if _am(_dau_thang(thang, nam, nhuan) + 29 * MOT).day == 30 else 29


def am_sang_duong(ngay: int, thang: int, nam: int, nhuan: bool = False) -> date:
    """Ngày 30 của tháng thiếu tính là ngày 29."""
    return _dau_thang(thang, nam, nhuan) + (min(ngay, so_ngay_am(thang, nam, nhuan)) - 1) * MOT


def _duong(ngay: int, thang: int, nam: int) -> date:
    """Ngày 31 của tháng ngắn, 29/2 của năm thường: tính là ngày cuối tháng."""
    return date(nam, thang, min(ngay, monthrange(nam, thang)[1]))


def ten_nam(nam: int) -> str:
    can, chi = year_can_chi(nam)
    return f"{CAN[can]} {CHI[chi]}"


def doi_ngay(lich: str, ngay: int, thang: int, nam: int, nhuan: bool = False) -> dict:
    """Đổi một ngày giữa dương và âm. Không có ngày ấy thì ValueError."""
    if lich == "duong":
        if ngay > monthrange(nam, thang)[1]:
            raise ValueError(f"Tháng {thang}/{nam} không có ngày {ngay}")
        d = date(nam, thang, ngay)
    else:
        if nhuan and _nhuan(nam) != thang:
            raise ValueError(f"Năm {ten_nam(nam)} không có tháng {thang} nhuận")
        if ngay > so_ngay_am(thang, nam, nhuan):
            raise ValueError(f"Tháng {thang} âm năm {ten_nam(nam)} chỉ có 29 ngày")
        d = am_sang_duong(ngay, thang, nam, nhuan)
    lun = _am(d)
    return {"date": d.isoformat(), "thu": THU[d.weekday()], "am": {"ngay": lun.day, "thang": lun.month, "nam": lun.year, "nhuan": lun.leap},
            "nam_am": ten_nam(lun.year)}


# ---------------- Ngày cần nhớ ----------------
def cac_lan(n: NgayNho, tu: date, den: date) -> list[date]:
    """Những ngày dương rơi vào khoảng [tu, den]."""
    am, ra = n.lich == "am", []
    if n.lap == "mot_lan":
        ra = [am_sang_duong(n.ngay, n.thang, n.nam, n.nhuan) if am else _duong(n.ngay, n.thang, n.nam)]
    elif n.lap == "nam":
        dau = (n.nam or 0) + (n.loai in ("gio", "sinh_nhat"))       # giỗ, sinh nhật tính từ năm sau; kỷ niệm tính cả năm đầu
        ra = [am_sang_duong(n.ngay, n.thang, y) if am else _duong(n.ngay, n.thang, y) for y in range(max(dau, tu.year - 1), den.year + 1)]
    elif am:
        d = tu - (_am(tu).day - 1) * MOT
        while d <= den:                                             # tháng nhuận cũng có mùng 1 và rằm
            dai = 30 if _am(d + 29 * MOT).day == 30 else 29
            ra.append(d + (min(n.ngay, dai) - 1) * MOT)
            d += dai * MOT
    else:
        y, m = tu.year, tu.month
        while date(y, m, 1) <= den:
            ra.append(_duong(n.ngay, m, y))
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return [d for d in ra if tu <= d <= den]


def lan_toi(n: NgayNho, tu: date) -> date | None:
    """Lần gần nhất kể từ ngày tu; None là việc một lần đã qua."""
    dau = max(tu, date(n.nam, 1, 1)) if n.nam else tu
    return next(iter(cac_lan(n, tu if n.lap == "mot_lan" else dau, date(2100, 1, 1) if n.lap == "mot_lan" else dau + 800 * MOT)), None)


def _lan_thu(n: NgayNho, d: date) -> int | None:
    """Giỗ lần thứ mấy, tròn mấy tuổi, mấy năm; chưa biết năm đầu thì None."""
    if n.nam is None or n.lap != "nam":
        return None
    return (_am(d).year if n.lich == "am" else d.year) - n.nam


def dem_du_thang(n: NgayNho, d: date) -> date | None:
    """Giỗ đầu, giỗ hết tính theo lệ đếm đủ 12, 24 tháng; None khi trùng ngày thường lệ."""
    so = _lan_thu(n, d) if n.loai == "gio" and n.lich == "am" and (n.nam or 0) >= 1901 else None
    if so not in (1, 2):
        return None
    dau = _dau_thang(n.thang, n.nam + so)
    if round((dau - _dau_thang(n.thang, n.nam, n.nhuan)).days / 29.530588) <= 12 * so:
        return None
    truoc = _am(dau - MOT)
    return am_sang_duong(n.ngay, truoc.month, truoc.year, truoc.leap)


def goi_ten(n: NgayNho, d: date) -> str:
    """Tên giữa câu: «giỗ đầu ông nội», «sinh nhật Lan»; việc khác giữ đúng chữ người dùng gõ."""
    if n.loai == "gio":
        return f"giỗ {({1: 'đầu ', 2: 'hết '}).get(_lan_thu(n, d), '')}{n.ten}"
    return f"sinh nhật {n.ten}" if n.loai == "sinh_nhat" else n.ten


def _ngay_gon(d: date) -> str:
    return f"{THU_GON[d.weekday()]} {d:%d/%m}"


def mo_ta(n: NgayNho, d: date) -> dict:
    lun, so, ten = _am(d), _lan_thu(n, d), goi_ten(n, d)
    phu = "" if not so else f"lần thứ {so}" if n.loai == "gio" and so > 2 else f"tròn {so} tuổi" if n.loai == "sinh_nhat" else f"tròn {so} năm" if n.loai == "ky_niem" else ""
    ghi = []
    if n.lich == "am" and n.lap != "mot_lan" and n.ngay == 30 and lun.day == 29:
        ghi.append("Tháng này chỉ có 29 ngày nên tính vào ngày 29.")
    if n.lich == "am" and n.lap == "nam" and _nhuan(lun.year) == n.thang:
        ghi.append(f"Năm {ten_nam(lun.year)} có hai tháng {n.thang}, tính ở tháng đầu.")
    if som := dem_du_thang(n, d):
        ghi.append(f"Ở giữa có tháng nhuận nên có nơi đếm đủ {12 * so} tháng và làm sớm, vào {THU[som.weekday()]} {som:%d/%m/%Y}. Nên hỏi người lớn trong nhà.")
    return {"id": n.id, "loai": n.loai, "ten": ten[:1].upper() + ten[1:], "phu": phu, "ghi_chu": " ".join(ghi)}


def sap_toi(nho: list[NgayNho], hom_nay: date) -> list[dict]:
    """Lần tới của từng ngày cần nhớ, gần nhất trước; việc một lần đã qua nằm cuối."""
    ra = []
    for n in nho:
        d = lan_toi(n, hom_nay)
        nen = {"co_nhuan": n.lich == "am" and n.nam is not None and n.nam >= 1901 and _nhuan(n.nam) == n.thang}
        if d is None:
            ra.append({**mo_ta(n, cac_lan(n, date(1901, 1, 1), hom_nay)[-1]), **nen, "date": None, "con": None, "thu": "", "am": "", "nam_am": ""})
            continue
        lun = _am(d)
        ra.append({**mo_ta(n, d), **nen, "date": d.isoformat(), "con": (d - hom_nay).days, "thu": THU[d.weekday()],
                   "am": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''}", "nam_am": ten_nam(lun.year)})
    return sorted(ra, key=lambda x: (x["date"] or "9999", _gio_dau(x["ten"]), x["ten"]))


# ---------------- Lịch tháng ----------------
def ten_le(d: date, lun) -> str | None:
    return ten_ngay(d) or (None if lun.leap else LE_AM.get((lun.day, lun.month))) or LE_DUONG.get((d.day, d.month))


def thang_lich(chart: Chart, nam: int, thang: int, nho: list[NgayNho] = ()) -> list[dict]:
    """Từng ngày của một tháng dương: ngày âm, vận riêng (cùng con số với mục Hôm nay), kiêng, lễ, ngày cần nhớ."""
    lr, dau, cuoi = LichRieng(chart), date(nam, thang, 1), date(nam, thang, monthrange(nam, thang)[1])
    co: dict[date, list] = {}
    for n in nho:
        for d in cac_lan(n, dau, cuoi):
            co.setdefault(d, []).append(mo_ta(n, d))
    for ds in co.values():
        ds.sort(key=lambda x: _gio_dau(x["ten"]))
    ra = []
    for i in range((cuoi - dau).days + 1):
        d = dau + i * MOT
        day, t = lr.ngay(d)[:2] if d >= chart.solar else (None, lr.lich(d))
        lun, xung = t["lunar"], LUC_XUNG[t["chi"]] == chart.year_chi
        ra.append({"date": d.isoformat(), "am": lun.day, "am_thang": lun.month, "nhuan": lun.leap, "nam_am": ten_nam(lun.year),
                   "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}", "score": personal_day_score(day["score"], xung) if day else None,
                   "hoang_dao": t["hoang_dao"], "truc": t["truc"], "xung": xung,
                   "kieng": "Tam Nương" if t["tam_nuong"] else "Nguyệt Kỵ" if t["nguyet_ky"] else "",
                   "le": ten_le(d, lun), "nghi": ngay_nghi(d), "nho": co.get(d, [])})
    return ra


def bang_ghi(nho: list[NgayNho], tu: date, so_ngay: int) -> dict[date, list[str]]:
    """{ngày: [việc tự ghi cho đúng ngày ấy]}, kể cả việc không đặt nhắc: để bộ xếp giờ biết giờ nào đã có việc (viecngay.ViecNgay)."""
    ra: dict[date, list[str]] = {}
    for n in nho:
        for d in cac_lan(n, tu, tu + (so_ngay - 1) * MOT) if n.loai == "viec" else []:
            ra.setdefault(d, []).append(n.ten)
    return ra


# ---------------- Báo trước trong lời nhắc mỗi sáng ----------------
def bang_nhac(nho: list[NgayNho], tu: date, so_ngay: int) -> dict[date, dict]:
    """{ngày nhắc: {"nay": [tên việc đúng ngày ấy], "sap": [[câu đầy đủ, câu ngắn]]}}; việc gần hơn đứng trước."""
    den, tho = tu + (so_ngay - 1) * MOT, []
    for n in nho:
        for d in cac_lan(n, tu, den + (max(n.nhac) if n.nhac else -1) * MOT) if n.nhac else []:
            goi = goi_ten(n, d)
            trong = goi if n.loai in ("gio", "sinh_nhat") else f"«{goi}»"
            am = f", {_am(d).day}/{_am(d).month} âm" if n.lich == "am" else ""
            for k in n.nhac:
                if k == 0:
                    cau = goi
                elif k == 1:
                    cau = ([f"Mai {trong}, chiều nay cúng tiên thường nếu nhà có lệ."] if n.loai == "gio" else []) + [f"Mai {trong}."]
                else:
                    con = "1 tuần" if k == 7 else f"{k} ngày"
                    cau = [f"Còn {con} tới {trong} ({_ngay_gon(d)}{am}).", f"Còn {con} tới {trong}."]
                tho.append((d - k * MOT, k, cau, _gio_dau(goi)))
        if n.nhac and n.loai == "gio":
            for d in cac_lan(n, tu, den + 60 * MOT):         # lệ đếm đủ tháng làm sớm hơn một tháng: báo trước ngày ấy một tuần
                if som := dem_du_thang(n, d):
                    goi = goi_ten(n, d)
                    tho.append((som - 7 * MOT, 7, [f"{goi[:1].upper() + goi[1:]}: có tháng nhuận nên có nơi làm sớm {_ngay_gon(som)}, hỏi người lớn trong nhà.",
                                                   f"{goi[:1].upper() + goi[1:]}: có nơi làm sớm {_ngay_gon(som)}."], -1))
    ra: dict[date, dict] = {}
    for h, k, cau, _ in sorted(tho, key=lambda x: (x[0], x[1], x[3])):
        if tu <= h <= den:
            ra.setdefault(h, {"nay": [], "sap": []})["nay" if k == 0 else "sap"].append(cau)
    return ra
