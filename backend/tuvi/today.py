"""Hôm nay của bạn: tổng hợp vận ngày theo lá số riêng + lịch truyền thống."""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .cattoc import haircut_today
from .chonngay import CAN_XUNG, THU, good_hours, personal_day_score
from .constants import CAN, CHI, CUNG, m12, tam_hop_group
from .combos import Context
from .forecast import LUC_HOP, LUC_XUNG, DiemNgay, _label, month_forecast
from .interpret import kb
from .vanthang import MANG
from .viecngay import THU_NGAN, HoanCanh, ViecNgay

# Hướng xuất hành theo can ngày (lịch vạn niên phổ biến — cần chuyên gia đối chiếu)
HY_THAN = ["Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam",
           "Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam"]
TAI_THAN = ["Đông Nam", "Đông Nam", "Chính Đông", "Chính Đông", "Chính Bắc",
            "Chính Nam", "Tây Nam", "Tây Nam", "Chính Tây", "Tây Bắc"]

MUC = {1: "Nhẹ", 2: "Vừa", 3: "Đáng chú ý"}
CHUA_HOP_TRE = {"Tài Bạch", "Phu Thê", "Tử Tức"}      # chưa đủ 19 tuổi: không luận tiền bạc, đôi lứa, con cái


# cung -> việc cùng chủ đề, để phần «vì sao» không nói ngược với danh sách việc
VIEC_CUA_CUNG = {"Quan Lộc": ("gap_sep", "phong_van"), "Phụ Mẫu": ("gap_sep",), "Nô Bộc": ("gap_go",), "Thiên Di": ("gap_go", "xuat_hanh"),
                 "Tài Bạch": ("thu_tien", "chi_tien"), "Phu Thê": ("tinh_cam",)}


def _cho_san(chart: Chart, dn: DiemNgay, hoa: tuple[str, ...], pos: int) -> list[str]:
    """Tầng nào (gốc, năm, tháng) đã đặt sẵn sao này ở cung đó."""
    out = ["lá số gốc"] if any((h in chart.tu_hoa and chart.star_pos.get(chart.tu_hoa[h]["star"]) == pos)
                               or (h == "Lộc Tồn" and chart.star_pos.get(h) == pos) for h in hoa) else []
    for ten, sao in (("năm", dn.nam), ("tháng", dn.thang)):
        if any(s["base"] in hoa and s["pos"] == pos for s in sao):
            out.append(ten)
    return out


def _luan(chart: Chart, d: date, t: dict, day: dict, dn: DiemNgay, hc: HoanCanh, ket: dict[str, str]) -> list[dict]:
    """Ba điểm của ngày: chuyện nổi lên (cung lưu nhật), chỗ thuận (Hóa Lộc ngày), chỗ dễ vướng (Hóa Kỵ ngày).
    ket: kết luận của từng việc trong ngày (nen / duoc / cho)."""
    kn = kb()["van_ngay"]
    vong, tuan = d.toordinal() // 12, d.toordinal() // 10      # cung quay lại sau 12 ngày, can quay lại sau 10 ngày thì đổi câu
    ban_be = "bạn cùng lớp" if hc.hoc else {"kinh_doanh": "người làm cùng", "tu_do": "người làm cùng", "chua_di_lam": "bạn bè",
                                            "nghi_huu": "bạn bè"}.get(hc.viec, "đồng nghiệp")

    def cau(s: str) -> str:
        s = s.replace("đồng nghiệp", ban_be).replace("Bạn bè, bạn bè", "Bạn bè")
        if hc.hoc:
            s = s.replace("cha hoặc sếp nam", "cha hoặc thầy").replace("cha mẹ hoặc sếp", "cha mẹ hoặc thầy cô")
            s = s.replace("chị lớn ở chỗ làm", "cô giáo").replace("sếp", "thầy cô").replace("Sếp", "Thầy cô").replace("cấp trên", "thầy cô")
        return s

    def bo(cung: str) -> dict:
        """Bộ câu của cung: câu viết riêng cho hoàn cảnh này nếu có."""
        return kn["rieng"].get(hc.cau_rieng(cung) or "") or kn["cung"][cung]

    def chon(cung: str, muc: str, hoa: tuple[str, str] | None = None) -> str:
        b = bo(cung)
        if hoa:
            loai, sao = hoa
            c = b.get(loai, {}).get(sao)
            if c is None and (b is kn["cung"][cung] or b.get("sua")):
                c = kn[loai][sao]["cung"][cung]
            if c:
                return cau(c)
        return cau(b[muc][(tuan if hoa else vong) % len(b[muc])])

    hoa = {h: (s, p) for h, s, p in dn.tu_hoa(t["can"])}
    out = []
    cung, p0, diem = day["cung"], day["pos"], day["score"]
    muc = "thuan" if diem >= 55 else "giu" if diem < 45 else "binh"
    viec = {ket[v] for v in VIEC_CUA_CUNG.get(cung, ()) if v in ket}
    # lộc hoặc kỵ của ngày rơi ngay cung này, hoặc việc cùng chủ đề đã có kết luận khác, thì không nói ngược lại
    if (muc == "thuan" and (hoa.get("Hóa Kỵ", ("", -1))[1] == p0 or "cho" in viec)) \
            or (muc == "giu" and (hoa.get("Hóa Lộc", ("", -1))[1] == p0 or "nen" in viec)):
        muc = "binh"
    if not (hc.tre and cung in CHUA_HOP_TRE):
        out.append({"loai": "cung", "nhan": "Chuyện nổi lên hôm nay", "ten": cau(bo(cung)["o"]), "ngan": cau(bo(cung)["ngan"]), "cung": cung, "pos": p0,
                    "tone": {"thuan": 1, "binh": 0, "giu": -1}[muc], "muc": 2,
                    "y": {"thuan": "Đang ở thế thuận, nên chủ động.", "binh": "Ở mức bình thường, làm đều tay là đủ.",
                          "giu": "Đang ở thế yếu, nên giữ hơn là đẩy."}[muc],
                    "lam": chon(cung, muc), "can_cu": f"Vận ngày đi vào cung {cung} của bạn"})
    for h, loai, nhan, tone, cung_loai, nguoc in (("Hóa Lộc", "loc", "Chỗ dễ thuận", 1, ("Hóa Lộc", "Lộc Tồn"), ("Hóa Kỵ",)),
                                                  ("Hóa Kỵ", "ky", "Chỗ dễ vướng", -1, ("Hóa Kỵ",), ("Hóa Lộc", "Lộc Tồn"))):
        if h not in hoa:
            continue
        sao, p = hoa[h]
        cung = chart.palaces[p].name
        if hc.tre and cung in CHUA_HOP_TRE:
            continue
        san, trai = _cho_san(chart, dn, cung_loai, p), _cho_san(chart, dn, nguoc, p)
        them = ""
        if hoa.get(nguoc[0], ("", -1))[1] == p:
            them = "Lộc và vướng cùng tới chỗ này trong ngày, nên được việc nhưng phải để tâm."
        elif san:
            them = (f"Chỗ này đã sẵn {'lộc' if tone > 0 else 'Hóa Kỵ'} của {' và '.join(san)}, nên hôm nay "
                    f"{'dễ thấy kết quả' if tone > 0 else 'dễ bật ra'} hơn ngày thường.")
        elif trai:
            them = "Chỗ này vốn đang vướng, hôm nay là dịp gỡ bớt." if tone > 0 else "Chỗ này vốn đang có lộc, nên có thể vẫn được việc nhưng chậm hoặc kèm điều kiện."
        out.append({"loai": loai, "nhan": nhan, "ten": cau(bo(cung)["o"]), "ngan": cau(bo(cung)["ngan"]), "cung": cung, "pos": p, "tone": tone,
                    "muc": min(3, 1 + len(san) + (p == p0)), "y": f"{kn[loai][sao]['y'][:1].upper()}{kn[loai][sao]['y'][1:]}." + (f" {them}" if them else ""),
                    "lam": chon(cung, "thuan" if tone > 0 else "giu", (loai, sao)),
                    "can_cu": f"Ngày can {CAN[t['can']]} làm {sao} hóa {h.split()[1]}, sao này ở cung {cung} của bạn"})
    for x in out:
        x["muc_chu"] = MUC[x["muc"]]
    return out


def _mang_ngay(chart: Chart, dn: DiemNgay, can: int, p0: int, hc: HoanCanh) -> list[dict]:
    """Điểm từng mảng trong ngày: cung xoay theo vận ngày và cung gốc cùng tên, như cách xem vận tháng."""
    out = []
    for key, (ten, cung, _) in MANG.items():
        if hc.tre and key in ("tien", "tinh_cam"):
            continue
        xoay, goc = m12(p0 + CUNG.index(cung)), chart.pos_of_cung(cung)
        diem = round((dn.diem(can, xoay) + dn.diem(can, goc)) / 2)
        out.append({"key": key, "ten": "Học hành" if key == "cong_viec" and hc.hoc else ten, "score": diem, "rating": _label(diem),
                    "sao": [f"{s} hóa {h.split()[1]}" for h, s, p in dn.tu_hoa(can) if p in (xoay, goc)]})
    return out


def _chot(score: int, viec: dict, co: list[str], hc: HoanCanh) -> str:
    """Một câu cho cả ngày: mức chung và có gì đáng làm."""
    dau = {"Rất thuận": "Ngày rất thuận", "Thuận": "Ngày thuận", "Bình": "Ngày bình thường", "Cần thận trọng": "Ngày nên đi chậm",
           "Nhiều thử thách": "Ngày khó, giữ là chính"}[_label(score)] + (f" ({' và '.join(co)})" if co else "")
    nen, cho = len(viec["nen"]) if viec["noi"] else 0, len(viec["cho"])
    if nen:
        return f"{dau}. Có {nen} việc hợp làm hôm nay" + (f", {cho} việc nên để ngày khác." if cho else ".")
    if cho:
        return f"{dau}. Không có việc nào thật nổi, {cho} việc nên để ngày khác."
    return f"{dau}. Không có việc nào thật nổi, cứ {'học' if hc.hoc else 'làm'} đều như thường."


def _tom_mang(mang: list[dict]) -> str:
    if not mang:
        return ""
    tot, kem = max(mang, key=lambda x: x["score"]), min(mang, key=lambda x: x["score"])
    if tot["score"] - kem["score"] < 8:
        return "Các mảng hôm nay khá đều nhau."
    return (f"{'Mạnh nhất là' if tot['score'] >= 55 else 'Đỡ nhất là'} {tot['ten'].lower()} ({tot['score']}), "
            f"{'cần giữ nhất là' if kem['score'] < 45 else 'yếu hơn cả là'} {kem['ten'].lower()} ({kem['score']}).")


def day_summary(chart: Chart, d: date, vn: ViecNgay | None = None, ctx: Context | None = None, gio_nay: int | None = None) -> dict:
    """vn: giữ lại phần tính chung khi hỏi nhiều ngày liền. gio_nay: giờ hiện tại, chỉ truyền khi d là hôm nay."""
    vn = vn or ViecNgay(chart, ctx)
    day, t, dn = vn.lr.ngay(d)
    hc = vn.hoan_canh(d)
    score = day["score"] if day else 50
    reasons, avoid = [], []
    xung = LUC_XUNG[t["chi"]] == chart.year_chi
    viec = vn.viec(d, gio_nay) if day else {"nen": [], "noi": False, "cho": [], "duoc": [], "kem": [], "nghi": False, "ket": {}}
    luan = _luan(chart, d, t, day, dn, hc, viec["ket"]) if day else []
    if xung:
        score = personal_day_score(score, True)
        nang = CAN_XUNG.get(t["can"]) == chart.year_can
        reasons.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if nang else 'xung'} với tuổi "
                                f"{CAN[chart.year_can]} {CHI[chart.year_chi]} của bạn, nên dễ gặp trục trặc, va chạm.", "tone": -1})
        avoid.append("Tránh khởi sự việc lớn, ký kết quan trọng hay tranh luận gay gắt")
    elif tam_hop_group(t["chi"]) == tam_hop_group(chart.year_chi) or LUC_HOP[t["chi"]] == chart.year_chi:
        reasons.append({"text": f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[chart.year_chi]} của bạn, nên làm việc gì cũng dễ "
                                f"được thuận lợi, gặp người hợp ý.", "tone": 1})
    reasons += [{"text": f"**{x['ten']}**: {x['y']} ({x['can_cu']}.)", "tone": x["tone"], "pos": x["pos"]} for x in luan]
    nang = sorted(luan, key=lambda x: -x["muc"])
    do = [x["lam"] for x in nang if x["tone"] >= 0]
    avoid += [x["lam"] for x in nang if x["tone"] < 0]
    if t["tam_nuong"] or t["nguyet_ky"]:
        avoid.append(f"Mùng {t['lunar'].day} là ngày {'Tam Nương' if t['tam_nuong'] else 'Nguyệt Kỵ'} — dân gian kiêng khởi sự việc lớn")
    mang = _mang_ngay(chart, dn, t["can"], day["pos"], hc) if day else []
    co = [x for x, on in (("xung tuổi bạn", xung), ("Tam Nương", t["tam_nuong"]), ("Nguyệt Kỵ", t["nguyet_ky"])) if on]
    return {"date": d.isoformat(), "score": score, "rating": _label(score), "t": t, "co": co,
            "chot": _chot(score, viec, co, hc), "tom_mang": _tom_mang(mang), "viec": viec, "luan": luan, "mang": mang,
            "reasons": reasons, "do": list(dict.fromkeys(do))[:3], "avoid": list(dict.fromkeys(avoid))[:3],
            "cung": day["cung"] if day else None, "pos": day["pos"] if day else None}


def today_report(chart: Chart, d: date, now_hour: int | None = None, ctx: Context | None = None) -> dict:
    """now_hour: giờ hiện tại của người xem, chỉ truyền khi d đúng là hôm nay."""
    vn = ViecNgay(chart, ctx)
    s = day_summary(chart, d, vn, ctx, now_hour)
    t = s.pop("t")
    lun = t["lunar"]
    hours = good_hours(t["chi"], [chart.year_chi])
    cur_chi = ((now_hour + 1) // 2) % 12 if now_hour is not None else None
    for h in hours:
        h["now"] = cur_chi is not None and h["chi"] == CHI[cur_chi]
    months = month_forecast(chart, lun.year)
    month = next((m for m in months if m["month"] == lun.month and m["leap"] == lun.leap), None)
    week = []
    for i in range(7):
        dd = d + timedelta(days=i)
        ws = day_summary(chart, dd, vn, ctx)
        wt = ws["t"]
        week.append({"date": dd.isoformat(), "weekday": THU_NGAN[dd.weekday()],
                     "lunar": f"{wt['lunar'].day}/{wt['lunar'].month}", "score": ws["score"], "rating": ws["rating"]})
    best = max(week[1:], key=lambda x: x["score"])
    gio = vn.gio(d, s["viec"], now_hour) if s["cung"] else []
    s["viec"].pop("ket")
    return {
        **s,
        "weekday": THU[d.weekday()],
        "lunar": {"day": lun.day, "month": lun.month, "year": lun.year, "leap": lun.leap,
                  "text": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''} năm {CAN[(lun.year + 6) % 10]} {CHI[(lun.year + 8) % 12]}"},
        "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}",
        "lich": {"than": t["than"], "hoang_dao": t["hoang_dao"], "truc": t["truc"],
                 "tam_nuong": t["tam_nuong"], "nguyet_ky": t["nguyet_ky"],
                 "hy_than": HY_THAN[t["can"]], "tai_than": TAI_THAN[t["can"]]},
        "hours": hours, "gio": gio, "hoi": vn.hoan_canh(d).con_thieu(),
        "month": {"label": month["label"], "score": month["score"], "rating": month["rating"],
                  "focus": month["focus_domain"]} if month else None,
        "week": week, "best_next": best, "tuan_viec": vn.tuan(d),
        "cat_toc": haircut_today(chart, d),
    }
