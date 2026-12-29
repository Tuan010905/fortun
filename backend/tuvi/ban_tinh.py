"""Cầu nối cho bản chạy ngay trong trình duyệt (Pyodide, không cần máy chủ).

goi(path, body) nhận đúng đường dẫn và dữ liệu như API trong api/main.py và trả cùng kết quả, nhưng không dùng
FastAPI/pydantic để trình duyệt tải nhẹ. tests/test_ban_tinh.py so từng câu trả lời với API thật.
Bản này có đủ Tử Vi, thần số học, bản đồ sao, Tarot; không có AI và tài khoản."""
from __future__ import annotations

import json
from datetime import date, timedelta

from . import bandosao_luan, canluong, kinhdich, lich, tarot, tet, thansohoc
from .cattoc import MODES as HAIR_MODES, pick_haircut
from .chart import Chart, ChartInput, nam_sinh_am
from .chonngay import CHO_NGUOI_LON, PURPOSES, VIEC_NHO, chua_du_tuoi
from .combos import Context
from .forecast import day_forecast, lifetime_curve, month_forecast, year_forecast
from .hopdoi import KINDS, compatibility
from .interpret import full_reading, kb
from .lunar import nam_am
from .narrative import detailed_reading
from .nhac import nhieu_ngay
from .saohan import sao_han_year
from .schools import SCHOOLS
from .today import today_report
from .vannam import ke_nam, van_nam
from .vanthang import van_thang
from .verify import EVENT_KINDS, build_questions, rectify, score_answers
from .viecngay import chon_ngay

_FIELDS = {"name": "", "gender": None, "year": None, "month": None, "day": None, "hour": 12, "minute": 0,
           "calendar": "duong", "lunar_leap": False, "school": "nam_phai", "leap_mode": "split", "late_ty_next_day": True}
_KHOANG = {"year": (1901, 2099), "month": (1, 12), "day": (1, 31), "hour": (0, 23), "minute": (0, 59)}


class Loi(ValueError):
    """Lỗi có câu chữ để hiện cho người dùng."""


def _ho_so(b: dict) -> ChartInput:
    d = {k: b[k] if b.get(k) is not None else v for k, v in _FIELDS.items()}
    if d["gender"] not in ("nam", "nu") or d["school"] not in SCHOOLS or d["calendar"] not in ("duong", "am"):
        raise Loi("Hồ sơ không hợp lệ")
    for k, (lo, hi) in _KHOANG.items():
        if not isinstance(d[k], int) or not lo <= d[k] <= hi:
            raise Loi("Ngày giờ sinh không hợp lệ")
    d["name"] = str(d["name"])[:80]
    x = ChartInput(**d)
    try:
        nam_sinh_am(x)
    except ValueError as e:
        raise Loi(f"Ngày sinh không hợp lệ: {e}") from e
    return x


def _chart(b: dict) -> Chart:
    return Chart(_ho_so(b))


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
            "viec_nho": VIEC_NHO, "hair_modes": HAIR_MODES, "ai_enabled": False, "ai_provider": "", "current_year": today.year, "tet": tet.tom_tat(today)}


def _la_so(b, today):
    c, (nay, toi) = _chart(b), nam_am(today)
    return {**c.to_dict(), "reading": full_reading(c), "detailed": detailed_reading(c, nay, _ctx(b), toi),
            "lifetime": lifetime_curve(c), "year": year_forecast(c, nay), "can_luong": canluong.compute(c)}


def _nam(b, today):
    c, y = _chart(b["birth"]), b.get("year") or today.year
    fc = year_forecast(c, y)
    if fc["tuoi"] < 1:
        return {"year": fc, "nam": None, "year_story": [], "months": [], "sao_han": sao_han_year(c, y), "chua_sinh": True}
    nam = van_nam(c, y, _ctx(b["birth"]), today, fc)
    return {"year": fc, "nam": nam, "year_story": ke_nam(nam), "months": month_forecast(c, y), "sao_han": sao_han_year(c, y, nam)}


def _van_thang(b, today):
    return van_thang(_chart(b["birth"]), b.get("year") or today.year, _ctx(b["birth"]))


def _kinh_dich(b, today):
    return kinhdich.xem(_chart(b["birth"]), _ngay(b["day"]) if b.get("day") else today, _ctx(b["birth"]))


def _cac_ngay(b, _today):
    try:
        return {"days": day_forecast(_chart(b["birth"]), b["year"], b["month"], bool(b.get("leap")))}
    except Loi:
        raise
    except (StopIteration, ValueError) as e:
        raise Loi("Tháng không hợp lệ") from e


def _hom_nay(b, today):
    c, d = _chart(b["birth"]), _ngay(b["day"]) if b.get("day") else today
    return {**today_report(c, d, b.get("hour"), _ctx(b["birth"]), lich.doc_duoc(b.get("nho"))), "than_so": thansohoc.hom_nay(c.solar, d)}


def _tet(b, today):
    c, d = _chart(b["birth"]), _ngay(b["day"]) if b.get("day") else today
    try:
        return tet.ke_hoach(c, d, b.get("hour"), _ctx(b["birth"]))
    except ValueError as e:
        raise Loi(str(e)) from e


def _xong_dat(b, today):
    nha = b.get("nha") or []
    if len(nha) > tet.NHA_TOI_DA:
        raise Loi(f"Chỉ xem được tối đa {tet.NHA_TOI_DA} người nhà một lần")
    chu = nam_sinh_am(_ho_so(b["chu"])) if b.get("chu") else _so(b, "nam", 1901, 2098)
    try:
        return tet.xong_dat(chu, _ngay(b["day"]) if b.get("day") else today, [(str(x.get("name") or "")[:80], nam_sinh_am(_ho_so(x))) for x in nha])
    except Loi:
        raise
    except ValueError as e:
        raise Loi(str(e)) from e


def _nhac(b, today):
    return {"ngay": nhieu_ngay(_chart(b["birth"]), today, _so_ngay(b), _ctx(b["birth"]), max(5, min(11, int(b.get("hour") or 7))), _doc_nho(b),
                               _doc_nho(b, "nho_cu") if b.get("nho_cu") is not None else None)}


def _doc_nho(b, khoa: str = "nho") -> list[lich.NgayNho]:
    try:
        return lich.doc(b.get(khoa) or [])
    except ValueError as e:
        raise Loi(str(e)) from e


def _so(b, khoa: str, lo: int, hi: int) -> int:
    x = b.get(khoa)
    if not isinstance(x, int) or not lo <= x <= hi:
        raise Loi("Ngày tháng không hợp lệ")
    return x


def _lich(b, today):
    return {"ngay": lich.thang_lich(_chart(b["birth"]), _so(b, "year", 1901, 2098), _so(b, "month", 1, 12), _doc_nho(b))}


def _doi_ngay(b, today):
    if b.get("lich") not in ("duong", "am"):
        raise Loi("Ngày tháng không hợp lệ")
    try:
        return lich.doi_ngay(b["lich"], _so(b, "ngay", 1, 31), _so(b, "thang", 1, 12), _so(b, "nam", 1901, 2098), bool(b.get("nhuan")))
    except Loi:
        raise
    except ValueError as e:
        raise Loi(str(e)) from e


def _so_ngay(b) -> int:
    return max(7, min(180, int(b.get("days") or 60)))


def _cat_toc(b, _today):
    return pick_haircut(_chart(b["birth"]), b.get("mode") or "thuong", _ngay(b["start"]), _so_ngay(b))


def _hop_doi(b, today):
    x, y = _chart(b["a"]), _chart(b["b"])
    if loi := chua_du_tuoi([x, y], today, "Hợp đôi"):
        raise Loi(loi)
    return {**compatibility(x, y, b.get("kind") or "tinh_cam", nam_am(today)[1]),
            "than_so_hoc": thansohoc.compatibility(x.inp.name, x.solar, y.inp.name, y.solar, today.year + (today.month == 12))}


def _chon_ngay(b, _today):
    if b["purpose"] not in PURPOSES:
        raise Loi("Việc cần làm không hợp lệ")
    charts, tu = [_chart(x) for x in b["births"][:2]], _ngay(b["start"])
    if (viec := CHO_NGUOI_LON.get(b["purpose"])) and (loi := chua_du_tuoi(charts, tu + timedelta(days=_so_ngay(b)), viec)):
        raise Loi(loi)
    return chon_ngay(charts, b["purpose"], tu, _so_ngay(b), _ctx(b["births"][0]))


def _dinh_gio(b, _today):
    ev = [{"year": int(e["year"]), "kind": e["kind"]} for e in b["events"][:15]]
    if len(ev) < 2:
        raise Loi("Cần ít nhất 2 sự kiện")
    for e in ev:
        if e["kind"] not in EVENT_KINDS:
            raise Loi(f"Loại sự kiện không hợp lệ: {e['kind']}")
    return rectify(_chart(b["birth"]).inp, ev, nam_am(_today)[0], b.get("buoi"))


def _than_so(b, today):
    c, y = _chart(b["birth"]), b.get("year") or today.year
    if not isinstance(y, int) or not 1901 <= y <= 2099:
        raise Loi("Năm ngoài phạm vi hỗ trợ")
    return thansohoc.report(c.inp.name, c.solar, y, today)


def _bai(f, *a):
    try:
        return f(*a)
    except (ValueError, KeyError) as e:
        raise Loi(str(e)) from e


def _rut_bai(b, _today):
    return _bai(tarot.draw, b.get("spread") or "ba_la", str(b.get("question") or "")[:300], b.get("picks"), b.get("reversals", True))


def _doc_bai(b, _today):
    """Đọc lại một lần rút cũ (lịch sử nằm trên máy người dùng)."""
    return _bai(tarot.reading, b["spread"], [(x["id"], bool(x["reversed"])) for x in b["cards"][:10]], str(b.get("question") or "")[:300])


def _ban_do_sao(b, _today):
    x, noi, he = _chart(b["birth"]), b.get("place", {"id": "ha_noi"}), b.get("house_system") or "placidus"
    if he not in ("placidus", "whole", "equal"):
        raise Loi("Hệ nhà không hợp lệ")
    for k, lon_nhat in (("lat", 89.9), ("lon", 180)):
        v = noi.get(k)
        if v is not None and not (isinstance(v, (int, float)) and abs(v) <= lon_nhat):
            raise Loi("Vĩ độ, kinh độ không hợp lệ")
    try:
        return bandosao_luan.natal_tai(x.solar, x.inp.hour, x.inp.minute, noi, he)
    except ValueError as e:
        raise Loi(str(e)) from e


DUONG_DAN = {
    "/api/meta": _meta, "/api/chart": _la_so, "/api/year": _nam, "/api/thang": _van_thang, "/api/kinh-dich": _kinh_dich, "/api/days": _cac_ngay, "/api/hom-nay": _hom_nay,
    "/api/tet": _tet, "/api/xong-dat": _xong_dat, "/api/nhac": _nhac, "/api/lich": _lich, "/api/doi-ngay": _doi_ngay, "/api/ngay-nho": lambda b, t: {"sap_toi": lich.sap_toi(_doc_nho(b), t)},
    "/api/cat-toc": _cat_toc, "/api/hop-doi": _hop_doi, "/api/chon-ngay": _chon_ngay, "/api/rectify": _dinh_gio,
    "/api/than-so-hoc": _than_so, "/api/tarot/draw": _rut_bai, "/api/tarot/doc": _doc_bai, "/api/ban-do-sao": _ban_do_sao,
    "/api/tarot/cards": lambda b, t: {"cards": tarot.all_cards(), "spreads": tarot.spreads(), "nguon": kb()["tarot"]["nguon"]},
    "/api/ban-do-sao/noi-sinh": lambda b, t: {"places": list(bandosao_luan.places().values())},
    "/api/thuat-ngu": lambda b, t: kb()["thuat_ngu"],
    "/api/verify/questions": lambda b, t: {"questions": build_questions(_chart(b), nam_am(t)[1] - 1, _ctx(b))},
    "/api/verify/score": lambda b, t: score_answers(_chart(b["birth"]), nam_am(t)[1] - 1, _ctx(b["birth"]), b["answers"]),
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
