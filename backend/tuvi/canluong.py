"""Cân lượng (cân xương tính số, tương truyền của Viên Thiên Cương): cộng trọng lượng năm + tháng + ngày + giờ sinh âm lịch.
Bảng số và nguồn đối chiếu: knowledge/can_luong.yaml."""
from __future__ import annotations

from .chart import Chart
from .constants import CAN, CHI
from .interpret import kb

THANG_TEN = ["Giêng", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Tám", "Chín", "Mười", "Mười Một", "Chạp"]


def _kb() -> dict:
    return kb()["can_luong"]


def luong_chi(x: float) -> str:
    """1.3 → «1 lượng 3 chỉ»; 0.5 → «5 chỉ»; 4.0 → «4 lượng»."""
    t = round(x * 10)
    l, c = divmod(t, 10)
    return " ".join(p for p in (f"{l} lượng" if l else "", f"{c} chỉ" if c else "") if p) or "0 chỉ"


def compute(chart: Chart) -> dict:
    k = _kb()
    nam = {name.replace("Tỵ", "Tị"): w for name, w in k["nam"].items()}
    can_chi = f"{CAN[chart.year_can]} {CHI[chart.year_chi]}"
    lun = chart.lunar
    parts = [
        {"muc": "Năm", "ten": f"{can_chi}", "luong": nam[can_chi]},
        {"muc": "Tháng", "ten": f"tháng {THANG_TEN[lun.month - 1]}{' (nhuận)' if lun.leap else ''}", "luong": k["thang"][lun.month - 1]},
        {"muc": "Ngày", "ten": f"mùng {lun.day}" if lun.day <= 10 else f"ngày {lun.day}", "luong": k["ngay"][lun.day - 1]},
        {"muc": "Giờ", "ten": f"giờ {CHI[chart.hour_chi]}", "luong": k["gio"][chart.hour_chi]},
    ]
    total = round(sum(p["luong"] for p in parts), 1)
    for p in parts:
        p["chu"] = luong_chi(p["luong"])
    return {
        "parts": parts, "tong": total, "tong_chu": luong_chi(total),
        "giai": k["giai"].get(f"{total:.1f}", ""),
        "thang_do": {"min": 2.1, "max": 7.1},
        "nguon": k["nguon"],
        "ghi_chu": "Phép tính dân gian để tham khảo; không có cơ sở khoa học. Tháng nhuận tính như tháng thường cùng số.",
    }
