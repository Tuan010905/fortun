"""Bản gốc phần thiên văn: tính thẳng từ NASA JPL DE440s qua Skyfield (MIT).

App không dùng tệp này lúc chạy. scripts/dung_bang_sao.py lấy số liệu ở đây để dựng bảng rút gọn bang_sao.bin, còn
tests/test_saobang.py so bảng đó với bản gốc. Vị trí biểu kiến địa tâm, hoàng đạo và xuân phân thật của ngày."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

EPHEM = Path(__file__).resolve().parent.parent / "data" / "ephem" / "de440s.bsp"
MA = {"sun": "sun", "moon": "moon", **{k: f"{k} barycenter" for k in
      ("mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto")}}


@lru_cache
def sky():
    from skyfield.api import Loader
    if not EPHEM.exists():
        raise RuntimeError("Thiếu file lịch thiên văn data/ephem/de440s.bsp — xem docs/HANDOFF.md để tải.")
    load = Loader(str(EPHEM.parent), verbose=False)
    return load.timescale(builtin=True), load("de440s.bsp")


def kinh_do(key: str, t) -> float:
    from skyfield.framelib import ecliptic_frame
    _, eph = sky()
    return float(eph["earth"].at(t).observe(eph[MA[key]]).apparent().frame_latlon(ecliptic_frame)[1].degrees) % 360.0


def nut_that(t) -> float:
    """Nút Bắc «thật» (osculating): pháp tuyến mặt phẳng quỹ đạo tức thời của Mặt Trăng trong hệ hoàng đạo ngày."""
    from skyfield.framelib import ecliptic_frame
    _, eph = sky()
    r, v = (eph["moon"] - eph["earth"]).at(t).frame_xyz_and_velocity(ecliptic_frame)
    (rx, ry, rz), (vx, vy, vz) = r.km, v.km_per_s
    return math.degrees(math.atan2(ry * vz - rz * vy, -(rz * vx - rx * vz))) % 360.0


def do_nghieng(t) -> float:
    from skyfield.nutationlib import iau2000b_radians, mean_obliquity
    _, deps = iau2000b_radians(t)
    return float(mean_obliquity(t.tdb)) / 3600.0 + math.degrees(float(deps))
