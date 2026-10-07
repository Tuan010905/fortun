"""Bản đồ sao (chiêm tinh phương Tây, hoàng đạo nhiệt đới) — phần tính toán thiên văn.

- Vị trí: lịch thiên văn NASA JPL DE440s qua Skyfield (MIT). Vị trí biểu kiến địa tâm, hoàng đạo và xuân phân của ngày
  (true equinox of date) — đúng quy ước chiêm tinh hiện đại. Đã đối chiếu JPL Horizons (tests/test_bandosao.py).
- Nút Bắc Mặt Trăng: «thật» (osculating, từ vector vị trí–vận tốc Mặt Trăng) và «trung bình» (Meeus, Astronomical
  Algorithms ch.47).
- Cung Mọc (ASC), Thiên đỉnh (MC): công thức cầu chuẩn từ giờ sao địa phương (RAMC) và độ nghiêng hoàng đạo thật.
- Nhà: Placidus (lặp theo cung bán nhật), Toàn cung (Whole Sign), Đều (Equal). Vùng cực Placidus không xác định
  → tự chuyển sang Porphyry và ghi chú.
- Múi giờ: IANA tzdb (Asia/Ho_Chi_Minh theo sách Trần Tiến Bình 2005); miền Bắc từ 1955-07-01 dùng +7.
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

EPHEM = Path(__file__).resolve().parent.parent / "data" / "ephem" / "de440s.bsp"

SIGNS = ["Bạch Dương", "Kim Ngưu", "Song Tử", "Cự Giải", "Sư Tử", "Xử Nữ",
         "Thiên Bình", "Bọ Cạp", "Nhân Mã", "Ma Kết", "Bảo Bình", "Song Ngư"]
SIGNS_EN = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius",
            "Capricorn", "Aquarius", "Pisces"]
GLYPH_SIGN = "♈♉♊♋♌♍♎♏♐♑♒♓"
# khóa nội bộ → (tên Việt, ký hiệu, mã JPL)
PLANETS = [
    ("sun", "Mặt Trời", "☉", "sun"), ("moon", "Mặt Trăng", "☽", "moon"),
    ("mercury", "Sao Thủy", "☿", "mercury barycenter"), ("venus", "Sao Kim", "♀", "venus barycenter"),
    ("mars", "Sao Hỏa", "♂", "mars barycenter"), ("jupiter", "Sao Mộc", "♃", "jupiter barycenter"),
    ("saturn", "Sao Thổ", "♄", "saturn barycenter"), ("uranus", "Sao Thiên Vương", "♅", "uranus barycenter"),
    ("neptune", "Sao Hải Vương", "♆", "neptune barycenter"), ("pluto", "Sao Diêm Vương", "♇", "pluto barycenter"),
]
NORTH_VN_LAT = 17.0  # vĩ tuyến 17 (sông Bến Hải ~17,0°B)


# ---------------- thiên văn ----------------
@lru_cache
def _sky():
    from skyfield.api import Loader
    if not EPHEM.exists():
        raise RuntimeError("Thiếu file lịch thiên văn data/ephem/de440s.bsp — xem docs/HANDOFF.md để tải.")
    load = Loader(str(EPHEM.parent), verbose=False)
    return load.timescale(builtin=True), load("de440s.bsp")


def _norm(x: float) -> float:
    return x % 360.0


def ecl_of_date(t, body) -> tuple[float, float]:
    """Kinh độ, vĩ độ hoàng đạo biểu kiến (độ) — ecliptic & equinox of date."""
    from skyfield.framelib import ecliptic_frame
    _, eph = _sky()
    lat, lon, _ = eph["earth"].at(t).observe(body).apparent().frame_latlon(ecliptic_frame)
    return float(lon.degrees) % 360.0, float(lat.degrees)


def true_node(t) -> float:
    """Nút Bắc «thật» (osculating): pháp tuyến mặt phẳng quỹ đạo tức thời của Mặt Trăng trong hệ hoàng đạo ngày."""
    from skyfield.framelib import ecliptic_frame
    _, eph = _sky()
    rel = (eph["moon"] - eph["earth"]).at(t)
    r, v = rel.frame_xyz_and_velocity(ecliptic_frame)
    rx, ry, rz = r.km
    vx, vy, vz = v.km_per_s
    hx, hy = ry * vz - rz * vy, rz * vx - rx * vz
    return math.degrees(math.atan2(hx, -hy)) % 360.0


def mean_node(t) -> float:
    T = (float(t.tt) - 2451545.0) / 36525.0
    return (125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + T ** 3 / 467441 - T ** 4 / 60616000) % 360.0


def obliquity_true(t) -> float:
    from skyfield.nutationlib import iau2000b_radians, mean_obliquity
    _, deps = iau2000b_radians(t)
    return float(mean_obliquity(t.tdb)) / 3600.0 + math.degrees(float(deps))


def ramc(t, lon: float) -> float:
    return _norm(float(t.gast) * 15.0 + lon)


def mc_asc(ra_mc: float, eps: float, lat: float) -> tuple[float, float]:
    r, e, f = map(math.radians, (ra_mc, eps, lat))
    mc = math.degrees(math.atan2(math.sin(r), math.cos(r) * math.cos(e))) % 360.0
    asc = math.degrees(math.atan2(math.cos(r), -(math.sin(r) * math.cos(e) + math.tan(f) * math.sin(e)))) % 360.0
    return mc, asc


def _lon_from_ra(ra: float, eps: float) -> float:
    """Kinh độ hoàng đạo của điểm trên hoàng đạo có xích kinh ra."""
    r, e = math.radians(ra), math.radians(eps)
    return math.degrees(math.atan2(math.sin(r), math.cos(r) * math.cos(e))) % 360.0


def _decl(lon: float, eps: float) -> float:
    return math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lon))))


def placidus(ra_mc: float, eps: float, lat: float) -> list[float] | None:
    """12 đỉnh nhà Placidus (độ). None nếu không xác định (vùng cực)."""
    mc, asc = mc_asc(ra_mc, eps, lat)
    tf = math.tan(math.radians(lat))

    def cusp(frac: float, nocturnal: bool) -> float | None:
        ra = _norm(ra_mc + (180.0 - 90.0 * frac * 2 if nocturnal else 90.0 * frac * 2))  # đoán ban đầu
        for _ in range(60):
            lon = _lon_from_ra(ra, eps)
            x = -tf * math.tan(math.radians(_decl(lon, eps)))
            if abs(x) > 1:
                return None
            sa = math.degrees(math.acos(x))           # cung bán nhật
            new = _norm(ra_mc + (180.0 - frac * (180.0 - sa) if nocturnal else frac * sa))
            if abs(((new - ra + 180) % 360) - 180) < 1e-9:
                break
            ra = new
        return _lon_from_ra(ra, eps)

    c11, c12 = cusp(1 / 3, False), cusp(2 / 3, False)
    c2, c3 = cusp(2 / 3, True), cusp(1 / 3, True)
    if None in (c11, c12, c2, c3):
        return None
    c = [asc, c2, c3, _norm(mc + 180), 0, 0, _norm(asc + 180), 0, 0, mc, c11, c12]
    c[4], c[5] = _norm(c11 + 180), _norm(c12 + 180)
    c[7], c[8] = _norm(c2 + 180), _norm(c3 + 180)
    return c


def porphyry(mc: float, asc: float) -> list[float]:
    ic, dsc = _norm(mc + 180), _norm(asc + 180)
    q1 = (ic - asc) % 360 / 3      # nhà 1–3
    q2 = (dsc - ic) % 360 / 3      # nhà 4–6
    c = [asc, asc + q1, asc + 2 * q1, ic, ic + q2, ic + 2 * q2]
    return [_norm(x) for x in c + [x + 180 for x in c]]


def house_of(lon: float, cusps: list[float]) -> int:
    for i in range(12):
        a, b = cusps[i], cusps[(i + 1) % 12]
        if (lon - a) % 360 < (b - a) % 360:
            return i + 1
    return 12


# ---------------- múi giờ ----------------
def tz_offset(local: datetime, tz: str, lat: float | None = None) -> timedelta:
    """Độ lệch UTC tại thời điểm sinh. tz: tên IANA hoặc «+07:00». Việt Nam: miền Bắc từ 1955-07-01 là +7."""
    if tz.startswith(("+", "-")):
        sign = 1 if tz[0] == "+" else -1
        h, m = (tz[1:].split(":") + ["0"])[:2]
        return timedelta(hours=sign * int(h), minutes=sign * int(m))
    if tz == "Asia/Ho_Chi_Minh" and lat is not None and lat >= NORTH_VN_LAT and local >= datetime(1955, 7, 1):
        return timedelta(hours=7)
    return local.replace(tzinfo=ZoneInfo(tz)).utcoffset()


# ---------------- bản đồ ----------------
def fmt_deg(lon: float) -> str:
    d = lon % 30
    deg = int(d)
    mi = int(round((d - deg) * 60))
    if mi == 60:
        deg, mi = deg + 1, 0
    return f"{deg}°{mi:02d}′"


def sign_of(lon: float) -> int:
    return int(lon // 30) % 12


def compute(local: datetime, lat: float, lon: float, tz: str, house_system: str = "placidus") -> dict:
    """Tính bản đồ sao. local: giờ địa phương (không tz)."""
    ts, eph = _sky()
    off = tz_offset(local, tz, lat)
    utc = (local - off).replace(tzinfo=timezone.utc)
    t = ts.from_datetime(utc)
    t1, t0 = ts.tt_jd(t.tt + 0.5), ts.tt_jd(t.tt - 0.5)

    bodies = []
    for key, vi, glyph, code in PLANETS:
        lo, la = ecl_of_date(t, eph[code])
        speed = ((ecl_of_date(t1, eph[code])[0] - ecl_of_date(t0, eph[code])[0] + 180) % 360) - 180
        bodies.append({"key": key, "ten": vi, "ky_hieu": glyph, "lon": lo, "lat": la, "toc_do": speed,
                       "nghich_hanh": bool(speed < 0)})
    nn = true_node(t)
    nn_speed = ((true_node(t1) - true_node(t0) + 180) % 360) - 180
    bodies.append({"key": "node", "ten": "Nút Bắc (La Hầu)", "ky_hieu": "☊", "lon": nn, "lat": 0.0,
                   "toc_do": nn_speed, "nghich_hanh": bool(nn_speed < 0), "mean": mean_node(t)})
    bodies.append({"key": "south_node", "ten": "Nút Nam (Kế Đô)", "ky_hieu": "☋", "lon": _norm(nn + 180), "lat": 0.0,
                   "toc_do": nn_speed, "nghich_hanh": bool(nn_speed < 0)})

    eps = obliquity_true(t)
    rmc = ramc(t, lon)
    mc, asc = mc_asc(rmc, eps, lat)
    note = None
    if house_system == "whole":
        start = sign_of(asc) * 30.0
        cusps = [_norm(start + 30 * i) for i in range(12)]
    elif house_system == "equal":
        cusps = [_norm(asc + 30 * i) for i in range(12)]
    else:
        cusps = placidus(rmc, eps, lat)
        if cusps is None:
            cusps = porphyry(mc, asc)
            note = "Nơi sinh ở vùng cực, hệ nhà Placidus không xác định — đã dùng Porphyry."
            house_system = "porphyry"

    for b in bodies:
        b["cung"] = sign_of(b["lon"])
        b["do"] = fmt_deg(b["lon"])
        b["nha"] = house_of(b["lon"], cusps)
    points = {
        "asc": {"ten": "Cung Mọc (ASC)", "lon": asc, "cung": sign_of(asc), "do": fmt_deg(asc)},
        "mc": {"ten": "Thiên đỉnh (MC)", "lon": mc, "cung": sign_of(mc), "do": fmt_deg(mc)},
        "dsc": {"ten": "Điểm Lặn (DSC)", "lon": _norm(asc + 180), "cung": sign_of(_norm(asc + 180)),
                "do": fmt_deg(_norm(asc + 180))},
        "ic": {"ten": "Thiên để (IC)", "lon": _norm(mc + 180), "cung": sign_of(_norm(mc + 180)),
               "do": fmt_deg(_norm(mc + 180))},
    }
    sun, moon = bodies[0], bodies[1]
    is_day = house_of(sun["lon"], [_norm(asc + 30 * i) for i in range(12)]) >= 7  # Mặt Trời trên đường chân trời
    return {
        "utc": utc.isoformat(), "offset": off.total_seconds() / 3600, "jd_tt": float(t.tt),
        "lat": lat, "lon": lon, "tz": tz, "he_nha": house_system, "ghi_chu_nha": note,
        "bodies": bodies, "points": points,
        "cusps": [{"nha": i + 1, "lon": c, "cung": sign_of(c), "do": fmt_deg(c)} for i, c in enumerate(cusps)],
        "obliquity": eps, "ramc": rmc, "ban_ngay": is_day,
        "pha_trang": (moon["lon"] - sun["lon"]) % 360,
    }
