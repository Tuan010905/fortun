"""Phân tích lá số theo luật: tam phương tứ chính, giáp cung, Tuần/Triệt, cách cục, điểm số.

Mọi kết luận đều kèm `evidence` (căn cứ): sao nào, ở cung nào — để giao diện tô sáng và
để AI chỉ diễn đạt những gì có căn cứ.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .chart import Chart
from .constants import CHI, CUNG, m12
from .stars import BRIGHT_FACTOR, CHINH_TINH, STAR_INFO

LUC_CAT = ["Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật", "Thiên Khôi", "Thiên Việt"]
LUC_SAT = ["Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp"]
GOOD_BRIGHT = {"M", "V", "Đ"}

# Lĩnh vực của từng cung chức năng
DOMAIN_OF_CUNG = {
    "Mệnh": "ban_than", "Phụ Mẫu": "gia_dinh", "Phúc Đức": "tinh_than", "Điền Trạch": "tai_san",
    "Quan Lộc": "su_nghiep", "Nô Bộc": "quan_he", "Thiên Di": "quan_he", "Tật Ách": "suc_khoe",
    "Tài Bạch": "tai_chinh", "Tử Tức": "gia_dinh", "Phu Thê": "tinh_cam", "Huynh Đệ": "gia_dinh",
}
DOMAINS = {
    "ban_than": "Bản thân", "su_nghiep": "Công danh", "tai_chinh": "Tài lộc", "tinh_cam": "Tình duyên",
    "suc_khoe": "Sức khỏe", "gia_dinh": "Cha mẹ, anh em, con cái", "quan_he": "Bạn bè, đi xa",
    "tinh_than": "Tinh thần, dòng họ", "tai_san": "Nhà cửa, tài sản",
}


@dataclass
class Evidence:
    text: str
    stars: list[str]
    positions: list[int]
    polarity: int  # +1 tốt, -1 xấu, 0 trung tính
    weight: float = 1.0

    def to_dict(self):
        return {"text": self.text, "stars": self.stars, "positions": self.positions,
                "polarity": self.polarity, "weight": round(self.weight, 2)}


@dataclass
class PalaceAnalysis:
    pos: int
    name: str
    main_stars: list[dict]
    borrowed: bool
    tam_phuong: list[int]
    score: int
    evidence: list[Evidence] = field(default_factory=list)
    patterns: list[dict] = field(default_factory=list)

    def to_dict(self):
        return {"pos": self.pos, "name": self.name, "chi": CHI[self.pos], "main_stars": self.main_stars,
                "borrowed": self.borrowed, "tam_phuong": self.tam_phuong, "score": self.score,
                "domain": DOMAIN_OF_CUNG[self.name],
                "evidence": [e.to_dict() for e in self.evidence], "patterns": self.patterns}


def tam_phuong(pos: int) -> list[int]:
    """Cung bản, tam hợp (±4), xung chiếu (+6)."""
    return [m12(pos), m12(pos + 4), m12(pos + 8), m12(pos + 6)]


class Analyzer:
    def __init__(self, chart: Chart, overlay: dict[int, list[str]] | None = None):
        """overlay: sao lưu đặt thêm theo vị trí (vd. lưu niên) để tính điểm vận hạn."""
        self.c = chart
        self.overlay = overlay or {}

    # -------- tiện ích --------
    def names(self, pos: int) -> list[str]:
        return [s.name for s in self.c.palaces[m12(pos)].stars] + self.overlay.get(m12(pos), [])

    def has(self, pos: int, star: str) -> bool:
        return star in self.names(pos)

    def where(self, star: str) -> int | None:
        return self.c.star_pos.get(star)

    def in_group(self, positions: list[int], stars: list[str]) -> list[str]:
        found = []
        for p in positions:
            found += [s for s in self.names(p) if s in stars]
        return found

    def bright(self, pos: int, star: str) -> str | None:
        st = self.c.palaces[m12(pos)].get(star)
        return st.bright if st else None

    def main_stars(self, pos: int) -> list[str]:
        return [s for s in self.names(pos) if s in CHINH_TINH]

    def tuan_triet(self, pos: int) -> list[str]:
        r = []
        if pos in self.c.tuan:
            r.append("Tuần")
        if pos in self.c.triet:
            r.append("Triệt")
        return r

    # -------- điểm số --------
    def _star_value(self, pos: int, star: str) -> float:
        info = STAR_INFO.get(star.split(".", 1)[-1])
        if not info:
            return 0.0
        w = info[3]
        b = self.bright(pos, star)
        if b and w > 0:
            w *= BRIGHT_FACTOR[b]
        elif b and w < 0 and b in GOOD_BRIGHT:
            w *= 0.5  # sát tinh đắc địa bớt hung
        return w

    def raw_score(self, pos: int) -> float:
        pos = m12(pos)
        total = 0.0
        for star in self.names(pos):
            total += self._star_value(pos, star)
        for p, k in [(pos + 4, 0.45), (pos + 8, 0.45), (pos + 6, 0.6)]:
            for star in self.names(p):
                total += self._star_value(m12(p), star) * k
        tt = self.tuan_triet(pos)
        if tt:
            total *= 0.75
        return total

    # (trung bình, độ lệch chuẩn) của điểm thô, đo trên 400 lá số ngẫu nhiên × 12 cung
    CALIBRATION = {"natal": (11.2, 5.2), "year": (12.8, 5.9), "month": (14.3, 6.6), "day": (15.4, 7.2), "hour": (16.5, 6.9)}

    def _level(self) -> str:
        names = [n for v in self.overlay.values() for n in v]
        if any(n.startswith("N.") for n in names):
            return "month"
        if names:
            return "year"
        return "natal"

    @classmethod
    def quy_diem(cls, raw: float, level: str) -> int:
        """Quy về thang 0..100: 50 là trung bình, ±15 điểm ứng với 1 độ lệch chuẩn."""
        mean, std = cls.CALIBRATION[level]
        return int(max(5, min(95, round(50 + 15 * (raw - mean) / std))))

    def score(self, pos: int) -> int:
        return self.quy_diem(self.raw_score(pos), self._level())

    # -------- phân tích một cung --------
    def palace(self, pos: int) -> PalaceAnalysis:
        c = self.c
        pos = m12(pos)
        p = c.palaces[pos]
        ev: list[Evidence] = []
        mains = self.main_stars(pos)
        borrowed = False
        if not mains:
            borrowed = True
            opp = m12(pos + 6)
            mains_src = opp
            mains = self.main_stars(opp)
            ev.append(Evidence(f"Cung {p.name} Vô Chính Diệu, mượn chính tinh cung đối diện ({CHI[opp]}): "
                               f"{', '.join(mains) or 'không có'}", mains, [pos, opp], 0, 1))
        else:
            mains_src = pos
        main_info = []
        for s in mains:
            b = self.bright(mains_src, s)
            main_info.append({"name": s, "bright": b, "pos": mains_src})
            if b in GOOD_BRIGHT:
                ev.append(Evidence(f"{s} {self._bname(b)} tại {CHI[mains_src]} — phát huy mặt tốt", [s],
                                   [mains_src], 1, 1.5))
            elif b == "H":
                ev.append(Evidence(f"{s} hãm địa tại {CHI[mains_src]} — mặt tốt bị hạn chế", [s],
                                   [mains_src], -1, 1.5))
        # Tứ hóa trong cung
        for hoa in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"):
            if self.has(pos, hoa):
                tgt = c.tu_hoa[hoa]["star"]
                ev.append(Evidence(f"{hoa} ({tgt} hóa) tọa thủ", [hoa, tgt], [pos],
                                   -1 if hoa == "Hóa Kỵ" else 1, 2))
        # Cát / sát tinh trong cung và tam phương
        tp = tam_phuong(pos)
        cat_in = [s for s in self.names(pos) if s in LUC_CAT]
        sat_in = [s for s in self.names(pos) if s in LUC_SAT]
        cat_tp = self.in_group(tp[1:], LUC_CAT)
        sat_tp = self.in_group(tp[1:], LUC_SAT)
        if cat_in:
            ev.append(Evidence(f"Cát tinh tọa thủ: {', '.join(cat_in)}", cat_in, [pos], 1, 1.2))
        if cat_tp:
            ev.append(Evidence(f"Cát tinh hội chiếu từ tam phương: {', '.join(cat_tp)}", cat_tp,
                               [x for x in tp[1:] if self.in_group([x], LUC_CAT)], 1, 0.8))
        if sat_in:
            ev.append(Evidence(f"Sát tinh tọa thủ: {', '.join(sat_in)}", sat_in, [pos], -1, 1.3))
        if sat_tp:
            ev.append(Evidence(f"Sát tinh hội chiếu từ tam phương: {', '.join(sat_tp)}", sat_tp,
                               [x for x in tp[1:] if self.in_group([x], LUC_SAT)], -1, 0.8))
        if self.has(pos, "Lộc Tồn"):
            ev.append(Evidence("Lộc Tồn tọa thủ — có lộc, giữ của", ["Lộc Tồn"], [pos], 1, 1.2))
        if self.has(pos, "Thiên Mã"):
            ev.append(Evidence("Thiên Mã tọa thủ — động, di chuyển, thay đổi", ["Thiên Mã"], [pos], 0, 0.8))
        # Giáp cung
        ev += self._giap(pos)
        # Tuần Triệt
        tt = self.tuan_triet(pos)
        if tt:
            ev.append(Evidence(f"{' & '.join(tt)} án ngữ — giảm cả tốt lẫn xấu, thường ứng nhiều ở tiền vận"
                               if "Triệt" in tt else "Tuần án ngữ — giảm cả tốt lẫn xấu, ứng nhiều ở hậu vận",
                               tt, [pos], 0, 1))
        # Trường sinh
        for s in ("Tràng Sinh", "Đế Vượng"):
            if self.has(pos, s):
                ev.append(Evidence(f"{s} — sinh khí vượng", [s], [pos], 1, 0.5))
        for s in ("Tuyệt", "Tử", "Bệnh"):
            if self.has(pos, s):
                ev.append(Evidence(f"Gặp {s} (vòng Tràng Sinh) — sinh khí yếu", [s], [pos], -1, 0.4))
        an = PalaceAnalysis(pos, p.name, main_info, borrowed, tp, self.score(pos), ev)
        return an

    def _giap(self, pos: int) -> list[Evidence]:
        a, b = m12(pos - 1), m12(pos + 1)
        out = []
        pairs = [
            (("Kình Dương", "Đà La"), -1, "Kình Dương và Đà La — chuyện ở cung này hay bị ép từ hai phía, dễ va chạm"),
            (("Địa Không", "Địa Kiếp"), -1, "Địa Không và Địa Kiếp — chuyện ở cung này dễ hụt vì việc ngoài dự tính"),
            (("Hỏa Tinh", "Linh Tinh"), -1, "Hỏa Tinh và Linh Tinh — chuyện ở cung này dễ hỏng vì vội"),
            (("Văn Xương", "Văn Khúc"), 1, "Văn Xương và Văn Khúc — chuyện ở cung này được chữ nghĩa, bằng cấp đỡ"),
            (("Tả Phù", "Hữu Bật"), 1, "Tả Phù và Hữu Bật — chuyện ở cung này có người hai bên xắn tay giúp"),
            (("Thiên Khôi", "Thiên Việt"), 1, "Thiên Khôi và Thiên Việt — chuyện ở cung này hay được người trên đỡ"),
            (("Thái Dương", "Thái Âm"), 1, "Thái Dương và Thái Âm — chuyện ở cung này dễ được nhiều người biết và đỡ"),
            (("Tử Vi", "Thiên Phủ"), 1, "Tử Vi và Thiên Phủ — chuyện ở cung này có chỗ dựa chắc"),
            (("Hóa Lộc", "Hóa Quyền"), 1, "Hóa Lộc và Hóa Quyền — chuyện ở cung này được cả tiền lẫn quyền đỡ"),
        ]
        for (x, y), pol, text in pairs:
            if (self.has(a, x) and self.has(b, y)) or (self.has(a, y) and self.has(b, x)):
                out.append(Evidence(text, [x, y], [a, b], pol, 1.2))
        return out

    @staticmethod
    def _bname(b):
        return {"M": "miếu địa", "V": "vượng địa", "Đ": "đắc địa", "B": "bình hòa", "H": "hãm địa"}.get(b, "")

    # -------- toàn lá số --------
    def all_palaces(self) -> list[dict]:
        out = []
        for i in range(12):
            pos = m12(self.c.menh + i)
            pa = self.palace(pos)
            if i == 0:
                from .patterns import detect_patterns
                pa.patterns = detect_patterns(self, pos)
            out.append(pa.to_dict())
        return out

    def domain_scores(self) -> dict:
        c = self.c
        res = {}
        for cung, dom in DOMAIN_OF_CUNG.items():
            res.setdefault(dom, []).append(self.score(c.pos_of_cung(cung)))
        return {k: {"label": DOMAINS[k], "score": round(sum(v) / len(v))} for k, v in res.items()}
