"""Việc hôm nay: chấm các việc thường gặp cho đúng ngày đang xem, chọn giờ, và khi chưa hợp thì chỉ ra ngày gần nhất hợp hơn.

- Điểm từng việc là điểm của «Chọn ngày» (chonngay.Picker), nên hai màn hình luôn cùng một kết luận.
- Vận giờ: cung của giờ đếm thuận từ cung lưu nhật (giờ Tý ở ngay cung ấy), can giờ theo ngũ thử độn; đã đối chiếu với thư viện iztro.
- Câu chữ ở knowledge/viec_ngay.yaml.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .chart import Chart
from .chonngay import HOANG_DAO, PURPOSES, LichRieng, Picker, ket_luan, than_of
from .combos import Context
from .constants import CHI, GIO_KHUNG, m12
from .forecast import LUC_XUNG
from .interpret import kb

THU_NGAN = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
LE_DUONG = {(1, 1), (4, 30), (5, 1), (9, 2)}
LE_AM = {(1, 1), (1, 2), (1, 3), (3, 10)}                     # mùng 1–3 Tết, Giỗ Tổ
KHUNG = {"hanh_chinh": (4, 5, 7, 8), "ca_ngay": (4, 5, 6, 7, 8, 9, 10), "di_xa": (3, 4, 5, 6, 7, 8)}
GIO_THUC = range(3, 12)                                       # 5h–23h
KHONG_CO_SEP = {"kinh_doanh", "tu_do", "chua_di_lam", "nghi_huu"}


def tu_gio(gio_nay: int | None) -> int:
    """Chi giờ đang sống, đếm từ 0 (giờ Tý đầu ngày); từ 23h thì cả ngày đã qua."""
    return 0 if gio_nay is None else 12 if gio_nay >= 23 else (gio_nay + 1) // 2


@dataclass
class HoanCanh:
    """Hoàn cảnh sống dùng để chọn việc và chọn câu cho đúng người."""
    tuoi: int                       # tuổi mụ
    viec: str | None = None
    doi: str | None = None
    con: bool | None = None
    quan_tam: list[str] = field(default_factory=list)

    @classmethod
    def cua(cls, chart: Chart, nam_am: int, ctx: Context | None) -> "HoanCanh":
        ctx = ctx or Context()
        tuoi = nam_am - chart.lunar_year + 1
        con = {"co_con": True, "chua_co": False}.get(ctx.con_cai)
        if con is None and (tuoi < 28 or ctx.hon_nhan in ("doc_than", "dang_yeu")):
            con = False
        return cls(tuoi, ctx.cong_viec, ctx.hon_nhan, con, ctx.quan_tam)

    @property
    def tre(self) -> bool:
        return self.tuoi < 19

    @property
    def hoc(self) -> bool:
        return self.tre or self.viec == "hoc_sinh"

    def cua_bang(self, bang: dict):
        """Lấy phần viết riêng cho hoàn cảnh này, không có thì lấy phần chung."""
        v = "hoc_sinh" if self.hoc else self.viec
        for k in (v, {"quan_ly": "nhan_vien"}.get(v), self.doi):
            if k in bang:
                return bang[k]
        return bang["chung"]

    def cau_rieng(self, cung: str) -> str | None:
        """Tên bộ câu trong van_ngay.yaml (mục rieng) thay cho câu chung của cung này."""
        if cung == "Quan Lộc":
            return "hoc" if self.hoc else {"kinh_doanh": "kinh_doanh", "tu_do": "kinh_doanh", "chua_di_lam": "tim_viec",
                                           "nghi_huu": "nghi_huu"}.get(self.viec)
        if cung == "Tài Bạch" and self.hoc:
            return "hoc_tien"
        if cung in ("Điền Trạch", "Huynh Đệ") and self.tre:
            return "tre_nha" if cung == "Điền Trạch" else "tre_anh_em"
        if cung == "Phụ Mẫu" and not self.hoc and (self.viec in KHONG_CO_SEP or self.tuoi >= 60):
            return "khong_sep"
        if cung == "Phu Thê" and self.doi in ("doc_than", "ly_hon"):
            return "doc_than"
        if cung == "Tử Tức" and self.con is False:
            return "khong_con"
        return None

    def con_thieu(self) -> str | None:
        """Điều nên hỏi thêm trước tiên để gợi ý đúng việc."""
        if self.tre:
            return None
        if not self.viec:
            return "cong_viec"
        if not self.doi:
            return "hon_nhan"
        return "con_cai" if self.con is None else None


class ViecNgay:
    """Dùng lại cho nhiều ngày liền của cùng một lá số: mọi phần tính chung đều được giữ lại."""

    def __init__(self, chart: Chart, ctx: Context | None = None):
        self.chart, self.ctx, self.lr = chart, ctx, LichRieng(chart)
        self._pk: dict[str, Picker] = {}
        self._diem: dict = {}
        self._gio: dict = {}
        self._chon: dict = {}

    # -------- phần tính
    def cham(self, viec: str, d: date) -> dict:
        if (viec, d) not in self._diem:
            if viec not in self._pk:
                self._pk[viec] = Picker([self.chart], viec, [self.lr])
            self._diem[viec, d] = self._pk[viec].score_day(d)
        return self._diem[viec, d]

    def hoan_canh(self, d: date) -> HoanCanh:
        return HoanCanh.cua(self.chart, self.lr.lich(d)["lunar"].year, self.ctx)

    def ngay_nghi(self, d: date) -> bool:
        def am(x: date) -> tuple[int, int]:
            lun = self.lr.lich(x)["lunar"]
            return (0, 0) if lun.leap else (lun.month, lun.day)
        return d.weekday() >= 5 or (d.month, d.day) in LE_DUONG or am(d) in LE_AM or am(d + timedelta(days=1)) == (1, 1)

    def cac_gio(self, d: date) -> list[dict]:
        """Từng giờ 5h–23h: vận giờ đi vào cung nào, thuận hay kém."""
        if d not in self._gio:
            day, t, dn = self.lr.ngay(d)
            out = []
            for h in GIO_THUC if day else ():
                pos = m12(day["pos"] + h)
                hd, xung = than_of(t["chi"], h) in HOANG_DAO, LUC_XUNG[h] == self.chart.year_chi
                diem = dn.diem_gio(t["can"], (t["can"] % 5 * 2 + h) % 10, pos) + (6 if hd else -4) - (14 if xung else 0)
                out.append({"h": h, "chi": CHI[h], "khung": GIO_KHUNG[h], "cung": self.chart.palaces[pos].name, "pos": pos,
                            "hoang_dao": hd, "xung": xung, "diem": max(5, min(95, diem)),
                            "tone": -1 if xung or diem < 40 else 1 if diem >= 56 else 0})
            self._gio[d] = out
        return self._gio[d]

    def _khung(self, viec: str, hc: HoanCanh, nghi: bool) -> tuple[int, ...]:
        kieu = kb()["viec_ngay"]["viec"][viec]["gio"]
        if kieu == "toi":
            return (10, 11) if hc.doi == "da_ket_hon" else (7, 8, 9, 10) if nghi else (9, 10)
        if kieu == "ngoai_gio":             # ngày đi làm, đi học thì chỉ còn buổi tối
            return KHUNG["ca_ngay"] if nghi or hc.viec in KHONG_CO_SEP or (hc.hoc and viec == "hoc_tap") else (9, 10)
        if kieu == "gio_lam":               # người đi làm gặp đối tác, đồng nghiệp trong giờ làm
            return KHUNG["di_xa"][1:] if hc.viec in ("nhan_vien", "quan_ly") and not nghi else KHUNG["ca_ngay"]
        return KHUNG[kieu]

    def chon_gio(self, viec: str, d: date, tu: int = 0, da_dung: tuple[int, ...] = ()) -> dict | None:
        """Giờ hợp nhất cho việc này: bỏ giờ xung tuổi, tránh giờ kém, tránh giờ đã dành cho việc khác (da_dung),
        rồi mới ưu tiên giờ hoàng đạo và giờ có vận vào đúng cung chủ việc."""
        hc, cung = self.hoan_canh(d), PURPOSES[viec]["cung"][:2]
        khung = self._khung(viec, hc, self.ngay_nghi(d))
        ung = [g for g in self.cac_gio(d) if g["h"] in khung and not g["xung"]]
        con = [g for g in ung if g["h"] >= tu]
        if not ung:
            return None
        g = max(con or ung, key=lambda g: (g["tone"] >= 0, g["h"] not in da_dung, g["hoang_dao"], g["diem"] + (8 if g["cung"] in cung else 0)))
        return {"h": g["h"], "chi": g["chi"], "khung": g["khung"], "hoang_dao": g["hoang_dao"], "qua": not con}

    def ngay_hop_hon(self, viec: str, d: date) -> dict | None:
        """Chờ tới ngày nào: ngày khá nhất trong 7 ngày tới (từ 55 điểm); cả tuần không có thì ngày đầu tiên đạt trong 30 ngày."""
        lam = kb()["viec_ngay"]["viec"][viec].get("ngay_lam")
        dat = []
        for i in range(1, 31):
            x = d + timedelta(days=i)
            if i > 7 and dat:
                break
            if not (lam and self.ngay_nghi(x)) and ket_luan(r := self.cham(viec, x)) != "cho" and r["score"] >= 55 and not r["van_rieng_thap"]:
                dat.append(r)
        return self._ngay(viec, max(dat, key=lambda r: r["score"])) if dat else None

    def _ngay(self, viec: str, r: dict) -> dict:
        x = date.fromisoformat(r["date"])
        gio = self._chon_viec(x)[1].get(viec) or self.chon_gio(viec, x)
        return {"date": r["date"], "thu": r["weekday"], "ngan": f"{THU_NGAN[x.weekday()]} {x:%d/%m}", "khung": gio["khung"] if gio else None,
                "diem": r["score"], "ket": ket_luan(r)}

    # -------- chọn việc và viết câu
    def bo_viec(self, d: date) -> tuple[list[str], list[str]]:
        """(việc chính, việc phụ) hợp với hoàn cảnh và với ngày làm hay ngày nghỉ."""
        k, hc = kb()["viec_ngay"], self.hoan_canh(d)
        b = k["bo_viec"].get("hoc_sinh" if hc.hoc else hc.viec) or k["bo_viec"]["chung"]
        chinh = [*(k["quan_tam"][q] for q in hc.quan_tam if q in k["quan_tam"]), *b["chinh"]]
        phu = list(b["phu"])
        if self.ngay_nghi(d):
            chinh = [v for v in chinh if not k["viec"][v].get("ngay_lam")] + b["nghi"]
        if hc.tre:
            chinh = [v for v in chinh if v not in ("tinh_cam", "chi_tien", "thu_tien", "gap_sep", "ky_hop_dong")]
        chinh = list(dict.fromkeys(chinh))
        return chinh, [v for v in phu if v not in chinh]

    def _chon_viec(self, d: date, tu: int = 0) -> tuple[list[str], dict[str, dict | None], bool, dict[str, str]]:
        """(việc nên nêu trong ngày, giờ của từng việc, có việc thật nổi hay không, kết luận của mọi việc)."""
        if (d, tu) not in self._chon:
            chinh, phu = self.bo_viec(d)
            ket = {v: ket_luan(self.cham(v, d)) for v in chinh + phu}

            nghi = kb()["viec_ngay"]["bo_viec"]["chung"]["nghi"]
            chinh = [v for v in chinh if v not in nghi]

            def xep(v: str):
                return v not in chinh, -self.cham(v, d)["score"]
            nen = sorted((v for v in ket if ket[v] == "nen"), key=xep)
            nen = [v for v in nen if v in chinh][:3] + [v for v in nen if v not in chinh][:1 if any(v in chinh for v in nen) else 2]
            nen, noi = nen[:3], bool(nen)
            if not nen:                     # không việc nào thật nổi: nêu một việc khá nhất, miễn là không dưới trung bình
                nen = sorted((v for v in ket if ket[v] == "duoc" and self.cham(v, d)["score"] >= 50), key=xep)[:1]
            gio: dict[str, dict | None] = {}
            hc, nghi_lam = self.hoan_canh(d), self.ngay_nghi(d)
            for v in sorted(nen, key=lambda v: len(self._khung(v, hc, nghi_lam))):      # việc ít khung giờ thì chọn trước
                gio[v] = self.chon_gio(v, d, tu, tuple(g["h"] for g in gio.values() if g))
            self._chon[d, tu] = nen, gio, noi, ket
        return self._chon[d, tu]

    def _viec(self, viec: str, d: date, gio: dict | None) -> dict:
        v, hc, r = kb()["viec_ngay"]["viec"][viec], self.hoan_canh(d), self.cham(viec, d)
        ket = ket_luan(r)
        cau = hc.cua_bang(v["cho"] if ket == "cho" and "cho" in v else v["nen"])
        ly_do = sorted((x for x in r["reasons"] if (x["tone"] < 0) == (ket == "cho")), key=lambda x: -abs(x["w"]))[:2]
        vi = " và ".join(x["ngan"] for x in ly_do) or "không có điểm nào thật nổi"
        return {"key": viec, "ten": hc.cua_bang(v["ten"]), "goi": hc.cua_bang(v["goi"]), "ket": ket, "diem": r["score"],
                "gio": gio, "lam": cau[(d.toordinal() // 2) % len(cau)],
                "vi": vi[:1].upper() + vi[1:], "ngay": self.ngay_hop_hon(viec, d) if ket == "cho" else None}

    def viec(self, d: date, gio_nay: int | None = None) -> dict:
        """Việc nên làm (tối đa 3), việc nên chờ (tối đa 3), còn lại. gio_nay: giờ hiện tại khi xem đúng hôm nay."""
        k, hc = kb()["viec_ngay"]["viec"], self.hoan_canh(d)
        tu = tu_gio(gio_nay)
        nen, gio, noi, ket = self._chon_viec(d, tu)
        nghi = kb()["viec_ngay"]["bo_viec"]["chung"]["nghi"]        # dọn nhà, đi chơi xa: chỉ rủ khi hợp, không khuyên chờ
        cho = sorted((v for v in self.bo_viec(d)[0] if ket[v] == "cho" and "cho" in k[v] and v not in nghi),
                     key=lambda v: self.cham(v, d)["score"])[:3]

        def goi(v: str) -> str:
            return hc.cua_bang(k[v]["goi"])
        return {"nen": [self._viec(v, d, gio[v]) for v in nen], "noi": noi,
                "cho": [self._viec(v, d, self.chon_gio(v, d, tu)) for v in cho],
                "duoc": [goi(v) for v in ket if ket[v] == "duoc" and v not in nen],
                "kem": [goi(v) for v in ket if ket[v] == "cho" and v not in cho and "cho" in k[v]],
                "nghi": self.ngay_nghi(d), "ket": ket}

    def gio(self, d: date, viec: dict, gio_nay: int | None = None) -> list[dict]:
        """Các giờ trong ngày kèm nhãn ngắn: hợp dùng cho việc gì, giờ kém thì tránh gì."""
        bang, hc = kb()["viec_ngay"]["gio_cung"], self.hoan_canh(d)
        tu, out = tu_gio(gio_nay), []
        nghi, di_lam = self.ngay_nghi(d), hc.viec in (None, "nhan_vien", "quan_ly") and not hc.hoc
        for g in self.cac_gio(d):
            b, ban_ngay = bang[g["cung"]], 4 <= g["h"] <= 8          # 7h–17h
            hop = next((b[x] for x, on in (("hoc_sinh", hc.hoc), ("tre", hc.tre), ("som", g["h"] == 3), ("khuya", g["h"] == 11),
                                           ("gio_lam", di_lam and ban_ngay and not nghi), ("ngoai_gio", nghi or not ban_ngay),
                                           ("doc_than", hc.doi in ("doc_than", "ly_hon")), ("khong_con", hc.con is False),
                                           ("khong_sep", hc.viec in KHONG_CO_SEP or hc.tuoi >= 60)) if on and x in b), b["hop"])
            out.append({**{x: g[x] for x in ("chi", "khung", "cung", "pos", "tone", "hoang_dao", "xung")},
                        "nhan": b["tranh"] if g["tone"] < 0 else hop,
                        "viec": [x["goi"] for x in viec["nen"] if x["gio"] and x["gio"]["h"] == g["h"]],
                        "now": gio_nay is not None and g["h"] == tu, "qua": g["h"] < tu})
        return out

    def tuan(self, d: date, so_ngay: int = 7) -> list[dict]:
        """Mỗi việc chính: ngày đẹp nhất trong tuần tới."""
        k, hc, out = kb()["viec_ngay"], self.hoan_canh(d), []
        chinh = list(dict.fromkeys(v for i in range(so_ngay) for v in self.bo_viec(d + timedelta(days=i))[0]
                                   if v not in k["bo_viec"]["chung"]["nghi"]))
        for v in chinh:
            ngay = [self.cham(v, x) for x in (d + timedelta(days=i) for i in range(so_ngay))
                    if not (k["viec"][v].get("ngay_lam") and self.ngay_nghi(x))]
            tot = max((r for r in ngay if ket_luan(r) != "cho"), key=lambda r: r["score"], default=None)
            out.append({"key": v, "ten": hc.cua_bang(k["viec"][v]["ten"]), "ngay": self._ngay(v, tot) if tot and tot["score"] >= 52 else None})
        return sorted(out, key=lambda x: (x["ngay"] is None, -(x["ngay"] or {"diem": 0})["diem"]))
