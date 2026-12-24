"""Chọn ngày tốt theo lá số riêng.

Kết hợp 2 tầng:
  A. Lịch truyền thống: ngày Hoàng đạo/Hắc đạo (12 thần), 12 Trực (theo tiết khí), Tam Nương, Nguyệt Kỵ.
  B. Lá số từng người: xung/hợp tuổi, cung lưu nhật rơi vào cung liên quan đến việc cần làm,
     Tứ Hóa theo can ngày rơi vào cung liên quan, điểm vận tháng.
Kết quả: điểm từng ngày + lý do dạng "vì … nên …" + giờ hoàng đạo hợp tuổi.
"""
from __future__ import annotations

import math
from datetime import date, timedelta

from .chart import Chart
from .constants import CAN, CHI, CUNG, GIO_KHUNG, m12, tam_hop_group
from .forecast import LUC_HOP, LUC_XUNG, NGUYET_KY, TAM_NUONG, DiemNgay, day_forecast, month_forecast
from .lunar import _sun_longitude, default_tz, jd_from_date, solar_to_lunar
from .schools import HOA_NAMES

THAN = ["Thanh Long", "Minh Đường", "Thiên Hình", "Chu Tước", "Kim Quỹ", "Thiên Đức",
        "Bạch Hổ", "Ngọc Đường", "Thiên Lao", "Huyền Vũ", "Tư Mệnh", "Câu Trận"]
HOANG_DAO = {"Thanh Long", "Minh Đường", "Kim Quỹ", "Thiên Đức", "Ngọc Đường", "Tư Mệnh"}
TRUC = ["Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp", "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế"]
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
CAN_XUNG = {0: 6, 6: 0, 1: 7, 7: 1, 2: 8, 8: 2, 3: 9, 9: 3}

# Ghép lịch với vận riêng: vận riêng (điểm ngày theo lá số, như tab «Hôm nay») chiếm 40% phần chênh so với 50;
# vận riêng dưới 40 thì ngày không được xếp «tốt nhất» và điểm bị chặn ở mức «bình» — để hai tab không nói ngược nhau.
PERSONAL_WEIGHT = 0.4
CUNG_CHU = 0.3          # việc lớn: phần của cung chủ việc trong ngày, để không khuyên ký tiền bạc đúng hôm cung ấy yếu
PERSONAL_FLOOR = 40
LOW_PERSONAL_CAP = 55



def personal_day_score(day_score: int, xung: bool) -> int:
    """Vận riêng trong ngày — CÙNG một con số ở tab «Hôm nay» và trong «Chọn ngày»."""
    return max(5, day_score - 6) if xung else day_score


# Trực hợp / kỵ từng việc: lấy theo «Khâm định Hiệp Kỷ Biện Phương Thư» quyển 11, đối chiếu bốn trang lịch tiếng Việt.
# Hai bên trái nhau thì để trung tính. ky_can, ky_chi: ngày cổ thư dặn tránh đúng việc ấy (Bành Tổ bách kỵ).
# nho: việc thường ngày, chấm chủ yếu theo cung của việc trên lá số; hai cung đầu là cung chính và cung phụ.
PURPOSES = {
    "cuoi_hoi": {"label": "Cưới hỏi, ăn hỏi", "cung": ["Phu Thê", "Mệnh", "Phúc Đức"], "ky_chi": 11,
                 "good": {"Định", "Thành"}, "bad": {"Trừ", "Bình", "Phá", "Nguy", "Thu", "Bế"}},
    "khai_truong": {"label": "Khai trương, mở hàng", "cung": ["Tài Bạch", "Quan Lộc", "Mệnh"],
                    "good": {"Mãn", "Thành", "Khai"}, "bad": {"Trừ", "Bình", "Chấp", "Phá", "Nguy", "Thu", "Bế"}},
    "ky_hop_dong": {"label": "Ký hợp đồng, giao dịch", "cung": ["Quan Lộc", "Tài Bạch", "Nô Bộc"],
                    "good": {"Mãn", "Định", "Thành"}, "bad": {"Phá", "Nguy", "Thu", "Bế"}},
    "dong_tho": {"label": "Động thổ, xây sửa nhà", "cung": ["Điền Trạch", "Mệnh"],
                 "good": {"Định", "Chấp", "Thành", "Khai"}, "bad": {"Kiến", "Bình", "Phá", "Nguy", "Thu", "Bế"}},
    "nhap_trach": {"label": "Nhập trạch, chuyển nhà", "cung": ["Điền Trạch", "Phúc Đức"],
                   "good": {"Mãn", "Định", "Thành", "Khai"}, "bad": {"Bình", "Chấp", "Phá", "Nguy", "Bế"}},
    "xuat_hanh": {"label": "Xuất hành, đi xa", "cung": ["Thiên Di", "Mệnh"], "ky_chi": 5,
                  "good": {"Kiến", "Trừ", "Thành", "Khai"}, "bad": {"Bình", "Chấp", "Phá", "Nguy", "Thu", "Bế"}},
    "phong_van": {"label": "Phỏng vấn, nhận chức, thi cử", "cung": ["Quan Lộc", "Mệnh", "Phụ Mẫu"],
                  "good": {"Kiến", "Thành", "Khai"}, "bad": {"Mãn", "Bình", "Phá", "Thu", "Bế"}},
    "gap_sep": {"label": "Gặp cấp trên, xin duyệt", "cung": ["Quan Lộc", "Phụ Mẫu"], "nho": True,
                "good": {"Mãn", "Định", "Thành", "Khai"}, "bad": {"Bình", "Phá", "Thu", "Bế"}},
    "gap_go": {"label": "Gặp gỡ, nhờ vả, gặp khách", "cung": ["Nô Bộc", "Thiên Di"], "nho": True, "ky_chi": 9,
               "good": {"Mãn", "Định", "Thành", "Khai"}, "bad": {"Bình", "Phá", "Thu", "Bế"}},
    "thu_tien": {"label": "Thu tiền, đòi nợ, báo giá", "cung": ["Tài Bạch", "Nô Bộc"], "nho": True,
                 "good": {"Mãn", "Định", "Thành", "Thu"}, "bad": {"Bình", "Phá"}},
    "chi_tien": {"label": "Mua món lớn, chi khoản lớn", "cung": ["Tài Bạch", "Điền Trạch"], "nho": True, "ky_can": 0,
                 "good": {"Mãn", "Thành"}, "bad": {"Kiến", "Bình", "Chấp", "Phá", "Thu", "Bế"}},
    "tinh_cam": {"label": "Hẹn hò, chuyện tình cảm", "cung": ["Phu Thê", "Phúc Đức"], "nho": True, "ky_chi": 9,
                 "good": {"Định", "Thành", "Khai"}, "bad": {"Bình", "Phá", "Thu", "Bế"}},
    "hoc_tap": {"label": "Nhập học, bắt đầu học thứ mới", "cung": ["Quan Lộc", "Phụ Mẫu"], "nho": True,
                "good": {"Kiến", "Định", "Thành", "Khai"}, "bad": set()},
    "don_nha": {"label": "Dọn nhà, sửa chữa nhỏ", "cung": ["Điền Trạch", "Tật Ách"], "nho": True,
                "good": {"Trừ", "Mãn", "Bình", "Phá", "Bế"}, "bad": set()},
}
KY_CAN = {0: "ngày can Giáp kiêng xuất tiền"}
KY_CHI = {5: "ngày Tỵ kiêng đi xa", 9: "ngày Dậu kiêng họp khách", 11: "ngày Hợi kiêng cưới gả"}

# Điểm cộng trừ của phần lịch: việc lớn theo đủ kiêng kỵ, việc thường ngày thì nhẹ hơn
LICH_LON = {"hoang_dao": 10, "hac_dao": -8, "hop": 12, "ky": -15, "tam_nuong": -12, "nguyet_ky": -10, "bach_ky": -6,
            "xung": -14, "xung_nang": -22, "hop_tuoi": 6}
LICH_NHO = {"hoang_dao": 5, "hac_dao": -4, "hop": 11, "ky": -11, "tam_nuong": -4, "nguyet_ky": -4, "bach_ky": -6,
            "xung": -11, "xung_nang": -16, "hop_tuoi": 6}
NEN, CHO = 65, 40       # từ 65 điểm là «nên», dưới 40 là «nên chờ ngày khác»
MANG_NHO = 1.6          # hệ số cung chủ việc của việc thường ngày, chỉnh để trung bình khoảng 50, độ lệch khoảng 15 như các điểm khác


def tiet_month_chi(d: date) -> int:
    """Chi của tháng theo tiết khí (tháng Dần bắt đầu từ Lập Xuân, kinh độ Mặt Trời 315°)."""
    tz = default_tz(d.year)
    jd = jd_from_date(d.day, d.month, d.year) - tz / 24  # giữa trưa giờ địa phương
    deg = math.degrees(_sun_longitude(jd)) % 360
    return (2 + int(((deg - 315) % 360) // 30)) % 12


def than_of(base_chi: int, chi: int) -> str:
    start = ((base_chi - 2) % 6) * 2  # Dần Thân khởi Tý, Mão Dậu khởi Dần, ...
    return THAN[(chi - start) % 12]


def traditional(d: date) -> dict:
    tz = default_tz(d.year)
    lun = solar_to_lunar(d.day, d.month, d.year, tz)
    jd = jd_from_date(d.day, d.month, d.year)
    can, chi = (jd + 9) % 10, (jd + 1) % 12
    month_chi = (lun.month + 1) % 12
    than = than_of(month_chi, chi)
    truc = TRUC[(chi - tiet_month_chi(d)) % 12]
    return {"lunar": lun, "can": can, "chi": chi, "than": than, "hoang_dao": than in HOANG_DAO, "truc": truc,
            "tam_nuong": lun.day in TAM_NUONG, "nguyet_ky": lun.day in NGUYET_KY}


def good_hours(day_chi: int, year_chis: list[int]) -> list[dict]:
    out = []
    for h in range(12):
        t = than_of(day_chi, h)
        if t in HOANG_DAO and all(LUC_XUNG[h] != y for y in year_chis):
            out.append({"chi": CHI[h], "khung": GIO_KHUNG[h], "than": t})
    return out


def ket_luan(r: dict) -> str:
    """nen / duoc / cho: cùng một ngưỡng cho «Chọn ngày» và «Việc hôm nay»."""
    if r["hard_bad"] or r["score"] < CHO:
        return "cho"
    return "nen" if r["score"] >= NEN else "duoc"


class LichRieng:
    """Phần tính chung của một lá số, giữ lại để hỏi nhiều ngày, nhiều việc liền nhau mà không tính lại."""

    def __init__(self, chart: Chart):
        self.chart = chart
        self._lich: dict = {}
        self._thang: dict = {}
        self._nam: dict = {}

    def lich(self, d: date) -> dict:
        if d not in self._lich:
            self._lich[d] = traditional(d)
        return self._lich[d]

    def ngay(self, d: date) -> tuple[dict | None, dict, DiemNgay | None]:
        """(vận ngày, lịch ngày, bảng điểm 12 cung của tháng ấy)."""
        t = self.lich(d)
        k = (t["lunar"].year, t["lunar"].month, t["lunar"].leap)
        if k not in self._thang:
            try:
                dn = DiemNgay(self.chart, *k)
                self._thang[k] = (dn, {x["lunar_day"]: x for x in day_forecast(self.chart, *k, dn)})
            except (StopIteration, ValueError):
                self._thang[k] = (None, {})
        dn, days = self._thang[k]
        return days.get(t["lunar"].day), t, dn

    def diem_thang(self, lun) -> int | None:
        if lun.year not in self._nam:
            self._nam[lun.year] = {(m["month"], m["leap"]): m["score"] for m in month_forecast(self.chart, lun.year)}
        return self._nam[lun.year].get((lun.month, lun.leap))

    def cung_ngay(self, d: date, cung: str) -> tuple[int, list[int]]:
        """Điểm của một cung trong ngày: cung xoay theo vận ngày và cung gốc cùng tên, như cách xem vận tháng."""
        day, t, dn = self.ngay(d)
        pos = [m12(day["pos"] + CUNG.index(cung)), self.chart.pos_of_cung(cung)]
        return round(sum(dn.diem(t["can"], p) for p in pos) / 2), pos


class Picker:
    def __init__(self, charts: list[Chart], purpose: str, lich: list[LichRieng] | None = None):
        self.charts = charts
        self.p = PURPOSES[purpose]
        self.lich = lich or [LichRieng(c) for c in charts]

    def score_day(self, d: date) -> dict:
        t = self.lich[0].lich(d) if self.lich else traditional(d)
        nho = self.p.get("nho", False)
        w = LICH_NHO if nho else LICH_LON
        reasons: list[dict] = []
        s = 50.0

        def ghi(diem: float, text: str, ngan: str, noi: list | None = None) -> float:
            (reasons if noi is None else noi).append({"text": text, "tone": 1 if diem > 0 else -1, "ngan": ngan, "w": round(diem, 1)})
            return diem

        if t["hoang_dao"]:
            s += ghi(w["hoang_dao"], f"Ngày Hoàng đạo ({t['than']}) nên mọi việc dễ hanh thông.", "ngày hoàng đạo")
        else:
            s += ghi(w["hac_dao"], f"Ngày Hắc đạo ({t['than']}) nên kém thuận cho việc lớn.", "ngày hắc đạo")
        if t["truc"] in self.p["good"]:
            s += ghi(w["hop"], f"Trực {t['truc']} hợp với việc {self.p['label'].lower()}.", f"trực {t['truc']} hợp việc này")
        elif t["truc"] in self.p["bad"]:
            s += ghi(w["ky"], f"Trực {t['truc']} kỵ với việc {self.p['label'].lower()}.", f"trực {t['truc']} kỵ việc này")
        for loai, bang in (("can", KY_CAN), ("chi", KY_CHI)):
            if self.p.get(f"ky_{loai}") == t[loai]:
                s += ghi(w["bach_ky"], f"{bang[t[loai]][:1].upper()}{bang[t[loai]][1:]}, theo lịch cổ.", bang[t[loai]])
        if t["tam_nuong"]:
            s += ghi(w["tam_nuong"], f"Mùng {t['lunar'].day} âm lịch là ngày Tam Nương — dân gian kiêng làm việc lớn.", "ngày Tam Nương")
        if t["nguyet_ky"]:
            s += ghi(w["nguyet_ky"], f"Mùng {t['lunar'].day} âm lịch là ngày Nguyệt Kỵ — nên tránh khởi sự.", "ngày Nguyệt Kỵ")

        people, van_rieng, xung_tuoi = [], [], False
        for c, lr in zip(self.charts, self.lich):
            name = c.inp.name or "Bạn"
            ps = 0.0
            pr: list[dict] = []
            if LUC_XUNG[t["chi"]] == c.year_chi:
                hard = CAN_XUNG.get(t["can"]) == c.year_can
                xung_tuoi = True
                ps += ghi(w["xung_nang" if hard else "xung"],
                          f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if hard else 'xung'} "
                          f"tuổi {CAN[c.year_can]} {CHI[c.year_chi]} của {name} — nên tránh.", "ngày xung tuổi bạn", pr)
            elif tam_hop_group(t["chi"]) == tam_hop_group(c.year_chi) or LUC_HOP[t["chi"]] == c.year_chi:
                ps += ghi(w["hop_tuoi"], f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[c.year_chi]} của {name}.", "ngày hợp tuổi bạn", pr)
            day, _, dn = lr.ngay(d)
            if day:
                vr = personal_day_score(day["score"], LUC_XUNG[t["chi"]] == c.year_chi)
                van_rieng.append(vr)
            if day and nho:
                ps += self._theo_cung(lr, d, day, dn, t, name, pr, ghi)
            elif day:
                ps += (day["score"] - 50) * PERSONAL_WEIGHT
                if vr < PERSONAL_FLOOR:
                    ghi(-1, f"Vận riêng của {name} ngày này thấp ({vr}/100 theo lá số, cung "
                            f"{day['cung']}), nên dù lịch đẹp cũng không xếp vào ngày tốt nhất.", "vận riêng trong ngày thấp", pr)
                if day["cung"] in self.p["cung"]:
                    ps += ghi(8 if day["score"] >= 50 else 2,
                              f"Vì lưu nhật của {name} rơi đúng cung {day['cung']} (cung chủ việc này)"
                              f"{', cung lại vượng' if day['score'] >= 55 else ''}, nên ngày này "
                              f"\"đánh thức\" đúng lĩnh vực cần làm.", f"vận ngày vào cung {day['cung']}", pr)
            # Tứ Hóa theo can ngày
            targets = {c.pos_of_cung(x): x for x in self.p["cung"]}
            for hoa, star in zip(HOA_NAMES, c.school["tu_hoa"][t["can"]]):
                pos = c.star_pos.get(star)
                if pos in targets and hoa in ("Hóa Lộc", "Hóa Kỵ") and not nho:
                    ps += self._hoa(hoa, star, targets[pos], t["can"], name, 7 if hoa == "Hóa Lộc" else -9, pr, ghi)
            if day and not nho:
                cung = self.p["cung"][0]
                diem, _ = lr.cung_ngay(d, cung)
                ps += (diem - 50) * CUNG_CHU
                if abs(diem - 50) >= 10 and not any(f"cung {cung}" in x["ngan"] for x in pr):
                    manh = "mạnh" if diem > 50 else "yếu"
                    ghi((diem - 50) * CUNG_CHU, f"Cung {cung} (cung chủ việc này) của {name} ngày này {manh} ({diem}/100).", f"cung {cung} đang {manh}", pr)
            ms = lr.diem_thang(t["lunar"])
            if ms is not None:
                ps += (ms - 50) * 0.1
            people.append({"name": name, "points": round(ps, 1)})
            reasons += pr
        if people:
            s += sum(p["points"] for p in people) / len(people)
        score = int(max(5, min(95, round(s))))
        if nho:                 # Hóa Kỵ, Hóa Lộc của ngày vào đúng cung chủ việc thì không kết luận ngược lại
            hoa = {h for c in self.charts for h, x in zip(HOA_NAMES, c.school["tu_hoa"][t["can"]])
                   if c.star_pos.get(x) == c.pos_of_cung(self.p["cung"][0])} & {"Hóa Lộc", "Hóa Kỵ"}
            if hoa == {"Hóa Kỵ"}:
                score = min(score, NEN - 1)
            elif hoa == {"Hóa Lộc"} and not xung_tuoi:
                score = max(score, CHO)
        low = not nho and bool(van_rieng) and min(van_rieng) < PERSONAL_FLOOR
        if low:
            score = min(score, LOW_PERSONAL_CAP)
        lun = t["lunar"]
        return {
            "date": d.isoformat(), "weekday": THU[d.weekday()],
            "lunar": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''}", "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}",
            "than": t["than"], "hoang_dao": t["hoang_dao"], "truc": t["truc"], "score": score,
            "hard_bad": not nho and (xung_tuoi or t["tam_nuong"]),
            "reasons": reasons, "people": people,
            "van_rieng": min(van_rieng) if van_rieng else None, "van_rieng_thap": low,
        }

    @staticmethod
    def _hoa(hoa: str, star: str, cung: str, can: int, name: str, diem: float, pr: list, ghi) -> float:
        duoi = "nên có lộc cho việc này." if hoa == "Hóa Lộc" else "nên dễ vướng mắc."
        return ghi(diem, f"Vì can ngày {CAN[can]} khiến {star} hóa {hoa.split()[1]}, mà {star} nằm ở cung {cung} của {name}, {duoi}",
                   f"{star} hóa {hoa.split()[1]} ở cung {cung}", pr)

    def _theo_cung(self, lr: LichRieng, d: date, day: dict, dn: DiemNgay, t: dict, name: str, pr: list, ghi) -> float:
        """Việc thường ngày: cung chủ việc hôm ấy mạnh hay yếu (cung chính hai phần, cung phụ một phần)."""
        c, tong = lr.chart, 0.0
        for cung, phan in zip(self.p["cung"], (0.67, 0.33)):
            diem, pos = lr.cung_ngay(d, cung)
            lech = (diem - 50) * phan * MANG_NHO
            tong += lech
            sao = next(((h, s, p) for h, s, p in dn.tu_hoa(t["can"]) if p in pos and h == ("Hóa Lộc" if lech > 0 else "Hóa Kỵ")), None)
            if sao:
                self._hoa(sao[0], sao[1], c.palaces[sao[2]].name, t["can"], name, lech, pr, ghi)
            elif abs(lech) >= 4:
                ghi(lech, f"Cung {cung} (cung chủ việc này) của {name} ngày này {'mạnh' if lech > 0 else 'yếu'} ({diem}/100).",
                    f"cung {cung} đang {'mạnh' if lech > 0 else 'yếu'}", pr)
        if day["cung"] in self.p["cung"][:2] and day["score"] >= 50:
            tong += ghi(5, f"Vì lưu nhật của {name} rơi đúng cung {day['cung']}, nên ngày này \"đánh thức\" đúng lĩnh vực cần làm.",
                        f"vận ngày vào cung {day['cung']}", pr)
        return tong

    def run(self, start: date, days: int) -> dict:
        res = [self.score_day(start + timedelta(days=i)) for i in range(days)]
        year_chis = [c.year_chi for c in self.charts]
        ok = [r for r in res if not r["hard_bad"]]
        ranked = sorted([r for r in ok if not r["van_rieng_thap"]] or ok, key=lambda r: -r["score"])
        top = ranked[:5]
        for r in top:
            jd = jd_from_date(*reversed([int(x) for x in r["date"].split("-")]))
            r["hours"] = good_hours((jd + 1) % 12, year_chis)
        for r in res:
            r["tag"] = "tot_nhat" if r in top else {"nen": "tot", "cho": "tranh"}.get(ket_luan(r), "")
        return {"purpose": self.p["label"], "days": res, "top": top,
                "note": "Điểm «hợp việc» ghép lịch truyền thống (Hoàng đạo, Trực, Tam Nương, Nguyệt Kỵ) với vận riêng theo "
                        "lá số (chính là điểm ở tab «Hôm nay»). Đây là quy đổi theo luật truyền thống để dễ so sánh, không "
                        "phải xác suất thành công — hãy cân nhắc thêm điều kiện thực tế."}


def pick_days(charts: list[Chart], purpose: str, start: date, days: int) -> dict:
    return Picker(charts, purpose).run(start, days)
