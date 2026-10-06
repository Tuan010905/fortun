"""Áp luật tổ hợp sâu (knowledge/to_hop_sau.yaml) và cá nhân hóa theo bối cảnh người dùng."""
from __future__ import annotations

from dataclasses import dataclass, field

from .analysis import DOMAIN_OF_CUNG, DOMAINS, Analyzer
from .chart import Chart
from .constants import m12
from .interpret import kb
from .stars import CHINH_TINH
from .vanhan import luu_nien

GOOD = {"M", "V", "Đ"}
BRIGHT_SHORT = {"M": "miếu", "V": "vượng", "Đ": "đắc địa", "B": "bình hòa", "H": "hãm"}

HON_NHAN = {"doc_than": "Độc thân", "dang_yeu": "Đang yêu", "da_ket_hon": "Đã kết hôn", "ly_hon": "Đã ly hôn / ly thân"}
CONG_VIEC = {"hoc_sinh": "Đang đi học", "nhan_vien": "Làm công / nhân viên", "quan_ly": "Quản lý",
             "kinh_doanh": "Kinh doanh / chủ doanh nghiệp", "tu_do": "Làm tự do", "chua_di_lam": "Chưa đi làm / tìm việc",
             "nghi_huu": "Đã nghỉ hưu"}
CON_CAI = {"chua_co": "Chưa có con", "co_con": "Đã có con"}
QUAN_TAM = {"su_nghiep": "Sự nghiệp", "tai_chinh": "Tiền bạc", "tinh_cam": "Tình cảm", "suc_khoe": "Sức khỏe",
            "gia_dinh": "Gia đình, con cái", "hoc_tap": "Học tập, thi cử", "nha_cua": "Nhà cửa", "xuat_ngoai": "Đi xa, xuất ngoại"}
# bối cảnh dùng chung lời luận khi luật không viết riêng
FALLBACK = {"quan_ly": "nhan_vien", "tu_do": "kinh_doanh", "ly_hon": "doc_than"}


@dataclass
class Context:
    hon_nhan: str | None = None
    cong_viec: str | None = None
    con_cai: str | None = None
    quan_tam: list[str] = field(default_factory=list)
    muc_tieu: str = ""

    @classmethod
    def from_dict(cls, d: dict | None) -> "Context":
        d = d or {}
        return cls(hon_nhan=d.get("hon_nhan") if d.get("hon_nhan") in HON_NHAN else None,
                   cong_viec=d.get("cong_viec") if d.get("cong_viec") in CONG_VIEC else None,
                   con_cai=d.get("con_cai") if d.get("con_cai") in CON_CAI else None,
                   quan_tam=[q for q in (d.get("quan_tam") or []) if q in QUAN_TAM][:4],
                   muc_tieu=(d.get("muc_tieu") or "")[:200])

    def empty(self) -> bool:
        return not (self.hon_nhan or self.cong_viec or self.con_cai or self.quan_tam)

    def value(self, key: str) -> str | None:
        return getattr(self, key, None)


def _join(items):
    items = [i for i in items if i]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " và " + items[-1] if items else ""


class ComboEngine:
    def __init__(self, chart: Chart, ctx: Context):
        self.c = chart
        self.a = Analyzer(chart)
        self.ctx = ctx
        self.rules = kb().get("to_hop_sau", [])

    def _tp(self, pos):
        return [m12(pos), m12(pos + 4), m12(pos + 8), m12(pos + 6)]

    def _in_tp(self, pos, star):
        return any(self.a.has(p, star) for p in self._tp(pos))

    def _match(self, r: dict, pos: int) -> list[str] | None:
        """Trả về danh sách 'sự kiện' làm căn cứ nếu luật khớp, ngược lại None."""
        a, c = self.a, self.c
        facts = []
        names = a.names(pos)
        mains = [s for s in names if s in CHINH_TINH]
        src = pos
        if not mains:
            src = m12(pos + 6)
            mains = [s for s in a.names(src) if s in CHINH_TINH]
        if r.get("vcd") and any(s in CHINH_TINH for s in names):
            return None
        if r.get("vcd"):
            facts.append("cung vô chính diệu")
        if "gioi" in r and r["gioi"] != ("nam" if c.is_male else "nu"):
            return None
        cand = [s for s in mains if s in r["chinh"]] if "chinh" in r else mains
        if "chinh" in r and not cand:
            return None
        if "sang" in r:
            want = GOOD if r["sang"] == "tot" else {"H"}
            cand = [s for s in cand if a.bright(src, s) in want]
            if not cand:
                return None
        if "chinh" in r or "sang" in r:
            facts.append(_join([f"{s} {BRIGHT_SHORT.get(a.bright(src, s), '')}".strip() for s in cand])
                         + (" (mượn cung đối)" if src != pos else ""))
        for spec in r.get("sao_hoa", []):
            star, hoa = spec.split(":")
            st = c.palaces[pos].get(star)
            if not st or st.hoa != hoa:
                return None
            facts.append(f"{star} hóa {hoa.split()[1]}")
        co = [s for s in r.get("co", []) if s != "__THAN__"]
        if "__THAN__" in r.get("co", []):
            if not c.palaces[pos].is_than:
                return None
            facts.append("Thân cùng cung")
        if co:
            if not all(s in names for s in co):
                return None
            facts.append(_join(co))
        if "co_bat_ky" in r:
            hit = [s for s in r["co_bat_ky"] if s in names]
            if not hit:
                return None
            facts.append(_join(hit))
        if "chieu" in r:
            if not all(self._in_tp(pos, s) for s in r["chieu"]):
                return None
            facts.append(f"{_join(r['chieu'])} hội chiếu")
        if "chieu_bat_ky" in r:
            hit = [s for s in r["chieu_bat_ky"] if self._in_tp(pos, s)]
            if not hit:
                return None
            if not any(h in " ".join(facts) for h in hit):
                facts.append(f"{_join(hit)} trong tam phương")
        if "it_nhat" in r:
            n, lst = r["it_nhat"]
            hit = [s for s in lst if self._in_tp(pos, s)]
            if len(hit) < n:
                return None
            facts.append(f"{_join(hit)} hội về")
        if "khong" in r and any(self._in_tp(pos, s) for s in r["khong"]):
            return None
        if r.get("tuan_triet"):
            tt = [x for x in ("Tuần", "Triệt") if x in names]
            if not tt:
                return None
            facts.append(f"{_join(tt)} án ngữ")
        return facts

    def palace(self, pos: int, cung: str, limit: int = 6) -> list[dict]:
        out, matched = [], set()
        for r in self.rules:
            if cung not in r["cung"]:
                continue
            facts = self._match(r, pos)
            if facts is None:
                continue
            matched.add(r["id"])
            text = f"Vì cung {cung} có {_join(facts)}, nên {r['luan'].rstrip('.')}."
            extra = []
            for key, variants in (r.get("boi_canh") or {}).items():
                if key == "gioi":
                    v = "nam" if self.c.is_male else "nu"
                else:
                    v = self.ctx.value(key)
                if v and (v in variants or FALLBACK.get(v) in variants):
                    extra.append(variants.get(v) or variants[FALLBACK[v]])
            if extra:
                text += " " + " ".join(extra)
            out.append({"id": r["id"], "skip": r.get("bo_qua_neu", []), "muc_do": r.get("muc_do", 1),
                        "p": {"text": text, "tone": r.get("tone", 0), "src": r["id"],
                              "basis": {"positions": self._tp(pos)[:1], "stars": []}}})
        out = [x for x in out if not set(x["skip"]) & matched]
        out.sort(key=lambda x: -x["muc_do"])
        return [x["p"] for x in out[:limit]]


# ---------------- Năm then chốt theo bối cảnh ----------------
def key_years(chart: Chart, cung_names: list[str], start: int, n: int,
              good: set[str], bad: set[str], natal_good: set[str] = frozenset()) -> dict:
    targets = {chart.pos_of_cung(x): x for x in cung_names}
    res = []
    for y in range(start, start + n):
        ln = luu_nien(chart, y)
        pts, why, why_bad = 0, [], []
        for s in ln["stars"]:
            if s["pos"] in targets:
                if s["base"] in good:
                    pts += 2 if s["base"].startswith("Hóa") else 1
                    why.append(f"lưu {s.get('target') + ' hóa ' + s['base'].split()[1] if s.get('target') else s['base']}"
                               f" vào {targets[s['pos']]}")
                elif s["base"] in bad:
                    pts -= 2 if s["base"] == "Hóa Kỵ" else 1
                    why_bad.append(f"lưu {s.get('target') + ' hóa Kỵ' if s['base'] == 'Hóa Kỵ' else s['base']}"
                               f" vào {targets[s['pos']]}")
        for p in (ln["thai_tue_pos"], ln["tieu_van_pos"]):
            if p in targets:
                pts += 1
                why.append(f"{'Thái Tuế' if p == ln['thai_tue_pos'] else 'tiểu vận'} đóng tại {targets[p]}")
            natal = [st.name for st in chart.palaces[p].stars if st.name in natal_good]
            if natal:
                pts += 2
                why.append(f"{'Thái Tuế' if p == ln['thai_tue_pos'] else 'tiểu vận'} gặp {_join(natal)}")
        res.append({"year": y, "points": pts, "why": list(dict.fromkeys(why)), "why_bad": list(dict.fromkeys(why_bad))})
    good_years = sorted([r for r in res if r["points"] >= 2], key=lambda r: -r["points"])[:3]
    bad_years = sorted([{**r, "why": r["why_bad"]} for r in res if r["points"] <= -2], key=lambda r: r["points"])[:2]
    return {"good": sorted(good_years, key=lambda r: r["year"]), "bad": sorted(bad_years, key=lambda r: r["year"])}


def _fmt_years(items):
    return "; ".join(f"**{r['year']}** ({_join(r['why'][:2])})" for r in items)


def context_paragraphs(chart: Chart, ctx: Context, cung: str, cur_year: int) -> list[dict]:
    if ctx.empty():
        return []
    out = []
    P = lambda t, tone=0: {"text": t, "tone": tone, "basis": {"positions": [chart.pos_of_cung(cung)], "stars": []}}
    tuoi = cur_year - chart.lunar_year + 1
    if cung == "Phu Thê" and ctx.hon_nhan:
        ky = key_years(chart, ["Phu Thê", "Mệnh"], cur_year, 8, {"Hóa Lộc", "Hóa Khoa", "Lộc Tồn"},
                       {"Hóa Kỵ", "Kình Dương", "Đà La"}, {"Hồng Loan", "Thiên Hỷ", "Đào Hoa"})
        if ctx.hon_nhan in ("doc_than", "ly_hon"):
            if ky["good"]:
                out.append(P(f"Bạn đang {HON_NHAN[ctx.hon_nhan].lower()}: những năm có duyên rõ nhất trong 8 năm tới là "
                             f"{_fmt_years(ky['good'])}. Vào các năm này, hãy mở rộng giao lưu — khả năng gặp người phù hợp cao hơn.", 1))
            else:
                out.append(P("Trong 8 năm tới chưa có năm nào nổi bật về duyên số; tình cảm sẽ đến từ sự chủ động của bạn "
                             "hơn là từ thời vận.", 0))
        elif ctx.hon_nhan == "dang_yeu":
            if ky["good"]:
                out.append(P(f"Bạn đang yêu: năm thuận để tiến tới hôn nhân là {_fmt_years(ky['good'][:2])}.", 1))
        elif ctx.hon_nhan == "da_ket_hon":
            if ky["bad"]:
                out.append(P(f"Bạn đã kết hôn: những năm cần vun đắp, nhường nhịn nhiều hơn là {_fmt_years(ky['bad'])} — "
                             f"nên dành thời gian cho nhau, tránh quyết định lớn khi đang căng thẳng.", -1))
            if ky["good"]:
                out.append(P(f"Những năm hôn nhân thuận hòa, hợp làm việc lớn cùng nhau (mua nhà, sinh con, đầu tư chung): "
                             f"{_fmt_years(ky['good'][:2])}.", 1))
    if cung == "Quan Lộc" and ctx.cong_viec and ctx.cong_viec != "nghi_huu":
        if ctx.cong_viec == "hoc_sinh":
            ky = key_years(chart, ["Quan Lộc", "Mệnh", "Phụ Mẫu"], cur_year, 6,
                           {"Hóa Khoa", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt", "Hóa Quyền"}, {"Hóa Kỵ"})
            label = "năm thi cử, học tập thuận lợi"
        else:
            ky = key_years(chart, ["Quan Lộc", "Mệnh"], cur_year, 6,
                           {"Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Lộc Tồn", "Thiên Khôi", "Thiên Việt"},
                           {"Hóa Kỵ", "Kình Dương", "Đà La"})
            label = {"nhan_vien": "năm thuận thăng tiến hoặc đổi sang việc tốt hơn",
                     "quan_ly": "năm thuận mở rộng quyền hạn, nhận vị trí cao hơn",
                     "kinh_doanh": "năm thuận mở rộng kinh doanh, ra sản phẩm mới",
                     "tu_do": "năm thuận nhận dự án lớn, xây dựng tên tuổi",
                     "chua_di_lam": "năm thuận tìm được việc phù hợp"}[ctx.cong_viec]
        if ky["good"]:
            out.append(P(f"Với hoàn cảnh {CONG_VIEC[ctx.cong_viec].lower()}, {label}: {_fmt_years(ky['good'])}.", 1))
        if ky["bad"]:
            out.append(P(f"Năm nên thận trọng, giữ vị trí hơn là mạo hiểm: {_fmt_years(ky['bad'])}.", -1))
    if cung == "Quan Lộc" and ctx.cong_viec == "nghi_huu":
        out.append(P("Bạn đã nghỉ hưu: năng lượng của cung Quan Lộc nay hợp với việc truyền kinh nghiệm, cố vấn, "
                     "làm việc thiện nguyện hoặc theo đuổi sở thích có tính sáng tạo.", 0))
    if cung == "Tài Bạch" and (ctx.cong_viec or "tai_chinh" in ctx.quan_tam):
        ky = key_years(chart, ["Tài Bạch", "Điền Trạch"], cur_year, 6, {"Hóa Lộc", "Lộc Tồn", "Hóa Quyền"},
                       {"Hóa Kỵ", "Kình Dương", "Đà La"})
        if ky["good"]:
            act = ("mở rộng vốn, đẩy doanh số" if ctx.cong_viec in ("kinh_doanh", "tu_do")
                   else "đầu tư tích lũy, đàm phán tăng thu nhập")
            out.append(P(f"Năm tài chính thuận lợi để {act}: {_fmt_years(ky['good'])}.", 1))
        if ky["bad"]:
            out.append(P(f"Năm nên phòng thủ về tiền (tránh cho vay, đầu tư mạo hiểm): {_fmt_years(ky['bad'])}.", -1))
    if cung == "Tử Tức" and ctx.con_cai == "chua_co" and ctx.hon_nhan in ("da_ket_hon", "dang_yeu") and tuoi < 50:
        ky = key_years(chart, ["Tử Tức"], cur_year, 6, {"Hóa Lộc", "Hóa Khoa", "Lộc Tồn"}, {"Hóa Kỵ"},
                       {"Thiên Hỷ", "Hồng Loan"})
        if ky["good"]:
            out.append(P(f"Những năm cung Tử Tức được kích hoạt tốt — thuận cho việc đón con: {_fmt_years(ky['good'][:2])}. "
                         f"(Mang tính tham khảo — sức khỏe và kế hoạch của hai vợ chồng là quan trọng nhất.)", 1))
    if cung == "Tử Tức" and ctx.con_cai == "co_con":
        out.append(P("Bạn đã có con: cung Tử Tức cũng cho biết quan hệ với con cái — đọc phần chính tinh ở trên như "
                     "tính cách của con và cách bạn đồng hành cùng con.", 0))
    return out


def personal_summary(chart: Chart, ctx: Context, cur_year: int, palace_scores: dict[str, int]) -> list[dict]:
    """Phần 'Dành riêng cho bạn' ở đầu bài luận."""
    out = []
    tuoi = cur_year - chart.lunar_year + 1
    dv = next((p for p in chart.palaces if p.dai_van_start <= tuoi <= p.dai_van_start + 9), None)
    P = lambda t, tone=0, pos=None: {"text": t, "tone": tone, "basis": {"positions": [pos] if pos is not None else [], "stars": []}}
    if dv:
        mains = [s.name for s in dv.stars if s.name in CHINH_TINH] or ["(vô chính diệu)"]
        out.append(P(f"Năm nay bạn {tuoi} tuổi (tuổi mụ), đang ở đại vận cung **{dv.name}** ({dv.dai_van_start}–"
                     f"{dv.dai_van_start + 9} tuổi) với {_join(mains)}: chủ đề lớn của 10 năm này là "
                     f"{DOMAINS[DOMAIN_OF_CUNG[dv.name]].lower()}.",
                     0, dv.pos))
    status = [x for x in (HON_NHAN.get(ctx.hon_nhan or ""), CONG_VIEC.get(ctx.cong_viec or ""),
                          CON_CAI.get(ctx.con_cai or "")) if x]
    if status:
        out.append(P(f"Hoàn cảnh bạn chia sẻ: {', '.join(s.lower() for s in status)}. Các phần luận về Phu Thê, Quan Lộc, "
                     f"Tài Bạch và Tử Tức đã được điều chỉnh theo hoàn cảnh này, kèm các năm then chốt riêng cho bạn.", 0))
    cung_of = {"su_nghiep": "Quan Lộc", "tai_chinh": "Tài Bạch", "tinh_cam": "Phu Thê", "suc_khoe": "Tật Ách",
               "gia_dinh": "Tử Tức", "hoc_tap": "Quan Lộc", "nha_cua": "Điền Trạch", "xuat_ngoai": "Thiên Di"}
    for q in ctx.quan_tam:
        cung = cung_of[q]
        sc = palace_scores.get(cung, 50)
        verdict = "là thế mạnh của bạn" if sc >= 60 else "ở mức trung bình" if sc >= 45 else "cần nhiều nỗ lực"
        out.append(P(f"Điều bạn quan tâm — **{QUAN_TAM[q]}**: xem cung {cung} (điểm {sc}/100, {verdict}). "
                     f"Phần luận chi tiết của cung {cung} bên dưới trả lời cụ thể cho bạn.",
                     1 if sc >= 60 else -1 if sc < 45 else 0, chart.pos_of_cung(cung)))
    if ctx.muc_tieu:
        out.append(P(f"Mục tiêu bạn chia sẻ: “{ctx.muc_tieu}”. Hãy hỏi trực tiếp ở tab Hỏi AI để được phân tích theo lá số.", 0))
    return out
