"""Lời nhắc vận hạn mỗi sáng: một thông báo ngắn, riêng cho từng lá số (iPhone hiện khoảng 4 dòng).

Nói việc cụ thể trước: việc nào nên làm và giờ nào, việc nào nên chờ tới ngày nào; còn chỗ mới thêm điều cần để ý."""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .chonngay import THU
from .combos import Context
from .ngaynghi import mua_tet, ten_ngay
from .today import day_summary, trai_lich
from .vanthang import van_thang
from .viecngay import ViecNgay

DAI = 210
GIO_NHAC = 7


def _goi(ten: str) -> str:
    """«Nguyễn Văn An» → «An»; tên quá dài hoặc trống thì thôi."""
    t = (ten or "").split()
    return t[-1] if t and len(t[-1]) <= 14 else ""


def _cau(s: str) -> str:
    return s.strip().rstrip(".") + "."


def _nen(viec: dict, so: int) -> str:
    """«Nên: ký giấy tờ, gặp khách (13h–15h); hẹn hò (19h–21h).» Việc cùng giờ thì gộp."""
    if not viec["nen"]:
        return f"Chưa có việc nào thật hợp, {viec['nep']}."
    theo_gio: dict[str, list[str]] = {}
    for x in viec["nen"][:so]:
        theo_gio.setdefault(x["gio"]["khung"] if x["gio"] and not x["gio"]["qua"] else "", []).append(x["goi"])
    ds = "; ".join(", ".join(v) + (f" ({g})" if g else "") for g, v in theo_gio.items())
    return f"{'Nên' if viec['noi'] else 'Khá nhất hôm nay'}: {ds}."


def _cho(viec: dict, so: int) -> str:
    """Chỉ nêu việc có ngày cụ thể để chờ; không việc nào có ngày thì nói cách làm trong hôm nay."""
    ds = [f"{x['goi']} (tới {x['ngay']['ngan']})" for x in viec["cho"] if x["ngay"]][:so]
    if ds:
        return f"Nên chờ: {'; '.join(ds)}."
    return f"Nếu {viec['cho'][0]['goi']} thì {viec['cho'][0]['lam']}." if viec["cho"] else ""


def loi_nhac(chart: Chart, d: date, thang: dict | None = None, vn: ViecNgay | None = None, ctx: Context | None = None,
             gio: int = GIO_NHAC) -> dict:
    """thang: kết quả van_thang của năm âm chứa d, chỉ cần khi d là mùng 1. gio: giờ nhắc, không gợi ý giờ đã qua."""
    vn = vn or ViecNgay(chart, ctx)
    s = day_summary(chart, d, vn, ctx, gio)
    t, viec = s["t"], s["viec"]
    ten, muc = _goi(chart.inp.name), {"Bình": "bình thường"}.get(s["rating"], s["rating"].lower())
    ngay = ten_ngay(d) if mua_tet(d) in ("giao_thua", "tet") else f"{THU[d.weekday()]} {d:%d/%m}"
    tieu_de = f"{ten + ', ' if ten else ''}{ngay[:1].lower() + ngay[1:] if ten and 'Tết' in ngay else ngay}: {muc}, {s['score']}/100"

    dau = []
    if thang and t["lunar"].day == 1:
        m = next((x for x in thang["months"] if x["month"] == t["lunar"].month and x["leap"] == t["lunar"].leap), None)
        if m:
            dau.append(f"Sang {m['label'].lower()} âm lịch, vận tháng {m['score']}/100. {_cau(m['dung'])}")
    if "xung tuổi bạn" in s["co"]:
        dau.append("Hôm nay xung tuổi bạn.")
    if viec["xuat_hanh"]:
        dau.append(f"Giờ xuất hành đẹp: {viec['xuat_hanh']['khung']}, hướng {viec['xuat_hanh']['huong']}.")
    trai = trai_lich(s["score"], viec, s["co"])
    if trai:
        dau.append(f"Vận tốt nhưng gặp {trai}, việc lớn nên lùi.")

    # điều cần để ý: chỗ vướng trước, trừ khi chỗ thuận rõ hơn hẳn
    xep = sorted(s["luan"], key=lambda x: (-x["muc"], x["tone"]))
    y = next((x for x in xep if x["tone"] < 0), None) or next(iter(xep), None)
    y = f"{'Để ý' if y['tone'] < 0 else 'Thuận về' if y['tone'] > 0 else 'Về'} {y['ngan']}: {y['lam'][:1].lower()}{y['lam'][1:]}." if y else ""
    lich = "" if trai else "".join(f"Ngày {x}." for x in s["co"] if x != "xung tuổi bạn")

    def vua(*ds: str) -> bool:
        return len(" ".join(x for x in ds if x)) <= DAI

    nen = next((x for x in (_nen(viec, 3), _nen(viec, 2), _nen(viec, 1)) if vua(*dau, x)), "")
    cho = next((x for x in (_cho(viec, 2), _cho(viec, 1)) if vua(*dau, nen, x)), "")
    if y and not vua(*dau, nen, cho, y) and len(viec["cho"]) > 1 and vua(*dau, nen, _cho(viec, 1), y):
        cho = _cho(viec, 1)                 # bớt một việc nên chờ để còn chỗ cho điều cần để ý
    phan = [*dau, nen, cho]
    for x in (y, lich):
        if vua(*phan, x):
            phan.append(x)
    return {"title": tieu_de, "body": " ".join(x for x in phan if x), "url": "/?tab=hom_nay", "tag": f"hom-nay-{d.isoformat()}"}


def nhieu_ngay(chart: Chart, tu: date, so_ngay: int, ctx: Context | None = None, gio: int = GIO_NHAC) -> dict[str, dict]:
    """Tính sẵn lời nhắc cho nhiều ngày: bản không máy chủ cất trên điện thoại rồi tự lấy ra mỗi sáng."""
    ctx = ctx or Context.from_dict(None)
    nam: dict[int, dict] = {}
    out, vn = {}, ViecNgay(chart, ctx)
    for i in range(so_ngay):
        d = tu + timedelta(days=i)
        lun = vn.lr.lich(d)["lunar"]
        th = None
        if lun.day == 1:
            th = nam.get(lun.year) or nam.setdefault(lun.year, van_thang(chart, lun.year, ctx))
        out[d.isoformat()] = loi_nhac(chart, d, th, vn, ctx, gio)
    return out
