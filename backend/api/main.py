"""API Tử Vi. Chạy: uvicorn api.main:app --reload --port 8000"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from urllib.parse import urlparse
from datetime import date, timedelta
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from tuvi import ai, lich

from .auth import router as auth_router
from .feedback import router as feedback_router
from . import activity
from .ratelimit import limit
from .db import connect, init_db
from . import push
from .auth import current_user, require_user
from tuvi.chart import Chart, ChartInput, nam_sinh_am
from tuvi.forecast import day_forecast, lifetime_curve, month_forecast, year_forecast
from tuvi.interpret import full_reading
from tuvi.combos import Context
from tuvi.lunar import nam_am
from tuvi.narrative import detailed_reading
from tuvi.hopdoi import KINDS, compatibility
from tuvi.chonngay import CHO_NGUOI_LON, PURPOSES, VIEC_NHO, chua_du_tuoi
from tuvi.nhac import nhieu_ngay
from tuvi.today import today_report
from tuvi.cattoc import MODES as HAIR_MODES, pick_haircut
from tuvi.saohan import sao_han_year
from tuvi import canluong, kinhdich, tarot, tet, thansohoc
from tuvi import bandosao_luan, hoidap
from tuvi.schools import SCHOOLS
from tuvi.vannam import ke_nam, van_nam
from tuvi.vanthang import van_thang
from tuvi.verify import EVENT_KINDS, build_questions, rectify, score_answers
from tuvi.viecngay import chon_ngay as chon_ngay_viec

@asynccontextmanager
async def lifespan(_app):
    task = asyncio.create_task(_push_loop()) if os.environ.get("TUVI_PUSH", "1") == "1" else None
    yield
    if task:
        task.cancel()


app = FastAPI(title="AI Tử Vi", version="0.2.0", lifespan=lifespan)
ALLOWED_ORIGINS = os.environ.get("TUVI_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
init_db()
push.init()
activity.init()
app.include_router(auth_router)
app.include_router(feedback_router)
app.include_router(activity.router)


class UserContext(BaseModel):
    hon_nhan: Literal["doc_than", "dang_yeu", "da_ket_hon", "ly_hon"] | None = None
    cong_viec: Literal["hoc_sinh", "nhan_vien", "quan_ly", "kinh_doanh", "tu_do", "chua_di_lam", "nghi_huu"] | None = None
    con_cai: Literal["chua_co", "co_con"] | None = None
    quan_tam: list[Literal["su_nghiep", "tai_chinh", "tinh_cam", "suc_khoe", "gia_dinh", "hoc_tap", "nha_cua",
                           "xuat_ngoai"]] = Field(default_factory=list, max_length=4)
    muc_tieu: str = Field("", max_length=200)


class BirthInput(BaseModel):
    name: str = Field("", max_length=80)
    gender: Literal["nam", "nu"]
    year: int = Field(ge=1901, le=2099)
    month: int = Field(ge=1, le=12)
    day: int = Field(ge=1, le=31)
    hour: int = Field(12, ge=0, le=23)
    minute: int = Field(0, ge=0, le=59)
    calendar: Literal["duong", "am"] = "duong"
    lunar_leap: bool = False
    school: Literal["nam_phai", "thien_luong", "trung_chau"] = "nam_phai"
    leap_mode: Literal["split", "current", "next"] = "split"
    late_ty_next_day: bool = True
    context: UserContext | None = None

    def user_context(self) -> Context:
        return Context.from_dict(self.context.model_dump() if self.context else None)

    def chart(self) -> Chart:
        try:
            return Chart(ChartInput(**self.model_dump(exclude={"context"})))
        except ValueError as e:
            raise HTTPException(400, f"Ngày sinh không hợp lệ: {e}") from e

    def nam_am(self) -> int:
        try:
            return nam_sinh_am(ChartInput(**self.model_dump(exclude={"context"})))
        except ValueError as e:
            raise HTTPException(400, f"Ngày sinh không hợp lệ: {e}") from e


class YearReq(BaseModel):
    birth: BirthInput
    year: int | None = None


class DayReq(BaseModel):
    birth: BirthInput
    year: int
    month: int = Field(ge=1, le=12)
    leap: bool = False


class CompatReq(BaseModel):
    a: BirthInput
    b: BirthInput
    kind: Literal["tinh_cam", "lam_an"] = "tinh_cam"


class PickDaysReq(BaseModel):
    births: list[BirthInput] = Field(min_length=1, max_length=2)
    purpose: str
    start: date
    days: int = Field(60, ge=7, le=180)


class HaircutReq(BaseModel):
    birth: BirthInput
    mode: Literal["thuong", "doi_kieu", "tre_em"] = "thuong"
    start: date
    days: int = Field(60, ge=7, le=180)


class NumerologyReq(BaseModel):
    birth: BirthInput
    year: int | None = Field(None, ge=1901, le=2099)


class TarotDrawReq(BaseModel):
    spread: Literal["mot_la", "ba_la", "lua_chon", "celtic"] = "ba_la"
    question: str = Field("", max_length=300)
    picks: list[int] | None = Field(None, max_length=10)
    reversals: bool = True


class TarotCard(BaseModel):
    id: str = Field(pattern=r"^(m(0\d|1\d|2[01])|[wcsp](0[1-9]|1[0-4]))$")
    reversed: bool = False


class TarotAIReq(BaseModel):
    spread: Literal["mot_la", "ba_la", "lua_chon", "celtic"]
    question: str = Field("", max_length=300)
    cards: list[TarotCard] = Field(min_length=1, max_length=10)


class NatalPlace(BaseModel):
    id: str | None = Field(None, max_length=40)        # mã nơi sinh trong danh sách
    ten: str = Field("", max_length=120)
    lat: float | None = Field(None, ge=-89.9, le=89.9)
    lon: float | None = Field(None, ge=-180, le=180)
    tz: str | None = Field(None, max_length=40)          # tên IANA hoặc "+07:00" để người dùng tự sửa múi giờ


class NatalReq(BaseModel):
    birth: BirthInput
    place: NatalPlace = NatalPlace(id="ha_noi")
    house_system: Literal["placidus", "whole", "equal"] = "placidus"


class TodayReq(BaseModel):
    birth: BirthInput
    day: date | None = None
    hour: int | None = Field(None, ge=0, le=23)


class XongDatReq(BaseModel):
    chu: BirthInput | None = None                       # gia chủ có hồ sơ, hoặc chỉ biết năm sinh âm lịch
    nam: int | None = Field(None, ge=1901, le=2098)
    nha: list[BirthInput] = Field(default_factory=list, max_length=tet.NHA_TOI_DA)
    day: date | None = None


class NgayNhoReq(BaseModel):
    nho: list[dict] = Field(default_factory=list, max_length=lich.TOI_DA)

    def doc(self) -> list[lich.NgayNho]:
        try:
            return lich.doc(self.nho)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e


class LichReq(NgayNhoReq):
    birth: BirthInput
    year: int = Field(ge=1901, le=2098)
    month: int = Field(ge=1, le=12)


class HomNayReq(NgayNhoReq, TodayReq):
    pass


class DoiNgayReq(BaseModel):
    lich: Literal["duong", "am"]
    ngay: int = Field(ge=1, le=31)
    thang: int = Field(ge=1, le=12)
    nam: int = Field(ge=1901, le=2098)
    nhuan: bool = False


class VerifyScoreReq(BaseModel):
    birth: BirthInput
    answers: dict[str, str] = Field(max_length=40)      # {id câu: năm đã chọn | "nhu_nhau" | "khong_nho"}


class RectifyEvent(BaseModel):
    year: int
    kind: str


class RectifyReq(BaseModel):
    birth: BirthInput
    events: list[RectifyEvent] = Field(min_length=2, max_length=15)
    buoi: Literal["dem", "sang", "chieu", "toi"] | None = None


class AIReadingReq(BaseModel):
    birth: BirthInput
    task: Literal["tong_quan", "cung", "nam", "thang"]
    cung: str | None = None
    year: int | None = None
    month: int | None = None
    question: str | None = Field(None, max_length=500)


class ChatMsg(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)


class ChatReq(BaseModel):
    birth: BirthInput
    tarot: TarotAIReq | None = None
    natal_place: NatalPlace | None = None   # nơi sinh đã chọn ở tab Bản đồ sao (nếu có)   # lần rút Tarot gần nhất (nếu có) để AI trả lời câu hỏi về nó
    history: list[ChatMsg] = []
    message: str = Field(min_length=1, max_length=1000)


def _this_year() -> int:
    return date.today().year


@app.get("/api/health")
def health():
    return {"ok": True, "ai": ai.enabled(), "ai_provider": ai.provider_name()}


@app.get("/api/meta")
def meta():
    return {"schools": {k: v["ten"] for k, v in SCHOOLS.items()},
            "event_kinds": {k: v[2] for k, v in EVENT_KINDS.items()},
            "compat_kinds": {k: v["label"] for k, v in KINDS.items()},
            "purposes": {k: v["label"] for k, v in PURPOSES.items()},
            "viec_nho": VIEC_NHO, "hair_modes": HAIR_MODES,
            "ai_enabled": ai.enabled(), "ai_provider": ai.provider_name(), "current_year": _this_year(), "tet": tet.tom_tat(date.today())}


@app.post("/api/chart", dependencies=[Depends(limit("chart", 60))])
def chart(birth: BirthInput):
    c, (nay, toi) = birth.chart(), nam_am(date.today())
    return {**c.to_dict(), "reading": full_reading(c), "detailed": detailed_reading(c, nay, birth.user_context(), toi),
            "lifetime": lifetime_curve(c), "year": year_forecast(c, nay), "can_luong": canluong.compute(c)}


@app.post("/api/year")
def year(req: YearReq):
    c = req.birth.chart()
    y = req.year or _this_year()
    fc = year_forecast(c, y)
    if fc["tuoi"] < 1:  # năm trước khi sinh: không luận vận
        return {"year": fc, "nam": None, "year_story": [], "months": [], "sao_han": sao_han_year(c, y), "chua_sinh": True}
    nam = van_nam(c, y, req.birth.user_context(), date.today(), fc)
    return {"year": fc, "nam": nam, "year_story": ke_nam(nam), "months": month_forecast(c, y), "sao_han": sao_han_year(c, y, nam)}


@app.post("/api/thang")
def thang(req: YearReq):
    return van_thang(req.birth.chart(), req.year or _this_year(), req.birth.user_context())


@app.post("/api/kinh-dich")
def kinh_dich(req: TodayReq):
    return kinhdich.xem(req.birth.chart(), req.day or date.today(), req.birth.user_context())


@app.post("/api/days")
def days(req: DayReq):
    c = req.birth.chart()
    try:
        return {"days": day_forecast(c, req.year, req.month, req.leap)}
    except (StopIteration, ValueError) as e:
        raise HTTPException(400, "Tháng không hợp lệ") from e


@app.post("/api/lich")
def lich_thang(req: LichReq):
    return {"ngay": lich.thang_lich(req.birth.chart(), req.year, req.month, req.doc())}


@app.post("/api/ngay-nho")
def ngay_nho(req: NgayNhoReq):
    return {"sap_toi": lich.sap_toi(req.doc(), date.today())}


@app.post("/api/doi-ngay")
def doi_ngay(req: DoiNgayReq):
    try:
        return lich.doi_ngay(req.lich, req.ngay, req.thang, req.nam, req.nhuan)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/hom-nay", dependencies=[Depends(limit("chart", 60))])
def hom_nay(req: HomNayReq):
    d = _ngay_xem(req.day)
    c = req.birth.chart()
    r = today_report(c, d, req.hour, req.birth.user_context(), lich.doc_duoc(req.nho))
    r["than_so"] = thansohoc.hom_nay(c.solar, d)
    return r


def _ngay_xem(d: date | None) -> date:
    d = d or date.today()
    if not 1902 <= d.year <= 2098:
        raise HTTPException(400, "Ngày ngoài phạm vi hỗ trợ")
    return d


@app.post("/api/tet", dependencies=[Depends(limit("tet", 60))])
def lich_tet(req: TodayReq):
    c, d = req.birth.chart(), _ngay_xem(req.day)
    try:
        return tet.ke_hoach(c, d, req.hour, req.birth.user_context())
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/xong-dat")
def xong_dat(req: XongDatReq):
    if req.chu is None and req.nam is None:
        raise HTTPException(400, "Ngày tháng không hợp lệ")
    chu = req.chu.nam_am() if req.chu else req.nam
    try:
        return tet.xong_dat(chu, _ngay_xem(req.day), [(x.name, x.nam_am()) for x in req.nha])
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/cat-toc", dependencies=[Depends(limit("heavy", 30))])
def cat_toc(req: HaircutReq):
    if req.start.year < 1902 or req.start.year > 2098:
        raise HTTPException(400, "Ngày bắt đầu ngoài phạm vi hỗ trợ")
    return pick_haircut(req.birth.chart(), req.mode, req.start, req.days)


@app.post("/api/than-so-hoc", dependencies=[Depends(limit("chart", 60))])
def than_so_hoc(req: NumerologyReq):
    """Thần số học dùng ngày sinh dương lịch (lá số tự đổi nếu người dùng nhập âm lịch) và họ tên đầy đủ."""
    c = req.birth.chart()
    return thansohoc.report(req.birth.name, c.solar, req.year or _this_year(), date.today())


@app.get("/api/thuat-ngu")
def thuat_ngu():
    """Từ điển thuật ngữ Tử Vi cho người mới: 12 cung và các khái niệm hay gặp."""
    from tuvi.interpret import kb
    return kb()["thuat_ngu"]


@app.get("/api/tarot/cards")
def tarot_cards():
    """Toàn bộ 78 lá (tra cứu) và các kiểu trải bài."""
    return {"cards": tarot.all_cards(), "spreads": tarot.spreads(), "nguon": tarot.kb()["tarot"]["nguon"]}


TAROT_HISTORY_MAX = 100


def _cards_of(r: dict) -> list[dict]:
    return [{"id": p["card"]["id"], "reversed": p["card"]["nguoc_la"]} for p in r["positions"]]


@app.post("/api/tarot/draw", dependencies=[Depends(limit("chart", 60))])
def tarot_draw(req: TarotDrawReq, user: dict | None = Depends(current_user)):
    """Rút bài. Nếu đã đăng nhập, lần rút được lưu vào lịch sử (giữ tối đa 100 lần gần nhất)."""
    try:
        r = tarot.draw(req.spread, req.question, req.picks, req.reversals)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    if user:
        with connect() as c:
            cur = c.execute("INSERT INTO tarot_history (user_id, spread, question, cards_json) VALUES (?, ?, ?, ?)",
                            (user["id"], req.spread, r["cau_hoi"], json.dumps(_cards_of(r))))
            r["history_id"] = cur.lastrowid
            c.execute("DELETE FROM tarot_history WHERE user_id = ? AND id NOT IN "
                      "(SELECT id FROM tarot_history WHERE user_id = ? ORDER BY id DESC LIMIT ?)",
                      (user["id"], user["id"], TAROT_HISTORY_MAX))
    return r


@app.get("/api/tarot/history")
def tarot_history(user: dict = Depends(require_user)):
    with connect() as c:
        rows = c.execute("SELECT id, spread, question, cards_json, created_at FROM tarot_history "
                         "WHERE user_id = ? ORDER BY id DESC", (user["id"],)).fetchall()
    sp = tarot.spreads()
    out = []
    for r in rows:
        cards = json.loads(r["cards_json"])
        out.append({"id": r["id"], "spread": r["spread"], "ten": sp.get(r["spread"], {}).get("ten", r["spread"]),
                    "question": r["question"], "created_at": r["created_at"],
                    "cards": [{**x, "ten_vi": tarot.card(x["id"])["ten_vi"]} for x in cards]})
    return {"items": out}


@app.get("/api/tarot/history/{hid}")
def tarot_history_item(hid: int, user: dict = Depends(require_user)):
    with connect() as c:
        r = c.execute("SELECT spread, question, cards_json, created_at FROM tarot_history WHERE id = ? AND user_id = ?",
                      (hid, user["id"])).fetchone()
    if not r:
        raise HTTPException(404, "Không tìm thấy lần rút bài này")
    res = tarot.reading(r["spread"], [(x["id"], x["reversed"]) for x in json.loads(r["cards_json"])], r["question"])
    return {**res, "history_id": hid, "created_at": r["created_at"]}


@app.delete("/api/tarot/history/{hid}")
def tarot_history_delete(hid: int, user: dict = Depends(require_user)):
    with connect() as c:
        n = c.execute("DELETE FROM tarot_history WHERE id = ? AND user_id = ?", (hid, user["id"])).rowcount
    if not n:
        raise HTTPException(404, "Không tìm thấy lần rút bài này")
    return {"ok": True}


@app.post("/api/tarot/ai", dependencies=[Depends(limit("ai", 10))])
async def tarot_ai(req: TarotAIReq):
    _require_ai()
    try:
        r = tarot.reading(req.spread, [(c.id, c.reversed) for c in req.cards], req.question)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    return StreamingResponse(ai.stream_tarot(tarot.ai_payload(r)), media_type="text/plain; charset=utf-8")


@app.get("/api/ban-do-sao/noi-sinh")
def natal_places():
    return {"places": list(bandosao_luan.places().values())}


def _natal_for(birth: BirthInput, pl: NatalPlace, house_system: str) -> dict:
    """Bản đồ sao: ngày dương lịch + giờ phút địa phương lúc sinh (không áp quy ước giờ Tý của Tử Vi)."""
    try:
        return bandosao_luan.natal_tai(birth.chart().solar, birth.hour, birth.minute, pl.model_dump(), house_system)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/ban-do-sao", dependencies=[Depends(limit("chart", 60))])
def natal_chart(req: NatalReq):
    return _natal_for(req.birth, req.place, req.house_system)


@app.post("/api/hop-doi")
def hop_doi(req: CompatReq):
    ca, cb = req.a.chart(), req.b.chart()
    nay = date.today()
    if loi := chua_du_tuoi([ca, cb], nay, "Hợp đôi"):
        raise HTTPException(400, loi)
    res = compatibility(ca, cb, req.kind, nam_am(nay)[1])
    res["than_so_hoc"] = thansohoc.compatibility(req.a.name, ca.solar, req.b.name, cb.solar, nay.year + (nay.month == 12))
    return res


@app.post("/api/chon-ngay", dependencies=[Depends(limit("heavy", 30))])
def chon_ngay(req: PickDaysReq):
    if req.purpose not in PURPOSES:
        raise HTTPException(400, "Việc cần làm không hợp lệ")
    if req.start.year < 1902 or req.start.year > 2098:
        raise HTTPException(400, "Ngày bắt đầu ngoài phạm vi hỗ trợ")
    charts = [b.chart() for b in req.births]
    if (viec := CHO_NGUOI_LON.get(req.purpose)) and (loi := chua_du_tuoi(charts, req.start + timedelta(days=req.days), viec)):
        raise HTTPException(400, loi)
    return chon_ngay_viec(charts, req.purpose, req.start, req.days, req.births[0].user_context())


@app.post("/api/verify/questions")
def verify_questions(birth: BirthInput):
    return {"questions": build_questions(birth.chart(), nam_am(date.today())[1] - 1, birth.user_context())}


@app.post("/api/verify/score")
def verify_score(req: VerifyScoreReq):
    return score_answers(req.birth.chart(), nam_am(date.today())[1] - 1, req.birth.user_context(), req.answers)


@app.post("/api/rectify", dependencies=[Depends(limit("heavy", 30))])
def rectify_hour(req: RectifyReq):
    for e in req.events:
        if e.kind not in EVENT_KINDS:
            raise HTTPException(400, f"Loại sự kiện không hợp lệ: {e.kind}")
    c = req.birth.chart()
    return rectify(c.inp, [e.model_dump() for e in req.events], nam_am(date.today())[0], req.buoi)


def _texts(pal: dict, keys: tuple[str, ...] | None = None) -> dict:
    return {sec["title"]: [p["text"] for p in sec["paragraphs"]]
            for sec in pal["sections"] if keys is None or sec["key"] in keys}


def _ai_info(c: Chart) -> dict:
    """Thông tin lá số cho AI: thay số vị trí thô bằng tên cung để AI không đọc nhầm."""
    info = c.info()
    name = lambda pos: f"cung {c.palaces[pos].name} ({info_chi(pos)})"
    info["tu_hoa"] = {h: f"{v['star']} hóa {h.split()[1]} tại {name(v['pos'])}" for h, v in info["tu_hoa"].items()}
    info["menh_tai"] = name(info.pop("menh_pos"))
    info["than_tai"] = name(info.pop("than_pos"))
    info["tuan_tai"] = [name(p) for p in info.pop("tuan")]
    info["triet_tai"] = [name(p) for p in info.pop("triet")]
    for k in ("tz", "engine_version", "school"):
        info.pop(k, None)
    return info


def info_chi(pos: int) -> str:
    from tuvi.constants import CHI
    return CHI[pos]


def _ai_context(c: Chart, ctx: Context | None = None) -> dict:
    """Ngữ cảnh chung cho AI: thông tin lá số + luận giải luật đã rút gọn."""
    y = _this_year()
    reading = full_reading(c)
    nay, toi = nam_am(date.today())
    det = detailed_reading(c, nay, ctx, toi)
    fc = year_forecast(c, y)
    return {
        "info": _ai_info(c), "overview": reading["overview"], "domains": reading["domains"],
        "cung": {p["cung"]: _texts(p, ("chot_lai", "boi_canh", "chinh_tinh", "to_hop")) for p in det["palaces"]},
        "danh_rieng_cho_ban": [p["text"] for p in det["personal"]],
        "hoan_canh_nguoi_dung": ctx.__dict__ if ctx and not ctx.empty() else "chưa cung cấp",
        "dai_van": [{k: d[k] for k in ("from", "to", "cung", "score", "current", "text")} for d in det["dai_van"]],
        "nam_hien_tai": {"year": fc["year"], "score": fc["score"], "label": fc["label"],
                         "luan": [p["text"] for p in ke_nam(van_nam(c, y, ctx, date.today(), fc))]},
        "_det": det,
    }


def _ai_payload(c: Chart, req: AIReadingReq) -> dict:
    ctx = _ai_context(c, req.birth.user_context())
    det = ctx.pop("_det")
    if req.task == "cung":
        pal = next((p for p in det["palaces"] if p["cung"] == req.cung), None)
        if not pal:
            raise HTTPException(400, "Tên cung không hợp lệ")
        return {"info": ctx["info"], "hoan_canh_nguoi_dung": ctx["hoan_canh_nguoi_dung"],
                "cung_can_luan": req.cung, "luan_giai_luat": _texts(pal),
                "patterns": ctx["overview"]["patterns"] if req.cung == "Mệnh" else []}
    if req.task in ("nam", "thang"):
        y = req.year or _this_year()
        fc = year_forecast(c, y)
        months, nam = month_forecast(c, y), van_nam(c, y, req.birth.user_context(), date.today(), fc)
        chot = {t["label"]: t["chot"] for t in nam["tung_thang"]} if nam else {}
        return {"info": ctx["info"], "dai_van": ctx["dai_van"],
                "nam": {k: fc[k] for k in ("year", "can_chi", "tuoi", "score", "label", "domains",
                                           "thai_tue_cung", "tieu_van_cung", "dai_van_cung")},
                "luan_nam": [p["text"] for p in ke_nam(nam)],
                "thang": [{**{k: m[k] for k in ("label", "can_chi", "cung", "score", "rating", "tu_hoa")}, "chot": chot.get(m["label"], "")}
                          for m in months if req.task == "nam" or m["month"] == req.month],
                **({"luan_thang": [{k: m[k] for k in ("label", "solar_start", "solar_end", "chot", "chu_de", "dung", "cach", "mang", "nong")}
                                   for m in van_thang(c, y, req.birth.user_context())["months"] if m["month"] == req.month]}
                   if req.task == "thang" else {})}
    return ctx


def _extra_ai_context(c: Chart, name: str, y: int | None = None) -> dict:
    """Sao hạn dân gian và thần số học năm nay — để «Hỏi AI» trả lời được cả những câu này."""
    y = y or _this_year()
    sh = sao_han_year(c, y)
    if sh.get("chua_sinh"):
        sao_han = "chưa sinh"
    else:
        sao_han = {"nam": y, "tuoi_mu": sh["tuoi"], "sao": sh["sao"]["ten"], "tinh_chat_sao": sh["sao"]["y"],
                   "thang_ky": sh["sao"]["thang_ky_text"], "han": sh["han"]["ten"] if sh["han"] else None,
                   "y_han": sh["han"]["y"] if sh["han"] else None,
                   "tam_tai": sh["tam_tai"]["nam_thu"] if sh["tam_tai"]["pham"] else "không phạm",
                   "kim_lau": sh["kim_lau"]["ten"] if sh["nguoi_lon"] and sh["kim_lau"]["pham"] else "không phạm/không xét",
                   "hoang_oc": sh["hoang_oc"]["ten"] if sh["nguoi_lon"] else "không xét (dưới 18 tuổi)",
                   "thai_tue": sh["thai_tue"], "muc_luu_y": sh["tong"]["label"], "loi_khuyen": sh["loi_khuyen"],
                   "ghi_chu": "Hệ thống dân gian chỉ dựa vào tuổi và giới tính, khác lá số Tử Vi."}
    t = thansohoc.report(name, c.solar, y)
    tsh = {"so_chu_dao": t["so_chu_dao"]["label"], "y_nghia": t["so_chu_dao"]["ban_chat"],
           "so_ngay_sinh": t["so_ngay_sinh"]["label"],
           "nam_ca_nhan": {"so": t["nam_ca_nhan"]["so"], "ten": t["nam_ca_nhan"]["ten"], "y": t["nam_ca_nhan"]["y"]},
           "mui_ten": [a["ten"] for a in t["mui_ten"]],
           "dinh_cao": [{"tuoi": p["tuoi"], "so": p["so"]} for p in t["kim_tu_thap"]],
           "ghi_chu": "Thần số học Pythagoras theo sách Phillips; tính theo ngày sinh dương lịch."}
    if t.get("ten"):
        tsh["so_ten"] = t["ten"]["so_ten"]["label"]
        tsh["so_linh_hon"] = t["ten"]["linh_hon"]["label"]
    return {"sao_han_nam_nay": sao_han, "than_so_hoc": tsh}


def _require_ai():
    if not ai.enabled():
        raise HTTPException(503, "Chưa bật AI. Xem hướng dẫn trong README (Ollama miễn phí, Gemini, hoặc Claude).")


@app.post("/api/ai/reading", dependencies=[Depends(limit("ai", 10))])
async def ai_reading(req: AIReadingReq):
    _require_ai()
    c = req.birth.chart()
    payload = _ai_payload(c, req)
    payload = hoidap.scrub(payload, req.birth.name)
    question = hoidap.scrub(req.question, req.birth.name) if req.question else req.question
    return StreamingResponse(ai.stream_reading(req.task, payload, question), media_type="text/plain; charset=utf-8")


@app.post("/api/ai/chat", dependencies=[Depends(limit("ai", 10))])
async def ai_chat(req: ChatReq):
    """Hỏi đáp: chọn căn cứ đúng chủ đề câu hỏi (hoidap), AI diễn đạt, rồi tự kiểm tên sao."""
    _require_ai()
    c = req.birth.chart()
    y = hoidap.asked_year(req.message, date.today()) or _this_year()
    extra = _extra_ai_context(c, req.birth.name, y)
    if not req.natal_place:        # chưa chọn nơi sinh: chỉ nói phần không phụ thuộc nơi sinh
        try:
            nr = _natal_for(req.birth, NatalPlace(id="ha_noi"), "placidus")
            extra["ban_do_sao"] = {"bo_ba": [b["tieu_de"] + ": " + b["y"] for b in nr["big3"][:2]] + [
                "Người hỏi chưa chọn nơi sinh nên chưa tính được Cung Mọc và 12 nhà. Mời họ vào mục Bản đồ sao chọn nơi sinh."],
                "tong_quan": [], "theo_chu_de": []}
        except HTTPException:
            pass
    else:
        try:
            nr = _natal_for(req.birth, req.natal_place, "placidus")
            extra["ban_do_sao"] = {
                "bo_ba": [b["tieu_de"] + ": " + b["y"] for b in nr["big3"]], "tong_quan": nr["overview"],
                "theo_chu_de": [{"k": {f"nha:{p['nha']}", f"ht:{p['key']}"},
                                 "y": f"{p['ten']} ở {p['cung_ten']} {p['do']}, {p['nha_ten']}. {p['vi']} {p['nen']}"}
                                for p in nr["planets"]],
            }
        except HTTPException:
            pass
    if req.tarot:
        try:
            extra["tarot"] = tarot.ai_payload(tarot.reading(req.tarot.spread,
                                                            [(x.id, x.reversed) for x in req.tarot.cards], req.tarot.question))
        except ValueError:
            pass
    previous = next((m.content for m in reversed(req.history) if m.role == "user"), "")
    he_khac = hoidap.detect(req.message, previous)["he_khac"]
    if "tet" in he_khac and c.solar <= date.today():
        extra["tet"] = tet.cho_ai(c, date.today(), req.birth.user_context())
    if "hom_nay" in he_khac:
        tr = today_report(c, date.today(), ctx=req.birth.user_context())
        extra["hom_nay"] = {"ngay": f"{tr['weekday']} {tr['date']} (âm lịch {tr['lunar']['text']}, ngày {tr['can_chi']}{', ' + tr['le'] if tr['le'] else ''})",
                            "diem": tr["score"], "xep_loai": tr["rating"], "cung": tr["cung"],
                            "ly_do": [r if isinstance(r, str) else r.get("text", "") for r in tr["reasons"]],
                            "viec_nen_lam_hom_nay" if tr["viec"]["noi"] else "viec_kha_nhat_hom_nay":
                                [f"{v['ten']}" + (f", {v['gio']['khung']}" if v["gio"] else "") + f": {v['lam']}. Căn cứ: {v['vi']}"
                                 for v in tr["viec"]["nen"]],
                            "viec_nen_cho": [f"{v['ten']}" + (f", chờ tới {v['ngay']['thu']} {v['ngay']['ngan'].split()[-1]}" if v["ngay"] else "")
                                             + f". Căn cứ: {v['vi']}" for v in tr["viec"]["cho"]],
                            "nen": tr["do"], "tranh": tr["avoid"], "gio_tot": [h.get("ten", h.get("chi")) for h in tr["hours"]],
                            "thang_nay": tr["month"]}
    built = hoidap.build_pack(c, req.birth.user_context(), req.message, y, date.today(), previous, extra)

    async def gen():
        head = hoidap.day_headline(built["pack"])
        if head:
            yield head
        acc = []
        async for t in ai.stream_answer(hoidap.scrub(built["pack"], req.birth.name),
                                        hoidap.scrub([m.model_dump() for m in req.history], req.birth.name),
                                        hoidap.scrub(req.message, req.birth.name)):
            acc.append(t)
            yield t
        table = hoidap.day_table(built["pack"])
        if table:
            yield table
        note = hoidap.caution(built["topics"], req.message)
        if note:
            yield note
        warn = hoidap.check_answer("".join(acc), c, y, built["pack"])
        if warn:
            yield warn
    return StreamingResponse(gen(), media_type="text/plain; charset=utf-8")


# ---------------- Thông báo đẩy: nhắc «Hôm nay của bạn» mỗi sáng ----------------
# Chỉ nhận địa chỉ của dịch vụ đẩy thật (Apple/Google/Mozilla/Microsoft) — máy chủ sẽ gửi dữ liệu tới địa chỉ này,
# nên không cho đăng ký URL tùy ý (tránh bị lợi dụng gọi vào mạng nội bộ).
PUSH_HOSTS = ("push.apple.com", "fcm.googleapis.com", "push.services.mozilla.com", "notify.windows.com")


class PushKeys(BaseModel):
    p256dh: str = Field(max_length=200)
    auth: str = Field(max_length=100)


class PushSub(BaseModel):
    endpoint: str = Field(max_length=1000)
    keys: PushKeys


class PushSubscribeReq(NgayNhoReq):
    subscription: PushSub
    birth: BirthInput
    hour: int = Field(7, ge=5, le=11)


class PushEndpointReq(BaseModel):
    endpoint: str = Field(max_length=1000)


def _check_endpoint(url: str) -> None:
    u = urlparse(url)
    host = u.hostname or ""
    if u.scheme != "https" or not any(host == h or host.endswith("." + h) for h in PUSH_HOSTS):
        raise HTTPException(400, "Địa chỉ nhận thông báo không hợp lệ")


def _morning_for(row) -> dict:
    b = BirthInput(**json.loads(row["birth_json"]))
    return next(iter(nhieu_ngay(b.chart(), push.today_vn(), 1, b.user_context(), row["hour"], lich.doc(json.loads(row["nho_json"]))).values()))


@app.get("/api/push/key")
def push_key():
    return {"key": push.vapid()["public"]}


@app.post("/api/push/subscribe", dependencies=[Depends(limit("push", 20))])
def push_subscribe(req: PushSubscribeReq):
    _check_endpoint(req.subscription.endpoint)
    req.birth.chart()                       # lá số không hợp lệ thì báo lỗi ngay, không để tới sáng mai mới lỗi
    birth = {**req.birth.model_dump(), "name": ""}   # nhắc không cần họ tên → không lưu
    req.doc()
    push.save(req.subscription.model_dump(), birth, req.hour, req.nho)
    return {"ok": True, "hour": req.hour}


class PushNhoReq(NgayNhoReq):
    endpoint: str = Field(max_length=1000)


@app.post("/api/push/nho", dependencies=[Depends(limit("push", 20))])
def push_nho(req: PushNhoReq):
    req.doc()
    return {"ok": push.save_nho(req.endpoint, req.nho)}


@app.post("/api/push/unsubscribe")
def push_unsubscribe(req: PushEndpointReq):
    push.remove(req.endpoint)
    return {"ok": True}


@app.post("/api/push/status")
def push_status(req: PushEndpointReq):
    row = push.get(req.endpoint)
    return {"on": bool(row), "hour": row["hour"] if row else None}


@app.post("/api/push/test", dependencies=[Depends(limit("push_test", 5))])
async def push_test(req: PushEndpointReq):
    row = push.get(req.endpoint)
    if not row:
        raise HTTPException(404, "Chưa bật nhắc trên thiết bị này")
    ok = await asyncio.to_thread(push.send, row, _morning_for(row))
    if not ok:
        raise HTTPException(502, "Không gửi được thông báo — hãy tắt rồi bật lại nhắc")
    return {"ok": True}


async def _push_loop():
    log = logging.getLogger("tuvi.push")
    while True:
        try:
            for row in await asyncio.to_thread(push.due):
                msg = await asyncio.to_thread(_morning_for, row)
                if await asyncio.to_thread(push.send, row, msg):
                    push.mark_sent(row["endpoint"], push.today_vn())
        except Exception:  # noqa: BLE001 — vòng nhắc không được chết vì một lỗi lẻ
            log.exception("vòng nhắc buổi sáng lỗi")
        await asyncio.sleep(60)
