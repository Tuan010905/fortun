"""API Tử Vi. Chạy: uvicorn api.main:app --reload --port 8000"""
from __future__ import annotations

import os
from datetime import date
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from tuvi import ai

from .auth import router as auth_router
from .feedback import router as feedback_router
from .ratelimit import limit
from .db import init_db
from tuvi.chart import Chart, ChartInput
from tuvi.forecast import day_forecast, lifetime_curve, month_forecast, year_forecast
from tuvi.interpret import full_reading
from tuvi.combos import Context
from tuvi.narrative import Narrator, detailed_reading
from tuvi.hopdoi import KINDS, compatibility
from tuvi.chonngay import PURPOSES, pick_days
from tuvi.today import today_report
from tuvi.cattoc import MODES as HAIR_MODES, pick_haircut
from tuvi.saohan import sao_han_year
from tuvi import tarot, thansohoc
from tuvi.schools import SCHOOLS
from tuvi.verify import EVENT_KINDS, build_questions, rectify, score_answers

app = FastAPI(title="AI Tử Vi", version="0.2.0")
ALLOWED_ORIGINS = os.environ.get("TUVI_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
init_db()
app.include_router(auth_router)
app.include_router(feedback_router)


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


class TodayReq(BaseModel):
    birth: BirthInput
    day: date | None = None
    hour: int | None = Field(None, ge=0, le=23)


class VerifyScoreReq(BaseModel):
    answers: dict[str, Literal["dung", "gan_dung", "khong_dung", "khong_nho"]]


class RectifyEvent(BaseModel):
    year: int
    kind: str


class RectifyReq(BaseModel):
    birth: BirthInput
    events: list[RectifyEvent] = Field(min_length=2, max_length=15)


class AIReadingReq(BaseModel):
    birth: BirthInput
    task: Literal["tong_quan", "cung", "nam", "thang"]
    cung: str | None = None
    year: int | None = None
    month: int | None = None
    question: str | None = Field(None, max_length=500)


class ChatMsg(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatReq(BaseModel):
    birth: BirthInput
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
            "hair_modes": HAIR_MODES,
            "ai_enabled": ai.enabled(), "ai_provider": ai.provider_name(), "current_year": _this_year()}


@app.post("/api/chart", dependencies=[Depends(limit("chart", 60))])
def chart(birth: BirthInput):
    c = birth.chart()
    y = _this_year()
    return {**c.to_dict(), "reading": full_reading(c), "detailed": detailed_reading(c, y, birth.user_context()),
            "lifetime": lifetime_curve(c), "year": year_forecast(c, y)}


@app.post("/api/year")
def year(req: YearReq):
    c = req.birth.chart()
    y = req.year or _this_year()
    fc = year_forecast(c, y)
    if fc["tuoi"] < 1:  # năm trước khi sinh: không luận vận
        return {"year": fc, "year_story": [], "months": [], "sao_han": sao_han_year(c, y), "chua_sinh": True}
    return {"year": fc, "year_story": Narrator(c).year_story(fc), "months": month_forecast(c, y),
            "sao_han": sao_han_year(c, y, fc["score"], fc["label"])}


@app.post("/api/days")
def days(req: DayReq):
    c = req.birth.chart()
    try:
        return {"days": day_forecast(c, req.year, req.month, req.leap)}
    except (StopIteration, ValueError) as e:
        raise HTTPException(400, "Tháng không hợp lệ") from e


@app.post("/api/hom-nay", dependencies=[Depends(limit("chart", 60))])
def hom_nay(req: TodayReq):
    d = req.day or date.today()
    if d.year < 1902 or d.year > 2098:
        raise HTTPException(400, "Ngày ngoài phạm vi hỗ trợ")
    c = req.birth.chart()
    r = today_report(c, d, req.hour)
    pd, py = thansohoc.personal_day(c.solar, d), thansohoc.personal_year(c.solar, d.year)
    tsh = thansohoc.kb()["than_so_hoc"]
    r["than_so"] = {"ngay": pd, "ngay_y": tsh["ngay_ca_nhan"][pd], "nam": py, "nam_ten": tsh["nam_ca_nhan"][py]["ten"]}
    return r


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


@app.get("/api/tarot/cards")
def tarot_cards():
    """Toàn bộ 78 lá (tra cứu) và các kiểu trải bài."""
    return {"cards": tarot.all_cards(), "spreads": tarot.spreads(), "nguon": tarot.kb()["tarot"]["nguon"]}


@app.post("/api/tarot/draw", dependencies=[Depends(limit("chart", 60))])
def tarot_draw(req: TarotDrawReq):
    try:
        return tarot.draw(req.spread, req.question, req.picks, req.reversals)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.post("/api/tarot/ai", dependencies=[Depends(limit("ai", 10))])
async def tarot_ai(req: TarotAIReq):
    _require_ai()
    try:
        r = tarot.reading(req.spread, [(c.id, c.reversed) for c in req.cards], req.question)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    return StreamingResponse(ai.stream_tarot(tarot.ai_payload(r)), media_type="text/plain; charset=utf-8")


@app.post("/api/hop-doi")
def hop_doi(req: CompatReq):
    ca, cb = req.a.chart(), req.b.chart()
    res = compatibility(ca, cb, req.kind, _this_year())
    res["than_so_hoc"] = thansohoc.compatibility(req.a.name, ca.solar, req.b.name, cb.solar, _this_year())
    return res


@app.post("/api/chon-ngay", dependencies=[Depends(limit("heavy", 30))])
def chon_ngay(req: PickDaysReq):
    if req.purpose not in PURPOSES:
        raise HTTPException(400, "Việc cần làm không hợp lệ")
    if req.start.year < 1902 or req.start.year > 2098:
        raise HTTPException(400, "Ngày bắt đầu ngoài phạm vi hỗ trợ")
    return pick_days([b.chart() for b in req.births], req.purpose, req.start, req.days)


@app.post("/api/verify/questions")
def verify_questions(birth: BirthInput):
    return {"questions": build_questions(birth.chart(), _this_year())}


@app.post("/api/verify/score")
def verify_score(req: VerifyScoreReq):
    return score_answers(req.answers)


@app.post("/api/rectify", dependencies=[Depends(limit("heavy", 30))])
def rectify_hour(req: RectifyReq):
    for e in req.events:
        if e.kind not in EVENT_KINDS:
            raise HTTPException(400, f"Loại sự kiện không hợp lệ: {e.kind}")
    c = req.birth.chart()
    return {"results": rectify(c.inp, [e.model_dump() for e in req.events])}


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
    det = detailed_reading(c, y, ctx)
    fc = year_forecast(c, y)
    return {
        "info": _ai_info(c), "overview": reading["overview"], "domains": reading["domains"],
        "cung": {p["cung"]: _texts(p, ("tong_quan", "chinh_tinh", "to_hop", "boi_canh")) for p in det["palaces"]},
        "danh_rieng_cho_ban": [p["text"] for p in det["personal"]],
        "hoan_canh_nguoi_dung": ctx.__dict__ if ctx and not ctx.empty() else "chưa cung cấp",
        "dai_van": [{k: d[k] for k in ("from", "to", "cung", "score", "current", "text")} for d in det["dai_van"]],
        "nam_hien_tai": {"year": fc["year"], "score": fc["score"], "label": fc["label"],
                         "luan": [p["text"] for p in Narrator(c).year_story(fc)]},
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
        months = month_forecast(c, y)
        return {"info": ctx["info"], "dai_van": ctx["dai_van"],
                "nam": {k: fc[k] for k in ("year", "can_chi", "tuoi", "score", "label", "domains", "actions",
                                           "thai_tue_cung", "tieu_van_cung", "dai_van_cung")},
                "luan_nam": [p["text"] for p in Narrator(c).year_story(fc)],
                "thang": [{k: m[k] for k in ("label", "can_chi", "cung", "score", "rating", "focus_domain",
                                             "actions", "tu_hoa")}
                          for m in months if req.task == "nam" or m["month"] == req.month]}
    return ctx


def _require_ai():
    if not ai.enabled():
        raise HTTPException(503, "Chưa bật AI. Xem hướng dẫn trong README (Ollama miễn phí, Gemini, hoặc Claude).")


@app.post("/api/ai/reading", dependencies=[Depends(limit("ai", 10))])
async def ai_reading(req: AIReadingReq):
    _require_ai()
    c = req.birth.chart()
    payload = _ai_payload(c, req)
    return StreamingResponse(ai.stream_reading(req.task, payload, req.question), media_type="text/plain; charset=utf-8")


@app.post("/api/ai/chat", dependencies=[Depends(limit("ai", 10))])
async def ai_chat(req: ChatReq):
    _require_ai()
    c = req.birth.chart()
    ctx = _ai_context(c, req.birth.user_context())
    ctx.pop("_det")
    ctx["thang_nam_nay"] = [{k: m[k] for k in ("label", "cung", "score", "rating", "focus_domain")}
                            for m in month_forecast(c, _this_year())]
    return StreamingResponse(ai.stream_chat(ctx, [m.model_dump() for m in req.history], req.message),
                             media_type="text/plain; charset=utf-8")
