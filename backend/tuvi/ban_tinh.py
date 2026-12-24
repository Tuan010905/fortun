"""Cầu nối cho bản chạy ngay trong trình duyệt (Pyodide, không cần máy chủ).

goi(path, body) nhận đúng đường dẫn và dữ liệu như API trong api/main.py và trả cùng kết quả, nhưng không dùng
FastAPI/pydantic để trình duyệt tải nhẹ. tests/test_ban_tinh.py so từng câu trả lời với API thật.
Bản này chỉ có Tử Vi: không kèm thần số học, bản đồ sao, Tarot, AI, tài khoản."""
from __future__ import annotations

import json
from datetime import date

from . import canluong, halac
from .cattoc import MODES as HAIR_MODES, pick_haircut
from .chart import Chart, ChartInput
from .chonngay import PURPOSES, pick_days
from .combos import Context
from .forecast import day_forecast, lifetime_curve, month_forecast, year_forecast
from .hopdoi import KINDS, compatibility
from .interpret import full_reading, kb
from .narrative import Narrator, detailed_reading
from .nhac import nhieu_ngay
from .saohan import sao_han_year
from .schools import SCHOOLS
from .today import today_report
from .vanthang import van_thang
from .verify import EVENT_KINDS, build_questions, rectify, score_answers

_FIELDS = {"name": "", "gender": None, "year": None, "month": None, "day": None, "hour": 12, "minute": 0,
           "calendar": "duong", "lunar_leap": False, "school": "nam_phai", "leap_mode": "split", "late_ty_next_day": True}
_KHOANG = {"year": (1901, 2099), "month": (1, 12), "day": (1, 31), "hour": (0, 23), "minute": (0, 59)}


class Loi(ValueError):
    """Lỗi có câu chữ để hiện cho người dùng."""


def _chart(b: dict) -> Chart:
    d = {k: b[k] if b.get(k) is not None else v for k, v in _FIELDS.items()}
    if d["gender"] not in ("nam", "nu") or d["school"] not in SCHOOLS or d["calendar"] not in ("duong", "am"):
        raise Loi("Hồ sơ không hợp lệ")
    for k, (lo, hi) in _KHOANG.items():
        if not isinstance(d[k], int) or not lo <= d[k] <= hi:
            raise Loi("Ngày giờ sinh không hợp lệ")
    d["name"] = str(d["name"])[:80]
    try:
        return Chart(ChartInput(**d))
    except ValueError as e:
        raise Loi(f"Ngày sinh không hợp lệ: {e}") from e


def _ctx(b: dict) -> Context:
    c = b.get("context")
    if not c:
        return Context.from_dict(None)
    return Context.from_dict({"hon_nhan": c.get("hon_nhan") or None, "cong_viec": c.get("cong_viec") or None,
                              "con_cai": c.get("con_cai") or None, "quan_tam": c.get("quan_tam") or [],
                              "muc_tieu": c.get("muc_tieu") or ""})


def _ngay(s: str) -> date:
    try:
        d = date.fromisoformat(s)
    except (TypeError, ValueError) as e:
        raise Loi("Ngày không hợp lệ") from e
    if not 1902 <= d.year <= 2098:
        raise Loi("Ngày ngoài phạm vi hỗ trợ")
    return d


def _meta(_b, today):
    return {"schools": {k: v["ten"] for k, v in SCHOOLS.items()}, "event_kinds": {k: v[2] for k, v in EVENT_KINDS.items()},
            "compat_kinds": {k: v["label"] for k, v in KINDS.items()}, "purposes": {k: v["label"] for k, v in PURPOSES.items()},
            "hair_modes": HAIR_MODES, "ai_enabled": False, "ai_provider": "", "current_year": today.year}


def _la_so(b, today):
    c, y = _chart(b), today.year
    return {**c.to_dict(), "reading": full_reading(c), "detailed": detailed_reading(c, y, _ctx(b)),
            "lifetime": lifetime_curve(c), "year": year_forecast(c, y), "can_luong": canluong.compute(c),
            "ha_lac": halac.compute(c, y)}


def _nam(b, today):
    c, y = _chart(b["birth"]), b.get("year") or today.year
    fc = year_forecast(c, y)
    if fc["tuoi"] < 1:
        return {"year": fc, "year_story": [], "months": [], "sao_han": sao_han_year(c, y), "chua_sinh": True}
    return {"year": fc, "year_story": Narrator(c).year_story(fc), "months": month_forecast(c, y),
            "sao_han": sao_han_year(c, y, fc["score"], fc["label"])}


def _van_thang(b, today):
    return van_thang(_chart(b["birth"]), b.get("year") or today.year, _ctx(b["birth"]))


def _cac_ngay(b, _today):
    try:
        return {"days": day_forecast(_chart(b["birth"]), b["year"], b["month"], bool(b.get("leap")))}
    except Loi:
        raise
    except (StopIteration, ValueError) as e:
        raise Loi("Tháng không hợp lệ") from e


def _hom_nay(b, today):
    return today_report(_chart(b["birth"]), _ngay(b["day"]) if b.get("day") else today, b.get("hour"))


def _nhac(b, today):
    return {"ngay": nhieu_ngay(_chart(b["birth"]), today, _so_ngay(b), _ctx(b["birth"]))}


def _so_ngay(b) -> int:
    return max(7, min(180, int(b.get("days") or 60)))


def _cat_toc(b, _today):
    return pick_haircut(_chart(b["birth"]), b.get("mode") or "thuong", _ngay(b["start"]), _so_ngay(b))


def _hop_doi(b, today):
    return compatibility(_chart(b["a"]), _chart(b["b"]), b.get("kind") or "tinh_cam", today.year)


def _chon_ngay(b, _today):
    if b["purpose"] not in PURPOSES:
        raise Loi("Việc cần làm không hợp lệ")
    return pick_days([_chart(x) for x in b["births"][:2]], b["purpose"], _ngay(b["start"]), _so_ngay(b))


def _dinh_gio(b, _today):
    ev = [{"year": int(e["year"]), "kind": e["kind"]} for e in b["events"][:15]]
    if len(ev) < 2:
        raise Loi("Cần ít nhất 2 sự kiện")
    for e in ev:
        if e["kind"] not in EVENT_KINDS:
            raise Loi(f"Loại sự kiện không hợp lệ: {e['kind']}")
    return {"results": rectify(_chart(b["birth"]).inp, ev)}


DUONG_DAN = {
    "/api/meta": _meta, "/api/chart": _la_so, "/api/year": _nam, "/api/thang": _van_thang, "/api/days": _cac_ngay, "/api/hom-nay": _hom_nay,
    "/api/nhac": _nhac, "/api/cat-toc": _cat_toc, "/api/hop-doi": _hop_doi, "/api/chon-ngay": _chon_ngay, "/api/rectify": _dinh_gio,
    "/api/thuat-ngu": lambda b, t: kb()["thuat_ngu"],
    "/api/verify/questions": lambda b, t: {"questions": build_questions(_chart(b), t.year)},
    "/api/verify/score": lambda b, t: score_answers(b["answers"]),
}


def goi(path: str, body: str, hom_nay: str) -> str:
    """Trả JSON {"ok": …} hoặc {"loi": câu báo lỗi}. hom_nay (YYYY-MM-DD) lấy từ đồng hồ thiết bị."""
    f = DUONG_DAN.get(path)
    if not f:
        return json.dumps({"loi": "Bản này chưa có tính năng đó"}, ensure_ascii=False)
    try:
        return json.dumps({"ok": f(json.loads(body or "{}"), date.fromisoformat(hom_nay))}, ensure_ascii=False)
    except Loi as e:
        return json.dumps({"loi": str(e)}, ensure_ascii=False)
