"""Trang Tết: việc cần làm có ngày có giờ, từ đầu tháng Chạp tới rằm tháng Giêng, viết riêng cho từng người.

- Việc nào đã có trong «Hôm nay» và «Chọn ngày» thì lấy điểm, ngày, giờ từ cùng một chỗ (ViecNgay, HaircutPicker), nên các mục
  không nói ngược nhau. Không xếp hai việc vào cùng một giờ, không quá hai việc một ngày; việc ở nhà xếp trước ngày về quê.
- Lễ cúng theo tục: ngày đã định sẵn hoặc có một khoảng quen dùng; app chỉ chọn trong khoảng ấy ngày hoàng đạo, ngày được nghỉ,
  và giờ hoàng đạo không xung tuổi người xem. Tục lệ và nguồn: docs/KIEM_DUYET.md.
- Tuổi xông đất ở xongdat.py; câu chữ ở knowledge/tet.yaml.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from functools import cached_property

from . import xongdat
from .cattoc import HaircutPicker
from .chart import Chart
from .chonngay import CHI, PERSONAL_FLOOR, THU, good_hours, ket_luan, traditional
from .combos import Context
from .constants import GIO_KHUNG
from .forecast import LUC_XUNG
from .interpret import kb
from .lich import ten_nam
from .ngaynghi import BUON_BAN, CONG_BO, mung_mot, ngay_nghi, ong_tao
from .viecngay import THU_NGAN, HoanCanh, ViecNgay, tu_gio

MOT = timedelta(days=1)
RAM = 14                # rằm tháng Giêng cách mùng 1 mười bốn ngày; hết hôm ấy thì chuyển sang Tết năm sau
TRUOC = 60              # hiện mục Tết trên thanh chọn từ hai tháng trước
NHA_TOI_DA = 12         # số người nhà xem tuổi xông đất trong một lần


def nam_tet(hom_nay: date) -> int:
    """Năm dương của cái Tết đang phải lo."""
    return hom_nay.year + (hom_nay > mung_mot(hom_nay.year) + RAM * MOT)


def tom_tat(hom_nay: date) -> dict:
    """Phần nhỏ cho /api/meta: có nên hiện mục Tết không, còn mấy ngày."""
    nam = nam_tet(hom_nay)
    con = (mung_mot(nam) - hom_nay).days
    return {"nam": nam, "ten": ten_nam(nam), "mung_mot": mung_mot(nam).isoformat(), "con": con, "hien": con <= TRUOC}


def am_lich(d: date) -> str:
    """«23 tháng Chạp», «mùng 4 tháng Giêng», «25/11 âm»."""
    lun = traditional(d)["lunar"]
    thang = {1: "tháng Giêng", 12: "tháng Chạp"}.get(lun.month)
    return f"{'mùng ' if lun.day <= 10 else ''}{lun.day} {thang}" if thang else f"{lun.day}/{lun.month} âm"


def _thuong(s: str) -> str:
    return s[:1].lower() + s[1:]


def _gio_dau(khung: str | None) -> int:
    return int(khung.split("h")[0]) if khung else 0


def _chi(khung: str) -> int:
    """«7h–9h hoặc 17h–19h» → chi của giờ đầu."""
    return GIO_KHUNG.index(khung.split(" hoặc ")[0])


# ---------------- Giờ cúng ----------------
GIO_LE = {      # lễ: (giờ ban ngày, giờ buổi tối) theo thứ tự ưu tiên
    "ong_tao": ((5, 6, 4, 3), (9, 10)), "tao_mo": ((4, 5, 7, 8, 3), ()), "hoa_vang": ((5, 7, 8, 4, 6), ()),
    "than_tai": ((4, 5, 3, 6), ()), "ram_gieng": ((6, 5, 4, 7, 8), (9, 10)),
}


def gio_le(le: str, d: date, vn: ViecNgay, tu: int = 0, da_dung: set[int] = frozenset()) -> list[str]:
    """Một giờ ban ngày và một giờ buổi tối, đều là giờ hoàng đạo không xung tuổi, còn chọn được thì tránh giờ «Hôm nay» đã dành cho
    việc khác. Người đi làm, đi học mà hôm ấy không được nghỉ thì giờ ban ngày là sớm trước khi đi, hoặc nghỉ trưa."""
    hc, ban = vn.hoan_canh(d), vn.gio_ban(d)
    sang, toi = GIO_LE[le]
    if (hc.lam_thue or hc.hoc) and not ngay_nghi(d):
        sang = tuple(h for h in sang if h in (3, 6))
    co = {CHI.index(h["chi"]): h["khung"] for h in good_hours(traditional(d)["chi"], [vn.chart.year_chi])}
    # tránh giờ đã có việc, nhưng không vì thế mà đẩy lễ sang 5h–7h
    chon = (sorted((h for h in khung if h in co and h >= tu and h not in da_dung), key=lambda h: h in ban or h == 3)[:1] for khung in (sang, toi))
    return [co[h] for hs in chon for h in hs]


# ---------------- Lịch Tết của một người ----------------
class KeHoach:
    def __init__(self, chart: Chart, hom_nay: date, gio_nay: int | None = None, ctx: Context | None = None):
        self.chart, self.nay, self.gio_nay, self.tu = chart, hom_nay, gio_nay, tu_gio(gio_nay)
        self.vn = ViecNgay(chart, ctx)
        self.nam = nam_tet(hom_nay)
        self.m1 = mung_mot(self.nam)
        self.hc, self.hc_moi = self.vn.hoan_canh(self.m1 - MOT), self.vn.hoan_canh(self.m1)
        self.cau = kb()["tet"]
        self.da: dict[date, set[int]] = {}          # những giờ đã có việc
        self.so: Counter[date] = Counter()          # mỗi ngày đã xếp mấy việc

    def ngay(self, tu: int, den: int) -> list[date]:
        """Các ngày trong khoảng, đếm từ mùng 1 (âm là trước Tết)."""
        return [self.m1 + i * MOT for i in range(tu, den + 1)]

    @cached_property
    def nghi(self) -> tuple[date, date]:
        """Đợt nghỉ liền nhau có mùng 1 ở trong."""
        a = b = self.m1
        while ngay_nghi(a - MOT):
            a -= MOT
        while ngay_nghi(b + MOT):
            b += MOT
        return a, b

    def _tu(self, d: date) -> int:
        return self.tu if d == self.nay else 0

    # -------- chọn ngày cho việc thường
    def _khung(self, viec: str, d: date) -> str | None:
        """Giờ của việc này, đúng giờ «Hôm nay» sẽ nêu, tránh giờ đã xếp việc khác; None là hôm ấy không còn giờ nào kịp."""
        g = self.vn.gio_viec(viec, d, self._tu(d), self.da.get(d, set())) if d >= self.nay else None
        return g["khung"] if g and not g["qua"] else None

    def _trong(self, d: date, khung: str) -> bool:
        return self.so[d] < 2 and _chi(khung) not in self.da.get(d, ())

    def _chon(self, viec: str, ung: list[date], phai: bool = False) -> dict | None:
        """Ngày hợp nhất trong khoảng và một ngày dự phòng. Cả khoảng không có ngày nào đáng gọi là hợp thì lấy ngày đỡ nhất
        (tam); việc trước sau cũng phải làm (phai) thì cả khoảng toàn ngày nên chờ vẫn lấy."""
        co = {d: k for d in ung if self.vn.lam_duoc(viec, d) and (k := self._khung(viec, d))}
        co = {d: k for d, k in co.items() if self._trong(d, k)} or {d: k for d, k in co.items() if _chi(k) not in self.da.get(d, ())} \
            or ({d: None for d in co} if phai else {})          # sát ngày quá, giờ nào cũng đã kín: việc phải làm thì lúc nào rảnh cứ làm
        cham = {d: self.vn.cham(viec, d) for d in co}

        def diem(d: date):
            return cham[d]["score"], -abs((d - self.m1).days)
        dat = [d for d in co if self.vn.dung_duoc(viec, d)]
        do = [d for d in co if not cham[d]["xung"] and not cham[d]["kieng"] and ket_luan(cham[d]) != "cho"]
        con = dat or [d for d in do if not cham[d]["van_rieng_thap"]] or do or (list(co) if phai else [])
        if not con:
            return None
        d = max(con, key=diem)
        khac = max((x for x in dat if abs((x - d).days) >= 2 and cham[x]["score"] >= 50), key=diem, default=None)
        return {"d": d, "khung": co[d], "tam": not dat, "khac": f"{self.ngan(khac)}, {co[khac]}" if khac and co[khac] else None}

    def _vi(self, viec: str, d: date, tam: bool) -> str:
        """Hai lý do nặng nhất, như phần «Vì» ở mục Hôm nay. Ngày tạm được thì nói thẳng điều còn vướng."""
        ly = sorted(self.vn.cham(viec, d)["reasons"], key=lambda x: -abs(x["w"]))
        if tam:
            xau = next((x["ngan"] for x in ly if x["tone"] < 0), "")
            return "không có ngày thật hợp, hôm này đỡ nhất" + (f"; còn vướng: {xau}" if xau else "")
        return " và ".join([x["ngan"] for x in ly if x["tone"] > 0][:2]) or "ngày bình thường, không vướng điều kiêng nào"

    def ngan(self, d: date) -> str:
        return f"{THU_NGAN[d.weekday()]} {d:%d/%m}"

    # -------- từng dòng của lịch
    def _dong(self, key: str, d: date, khung: str | None, vi: str = "", doan: str = "truoc", khac: str | None = None) -> dict:
        v, hc = self.cau["viec"][key], self.hc_moi if d >= self.m1 else self.hc
        ghi = hc.cua_bang(v["ghi"])
        if khung:
            self.da.setdefault(d, set()).update(GIO_KHUNG.index(k) for k in khung.split(" hoặc "))
            self.so[d] += 1
            ghi = next(x for x in (f"{ghi} {khung}", f"{ghi} {khung.split(' hoặc ')[0]}", ghi) if len(x) <= 30)
        return {"key": key, "doan": doan, "ten": hc.cua_bang(v["ten"]), "date": d.isoformat(), "thu": THU[d.weekday()], "am": am_lich(d),
                "khung": khung, "lam": hc.cua_bang(v["lam"]), "vi": vi, "khac": khac, "luu_y": None, "ghi": ghi}

    def _viec(self, key: str, viec: str, ung: list[date], doan: str = "truoc", phai: bool = False) -> dict | None:
        x = self._chon(viec, ung, phai)
        if not x:
            return None
        dong, kem = self._dong(key, x["d"], x["khung"], self._vi(viec, x["d"], x["tam"]), doan, x["khac"]), self.cau["viec"][key].get("kem")
        return {**dong, "lam": self.hc.cua_bang(kem)} if x["tam"] and kem else dong

    def _le(self, key: str, ung: list[date], doan: str) -> dict | None:
        """Lễ cúng: ngày hoàng đạo, được nghỉ, không xung tuổi, vận riêng không thấp; bằng nhau thì ngày quen dùng nhất (đứng trước)."""
        hc = self.hc_moi if doan != "truoc" else self.hc
        ban, chi = hc.lam_thue or hc.hoc, self.chart.year_chi
        gio = {d: gio_le(key, d, self.vn, self._tu(d), self.da.get(d, set())) for d in ung if d >= self.nay}
        ung = [d for d in gio if gio[d] or d > self.nay]
        if not ung:
            return None

        def co(d: date) -> tuple:
            day, t, _ = self.vn.lr.ngay(d)
            return bool(gio[d]), LUC_XUNG[t["chi"]] != chi, ngay_nghi(d) or not ban, t["hoang_dao"], bool(day) and day["score"] >= PERSONAL_FLOOR
        d = max(ung, key=lambda d: (co(d), -ung.index(d)))
        _, xung, nghi, hd, _ = co(d)
        vi = [x for x, on in (("ngày hoàng đạo", hd), ("đúng ngày nghỉ", nghi and ban), ("không xung tuổi bạn", xung)) if on]
        return self._dong(key, d, " hoặc ".join(gio[d]) or None, ", ".join(vi) if len(ung) > 1 else "giờ hoàng đạo, không xung tuổi bạn" if gio[d] else "", doan)

    def _tao_mo(self, tao: date, ve: dict | None) -> dict | None:
        """Mộ gần nhà thì đi trước ngày về quê; mộ ở quê thì phải về tới nơi đã."""
        het = date.fromisoformat(ve["date"]) if ve else self.m1 - MOT
        x = self._le("tao_mo", [d for d in self.ngay(-15, -1) if tao - 3 * MOT <= d < het], "truoc")
        if x and ve:
            sau = next(((d, g) for d in self.ngay(-15, -1) if d >= het for g in gio_le("tao_mo", d, self.vn)
                        if d > het or _gio_dau(g) > _gio_dau(ve["khung"])), None)
            if sau:
                x["luu_y"] = f"Mộ ở quê thì để sau khi về tới nơi: {self.ngan(sau[0])}, {sau[1]}."
        return x

    def _cat_toc(self, het: date) -> dict | None:
        ung, hc = [d for d in self.ngay(-14, -2) if self.nay <= d < het], self.hc
        for x in HaircutPicker(self.chart, "thuong").run(ung[0], len(ung))["top"] if ung else ():
            d = date.fromisoformat(x["date"])
            ban = (hc.lam_thue or hc.hoc) and not hc.be and not ngay_nghi(d)
            gio = {CHI.index(h["chi"]): h["khung"] for h in x["hours"]}
            tranh = self.vn.gio_ban(d)
            khung = next((gio[h] for h in sorted((9, 10) if ban else (5, 7, 8, 4) if hc.be else (5, 7, 8, 9), key=lambda h: h in tranh)
                          if h in gio and h >= self._tu(d) and self._trong(d, gio[h])), None)
            if khung and not x["avoid"]:
                vi = [t for t, on in (("Ngọc Hạp Ký ghi là ngày tốt để cắt tóc", x["ngoc_hap"]), ("ngày hoàng đạo", x["hoang_dao"])) if on]
                return self._dong("cat_toc", d, khung, " và ".join(vi) or "điểm cắt tóc cao nhất trong hai tuần cuối năm")
        return None

    def _giao_thua(self) -> dict:
        d, chi = self.m1 - MOT, (self.nam + 8) % 12
        x = self._dong("giao_thua", d, "23h–1h", "tháng Chạp này chỉ có 29 ngày nên không có 30 Tết" if traditional(d)["lunar"].day == 29 else "", "tet")
        return {**x, "lam": x["lam"].format(chi=CHI[chi], hanh_khien=self.cau["hanh_khien"][chi])}

    def _mung(self, i: int) -> dict | None:
        """Mùng 1, 2, 3: giờ ra khỏi nhà và hướng, giờ đi chúc Tết, khai bút cho người đi học, giờ cần để ý."""
        d = self.m1 + i * MOT
        if d < self.nay:
            return None
        vn, hc, tu = self.vn, self.hc_moi, self._tu(d)
        lon = not hc.tre                            # người còn nhỏ đi theo giờ của bố mẹ, chỉ có giờ khai bút và giờ cần để ý
        xh, dong = vn.xuat_hanh(d, tu), []          # [(giờ, tên việc, lời thêm)]
        if i == 0 and lon:
            toi = CHI.index(xh["chi"]) if xh else 5
            gio = [h for x in good_hours(traditional(d)["chi"], [self.chart.year_chi]) if max(3, tu) <= (h := CHI.index(x["chi"])) <= toi]
            dong += [(gio[-1], "Đón người xông đất", "")] if gio else []
        if hc.hoc and i == self._ngay_khai_but and (g := vn.gio_viec("hoc_tap", d, tu)) and not g["qua"] and not g["kem"]:
            dong.append((g["h"], vn.loi("hoc_tap", d)["ten"], ""))
        if xh:
            r = [vn.cham("xuat_hanh", self.m1 + k * MOT) for k in range(3)]
            xa = ket_luan(r[i]) != "cho" and not r[i]["kieng"] and not r[i]["xung"]
            xau = min((x for x in r[i]["reasons"] if x["tone"] < 0), key=lambda x: x["w"], default=None)
            them = "hợp đi xa nhất trong ba ngày" if xa and r[i]["score"] == max(x["score"] for x in r) else \
                "" if xa else f"chỉ nên đi gần ({xau['ngan']})" if xau else "chỉ nên đi gần"
            dong.append((CHI.index(xh["chi"]), f"Ra khỏi nhà về hướng {xh['huong']}", them))
        if lon and (g := vn.gio_viec("gap_go", d, tu)) and not g["qua"] and not g["kem"]:
            dong.append((g["h"], vn.loi("gap_go", d)["ten"], ""))
        gop: dict[int, dict] = {}                   # hai việc rơi vào một giờ thì làm liền nhau trong một lượt
        for h, ten, them in sorted(dong, key=lambda x: x[0]):
            cu = gop.get(h, {"ten": "", "them": ""})
            gop[h] = {"khung": GIO_KHUNG[h], "ten": f"{cu['ten']}, rồi {_thuong(ten)}" if cu["ten"] else ten, "them": cu["them"] or them, "de_y": False}
        self.da.setdefault(d, set()).update(gop)
        c = vn.viec(d, self.gio_nay if d == self.nay else None)["can_than"]
        if c and not c["qua"] and (h := CHI.index(c["chi"])) not in gop:
            gop[h] = {"khung": c["khung"], "ten": f"Để ý {c['ten']}", "them": _thuong(c["lam"]), "de_y": True}
        return {"key": f"mung_{i + 1}", "doan": "tet", "ten": f"Mùng {i + 1} Tết", "date": d.isoformat(), "thu": THU[d.weekday()], "am": am_lich(d),
                "khung": None, "lam": hc.cua_bang(self.cau["mung"][i]), "vi": "", "khac": None, "luu_y": None, "dong": [gop[h] for h in sorted(gop)],
                "ghi": (ghi := f"Xuất hành {xh['khung']}, {xh['huong']}" if xh else None),
                "tom": ghi or ("Giờ xuất hành đẹp của hôm nay đã qua" if lon else "Đi theo giờ của bố mẹ")}

    @cached_property
    def _ngay_khai_but(self) -> int:
        """Ngày hợp việc học nhất trong ba ngày Tết."""
        return max(range(3), key=lambda i: (self.vn.cham("hoc_tap", self.m1 + i * MOT)["score"], -i))

    def _ra_gieng(self, key: str, viec: str, ung: list[date]) -> dict | None:
        """Việc sau đợt nghỉ: ngày hợp mà rơi ngay ba hôm đầu thì lời dặn phải khác."""
        x = self._viec(key, viec, ung, "gieng")
        return {**x, "lam": self.hc_moi.cua_bang(self.cau["viec"][key]["som"])} if x and x["date"] <= (self.nghi[1] + 3 * MOT).isoformat() else x

    def _mo_ban(self, ung: list[date]) -> dict | None:
        x = self._viec("mo_ban", "khai_truong", ung, "gieng", True)
        if not x:
            return None
        ghi = [self.hc_moi.cua_bang(self.cau["viec"]["mo_ban"]["yeu"])] if self.vn.cham("khai_truong", date.fromisoformat(x["date"]))["thang_yeu"] else []
        ghi += [self.cau["mo_hang_nam"][self.nam]] if self.nam in self.cau["mo_hang_nam"] else []
        return {**x, "luu_y": " ".join(ghi) or None, "quen": self._ngay_quen(x["date"])}

    def _ngay_quen(self, chon: str) -> list[dict]:
        """Những ngày nhiều nơi hay mở hàng, xét cho đúng người này; bỏ ngày đã được chọn."""
        ra = []
        for n in (4, 6, 8, 9, 10):
            d = self.m1 + (n - 1) * MOT
            if d.isoformat() == chon or d < self.nay:
                continue
            r = self.vn.cham("khai_truong", d)
            cho = ket_luan(r) == "cho" or r["xung"] or r["kieng"]
            ly = [x for x in sorted(r["reasons"], key=lambda x: -abs(x["w"])) if (x["tone"] < 0) == (cho or r["score"] < 50)]
            ra.append({"ngay": f"Mùng {n}", "ngan": self.ngan(d), "diem": r["score"], "ket": "cho" if cho else "duoc",
                       "vi": "ngày xung tuổi bạn" if r["xung"] else ly[0]["ngan"] if ly else ""})
        return ra

    # -------- ghép lại
    def cac_viec(self) -> list[dict]:
        """Xếp theo thứ tự giữ chỗ: lễ có ngày cố định (giờ phải trùng với lời nhắc sáng), ngày về quê, rồi tới các việc còn lại."""
        hc, viec, N = self.hc, self.hc.viec, self.ngay
        ban = hc.lam_thue or hc.hoc                 # có ngày đi làm, đi học và ngày nghỉ rõ ràng
        lon, buon, tao = not hc.tre, viec in BUON_BAN and not hc.hoc, ong_tao(self.nam)
        truoc = -3 if ban else -5                   # việc bên ngoài phải xong trước khi mọi người nghỉ

        def nghi(ds: list[date]) -> list[date]:
            return [d for d in ds if ngay_nghi(d)] if ban else ds
        ra: list[dict | None] = [self._le("ong_tao", [tao], "truoc"), self._le("ram_gieng", [self.m1 + RAM * MOT], "gieng")] if lon else []
        if buon:
            ra.append(self._le("than_tai", [self.m1 + 9 * MOT], "gieng"))
        ve = self._viec("ve_que", "xuat_hanh", [d for d in N(-6, -1) if d >= self.nghi[0]] if ban else N(-4, -1), phai=True) if lon else None
        het = date.fromisoformat(ve["date"]) if ve else self.m1             # việc ở nhà phải xong trước ngày về quê
        ra.append(ve)
        if lon:
            if hc.lam_thue:
                ra.append(self._viec("chot_viec", "gap_sep", N(-28, truoc)))
            elif buon:
                ra.append(self._viec("ky_don", "ky_hop_dong", N(-30, truoc)))
            elif viec == "chua_di_lam":
                ra.append(self._viec("nop_ho_so", "phong_van", N(-30, -6)))
            if hc.lam_thue or buon:
                ra.append(self._viec("thu_tien", "thu_tien", N(-30, truoc)))
            if viec == "kinh_doanh":
                ra.append(self._viec("nhap_hang", "chi_tien", N(-35, -12)))
            elif viec != "chua_di_lam":
                ra.append(self._viec("mua_lon", "chi_tien", N(-28, truoc)))
            ra.append(self._viec("bieu_tet", "gap_go", nghi(N(-21, truoc))))
            ra.append(self._tao_mo(tao, ve))
        if not hc.be:
            nha = [d for d in N(-9, -1) if d < het]             # không còn ngày nghỉ nào trước hôm về quê thì dọn vào buổi tối
            ra.append(next((x for ung in (nghi(nha), nha, N(-9, -1)) if (x := self._viec("don_nha", "don_nha", ung, phai=True))), None))
        ra.append(self._cat_toc(het))
        if lon and self.m1 > self.nay:
            ra.append(self._giao_thua())
        ra += [self._mung(i) for i in range(3)]
        if buon:
            ra += [self._viec("lay_ngay", "khai_truong", N(0, 2), "tet"), self._mo_ban(N(3, 11))]
        if lon:
            ra.append(self._le("hoa_vang", N(2, 4), "gieng"))
        dau = [self.nghi[1] + i * MOT for i in range(1, 20)]
        if hc.lam_thue:
            ra.append(self._ra_gieng("de_xuat", "gap_sep", dau))
        elif hc.hoc:
            ra.append(None if hc.be else self._ra_gieng("hoc_lai", "hoc_tap", dau))
        elif viec == "chua_di_lam":
            ra.append(self._ra_gieng("tim_viec", "phong_van", dau))
        elif viec == "nghi_huu":
            ra.append(self._viec("hop_mat", "gap_go", N(4, 21), "gieng"))
        return sorted((x for x in ra if x), key=lambda x: (("truoc", "tet", "gieng").index(x["doan"]), x["date"], not x["key"].startswith("mung"), _gio_dau(x["khung"])))

    def tom(self) -> dict:
        (a, b), gt = self.nghi, self.m1 - MOT
        return {**tom_tat(self.nay), "menh": xongdat.Tuoi(self.nam).menh[0], "chi": CHI[(self.nam + 8) % 12], "mung_mot_thu": THU[self.m1.weekday()],
                "giao_thua": {"date": gt.isoformat(), "thu": THU[gt.weekday()], "chap": traditional(gt)["lunar"].day},
                "nghi": {"tu": a.isoformat(), "den": b.isoformat(), "so": (b - a).days + 1, "chinh_thuc": "Tết Nguyên đán" in CONG_BO.get(self.nam, {})}}


def ke_hoach(chart: Chart, hom_nay: date, gio_nay: int | None = None, ctx: Context | None = None) -> dict:
    """Lịch Tết riêng của một người, tính từ hôm nay: việc đã qua thì không còn hiện. Chưa sinh thì ValueError."""
    if chart.solar > hom_nay:
        raise ValueError("Ngày sinh này còn ở phía trước, chưa xem lịch Tết được")
    k = KeHoach(chart, hom_nay, gio_nay, ctx)
    ten = (chart.inp.name or "").split()
    ghi = None
    if k.hc.tre:
        ghi = f"Đây là phần của riêng {'bé' if k.hc.be else ten[-1] if ten else 'người còn nhỏ'}. Việc cúng lễ, mua sắm, giờ đi lại của cả nhà thì xem ở hồ sơ người lớn."
        ghi += " Đi đường xa với bé thì cứ một tiếng rưỡi dừng một lần, mang đủ sữa, tã và áo ấm." if k.hc.be else ""
    return {"tet": k.tom(), "ghi": ghi, "viec": k.cac_viec(), "kieng": k.cau["kieng"], "thieu_viec": k.hc.con_thieu() == "cong_viec"}


def xong_dat(chu_nam: int, hom_nay: date, nha: list[tuple[str, int]] = ()) -> dict:
    """Tuổi xông đất cho một gia chủ, kèm giờ hoàng đạo sáng mùng 1 không xung tuổi gia chủ. Gia chủ chưa sinh thì ValueError."""
    nam = nam_tet(hom_nay)
    if chu_nam >= nam:
        raise ValueError(f"Năm sinh của gia chủ phải trước Tết {ten_nam(nam)}")
    m1 = mung_mot(nam)
    co = {CHI.index(h["chi"]): h["khung"] for h in good_hours(traditional(m1)["chi"], [xongdat.Tuoi(chu_nam).chi])}
    return {**xongdat.xong_dat(chu_nam, nam, nha), "gio": [co[h] for h in range(3, 7) if h in co], "mung_mot": m1.isoformat(), "mung_mot_thu": THU[m1.weekday()]}


# ---------------- Hỏi AI ----------------
def cho_ai(chart: Chart, hom_nay: date, ctx: Context | None = None) -> dict:
    """Căn cứ khi người dùng hỏi AI chuyện Tết: đúng những ngày, giờ, tuổi mà trang Tết đang hiện."""
    k = ke_hoach(chart, hom_nay, None, ctx)

    def dong(x: dict) -> str:
        gio = "; ".join(f"{z['khung']} {_thuong(z['ten'])}" for z in x["dong"]) if "dong" in x else x["khung"]
        return f"{x['ten']}: {x['thu']} {date.fromisoformat(x['date']):%d/%m} ({x['am']})" + (f", {gio}" if gio else "")
    m1 = date.fromisoformat(k["tet"]["mung_mot"])
    ra = {"nam_moi": f"{k['tet']['ten']}, mùng 1 là {k['tet']['mung_mot_thu']} {m1:%d/%m/%Y}", "viec_cua_nguoi_hoi": [dong(x) for x in k["viec"]]}
    if KeHoach(chart, hom_nay, None, ctx).hc.tre:
        return ra
    x = xong_dat(chart.lunar_year, hom_nay)
    ten = {b["nam"]: f"{b['ten']} {b['nam']}" for b in x["bang"]}
    return {**ra, "xong_dat_neu_nguoi_hoi_la_gia_chu": {
        "tuoi_hop_xep_tu_hop_nhat": [ten[n] for m in ("rat_hop", "hop", "duoc") for n in x["goi_y"][m]][:8] or ["không có tuổi thật hợp"],
        "tuoi_nen_tranh": [f"tuổi {v['chi']} ({', '.join(v['vi'])})" for v in x["tranh"]],
        "gio_dep_sang_mung_1": x["gio"], "nho_noi": "Tuổi chỉ là tục cho vui nhà, người vui vẻ và thân với nhà quan trọng hơn. Xem đủ ở mục Hôm nay › Tết."}}


# ---------------- Thông báo sáng ----------------
def nhac_le(vn: ViecNgay, d: date, gio: int, da_ghi: str = "") -> list[list[str]]:
    """Câu báo lễ Tết cho người lớn: [câu đầy đủ, câu ngắn]. da_ghi: những ngày người dùng tự ghi hôm ấy, để không báo hai lần."""
    m1, tao = mung_mot(d.year), ong_tao(d.year)
    if not tao - MOT <= d <= m1 + RAM * MOT or (hc := vn.hoan_canh(d)).tre:
        return []

    def gio_cung(le: str, x: date) -> str:
        return " hoặc ".join(gio_le(le, x, vn, tu_gio(gio) if x == d else 0))
    da_ghi, ra = da_ghi.lower(), []
    if d in (tao - MOT, tao) and "táo" not in da_ghi and (g := gio_cung("ong_tao", tao)):
        luc = "Hôm nay" if d == tao else "Mai"
        ra.append([f"{luc} 23 tháng Chạp, nhà cúng ông Táo thì giờ đẹp là {g}.", f"{luc} cúng ông Táo, giờ đẹp {g}."])
    if d == m1 - MOT and "giao thừa" not in da_ghi:
        ra.append(["Đêm nay giao thừa, nhà có cúng thì từ 23h, ngoài trời trước, trong nhà sau.", "Đêm nay cúng giao thừa từ 23h."])
    if d == m1 + (RAM - 1) * MOT and "rằm" not in da_ghi and (g := gio_cung("ram_gieng", m1 + RAM * MOT)):
        ra.append([f"Mai rằm tháng Giêng, nhà có cúng thì giờ đẹp là {g}.", f"Mai rằm tháng Giêng, giờ đẹp {g}."])
    if d == m1 + 8 * MOT and hc.viec in BUON_BAN and "thần tài" not in da_ghi and (g := gio_cung("than_tai", m1 + 9 * MOT)):
        ra.append([f"Mai mùng 10 vía Thần Tài, giờ đẹp {g}."])
    return ra
