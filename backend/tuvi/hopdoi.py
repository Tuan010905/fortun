"""Xem hợp đôi: tuổi (can, chi, nạp âm) + đối chiếu hai lá số Tử Vi.

Các lớp phân tích:
  1. Thiên can: ngũ hợp / tương xung
  2. Địa chi: tam hợp, lục hợp / lục xung, lục hại
  3. Ngũ hành bản mệnh (nạp âm): tương sinh / tương khắc
  4. Mệnh người này rơi vào cung nào trên lá số người kia
  5. Chính tinh Mệnh của người này so với cung Phu Thê (hoặc Nô Bộc/Quan Lộc khi hợp tác) của người kia
  6. Tứ Hóa giao thoa: Hóa Lộc / Hóa Kỵ theo can năm sinh người này rơi vào cung nào của người kia
  7. Năm thuận cho cả hai (điểm vận năm theo lĩnh vực liên quan)
"""
from __future__ import annotations

from .chart import Chart
from .constants import CAN, CHI, KHAC, SINH, tam_hop_group
from .forecast import year_forecast
from .interpret import kb
from .saohan import year_flags
from .schools import HOA_NAMES
from .stars import CHINH_TINH
from .vannam import ten_thang
from .vanthang import van_thang

NGU_HOP = {frozenset(p) for p in [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]}
CAN_XUNG = {frozenset(p) for p in [(0, 6), (1, 7), (2, 8), (3, 9)]}
LUC_HOP = {frozenset(p) for p in [(0, 1), (2, 11), (3, 10), (4, 9), (5, 8), (6, 7)]}
LUC_HAI = {frozenset(p) for p in [(0, 7), (1, 6), (2, 5), (3, 4), (8, 11), (9, 10)]}

STAR_GROUP = {
    "Tử Vi": "tpvt", "Thiên Phủ": "tpvt", "Vũ Khúc": "tpvt", "Thiên Tướng": "tpvt",
    "Thất Sát": "spt", "Phá Quân": "spt", "Tham Lang": "spt", "Liêm Trinh": "spt",
    "Thiên Cơ": "cndl", "Thái Âm": "cndl", "Thiên Đồng": "cndl", "Thiên Lương": "cndl",
    "Cự Môn": "cn", "Thái Dương": "cn",
}
GROUP_NAME = {"tpvt": "nhóm Tử Phủ Vũ Tướng (ổn định, tổ chức)", "spt": "nhóm Sát Phá Tham (năng động, thay đổi)",
              "cndl": "nhóm Cơ Nguyệt Đồng Lương (ôn hòa, trí tuệ)", "cn": "nhóm Cự Nhật (ngôn luận, nhiệt huyết)"}
GROUP_PAIR = {  # nhóm nào bổ trợ cho nhóm nào
    frozenset(["tpvt", "cndl"]): (1, "người giữ khuôn khổ đi cùng người mềm mỏng, hợp chia vai một người quyết, một người lo chi tiết"),
    frozenset(["tpvt", "spt"]): (0, "một người giữ ổn định, một người thích phá cách, nên việc lớn phải chốt trước chịu mất tối đa bao nhiêu"),
    frozenset(["spt", "cndl"]): (0, "người quyết liệt gặp người ôn hòa, nên người ôn hòa cần nói ra khi thấy nhanh quá"),
    frozenset(["cn", "cndl"]): (1, "người giỏi nói gặp người biết nghe, chuyện trò thuận"),
    frozenset(["cn", "tpvt"]): (0, "người thẳng gặp người nguyên tắc, nên góp ý phải nói riêng"),
    frozenset(["cn", "spt"]): (-1, "hai cá tính mạnh, dễ tranh luận, nên đặt luật không cắt lời nhau"),
}

KINDS = {
    "tinh_cam": {"label": "Vợ chồng / người yêu", "target": "Phu Thê", "domain": "tinh_cam"},
    "lam_an": {"label": "Hợp tác làm ăn", "target": "Nô Bộc", "domain": "tai_chinh"},
}


def _p(text: str, tone: int, basis: str = "", muc: int = 0) -> dict:
    """muc: sức nặng, để chọn ra điều nên giữ và nên dựa vào nhiều nhất."""
    return {"text": text, "tone": tone, "basis": basis, "muc": muc}


def _mains(c: Chart, pos: int) -> list[str]:
    m = [s.name for s in c.palaces[pos].stars if s.name in CHINH_TINH]
    return m or [s.name for s in c.palaces[(pos + 6) % 12].stars if s.name in CHINH_TINH]


class Compat:
    def __init__(self, a: Chart, b: Chart, kind: str = "tinh_cam"):
        self.a, self.b, self.kind, self.v = a, b, KINDS[kind], int(kind == "lam_an")
        self.trong = ("Mệnh", "Tài Bạch", "Quan Lộc", "Nô Bộc") if self.v else ("Mệnh", "Phu Thê", "Phúc Đức", "Tài Bạch")
        self.na = a.inp.name or "Người A"
        self.nb = b.inp.name or "Người B"

    # ---------- tuổi ----------
    def tuoi(self) -> tuple[list[dict], float]:
        a, b = self.a, self.b
        out, pts = [], 0.0
        ca, cb = a.year_can, b.year_can
        za, zb = a.year_chi, b.year_chi
        ya, yb = f"{CAN[ca]} {CHI[za]}", f"{CAN[cb]} {CHI[zb]}"
        if frozenset([ca, cb]) in NGU_HOP:
            out.append(_p(f"Vì can {CAN[ca]} và can {CAN[cb]} thuộc **Thiên can ngũ hợp**, nên hai người dễ hiểu ý nhau, "
                          f"hợp bàn việc dài hạn.", 1, f"Tuổi {ya} – {yb}"))
            pts += 10
        elif frozenset([ca, cb]) in CAN_XUNG:
            out.append(_p(f"Vì can {CAN[ca]} và can {CAN[cb]} **tương xung**, nên hay nghĩ ngược nhau ở việc lớn. "
                          f"Mỗi người viết ý mình ra giấy rồi mới bàn.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 8
        if za == zb:
            out.append(_p(f"Hai người cùng tuổi {CHI[za]}: dễ đồng cảm mà cũng dễ cùng bướng. Đang cãi thì ai bình tĩnh trước nói trước.", 0,
                          f"Tuổi {ya} – {yb}"))
            pts += 2
        elif tam_hop_group(za) == tam_hop_group(zb):
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} nằm trong cùng một bộ **Tam hợp**, nên hay cùng muốn một hướng, "
                          f"hợp làm chung việc lâu dài.", 1, f"Tuổi {ya} – {yb}"))
            pts += 12
        elif frozenset([za, zb]) in LUC_HOP:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} là **Lục hợp**, nên gắn bó và hay đỡ nhau.", 1,
                          f"Tuổi {ya} – {yb}"))
            pts += 10
        elif (za - zb) % 12 == 6:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} **Lục xung**, nên dễ va chạm chuyện hằng ngày. Chia rõ ai lo việc gì; "
                          f"đang cãi thì nghỉ ba mươi phút rồi nói tiếp.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 12
        elif frozenset([za, zb]) in LUC_HAI:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} phạm **Lục hại**, nên dễ giận ngầm. Mỗi tuần hỏi nhau một lần "
                          f"có gì chưa vừa lòng.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 8
        ha, hb = a.ban_menh[1], b.ban_menh[1]
        ma, mb = a.ban_menh[0], b.ban_menh[0]
        if ha == hb:
            out.append(_p(f"Bản mệnh cùng hành {ha} ({ma} – {mb}), theo sách là bình hòa, ít khắc nhau.", 1, "Ngũ hành nạp âm"))
            pts += 5
        elif SINH[ha] == hb or SINH[hb] == ha:
            giver, taker = (self.na, self.nb) if SINH[ha] == hb else (self.nb, self.na)
            out.append(_p(f"Vì bản mệnh {ma} ({ha}) và {mb} ({hb}) **tương sinh**, nên {giver} hay là người cho nhiều hơn, "
                          f"{taker} được đỡ nhiều hơn.", 1, "Ngũ hành nạp âm"))
            pts += 10
        elif KHAC[ha] == hb or KHAC[hb] == ha:
            strong, weak = (self.na, self.nb) if KHAC[ha] == hb else (self.nb, self.na)
            out.append(_p(f"Vì bản mệnh {ma} ({ha}) và {mb} ({hb}) **tương khắc**, nên {strong} dễ lấn át {weak}. "
                          f"Việc chung thì để {weak} nói ý trước.", -1, "Ngũ hành nạp âm"))
            pts -= 8
        return out, pts

    # ---------- đối chiếu lá số ----------
    def _kn(self, nhom: str, cung: str, nx: str, ny: str) -> str:
        """Câu đời thường cho một cung, đúng kiểu xem (tình cảm hay làm ăn)."""
        return kb()["hop_doi"][nhom][cung][self.v].format(x=nx, y=ny)

    def landing(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        """Mệnh của x rơi vào cung nào trên lá số y."""
        cung = y.palaces[x.menh].name
        pts, y_nghia = kb()["hop_doi"]["vi_tri"][cung][self.v]
        return [_p(f"Mệnh của {nx} rơi vào **cung {cung}** trên lá số của {ny}: {y_nghia.format(x=nx, y=ny)}.",
                   1 if pts > 2 else -1 if pts < 0 else 0, f"Mệnh {nx} tại {CHI[x.menh]}, là cung {cung} của {ny}")], pts

    def star_fit(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        target = self.kind["target"]
        mx = _mains(x, x.menh)
        my = _mains(y, y.pos_of_cung(target))
        out, pts = [], 0.0
        common = set(mx) & set(my)
        if common:
            out.append(_p(f"Chính tinh Mệnh của {nx} ({', '.join(mx)}) trùng với sao ở cung {target} của {ny} "
                          f"({', '.join(my)}): {nx} đúng kiểu người mà lá số {ny} mô tả.", 1,
                          f"Mệnh {nx} – {target} {ny}"))
            return out, 12
        gx, gy = ([*dict.fromkeys(STAR_GROUP[s] for s in ds)] for ds in (mx, my))      # giữ thứ tự: cùng một cặp luôn ra cùng một kết quả
        chung = [g for g in gx if g in gy]
        if chung:
            g = chung[0]
            out.append(_p(f"Mệnh {nx} ({', '.join(mx)}) và cung {target} của {ny} ({', '.join(my)}) cùng thuộc "
                          f"{GROUP_NAME[g]}, nên {nx} khá gần với kiểu người {ny} hợp.", 1,
                          f"Mệnh {nx} – {target} {ny}"))
            pts += 7
        elif gx and gy:
            tone, txt = GROUP_PAIR.get(frozenset([gx[0], gy[0]]), (0, "hai kiểu tính cách khác nhau"))
            out.append(_p(f"Mệnh {nx} thuộc {GROUP_NAME[gx[0]]}, còn cung {target} của {ny} thuộc "
                          f"{GROUP_NAME[gy[0]]}: {txt}.", tone, f"Mệnh {nx} – {target} {ny}"))
            pts += 4 * tone
        return out, pts

    def hoa_cross(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        """Tứ Hóa theo can năm sinh của x rơi vào cung nào của y."""
        out, pts = [], 0.0
        tu_hoa = x.school["tu_hoa"][x.year_can]
        for hoa, star in zip(HOA_NAMES, tu_hoa):
            pos = y.star_pos.get(star)
            if hoa == "Hóa Khoa" or pos is None:
                continue
            cung = y.palaces[pos].name
            can_cu = f"Can {CAN[x.year_can]} của {nx} làm {star} {hoa.replace('Hóa', 'hóa')}, sao này ở cung {cung} của {ny}"
            if hoa == "Hóa Lộc":
                nang = 8 if cung in self.trong else 5
                out.append(_p(self._kn("loc", cung, nx, ny), 1, can_cu, nang))
                pts += nang
            elif hoa == "Hóa Quyền":
                out.append(_p(f"{nx} hay quyết thay {ny} ở chuyện {self._kn('quyen', cung, nx, ny)}. Nên để {nx} đề xuất, {ny} chốt.", 0, can_cu))
            else:
                nang = 8 if cung in self.trong else 4
                out.append(_p(self._kn("ky", cung, nx, ny), -1, can_cu, nang))
                pts -= nang
        return out, pts

    def good_years(self, start_year: int, n: int = 6) -> list[dict]:
        """Mức chung nghiêng về người thấp hơn: một người 85, một người 35 thì không gọi là năm thuận cho cả hai."""
        dom = self.kind["domain"]
        out = []
        for y in range(start_year, start_year + n):
            fa = year_forecast(self.a, y)["domains"][dom]["score"]
            fb = year_forecast(self.b, y)["domains"][dom]["score"]
            out.append({"year": y, "a": fa, "b": fb, "both": round((fa + fb + min(fa, fb)) / 3)})
        return out

    def run(self, start_year: int) -> dict:
        sections = []
        total = 50.0

        def add(key, title, parts):
            nonlocal total
            paras = []
            for ps, pts in parts:
                paras += ps
                total += pts
            if paras:
                sections.append({"key": key, "title": title, "paragraphs": paras})

        add("tuoi", "Tuổi và ngũ hành bản mệnh", [self.tuoi()])
        add("vi_tri", "Vị trí Mệnh trên lá số của nhau", [self.landing(self.a, self.b, self.na, self.nb),
                                                        self.landing(self.b, self.a, self.nb, self.na)])
        add("tinh_cach", "Có đúng kiểu người của nhau không?",
            [self.star_fit(self.a, self.b, self.na, self.nb), self.star_fit(self.b, self.a, self.nb, self.na)])
        add("tu_hoa", "Ai giúp ai, ai dễ làm ai mệt",
            [self.hoa_cross(self.a, self.b, self.na, self.nb), self.hoa_cross(self.b, self.a, self.nb, self.na)])
        score = int(max(5, min(97, round(total))))
        years = self.good_years(start_year)
        label = ("Rất hợp" if score >= 75 else "Hợp" if score >= 60 else "Trung bình" if score >= 45 else "Nhiều chỗ phải giữ")
        ds = [p for s in sections for p in s["paragraphs"]]
        pos, neg = [p for p in ds if p["tone"] > 0], [p for p in ds if p["tone"] < 0]
        advice = [f"{dau}: {p['text'][0].lower() if p['text'].split()[0] not in (self.na, self.nb) else p['text'][0]}{p['text'][1:]}"
                  for dau, nhom in (("Giữ trước nhất", neg), ("Dựa vào nhiều nhất", pos))
                  if (p := max((q for q in nhom if q["muc"]), key=lambda q: q["muc"], default=None))]
        return {
            "kind": self.kind["label"], "a": {"name": self.na, "tuoi": f"{CAN[self.a.year_can]} {CHI[self.a.year_chi]}",
                                              "menh": self.a.ban_menh[0]},
            "b": {"name": self.nb, "tuoi": f"{CAN[self.b.year_can]} {CHI[self.b.year_chi]}", "menh": self.b.ban_menh[0]},
            "score": score, "label": label,
            "sections": [{**s, "paragraphs": [{k: v for k, v in p.items() if k != "muc"} for p in s["paragraphs"]]} for s in sections],
            "summary": {"good": len(pos), "bad": len(neg)},
            "years": years, "mang": "tình cảm" if self.kind["domain"] == "tinh_cam" else "tiền bạc", "advice": advice + self.nam_tot(years),
            "note": "Điểm hợp đôi là quy ước của ForTun, chỉ để tham khảo. Đừng dựa vào nó để quyết cưới, chia tay hay góp vốn.",
        }

    def nam_tot(self, years: list[dict]) -> list[str]:
        """Năm và tháng thuận nhất cho cả hai; định cưới thì nói luôn Kim Lâu của cô dâu trong năm ấy."""
        b = max(years, key=lambda y: y["both"])
        nam, dom = b["year"], self.kind["domain"]
        khoa = "tinh_cam" if dom == "tinh_cam" else "tien"
        hai = [van_thang(c, nam)["months"] for c in (self.a, self.b)]
        diem = [sum(g["score"] for m in cap for g in m["mang"] if g["key"] == khoa) for cap in zip(*hai)]
        xep = sorted(range(len(diem)), key=lambda i: -diem[i])[:2]
        hop = "bàn chuyện lớn như cưới, mua nhà chung, chuyển chỗ ở" if dom == "tinh_cam" else "mở rộng việc chung hoặc ký thỏa thuận dài hạn"
        diem_nam = f"{self.na} {b['a']} điểm, {self.nb} {b['b']} điểm"
        dau = (f"Trong {len(years)} năm tới, năm thuận nhất cho cả hai là {nam} ({diem_nam}), hợp {hop}." if b["both"] >= 55 and min(b["a"], b["b"]) >= 45
               else f"Trong {len(years)} năm tới chưa năm nào thuận rõ cho cả hai, đỡ nhất là {nam} ({diem_nam}). Việc lớn nên chọn ngày kỹ ở mục Chọn ngày.")
        out = [dau + f" Tháng thuận nhất trong năm đó: {ten_thang([hai[0][i] for i in sorted(xep)])}."]
        nu = next((c for c in (self.a, self.b) if not c.is_male), None)
        if dom == "tinh_cam" and nu is not None and self.a.is_male != self.b.is_male:
            f = year_flags(nu, nam)
            out.append(f"Định cưới thì dân gian xét tuổi cô dâu: năm {nam} {nu.inp.name or 'người nữ'} {f['tuoi']} tuổi, "
                       + (f"phạm {f['kim_lau']}, nhiều nhà sẽ tránh." if f["kim_lau"] else "không phạm Kim Lâu."))
        return out


def compatibility(a: Chart, b: Chart, kind: str, start_year: int) -> dict:
    return Compat(a, b, kind).run(start_year)
