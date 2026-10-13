"""Hôm nay của bạn: tổng hợp vận ngày theo lá số riêng + lịch truyền thống."""
from __future__ import annotations

from datetime import date, timedelta

from .analysis import DOMAIN_OF_CUNG, DOMAINS
from .chart import Chart
from .cattoc import haircut_today
from .chonngay import CAN_XUNG, PERSONAL_FLOOR, PURPOSES, good_hours, personal_day_score, traditional
from .constants import CAN, CHI, tam_hop_group
from .forecast import LUC_HOP, LUC_XUNG, TIPS, _label, day_forecast, month_forecast
from .schools import HOA_NAMES

# Hướng xuất hành theo can ngày (lịch vạn niên phổ biến — cần chuyên gia đối chiếu)
HY_THAN = ["Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam",
           "Đông Bắc", "Tây Bắc", "Tây Nam", "Chính Nam", "Đông Nam"]
TAI_THAN = ["Đông Nam", "Đông Nam", "Chính Đông", "Chính Đông", "Chính Bắc",
            "Chính Nam", "Tây Nam", "Tây Nam", "Chính Tây", "Tây Bắc"]

# Việc gợi ý theo lĩnh vực của cung lưu nhật (giọng ngắn, dùng cho 1 ngày)
DAY_FOCUS = {
    "ban_than": "chăm sóc bản thân, sắp xếp kế hoạch cá nhân",
    "su_nghiep": "công việc chính, gặp cấp trên, trình bày ý tưởng",
    "tai_chinh": "chuyện tiền bạc: thu nợ, chốt đơn, rà soát chi tiêu",
    "tinh_cam": "người thương: hẹn hò, trò chuyện, quan tâm nhau",
    "suc_khoe": "sức khỏe: nghỉ ngơi, vận động nhẹ, khám nếu thấy bất thường",
    "gia_dinh": "gia đình: gọi điện cho cha mẹ, dành thời gian cho con cái, anh em",
    "quan_he": "giao tiếp, gặp gỡ đối tác, bạn bè; đi lại",
    "tinh_than": "tinh thần: đọc sách, thiền, làm việc thiện",
    "tai_san": "nhà cửa: dọn dẹp, sửa sang, việc giấy tờ nhà đất",
}


def _person_day(chart: Chart, d: date) -> tuple[dict | None, object]:
    t = traditional(d)
    lun = t["lunar"]
    try:
        days = day_forecast(chart, lun.year, lun.month, lun.leap)
    except (StopIteration, ValueError):
        return None, t
    return next((x for x in days if x["lunar_day"] == lun.day), None), t


def day_summary(chart: Chart, d: date) -> dict:
    day, t = _person_day(chart, d)
    score = day["score"] if day else 50
    reasons, do, avoid = [], [], []
    xung = LUC_XUNG[t["chi"]] == chart.year_chi
    hard = xung and CAN_XUNG.get(t["can"]) == chart.year_can
    if xung:
        score = personal_day_score(score, True)
        reasons.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if hard else 'xung'} với tuổi "
                                f"{CAN[chart.year_can]} {CHI[chart.year_chi]} của bạn, nên dễ gặp trục trặc, va chạm.", "tone": -1})
        avoid.append("Tránh khởi sự việc lớn, ký kết quan trọng hay tranh luận gay gắt")
    elif tam_hop_group(t["chi"]) == tam_hop_group(chart.year_chi) or LUC_HOP[t["chi"]] == chart.year_chi:
        reasons.append({"text": f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[chart.year_chi]} của bạn, nên làm việc gì cũng dễ "
                                f"được thuận lợi, gặp người hợp ý.", "tone": 1})
    if day:
        dom = DOMAIN_OF_CUNG[day["cung"]]
        reasons.append({"text": f"Vận ngày rơi vào cung **{day['cung']}** của bạn, nên hôm nay chuyện "
                                f"{DOMAINS[dom].lower()} nổi bật hơn cả — {'đang thuận' if day['score'] >= 55 else 'cần để tâm' if day['score'] < 45 else 'ở mức bình thường'}.",
                        "tone": 1 if day["score"] >= 55 else -1 if day["score"] < 45 else 0, "pos": day["pos"]})
        (do if day["score"] >= 50 else avoid).append(
            f"Dành thời gian cho {DAY_FOCUS[dom]}" if day["score"] >= 50 else TIPS[dom]["bad"])
    # Tứ Hóa theo can ngày rơi vào cung nào
    for hoa, star in zip(HOA_NAMES, chart.school["tu_hoa"][t["can"]]):
        if hoa not in ("Hóa Lộc", "Hóa Kỵ"):
            continue
        pos = chart.star_pos.get(star)
        if pos is None:
            continue
        cung = chart.palaces[pos].name
        dom = DOMAIN_OF_CUNG[cung]
        if hoa == "Hóa Lộc":
            reasons.append({"text": f"Vì can ngày {CAN[t['can']]} khiến **{star} hóa Lộc**, mà {star} nằm ở cung {cung} của "
                                    f"bạn, nên hôm nay có lộc ở chuyện {DOMAINS[dom].lower()}.", "tone": 1, "pos": pos})
            do.append(TIPS[dom]["good"])
        else:
            reasons.append({"text": f"Vì can ngày {CAN[t['can']]} khiến **{star} hóa Kỵ**, mà {star} nằm ở cung {cung} của "
                                    f"bạn, nên chuyện {DOMAINS[dom].lower()} dễ vướng mắc, hiểu lầm.", "tone": -1, "pos": pos})
            avoid.append(TIPS[dom]["bad"])
    if t["tam_nuong"] or t["nguyet_ky"]:
        avoid.append(f"Mùng {t['lunar'].day} là ngày {'Tam Nương' if t['tam_nuong'] else 'Nguyệt Kỵ'} — dân gian kiêng khởi sự việc lớn")
    hop_viec = [] if (xung or t["tam_nuong"] or score < PERSONAL_FLOOR) else [p["label"] for p in PURPOSES.values()
                                                       if t["truc"] in p["good"] and t["hoang_dao"]]
    return {"date": d.isoformat(), "score": score, "rating": _label(score), "t": t,
            "reasons": reasons, "do": list(dict.fromkeys(do))[:3], "avoid": list(dict.fromkeys(avoid))[:3],
            "hop_viec": hop_viec[:4], "cung": day["cung"] if day else None, "pos": day["pos"] if day else None}


def today_report(chart: Chart, d: date, now_hour: int | None = None) -> dict:
    s = day_summary(chart, d)
    t = s.pop("t")
    lun = t["lunar"]
    hours = good_hours(t["chi"], [chart.year_chi])
    cur_chi = ((now_hour + 1) // 2) % 12 if now_hour is not None else None
    for h in hours:
        h["now"] = cur_chi is not None and h["chi"] == CHI[cur_chi]
    months = month_forecast(chart, lun.year)
    month = next((m for m in months if m["month"] == lun.month and m["leap"] == lun.leap), None)
    week = []
    for i in range(7):
        dd = d + timedelta(days=i)
        ws = day_summary(chart, dd)
        wt = ws["t"]
        week.append({"date": dd.isoformat(), "weekday": ["T2", "T3", "T4", "T5", "T6", "T7", "CN"][dd.weekday()],
                     "lunar": f"{wt['lunar'].day}/{wt['lunar'].month}", "score": ws["score"], "rating": ws["rating"]})
    best = max(week[1:], key=lambda x: x["score"])
    return {
        **s,
        "weekday": ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][d.weekday()],
        "lunar": {"day": lun.day, "month": lun.month, "year": lun.year, "leap": lun.leap,
                  "text": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''} năm {CAN[(lun.year + 6) % 10]} {CHI[(lun.year + 8) % 12]}"},
        "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}",
        "lich": {"than": t["than"], "hoang_dao": t["hoang_dao"], "truc": t["truc"],
                 "tam_nuong": t["tam_nuong"], "nguyet_ky": t["nguyet_ky"],
                 "hy_than": HY_THAN[t["can"]], "tai_than": TAI_THAN[t["can"]]},
        "hours": hours,
        "month": {"label": month["label"], "score": month["score"], "rating": month["rating"],
                  "focus": month["focus_domain"]} if month else None,
        "week": week, "best_next": best,
        "cat_toc": haircut_today(chart, d),
    }
