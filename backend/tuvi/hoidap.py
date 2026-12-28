"""«Hỏi AI» đúng trọng tâm: nhận diện chủ đề câu hỏi → chọn đúng căn cứ trên lá số → nhận định sơ bộ bằng điểm số
→ AI chỉ diễn đạt lại → tự kiểm câu trả lời (sao nào không có trong lá số thì cảnh báo).

Cách chọn cung: cung chủ của việc + tam phương tứ chính (knowledge/hoi_dap.yaml).
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta

from . import halac
from .analysis import Analyzer, tam_phuong
from .chart import Chart
from .combos import Context, key_years
from .forecast import _merge, _overlay, diem_mang, month_forecast, year_forecast
from .interpret import kb
from .lunar import nam_am
from .narrative import detailed_reading
from .stars import STAR_INFO
from .vanhan import luu_nguyet, luu_nien
from .vannam import ke_nam, ten_thang, van_nam
from .vanthang import MANG, van_thang
from .viecngay import HoanCanh


def _cfg() -> dict:
    return kb()["hoi_dap"]


def plain(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " " + re.sub(r"[^a-z0-9]+", " ", s.lower()).strip() + " "


def _hits(text: str, words: list[str]) -> int:
    """Điểm khớp: mỗi cụm khớp nguyên từ được tính bằng số chữ của cụm (cụm dài đáng tin hơn)."""
    return sum(len(w.split()) for w in words if f" {w} " in text)


# ---------------- ngày / khoảng ngày được hỏi ----------------
# Xét trên chữ CÓ dấu, vì bỏ dấu thì «mai» lẫn với «mãi», «mái».
_REL = [
    (2, re.compile(r"(?<!\w)(ngày kia|ngày mốt|mốt)(?!\w)")),
    (1, re.compile(r"(?<!\w)mai(?!\s+(mối|táng|sau|này))(?!\w)")),
    (0, re.compile(r"(?<!\w)(hôm nay|sáng nay|chiều nay|tối nay|trưa nay|bữa nay)(?!\w)")),
]
_NUM_DATE = re.compile(r"(?<![\d/.-])(\d{1,2})\s*[/.-]\s*(\d{1,2})(?:\s*[/.-]\s*(\d{1,4}))?(?![\d/.-])")
_WORD_DATE = re.compile(r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})(?:\s+năm\s+(\d{4}))?(\s+(âm|al\b))?")
_DAY_ONLY = re.compile(r"(?:ngày|mùng|mồng)\s+(\d{1,2})(?!\s*(?:/|tháng|ngày|\d))")
_HOI_NGAY = re.compile(r"(ngày nào|hôm nào|những ngày|ngày tốt|ngày đẹp|chọn ngày|xem ngày|ngày hợp|bữa nào)")
_MAX_RANGE = 62


def _safe(y: int, m: int, d: int) -> date | None:
    try:
        r = date(y, m, d)
    except ValueError:
        return None
    return r if 1902 <= r.year <= 2098 else None


def _month_end(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def _lunar_month_range(month: int, today: date) -> tuple[date, date] | None:
    from .lunar import lunar_to_solar, solar_to_lunar
    ly = solar_to_lunar(today.day, today.month, today.year).year
    for y in (ly, ly + 1):
        try:
            a = date(*reversed(lunar_to_solar(1, month, y)))
            b = date(*reversed(lunar_to_solar(1, month % 12 + 1, y + (month == 12)))) - timedelta(days=1)
        except ValueError:
            continue
        if b >= today:
            return max(a, today), b
    return None


def asked_year(message: str, today: date) -> int | None:
    """Năm người hỏi nhắc tới («năm tới», «sang năm», «năm 2028»). «5 năm tới» là một khoảng, không phải một năm."""
    t = " ".join(message.lower().split())
    if m := re.search(r"(?<!sinh )năm\s+(20\d{2})(?!\d)", t):
        y = int(m[1])
        return y if today.year - 5 <= y <= today.year + 30 else None
    if re.search(r"(?<!\w)năm sau nữa|năm tới nữa", t):
        return today.year + 2
    if re.search(r"(?<!\w)sang năm(?!\w)|(?<!\d )(?<!mấy )(?<!vài )(?<!những )(?<!các )(?<!nhiều )(?<!\w)năm (tới|sau)(?!\w)", t):
        return today.year + 1
    return None


def asked_when(message: str, today: date) -> dict | None:
    """Ngày người hỏi nhắc tới. Trả {"ngay": date, "nhan": ...} cho một ngày cụ thể, {"tu", "den", "nhan"} khi hỏi
    «ngày nào trong tháng này/tháng sau/tháng 11/tuần sau…», hoặc None nếu câu hỏi không nhắc ngày."""
    t = " ".join(message.lower().split())
    am = re.search(r"(?<!\w)(âm lịch|âm|al)(?!\w)", t) is not None

    def one(d: date | None, nhan: str) -> dict | None:
        return {"ngay": d, "nhan": nhan} if d else None

    m = _WORD_DATE.search(t)
    if m:
        dd, mm, yy = int(m[1]), int(m[2]), int(m[3]) if m[3] else None
        if m[4]:                                             # ngày âm lịch
            from .lunar import lunar_to_solar, solar_to_lunar
            ly = yy or solar_to_lunar(today.day, today.month, today.year).year
            for y in ([ly] if yy else [ly, ly + 1]):
                try:
                    d = date(*reversed(lunar_to_solar(dd, mm, y)))
                except ValueError:
                    continue
                if yy or d >= today:
                    return one(d, f"ngày {dd}/{mm} âm lịch")
            return None
        d = _safe(yy, mm, dd) if yy else (_safe(today.year, mm, dd) if (mm, dd) >= (today.month, today.day)
                                           else _safe(today.year + 1, mm, dd))
        return one(d, "ngày được hỏi")
    m = _NUM_DATE.search(t)
    if m:
        dd, mm, y = int(m[1]), int(m[2]), m[3]
        yy = int(y) if y and len(y) == 4 else 2000 + int(y) if y and len(y) == 2 else None   # năm gõ thiếu số → bỏ qua
        d = _safe(yy, mm, dd) if yy else (_safe(today.year, mm, dd) if (mm, dd) >= (today.month, today.day)
                                           else _safe(today.year + 1, mm, dd))
        if d:
            return one(d, "ngày được hỏi")

    if _HOI_NGAY.search(t):
        if m := re.search(r"tháng\s+(\d{1,2})(?!\d)", t):
            mm = int(m[1])
            if 1 <= mm <= 12:
                if am:
                    rg = _lunar_month_range(mm, today)
                    if rg:
                        return {"tu": rg[0], "den": rg[1], "nhan": f"tháng {mm} âm lịch"}
                else:
                    y = today.year if mm >= today.month else today.year + 1
                    a = date(y, mm, 1)
                    return {"tu": max(a, today), "den": _month_end(a), "nhan": f"tháng {mm}/{y}"}
        if re.search(r"tháng (sau|tới|tiếp)", t):
            a = _month_end(today) + timedelta(days=1)
            return {"tu": a, "den": _month_end(a), "nhan": f"tháng {a.month}/{a.year}"}
        if re.search(r"tuần (sau|tới)", t):
            a = today + timedelta(days=7 - today.weekday())
            return {"tu": a, "den": a + timedelta(days=6), "nhan": "tuần sau"}
        if "tuần này" in t:
            return {"tu": today, "den": today + timedelta(days=6 - today.weekday()), "nhan": "tuần này"}
        if m := re.search(r"(\d{1,2})\s+ngày\s+(tới|sắp tới|nữa)", t):
            n = min(int(m[1]), _MAX_RANGE)
            return {"tu": today, "den": today + timedelta(days=max(n - 1, 0)), "nhan": f"{n} ngày tới"}
        if "tháng này" in t:
            return {"tu": today, "den": _month_end(today), "nhan": f"tháng {today.month}/{today.year}"}
        return {"tu": today, "den": today + timedelta(days=29), "nhan": "30 ngày tới"}

    for off, rx in _REL:
        if rx.search(t):
            return one(today + timedelta(days=off), ["hôm nay", "ngày mai", "ngày kia"][off])
    m = _DAY_ONLY.search(t)
    if m and 1 <= int(m[1]) <= 31:
        dd = int(m[1])
        if am:
            from .lunar import lunar_to_solar, solar_to_lunar
            lt = solar_to_lunar(today.day, today.month, today.year)
            for mm, yy in ((lt.month, lt.year), (lt.month % 12 + 1, lt.year + (lt.month == 12))):
                try:
                    d = date(*reversed(lunar_to_solar(dd, mm, yy)))
                except ValueError:
                    continue
                if d >= today:
                    return one(d, f"mùng {dd} âm lịch")
            return None
        d = _safe(today.year, today.month, dd)
        if not d or d < today:
            nx = _month_end(today) + timedelta(days=1)
            d = _safe(nx.year, nx.month, dd)
        return one(d, "ngày được hỏi")
    return None


def asked_day(message: str, today: date | None = None) -> int | None:
    """Số ngày tính từ hôm nay tới ngày cụ thể được hỏi (None nếu không hỏi một ngày cụ thể)."""
    today = today or date.today()
    w = asked_when(message, today)
    return (w["ngay"] - today).days if w and "ngay" in w else None


def detect(message: str, previous: str = "") -> dict:
    cfg = _cfg()
    t = plain(message)
    chu = re.sub(r" (xong (nha|dat)|hoa vang) ", " ", t)          # không phải chuyện nhà đất, chuyện vàng
    scores = {k: _hits(chu, v["tu_khoa"]) for k, v in cfg["chu_de"].items()}
    if not any(scores.values()) and previous:          # câu hỏi tiếp nối ("còn tháng nào?") → dùng chủ đề câu trước
        tp = plain(previous)
        scores = {k: _hits(tp, v["tu_khoa"]) for k, v in cfg["chu_de"].items()}
    best = max(scores.values())
    topics = [k for k, v in sorted(scores.items(), key=lambda kv: -kv[1]) if v and v >= best * 0.5][:2]
    he_khac = [k for k, ws in cfg["he_khac"].items() if _hits(t, ws)]
    return {"topics": topics, "thoi_diem": bool(_hits(t, cfg["thoi_diem"])), "he_khac": he_khac,
            "quyet_dinh": bool(_hits(t, cfg["quyet_dinh"])), "tong_quat": not topics and not he_khac,
            "ngay": asked_day(message)}


# ---------------- gói căn cứ ----------------
def _stars_of(chart: Chart, pos: int) -> list[str]:
    out = []
    for s in chart.palaces[pos].to_dict()["stars"]:
        label = s["name"]
        if s.get("bright"):
            label += f" ({s['bright']})"
        if s.get("hoa"):
            label += f" hóa {s['hoa'].replace('Hóa ', '')}"
        out.append(label)
    return out


def _palace_texts(det: dict, cung: str, full: bool) -> list[str]:
    pal = next((p for p in det["palaces"] if p["cung"] == cung), None)
    if not pal:
        return []
    out = []
    for sec in pal["sections"]:
        if not full and sec["key"] not in ("chot_lai", "boi_canh"):
            continue
        out += [p["text"] for p in sec["paragraphs"]]
    return out


def _months(chart: Chart, year: int, today: date, domains: list[str], cungs: list[str],
            ctx: Context | None = None) -> list[dict]:
    """12 tháng âm lịch sắp tới, chấm đúng chuyện được hỏi. Điểm chủ đề (0–100) là điểm mảng ở «Vận tháng», nên AI và app không nói ngược nhau."""
    out = []
    for y in (year, year + 1):
        try:
            vt, nen_nam = van_thang(chart, y, ctx), _overlay(luu_nien(chart, y)["stars"])
        except (StopIteration, ValueError):
            continue
        hc = HoanCanh.cua(chart, y, ctx)
        for m, mo, mf in zip(vt["months"], luu_nguyet(chart, y), month_forecast(chart, y)):
            if m["solar_end"] < today.isoformat() or len(out) >= 12:
                continue
            a = Analyzer(chart, _merge(nen_nam, _overlay(mo["stars"])))
            diem = round(sum(diem_mang(chart, a, mo["pos"], c) for c in cungs) / len(cungs)) if cungs else m["score"]
            mang = [g for g in m["mang"] if MANG[g["key"]][1] in cungs]
            out.append({
                "thang": f"{m['label']} âm lịch năm {vt['can_chi']} {y} (tháng {m['can_chi']})",
                "tu_ngay": date.fromisoformat(m["solar_start"]).strftime("%d/%m/%Y"),
                "diem_chung": m["score"], "diem_chu_de": diem,
                "tin_hieu": [f"{'+' if s['polarity'] > 0 else '−'} {', '.join(s['stars'])} tại {s['cung']}"
                             for s in mf["signals"] if s["domain"] in domains],
                "nen": [g["nen"][0] for g in mang],
                "tranh": [hc.cua_bang(kb()["van_nam"]["viec"][g["key"]]["tranh"]) for g in mang if g["muc"] == "giu"],
            })
    return out


def _label(score: float) -> str:
    return "thuận" if score >= 58 else ("bình" if score >= 45 else "chưa thuận")


# Việc cần chọn ngày, theo chủ đề câu hỏi (bảng việc ở chonngay.PURPOSES)
_VIEC_CHUNG = {"label": "Bắt đầu việc quan trọng", "cung": ["Mệnh", "Phúc Đức", "Quan Lộc"],
               "good": {"Thành", "Khai", "Định", "Mãn"}, "bad": {"Phá", "Bế", "Nguy"}}


def _purpose(topics: list[str], message: str) -> str | None:
    t = plain(message)
    if any(f" {w} " in t for w in ("khai truong", "mo cua hang", "mo quan", "mo cong ty", "mo hang", "mo shop")):
        return "khai_truong"
    if any(f" {w} " in t for w in ("ky hop dong", "ky ket", "giao dich", "dau tu", "xuong tien", "gop von", "mua ban")):
        return "ky_hop_dong"
    if any(f" {w} " in t for w in ("chuyen nha", "nhap trach", "ve nha moi")):
        return "nhap_trach"
    if any(f" {w} " in t for w in ("dong tho", "khoi cong", "do mong")):
        return "dong_tho"
    if any(f" {w} " in t for w in ("cuoi", "an hoi", "dam hoi")) and " cuoi nam " not in t and " cuoi thang " not in t:
        return "cuoi_hoi"
    if any(f" {w} " in t for w in ("xuat hanh", "di xa", "len duong")):
        return "xuat_hanh"
    if any(f" {w} " in t for w in ("phong van", "nhan chuc", "di thi", "thi cu")):
        return "phong_van"
    for tp in topics:
        if tp in ("kinh_doanh", "tai_chinh"):
            return "ky_hop_dong"
        if tp == "tinh_duyen" and any(f" {w} " in t for w in ("cuoi", "an hoi", "dam hoi", "dang ky ket hon")):
            return "cuoi_hoi"
        if tp == "nha_cua":
            if any(f" {w} " in t for w in ("chuyen nha", "nhap trach", "ve nha moi", "don nha")):
                return "nhap_trach"
            if any(f" {w} " in t for w in ("dong tho", "xay", "sua nha", "lam nha")):
                return "dong_tho"
            return "ky_hop_dong"
        if tp in ("su_nghiep", "hoc_tap"):
            return "phong_van"
        if tp == "di_xa":
            return "xuat_hanh"
    return None


def _picker(chart: Chart, purpose: str | None):
    from .chonngay import Picker
    pk = Picker([chart], purpose or "khai_truong")
    if not purpose:
        pk.p, pk.viec = _VIEC_CHUNG, None
    return pk


def _join(reasons: list[dict], tone: int, n: int = 3) -> str:
    """Nối tối đa n lý do cùng chiều tốt/xấu, giữ nguyên câu (không cắt giữa chữ)."""
    same = [x["text"].rstrip(".") + "." for x in reasons if (x["tone"] > 0) == (tone > 0)]
    return " ".join(same[:n])


def _brief(r: dict) -> str:
    why = _join(r["reasons"], 1) or "không có điểm xấu lớn"
    return f"{r['weekday']} {date.fromisoformat(r['date']).strftime('%d/%m/%Y')} (âm {r['lunar']}, ngày {r['can_chi']}) — {r['score']}/100: {why}"


def _day_pack(chart: Chart, when: dict, topics: list[str], message: str, today: date) -> dict:
    from .chonngay import good_hours, hen_duoc, khung_gio, traditional
    from .constants import CHI
    purpose = _purpose(topics, message)
    pk = _picker(chart, purpose)
    viec = pk.p["label"]
    if "ngay" in when:
        d = when["ngay"]
        r = pk.score_day(d)
        tr = traditional(d)
        xau = [x for x, on in (("Tam Nương", tr["tam_nuong"]), ("Nguyệt Kỵ", tr["nguyet_ky"])) if on] \
            + (["vận riêng thấp"] if r["van_rieng_thap"] else []) \
            + [x["text"] for x in r["reasons"] if x["tone"] < 0 and "xung" in x["text"]]
        def hon(tu: int, den: int) -> list[dict]:
            quanh = [pk.score_day(d + timedelta(days=i)) for i in range(tu, den) if i and d + timedelta(days=i) >= today]
            return [q for q in quanh if not q["hard_bad"] and not q["vuong"] and hen_duoc(q) and q["score"] >= max(r["score"] + 5, 60)]
        # trong tuần không có ngày nào hơn thì tìm tiếp trong một tháng, để câu trả lời luôn có ngày cụ thể
        tot = sorted(hon(-3, 8), key=lambda q: -q["score"])[:3] or hon(8, 31)[:3]
        return {"ngay_duoc_hoi": {
            "ngay": f"{r['weekday']} {d.strftime('%d/%m/%Y')} (âm lịch {r['lunar']}, ngày {r['can_chi']})"
                    + (" — NGÀY ĐÃ QUA" if d < today else ""),
            "viec": viec, "diem_cho_viec_nay": r["score"], "xep_loai": _label(r["score"]),
            "van_rieng_trong_ngay": r["van_rieng"],
            "lich": f"ngày {'Hoàng đạo' if r['hoang_dao'] else 'Hắc đạo'} ({r['than']}), trực {r['truc']}",
            "ly_do": [x["text"] for x in r["reasons"]], "xau_theo_lich": xau,
            **({"luu_y_ngay_nghi": r["vuong"]} if r["vuong"] else {}),
            "gio_tot": [f"{h['chi']} ({h['khung']})" for h in good_hours(tr["chi"], [chart.year_chi]) if CHI.index(h["chi"]) in khung_gio(purpose, d)],
            "ngay_tot_hon_gan_do": [_brief(q) for q in tot],
            "phuong_phap": "Lịch truyền thống (Hoàng đạo/Hắc đạo, 12 Trực, Tam Nương, Nguyệt Kỵ) kết hợp lá số "
                           "riêng (xung/hợp tuổi, lưu nhật, Tứ Hóa theo can ngày, vận tháng).",
        }}
    days = min((when["den"] - when["tu"]).days + 1, _MAX_RANGE)
    res = pk.run(when["tu"], days)
    return {"chon_ngay": {
        "khoang": f"{when['nhan']} (từ {when['tu'].strftime('%d/%m/%Y')} đến "
                  f"{(when['tu'] + timedelta(days=days - 1)).strftime('%d/%m/%Y')})",
        "viec": viec,
        "ngay_tot_nhat": [_brief(r) + " Giờ tốt: " + ", ".join(f"{h['chi']} ({h['khung']})" for h in r["hours"][:3]) + "."
                          for r in res["top"]],
        "ngay_nen_tranh": [f"{date.fromisoformat(r['date']).strftime('%d/%m')} (âm {r['lunar']}): "
                           + _join(r["reasons"], -1)
                           for r in sorted([r for r in res["days"] if r["tag"] == "tranh"], key=lambda r: r["score"])[:4]],
        "phuong_phap": "Chấm từng ngày bằng lịch truyền thống (Hoàng đạo/Hắc đạo, 12 Trực, Tam Nương, Nguyệt Kỵ) "
                       "và lá số riêng (xung/hợp tuổi, lưu nhật, Tứ Hóa theo can ngày, vận tháng).",
    }}


def build_pack(chart: Chart, ctx: Context, message: str, year: int, today: date, previous: str = "",
               extra: dict | None = None) -> dict:
    """Gói căn cứ gọn, đúng trọng tâm câu hỏi. extra: dữ liệu hệ thống khác (sao hạn, thần số, bản đồ sao, tarot)."""
    cfg = _cfg()
    d = detect(message, previous)
    topics = d["topics"] or (["ban_than"] if d["tong_quat"] else [])
    nay, toi = nam_am(today)
    det = detailed_reading(chart, nay, ctx, toi)
    fc = year_forecast(chart, year)
    an = Analyzer(chart)
    tuoi = year - chart.lunar_year + 1

    pack: dict = {
        "cau_hoi": message,
        "chu_de_nhan_dien": [cfg["chu_de"][t]["ten"] for t in topics] + [f"hệ khác: {h}" for h in d["he_khac"]],
        "nguoi_hoi": {"tuoi_mu": tuoi, "gioi_tinh": "Nam" if chart.is_male else "Nữ",
                      "hoan_canh": ctx.__dict__ if not ctx.empty() else "chưa cung cấp"},
        "nam_dang_xem": f"{year} ({fc['can_chi']}), hôm nay {today.strftime('%d/%m/%Y')}",
    }

    when = asked_when(message, today)
    if when:
        pack.update(_day_pack(chart, when, topics, message, today))

    cung_chinh, cung_tp, domains, sao_tot, sao_xau, sao_duyen = [], [], [], set(), set(), set()
    for t in topics:
        tc = cfg["chu_de"][t]
        cung_chinh += [c for c in tc["cung"] if c not in cung_chinh]
        domains += [x for x in tc["linh_vuc"] if x not in domains]
        sao_tot |= set(tc["sao_tot"])
        sao_xau |= set(tc["sao_xau"])
        sao_duyen |= set(tc.get("sao_duyen", []))
    for c in cung_chinh:
        for p in tam_phuong(chart.pos_of_cung(c)):
            name = chart.palaces[p].name
            if name not in cung_chinh and name not in cung_tp:
                cung_tp.append(name)

    if topics:
        pack["cung_chinh"] = [{"cung": c, "diem_goc": an.score(chart.pos_of_cung(c)),
                               "sao": _stars_of(chart, chart.pos_of_cung(c)),
                               "luan_giai": _palace_texts(det, c, full=True)} for c in cung_chinh]
        pack["tam_phuong_tu_chinh"] = [{"cung": c, "diem_goc": an.score(chart.pos_of_cung(c)),
                                        "sao": _stars_of(chart, chart.pos_of_cung(c)),
                                        "tong_quan": _palace_texts(det, c, full=False)[:1]} for c in cung_tp]
        pack["luu_y_chu_de"] = [cfg["chu_de"][t]["luu_y"] for t in topics if cfg["chu_de"][t].get("luu_y")]

    # vận năm, chỉ phần liên quan
    dom_scores = {fc["domains"][x]["label"]: fc["domains"][x]["score"] for x in domains if x in fc["domains"]}
    nam = van_nam(chart, year, ctx, today, fc)
    trung = [g for g in nam["mang"] if not cung_chinh or MANG[g["key"]][1] in cung_chinh] if nam else []
    pack["van_nam"] = {
        "diem_tong": fc["score"], "xep_loai": fc["label"], "diem_linh_vuc_duoc_hoi": dom_scores,
        ("dai_van_cung" if fc["dai_van"] else "dong_han_cung"): fc["dai_van_cung"], "thai_tue_cung": fc["thai_tue_cung"], "tieu_van_cung": fc["tieu_van_cung"],
        "tin_hieu": [f"{'tốt' if s['polarity'] > 0 else 'xấu'}: {', '.join(s['stars'])} tại {s['cung']}"
                     for s in fc["signals"] if not domains or s["domain"] in domains],
        "nen": [g["nen"]["viec"] + (f" ({ten_thang(g['nen']['thang'])})" if g["nen"]["thang"] else "") for g in trung],
        "tranh": [g["tranh"]["viec"] + (f" ({ten_thang(g['tranh']['thang'])})" if g["tranh"]["thang"] else "") for g in trung],
        "luan_nam": [p["text"] for p in ke_nam({**nam, "mang": trung, "khac": [x for x in nam["khac"] if not cung_chinh or x["cung"] in cung_chinh][:2]})] if nam else [],
    }
    dv = [x for x in det["dai_van"] if x["current"]]
    nxt = [x for x in det["dai_van"] if x["from"] > tuoi][:1]
    pack["dai_van"] = [{"tuoi": f"{x['from']}–{x['to']}", "nam": f"{x['year_from']}–{x['year_to']}", "cung": x["cung"],
                        "diem": x["score"], "luan": x["text"]} for x in dv + nxt]

    verdict = None
    if topics:
        months = _months(chart, year, today, domains, cung_chinh, ctx)
        pack["12_thang_toi"] = months
        good = sorted([m for m in months if m["diem_chu_de"] >= 55], key=lambda m: -m["diem_chu_de"])[:3]
        bad = sorted([m for m in months if m["diem_chu_de"] < 45], key=lambda m: m["diem_chu_de"])[:2]
        ky = key_years(chart, cung_chinh, year, 8, sao_tot, sao_xau, sao_duyen)
        pack["nam_then_chot_8_nam"] = {
            "thuan": [f"{r['year']} ({'; '.join(r['why'][:2])})" for r in ky["good"]],
            "can_than": [f"{r['year']} ({'; '.join(r['why'][:2])})" for r in ky["bad"]],
        }
        dom = round(sum(dom_scores.values()) / len(dom_scores)) if dom_scores else fc["score"]
        dv_score = dv[0]["score"] if dv else None
        goc = round(sum(an.score(chart.pos_of_cung(c)) for c in cung_chinh) / len(cung_chinh))
        if not d["quyet_dinh"]:
            ket_luan = f"ĐÁNH GIÁ (không phải câu hỏi nên/không): vận lĩnh vực này năm {year} ở mức {_label(dom)}"
        elif dom >= 58 and (dv_score or 50) >= 50:
            ket_luan = "NÊN — thời vận năm nay ủng hộ lĩnh vực này"
        elif dom < 45 or (dv_score is not None and dv_score < 45 and dom < 50):
            ket_luan = "CHƯA NÊN VỘI — vận năm chưa thuận; nên chuẩn bị và chờ thời điểm/năm thuận hơn"
        else:
            ket_luan = "CÓ THỂ, NẾU CÓ ĐIỀU KIỆN — vận ở mức bình; chỉ nên làm khi chuẩn bị kỹ và chọn đúng tháng thuận"
        verdict = {
            "ket_luan": ket_luan,
            "can_cu_diem": f"lĩnh vực được hỏi năm {year}: {dom}/100 ({_label(dom)}); "
                           + (f"đại vận hiện tại cung {dv[0]['cung']}: {dv_score}/100 ({_label(dv_score)}); " if dv else "")
                           + f"gốc lá số cung {', '.join(cung_chinh)}: {goc}/100 ({_label(goc)}).",
            "thang_thuan_nhat": [f"{m['thang']} — từ {m['tu_ngay']}, {m['diem_chu_de']}/100" for m in good] or ["không có tháng nổi bật"],
            "thang_nen_tranh": [f"{m['thang']} — từ {m['tu_ngay']}, {m['diem_chu_de']}/100" for m in bad] or ["không có tháng xấu rõ"],
            "nam_thuan_sap_toi": pack["nam_then_chot_8_nam"]["thuan"][:2],
        }
        if when and "ngay" in when:
            cn = pack["ngay_duoc_hoi"]
            xau = cn["xau_theo_lich"] or cn["diem_cho_viec_nay"] < 50
            if xau:     # ngày xấu thì kết luận chính phải nói rõ, model nhỏ chỉ bám «ket_luan»
                verdict["ket_luan"] = (f"KHÔNG NÊN LÀM VÀO NGÀY ĐÓ — ngày {cn['ngay'].split(' (')[0]} chỉ "
                                       f"{cn['diem_cho_viec_nay']}/100 cho việc này"
                                       + (f" ({', '.join(cn['xau_theo_lich'])})" if cn["xau_theo_lich"] else "")
                                       + (f"; nên dời sang {cn['ngay_tot_hon_gan_do'][0].split(' — ')[0]}"
                                          if cn["ngay_tot_hon_gan_do"] else "")
                                       + f". Về vận: {verdict['ket_luan']}")
            verdict["ngay_cu_the"] = (
                f"Người hỏi định làm vào {cn['ngay']}. Tách 2 ý: (1) KHẢ NĂNG THÀNH CÔNG của việc lớn do vận năm, đại vận, "
                f"cung chủ quyết định — theo «ket_luan» ở trên, một ngày không thay đổi được; (2) NGÀY ĐÓ có hợp để "
                f"{cn['viec'].lower()} không: {cn['diem_cho_viec_nay']}/100. "
                + (f"Ngày này KHÔNG thuận — khuyên dời sang: {'; '.join(cn['ngay_tot_hon_gan_do'][:2])}."
                   if xau and cn["ngay_tot_hon_gan_do"] else
                   "Ngày này không thuận, gần đó cũng không có ngày tốt rõ — nên chờ." if xau else
                   f"Ngày này dùng được; nên bắt đầu vào giờ tốt: {', '.join(cn['gio_tot'][:3])}.")
                + (f" Phải nhắc người hỏi: {cn['luu_y_ngay_nghi']}." if cn.get("luu_y_ngay_nghi") else ""))
        if when and "tu" in when:
            verdict["chon_ngay"] = (
                f"Người hỏi muốn biết NGÀY NÀO trong {when['nhan']} hợp để {pack['chon_ngay']['viec'].lower()}. "
                "Trả lời bằng danh sách «ngay_tot_nhat» (ngày dương, âm lịch, điểm, lý do ngắn, giờ tốt) và «ngay_nen_tranh»; "
                "rồi mới nói vận năm/tháng ở mức nào để người hỏi biết nên làm mạnh hay vừa phải. "
                "Không hứa «gặp may chắc chắn».")
        if d["thoi_diem"] and not (when and "tu" in when):
            yrs = [r["year"] for r in ky["good"]]
            verdict["tra_loi_thoi_diem"] = (
                (f"Câu hỏi về THỜI ĐIỂM: trả lời bằng NĂM trước — năm thuận nhất cho việc này: "
                 f"{', '.join(map(str, yrs))}" + (f" (năm nay {year} nằm trong số đó)" if year in yrs else
                                                   f" (năm nay {year} KHÔNG nằm trong số đó)")
                 + ". Các tháng trong 12 tháng tới chỉ là lúc thuận để bắt đầu, xúc tiến, chuẩn bị — "
                   "không phải thời điểm hoàn thành việc lớn nếu năm đó không thuận.")
                if yrs else "Trong 8 năm tới không có năm nổi bật cho việc này — trả lời rằng thời điểm phụ thuộc "
                            "sự chủ động của người hỏi, và chỉ ra tháng thuận để xúc tiến.")
        pack["nhan_dinh_so_bo_cua_he_thong"] = verdict

    # hệ khác — chỉ thêm khi liên quan
    pack["kinh_dich_ha_lac"] = halac.tom_tat_ai(halac.compute(chart, year))
    extra = extra or {}
    want_sao_han = "sao_han" in d["he_khac"] or any(cfg["chu_de"][t].get("sao_han") for t in topics)
    if want_sao_han and "sao_han_nam_nay" in extra:
        pack["sao_han_dan_gian"] = extra["sao_han_nam_nay"]
    if ("than_so" in d["he_khac"] or d["thoi_diem"] or "ban_than" in topics or "su_nghiep" in topics) \
            and "than_so_hoc" in extra:
        pack["than_so_hoc"] = extra["than_so_hoc"]
    if "ban_do_sao" in extra and extra["ban_do_sao"]:
        bds = extra["ban_do_sao"]
        if "ban_do_sao" in d["he_khac"] or "ban_than" in topics:
            pack["ban_do_sao"] = {k: bds[k] for k in ("bo_ba", "tong_quan") if k in bds}
        elif topics and bds.get("theo_chu_de"):
            want = set()
            for t in topics:
                bc = cfg["chu_de"][t].get("ban_do_sao", {})
                want |= {f"nha:{h}" for h in bc.get("nha", [])} | {f"ht:{p}" for p in bc.get("hanh_tinh", [])}
            pack["ban_do_sao_lien_quan"] = [x["y"] for x in bds["theo_chu_de"] if x["k"] & want][:6]
    if "hom_nay" in d["he_khac"] and extra.get("hom_nay") and not (when and when.get("ngay") != today):
        pack["hom_nay"] = extra["hom_nay"]
    if "tet" in d["he_khac"] and extra.get("tet"):
        pack["tet"] = extra["tet"]
    if "tarot" in d["he_khac"] and extra.get("tarot"):
        pack["lan_rut_tarot_gan_nhat"] = extra["tarot"]
    return {"pack": pack, "detect": d, "topics": topics, "verdict": verdict}


def scrub(obj, name: str):
    """Thay họ tên người dùng bằng «bạn» trước khi gửi cho AI bên ngoài (gói miễn phí có thể dùng dữ liệu để huấn luyện)."""
    name = (name or "").strip()
    if len(name) < 2:
        return obj
    if isinstance(obj, str):
        return obj.replace(name, "bạn")
    if isinstance(obj, list):
        return [scrub(x, name) for x in obj]
    if isinstance(obj, dict):
        return {k: scrub(v, name) for k, v in obj.items()}
    return obj


# ---------------- bảng ngày do hệ thống tính, nối sau câu trả lời ----------------
_CAUTION = {
    "tien": "**Lưu ý về tiền bạc:** điểm số và ngày tốt ở đây là quy đổi theo luật Tử Vi và lịch truyền thống để tham khảo, "
            "không phải xác suất lãi lỗ. Quyết định đầu tư, vay mượn, mua bán lớn cần dựa trên số liệu thật, hợp đồng rõ ràng "
            "và ý kiến người có chuyên môn; chỉ dùng số tiền bạn chấp nhận được nếu mất.",
    "suc_khoe": "**Lưu ý về sức khỏe:** Tử Vi không chẩn đoán bệnh. Có triệu chứng bất thường hãy đi khám bác sĩ.",
    "phap_ly": "**Lưu ý:** việc kiện tụng, giấy tờ pháp lý cần hỏi luật sư hoặc cơ quan có thẩm quyền.",
}


def caution(topics: list[str], message: str) -> str | None:
    """Cảnh báo cố định cho câu hỏi về tiền, sức khỏe, pháp lý — hệ thống tự in, không để AI tùy ý."""
    t = plain(message)
    keys = []
    if {"tai_chinh", "kinh_doanh", "nha_cua"} & set(topics) or any(
            f" {w} " in t for w in ("dau tu", "chung khoan", "co phieu", "vang", "tien ao", "crypto", "vay", "cho vay")):
        keys.append("tien")
    if "suc_khoe" in topics:
        keys.append("suc_khoe")
    if any(f" {w} " in t for w in ("kien", "tranh chap", "toa an", "hau toa", "luat su")):
        keys.append("phap_ly")
    return "\n\n" + "\n\n".join(_CAUTION[k] for k in keys) if keys else None


def day_headline(pack: dict) -> str | None:
    """Một dòng kết luận về ngày do hệ thống tính, in TRƯỚC lời AI."""
    if nd := pack.get("ngay_duoc_hoi"):
        xau = nd["xau_theo_lich"] or nd["diem_cho_viec_nay"] < 50
        ngay = nd["ngay"].split(" (")[0]
        line = (f"**Hệ thống chấm {ngay}: {nd['diem_cho_viec_nay']}/100 cho việc {nd['viec'].lower()} — "
                + ("không nên khởi sự việc lớn" if xau else "dùng được") + "**"
                + (f" ({', '.join(nd['xau_theo_lich'])})" if nd["xau_theo_lich"] else ""))
        if xau and nd["ngay_tot_hon_gan_do"]:
            line += ". Ngày gần đó tốt hơn: " + "; ".join(
                x.split(" — ")[0] + " " + x.split(" — ")[1].split(":")[0] for x in nd["ngay_tot_hon_gan_do"][:2])
        if nd.get("luu_y_ngay_nghi"):
            line += f". Lưu ý: {nd['luu_y_ngay_nghi'][:1].lower()}{nd['luu_y_ngay_nghi'][1:]}"
        return line + ".\n\n"
    if cn := pack.get("chon_ngay"):
        if cn["ngay_tot_nhat"]:
            top = cn["ngay_tot_nhat"][0]
            return (f"**Hệ thống chọn ngày tốt nhất {cn['khoang'].split(' (')[0]} cho việc {cn['viec'].lower()}: "
                    f"{top.split(' — ')[0]} — {top.split(' — ')[1].split(':')[0]}** (bảng đầy đủ ở cuối).\n\n")
    return None


def day_table(pack: dict) -> str | None:
    """Ngày tính bằng luật lịch + lá số, in nguyên văn để không phụ thuộc AI chép lại."""
    if cn := pack.get("chon_ngay"):
        rows = "\n".join(f"- {x}" for x in cn["ngay_tot_nhat"]) or "Không có ngày nổi bật."
        out = f"\n\n### Bảng chọn ngày — {cn['viec']}, {cn['khoang']}\n\n**Ngày tốt nhất:**\n{rows}"
        if cn["ngay_nen_tranh"]:
            out += "\n\n**Nên tránh:**\n" + "\n".join(f"- {x}" for x in cn["ngay_nen_tranh"])
        return out + f"\n\nCách tính: {cn['phuong_phap']}"
    if nd := pack.get("ngay_duoc_hoi"):
        out = (f"\n\n### Ngày bạn hỏi — {nd['viec']}\n**{nd['ngay']}: hợp việc {nd['diem_cho_viec_nay']}/100 "
               f"({nd['xep_loai']})**"
               + (f" · vận riêng {nd['van_rieng_trong_ngay']}/100" if nd.get("van_rieng_trong_ngay") is not None else "")
               + f" · {nd['lich']}\n\n" + "\n".join(f"- {x}" for x in nd["ly_do"]))
        if nd["gio_tot"]:
            out += "\n\n**Giờ tốt trong ngày:** " + ", ".join(nd["gio_tot"])
        if nd["ngay_tot_hon_gan_do"]:
            out += "\n\n**Ngày gần đó tốt hơn:**\n" + "\n".join(f"- {x}" for x in nd["ngay_tot_hon_gan_do"])
        return out + f"\n\nCách tính: {nd['phuong_phap']}"
    return None


# ---------------- tự kiểm câu trả lời ----------------
_ALL_STARS = sorted(STAR_INFO, key=len, reverse=True)
_CUNG = ["Mệnh", "Phụ Mẫu", "Phúc Đức", "Điền Trạch", "Quan Lộc", "Nô Bộc", "Thiên Di", "Tật Ách", "Tài Bạch",
         "Tử Tức", "Phu Thê", "Huynh Đệ"]
_STAR_RE = "|".join(re.escape(n) for n in _ALL_STARS)
_PLACE_RE = re.compile(
    rf"(?P<luu>[Ll]ưu\s+|L\.)?(?P<star>{_STAR_RE})[^.;,\n\[\]]{{0,25}}?\b(?:tại|ở|thủ|cư|đóng|nằm ở|vào|nhập)\s+"
    rf"(?:[Cc]ung\s+)?(?P<cung>{'|'.join(_CUNG)})")


_HAS_RE = re.compile(rf"[Cc]ung\s+(?P<cung>{'|'.join(_CUNG)})\s+(?:có|gặp|chứa)\s+(?P<list>[^.;\n]{{0,80}})")


def _allowed_from_pack(pack: dict | None) -> set[tuple[str, str]]:
    """Cặp (sao, cung) xuất hiện trong gói căn cứ — kể cả sao lưu tháng — coi là có căn cứ."""
    if not pack:
        return set()
    import json as _json
    txt = _json.dumps(pack, ensure_ascii=False)
    pairs = set()
    for m in re.finditer(rf"(?P<stars>(?:(?:{_STAR_RE})(?: \(gốc\))?(?:, )?)+) tại (?P<cung>{'|'.join(_CUNG)})", txt):
        for st in re.findall(_STAR_RE, m.group("stars")):
            pairs.add((st, m.group("cung")))
    return pairs


def check_answer(text: str, chart: Chart, year: int, pack: dict | None = None) -> str | None:
    """Đối chiếu «sao X tại/ở/vào cung Y» và «cung Y có sao X» với vị trí thật (gốc, lưu năm, hoặc có trong gói căn cứ).
    Trả về câu cảnh báo hoặc None."""
    natal: dict[str, set] = {}
    for p in chart.palaces:
        for st in p.stars:
            natal.setdefault(st.name, set()).add(p.name)
            if getattr(st, "hoa", None):
                natal.setdefault(st.hoa, set()).add(p.name)
    luu: dict[str, set] = {}
    for st in year_forecast(chart, year)["luu_stars"]:
        luu.setdefault(st["base"], set()).add(chart.palaces[st["pos"]].name)
    allowed = _allowed_from_pack(pack)
    wrong = []

    def verify(star: str, cung: str, is_luu: bool):
        ok = luu.get(star, set()) if is_luu else natal.get(star, set()) | luu.get(star, set())
        if (star, cung) in allowed or not ok or cung in ok:
            return
        wrong.append(f"«{'lưu ' if is_luu else ''}{star} ở {cung}» — thực tế ở {'; '.join(sorted(ok))}")

    for m in _PLACE_RE.finditer(text):
        verify(m.group("star"), m.group("cung"), bool(m.group("luu")))
    for m in _HAS_RE.finditer(text):
        for st in re.finditer(rf"(?P<luu>[Ll]ưu\s+)?(?P<star>{_STAR_RE})", m.group("list")):
            verify(st.group("star"), m.group("cung"), bool(st.group("luu")))
    if not wrong:
        return None
    return ("\n\n> ⚠️ **Hệ thống tự kiểm:** câu trả lời có chỗ đặt sao sai cung: " + "; ".join(dict.fromkeys(wrong))
            + ". Phần luận dựa trên những chỗ này không có căn cứ — hãy bỏ qua.")
