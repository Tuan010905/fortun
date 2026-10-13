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
from .constants import CAN, CHI, GIO_KHUNG, tam_hop_group
from .forecast import LUC_HOP, LUC_XUNG, day_forecast, month_forecast
from .lunar import _sun_longitude, default_tz, jd_from_date, solar_to_lunar
from .schools import HOA_NAMES

THAN = ["Thanh Long", "Minh Đường", "Thiên Hình", "Chu Tước", "Kim Quỹ", "Thiên Đức",
        "Bạch Hổ", "Ngọc Đường", "Thiên Lao", "Huyền Vũ", "Tư Mệnh", "Câu Trận"]
HOANG_DAO = {"Thanh Long", "Minh Đường", "Kim Quỹ", "Thiên Đức", "Ngọc Đường", "Tư Mệnh"}
TRUC = ["Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp", "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế"]
CAN_XUNG = {0: 6, 6: 0, 1: 7, 7: 1, 2: 8, 8: 2, 3: 9, 9: 3}
TAM_NUONG = {3, 7, 13, 18, 22, 27}
NGUYET_KY = {5, 14, 23}

# Ghép lịch với vận riêng: vận riêng (điểm ngày theo lá số, như tab «Hôm nay») chiếm 40% phần chênh so với 50;
# vận riêng dưới 40 thì ngày không được xếp «tốt nhất» và điểm bị chặn ở mức «bình» — để hai tab không nói ngược nhau.
PERSONAL_WEIGHT = 0.4
PERSONAL_FLOOR = 40
LOW_PERSONAL_CAP = 55



def personal_day_score(day_score: int, xung: bool) -> int:
    """Vận riêng trong ngày — CÙNG một con số ở tab «Hôm nay» và trong «Chọn ngày»."""
    return max(5, day_score - 6) if xung else day_score


PURPOSES = {
    "cuoi_hoi": {"label": "Cưới hỏi, ăn hỏi", "cung": ["Phu Thê", "Mệnh", "Phúc Đức"],
                 "good": {"Thành", "Định", "Khai", "Mãn"}, "bad": {"Phá", "Nguy", "Bế", "Kiến"}},
    "khai_truong": {"label": "Khai trương, mở hàng", "cung": ["Tài Bạch", "Quan Lộc", "Mệnh"],
                    "good": {"Thành", "Khai", "Mãn", "Định"}, "bad": {"Phá", "Bế", "Nguy"}},
    "ky_hop_dong": {"label": "Ký hợp đồng, giao dịch", "cung": ["Quan Lộc", "Tài Bạch", "Nô Bộc"],
                    "good": {"Thành", "Định", "Chấp", "Khai"}, "bad": {"Phá", "Nguy", "Bế"}},
    "dong_tho": {"label": "Động thổ, xây sửa nhà", "cung": ["Điền Trạch", "Mệnh"],
                 "good": {"Thành", "Khai", "Định", "Bình"}, "bad": {"Phá", "Kiến", "Bế"}},
    "nhap_trach": {"label": "Nhập trạch, chuyển nhà", "cung": ["Điền Trạch", "Phúc Đức"],
                   "good": {"Thành", "Khai", "Định", "Mãn"}, "bad": {"Phá", "Nguy", "Bế"}},
    "xuat_hanh": {"label": "Xuất hành, đi xa", "cung": ["Thiên Di", "Mệnh"],
                  "good": {"Khai", "Thành", "Trừ", "Kiến"}, "bad": {"Phá", "Bế", "Nguy"}},
    "phong_van": {"label": "Phỏng vấn, nhận chức, thi cử", "cung": ["Quan Lộc", "Mệnh", "Phụ Mẫu"],
                  "good": {"Thành", "Khai", "Định", "Chấp"}, "bad": {"Phá", "Bế"}},
}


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


class Picker:
    def __init__(self, charts: list[Chart], purpose: str):
        self.charts = charts
        self.p = PURPOSES[purpose]
        self._days: dict = {}
        self._months: dict = {}

    def _person_day(self, c: Chart, lun) -> dict | None:
        key = (id(c), lun.year, lun.month, lun.leap)
        if key not in self._days:
            try:
                self._days[key] = {d["lunar_day"]: d for d in day_forecast(c, lun.year, lun.month, lun.leap)}
            except (StopIteration, ValueError):
                self._days[key] = {}
        return self._days[key].get(lun.day)

    def _month_score(self, c: Chart, lun) -> int | None:
        key = (id(c), lun.year)
        if key not in self._months:
            self._months[key] = {(m["month"], m["leap"]): m["score"] for m in month_forecast(c, lun.year)}
        return self._months[key].get((lun.month, lun.leap))

    def score_day(self, d: date) -> dict:
        t = traditional(d)
        reasons = []
        s = 50.0
        if t["hoang_dao"]:
            s += 10
            reasons.append({"text": f"Ngày Hoàng đạo ({t['than']}) nên mọi việc dễ hanh thông.", "tone": 1})
        else:
            s -= 8
            reasons.append({"text": f"Ngày Hắc đạo ({t['than']}) nên kém thuận cho việc lớn.", "tone": -1})
        if t["truc"] in self.p["good"]:
            s += 12
            reasons.append({"text": f"Trực {t['truc']} hợp với việc {self.p['label'].lower()}.", "tone": 1})
        elif t["truc"] in self.p["bad"]:
            s -= 15
            reasons.append({"text": f"Trực {t['truc']} kỵ với việc {self.p['label'].lower()}.", "tone": -1})
        if t["tam_nuong"]:
            s -= 12
            reasons.append({"text": f"Mùng {t['lunar'].day} âm lịch là ngày Tam Nương — dân gian kiêng làm việc lớn.", "tone": -1})
        if t["nguyet_ky"]:
            s -= 10
            reasons.append({"text": f"Mùng {t['lunar'].day} âm lịch là ngày Nguyệt Kỵ — nên tránh khởi sự.", "tone": -1})

        people, van_rieng = [], []
        for c in self.charts:
            name = c.inp.name or "Bạn"
            ps = 0.0
            pr = []
            if LUC_XUNG[t["chi"]] == c.year_chi:
                hard = CAN_XUNG.get(t["can"]) == c.year_can
                ps -= 22 if hard else 14
                pr.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if hard else 'xung'} "
                                   f"tuổi {CAN[c.year_can]} {CHI[c.year_chi]} của {name} — nên tránh.", "tone": -1})
            elif tam_hop_group(t["chi"]) == tam_hop_group(c.year_chi) or LUC_HOP[t["chi"]] == c.year_chi:
                ps += 6
                pr.append({"text": f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[c.year_chi]} của {name}.", "tone": 1})
            day = self._person_day(c, t["lunar"])
            if day:
                vr = personal_day_score(day["score"], LUC_XUNG[t["chi"]] == c.year_chi)
                ps += (day["score"] - 50) * PERSONAL_WEIGHT
                van_rieng.append(vr)
                if vr < PERSONAL_FLOOR:
                    pr.append({"text": f"Vận riêng của {name} ngày này thấp ({vr}/100 theo lá số, cung "
                                       f"{day['cung']}), nên dù lịch đẹp cũng không xếp vào ngày tốt nhất.", "tone": -1})
                if day["cung"] in self.p["cung"]:
                    bonus = 8 if day["score"] >= 50 else 2
                    ps += bonus
                    pr.append({"text": f"Vì lưu nhật của {name} rơi đúng cung {day['cung']} (cung chủ việc này)"
                                       f"{', cung lại vượng' if day['score'] >= 55 else ''}, nên ngày này "
                                       f"\"đánh thức\" đúng lĩnh vực cần làm.", "tone": 1})
            # Tứ Hóa theo can ngày
            targets = {c.pos_of_cung(x): x for x in self.p["cung"]}
            for hoa, star in zip(HOA_NAMES, c.school["tu_hoa"][t["can"]]):
                pos = c.star_pos.get(star)
                if pos in targets and hoa in ("Hóa Lộc", "Hóa Kỵ"):
                    if hoa == "Hóa Lộc":
                        ps += 7
                        pr.append({"text": f"Vì can ngày {CAN[t['can']]} khiến {star} hóa Lộc, mà {star} nằm ở cung "
                                           f"{targets[pos]} của {name}, nên có lộc cho việc này.", "tone": 1})
                    else:
                        ps -= 9
                        pr.append({"text": f"Vì can ngày {CAN[t['can']]} khiến {star} hóa Kỵ, mà {star} nằm ở cung "
                                           f"{targets[pos]} của {name}, nên dễ vướng mắc.", "tone": -1})
            ms = self._month_score(c, t["lunar"])
            if ms is not None:
                ps += (ms - 50) * 0.1
            people.append({"name": name, "points": round(ps, 1)})
            reasons += pr
        if people:
            s += sum(p["points"] for p in people) / len(people)
        score = int(max(5, min(95, round(s))))
        low = bool(van_rieng) and min(van_rieng) < PERSONAL_FLOOR
        if low:
            score = min(score, LOW_PERSONAL_CAP)
        lun = t["lunar"]
        return {
            "date": d.isoformat(), "weekday": ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
                                               "Chủ Nhật"][d.weekday()],
            "lunar": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''}", "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}",
            "than": t["than"], "hoang_dao": t["hoang_dao"], "truc": t["truc"], "score": score,
            "hard_bad": any(r["tone"] < 0 and ("xung" in r["text"]) for r in reasons) or t["tam_nuong"],
            "reasons": reasons, "people": people,
            "van_rieng": min(van_rieng) if van_rieng else None, "van_rieng_thap": low,
        }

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
            r["tag"] = ("tot_nhat" if r in top else "tot" if r["score"] >= 65 and not r["hard_bad"]
                        else "tranh" if r["hard_bad"] or r["score"] < 40 else "")
        return {"purpose": self.p["label"], "days": res, "top": top,
                "note": "Điểm «hợp việc» ghép lịch truyền thống (Hoàng đạo, Trực, Tam Nương, Nguyệt Kỵ) với vận riêng theo "
                        "lá số (chính là điểm ở tab «Hôm nay»). Đây là quy đổi theo luật truyền thống để dễ so sánh, không "
                        "phải xác suất thành công — hãy cân nhắc thêm điều kiện thực tế."}


def pick_days(charts: list[Chart], purpose: str, start: date, days: int) -> dict:
    return Picker(charts, purpose).run(start, days)
