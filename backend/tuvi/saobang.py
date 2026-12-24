"""Vị trí Mặt Trời, Mặt Trăng, hành tinh và giờ sao từ bảng rút gọn của NASA JPL DE440s (bang_sao.bin), chỉ dùng Python thuần.

Nhờ vậy Bản đồ sao chạy được ngay trong trình duyệt, không cần Skyfield, numpy và tệp 32 MB. Phạm vi 1900–2100.
Thời gian d là số ngày TT kể từ J2000 (JD 2451545.0). Sai lệch so với bản gốc: tests/test_saobang.py."""
from __future__ import annotations

import json
import math
import struct
from bisect import bisect_right
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

J2000 = 2451545.0
_J2000_UTC = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
# các đối số cơ bản của chương động (giây cung; và giây cung mỗi thế kỷ): l, l', F, D, Ω
_DOI_SO = ((485868.249036, 1717915923.2178), (1287104.79305, 129596581.0481), (335779.526232, 1739527262.8478),
           (1072260.70369, 1602961601.2090), (450160.398036, -6962890.5431))


@lru_cache
def _bang():
    raw = (Path(__file__).parent / "bang_sao.bin").read_bytes()
    n = struct.unpack_from("<I", raw)[0]
    dau = json.loads(raw[4:4 + n])
    vt = 4 + n
    for b in dau["bang"]:
        b["tu"], b["dai"] = vt, sum(b["rong"])
        vt += b["dai"] * b["doan"]
    dau["bang"] = {b["khoa"]: b for b in dau["bang"]}
    dau["moc"] = [m for m, _ in dau["giay_nhuan"]]
    return raw, dau


def _tra(khoa: str, d: float) -> float:
    raw, dau = _bang()
    b = dau["bang"][khoa]
    if not dau["dau"] <= d <= dau["cuoi"]:
        raise ValueError("ngày ngoài phạm vi 1900–2100")
    x = (d - dau["dau"]) / b["ngay"]
    i = min(int(x), b["doan"] - 1)
    x = 2 * (x - i) - 1
    vt, he = b["tu"] + i * b["dai"], []
    for w in b["rong"]:
        he.append(int.from_bytes(raw[vt:vt + w], "little", signed=True))
        vt += w
    b1 = b2 = 0.0                                   # Clenshaw
    for c in reversed(he[1:]):
        b1, b2 = 2 * x * b1 - b2 + c, b1
    return (he[0] + x * b1 - b2) * b["don_vi"]


def ngay_tt(utc: datetime) -> float:
    """Thời điểm UTC → số ngày TT kể từ J2000."""
    _, dau = _bang()
    d = (utc - _J2000_UTC).total_seconds() / 86400
    i = max(0, bisect_right(dau["moc"], d) - 1)
    return d + (dau["giay_nhuan"][i][1] + 32.184) / 86400


@lru_cache(maxsize=64)
def chuong_dong(d: float) -> tuple[float, float]:
    """Chương động kinh độ và độ nghiêng (độ), mô hình IAU 2000B."""
    t = d / 36525
    a = [math.radians(((x + y * t) % 1296000) / 3600) for x, y in _DOI_SO]
    psi, eps = -0.000135e7, 0.000388e7
    for *n, p0, p1, p2, e0, e1, e2 in _bang()[1]["chuong_dong"]:
        g = sum(x * y for x, y in zip(n, a))
        s, c = math.sin(g), math.cos(g)
        psi += (p0 + p1 * t) * s + p2 * c
        eps += (e0 + e1 * t) * c + e2 * s
    return psi / 3.6e10, eps / 3.6e10


def _nghieng_tb(d: float) -> float:
    t = d / 36525
    return ((((-0.0000000434 * t - 0.000000576) * t + 0.00200340) * t - 0.0001831) * t - 46.836769) * t / 3600 + 84381.406 / 3600


def do_nghieng(d: float) -> float:
    """Độ nghiêng thật của hoàng đạo (độ)."""
    return _nghieng_tb(d) + chuong_dong(d)[1]


def kinh_do(khoa: str, d: float) -> float:
    """Kinh độ hoàng đạo biểu kiến của ngày (độ). «node» là Nút Bắc «thật» của Mặt Trăng."""
    return (_tra(khoa, d) + chuong_dong(d)[0]) % 360.0


def gio_sao(d: float) -> float:
    """Giờ sao biểu kiến Greenwich (độ)."""
    _, dau = _bang()
    x = (d - dau["dau"]) / 30
    i = min(int(x), len(dau["delta_t_ms"]) - 2)
    a, b = dau["delta_t_ms"][i:i + 2]
    ut1 = d - (a + (b - a) * (x - i)) / 86400000
    goc = (0.7790572732640 + 0.00273781191135448 * ut1 + ut1 % 1.0) % 1.0 * 360      # J2000 là giữa trưa: phần lẻ của JD bằng phần lẻ của d
    t = d / 36525
    tue = ((((-0.0000000368 * t - 0.000029956) * t - 0.00000044) * t + 1.3915817) * t + 4612.156534) * t + 0.014506
    return (goc + tue / 3600 + chuong_dong(d)[0] * math.cos(math.radians(_nghieng_tb(d)))) % 360.0
