"""Lời nhắc vận hạn mỗi sáng: một thông báo ngắn, riêng cho từng lá số.

Tiêu đề nói thẳng việc đáng làm nhất và giờ làm. Thân tin, quan trọng trước: việc nên chờ tới ngày nào, giờ nào dễ vướng chuyện gì,
việc hợp thứ hai, cách làm. Màn hình khóa iPhone hiện khoảng bốn dòng, tức gần 180 chữ cái, nên tin không dài hơn mức ấy."""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .chonngay import PERSONAL_FLOOR, VIEC_NHO
from .combos import Context
from .lich import NgayNho, bang_ghi, bang_nhac
from .ngaynghi import mua_tet, ten_ngay
from .tet import nhac_le
from .today import cho_be, day_summary, trai_lich, viec_chinh
from .vanthang import van_thang
from .viecngay import HEN_XA, THU_NGAN, HoanCanh, ViecNgay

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


def _ngay_nay(s: dict, trai: str | None, hc: HoanCanh) -> str:
    """Tiêu đề khi không có việc nào thật hợp."""
    giu, viec = "giữ nếp quen" if hc.be else "", hc.viec_gac
    kieng = next((x for x in s["co"] if x != "xung tuổi bạn"), None)
    if "xung tuổi bạn" in s["co"]:
        return "xung tuổi bạn, " + (giu or f"{viec} để sau")
    if kieng:
        return f"ngày {kieng}, " + (giu or f"chưa nên {viec}")
    if trai:
        return "vận tốt, lịch xấu, " + (giu or f"lùi {viec}")
    if s["score"] < 45:
        return "nên đi chậm, giữ là chính"
    if hc.be:
        return "ngày thường, giữ nếp ăn ngủ"
    return "ngày thường, cứ học đều" if hc.hoc else "ngày thường, chưa hợp việc lớn"


def _tieu_de(ten: str, d: date, y: list[str]) -> str:
    """Câu đầy đủ nhất còn vừa một dòng: bớt tên trước, rồi bớt ngày tháng, giờ thì giữ tới cùng."""
    ngay = [ten_ngay(d)] if mua_tet(d) in ("giao_thua", "tet") else [f"{THU_NGAN[d.weekday()]} {d:%d/%m}", THU_NGAN[d.weekday()]]
    ung = [f"{dau}: {c}" for c in y for dau in [*([f"{ten}, {_thuong(ngay[0]) if 'Tết' in ngay[0] else ngay[0]}"] if ten else []), *ngay]]
    return next((x for x in ung if len(x) <= DAI_TIEU_DE), ung[-1] if len(ung[-1]) <= DAI_TIEU_DE else ung[-1][:DAI_TIEU_DE - 1].rstrip() + "…")


def loi_nhac(chart: Chart, d: date, thang: dict | None = None, vn: ViecNgay | None = None, ctx: Context | None = None,
             gio: int = GIO_NHAC, nho: dict | None = None) -> dict:
    """thang: kết quả van_thang của năm âm chứa d, chỉ cần khi d là mùng 1. gio: giờ nhắc, không gợi ý giờ đã qua.
    nho: phần của ngày d trong lich.bang_nhac; ngày giỗ, sinh nhật hôm nay lên tiêu đề, việc sắp tới đứng đầu thân tin."""
    vn = vn or ViecNgay(chart, ctx)
    s, hc = day_summary(chart, d, vn, ctx, gio), vn.hoan_canh(d)
    t, viec, trai = s["t"], s["viec"], trai_lich(s["score"], s["viec"], s["co"])
    nen, xh, cho, can = viec_chinh(viec) if viec["noi"] else [], viec["xuat_hanh"], [x for x in viec["cho"] if x["ngay"]], viec["can_than"]
    # việc đã ghi trong Lịch cho hôm nay thì tin nêu nguyên văn rồi, không gợi ý lại
    ten, nay = _goi(chart.inp.name), (nho or {}).get("nay", [])
    if nay:
        nen = [x for x in nen if not x["ghi"]]
        xh = None if xh and "xuất hành" in " ".join(nay).lower() else xh
    # việc trong Lịch hôm nay vốn hợp hoặc làm được: đừng chèn thêm câu chung chung «chưa hợp việc lớn»; ngày kiêng thì vẫn phải nói
    du = bool(nay) and not s["co"] and (bool(viec["xuat_hanh"]) and not xh or any(viec["ket"].get(v) in ("nen", "duoc") for v in vn.da_ghi(d)))
    # ngày xung tuổi hoặc vận riêng thấp thì tiêu đề phải nói điều ấy trước, việc hợp để trong thân tin
    giao_thua = mua_tet(d) == "giao_thua"
    dau = nen[0] if nen and (nen[0]["chinh"] or nen[0]["key"] not in VIEC_NHO or giao_thua) and "xung tuổi bạn" not in s["co"] and s["score"] >= PERSONAL_FLOOR and not xh else None

    if xh:
        y = [f"xuất hành {xh['khung']}, hướng {xh['huong']}", f"xuất hành {xh['khung']}"]
    elif dau:
        y = [f"hợp {dau['goi']}" + (f" {_gio(dau)}" if _gio(dau) else ""), f"hợp {dau['goi']}"]
    elif du:
        y = []
    elif giao_thua and "xung tuổi bạn" not in s["co"]:
        y = ["cứ thong thả đón Tết"]
    else:
        y = [c := _ngay_nay(s, trai, hc), c.replace("chưa nên", "khoan")]

    # mỗi mục: (thứ tự hiện, câu); xếp theo mức cần thiết rồi lấy dần cho tới khi hết chỗ
    muc: list[tuple[int, list[str]]] = []
    if nay:
        van, y = y, [", ".join(nay), *([f"{nay[0]} và {len(nay) - 1} việc nữa"] if len(nay) > 1 else []), nay[0]]
        if len(nay) > 1 and y[0] not in _tieu_de(ten, d, y):
            muc.append((-2, [f"Hôm nay còn {', '.join(nay[1:n])}." for n in range(len(nay), 1, -1)]))
        muc.append((0, [f"{x[:1].upper()}{x[1:]}." for x in van]))
    sap = (nho or {}).get("sap", [])[:2]
    for cau in [*sap, *nhac_le(vn, d, gio, " ".join([*nay, *(c[0] for c in sap)]))]:
        muc.append((-1, cau))
    if thang and t["lunar"].day == 1 and (m := next((x for x in thang["months"] if x["month"] == t["lunar"].month and x["leap"] == t["lunar"].leap), None)):
        muc.append((0, [f"Sang {m['label'].lower()} âm, cả tháng: {_thuong(m['chot_mang'])}"]))
    con = [x for x in nen if x is not dau and not (dau and _gio(x) and _gio(x) == _gio(dau))]       # hai việc cùng một giờ thì chỉ nêu việc chính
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
            muc.append((2, [f"{dau['hon']['ngan'][:1].upper()}{dau['hon']['ngan'][1:]} còn hợp hơn."]))
    elif loc:
        muc.append((1 if not nen else 2, [f"Thuận chuyện {loc['ngan']}{' ' + loc['gio'] if loc['gio'] and int(loc['gio'].split('h')[0]) >= gio and loc['gio'] not in ' '.join(nay) else ''}: {_thuong(loc['lam'])}."]))
    if not cho and viec["cho"]:
        muc.append((3, [f"Nếu phải {viec['cho'][0]['goi']}: {viec['cho'][0]['lam']}."]))
    muc.append((6, [f"Vận riêng {s['score']}/100."]))

    lay: list[tuple[int, str]] = []
    for thu_tu, ung in muc:
        cau = next((c for c in ung if sum(len(x) + 1 for _, x in lay) + len(c) <= DAI), None)
        if cau:
            lay.append((thu_tu, cau))
    tin = {"title": _tieu_de(ten, d, y), "body": " ".join(c for _, c in sorted(lay, key=lambda x: x[0]))}
    return {**(cho_be(tin) if hc.be else tin), "url": "/?tab=hom_nay&nhac=1", "tag": f"hom-nay-{d.isoformat()}"}


def nhieu_ngay(chart: Chart, tu: date, so_ngay: int, ctx: Context | None = None, gio: int = GIO_NHAC, nho: list[NgayNho] = (),
               nho_cu: list[NgayNho] | None = None) -> dict[str, dict]:
    """Tính sẵn lời nhắc cho nhiều ngày: bản không máy chủ cất trên điện thoại rồi tự lấy ra mỗi sáng.
    nho_cu: danh sách ngày cần nhớ trước khi sửa; có thì chỉ tính lại những ngày mà lời nhắc phải đổi."""
    bang = bang_nhac(nho, tu, so_ngay)
    cu = bang_nhac(nho_cu, tu, so_ngay) if nho_cu is not None else None
    ctx = ctx or Context.from_dict(None)
    nam: dict[int, dict] = {}
    ghi = bang_ghi(nho, tu, so_ngay + HEN_XA)
    out, vn = {}, ViecNgay(chart, ctx, ghi)
    # đổi việc của một ngày thì đổi cả những hôm trước đó đang bảo «chờ tới ngày ấy, giờ ấy»
    ghi_cu = bang_ghi(nho_cu, tu, so_ngay + HEN_XA) if nho_cu is not None else ghi
    doi = [x for x in {*ghi, *ghi_cu} if ghi.get(x) != ghi_cu.get(x)]
    for i in range(so_ngay):
        d = tu + timedelta(days=i)
        if cu is not None and bang.get(d) == cu.get(d) and not any(0 <= (x - d).days <= HEN_XA for x in doi):
            continue
        lun = vn.lr.lich(d)["lunar"]
        th = None
        if lun.day == 1:
            th = nam.get(lun.year) or nam.setdefault(lun.year, van_thang(chart, lun.year, ctx))
        out[d.isoformat()] = loi_nhac(chart, d, th, vn, ctx, gio, bang.get(d))
    return out
