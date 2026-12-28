"""Việc hôm nay: chấm các việc thường gặp cho đúng ngày đang xem, chọn giờ, và khi chưa hợp thì chỉ ra ngày gần nhất hợp hơn.

- Điểm từng việc là điểm của «Chọn ngày» (chonngay.Picker), nên hai màn hình luôn cùng một kết luận.
- Vận giờ: cung của giờ đếm thuận từ cung lưu nhật (giờ Tý ở ngay cung ấy), can giờ theo ngũ thử độn; đã đối chiếu với thư viện iztro.
  Giờ đi vào cung có Hóa Kỵ của ngày thì hạ một bậc, có Hóa Lộc của ngày thì nâng một bậc.
- Ngày nghỉ và ngày Tết: việc không làm được thì không nêu, cũng không bảo chờ tới ngày ấy (ngaynghi.vuong).
- Câu chữ ở knowledge/viec_ngay.yaml.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import re
from datetime import date, timedelta

from .chart import Chart
from .chonngay import HOANG_DAO, HY_THAN, KHONG_CO_SEP, PURPOSES, VIEC_NHO, LichRieng, Picker, hen_duoc, ket_luan, khung_gio, pick_days, than_of
from .combos import Context
from .constants import CHI, GIO_KHUNG, m12
from .forecast import LUC_XUNG
from .interpret import kb
from .ngaynghi import BUON_BAN, mua_tet, mung_mot, ngay_nghi, ten_le, vuong

THU_NGAN = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
GIO_THUC = range(3, 12)                                       # 5h–23h
VIEC_RANH = {"don_nha", "xuat_hanh"}                          # chỉ rủ khi hợp, không khuyên chờ
TUOI_NGHI = 62                                                # từ tuổi mụ này mà chưa nói đang làm gì thì coi như đã nghỉ hưu


def tu_gio(gio_nay: int | None) -> int:
    """Chi giờ đang sống, đếm từ 0 (giờ Tý đầu ngày); từ 23h thì cả ngày đã qua."""
    return 0 if gio_nay is None else 12 if gio_nay >= 23 else (gio_nay + 1) // 2


# cung -> bộ câu cho người chăm bé trong van_ngay.yaml
BO_BE = {"Mệnh": "be_menh", "Phụ Mẫu": "be_phu_mau", "Phúc Đức": "be_phuc_duc", "Điền Trạch": "be_dien_trach", "Nô Bộc": "be_no_boc",
         "Thiên Di": "be_thien_di", "Tật Ách": "be_tat_ach"}


@dataclass
class HoanCanh:
    """Hoàn cảnh sống dùng để chọn việc và chọn câu cho đúng người."""
    tuoi: int                       # tuổi mụ
    viec: str | None = None
    doi: str | None = None
    con: bool | None = None
    quan_tam: list[str] = field(default_factory=list)
    da_noi: bool = True             # viec là do người dùng nói; False là app đoán theo tuổi, vẫn phải hỏi

    @classmethod
    def cua(cls, chart: Chart, nam_am: int, ctx: Context | None) -> "HoanCanh":
        ctx = ctx or Context()
        tuoi = nam_am - chart.lunar_year + 1
        con = {"co_con": True, "chua_co": False}.get(ctx.con_cai)
        if con is None and (tuoi < 28 or ctx.hon_nhan in ("doc_than", "dang_yeu")):
            con = False
        return cls(tuoi, ctx.cong_viec or ("nghi_huu" if tuoi >= TUOI_NGHI else None), ctx.hon_nhan, con, ctx.quan_tam, bool(ctx.cong_viec))

    @property
    def be(self) -> bool:
        """Chưa tới tuổi vào lớp 1: mọi gợi ý là cho người chăm bé."""
        return self.tuoi < 7

    @property
    def tre(self) -> bool:
        return self.tuoi < 19

    @property
    def gia(self) -> bool:
        """Từ TUOI_NGHI: không nói chuyện cha mẹ còn sống, không rủ leo trèo, bê nặng, dù còn đi làm hay không."""
        return self.tuoi >= TUOI_NGHI

    def ten_mang(self, key: str, ten: str) -> str:
        """Tên mảng công việc theo người: học hành, việc đang lo."""
        return ten if key != "cong_viec" else "Học hành" if self.hoc else "Việc đang lo" if self.viec == "nghi_huu" else ten

    @property
    def viec_gac(self) -> str:
        """Điều dân gian kiêng khởi sự, nói theo tuổi: người lớn là việc lớn, người đi học là việc mới."""
        return "việc mới" if self.tre else "việc lớn"

    @property
    def ghi(self) -> str | None:
        """Lời nói trước khi xem cho trẻ nhỏ."""
        return (f"Bé mới {self.tuoi} tuổi mụ, nên các gợi ý ở đây là cho người chăm bé. "
                "Bé ốm hoặc có hẹn tiêm, hẹn khám thì cứ đi, đừng đợi ngày tốt.") if self.be else None

    @property
    def hoc(self) -> bool:
        return self.tre or self.viec == "hoc_sinh"

    @property
    def lam_thue(self) -> bool:
        """Có ngày đi làm, ngày nghỉ rõ ràng (chưa nói đang làm gì thì coi như đi làm)."""
        return not self.hoc and self.viec in (None, "nhan_vien", "quan_ly")

    def cua_bang(self, bang: dict):
        """Lấy phần viết riêng cho hoàn cảnh này, không có thì lấy phần chung."""
        v = "hoc_sinh" if self.hoc else self.viec
        for k in ("be" if self.be else None, "tre" if self.tre else None, "lon_tuoi" if self.gia else None, v, {"quan_ly": "nhan_vien"}.get(v), self.doi):
            if k in bang:
                return bang[k]
        return bang["chung"]

    def cau_rieng(self, cung: str) -> str | None:
        """Tên bộ câu trong van_ngay.yaml (mục rieng) thay cho câu chung của cung này."""
        if self.be:
            return BO_BE.get(cung)
        if cung == "Quan Lộc":
            return "hoc" if self.hoc else {"kinh_doanh": "kinh_doanh", "tu_do": "kinh_doanh", "chua_di_lam": "tim_viec",
                                           "nghi_huu": "nghi_huu"}.get(self.viec)
        if cung == "Tài Bạch" and self.hoc:
            return "hoc_tien"
        if cung in ("Điền Trạch", "Huynh Đệ") and self.tre:
            return "tre_nha" if cung == "Điền Trạch" else "tre_anh_em"
        if self.gia and (cung == "Phụ Mẫu" or (cung == "Phu Thê" and not self.doi)):
            return "lon_tuoi" if cung == "Phụ Mẫu" else "nguoi_than"
        if cung == "Phụ Mẫu" and not self.hoc and (self.viec in KHONG_CO_SEP or self.tuoi >= 60):
            return "khong_sep"
        if cung == "Phu Thê" and self.doi in ("doc_than", "ly_hon"):
            return "doc_than"
        if cung == "Phu Thê" and self.doi == "da_ket_hon":
            return "ket_hon"
        if cung == "Tử Tức" and self.con is False:
            return "khong_con"
        return None

    def nep(self, d: date) -> str:
        """Ngày không có việc nào nổi thì cứ sống như thường, mỗi ngày một kiểu."""
        if mua_tet(d) in ("giao_thua", "tet"):
            return "cứ thong thả đón Tết"
        if self.be:
            return "cứ giữ nếp ăn ngủ như thường"
        if self.lam_thue and ngay_nghi(d):
            return "cứ nghỉ ngơi thoải mái"
        return "cứ học đều như thường" if self.hoc else "cứ làm việc thường ngày"

    def con_thieu(self) -> str | None:
        """Điều nên hỏi thêm trước tiên để gợi ý đúng việc."""
        if self.tre:
            return None
        if not self.viec or not self.da_noi:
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
        self._loi: dict = {}
        self._tot: dict = {}
        self._hon: dict = {}

    # -------- phần tính
    def cham(self, viec: str, d: date) -> dict:
        if (viec, d) not in self._diem:
            if viec not in self._pk:
                self._pk[viec] = Picker([self.chart], viec, [self.lr], goi_viec=self.hoan_canh(d).ten_mang("cong_viec", "công việc").lower())
            self._diem[viec, d] = self._pk[viec].score_day(d)
        return self._diem[viec, d]

    def hoan_canh(self, d: date) -> HoanCanh:
        return HoanCanh.cua(self.chart, self.lr.lich(d)["lunar"].year, self.ctx)

    def lam_duoc(self, viec: str, d: date) -> bool:
        return vuong(viec, d, self.hoan_canh(d)) is None

    def loi(self, viec: str, d: date) -> dict:
        """Tên việc và cách làm, chọn theo hoàn cảnh và theo ngày thường, ngày nghỉ hay mùa Tết."""
        if (viec, d) not in self._loi:
            v, hc, mua = kb()["viec_ngay"]["viec"][viec], self.hoan_canh(d), mua_tet(d)
            rieng = v.get("cuoi_nam" if mua == "giao_thua" else mua) or (v.get("nghi") if hc.lam_thue and ngay_nghi(d) else None) or {}
            bang = {k: v[k] for k in ("ten", "goi", "nen", "cho") if k in v and not (k == "cho" and mua == "tet")}
            self._loi[viec, d] = {k: hc.cua_bang(x) for k, x in {**bang, **rieng}.items()}
        return self._loi[viec, d]

    def cac_gio(self, d: date) -> list[dict]:
        """Từng giờ 5h–23h: vận giờ đi vào cung nào, thuận hay kém."""
        if d not in self._gio:
            day, t, dn = self.lr.ngay(d)
            out = []
            hoa = {h: p for h, _, p in dn.tu_hoa(t["can"])} if day else {}
            loc, ky = hoa.get("Hóa Lộc"), hoa.get("Hóa Kỵ")
            for h in GIO_THUC if day else ():
                pos = m12(day["pos"] + h)
                hd, xung = than_of(t["chi"], h) in HOANG_DAO, LUC_XUNG[h] == self.chart.year_chi
                diem = dn.diem_gio(t["can"], (t["can"] % 5 * 2 + h) % 10, pos) + (6 if hd else -4) - (14 if xung else 0)
                tone = -1 if diem < 40 else 1 if diem >= 56 else 0
                if loc != ky:
                    tone = max(-1, min(1, tone + (pos == loc) - (pos == ky)))
                out.append({"h": h, "chi": CHI[h], "khung": GIO_KHUNG[h], "cung": self.chart.palaces[pos].name, "pos": pos,
                            "hoang_dao": hd, "xung": xung, "diem": max(5, min(95, diem)), "tone": -1 if xung else tone})
            self._gio[d] = out
        return self._gio[d]

    def _khung(self, viec: str, d: date) -> tuple[int, ...]:
        return khung_gio(viec, d, self.hoan_canh(d))

    def chon_gio(self, viec: str, d: date, tu: int = 0, da_dung: tuple[int, ...] = ()) -> dict | None:
        """Giờ hợp nhất cho việc này: bỏ giờ xung tuổi, tránh giờ kém, tránh giờ đã dành cho việc khác (da_dung),
        rồi mới ưu tiên giờ hoàng đạo và giờ có vận vào đúng cung chủ việc."""
        cung, khung = PURPOSES[viec]["cung"][:2], self._khung(viec, d)
        ung = [g for g in self.cac_gio(d) if g["h"] in khung and not g["xung"]]
        con = [g for g in ung if g["h"] >= tu]
        if not ung:
            return None
        g = max(con or ung, key=lambda g: (g["tone"] >= 0, g["h"] not in da_dung, g["hoang_dao"], g["diem"] + (8 if g["cung"] in cung else 0)))
        return {"h": g["h"], "chi": g["chi"], "khung": g["khung"], "hoang_dao": g["hoang_dao"], "qua": not con, "kem": g["tone"] < 0}

    def xuat_hanh(self, d: date, tu: int = 0) -> dict | None:
        """Ba ngày Tết: giờ ra khỏi nhà hợp nhất với người này, và hướng Hỷ thần của ngày."""
        g = self.chon_gio("xuat_hanh", d, tu) if mua_tet(d) == "tet" else None
        return {"khung": g["khung"], "chi": g["chi"], "huong": HY_THAN[self.lr.lich(d)["can"]]} if g and not g["qua"] else None

    def dung_duoc(self, viec: str, d: date) -> bool:
        """Ngày có thể hẹn việc này: làm được, không phải ngày nên chờ, và đáng để hẹn tới."""
        r = self.cham(viec, d)
        return self.lam_duoc(viec, d) and ket_luan(r) != "cho" and hen_duoc(r)

    def _ngay_tot(self, viec: str, d: date) -> dict | None:
        """Chờ tới ngày nào: ngày khá nhất trong 7 ngày tới (từ 55 điểm); cả tuần không có thì ngày đầu tiên đạt trong hạn chờ;
        vẫn không có thì ngày khá nhất trong hạn ấy, miễn là hơn hôm nay rõ rệt. Hạn chờ phải thực tế: việc thường ngày không ai chờ
        quá một tuần, khoản chi lớn hai tuần, việc lớn một tháng."""
        if (viec, d) in self._tot:
            return self._tot[viec, d]
        dat, kha, trong_tet = [], [], mua_tet(d) == "tet"
        p = PURPOSES[viec]
        for i in range(1, (14 if p.get("lon") else 7 if p.get("nho") else 30) + 1):
            x = d + timedelta(days=i)
            if i > 7 and dat:
                break
            if mua_tet(x) == "tet" and not trong_tet:       # ba ngày Tết việc đổi nghĩa (gặp khách thành đi chúc Tết), không hẹn vào đó
                continue
            if self.dung_duoc(viec, x):
                kha.append(r := self.cham(viec, x))
                if r["score"] >= 55:
                    dat.append(r)
        ung = dat or [r for r in kha if r["score"] >= self.cham(viec, d)["score"] + 10]
        self._tot[viec, d] = max(ung, key=lambda r: r["score"]) if ung else None
        return self._tot[viec, d]

    def hop_hon(self, viec: str, d: date) -> dict | None:
        """Trong 7 ngày kể từ hôm nay có ngày nào hợp việc này hơn hẳn (từ 5 điểm) không."""
        if (viec, d) not in self._hon:
            tet = mua_tet(d) == "tet"
            ung = [self.cham(viec, x) for x in (d + timedelta(days=i) for i in range(1, 7)) if (tet or mua_tet(x) != "tet") and self.dung_duoc(viec, x)]
            r = max(ung, key=lambda r: r["score"], default=None)
            self._hon[viec, d] = r if r and r["score"] >= self.cham(viec, d)["score"] + 5 else None
        return self._hon[viec, d]

    def dinh(self, viec: str, d: date) -> bool:
        """Ngày hợp nhất cho việc này trong khoảng sáu ngày trước tới sáu ngày sau: mỗi đợt chỉ có một ngày như vậy."""
        nay = self.cham(viec, d)["score"]
        return self.hop_hon(viec, d) is None and not any(
            self.cham(viec, x)["score"] >= nay and self.dung_duoc(viec, x) for x in (d - timedelta(days=i) for i in range(1, 7)))

    def den_hen(self, viec: str, d: date) -> bool:
        """Mấy hôm trước đã bảo chờ việc này tới đúng hôm nay: tới ngày thì phải nhắc lại."""
        return self.dung_duoc(viec, d) and any(
            self.lam_duoc(viec, x) and ket_luan(self.cham(viec, x)) == "cho" and (r := self._ngay_tot(viec, x)) and r["date"] == d.isoformat()
            for x in (d - timedelta(days=i) for i in range(1, 31)))

    def ngay_hop_hon(self, viec: str, d: date) -> dict | None:
        r = self._ngay_tot(viec, d)
        return self._ngay(viec, r) if r else None

    def gio_viec(self, viec: str, d: date, tu: int = 0) -> dict | None:
        """Giờ hợp nhất cho việc này trong ngày, đúng giờ mà «Hôm nay» sẽ nêu nếu hôm ấy có việc này. tu: bỏ các giờ đã qua."""
        return self._chon_viec(d, tu)[1].get(viec) or self.chon_gio(viec, d, tu)

    def _ngay(self, viec: str, r: dict, tu: int = 0) -> dict:
        x = date.fromisoformat(r["date"])
        gio = self.gio_viec(viec, x, tu)
        ngan = f"{THU_NGAN[x.weekday()]} {x:%d/%m}"
        if mua_tet(x) in ("tet", "khai_xuan"):          # đầu năm ai cũng tính theo ngày âm
            ngan = f"mùng {(x - mung_mot(x.year)).days + 1}, {ngan}"
        return {"date": r["date"], "thu": r["weekday"], "ngan": ngan, "khung": gio["khung"] if gio else None,
                "diem": r["score"], "ket": ket_luan(r)}

    # -------- chọn việc và viết câu
    def bo_viec(self, d: date) -> tuple[list[str], list[str]]:
        """(việc chính, việc phụ) hợp với hoàn cảnh và với ngày làm, ngày nghỉ hay ngày Tết."""
        k, hc, mua = kb()["viec_ngay"], self.hoan_canh(d), mua_tet(d)
        ten = "be" if hc.be else "hoc_sinh" if hc.hoc else hc.viec
        if mua == "tet":
            chinh, phu = list(k["tet"].get(ten) or k["tet"]["chung"]), []
        else:
            b = k["bo_viec"].get(ten) or k["bo_viec"]["chung"]
            chinh = [*(["khai_truong"] if mua == "khai_xuan" and hc.viec in BUON_BAN else []),
                     *(k["quan_tam"][q] for q in hc.quan_tam if q in k["quan_tam"] and not hc.be), *b["chinh"], *(b["nghi"] if ngay_nghi(d) else [])]
            phu = list(b["phu"])
        if hc.tre:
            chinh = [v for v in chinh if v not in ("tinh_cam", "chi_tien", "thu_tien", "gap_sep", "ky_hop_dong")]
        elif hc.gia and not hc.doi:       # chưa biết gì về chuyện riêng thì không rủ người lớn tuổi hẹn hò
            chinh = [v for v in chinh if v != "tinh_cam"]
        chinh = [v for v in dict.fromkeys(chinh) if self.lam_duoc(v, d)]
        return chinh, [v for v in phu if v not in chinh and self.lam_duoc(v, d)]

    def _chon_viec(self, d: date, tu: int = 0) -> tuple[list[str], dict[str, dict | None], bool, dict[str, str], set[str]]:
        """(việc nên nêu trong ngày, giờ của từng việc, có việc thật nổi hay không, kết luận của mọi việc, việc tới hẹn)."""
        if (d, tu) not in self._chon:
            chinh, phu = self.bo_viec(d)
            ket = {v: ket_luan(self.cham(v, d)) for v in chinh + phu}

            chinh = [v for v in chinh if v not in VIEC_RANH]
            hen = {v for v in chinh if self.den_hen(v, d)}

            def xep(v: str):
                return v not in hen, v not in chinh, self.hop_hon(v, d) is not None, -self.cham(v, d)["score"]
            # việc phụ (dọn nhà, học thêm…) thì chỉ nêu vào đúng ngày hợp nhất của đợt, để không ngày nào cũng rủ
            nen = sorted((v for v in ket if v in hen or (ket[v] == "nen" and (v in chinh or self.dinh(v, d)))), key=xep)
            toi_da = max(3, len(hen))       # việc tới hẹn thì nêu hết
            nen = [v for v in nen if v in chinh][:toi_da] + [v for v in nen if v not in chinh][:1 if any(v in chinh for v in nen) else 2]
            nen, noi = nen[:toi_da], bool(nen)
            if not nen:                     # không việc nào thật nổi: chỉ nêu một việc nhỏ khá nhất, không rủ làm việc lớn
                nen = sorted((v for v in ket if ket[v] == "duoc" and self.cham(v, d)["score"] >= 50 and v in VIEC_NHO
                              and not PURPOSES[v].get("lon") and not self.cham(v, d)["kieng"]), key=xep)[:1]
            # giờ đã xếp cho cả ngày thì giữ nguyên, chỉ việc lỡ giờ mới xếp lại: xem trước từ hôm qua, thông báo sáng và mở app buổi trưa đều ra một giờ
            gio: dict[str, dict | None] = {v: g for v, g in self._chon_viec(d)[1].items() if g and g["h"] >= tu} if tu else {}
            for v in sorted((v for v in nen if v not in gio), key=lambda v: len(self._khung(v, d))):      # việc ít khung giờ thì chọn trước
                gio[v] = self.chon_gio(v, d, tu, tuple(g["h"] for g in gio.values() if g))
            self._chon[d, tu] = nen, gio, noi, ket, hen
        return self._chon[d, tu]

    def _viec(self, viec: str, d: date, gio: dict | None) -> dict:
        loi, r = self.loi(viec, d), self.cham(viec, d)
        ket = ket_luan(r)
        cau = loi["cho" if ket == "cho" and "cho" in loi else "nen"]
        ly_do = sorted((x for x in r["reasons"] if (x["tone"] < 0) == (ket == "cho")), key=lambda x: -abs(x["w"]))[:2]
        vi = " và ".join(x["ngan"] for x in ly_do) or "không có điểm nào thật nổi"
        return {"key": viec, "ten": loi["ten"], "goi": loi["goi"], "ket": ket, "diem": r["score"],
                "gio": gio, "lam": cau[(d.toordinal() // 2) % len(cau)],
                "vi": vi[:1].upper() + vi[1:], "ngay": self.ngay_hop_hon(viec, d) if ket == "cho" else None,
                "hon": self._ngay(viec, r) if ket != "cho" and (r := self.hop_hon(viec, d)) else None}

    def viec(self, d: date, gio_nay: int | None = None) -> dict:
        """Việc nên làm (tối đa 3, trừ khi nhiều việc cùng tới hẹn), việc nên chờ (tối đa 3), còn lại. gio_nay: giờ hiện tại khi xem đúng hôm nay."""
        tu = tu_gio(gio_nay)
        nen, gio, noi, ket, hen = self._chon_viec(d, tu)
        cho = sorted((v for v in self.bo_viec(d)[0] if ket[v] == "cho" and "cho" in self.loi(v, d) and v not in VIEC_RANH),
                     key=lambda v: self.cham(v, d)["score"])[:3]

        def goi(v: str) -> str:
            return self.loi(v, d)["goi"]

        def goi_kem(v: str) -> str:         # kèm một lý do: ngày kiêng trước, rồi tới điều nặng nhất
            xau = [x for x in self.cham(v, d)["reasons"] if x["tone"] < 0]
            vi = min(xau, key=lambda x: (not re.search(r" kiêng |Tam Nương|Nguyệt Kỵ", x["ngan"]), x["w"]), default=None)
            return f"{goi(v)} ({vi['ngan']})" if vi else goi(v)
        chinh = self.bo_viec(d)[0]
        return {"nen": [{**self._viec(v, d, gio[v]), "hen": v in hen, "dinh": self.dinh(v, d), "chinh": v in chinh and v not in VIEC_RANH} for v in nen], "noi": noi, "can": self._can(d, ket),
                "cho": [{**self._viec(v, d, self.chon_gio(v, d, tu)), "hen": False, "dinh": False, "chinh": True} for v in cho],
                "can_than": self.can_than(d, tu, {g["h"] for g in gio.values() if g}),
                "duoc": [goi(v) for v in ket if ket[v] == "duoc" and v not in nen and not self.cham(v, d)["kieng"]],
                "kem": [goi_kem(v) for v in ket if v not in cho and "cho" in self.loi(v, d)
                        and (ket[v] == "cho" or (ket[v] == "duoc" and self.cham(v, d)["kieng"]))],
                "nghi": ngay_nghi(d), "ket": ket}

    def _can(self, d: date, ket: dict[str, str]) -> str:
        """Điều trên lịch kéo điểm nhiều việc xuống nhất hôm nay («ngày hắc đạo», «trực Phá»); không phải do lịch thì trống."""
        dem: dict[str, float] = {}
        for v in ket:
            for x in self.cham(v, d)["reasons"]:
                if x["tone"] < 0:
                    ten = x["ngan"].removesuffix(" kỵ việc này")
                    dem[ten] = dem.get(ten, 0) + x["w"]
        nang = min(dem, key=dem.get, default="")
        return nang if nang.startswith(("trực ", "ngày hắc đạo", "ngày Tam Nương", "ngày Nguyệt Kỵ")) else ""

    def can_than(self, d: date, tu: int = 0, da_dung: set[int] | None = None) -> dict | None:
        """Giờ dễ vướng nhất trong ngày (7h–21h) và đúng một việc nên để ý lúc ấy: giờ đi vào cung có Hóa Kỵ của ngày trước, rồi tới giờ yếu nhất.
        da_dung: giờ đã gợi ý cho một việc thì không đem ra cảnh báo nữa."""
        day, t, dn = self.lr.ngay(d)
        bang, hc = kb()["viec_ngay"]["can_than"], self.hoan_canh(d)
        bo = set(bang) - set(BO_BE) if hc.be else {"Tài Bạch", "Phu Thê", "Tử Tức"} if hc.tre else set()
        ung = [g for g in self.cac_gio(d) if g["tone"] < 0 and 4 <= g["h"] <= 10 and g["cung"] not in bo and g["h"] not in (da_dung or ())]
        ung = [g for g in ung if g["h"] >= tu] or ung
        if not ung:
            return None
        ky = next((p for h, _, p in dn.tu_hoa(t["can"]) if h == "Hóa Kỵ"), None)
        g = min(ung, key=lambda g: (g["pos"] != ky, g["diem"]))
        b = bang[g["cung"]]
        tet, nghi = mua_tet(d) == "tet", ngay_nghi(d) and not (hc.viec in BUON_BAN and not ten_le(d))
        rieng = hc.cau_rieng(g["cung"]) or ""
        k = next((x for x, on in (("be", hc.be), ("tet_tre", tet and hc.tre), ("tet_lon_tuoi", tet and hc.gia), ("tet_nghi_huu", tet and hc.viec == "nghi_huu"),
                                  ("tet", tet and not hc.tre), ("hoc", hc.hoc), ("lon_tuoi", hc.gia), ("nghi", nghi and (g["cung"] != "Quan Lộc" or hc.lam_thue)),
                                  (rieng, True)) if on and x in b), "chung")
        return {"khung": g["khung"], "chi": g["chi"], "cung": g["cung"], "pos": g["pos"], "qua": g["h"] < tu, "ten": b["ten_be"] if hc.be else b.get(f"ten_{rieng}", b["ten"]),
                "lam": b[k][d.toordinal() % len(b[k])],
                "vi": "giờ xung tuổi bạn" if g["xung"] else f"vận giờ đi vào cung {g['cung']}, nơi có Hóa Kỵ của ngày" if g["pos"] == ky
                      else f"vận giờ đi vào cung {g['cung']} đang yếu"}

    def gio(self, d: date, viec: dict, gio_nay: int | None = None) -> list[dict]:
        """Các giờ trong ngày kèm nhãn ngắn: hợp dùng cho việc gì, giờ kém thì tránh gì."""
        bang, hc = kb()["viec_ngay"]["gio_cung"], self.hoan_canh(d)
        tu, out = tu_gio(gio_nay), []
        nghi, tet = ngay_nghi(d), mua_tet(d) == "tet"
        for g in self.cac_gio(d):
            b, ban_ngay = bang[g["cung"]], 4 <= g["h"] <= 8          # 7h–17h
            if hc.tuoi < 13:                                         # trẻ nhỏ: sớm, trưa, khuya thì ăn ngủ trước đã
                luc = {3: "som", 6: "trua", 11: "khuya"}.get(g["h"])
                b = kb()["viec_ngay"]["gio_be" if hc.be else "gio_nhi_dong"].get(luc, b)
            hop = next((b[x] for x, on in (("be", hc.be), ("tet_lon_tuoi", tet and hc.gia), ("tet", tet), ("hoc_toi", hc.hoc and not ban_ngay), ("hoc_sinh", hc.hoc), ("tre", hc.tre),
                                           ("som", g["h"] == 3), ("khuya", g["h"] == 11), ("nghi_huu", hc.viec == "nghi_huu"),
                                           ("lon_tuoi", hc.gia and not (g["cung"] == "Phu Thê" and hc.doi)),
                                           ("gio_lam", hc.lam_thue and ban_ngay and not nghi), ("ngoai_gio", nghi or not ban_ngay),
                                           ("doc_than", hc.doi in ("doc_than", "ly_hon")), ("da_ket_hon", hc.doi == "da_ket_hon"), ("khong_con", hc.con is False),
                                           ("khong_sep", hc.viec in KHONG_CO_SEP or hc.tuoi >= 60)) if on and x in b), b["hop"])
            tranh = next((b[x] for x, on in (("tranh_be", hc.be), ("tranh_tre", hc.tre), ("tranh_hoc", hc.hoc), ("tranh_nghi_huu", hc.viec == "nghi_huu"),
                                             ("tranh_lon_tuoi", hc.gia)) if on and x in b), b["tranh"])
            out.append({**{x: g[x] for x in ("chi", "khung", "cung", "pos", "tone", "hoang_dao", "xung")},
                        "nhan": tranh if g["tone"] < 0 else hop, "tranh": g["tone"] < 0,
                        "viec": [x["goi"] for x in viec["nen"] if x["gio"] and x["gio"]["h"] == g["h"]],
                        "now": gio_nay is not None and g["h"] == tu, "qua": g["h"] < tu})
        return out

    def tuan(self, d: date, so_ngay: int = 7, gio_nay: int | None = None) -> list[dict]:
        """Mỗi việc chính: ngày đẹp nhất trong tuần tới. gio_nay: giờ hiện tại; giờ tốt của hôm nay đã qua thì tính từ mai."""
        ngay_tuan, out, tu = [d + timedelta(days=i) for i in range(so_ngay)], [], tu_gio(gio_nay)
        nay = self._chon_viec(d, tu)[0]

        def con(v: str) -> bool:
            g = self.gio_viec(v, d, tu)
            return not (g and g["qua"])
        for v in dict.fromkeys(v for x in ngay_tuan for v in self.bo_viec(x)[0] if v not in VIEC_RANH):
            tot = max((self.cham(v, x) for x in ngay_tuan if (self.dung_duoc(v, x) and (x != d or con(v))) or (x == d and v in nay and con(v))),
                      key=lambda r: r["score"], default=None)
            ten = self.loi(v, date.fromisoformat(tot["date"]) if tot else d)["ten"]
            out.append({"key": v, "ten": ten, "ngay": self._ngay(v, tot, tu if tot["date"] == d.isoformat() else 0) if tot and tot["score"] >= 52 else None})
        return sorted(out, key=lambda x: (x["ngay"] is None, -(x["ngay"] or {"diem": 0})["diem"]))


def chon_ngay(charts: list[Chart], viec: str, tu: date, so_ngay: int, ctx: Context | None = None) -> dict:
    """«Chọn ngày»: chấm ngày bằng cùng một bộ luật với «Hôm nay»; xem cho một người thì có thêm giờ hợp nhất của từng ngày."""
    vn = ViecNgay(charts[0], ctx)
    res = pick_days(charts, viec, tu, so_ngay, vn.hoan_canh(tu))
    for r in res["top"]:
        gio = vn.gio_viec(viec, date.fromisoformat(r["date"])) if len(charts) == 1 else None
        r["gio"] = gio["khung"] if gio else None
    return res
