"""Luận giải chi tiết nhiều tầng theo dạng "vì … nên …" — chạy bằng luật, không cần AI.

Mỗi cung được luận theo 6 lớp:
  1. Tổng quan: vị trí, ngũ hành cung với bản mệnh, Thân cư, điểm vượng
  2. Chính tinh: đơn tinh / tổ hợp đồng cung / vô chính diệu, độ sáng, nét riêng theo từng cung
  3. Phụ tinh & Tứ Hóa trong cung
  4. Tam phương tứ chính & giáp cung
  5. Thời điểm: Tuần/Triệt, đại vận đi qua, các năm Thái Tuế kích hoạt
  6. Lời khuyên
Mỗi đoạn kèm `basis` (vị trí + sao) để giao diện tô sáng trên lá số.
"""
from __future__ import annotations

from .analysis import DOMAIN_OF_CUNG, DOMAINS, LUC_CAT, LUC_SAT, Analyzer
from .chart import Chart
from .constants import CAN, CHI, HANH_CHI, KHAC, SINH, m12
from .combos import ComboEngine, Context, context_paragraphs, personal_summary
from .interpret import kb
from .stars import CHINH_TINH

BRIGHT_WORD = {"M": "miếu địa (rất sáng)", "V": "vượng địa (sáng)", "Đ": "đắc địa (khá sáng)",
               "B": "bình hòa", "H": "hãm địa (kém sáng)"}
GOOD = {"M", "V", "Đ"}
KEY_MINOR = LUC_CAT + LUC_SAT + ["Lộc Tồn", "Thiên Mã", "Hồng Loan", "Thiên Hỷ", "Đào Hoa", "Thiên Riêu",
                                 "Thiên Hình", "Thiên Khốc", "Thiên Hư", "Cô Thần", "Quả Tú", "Tam Thai",
                                 "Bát Tọa", "Ân Quang", "Thiên Quý", "Quốc Ấn", "Thiên Quan", "Thiên Phúc",
                                 "Long Trì", "Phượng Các", "Thiên Y", "Hoa Cái", "Thiên Không", "Kiếp Sát",
                                 "Giải Thần", "Thiên Giải", "Địa Giải", "Thiên Đức", "Nguyệt Đức", "Tang Môn",
                                 "Bạch Hổ", "Phá Toái", "Lưu Hà"]
ROLE = {"Phu Thê": "người bạn đời", "Phụ Mẫu": "cha mẹ", "Huynh Đệ": "anh chị em", "Tử Tức": "con cái",
        "Nô Bộc": "bạn bè, đồng nghiệp"}
ADVICE = {
    "Hóa Kỵ": "làm rõ giấy tờ, hợp đồng và nói chuyện thẳng thắn để tránh hiểu lầm",
    "Địa Không": "tránh đầu tư mạo hiểm, luôn giữ quỹ dự phòng",
    "Địa Kiếp": "không cho vay hay góp vốn khi chưa tìm hiểu kỹ",
    "Kình Dương": "mềm mỏng hơn khi tranh luận, tránh đối đầu trực diện",
    "Đà La": "kiên nhẫn, chuẩn bị kỹ để không bị kéo dài thời gian",
    "Hỏa Tinh": "kiềm chế nóng vội, quyết định lớn nên để qua một đêm",
    "Linh Tinh": "chăm sóc tinh thần, đừng để lo âu tích tụ",
    "Thiên Hình": "tuân thủ quy định, cẩn thận với các vấn đề pháp lý",
    "Cô Thần": "chủ động kết nối, chia sẻ nhiều hơn",
    "Quả Tú": "mở lòng, tham gia các hoạt động cộng đồng",
    "Thiên Riêu": "giữ ranh giới rõ ràng trong các mối quan hệ",
}


def _lc(s: str) -> str:
    return s[:1].lower() + s[1:] if s else s


def _p(text: str, positions=None, stars=None, tone: int = 0) -> dict:
    return {"text": text, "basis": {"positions": sorted(set(positions or [])), "stars": stars or []}, "tone": tone}


def _join(items: list[str]) -> str:
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " và " + items[-1]


class Narrator:
    def __init__(self, chart: Chart, context: Context | None = None):
        self.c = chart
        self.a = Analyzer(chart)
        self.user_ctx = context or Context()
        self.combo = ComboEngine(chart, self.user_ctx)
        k = kb()
        self.ct = k["chinh_tinh"]
        self.ctx = k["chinh_tinh_mo_rong"]
        self.pair = k["to_hop"]
        self.minor = k["phu_tinh_linh_vuc"]
        self.cung_kb = k["cung_phu_tinh"]["cung"]

    # ---------------- tiện ích ----------------
    def mains(self, pos):
        return [s for s in self.a.names(pos) if s in CHINH_TINH]

    def bright(self, pos, star):
        return self.a.bright(pos, star)

    def minor_effect(self, star: str, dom: str) -> str:
        m = self.minor.get(star)
        if not m:
            return ""
        return m.get(dom) or m.get("chung", "")

    def minor_sentence(self, star: str, dom: str, note: str = "") -> str:
        m = self.minor.get(star, {})
        if m.get(dom):
            return f"Có **{star}** nên {m[dom]}{note}."
        return f"Có **{star}** ({m.get('chung', '')}){note}."

    def star_desc(self, pos: int) -> str:
        """Mô tả ngắn các sao đáng chú ý của một cung (để nói về tam phương)."""
        names = self.a.names(pos)
        main = [f"{s}{' hãm' if self.bright(pos, s) == 'H' else ''}" for s in names if s in CHINH_TINH]
        hoa = [f"{h} ({self.c.tu_hoa[h]['star']})" for h in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ") if h in names]
        key = [s for s in names if s in LUC_CAT + LUC_SAT + ["Lộc Tồn", "Thiên Mã"]]
        parts = main or ["vô chính diệu"]
        return ", ".join(parts + hoa + key)

    def pair_key(self, a: str, b: str) -> str | None:
        ia, ib = CHINH_TINH.index(a), CHINH_TINH.index(b)
        key = f"{a} + {b}" if ia < ib else f"{b} + {a}"
        return key if key in self.pair else None

    # ---------------- lớp 1: tổng quan ----------------
    def overview(self, pos: int, cung: str, dom: str, score: int) -> list[dict]:
        c = self.c
        p = c.palaces[pos]
        hanh = HANH_CHI[pos]
        menh = c.ban_menh[1]
        if hanh == menh:
            rel = f"cùng hành với bản mệnh {menh} của bạn (bình hòa), lĩnh vực này hợp với bạn một cách tự nhiên"
            tone = 1
        elif SINH[hanh] == menh:
            rel = f"hành {hanh} sinh cho bản mệnh {menh} — lĩnh vực này nuôi dưỡng, mang lại lợi ích cho bạn"
            tone = 1
        elif SINH[menh] == hanh:
            rel = f"bản mệnh {menh} sinh cho hành {hanh} của cung — bạn phải bỏ nhiều công sức, tâm huyết cho lĩnh vực này"
            tone = 0
        elif KHAC[hanh] == menh:
            rel = f"hành {hanh} khắc bản mệnh {menh} — lĩnh vực này thường gây áp lực, cần nỗ lực nhiều hơn"
            tone = -1
        else:
            rel = f"bản mệnh {menh} khắc hành {hanh} — bạn chế ngự được lĩnh vực này nhưng khá vất vả"
            tone = 0
        verdict = ("khá vượng, là một thế mạnh của lá số" if score >= 60 else
                   "ở mức trung bình, tốt xấu đan xen" if score >= 45 else
                   "nhiều thử thách, cần chủ động và cẩn trọng")
        out = [_p(f"Cung {cung} — nơi xem {self.cung_kb[cung]['chu'].lower()} — của bạn an tại cung "
                  f"{CAN[p.can]} {CHI[pos]}, thuộc hành {hanh}. Vì cung {rel}. Tổng hợp các sao, cung này {verdict} "
                  f"(điểm {score}/100).", [pos], [], tone)]
        if p.is_than:
            out.append(_p(f"Đây cũng là nơi **Thân cư**. Vì cung Thân là \"phần hậu vận\" của đời người, nên từ khoảng "
                          f"30–35 tuổi trở đi, trọng tâm cuộc sống của bạn dịch chuyển mạnh về {DOMAINS[dom].lower()}; "
                          f"những gì bạn xây dựng ở lĩnh vực này quyết định chất lượng nửa sau cuộc đời.", [pos], [], 0))
        return out

    # ---------------- lớp 2: chính tinh ----------------
    def main_stars(self, pos: int, cung: str, dom: str) -> list[dict]:
        c = self.c
        out = []
        mains = self.mains(pos)
        src = pos
        borrowed = False
        if not mains:
            opp = m12(pos + 6)
            mains = self.mains(opp)
            src = opp
            borrowed = True
            empty_good = [s for s in ("Tuần", "Triệt", "Địa Không", "Thiên Không") if s in self.a.names(pos)]
            txt = (f"Cung {cung} không có chính tinh (**Vô Chính Diệu**), nên phải mượn {_join(mains)} từ cung đối diện "
                   f"({c.palaces[opp].name}). Vì không có \"chủ\" đứng vững, lĩnh vực {DOMAINS[dom].lower()} của bạn "
                   f"dễ thay đổi theo hoàn cảnh và chịu ảnh hưởng nhiều của chuyện {DOMAINS[DOMAIN_OF_CUNG[c.palaces[opp].name]].lower()}; "
                   f"tác dụng của sao mượn chỉ bằng khoảng 2/3 so với khi tọa thủ.")
            if len(empty_good) >= 2:
                txt += (f" Tuy vậy, cung trống lại gặp {_join(empty_good)} — cách \"Vô chính diệu đắc Tam Không\": "
                        f"càng trống càng tốt, bạn linh hoạt và có thể thành công bất ngờ.")
            out.append(_p(txt, [pos, opp], mains, 0))
        if len(mains) == 2 and (key := self.pair_key(*mains)):
            pr = self.pair[key]
            br = ", ".join(f"{s} {BRIGHT_WORD[self.bright(src, s)].split(' (')[0]}" for s in mains if self.bright(src, s))
            out.append(_p(f"Vì cung {cung} có **{mains[0]}** và **{mains[1]}** đồng cung ({pr['ten']}; {br}), "
                          f"nên: {pr['ban_chat']}", [src], mains, 0))
            dom_txt = pr.get(dom)
            if dom_txt:
                out.append(_p(f"Ở lĩnh vực {DOMAINS[dom].lower()}: {dom_txt}", [src], mains, 0))
            else:
                for s in mains:
                    out.append(_p(f"Riêng {s} ở cung này: {self.ct[s].get(dom, self.ct[s]['ban_chat'])}", [src], [s], 0))
        else:
            for s in mains:
                info = self.ct[s]
                b = self.bright(src, s)
                bw = BRIGHT_WORD.get(b, "")
                lead = "mượn" if borrowed else "tọa thủ"
                out.append(_p(f"Vì cung {cung} có **{s}** {bw} {lead} — {info['ban_chat'].rstrip('.')} — nên "
                              f"{_lc(info.get(dom, info['ban_chat']))}", [src], [s],
                              1 if b in GOOD else -1 if b == "H" else 0))
        # độ sáng: diễn đạt theo loại cung
        role = ROLE.get(cung)
        for s in mains:
            b = self.bright(src, s)
            if b not in GOOD and b != "H":
                continue
            tt = [x for x in ("Tuần", "Triệt") if x in self.a.names(src)]
            soften = f" May mắn là có {_join(tt)} đóng tại đây nên phần xấu được giảm nhẹ." if (b == "H" and tt) else ""
            if cung == "Tật Ách":
                txt = (f"Vì {s} {BRIGHT_WORD[b]} ở Tật Ách, nên sức đề kháng khá tốt, có bệnh cũng mau hồi phục."
                       if b in GOOD else
                       f"Vì {s} {BRIGHT_WORD[b]} ở Tật Ách, nên những vấn đề sức khỏe dễ kéo dài — nên phòng hơn chữa.{soften}")
            elif role:
                trait = self.ct[s]["tot"] if b in GOOD else self.ct[s]["xau"]
                txt = (f"Vì {s} {BRIGHT_WORD[b]}, {role} của bạn thường là người: {_lc(trait)}"
                       if b in GOOD else
                       f"Vì {s} {BRIGHT_WORD[b]}, {role} của bạn có thể gặp hoặc mang những hạn chế: {_lc(trait)}{soften}")
            elif b in GOOD:
                txt = f"Vì {s} đang {BRIGHT_WORD[b]}, mặt tốt được phát huy: {_lc(self.ct[s]['tot'])}"
            else:
                txt = f"Tuy nhiên {s} {BRIGHT_WORD[b]}, nên dễ bộc lộ mặt hạn chế: {_lc(self.ct[s]['xau'])}{soften}"
            out.append(_p(txt, [src], [s], 1 if b in GOOD else -1))
        # nét riêng theo từng cung
        out += self.special(pos, cung, mains, src)
        return out

    def special(self, pos: int, cung: str, mains: list[str], src: int) -> list[dict]:
        c, x = self.c, self.ctx
        names = self.a.names(pos)
        out = []
        if cung == "Mệnh" and mains:
            good = sorted({t for s in mains for t in x[s]["tinh_cach"]})
            weak = sorted({t for s in mains for t in x[s]["diem_yeu"]})
            out.append(_p(f"Từ {_join(mains)} ở Mệnh, những nét tính cách nổi bật của bạn: {', '.join(good)}. "
                          f"Điểm cần để ý: {', '.join(weak)}.", [src], mains, 0))
            out.append(_p(f"Mệnh chủ của bạn là **{c.menh_chu}**, Thân chủ là **{c.than_chu}**: tuổi trẻ bạn hành xử "
                          f"theo tinh thần của {c.menh_chu}, càng lớn càng mang màu sắc của {c.than_chu}.", [], [], 0))
        if cung == "Quan Lộc":
            menh_mains = self.mains(c.menh) or self.mains(m12(c.menh + 6))
            jobs = []
            for s in mains + menh_mains:
                for j in x[s]["nghe"]:
                    if j not in jobs:
                        jobs.append(j)
            if jobs:
                out.append(_p(f"Kết hợp chính tinh cung Quan Lộc ({_join(mains)}) và cung Mệnh ({_join(menh_mains)}), "
                              f"các hướng nghề hợp với bạn: {', '.join(jobs[:8])}.", [src, c.menh], mains + menh_mains, 1))
        if cung == "Tài Bạch":
            keep_good = [s for s in ("Lộc Tồn", "Thiên Phủ", "Vũ Khúc", "Thái Âm", "Hóa Lộc") if s in names]
            keep_bad = [s for s in ("Địa Không", "Địa Kiếp", "Phá Quân", "Hóa Kỵ", "Thiên Hư", "Đại Hao", "Tiểu Hao") if s in names]
            if keep_good or keep_bad:
                txt = "Về khả năng giữ tiền: "
                if keep_good:
                    txt += f"vì có {_join(keep_good)} nên bạn có bản năng tích lũy, tiền vào là giữ được. "
                if keep_bad:
                    txt += f"Vì có {_join(keep_bad)} nên tiền dễ hao hụt — nên tách riêng tài khoản tiết kiệm và chi tiêu."
                out.append(_p(txt.strip(), [pos], keep_good + keep_bad, 1 if len(keep_good) > len(keep_bad) else -1))
        if cung == "Phu Thê":
            if mains:
                pf = "; ".join(f"{s}: {x[s]['phoi_ngau']}" for s in mains)
                out.append(_p(f"Hình mẫu người bạn đời theo chính tinh — {pf}.", [src], mains, 0))
            late = [s for s in ("Thất Sát", "Phá Quân", "Tham Lang", "Vũ Khúc", "Cô Thần", "Quả Tú", "Tuần", "Triệt",
                                "Kình Dương", "Đà La", "Hóa Kỵ") if s in names or s in mains]
            early = [s for s in ("Hồng Loan", "Thiên Hỷ", "Đào Hoa", "Hóa Lộc", "Thiên Đồng", "Thái Âm") if s in names or s in mains]
            if len(late) >= 2:
                out.append(_p(f"Vì cung Phu Thê có {_join(late)}, nên tình duyên thường đến muộn hoặc trải qua thử thách trước khi "
                              f"ổn định; kết hôn sau khoảng 28–30 tuổi giúp hôn nhân bền hơn.", [pos], late, -1))
            elif early:
                out.append(_p(f"Vì cung Phu Thê có {_join(early)}, nên duyên đến tương đối sớm và tình cảm có nhiều niềm vui.",
                              [pos], early, 1))
        if cung == "Tật Ách":
            parts = []
            for s in mains:
                parts += x[s]["co_the"]
            for s in ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Thiên Hình", "Thiên Riêu"):
                if s in names:
                    e = self.minor_effect(s, "suc_khoe")
                    if e:
                        parts.append(e)
            if parts:
                out.append(_p(f"Theo các sao ở Tật Ách, những phần nên chăm sóc kỹ: {'; '.join(dict.fromkeys(parts))}. "
                              f"(Mang tính tham khảo — hãy khám sức khỏe định kỳ.)", [pos], mains, 0))
        if cung == "Thiên Di" and "Thiên Mã" in names:
            out.append(_p("Vì Thiên Mã ở Thiên Di, bạn có duyên đi xa: làm ăn nơi khác, công tác, du học hoặc định cư "
                          "đều có thể mang lại cơ hội.", [pos], ["Thiên Mã"], 1))
        if cung == "Phúc Đức" and mains:
            out.append(_p(f"Phúc Đức là \"gốc rễ tinh thần\": vì có {_join(mains)} ở đây, cách bạn tìm niềm vui và sự an "
                          f"yên mang màu sắc của {_join(mains)} — {_lc(self.ct[mains[0]]['tinh_than'])}", [src], mains, 0))
        return out

    # ---------------- lớp 3: phụ tinh & tứ hóa ----------------
    def minors(self, pos: int, cung: str, dom: str) -> list[dict]:
        c = self.c
        names = self.a.names(pos)
        out = []
        for hoa in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"):
            if hoa in names:
                tgt = c.tu_hoa[hoa]["star"]
                eff = self.minor_effect(hoa, dom)
                out.append(_p(f"Vì năm sinh can {c.info()['can_chi']['nam'].split()[0]} khiến **{tgt} hóa {hoa.split()[1]}** "
                              f"tại cung {cung}, nên {eff}.", [pos], [hoa, tgt], -1 if hoa == "Hóa Kỵ" else 1))
        good, bad = [], []
        for s in names:
            if s not in KEY_MINOR:
                continue
            eff = self.minor_effect(s, dom)
            if not eff:
                continue
            nature = "hung" if s in LUC_SAT or s in ("Thiên Hình", "Thiên Khốc", "Thiên Hư", "Cô Thần", "Quả Tú",
                                                      "Kiếp Sát", "Phá Toái", "Tang Môn", "Bạch Hổ", "Thiên Không",
                                                      "Lưu Hà", "Thiên Riêu") else "cat"
            b = self.bright(pos, s)
            note = ""
            if nature == "hung" and b in GOOD:
                note = " (sao đang đắc địa nên phần hung giảm, thậm chí thành động lực)"
            elif nature == "hung" and b == "H":
                note = " (sao hãm địa nên cần đặc biệt lưu ý)"
            (bad if nature == "hung" else good).append((s, self.minor_sentence(s, dom, note)))
        if good:
            txt = " ".join(e for _, e in good)
            out.append(_p(f"Các sao hỗ trợ trong cung: {txt}", [pos], [s for s, _ in good], 1))
        if bad:
            txt = " ".join(e for _, e in bad)
            out.append(_p(f"Các sao thử thách trong cung: {txt}", [pos], [s for s, _ in bad], -1))
        ring = [s for s in names if s in ("Tràng Sinh", "Đế Vượng", "Lâm Quan", "Tuyệt", "Tử", "Bệnh", "Mộ")]
        for s in ring:
            meaning = {"Tràng Sinh": "sinh khí dồi dào, lĩnh vực này phát triển bền bỉ",
                       "Đế Vượng": "khí thế đang ở đỉnh cao, lĩnh vực này mạnh mẽ",
                       "Lâm Quan": "đang trên đà đi lên, hợp phát triển",
                       "Tuyệt": "sinh khí yếu, có giai đoạn bế tắc cần đổi hướng",
                       "Tử": "sinh khí suy, nên giữ gìn hơn là mở rộng",
                       "Bệnh": "sức bật hạn chế, cần bồi dưỡng thêm",
                       "Mộ": "tích tụ, cất giữ — hợp tích lũy lâu dài"}[s]
            out.append(_p(f"Vòng Tràng Sinh đến **{s}** tại cung này: {meaning}.", [pos], [s],
                          1 if s in ("Tràng Sinh", "Đế Vượng", "Lâm Quan") else -1 if s in ("Tuyệt", "Tử", "Bệnh") else 0))
        return out

    # ---------------- lớp 4: tam phương tứ chính ----------------
    def surroundings(self, pos: int, cung: str, dom: str) -> list[dict]:
        c = self.c
        out = []
        tp = [m12(pos + 4), m12(pos + 8)]
        opp = m12(pos + 6)
        desc = [f"cung {c.palaces[p].name} ({self.star_desc(p)})" for p in tp]
        out.append(_p(f"Cung {cung} không đứng một mình: nó được {desc[0]} và {desc[1]} hợp chiếu (tam hợp), "
                      f"đồng thời bị cung {c.palaces[opp].name} ({self.star_desc(opp)}) xung chiếu từ phía đối diện.",
                      [pos] + tp + [opp], [], 0))
        cat = self.a.in_group(tp + [opp], LUC_CAT)
        sat = self.a.in_group(tp + [opp], LUC_SAT)
        if len(cat) >= 2 and len(cat) > len(sat):
            out.append(_p(f"Vì các cung chiếu về mang nhiều cát tinh ({_join(cat)}), nên lĩnh vực {DOMAINS[dom].lower()} "
                          f"có hậu thuẫn tốt: gặp khó thường có người giúp, cơ hội đến từ nhiều phía.",
                          tp + [opp], cat, 1))
        elif len(sat) >= 2:
            out.append(_p(f"Vì các cung chiếu về mang nhiều sát tinh ({_join(sat)}), nên lĩnh vực {DOMAINS[dom].lower()} "
                          f"hay chịu áp lực từ bên ngoài; thành quả đến nhờ bản lĩnh và sự kiên trì.",
                          tp + [opp], sat, -1))
        for hoa in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"):
            hp = c.tu_hoa[hoa]["pos"]
            if hp in tp + [opp]:
                src = c.palaces[hp].name
                if hoa == "Hóa Kỵ":
                    txt = (f"Hóa Kỵ ({c.tu_hoa[hoa]['star']}) từ cung {src} chiếu về, nên những vướng mắc ở chuyện "
                           f"{DOMAINS[DOMAIN_OF_CUNG[src]].lower()} có thể kéo theo ảnh hưởng tới {DOMAINS[dom].lower()}.")
                elif DOMAIN_OF_CUNG[src] == dom:
                    txt = (f"{hoa} ({c.tu_hoa[hoa]['star']}) từ cung {src} chiếu về, nên chuyện "
                           f"{DOMAINS[dom].lower()} được củng cố thêm từ nhiều phía.")
                else:
                    txt = (f"{hoa} ({c.tu_hoa[hoa]['star']}) từ cung {src} chiếu về, nên thuận lợi ở chuyện "
                           f"{DOMAINS[DOMAIN_OF_CUNG[src]].lower()} sẽ hỗ trợ cho {DOMAINS[dom].lower()}.")
                out.append(_p(txt, [hp, pos], [hoa], -1 if hoa == "Hóa Kỵ" else 1))
        for e in self.a._giap(pos):
            out.append(_p(f"Hai cung bên cạnh tạo thế **{e.text.split(' — ')[0]}**, nên {e.text.split(' — ')[1]}.",
                          e.positions, e.stars, e.polarity))
        return out

    # ---------------- lớp 5: thời điểm ----------------
    def timing(self, pos: int, cung: str, dom: str, cur_year: int) -> list[dict]:
        c = self.c
        out = []
        names = self.a.names(pos)
        if "Triệt" in names:
            out.append(_p(f"**Triệt** đóng tại cung {cung}: Triệt chặn mạnh ở tiền vận, nên trước khoảng 30 tuổi chuyện "
                          f"{DOMAINS[dom].lower()} hay bị cản trở, chậm trễ hoặc phải làm lại; càng về sau càng thông thoáng.",
                          [pos], ["Triệt"], 0))
        if "Tuần" in names:
            out.append(_p(f"**Tuần** án ngữ tại cung {cung}: ảnh hưởng chủ yếu từ sau 30 tuổi, làm giảm cả tốt lẫn xấu — "
                          f"sao tốt bớt rực rỡ, sao xấu bớt hung.", [pos], ["Tuần"], 0))
        p = c.palaces[pos]
        a0, a1 = p.dai_van_start, p.dai_van_start + 9
        y0 = c.lunar_year + a0 - 1
        status = ("bạn đang ở trong giai đoạn này" if y0 <= cur_year <= y0 + 9 else
                  "giai đoạn này đã qua" if y0 + 9 < cur_year else "giai đoạn này sắp tới")
        if a0 <= 100:
            out.append(_p(f"Đại vận đi qua cung {cung} từ {a0} đến {a1} tuổi (khoảng năm {y0}–{y0 + 9}) — {status}. "
                          f"Trong 10 năm đó, chuyện {DOMAINS[dom].lower()} trở thành chủ đề nổi bật của đời bạn.",
                          [pos], [], 0))
        years = [y for y in range(cur_year, cur_year + 13) if (y + 8) % 12 == pos][:1]
        if years:
            out.append(_p(f"Năm {years[0]} (năm {CHI[pos]}), Thái Tuế đóng tại đây nên lĩnh vực này được \"đánh thức\" — "
                          f"các sự kiện liên quan dễ xảy ra trong năm đó.", [pos], [], 0))
        return out

    # ---------------- lớp 6: lời khuyên ----------------
    def advice(self, pos: int, cung: str, dom: str, score: int, mains: list[str]) -> list[dict]:
        names = self.a.names(pos)
        tips = []
        for s, t in ADVICE.items():
            if s in names:
                tips.append(f"vì có {s}, hãy {t}")
        if cung in ("Mệnh", "Quan Lộc") and mains:
            tips.append(_lc(self.ctx[mains[0]]["loi_khuyen"]).rstrip("."))
        if score >= 62:
            tips.insert(0, "đây là thế mạnh — hãy chủ động đầu tư thời gian, công sức vào lĩnh vực này")
        elif score < 45:
            tips.insert(0, "đây là lĩnh vực cần chăm chút — chuẩn bị kỹ, đừng chủ quan")
        if not tips:
            return []
        return [_p("Lời khuyên: " + "; ".join(tips) + ".", [pos], [], 0)]

    # ---------------- tổng hợp ----------------
    def palace(self, pos: int, score: int, cur_year: int) -> dict:
        cung = self.c.palaces[pos].name
        dom = DOMAIN_OF_CUNG[cung]
        mains = self.mains(pos) or self.mains(m12(pos + 6))
        sections = [
            ("tong_quan", "Tổng quan", self.overview(pos, cung, dom, score)),
            ("chinh_tinh", "Chính tinh — gốc rễ của cung", self.main_stars(pos, cung, dom)),
            ("to_hop", "Luận sâu theo tổ hợp sao", self.combo.palace(pos, cung)),
            ("boi_canh", "Theo hoàn cảnh của bạn", context_paragraphs(self.c, self.user_ctx, cung, cur_year)),
            ("phu_tinh", "Phụ tinh & Tứ Hóa", self.minors(pos, cung, dom)),
            ("tam_phuong", "Tam phương tứ chính", self.surroundings(pos, cung, dom)),
            ("thoi_diem", "Thời điểm ứng nghiệm", self.timing(pos, cung, dom, cur_year)),
            ("loi_khuyen", "Lời khuyên", self.advice(pos, cung, dom, score, mains)),
        ]
        for k, _, ps in sections:
            for i, p in enumerate(ps):
                p.setdefault("src", f"{k}:{i}")
        return {"cung": cung, "pos": pos,
                "sections": [{"key": k, "title": t, "paragraphs": ps} for k, t, ps in sections if ps]}

    def dai_van_story(self, cur_year: int) -> list[dict]:
        c = self.c
        out = []
        for i in range(12):
            pos = m12(c.menh + c.dir * i)
            p = c.palaces[pos]
            if p.dai_van_start > 95:
                break
            mains = self.mains(pos)
            borrowed = not mains
            if borrowed:
                mains = self.mains(m12(pos + 6))
            score = self.a.score(pos)
            dom = DOMAIN_OF_CUNG[p.name]
            y0 = c.lunar_year + p.dai_van_start - 1
            mood = ("giai đoạn thuận lợi, nên mạnh dạn phát triển" if score >= 60 else
                    "giai đoạn ổn định, tiến chậm mà chắc" if score >= 45 else
                    "giai đoạn thử thách, nên giữ vững và tích lũy kinh nghiệm")
            star_txt = _join(mains) + (" (mượn cung đối)" if borrowed else "")
            first = mains[0] if mains else None
            flavor = _lc(self.ct[first].get(dom, self.ct[first]["ban_chat"])) if first else ""
            hoa = [h for h in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ") if h in self.a.names(pos)]
            sat = [s for s in self.a.names(pos) if s in LUC_SAT]
            cat = [s for s in self.a.names(pos) if s in LUC_CAT]
            extra = []
            if hoa:
                extra.append(f"có {_join(hoa)} nên {'nhiều vướng bận cần kiên nhẫn' if 'Hóa Kỵ' in hoa else 'gặp cơ hội tốt'}")
            if cat:
                extra.append(f"được {_join(cat)} trợ giúp")
            if sat:
                extra.append(f"gặp {_join(sat)} nên có biến động, cần cẩn trọng")
            text = (f"Đại vận qua cung **{p.name}** có {star_txt}: chủ đề chính là {DOMAINS[dom].lower()}. "
                    f"{flavor[:1].upper() + flavor[1:] if flavor else ''} "
                    f"{'Trong giai đoạn này bạn ' + '; '.join(extra) + '.' if extra else ''} Nhìn chung là {mood}.")
            out.append({"from": p.dai_van_start, "to": p.dai_van_start + 9, "year_from": y0, "year_to": y0 + 9,
                        "cung": p.name, "pos": pos, "score": score,
                        "current": y0 <= cur_year <= y0 + 9, "text": " ".join(text.split()),
                        "basis": {"positions": [pos], "stars": mains}})
        return out

    def year_story(self, fc: dict) -> list[dict]:
        """Diễn giải vận năm từ kết quả forecast.year_forecast."""
        c = self.c
        out = []
        tt = fc["thai_tue_pos"]
        out.append(_p(f"Năm {fc['year']} ({fc['can_chi']}), Thái Tuế đóng tại cung **{c.palaces[tt].name}** "
                      f"({self.star_desc(tt)}), nên chủ đề nổi bật của năm là "
                      f"{DOMAINS[DOMAIN_OF_CUNG[c.palaces[tt].name]].lower()}. Bạn đang ở đại vận cung "
                      f"**{fc['dai_van_cung']}**, tiểu vận tại cung **{fc['tieu_van_cung']}**.",
                      [tt, fc["tieu_van_pos"]] + ([fc["dai_van_pos"]] if fc["dai_van_pos"] is not None else []), [], 0))
        for s in fc["luu_stars"]:
            if s["base"] not in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"):
                continue
            cung = c.palaces[s["pos"]].name
            dom = DOMAIN_OF_CUNG[cung]
            m = self.minor.get(s["base"], {})
            eff = (f"trong năm này {m[dom]}" if m.get(dom) else
                   f"năm nay chuyện {DOMAINS[dom].lower()} mang dấu ấn {m.get('chung', '')}")
            out.append(_p(f"Vì Can năm {fc['can_chi'].split()[0]} khiến **{s.get('target')} hóa {s['base'].split()[1]}** "
                          f"rơi vào cung {cung} của bạn, nên {eff}.", [s["pos"]], [s.get("target", "")],
                          -1 if s["base"] == "Hóa Kỵ" else 1))
        for name, label in (("Lộc Tồn", "có lộc, thu nhập ổn định hơn ở"), ("Thiên Mã", "có sự di chuyển, thay đổi ở"),
                            ("Kình Dương", "dễ có cạnh tranh, va chạm ở"), ("Đà La", "dễ chậm trễ, dây dưa ở")):
            s = next((x for x in fc["luu_stars"] if x["base"] == name), None)
            if s:
                cung = c.palaces[s["pos"]].name
                out.append(_p(f"Lưu {name} vào cung {cung}: năm nay {label} chuyện {DOMAINS[DOMAIN_OF_CUNG[cung]].lower()}.",
                              [s["pos"]], [], -1 if name in ("Kình Dương", "Đà La") else 1))
        return out


def detailed_reading(chart: Chart, cur_year: int, context: Context | None = None) -> dict:
    n = Narrator(chart, context)
    a = n.a
    palaces = [n.palace(m12(chart.menh + i), a.score(m12(chart.menh + i)), cur_year) for i in range(12)]
    scores = {chart.palaces[p["pos"]].name: a.score(p["pos"]) for p in palaces}
    return {"palaces": palaces, "dai_van": n.dai_van_story(cur_year),
            "personal": personal_summary(chart, n.user_ctx, cur_year, scores)}
