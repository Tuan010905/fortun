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

from .analysis import DOMAIN_OF_CUNG, DOMAINS
from .chart import Chart
from .constants import CAN, CHI, KHAC, SINH, tam_hop_group
from .forecast import year_forecast
from .schools import HOA_NAMES
from .stars import CHINH_TINH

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
    frozenset(["tpvt", "cndl"]): (1, "người giữ khuôn khổ đi cùng người mềm mỏng, chu đáo — dễ bổ trợ"),
    frozenset(["tpvt", "spt"]): (0, "một người giữ ổn định, một người thích phá cách — cần thống nhất mục tiêu"),
    frozenset(["spt", "cndl"]): (0, "người quyết liệt gặp người ôn hòa — bổ sung nhau nếu biết nhường nhịn"),
    frozenset(["cn", "cndl"]): (1, "người giỏi ăn nói gặp người biết lắng nghe — giao tiếp thuận"),
    frozenset(["cn", "tpvt"]): (0, "người thẳng thắn gặp người nguyên tắc — cần tôn trọng quan điểm"),
    frozenset(["cn", "spt"]): (-1, "hai cá tính mạnh, dễ tranh luận — cần quy ước cách giải quyết mâu thuẫn"),
}

KINDS = {
    "tinh_cam": {"label": "Vợ chồng / người yêu", "target": "Phu Thê", "domain": "tinh_cam"},
    "lam_an": {"label": "Hợp tác làm ăn", "target": "Nô Bộc", "domain": "tai_chinh"},
}


def _p(text: str, tone: int, basis: str = "") -> dict:
    return {"text": text, "tone": tone, "basis": basis}


def _mains(c: Chart, pos: int) -> list[str]:
    m = [s.name for s in c.palaces[pos].stars if s.name in CHINH_TINH]
    return m or [s.name for s in c.palaces[(pos + 6) % 12].stars if s.name in CHINH_TINH]


class Compat:
    def __init__(self, a: Chart, b: Chart, kind: str = "tinh_cam"):
        self.a, self.b, self.kind = a, b, KINDS[kind]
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
                          f"có sức hút tự nhiên.", 1, f"Tuổi {ya} – {yb}"))
            pts += 10
        elif frozenset([ca, cb]) in CAN_XUNG:
            out.append(_p(f"Vì can {CAN[ca]} và can {CAN[cb]} **tương xung**, nên đôi khi cách nghĩ trái ngược; "
                          f"cần lắng nghe và nhường nhau.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 8
        if za == zb:
            out.append(_p(f"Hai người cùng tuổi {CHI[za]}: tính cách tương đồng, dễ đồng cảm nhưng cũng dễ cùng bướng.", 0,
                          f"Tuổi {ya} – {yb}"))
            pts += 2
        elif tam_hop_group(za) == tam_hop_group(zb):
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} nằm trong cùng một bộ **Tam hợp**, nên hai người cùng chí hướng, "
                          f"hợp sức thì việc gì cũng dễ thành.", 1, f"Tuổi {ya} – {yb}"))
            pts += 12
        elif frozenset([za, zb]) in LUC_HOP:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} là **Lục hợp**, nên hai người gắn bó, hỗ trợ nhau rất tốt.", 1,
                          f"Tuổi {ya} – {yb}"))
            pts += 10
        elif (za - zb) % 12 == 6:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} **Lục xung**, nên dễ va chạm trong sinh hoạt hằng ngày; mối quan hệ "
                          f"bền khi cả hai chủ động học cách thỏa hiệp.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 12
        elif frozenset([za, zb]) in LUC_HAI:
            out.append(_p(f"Vì {CHI[za]} và {CHI[zb]} phạm **Lục hại**, nên dễ có hiểu lầm âm thầm; nên nói thẳng điều "
                          f"mình nghĩ thay vì để bụng.", -1, f"Tuổi {ya} – {yb}"))
            pts -= 8
        ha, hb = a.ban_menh[1], b.ban_menh[1]
        ma, mb = a.ban_menh[0], b.ban_menh[0]
        if ha == hb:
            out.append(_p(f"Bản mệnh cùng hành {ha} ({ma} – {mb}): bình hòa, dễ hiểu nhau.", 1, "Ngũ hành nạp âm"))
            pts += 5
        elif SINH[ha] == hb or SINH[hb] == ha:
            giver, taker = (self.na, self.nb) if SINH[ha] == hb else (self.nb, self.na)
            out.append(_p(f"Vì bản mệnh {ma} ({ha}) và {mb} ({hb}) **tương sinh**, nên quan hệ nuôi dưỡng lẫn nhau — "
                          f"{giver} thường là người vun đắp, {taker} được hưởng nhiều hơn.", 1, "Ngũ hành nạp âm"))
            pts += 10
        elif KHAC[ha] == hb or KHAC[hb] == ha:
            strong, weak = (self.na, self.nb) if KHAC[ha] == hb else (self.nb, self.na)
            out.append(_p(f"Vì bản mệnh {ma} ({ha}) và {mb} ({hb}) **tương khắc**, nên {strong} dễ lấn át {weak}; "
                          f"cần tôn trọng không gian của nhau.", -1, "Ngũ hành nạp âm"))
            pts -= 8
        return out, pts

    # ---------- đối chiếu lá số ----------
    def landing(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        """Mệnh của x rơi vào cung nào trên lá số y."""
        cung = y.palaces[x.menh].name
        good = {"Mệnh": (8, "hai người như soi gương nhau — rất dễ đồng cảm"),
                "Phu Thê": (12, "đúng cung phối ngẫu — sự kết nối tình cảm tự nhiên, có duyên"),
                "Phúc Đức": (8, f"{nx} mang lại sự an yên, phúc khí cho {ny}"),
                "Tài Bạch": (6, f"{nx} giúp {ny} về tiền bạc, vật chất"),
                "Quan Lộc": (6, f"{nx} hỗ trợ sự nghiệp của {ny}"),
                "Điền Trạch": (6, f"{nx} giúp {ny} xây dựng nhà cửa, tổ ấm"),
                "Thiên Di": (3, f"{nx} mở rộng thế giới bên ngoài cho {ny}"),
                "Tử Tức": (4, "duyên con cái, hướng về gia đình"),
                "Phụ Mẫu": (3, f"{nx} như người che chở, dạy bảo {ny}"),
                "Huynh Đệ": (3, "quan hệ như anh em, bạn bè thân thiết"),
                "Nô Bộc": (0, "quan hệ như bạn bè, cộng sự — thân nhưng cần thêm sự gắn kết sâu"),
                "Tật Ách": (-4, f"{ny} dễ thấy mệt mỏi, áp lực từ {nx} nếu không khéo")}
        pts, meaning = good[cung]
        return [_p(f"Mệnh của {nx} (tại {CHI[x.menh]}) rơi vào **cung {cung}** trên lá số của {ny}, nên {meaning}.",
                   1 if pts > 2 else -1 if pts < 0 else 0, f"Lá số {ny}: cung {cung}")], pts

    def star_fit(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        target = self.kind["target"]
        mx = _mains(x, x.menh)
        my = _mains(y, y.pos_of_cung(target))
        out, pts = [], 0.0
        common = set(mx) & set(my)
        if common:
            out.append(_p(f"Chính tinh Mệnh của {nx} ({', '.join(mx)}) trùng với sao ở cung {target} của {ny} "
                          f"({', '.join(my)}): {nx} đúng là \"hình mẫu\" mà lá số {ny} mô tả.", 1,
                          f"Mệnh {nx} – {target} {ny}"))
            return out, 12
        gx = {STAR_GROUP[s] for s in mx}
        gy = {STAR_GROUP[s] for s in my}
        if gx & gy:
            g = next(iter(gx & gy))
            out.append(_p(f"Mệnh {nx} ({', '.join(mx)}) và cung {target} của {ny} ({', '.join(my)}) cùng thuộc "
                          f"{GROUP_NAME[g]}, nên tính cách {nx} khá gần với mong đợi của {ny}.", 1,
                          f"Mệnh {nx} – {target} {ny}"))
            pts += 7
        elif gx and gy:
            tone, txt = GROUP_PAIR.get(frozenset([next(iter(gx)), next(iter(gy))]), (0, "hai kiểu tính cách khác nhau"))
            out.append(_p(f"Mệnh {nx} thuộc {GROUP_NAME[next(iter(gx))]}, còn cung {target} của {ny} thuộc "
                          f"{GROUP_NAME[next(iter(gy))]}: {txt}.", tone, f"Mệnh {nx} – {target} {ny}"))
            pts += 4 * tone
        return out, pts

    def hoa_cross(self, x: Chart, y: Chart, nx: str, ny: str) -> tuple[list[dict], float]:
        """Tứ Hóa theo can năm sinh của x rơi vào cung nào của y."""
        out, pts = [], 0.0
        tu_hoa = x.school["tu_hoa"][x.year_can]
        for hoa, star in zip(HOA_NAMES, tu_hoa):
            if hoa not in ("Hóa Lộc", "Hóa Kỵ", "Hóa Quyền"):
                continue
            pos = y.star_pos.get(star)
            if pos is None:
                continue
            cung = y.palaces[pos].name
            dom = DOMAINS[DOMAIN_OF_CUNG[cung]].lower()
            if hoa == "Hóa Lộc":
                out.append(_p(f"Vì can năm sinh {CAN[x.year_can]} của {nx} khiến **{star} hóa Lộc**, mà {star} trên lá số "
                              f"{ny} nằm ở cung {cung}, nên {nx} mang lại may mắn, lợi ích cho {ny} ở chuyện {dom}.",
                              1, f"Lá số {ny}: cung {cung}"))
                pts += 8 if cung in ("Mệnh", "Phu Thê", "Phúc Đức", "Tài Bạch") else 5
            elif hoa == "Hóa Quyền":
                out.append(_p(f"{star} hóa Quyền (theo can {CAN[x.year_can]} của {nx}) rơi vào cung {cung} của {ny}: "
                              f"{nx} có tiếng nói, ảnh hưởng mạnh tới chuyện {dom} của {ny}.", 0, f"Lá số {ny}: cung {cung}"))
            else:
                out.append(_p(f"Vì can năm sinh {CAN[x.year_can]} của {nx} khiến **{star} hóa Kỵ**, mà {star} trên lá số "
                              f"{ny} nằm ở cung {cung}, nên {nx} dễ khiến {ny} bận lòng ở chuyện {dom} — đây là điểm "
                              f"cả hai nên chú ý.", -1, f"Lá số {ny}: cung {cung}"))
                pts -= 8 if cung in ("Mệnh", "Phu Thê", "Phúc Đức") else 4
        return out, pts

    def good_years(self, start_year: int, n: int = 6) -> list[dict]:
        dom = self.kind["domain"]
        out = []
        for y in range(start_year, start_year + n):
            fa = year_forecast(self.a, y)["domains"][dom]["score"]
            fb = year_forecast(self.b, y)["domains"][dom]["score"]
            out.append({"year": y, "a": fa, "b": fb, "both": round((fa + fb) / 2)})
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
        add("tinh_cach", "Tính cách có đúng \"hình mẫu\" của nhau?",
            [self.star_fit(self.a, self.b, self.na, self.nb), self.star_fit(self.b, self.a, self.nb, self.na)])
        add("tu_hoa", "Tứ Hóa giao thoa — ai mang lại gì cho ai",
            [self.hoa_cross(self.a, self.b, self.na, self.nb), self.hoa_cross(self.b, self.a, self.nb, self.na)])
        score = int(max(5, min(97, round(total))))
        years = self.good_years(start_year)
        best = max(years, key=lambda x: x["both"])
        label = ("Rất hợp" if score >= 75 else "Hợp" if score >= 60 else "Trung bình — cần vun đắp" if score >= 45
                 else "Nhiều thử thách — cần thấu hiểu")
        pos = [p for s in sections for p in s["paragraphs"] if p["tone"] > 0]
        neg = [p for s in sections for p in s["paragraphs"] if p["tone"] < 0]
        advice = []
        if neg:
            advice.append("Những điểm xung khắc ở trên không phải là \"không thể\" — chúng cho biết cần chú ý điều gì: "
                          "thống nhất cách giải quyết mâu thuẫn, tôn trọng không gian riêng.")
        if pos:
            advice.append("Hãy tận dụng các điểm hợp: cùng đặt mục tiêu chung và phân vai theo thế mạnh của mỗi người.")
        if best["both"] >= 55:
            advice.append(f"Năm thuận nhất cho {self.kind['label'].lower()} trong {len(years)} năm tới: {best['year']} "
                          f"(điểm chung {best['both']}) — hợp để tiến tới việc lớn.")
        else:
            advice.append(f"Trong {len(years)} năm tới, vận {DOMAINS[self.kind['domain']].lower()} của cả hai chưa có năm "
                          f"nào thật nổi bật; tương đối khá nhất là {best['year']} (điểm chung {best['both']}). Khi làm "
                          f"việc lớn hãy dùng thêm công cụ Chọn ngày để chọn thời điểm thuận.")
        return {
            "kind": self.kind["label"], "a": {"name": self.na, "tuoi": f"{CAN[self.a.year_can]} {CHI[self.a.year_chi]}",
                                              "menh": self.a.ban_menh[0]},
            "b": {"name": self.nb, "tuoi": f"{CAN[self.b.year_can]} {CHI[self.b.year_chi]}", "menh": self.b.ban_menh[0]},
            "score": score, "label": label, "sections": sections,
            "summary": {"good": len(pos), "bad": len(neg)},
            "years": years, "advice": advice,
            "note": "Kết quả mang tính tham khảo và chiêm nghiệm — sự thấu hiểu và nỗ lực của hai người quan trọng hơn mọi lá số.",
        }


def compatibility(a: Chart, b: Chart, kind: str, start_year: int) -> dict:
    return Compat(a, b, kind).run(start_year)
