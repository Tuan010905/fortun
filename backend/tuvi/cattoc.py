"""Chọn ngày cắt tóc theo lá số riêng.

Tầng truyền thống (nguồn: knowledge/cat_toc.yaml):
  - Ngọc Hạp Ký (玉匣記) — nguồn chính: các ngày âm lịch tốt để cắt/cạo tóc
  - Bành Tổ bách kỵ — ngày can Đinh không cắt tóc
  - Bảng dân gian Việt Nam (4 nguồn) — tín hiệu phụ, chấm theo mức đồng thuận
  - Trực Trừ ("trừ cũ") cộng nhẹ, Trực Phá trừ nhẹ; Hoàng đạo / Hắc đạo
Tầng lá số:
  - Ngày xung / hợp tuổi
  - Cung lưu nhật: rơi vào Mệnh (diện mạo) → hợp đổi kiểu; gặp sao dung mạo → hợp làm đẹp;
    gặp sao dao kéo ở Mệnh/Tật Ách → cẩn thận
  - Tứ Hóa theo can ngày rơi vào Mệnh / Phúc Đức / Tật Ách
Chế độ: thuong (cắt tỉa), doi_kieu (đổi kiểu lớn — nặng phần lá số), tre_em (cạo tóc máu / cắt tóc cho bé).
"""
from __future__ import annotations

from datetime import date, timedelta

from .chart import Chart
from .chonngay import CAN_XUNG, KHUNG, good_hours, traditional
from .constants import CAN, CHI, tam_hop_group
from .forecast import LUC_HOP, LUC_XUNG, _label, day_forecast
from .interpret import kb
from .ngaynghi import mua_tet
from .schools import HOA_NAMES

MODES = {"thuong": "Cắt tỉa thường ngày", "doi_kieu": "Đổi kiểu tóc lớn / làm đẹp",
         "tre_em": "Cắt tóc máu / cạo đầu cho bé"}
FOLK_NAMES = ["Mytour", "FPT Shop", "VietnamWorks", "CellphoneS"]


def _data() -> dict:
    return kb()["cat_toc"]


def _folk(day: int) -> dict:
    row = _data()["dan_gian"].get(day)
    if not row:
        return {"good": 0, "bad": 0, "n": 0, "c": 0.0, "y": ""}
    v = row["phieu"]
    good, bad = sum(1 for x in v if x > 0), sum(1 for x in v if x < 0)
    n = good + bad
    return {"good": good, "bad": bad, "n": n, "c": (good - bad) / n if n else 0.0, "y": row["y"],
            "detail": [{"nguon": FOLK_NAMES[i], "phieu": x} for i, x in enumerate(v)]}


class HaircutPicker:
    def __init__(self, chart: Chart, mode: str = "thuong"):
        self.c = chart
        self.mode = mode
        self.d = _data()
        self._days: dict = {}

    def _person_day(self, lun) -> dict | None:
        key = (lun.year, lun.month, lun.leap)
        if key not in self._days:
            try:
                self._days[key] = {x["lunar_day"]: x for x in day_forecast(self.c, *key)}
            except (StopIteration, ValueError):
                self._days[key] = {}
        return self._days[key].get(lun.day)

    def score_day(self, d: date) -> dict:
        c = self.c
        t = traditional(d)
        lun = t["lunar"]
        ld = lun.day
        reasons, s, hard = [], 50.0, False
        if mua_tet(d) == "tet":
            hard = True
            reasons.append({"text": "Ba ngày Tết tiệm tóc thường nghỉ, cắt trước giao thừa hoặc để qua mùng 3.", "tone": -1, "src": "Lịch"})
        # --- Ngọc Hạp Ký (nguồn chính) ---
        nh = self.d["ngoc_hap"].get(ld)
        if nh:
            s += 12 if self.mode == "tre_em" else 10
            reasons.append({"text": f"Theo Ngọc Hạp Ký, ngày {ld} âm lịch là ngày tốt để cắt tóc — “{nh}”.", "tone": 1,
                            "src": "Ngọc Hạp Ký"})
        if self.mode == "tre_em" and ld in self.d["ngoc_hap_tre_em_ky"]:
            s -= 20
            hard = True
            reasons.append({"text": self.d["ngoc_hap_tre_em_ky"][ld] + " — nên tránh khi cạo tóc máu.", "tone": -1,
                            "src": "Ngọc Hạp Ký"})
        # --- Bành Tổ: ngày Đinh ---
        if t["can"] == 3:
            s -= 18
            hard = True
            reasons.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} là ngày can Đinh — Bành Tổ bách kỵ dạy "
                                    f"“Đinh bất thế đầu” (ngày Đinh không cắt tóc). Ngọc Hạp Ký cũng ghi kiêng ngày Đinh.",
                            "tone": -1, "src": "Bành Tổ bách kỵ"})
        # --- Dân gian (tín hiệu phụ) ---
        f = _folk(ld)
        if f["n"]:
            w = 4 if self.mode == "tre_em" else 8
            s += f["c"] * w
            if f["good"] == f["n"]:
                txt = f"Dân gian: {f['good']}/{f['n']} nguồn đều cho ngày {ld} là ngày tốt ({f['y']})."
                tone = 1
            elif f["bad"] == f["n"]:
                hard = hard or (f["n"] >= 4 and not nh)         # nguồn nào cũng kiêng, sách cổ cũng không khen, thì đừng gọi là bình thường
                txt = f"Dân gian: {f['bad']}/{f['n']} nguồn đều kiêng ngày {ld} ({f['y']})."
                tone = -1
            else:
                txt = (f"Dân gian chưa thống nhất về ngày {ld}: {f['good']} nguồn cho là tốt, {f['bad']} nguồn cho là xấu "
                       f"({f['y']}).")
                tone = 0
            if nh and f["bad"] > f["good"]:
                txt += " Lưu ý: sách cổ Ngọc Hạp Ký lại xếp ngày này vào ngày tốt."
            reasons.append({"text": txt, "tone": tone, "src": "Dân gian", "folk": f["detail"]})
        # --- Trực, Hoàng đạo ---
        if t["truc"] == "Trừ":
            s += 5
            reasons.append({"text": "Trực Trừ — ngày của việc “trừ cũ đón mới”, hợp cắt bỏ tóc cũ.", "tone": 1, "src": "Lịch"})
        elif t["truc"] == "Phá":
            s -= 4
            reasons.append({"text": "Trực Phá — ngày dễ đổ vỡ, kém hợp việc làm đẹp.", "tone": -1, "src": "Lịch"})
        s += 3 if t["hoang_dao"] else -2
        # --- Lá số riêng ---
        name = c.inp.name or "bạn"
        if LUC_XUNG[t["chi"]] == c.year_chi:
            both = CAN_XUNG.get(t["can"]) == c.year_can
            s -= 16 if both else 10
            hard = hard or both
            reasons.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if both else 'xung'} tuổi "
                                    f"{CAN[c.year_can]} {CHI[c.year_chi]} của {name}.", "tone": -1, "src": "Lá số"})
        elif t["chi"] != c.year_chi and (tam_hop_group(t["chi"]) == tam_hop_group(c.year_chi) or LUC_HOP[t["chi"]] == c.year_chi):
            s += 4
            reasons.append({"text": f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[c.year_chi]} của {name}.", "tone": 1, "src": "Lá số"})
        day = self._person_day(lun)
        kweight = 1.6 if self.mode == "doi_kieu" else 1.0
        if day:
            pal = c.palaces[day["pos"]]
            names = [st.name for st in pal.stars]
            beauty = [x for x in self.d["sao_dung_mao"] if x in names]
            blades = [x for x in self.d["sao_dao_keo"] if x in names]
            if pal.name == "Mệnh" and day["score"] >= 45:
                s += 8 * kweight
                reasons.append({"text": f"Vì vận ngày rơi đúng cung **Mệnh** (diện mạo, bản thân) của {name}, nên rất hợp "
                                        f"thay đổi hình ảnh.", "tone": 1, "src": "Lá số", "pos": day["pos"]})
            if beauty and pal.name in ("Mệnh", "Thiên Di", "Phúc Đức", "Phu Thê"):
                s += 5 * kweight
                reasons.append({"text": f"Vì vận ngày rơi vào cung {pal.name} có {', '.join(beauty)} (sao về dung mạo, "
                                        f"thẩm mỹ), nên hôm đó làm đẹp dễ ưng ý"
                                        f"{', người khác dễ chú ý tới vẻ ngoài mới' if pal.name == 'Thiên Di' else ''}.",
                                "tone": 1, "src": "Lá số", "pos": day["pos"]})
            if blades and pal.name in ("Mệnh", "Tật Ách"):
                s -= 8
                reasons.append({"text": f"Vì vận ngày rơi vào cung {pal.name} có {', '.join(blades)} (sao dao kéo), nên "
                                        f"cẩn thận trầy xước khi cạo, tỉa.", "tone": -1, "src": "Lá số", "pos": day["pos"]})
            s += (day["score"] - 50) * 0.08 * kweight
        for hoa, star in zip(HOA_NAMES, c.school["tu_hoa"][t["can"]]):
            pos = c.star_pos.get(star)
            if pos is None:
                continue
            cung = c.palaces[pos].name
            if cung not in ("Mệnh", "Phúc Đức", "Tật Ách"):
                continue
            good_txt = {"Mệnh": "diện mạo mới dễ được khen, hợp thay đổi hình ảnh",
                        "Phúc Đức": "tinh thần thư thái, cắt tóc xong thấy nhẹ nhõm",
                        "Tật Ách": "cơ thể khỏe khoắn, cắt gội thấy sảng khoái"}[cung]
            bad_txt = {"Mệnh": "dễ không ưng ý với kiểu tóc mới — nếu đổi kiểu lớn, nên để ngày khác",
                       "Phúc Đức": "tâm trạng dễ bứt rứt, kén chọn — chỉ nên cắt tỉa nhẹ",
                       "Tật Ách": "cẩn thận da đầu nhạy cảm, hóa chất uốn nhuộm"}[cung]
            if hoa in ("Hóa Lộc", "Hóa Khoa"):
                s += (6 if cung == "Mệnh" else 3) * kweight
                reasons.append({"text": f"Vì can ngày {CAN[t['can']]} khiến **{star} hóa {hoa.split()[1]}** vào cung {cung} "
                                        f"của {name}, nên {good_txt}.", "tone": 1, "src": "Lá số", "pos": pos})
            elif hoa == "Hóa Kỵ":
                s -= (8 if cung == "Mệnh" else 4) * kweight
                reasons.append({"text": f"Vì can ngày {CAN[t['can']]} khiến **{star} hóa Kỵ** vào cung {cung} của {name}, "
                                        f"nên {bad_txt}.", "tone": -1, "src": "Lá số", "pos": pos})
        # nén thang điểm để ngày tốt / rất tốt còn phân biệt được
        s = 50 + (s - 50) * 0.7
        score = int(max(5, min(95, round(s))))
        return {"date": d.isoformat(),
                "weekday": ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][d.weekday()],
                "lunar": f"{ld}/{lun.month}{' nhuận' if lun.leap else ''}", "lunar_day": ld,
                "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}", "truc": t["truc"], "hoang_dao": t["hoang_dao"],
                "score": score, "rating": _label(score), "avoid": hard or score < 40,
                "ngoc_hap": bool(nh), "folk": {k: f[k] for k in ("good", "bad", "n")},
                "reasons": reasons, "chi": t["chi"]}

    def run(self, start: date, days: int) -> dict:
        res = [self.score_day(start + timedelta(days=i)) for i in range(days)]
        top = sorted([r for r in res if not r["avoid"]], key=lambda r: -r["score"])[:5]
        for r in top:
            r["hours"] = [h for h in good_hours(r["chi"], [self.c.year_chi]) if CHI.index(h["chi"]) in KHUNG["ca_ngay"]]      # giờ tiệm mở cửa
        for r in res:
            r["tag"] = "tot_nhat" if r in top else ("tot" if r["score"] >= 62 else ("tranh" if r["avoid"] else ""))
        return {"mode": MODES[self.mode], "days": res, "top": top, "sources": _data()["nguon"],
                "note": ("Quy tắc truyền thống tổng hợp từ Ngọc Hạp Ký (nguồn chính), Bành Tổ bách kỵ và 4 bảng dân gian "
                         "phổ biến. Các bảng dân gian mâu thuẫn nhau ở khoảng 1/3 số ngày nên chỉ dùng làm tín hiệu phụ; "
                         "mức đồng thuận được ghi rõ từng ngày.")}


def pick_haircut(chart: Chart, mode: str, start: date, days: int) -> dict:
    return HaircutPicker(chart, mode).run(start, days)


def haircut_today(chart: Chart, d: date) -> dict:
    r = HaircutPicker(chart, "thuong").score_day(d)
    # lý do phải cùng chiều với kết luận: nên tránh thì nêu điều xấu, ngày đẹp thì nêu điều tốt
    chieu = -1 if r["avoid"] else 1 if r["score"] >= 62 else None
    ly_do = [x for x in r["reasons"] if x["tone"] == chieu] or [x for x in r["reasons"] if x["tone"]] or r["reasons"]
    return {"score": r["score"], "rating": r["rating"], "avoid": r["avoid"],
            "reason": ly_do[0]["text"] if ly_do else "Lịch và lá số đều không có điểm gì nổi."}
