"""Vận hạn: đại vận (10 năm), tiểu vận, lưu niên, lưu nguyệt, lưu nhật."""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .constants import CAN, CHI, can_chi_name, m12, tam_hop_group
from .lunar import default_tz, jd_from_date, leap_month_of_year, lunar_to_solar, solar_to_lunar
from .schools import HOA_NAMES

LUU_PREFIX = "L."  # tiền tố sao lưu: "L.Thái Tuế", "L.Hóa Lộc"...


def tuoi_mu(chart: Chart, year: int) -> int:
    return year - chart.lunar_year + 1


def dai_van_at(chart: Chart, age: int) -> int | None:
    """Vị trí cung đại vận ứng với tuổi (tuổi mụ)."""
    for p in chart.palaces:
        if p.dai_van_start <= age <= p.dai_van_start + 9:
            return p.pos
    return None


# «An đồng hạn quyết» (Tử Vi Đẩu Số Toàn Thư, quyển 2): nhất mệnh, nhị tài, tam tật ách, tứ thê, ngũ phúc, lục quan lộc
DONG_HAN = ("Mệnh", "Tài Bạch", "Tật Ách", "Phu Thê", "Phúc Đức", "Quan Lộc")


def dong_han_at(chart: Chart, age: int) -> int | None:
    """Trẻ chưa vào đại vận đầu tiên (bắt đầu ở tuổi bằng số Cục): mỗi tuổi xem một cung, thay cho cung đại vận."""
    return chart.pos_of_cung(DONG_HAN[age - 1]) if 1 <= age < chart.cuc_so else None


def tieu_van_pos(chart: Chart, year: int) -> int:
    start = [10, 7, 4, 1][tam_hop_group(chart.year_chi)]  # Thân Tý Thìn→Tuất, Tị Dậu Sửu→Mùi, Dần Ngọ Tuất→Thìn, Hợi Mão Mùi→Sửu
    step = 1 if chart.is_male else -1
    return m12(start + step * (tuoi_mu(chart, year) - 1))


def luu_stars_for_can_chi(chart: Chart, can: int, chi: int, prefix: str = LUU_PREFIX) -> list[dict]:
    """Sao lưu theo Can Chi của năm (hoặc tháng) đang xét."""
    out = []

    def add(pos, name):
        out.append({"name": prefix + name, "pos": m12(pos), "base": name})

    loc_ton = [2, 3, 5, 6, 5, 6, 8, 9, 11, 0][can]
    add(loc_ton, "Lộc Tồn")
    add(loc_ton + 1, "Kình Dương")
    add(loc_ton - 1, "Đà La")
    khoi, viet = {0: (1, 7), 4: (1, 7), 1: (0, 8), 5: (0, 8), 6: (6, 2), 7: (6, 2),
                  2: (11, 9), 3: (11, 9), 8: (3, 5), 9: (3, 5)}[can]
    add(khoi, "Thiên Khôi")
    add(viet, "Thiên Việt")
    add([2, 11, 8, 5][tam_hop_group(chi)], "Thiên Mã")
    add(chi, "Thái Tuế")
    add(chi + 2, "Tang Môn")
    add(chi + 8, "Bạch Hổ")
    add(6 - chi, "Thiên Khốc")
    add(6 + chi, "Thiên Hư")
    # Lưu Văn Xương / Văn Khúc theo Can
    add([5, 6, 8, 9, 8, 9, 11, 0, 2, 3][can], "Văn Xương")
    add([9, 8, 6, 5, 6, 5, 3, 2, 0, 11][can], "Văn Khúc")
    # Lưu Tứ Hóa
    for hoa, target in zip(HOA_NAMES, chart.school["tu_hoa"][can]):
        pos = chart.star_pos.get(target)
        if pos is not None:
            out.append({"name": prefix + hoa, "pos": pos, "base": hoa, "target": target})
    return out


def year_can_chi(year: int) -> tuple[int, int]:
    return (year + 6) % 10, (year + 8) % 12


def month_can_chi(year: int, month: int) -> tuple[int, int]:
    yc, _ = year_can_chi(year)
    can_dan = (yc % 5 * 2 + 2) % 10
    return (can_dan + month - 1) % 10, (month + 1) % 12


def luu_nien(chart: Chart, year: int) -> dict:
    can, chi = year_can_chi(year)
    age = tuoi_mu(chart, year)
    dv = dai_van_at(chart, age)
    return {
        "year": year,
        "can_chi": can_chi_name(can, chi),
        "tuoi": age,
        "thai_tue_pos": chi,
        "tieu_van_pos": tieu_van_pos(chart, year),
        "dai_van_pos": dv if dv is not None else dong_han_at(chart, age),        # dai_van trống mà có cung: đang xem theo đồng hạn
        "dai_van": chart.palaces[dv].to_dict()["dai_van"] if dv is not None else None,
        "stars": luu_stars_for_can_chi(chart, can, chi),
    }


def dau_quan_pos(chart: Chart, year: int) -> int:
    """Cung tháng Giêng của năm xem: từ Thái Tuế năm xem đếm nghịch đến tháng sinh, thuận đến giờ sinh."""
    _, chi = year_can_chi(year)
    return m12(chi - (chart.lunar_month - 1) + chart.hour_chi)


def thang_gieng_tieu_han(chart: Chart, year: int) -> int:
    """Cách thứ hai (Vân Đằng Thái Thứ Lang): khởi từ cung Tiểu hạn thay vì Thái Tuế, rồi đếm như trên."""
    return m12(tieu_van_pos(chart, year) - (chart.lunar_month - 1) + chart.hour_chi)


def luu_nguyet(chart: Chart, year: int) -> list[dict]:
    """12 tháng âm lịch của năm xem (thêm tháng nhuận nếu có)."""
    first = dau_quan_pos(chart, year)
    leap = leap_month_of_year(year)
    months = []
    for m in range(1, 13):
        variants = [False, True] if leap == m else [False]
        for is_leap in variants:
            can, chi = month_can_chi(year, m)
            pos = m12(first + m - 1)
            d, mo, y = lunar_to_solar(1, m, year, is_leap)
            months.append({
                "month": m, "leap": is_leap,
                "label": f"Tháng {m}{' nhuận' if is_leap else ''}",
                "can_chi": can_chi_name(can, chi),
                "pos": pos,
                "solar_start": date(y, mo, d).isoformat(),
                "stars": luu_stars_for_can_chi(chart, can, chi, prefix="N."),
            })
    return months


def luu_nhat(chart: Chart, year: int, month: int, leap: bool = False) -> list[dict]:
    """Các ngày trong một tháng âm: cung lưu nhật = từ cung tháng đếm thuận theo ngày."""
    month_pos = m12(dau_quan_pos(chart, year) + month - 1)
    d, mo, y = lunar_to_solar(1, month, year, leap)
    start = date(y, mo, d)
    tz = default_tz(year)
    days = []
    for i in range(30):
        day = start + timedelta(days=i)
        lun = solar_to_lunar(day.day, day.month, day.year, tz)
        if lun.month != month or lun.leap != leap:
            break
        jd = jd_from_date(day.day, day.month, day.year)
        can, chi = (jd + 9) % 10, (jd + 1) % 12
        days.append({"lunar_day": lun.day, "solar": day.isoformat(), "can_chi": f"{CAN[can]} {CHI[chi]}",
                     "can": can, "chi": chi, "pos": m12(month_pos + lun.day - 1)})
    return days
