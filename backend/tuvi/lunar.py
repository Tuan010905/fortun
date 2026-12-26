"""Lịch âm Việt Nam theo thuật toán của Hồ Ngọc Đức.

Tham khảo: https://www.informatik.uni-leipzig.de/~duc/amlich/calrules.html
Tất cả hàm nhận `tz` (múi giờ, giờ). Việt Nam dùng GMT+7 từ 1968; trước đó
lịch miền Bắc tính theo GMT+8 — dùng `default_tz(year)`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

PI = math.pi


def default_tz(year: int) -> float:
    return 8.0 if year < 1968 else 7.0


def jd_from_date(dd: int, mm: int, yy: int) -> int:
    a = (14 - mm) // 12
    y = yy + 4800 - a
    m = mm + 12 * a - 3
    jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
    if jd < 2299161:
        jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083
    return jd


def jd_to_date(jd: int) -> tuple[int, int, int]:
    if jd > 2299160:
        a = jd + 32044
        b = (4 * a + 3) // 146097
        c = a - (b * 146097) // 4
    else:
        b = 0
        c = jd + 32082
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = b * 100 + d - 4800 + m // 10
    return day, month, year


def _new_moon(k: int) -> float:
    T = k / 1236.85
    T2 = T * T
    T3 = T2 * T
    dr = PI / 180
    Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    Jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    C1 = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    C1 = C1 - 0.4068 * math.sin(Mpr * dr) + 0.0161 * math.sin(dr * 2 * Mpr)
    C1 = C1 - 0.0004 * math.sin(dr * 3 * Mpr)
    C1 = C1 + 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    C1 = C1 - 0.0074 * math.sin(dr * (M - Mpr)) + 0.0004 * math.sin(dr * (2 * F + M))
    C1 = C1 - 0.0004 * math.sin(dr * (2 * F - M)) - 0.0006 * math.sin(dr * (2 * F + Mpr))
    C1 = C1 + 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        deltat = -0.000278 + 0.000265 * T + 0.000262 * T2
    return Jd1 + C1 - deltat


def _sun_longitude(jdn: float) -> float:
    T = (jdn - 2451545.0) / 36525
    T2 = T * T
    dr = PI / 180
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M)
    DL += (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L = L - PI * 2 * math.floor(L / (PI * 2))
    return L


def get_new_moon_day(k: int, tz: float) -> int:
    return int(math.floor(_new_moon(k) + 0.5 + tz / 24))


def get_sun_longitude(day_number: int, tz: float) -> int:
    """Chỉ số cung hoàng đạo (0..11, mỗi cung 30°) lúc 0h của ngày."""
    return int(math.floor(_sun_longitude(day_number - 0.5 - tz / 24) / PI * 6))


def get_lunar_month11(yy: int, tz: float) -> int:
    off = jd_from_date(31, 12, yy) - 2415021
    k = int(math.floor(off / 29.530588853))
    nm = get_new_moon_day(k, tz)
    if get_sun_longitude(nm, tz) >= 9:
        nm = get_new_moon_day(k - 1, tz)
    return nm


def get_leap_month_offset(a11: int, tz: float) -> int:
    k = int(math.floor((a11 - 2415021.076998695) / 29.530588853 + 0.5))
    i = 1
    arc = get_sun_longitude(get_new_moon_day(k + i, tz), tz)
    while True:
        last = arc
        i += 1
        arc = get_sun_longitude(get_new_moon_day(k + i, tz), tz)
        if not (arc != last and i < 14):
            break
    return i - 1


@dataclass(frozen=True)
class LunarDate:
    day: int
    month: int
    year: int
    leap: bool


def nam_am(d) -> tuple[int, int]:
    """(năm âm đang sống, năm đầu tiên nên nhìn tới). Trước Tết vẫn là năm âm cũ; từ tháng 11 âm trở đi thì năm cũ coi như đã xong."""
    l = solar_to_lunar(d.day, d.month, d.year)
    return l.year, l.year + (l.month >= 11)


def solar_to_lunar(dd: int, mm: int, yy: int, tz: float | None = None) -> LunarDate:
    if tz is None:
        tz = default_tz(yy)
    day_number = jd_from_date(dd, mm, yy)
    k = int(math.floor((day_number - 2415021.076998695) / 29.530588853))
    month_start = get_new_moon_day(k + 1, tz)
    if month_start > day_number:
        month_start = get_new_moon_day(k, tz)
    a11 = get_lunar_month11(yy, tz)
    b11 = a11
    if a11 >= month_start:
        lunar_year = yy
        a11 = get_lunar_month11(yy - 1, tz)
    else:
        lunar_year = yy + 1
        b11 = get_lunar_month11(yy + 1, tz)
    lunar_day = day_number - month_start + 1
    diff = int(math.floor((month_start - a11) / 29))
    lunar_leap = False
    lunar_month = diff + 11
    if b11 - a11 > 365:
        leap_month_diff = get_leap_month_offset(a11, tz)
        if diff >= leap_month_diff:
            lunar_month = diff + 10
            if diff == leap_month_diff:
                lunar_leap = True
    if lunar_month > 12:
        lunar_month -= 12
    if lunar_month >= 11 and diff < 4:
        lunar_year -= 1
    return LunarDate(lunar_day, lunar_month, lunar_year, lunar_leap)


def lunar_to_solar(lunar_day: int, lunar_month: int, lunar_year: int, lunar_leap: bool = False,
                   tz: float | None = None) -> tuple[int, int, int]:
    if tz is None:
        tz = default_tz(lunar_year)
    if lunar_month < 11:
        a11 = get_lunar_month11(lunar_year - 1, tz)
        b11 = get_lunar_month11(lunar_year, tz)
    else:
        a11 = get_lunar_month11(lunar_year, tz)
        b11 = get_lunar_month11(lunar_year + 1, tz)
    k = int(math.floor(0.5 + (a11 - 2415021.076998695) / 29.530588853))
    off = lunar_month - 11
    if off < 0:
        off += 12
    if b11 - a11 > 365:
        leap_off = get_leap_month_offset(a11, tz)
        leap_month = leap_off - 2
        if leap_month < 0:
            leap_month += 12
        if lunar_leap and lunar_month != leap_month:
            raise ValueError(f"Năm {lunar_year} không có tháng {lunar_month} nhuận")
        if lunar_leap or off >= leap_off:
            off += 1
    elif lunar_leap:
        raise ValueError(f"Năm {lunar_year} không có tháng nhuận")
    month_start = get_new_moon_day(k + off, tz)
    return jd_to_date(month_start + lunar_day - 1)


def leap_month_of_year(lunar_year: int, tz: float | None = None) -> int | None:
    """Tháng nhuận của năm âm lịch (None nếu không nhuận)."""
    for m in range(1, 13):
        try:
            lunar_to_solar(1, m, lunar_year, True, tz)
            return m
        except ValueError:
            continue
    return None
