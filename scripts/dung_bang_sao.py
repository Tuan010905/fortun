"""Rút lịch thiên văn NASA JPL DE440s (32 MB) thành bảng nhỏ backend/tuvi/bang_sao.bin cho các năm 1900–2100.

Chạy lại khi cần:  backend/.venv/bin/python scripts/dung_bang_sao.py   (cần skyfield và backend/data/ephem/de440s.bsp)
Mỗi thiên thể: kinh độ hoàng đạo biểu kiến địa tâm trừ chương động, chia đoạn đều theo giờ TT, mỗi đoạn một đa thức Chebyshev,
hệ số làm tròn thành số nguyên. Không tính việc ánh sáng bị Mặt Trời bẻ cong: chỉ đáng kể (vài giây cung) khi hành tinh đi sát
sau Mặt Trời, mà lại làm đường cong gãy khúc, khó khớp. tuvi/saobang.py đọc lại; tests/test_saobang.py so với bản gốc.
"""
import json
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "backend"))
J2000 = 2451545.0
DAU, CUOI = 2415018.5 - J2000, 2488080.5 - J2000        # 30/12/1899 – 12/01/2100
# khóa → (số ngày mỗi đoạn, bậc)
DOAN = {
    "sun": (16, 10), "moon": (8, 15), "mercury": (16, 13), "venus": (16, 11), "mars": (32, 14), "jupiter": (32, 10),
    "saturn": (32, 9), "uranus": (32, 8), "neptune": (32, 8), "pluto": (32, 8), "node": (8, 14),
}
DON_VI = 1e-6       # độ


def _ham(key):
    from skyfield.framelib import ecliptic_frame
    from skyfield.nutationlib import iau2000b_radians
    from tuvi import bandosao_goc as g
    ts, eph = g.sky()

    def f(d):                       # d: ngày TT kể từ J2000 → kinh độ trừ chương động, độ
        t = ts.tt_jd(J2000 + d)
        dpsi = np.degrees(iau2000b_radians(t)[0])
        if key == "node":
            r, v = (eph["moon"] - eph["earth"]).at(t).frame_xyz_and_velocity(ecliptic_frame)
            (rx, ry, rz), (vx, vy, vz) = r.km, v.km_per_s
            lon = np.degrees(np.arctan2(ry * vz - rz * vy, -(rz * vx - rx * vz)))
        else:
            lon = eph["earth"].at(t).observe(eph[g.MA[key]]).apparent(deflectors=()).frame_latlon(ecliptic_frame)[1].degrees
        return lon - dpsi
    return f


def khop(key):
    ngay, bac = DOAN[key]
    f = _ham(key)
    n = int(np.ceil((CUOI - DAU) / ngay))
    nut = np.cos(np.pi * (np.arange(bac + 1) + 0.5) / (bac + 1))
    T = np.cos(np.outer(np.arange(bac + 1), np.arccos(nut)))
    he = np.empty((n, bac + 1), dtype=np.int64)
    for a in range(0, n, 1500):
        i = np.arange(a, min(n, a + 1500))
        d = (DAU + (i[:, None] + (nut + 1) / 2) * ngay)
        y = np.degrees(np.unwrap(np.radians(f(d.ravel()).reshape(d.shape)), axis=1))
        c = 2 / (bac + 1) * y @ T.T
        c[:, 0] /= 2
        c[:, 0] %= 360
        he[i] = np.rint(c / DON_VI)
    rong = [max(1, int(np.ceil((np.log2(np.abs(he[:, k]).max() + 1) + 1) / 8))) for k in range(bac + 1)]
    ma = b"".join(int(x).to_bytes(w, "little", signed=True) for dong in he for x, w in zip(dong, rong))
    return {"khoa": key, "ngay": ngay, "don_vi": DON_VI, "rong": rong, "doan": n}, ma


def gio():
    """Chênh TT − UTC (giây nhuận) và ΔT = TT − UT1, đúng như Skyfield."""
    from tuvi import bandosao_goc as g
    ts, _ = g.sky()
    d = np.arange(DAU, CUOI)
    y, m, dd = ts.tt_jd(J2000 + d + 0.5).tt_calendar()[:3]
    lech = np.rint(((ts.utc(y, m, dd).tt - J2000) - (np.floor(d + 0.5) - 0.5)) * 86400 - 32.184).astype(int)
    buoc = [[float(np.floor(d[i] + 0.5) - 0.5), int(lech[i])] for i in range(len(d)) if i == 0 or lech[i] != lech[i - 1]]
    dt = ts.tt_jd(J2000 + np.arange(DAU, CUOI + 30, 30)).delta_t
    return buoc, [int(x) for x in np.rint(dt * 1000)]


def main():
    with ProcessPoolExecutor(5) as p:
        kq = list(p.map(khop, DOAN))
    buoc, dt = gio()
    from skyfield import nutationlib as nl
    chuong = [[*map(int, nl.nals_t[i]),
               *map(float, nl.lunisolar_longitude_coefficients[i]), *map(float, nl.lunisolar_obliquity_coefficients[i])] for i in range(77)]
    dau = json.dumps({"dau": DAU, "cuoi": CUOI, "bang": [h for h, _ in kq], "giay_nhuan": buoc, "delta_t_ms": dt, "chuong_dong": chuong},
                     separators=(",", ":")).encode()
    ra = GOC / "backend" / "tuvi" / "bang_sao.bin"
    ra.write_bytes(struct.pack("<I", len(dau)) + dau + b"".join(m for _, m in kq))
    for h, m in kq:
        print(h["khoa"], h["rong"], len(m) // 1000, "KB")
    print(ra.name, ra.stat().st_size // 1000, "KB")


if __name__ == "__main__":
    main()
