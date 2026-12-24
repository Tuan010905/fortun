"""Lời nhắc vận hạn mỗi sáng: một thông báo ngắn, riêng cho từng lá số (iPhone hiện khoảng 4 dòng)."""
from __future__ import annotations

from datetime import date, timedelta

from .analysis import DOMAIN_OF_CUNG, DOMAINS
from .chart import Chart
from .chonngay import good_hours, traditional
from .combos import Context
from .forecast import TIPS
from .today import DAY_FOCUS, day_summary
from .vanthang import van_thang

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
GIO_NGAY = {"Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất"}      # 7h–21h: giờ còn dùng được sau khi đọc lời nhắc sáng
DAI = 210
# câu khuyên → mảng, để không ghép hai câu trái nhau về cùng một chuyện
_MANG = {**{v: d for d, t in TIPS.items() for v in t.values()},
         **{f"Dành thời gian cho {v}": d for d, v in DAY_FOCUS.items()}}


def _goi(ten: str) -> str:
    """«Nguyễn Văn An» → «An»; tên quá dài hoặc trống thì thôi."""
    t = (ten or "").split()
    return t[-1] if t and len(t[-1]) <= 14 else ""


def _cau(s: str) -> str:
    return s.strip().rstrip(".") + "."


def loi_nhac(chart: Chart, d: date, thang: dict | None = None) -> dict:
    """thang: kết quả van_thang của năm âm chứa d, chỉ cần khi d là mùng 1."""
    s = day_summary(chart, d)
    t, diem = s["t"], s["score"]
    muc = {"Bình": "bình thường"}.get(s["rating"], s["rating"].lower())
    ten = _goi(chart.inp.name)
    tieu_de = f"{ten + ', ' if ten else ''}{THU[d.weekday()]} {d:%d/%m}: {muc}"

    xung = any(r["tone"] < 0 and "với tuổi" in r["text"] for r in s["reasons"])
    co = [x for x, on in (("ngày xung tuổi bạn", xung), ("Tam Nương", t["tam_nuong"]), ("Nguyệt Kỵ", t["nguyet_ky"])) if on]
    dau = f"Vận {diem}/100"
    if s["cung"]:
        dau += f", nổi nhất là {DOMAINS[DOMAIN_OF_CUNG[s['cung']]].lower()}"
    phan = [dau + (f" ({', '.join(co)})" if co else "") + "."]

    if thang and t["lunar"].day == 1:
        m = next((x for x in thang["months"] if x["month"] == t["lunar"].month and x["leap"] == t["lunar"].leap), None)
        if m:
            phan.append(f"Hôm nay sang {m['label'].lower()} âm lịch, vận tháng {m['score']}/100. {_cau(m['dung'])}")

    truoc, sau = (s["avoid"], s["do"]) if diem < 45 else (s["do"], s["avoid"])
    chinh = (truoc or sau)[:1]
    phu = [x for x in (sau if truoc and diem >= 45 else []) if not chinh or _MANG.get(x) != _MANG.get(chinh[0]) or _MANG.get(x) is None][:1]
    gio = [f"{h['chi']} {h['khung']}" for h in good_hours(t["chi"], [chart.year_chi]) if h["chi"] in GIO_NGAY][:2]
    cuoi = f"Giờ tốt: {', '.join(gio)}." if gio else ""
    for x in chinh + phu:
        if len(" ".join([*phan, _cau(x), cuoi])) <= DAI:
            phan.append(_cau(x))
    if cuoi:
        phan.append(cuoi)
    return {"title": tieu_de, "body": " ".join(phan), "url": "/?tab=hom_nay", "tag": f"hom-nay-{d.isoformat()}"}


def nhieu_ngay(chart: Chart, tu: date, so_ngay: int, ctx: Context | None = None) -> dict[str, dict]:
    """Tính sẵn lời nhắc cho nhiều ngày: bản không máy chủ cất trên điện thoại rồi tự lấy ra mỗi sáng."""
    ctx = ctx or Context.from_dict(None)
    nam: dict[int, dict] = {}
    out = {}
    for i in range(so_ngay):
        d = tu + timedelta(days=i)
        lun = traditional(d)["lunar"]
        th = None
        if lun.day == 1:
            th = nam.get(lun.year) or nam.setdefault(lun.year, van_thang(chart, lun.year, ctx))
        out[d.isoformat()] = loi_nhac(chart, d, th)
    return out

