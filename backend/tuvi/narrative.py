"""Luận giải chi tiết từng cung, chạy bằng luật, không cần AI.

Mỗi cung mở đầu bằng «Chốt lại» (chotlai.py: kết luận sau khi cân được và vướng, việc nên làm, năm cụ thể), rồi tới phần riêng
theo hoàn cảnh (rieng.py) và các lớp căn cứ:
  tong_quan   cung này xem gì, nằm ở đâu, có Thân không
  chinh_tinh  từng sao trong cung: điều dễ gặp và việc nên làm (la_so.yaml), cách của hai chính tinh cùng cung
  to_hop      khi nhiều sao đi cùng nhau (to_hop_sau.yaml)
  tam_phuong  sao ở ba cung chiếu về và hai cung bên cạnh
  thoi_diem   mười năm đại vận đi qua chính cung này
Mỗi đoạn kèm `basis` (vị trí + sao) để giao diện tô sáng trên lá số.
"""
from __future__ import annotations

from .analysis import DOMAIN_OF_CUNG, Analyzer
from . import halac
from .chart import Chart
from .chotlai import chot_cung
from .constants import CAN, CHI, HANH_CHI, KHAC, SINH, m12
from .combos import ComboEngine, Context
from .interpret import kb
from .rieng import dai_van, danh_rieng, theo_hoan_canh
from .stars import CHINH_TINH
from .vanthang import chuyen_cua_cung
from .viecngay import HoanCanh

# sao nhỏ chỉ nhắc tới khi có lời đúng lĩnh vực của cung (phu_tinh_linh_vuc.yaml)
SAO_NHO = ("Đào Hoa", "Hồng Loan", "Thiên Hỷ", "Thiên Riêu", "Thiên Hình", "Thiên Khốc", "Thiên Hư", "Cô Thần", "Quả Tú",
           "Tang Môn", "Bạch Hổ", "Tam Thai", "Bát Tọa", "Quốc Ấn", "Thiên Y")
MUON = ("Thất Sát", "Phá Quân", "Tham Lang", "Vũ Khúc", "Cô Thần", "Quả Tú", "Tuần", "Triệt", "Kình Dương", "Đà La", "Hóa Kỵ")
SOM = ("Hồng Loan", "Thiên Hỷ", "Đào Hoa", "Hóa Lộc", "Thiên Đồng", "Thái Âm")


def _p(text: str, positions=None, stars=None, tone: int = 0) -> dict:
    return {"text": text, "basis": {"positions": sorted(set(positions or [])), "stars": stars or []}, "tone": tone}


def _join(items: list[str]) -> str:
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " và " + items[-1]


def _khong_long(ds: list[str]) -> list[str]:
    """Bỏ ý đã nằm trọn trong ý khác: «ôm việc» khi đã có «ôm việc của người khác»."""
    ds = list(dict.fromkeys(ds))
    return [x for x in ds if not any(x != y and x in y for y in ds)]


class Narrator:
    def __init__(self, chart: Chart, context: Context | None = None, nam_nay: int = 0, tu_nam: int = 0):
        self.c = chart
        self.a = Analyzer(chart)
        self.nam_nay, self.tu_nam = nam_nay, tu_nam or nam_nay
        self.hc = HoanCanh.cua(chart, nam_nay, context)
        self.combo = ComboEngine(chart, context or Context())
        k = kb()
        self.mo_rong, self.pair, self.minor, self.cung_kb = k["chinh_tinh_mo_rong"], k["to_hop"], k["phu_tinh_linh_vuc"], k["cung_phu_tinh"]["cung"]
        self.hang = {p: i + 1 for i, p in enumerate(sorted(range(12), key=lambda p: -self.a.score(p)))}

    def mains(self, pos: int) -> list[str]:
        return [s for s in self.a.names(pos) if s in CHINH_TINH]

    def _goc(self, pos: int) -> tuple[list[str], int]:
        """Chính tinh của cung và nơi chúng đóng (cung trống thì mượn cung đối)."""
        m = self.mains(pos)
        return (m, pos) if m else (self.mains(m12(pos + 6)), m12(pos + 6))

    # ---------------- cung này xem gì ----------------
    def overview(self, pos: int, cung: str) -> list[dict]:
        p, hanh, menh = self.c.palaces[pos], HANH_CHI[pos], self.c.ban_menh[1]
        cau = f"Cung {cung} xem {self.cung_kb[cung]['chu'].lower()}. Trên lá số của bạn cung này ở {CAN[p.can]} {CHI[pos]}, hành {hanh}."
        if cung == "Mệnh":      # quan hệ ngũ hành chỉ xét giữa bản mệnh và chính cung Mệnh
            cau += " " + (f"Bản mệnh {menh} cùng hành với cung nên bạn sống khá thuận với tính mình." if hanh == menh else
                          f"Hành {hanh} sinh bản mệnh {menh}: chỗ ở, chỗ làm hợp là bạn khá lên thấy rõ." if SINH[hanh] == menh else
                          f"Bản mệnh {menh} sinh hành {hanh}: bạn hay cho đi nhiều hơn nhận lại, nên biết dừng." if SINH[menh] == hanh else
                          f"Hành {hanh} khắc bản mệnh {menh}: hoàn cảnh hay ép bạn, chọn đúng nơi ở và người chung quanh là quan trọng nhất." if KHAC[hanh] == menh else
                          f"Bản mệnh {menh} khắc hành {hanh}: bạn làm chủ được hoàn cảnh nhưng tốn sức hơn người khác.")
        out = [_p(cau, [pos])]
        if p.is_than:
            out.append(_p("**Thân** cũng đóng ở cung này. " + ("Mệnh và Thân cùng chỗ nên trước sau bạn khá nhất quán, được hay mất đều do chính mình quyết." if cung == "Mệnh" else
                          f"Sách coi Thân là nửa sau của đời, nên từ khoảng 30–35 tuổi trở đi, {chuyen_cua_cung(self.hc, cung)['chu_de']} trở thành chuyện chính của bạn."), [pos]))
        return out

    # ---------------- từng sao trong cung ----------------
    def tung_sao(self, pos: int, cung: str, dom: str, score: int, ds: list[dict]) -> list[dict]:
        out, trong = [], [x for x in ds if not x["tu"]]
        mains, src = self._goc(pos)
        if src != pos:
            doi = self.c.palaces[src].name
            out.append(_p(f"Cung này không có chính tinh, nên đọc theo {_join(mains)} ở cung {doi} đối diện, nhẹ hơn khoảng một phần ba. "
                          f"Vì vậy chuyện ở đây hay đổi theo {chuyen_cua_cung(self.hc, doi)['chu_de']}.", [pos, src], mains))
        if len(mains) == 2:
            key = " + ".join(sorted(mains, key=CHINH_TINH.index))
            cap = self.pair.get(key, {})
            if cap.get(dom):
                sat = [x["ten"] for x in trong if not x["tot"] and not x["chinh"]]
                nhac = "" if score >= 45 else (f" Ở lá số này cung còn có {_join(sat)} nên chỉ được một phần." if sat else " Ở lá số này cung ít sao đỡ nên chỉ được một phần.")
                out.append(_p(f"**{mains[0]} và {mains[1]}** cùng cung, sách gọi là {cap['ten']}: {cap[dom]}{nhac}", [src], mains))
        for x in trong:
            dau = f"**{x['ten']}**" + x["nhan"][len(x["ten"]):]
            out.append(_p(f"{dau}: {x['y']}." + (f" Nên {x['lam']}." if x["lam"] else ""), [x["pos"]], x["sao"], 1 if x["tot"] else -1))
        nho = [f"**{s}** {self.minor[s][dom]}" for s in self.a.names(pos)
               if s in SAO_NHO and dom in self.minor.get(s, {}) and (dom != "gia_dinh" or (cung == "Phụ Mẫu" and s == "Tang Môn"))]
        if nho:
            out.append(_p(f"Sao nhỏ hơn: {'; '.join(nho)}.", [pos], [s for s in self.a.names(pos) if s in SAO_NHO]))
        return out + self.rieng_cung(pos, cung, mains, src)

    def rieng_cung(self, pos: int, cung: str, mains: list[str], src: int) -> list[dict]:
        """Điều chỉ có ở một cung: nét tính (Mệnh), nghề (Quan Lộc), duyên sớm muộn (Phu Thê), chỗ cần khám (Tật Ách)."""
        x, ten, hc = self.mo_rong, self.a.names(pos), self.hc
        if cung == "Mệnh":
            # nét chỉ đúng khi sao hãm thì chỉ nói khi sao hãm
            yeu = [t.removesuffix(" khi sao hãm") for s in mains for t in x[s]["diem_yeu"] if not t.endswith("khi sao hãm") or self.a.bright(src, s) == "H"]
            return [_p(f"Nét tính theo {_join(mains)}: {', '.join(_khong_long([t for s in mains for t in x[s]['tinh_cach'][:3]]))}. "
                       f"Dễ vấp ở chỗ {', '.join(_khong_long(yeu)[:4])}.", [src], mains)]
        if cung == "Quan Lộc" and hc.viec != "nghi_huu":
            menh, noi = self._goc(self.c.menh)
            hai = [[j for s in ds for j in x[s]["nghe"]] for ds in (mains, menh)]
            chung = [j for j in hai[0] if j in hai[1]]
            xen = [j for cap in zip(hai[0], hai[1]) for j in cap]
            nghe = list(dict.fromkeys(chung + xen))[:6]
            return [_p(f"{'Chọn ngành thì xem trước' if hc.hoc else 'Hướng nghề hợp'} (theo {_join(mains)} ở Quan Lộc và {_join(menh)} ở Mệnh): {', '.join(nghe)}.",
                       [src, noi], mains + menh, 1)]
        if cung == "Phu Thê" and hc.doi != "da_ket_hon" and hc.tuoi < 36:
            muon = [s for s in MUON if s in ten]
            som = [s for s in SOM if s in ten and self.a.bright(pos, s) != "H"]
            if len(muon) >= 2:
                return [_p(f"Có {_join(muon)}, sách xem là duyên tới muộn: cưới sau 28 tuổi thường yên hơn cưới sớm.", [pos], muon)]
            if som and not muon and self.a.score(pos) >= 50:
                return [_p(f"Có {_join(som)}, sách xem là duyên tới sớm, dễ gặp người hợp từ lúc còn trẻ.", [pos], som, 1)]
        if cung == "Tật Ách":
            cho = _khong_long([t for s in mains for t in x[s]["co_the"]])
            return [_p(f"Theo sách, {_join(mains)} ở đây ứng với {', '.join(cho)}. Đi khám định kỳ thì nhờ bác sĩ xem thêm mấy chỗ này; đây không phải chẩn đoán.", [pos], mains)]
        return []

    # ---------------- sao chiếu về ----------------
    def chieu(self, pos: int, ds: list[dict]) -> list[dict]:
        c, out = self.c, []
        noi = [f"{c.palaces[p].name} ({_join([s + (' hãm' if self.a.bright(p, s) == 'H' else '') for s in self.mains(p)]) or 'không có chính tinh'})"
               for p in (m12(pos + 4), m12(pos + 8), m12(pos + 6))]
        out.append(_p(f"Ba cung chiếu về là {_join(noi)}.", [m12(pos + 4), m12(pos + 8), m12(pos + 6)]))
        xa = sorted([x for x in ds if x["tu"] and x["nang"] >= 1], key=lambda x: -x["nang"])[:4]
        for x in xa:
            out.append(_p(f"**{x['nhan']}** từ cung {x['tu']}: {x['y']}.", [x["pos"], pos], x["sao"], 1 if x["tot"] else -1))
        if not xa:
            out.append(_p("Không có sao nào chiếu về đủ nặng để đổi kết luận ở trên.", [pos]))
        for e in self.a._giap(pos):
            dau, _, sau = e.text.partition(" — ")
            out.append(_p(f"Hai cung bên cạnh có **{dau}** kẹp lại: {sau}.", e.positions, e.stars, e.polarity))
        return out

    # ---------------- mười năm đại vận đi qua cung này ----------------
    def thoi_diem(self, pos: int, cung: str) -> list[dict]:
        tu = self.c.palaces[pos].dai_van_start
        if tu > 75:
            return []
        y0 = self.c.lunar_year + tu - 1
        luc = ("bạn đang ở trong đoạn này" if y0 <= self.nam_nay <= y0 + 9 else
               "đoạn này đã qua, bạn nhớ lại xem có đúng không" if y0 + 9 < self.nam_nay else f"còn {y0 - self.nam_nay} năm nữa")
        chu_de = chuyen_cua_cung(HoanCanh(tu + 5, self.hc.viec if tu >= 18 else None, self.hc.doi, self.hc.con), cung)["chu_de"]
        return [_p(f"Đại vận {tu}–{tu + 9} tuổi ({y0}–{y0 + 9}) đi qua chính cung này, {luc}. Chuyện nổi lên nhiều nhất mười năm ấy là {chu_de}.", [pos])]

    # ---------------- tổng hợp ----------------
    def palace(self, pos: int, que: dict | None = None) -> dict:
        cung, score = self.c.palaces[pos].name, self.a.score(pos)
        chot = chot_cung(self.c, self.a, pos, self.hang[pos], self.hc.tuoi, self.tu_nam, que, self.hc)
        sections = [
            ("chot_lai", "Chốt lại", [_p(t, [pos], chot["stars"] if i == 0 else [], tone) for i, (t, tone) in enumerate(chot["parts"])]),
            ("boi_canh", "Theo hoàn cảnh của bạn", theo_hoan_canh(self.c, self.hc, cung, self.tu_nam)),
            ("tong_quan", "Cung này xem gì", self.overview(pos, cung)),
            ("chinh_tinh", "Từng sao trong cung", self.tung_sao(pos, cung, DOMAIN_OF_CUNG[cung], score, chot["sao"])),
            ("to_hop", "Khi các sao đi cùng nhau", self.combo.palace(pos, cung)),
            ("tam_phuong", "Sao từ cung khác chiếu về", self.chieu(pos, chot["sao"])),
            ("thoi_diem", "Khi nào chuyện này nổi lên", self.thoi_diem(pos, cung)),
        ]
        for k, _, ps in sections:
            for i, p in enumerate(ps):
                p.setdefault("src", f"{k}:{i}")
        return {"cung": cung, "pos": pos, "sections": [{"key": k, "title": t, "paragraphs": ps} for k, t, ps in sections if ps]}


def detailed_reading(chart: Chart, nam_nay: int, context: Context | None = None, tu_nam: int | None = None) -> dict:
    """nam_nay: năm âm đang sống (tính tuổi mụ, đại vận). tu_nam: năm đầu của «6 năm tới», xem lunar.nam_am."""
    n = Narrator(chart, context, nam_nay, tu_nam or nam_nay)
    que = halac.compute(chart, nam_nay)["tien_thien"]
    palaces = [n.palace(m12(chart.menh + i), que) for i in range(12)]
    dv = dai_van(chart, n.a, n.hc, nam_nay, n.tu_nam)
    return {"palaces": palaces, "dai_van": dv, "personal": danh_rieng(chart, n.a, n.hc, dv, palaces)}
