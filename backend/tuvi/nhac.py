"""Lời nhắc vận hạn mỗi sáng: một thông báo ngắn, riêng cho từng lá số.

Tiêu đề nói thẳng việc đáng làm nhất và giờ làm. Thân tin, quan trọng trước: việc nên chờ tới ngày nào, giờ nào dễ vướng chuyện gì,
việc hợp thứ hai, cách làm. Màn hình khóa iPhone hiện khoảng bốn dòng, tức gần 180 chữ cái, nên tin không dài hơn mức ấy."""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .chonngay import PERSONAL_FLOOR, VIEC_NHO
from .combos import Context
from .ngaynghi import mua_tet, ten_ngay
from .today import day_summary, trai_lich
from .vanthang import van_thang
from .viecngay import THU_NGAN, ViecNgay

DAI, DAI_TIEU_DE = 178, 44
GIO_NHAC = 7


def _goi(ten: str) -> str:
    """«Nguyễn Văn An» → «An»; tên quá dài hoặc trống thì thôi."""
    t = (ten or "").split()
    return t[-1] if t and len(t[-1]) <= 14 else ""


def _thuong(s: str) -> str:
    return s[:1].lower() + s[1:]


def _gio(x: dict) -> str:
    return x["gio"]["khung"] if x["gio"] and not x["gio"]["qua"] and not x["gio"]["kem"] else ""


def _chinh_yeu(viec: dict) -> list[dict]:
    """Việc hợp hôm nay, đáng nói nhất trước: tới hẹn, rồi đúng ngày hợp nhất của đợt, rồi việc chính, rồi điểm."""
    return sorted(viec["nen"], key=lambda x: (not x["hen"], not (x["dinh"] and x["chinh"]), not x["chinh"], -x["diem"])) if viec["noi"] else []


def _ngay_nay(s: dict, trai: str | None, hoc: bool) -> str:
    """Tiêu đề khi không có việc nào thật hợp."""
    kieng = next((x for x in s["co"] if x != "xung tuổi bạn"), None)
    if "xung tuổi bạn" in s["co"]:
        return "xung tuổi bạn, việc lớn để sau"
    if kieng:
        return f"ngày {kieng}, chưa nên việc lớn"
    if trai:
        return "vận tốt, lịch xấu, lùi việc lớn"
    if s["score"] < 45:
        return "nên đi chậm, giữ là chính"
    return "ngày thường, cứ học đều" if hoc else "ngày thường, chưa hợp việc lớn"


def _tieu_de(ten: str, d: date, y: list[str]) -> str:
    """Câu đầy đủ nhất còn vừa một dòng: bớt tên trước, rồi bớt ngày tháng, giờ thì giữ tới cùng."""
    ngay = [ten_ngay(d)] if mua_tet(d) in ("giao_thua", "tet") else [f"{THU_NGAN[d.weekday()]} {d:%d/%m}", THU_NGAN[d.weekday()]]
    ung = [f"{dau}: {c}" for c in y for dau in [*([f"{ten}, {_thuong(ngay[0]) if 'Tết' in ngay[0] else ngay[0]}"] if ten else []), *ngay]]
    return next((x for x in ung if len(x) <= DAI_TIEU_DE), ung[-1])


def loi_nhac(chart: Chart, d: date, thang: dict | None = None, vn: ViecNgay | None = None, ctx: Context | None = None,
             gio: int = GIO_NHAC) -> dict:
    """thang: kết quả van_thang của năm âm chứa d, chỉ cần khi d là mùng 1. gio: giờ nhắc, không gợi ý giờ đã qua."""
    vn = vn or ViecNgay(chart, ctx)
    s = day_summary(chart, d, vn, ctx, gio)
    t, viec, trai = s["t"], s["viec"], trai_lich(s["score"], s["viec"], s["co"])
    nen, xh, cho, can = _chinh_yeu(viec), viec["xuat_hanh"], [x for x in viec["cho"] if x["ngay"]], viec["can_than"]
    # ngày xung tuổi hoặc vận riêng thấp thì tiêu đề phải nói điều ấy trước, việc hợp để trong thân tin
    giao_thua = mua_tet(d) == "giao_thua"
    dau = nen[0] if nen and (nen[0]["chinh"] or nen[0]["key"] not in VIEC_NHO or giao_thua) and "xung tuổi bạn" not in s["co"] and s["score"] >= PERSONAL_FLOOR and not xh else None

    if xh:
        y = [f"xuất hành {xh['khung']}, hướng {xh['huong']}", f"xuất hành {xh['khung']}"]
    elif dau:
        y = [f"hợp {dau['goi']}" + (f" {_gio(dau)}" if _gio(dau) else ""), f"hợp {dau['goi']}"]
    elif giao_thua and "xung tuổi bạn" not in s["co"]:
        y = ["cứ thong thả đón Tết"]
    else:
        y = [_ngay_nay(s, trai, vn.hoan_canh(d).hoc)]

    # mỗi mục: (thứ tự hiện, câu); xếp theo mức cần thiết rồi lấy dần cho tới khi hết chỗ
    muc: list[tuple[int, list[str]]] = []
    if thang and t["lunar"].day == 1 and (m := next((x for x in thang["months"] if x["month"] == t["lunar"].month and x["leap"] == t["lunar"].leap), None)):
        muc.append((0, [f"Sang {m['label'].lower()} âm, cả tháng: {_thuong(m['chot'].split('. ', 1)[1])}"]))
    con = [x for x in nen if x is not dau]
    if dau is None and con:
        ds = [f"{x['goi']}" + (f" {_gio(x)}" if _gio(x) else "") for x in con]
        muc.append((1, [f"{'Vẫn hợp' if s['co'] or s['score'] < 45 else 'Hợp'}: {'; '.join(ds[:n])}." for n in (2, 1) if len(ds) >= n]))
        con = []
    if cho:
        ds = [f"{x['goi']} tới {x['ngay']['ngan']}" + (f" ({x['ngay']['khung']})" if x["ngay"]["khung"] else "") for x in cho]
        ngan = [f"{x['goi']} tới {x['ngay']['ngan']}" for x in cho]
        muc.append((3, [f"Nên chờ: {'; '.join(z)}." for z in (ds[:2], ngan[:2], ds[:1], ngan[:1])]))
    if can and not can["qua"]:
        muc.append((4, [f"{can['khung']} để ý {can['ten']}: {can['lam']}."]))
    if con:
        muc.append((2, [f"Cũng hợp: {x['goi']}" + (f" {_gio(x)}" if _gio(x) else "") + "." for x in con[:1]]))
    loc = next((x for x in s["luan"] if x["tone"] > 0), None)
    if dau:
        muc.append((1, [f"{dau['lam']}."]))
        if dau["hon"]:
            muc.append((2, [f"{dau['hon']['ngan']} còn hợp hơn."]))
    elif loc:
        muc.append((1 if not nen else 2, [f"Thuận chuyện {loc['ngan']}{' ' + loc['gio'] if loc['gio'] and int(loc['gio'].split('h')[0]) >= gio else ''}: {_thuong(loc['lam'])}."]))
    if not cho and viec["cho"]:
        muc.append((3, [f"Nếu phải {viec['cho'][0]['goi']}: {viec['cho'][0]['lam']}."]))
    muc.append((6, [f"Vận riêng {s['score']}/100."]))

    lay: list[tuple[int, str]] = []
    for thu_tu, ung in muc:
        cau = next((c for c in ung if sum(len(x) + 1 for _, x in lay) + len(c) <= DAI), None)
        if cau:
            lay.append((thu_tu, cau))
    return {"title": _tieu_de(_goi(chart.inp.name), d, y), "body": " ".join(c for _, c in sorted(lay, key=lambda x: x[0])),
            "url": "/?tab=hom_nay", "tag": f"hom-nay-{d.isoformat()}"}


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
