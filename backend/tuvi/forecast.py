"""Dự báo vận hạn năm / tháng / ngày + kế hoạch hành động.

Phương pháp (v1, cần chuyên gia hiệu chỉnh trọng số):
- Năm: kết hợp cung Đại vận, cung Lưu Thái Tuế, cung Tiểu vận; phủ thêm sao lưu năm.
- Tháng: cung Lưu nguyệt (Đẩu Quân) với sao gốc + sao lưu năm + Tứ Hóa tháng.
- Ngày: cung Lưu nhật, phủ thêm Tứ Hóa theo can ngày + xung/hợp địa chi ngày với tuổi.
"""
from __future__ import annotations

from datetime import date

from .analysis import DOMAIN_OF_CUNG, DOMAINS, Analyzer
from .chart import Chart
from .constants import CHI, CUNG, m12
from .schools import HOA_NAMES
from .stars import STAR_INFO
from .vanhan import luu_nguyet, luu_nhat, luu_nien, year_can_chi

TIPS = {
    "su_nghiep": {
        "good": "Đẩy mạnh dự án quan trọng, đề xuất ý tưởng, ứng tuyển hoặc xin thăng tiến",
        "bad": "Tránh quyết định nghỉ việc vội vàng; giữ quan hệ tốt với cấp trên, kiểm tra kỹ giấy tờ công việc",
    },
    "tai_chinh": {
        "good": "Thuận lợi chốt các khoản thu, đàm phán giá, mở nguồn thu mới",
        "bad": "Tránh cho vay, góp vốn, đầu tư theo phong trào; giữ quỹ dự phòng",
    },
    "tinh_cam": {
        "good": "Thời điểm tốt để hẹn hò, gặp gỡ gia đình đôi bên, bàn chuyện hệ trọng",
        "bad": "Dễ hiểu lầm, nên lắng nghe nhiều hơn tranh luận; tránh quyết định chia tay lúc nóng giận",
    },
    "suc_khoe": {
        "good": "Thể lực tốt, hợp bắt đầu thói quen luyện tập",
        "bad": "Chú ý nghỉ ngơi, đi lại cẩn thận, khám sức khỏe định kỳ nếu thấy bất thường",
    },
    "gia_dinh": {
        "good": "Gia đạo êm ấm, hợp sum họp, chăm lo người thân",
        "bad": "Dành thời gian quan tâm cha mẹ, anh em; tránh tranh chấp tài sản trong nhà",
    },
    "quan_he": {
        "good": "Thuận đi xa, mở rộng quan hệ, gặp đối tác, quý nhân",
        "bad": "Cẩn thận khi đi xa, chọn bạn mà chơi, tránh đứng ra bảo lãnh",
    },
    "tinh_than": {
        "good": "Tinh thần an vui, hợp học hỏi, tu dưỡng, làm việc thiện",
        "bad": "Dễ lo âu, suy nghĩ nhiều — nên thiền, vận động, chia sẻ với người tin cậy",
    },
    "tai_san": {
        "good": "Thuận mua sắm tài sản lớn, sửa nhà, chuyển nhà",
        "bad": "Thận trọng giao dịch nhà đất, kiểm tra pháp lý kỹ",
    },
    "ban_than": {
        "good": "Năng lượng tốt, tự tin thể hiện bản thân",
        "bad": "Giữ bình tĩnh, tránh nóng vội, ưu tiên việc chắc chắn",
    },
}

# Một mảng gồm nhiều cung thì nói đúng cung đang động, không dùng câu chung của cả mảng
TIPS_CUNG = {
    "Phụ Mẫu": {"good": "Xin ý kiến cha mẹ, cấp trên; nộp hồ sơ, làm thủ tục còn treo",
                "bad": "Giữ hòa khí với cha mẹ, cấp trên; đọc kỹ giấy tờ trước khi ký"},
    "Huynh Đệ": {"good": "Hợp tác, nhờ vả anh chị em và bạn thân đều dễ",
                 "bad": "Việc chung, chuyện vay mượn với anh chị em, bạn thân cần nói rõ từ đầu"},
    "Tử Tức": {"good": "Dành sức cho con cháu hoặc việc bạn đang gây dựng, dễ có kết quả",
               "bad": "Kiên nhẫn với con cháu, người nhỏ tuổi; dự án riêng nên đi chậm mà chắc"},
    "Nô Bộc": {"good": "Mở rộng quan hệ, tìm người làm cùng, giao bớt việc",
               "bad": "Chọn bạn mà chơi, tránh đứng ra bảo lãnh, chuyện riêng nên giữ kín"},
    "Thiên Di": {"good": "Thuận đi xa, ra ngoài gặp đối tác và quý nhân",
                 "bad": "Cẩn thận khi đi xa, chuẩn bị kỹ giấy tờ và lịch trình"},
}


def meo(cung: str, loai: str) -> str:
    return (TIPS_CUNG.get(cung) or TIPS[DOMAIN_OF_CUNG[cung]])[loai]


TAM_NUONG = {3, 7, 13, 18, 22, 27}
NGUYET_KY = {5, 14, 23}
LUC_XUNG = {0: 6, 1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 0, 7: 1, 8: 2, 9: 3, 10: 4, 11: 5}
LUC_HOP = {0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3, 4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6}


def _overlay(stars: list[dict]) -> dict[int, list[str]]:
    ov: dict[int, list[str]] = {}
    for s in stars:
        ov.setdefault(s["pos"], []).append(s["name"])
    return ov


def _merge(*ovs):
    out: dict[int, list[str]] = {}
    for ov in ovs:
        for k, v in ov.items():
            out.setdefault(k, []).extend(v)
    return out


def _label(score: int) -> str:
    if score >= 70:
        return "Rất thuận"
    if score >= 58:
        return "Thuận"
    if score >= 45:
        return "Bình"
    if score >= 35:
        return "Cần thận trọng"
    return "Nhiều thử thách"


def signals(chart: Chart, luu_stars: list[dict], focus_positions: list[int]) -> list[dict]:
    """Tín hiệu sự kiện: sao lưu (Tứ Hóa, Lộc, Kình Đà, Mã, Tang Hổ) rơi vào cung gốc nào."""
    out = []
    by_pos: dict[int, list[str]] = {}
    for s in luu_stars:
        by_pos.setdefault(s["pos"], []).append(s["base"])
    for pos, bases in by_pos.items():
        cung = chart.palaces[pos].name
        dom = DOMAIN_OF_CUNG[cung]
        boost = 1.3 if pos in focus_positions else 1.0
        natal = [st.name for st in chart.palaces[pos].stars]
        good = [b for b in bases if b in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Lộc Tồn", "Thiên Khôi", "Thiên Việt")]
        bad = [b for b in bases if b in ("Hóa Kỵ", "Kình Dương", "Đà La")]
        if good:
            out.append({"domain": dom, "cung": cung, "pos": pos, "polarity": 1, "stars": good,
                        "strength": round(len(good) * boost, 2)})
        if bad:
            sat_natal = [n for n in natal if n in ("Địa Không", "Địa Kiếp", "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh")]
            out.append({"domain": dom, "cung": cung, "pos": pos, "polarity": -1,
                        "stars": bad + [f"{n} (gốc)" for n in sat_natal],
                        "strength": round((len(bad) + 0.5 * len(sat_natal)) * boost, 2)})
        if "Thiên Mã" in bases:
            out.append({"domain": dom, "cung": cung, "pos": pos, "polarity": 0, "stars": ["Thiên Mã"],
                        "kind": "di_chuyen", "strength": round(1.0 * boost, 2)})
        if "Tang Môn" in bases or "Bạch Hổ" in bases:
            if any(n in natal for n in ("Thiên Khốc", "Thiên Hư", "Thiên Hình")):
                out.append({"domain": dom, "cung": cung, "pos": pos, "polarity": -1,
                            "stars": [b for b in bases if b in ("Tang Môn", "Bạch Hổ")], "kind": "buon",
                            "strength": round(0.8 * boost, 2)})
    return sorted(out, key=lambda x: -x["strength"])


def _actions(sigs: list[dict], limit: int = 3) -> dict:
    do, avoid = [], []
    seen = set()
    for s in sigs:
        key = (s["cung"], s["polarity"])
        if key in seen or s["polarity"] == 0:
            continue
        seen.add(key)
        reason = f"{', '.join(s['stars'])} — tại cung {s['cung']}"
        if s["polarity"] > 0 and len(do) < limit:
            do.append({"text": meo(s["cung"], "good"), "reason": reason, "domain": s["domain"]})
        elif s["polarity"] < 0 and len(avoid) < limit:
            avoid.append({"text": meo(s["cung"], "bad"), "reason": reason, "domain": s["domain"]})
    return {"nen": do, "tranh": avoid}


def year_forecast(chart: Chart, year: int) -> dict:
    ln = luu_nien(chart, year)
    ov = _overlay(ln["stars"])
    a = Analyzer(chart, ov)
    parts = []
    weights = []
    if ln["dai_van_pos"] is not None:
        parts.append(a.score(ln["dai_van_pos"]))
        weights.append(0.35)
    parts.append(a.score(ln["thai_tue_pos"]))
    weights.append(0.35)
    parts.append(a.score(ln["tieu_van_pos"]))
    weights.append(0.30)
    score = round(sum(p * w for p, w in zip(parts, weights)) / sum(weights))
    focus = [p for p in (ln["dai_van_pos"], ln["thai_tue_pos"], ln["tieu_van_pos"]) if p is not None]
    sigs = signals(chart, ln["stars"], focus)
    dom_scores = {}
    for cung, dom in DOMAIN_OF_CUNG.items():
        pos = chart.pos_of_cung(cung)
        dom_scores.setdefault(dom, []).append(a.score(pos))
    domains = {k: {"label": DOMAINS[k], "score": round(sum(v) / len(v))} for k, v in dom_scores.items()}
    return {
        **{k: ln[k] for k in ("year", "can_chi", "tuoi", "thai_tue_pos", "tieu_van_pos", "dai_van_pos", "dai_van")},
        "thai_tue_cung": chart.palaces[ln["thai_tue_pos"]].name,
        "tieu_van_cung": chart.palaces[ln["tieu_van_pos"]].name,
        "dai_van_cung": chart.palaces[ln["dai_van_pos"]].name if ln["dai_van_pos"] is not None else None,
        "score": score, "label": _label(score),
        "domains": domains,
        "signals": sigs[:8],
        "actions": _actions(sigs),
        "luu_stars": ln["stars"],
    }


def month_forecast(chart: Chart, year: int) -> list[dict]:
    ln = luu_nien(chart, year)
    year_ov = _overlay(ln["stars"])
    months = []
    for mo in luu_nguyet(chart, year):
        a = Analyzer(chart, _merge(year_ov, _overlay(mo["stars"])))
        score = a.score(mo["pos"])
        month_hoa = [s for s in mo["stars"] if s["base"].startswith("Hóa")]
        sigs = signals(chart, month_hoa + [s for s in mo["stars"] if s["base"] in ("Lộc Tồn", "Kình Dương", "Đà La")],
                       [mo["pos"]])
        months.append({
            "month": mo["month"], "leap": mo["leap"], "label": mo["label"], "can_chi": mo["can_chi"],
            "solar_start": mo["solar_start"], "pos": mo["pos"], "cung": chart.palaces[mo["pos"]].name,
            "score": score, "rating": _label(score),
            "focus_domain": DOMAINS[DOMAIN_OF_CUNG[chart.palaces[mo["pos"]].name]],
            "signals": sigs[:5], "actions": _actions(sigs, 2),
            "tu_hoa": [{"hoa": s["base"], "star": s.get("target"), "pos": s["pos"],
                        "cung": chart.palaces[s["pos"]].name} for s in month_hoa],
        })
    return months


class DiemNgay:
    """Điểm 12 cung theo từng ngày của một tháng âm: nền (sao gốc + sao lưu năm + lưu tháng) tính một lần,
    mỗi ngày cộng thêm Tứ Hóa theo can ngày với cùng trọng số tam phương tứ chính như Analyzer."""

    CHIEU = {0: 1.0, 4: 0.45, 8: 0.45, 6: 0.6}

    def __init__(self, chart: Chart, year: int, month: int, leap: bool = False):
        self.chart = chart
        self.nam = luu_nien(chart, year)["stars"]
        mo = next(m for m in luu_nguyet(chart, year) if m["month"] == month and m["leap"] == leap)
        self.thang, self.pos_thang = mo["stars"], mo["pos"]
        a = Analyzer(chart, _merge(_overlay(self.nam), _overlay(self.thang)))
        self.nen = [a.raw_score(p) for p in range(12)]
        self.giam = [0.75 if a.tuan_triet(p) else 1.0 for p in range(12)]

    def tu_hoa(self, can: int) -> list[tuple[str, str, int]]:
        """[(Hóa Lộc, sao, cung)…] theo can ngày."""
        return [(h, s, self.chart.star_pos[s]) for h, s in zip(HOA_NAMES, self.chart.school["tu_hoa"][can])
                if s in self.chart.star_pos]

    def _tho(self, pos: int, *cans: int) -> float:
        them = sum(STAR_INFO[h][3] * self.CHIEU.get(m12(p - pos), 0) for can in cans for h, _, p in self.tu_hoa(can))
        return self.nen[pos] + them * self.giam[pos]

    def cung_thang(self, cung: str) -> int:
        """Điểm cả tháng của một cung: cung xoay theo tháng và cung gốc cùng tên, đúng số ở «Vận tháng»."""
        ps = (m12(self.pos_thang + CUNG.index(cung)), self.chart.pos_of_cung(cung))
        return round(sum(Analyzer.quy_diem(self.nen[p], "month") for p in ps) / 2)

    def diem(self, can: int, pos: int) -> int:
        return Analyzer.quy_diem(self._tho(pos, can), "day")

    def diem_gio(self, can_ngay: int, can_gio: int, pos: int) -> int:
        """Vận giờ: thêm Tứ Hóa theo can giờ lên trên Tứ Hóa của ngày."""
        return Analyzer.quy_diem(self._tho(pos, can_ngay, can_gio), "hour")


def day_forecast(chart: Chart, year: int, month: int, leap: bool = False, dn: DiemNgay | None = None) -> list[dict]:
    dn = dn or DiemNgay(chart, year, month, leap)
    days = []
    for d in luu_nhat(chart, year, month, leap):
        s = dn.diem(d["can"], d["pos"])
        notes = []
        if LUC_XUNG[d["chi"]] == chart.year_chi:
            s -= 8
            notes.append(f"Ngày {CHI[d['chi']]} xung tuổi {CHI[chart.year_chi]}")
        elif LUC_HOP[d["chi"]] == chart.year_chi:
            s += 5
            notes.append(f"Ngày {CHI[d['chi']]} lục hợp tuổi {CHI[chart.year_chi]}")
        s = max(5, min(95, s))
        days.append({**d, "cung": chart.palaces[d["pos"]].name, "score": s, "rating": _label(s), "notes": notes,
                     "kieng": "Tam Nương" if d["lunar_day"] in TAM_NUONG else "Nguyệt Kỵ" if d["lunar_day"] in NGUYET_KY else ""})
    ranked = sorted(days, key=lambda x: -x["score"])
    good = {d["lunar_day"] for d in ranked[:4]}
    bad = {d["lunar_day"] for d in ranked[-3:]}
    for d in days:
        d["tag"] = "tot" if d["lunar_day"] in good else ("can_than" if d["lunar_day"] in bad else "")
    return days


def lifetime_curve(chart: Chart) -> list[dict]:
    """Điểm từng đại vận để vẽ biểu đồ cả đời."""
    a = Analyzer(chart)
    out = []
    for i in range(12):
        pos = m12(chart.menh + chart.dir * i)
        p = chart.palaces[pos]
        if p.dai_van_start > 100:
            break
        out.append({"pos": pos, "cung": p.name, "from": p.dai_van_start, "to": p.dai_van_start + 9,
                    "year_from": chart.lunar_year + p.dai_van_start - 1,
                    "score": a.score(pos)})
    return out


def current_year() -> int:
    return date.today().year


__all__ = ["year_forecast", "month_forecast", "day_forecast", "lifetime_curve", "signals", "year_can_chi"]
