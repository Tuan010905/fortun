"""API Tử Vi. Chạy: uvicorn api.main:app --reload --port 8000"""
from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from tuvi import ai
from tuvi.chart import Chart, ChartInput
from tuvi.forecast import day_forecast, lifetime_curve, month_forecast, year_forecast
from tuvi.interpret import full_reading
from tuvi.schools import SCHOOLS
from tuvi.verify import EVENT_KINDS, build_questions, rectify, score_answers

app = FastAPI(title="AI Tử Vi", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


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

    def chart(self) -> Chart:
        try:
            return Chart(ChartInput(**self.model_dump()))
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
    return {"ok": True, "ai": ai.enabled()}


@app.get("/api/meta")
def meta():
    return {"schools": {k: v["ten"] for k, v in SCHOOLS.items()},
            "event_kinds": {k: v[2] for k, v in EVENT_KINDS.items()},
            "ai_enabled": ai.enabled(), "current_year": _this_year()}


@app.post("/api/chart")
def chart(birth: BirthInput):
    c = birth.chart()
    y = _this_year()
    return {**c.to_dict(), "reading": full_reading(c), "lifetime": lifetime_curve(c),
            "year": year_forecast(c, y)}


@app.post("/api/year")
def year(req: YearReq):
    c = req.birth.chart()
    y = req.year or _this_year()
    return {"year": year_forecast(c, y), "months": month_forecast(c, y)}


@app.post("/api/days")
def days(req: DayReq):
    c = req.birth.chart()
    try:
        return {"days": day_forecast(c, req.year, req.month, req.leap)}
    except (StopIteration, ValueError) as e:
        raise HTTPException(400, "Tháng không hợp lệ") from e


@app.post("/api/verify/questions")
def verify_questions(birth: BirthInput):
    return {"questions": build_questions(birth.chart(), _this_year())}


@app.post("/api/verify/score")
def verify_score(req: VerifyScoreReq):
    return score_answers(req.answers)


@app.post("/api/rectify")
def rectify_hour(req: RectifyReq):
    for e in req.events:
        if e.kind not in EVENT_KINDS:
            raise HTTPException(400, f"Loại sự kiện không hợp lệ: {e.kind}")
    c = req.birth.chart()
    return {"results": rectify(c.inp, [e.model_dump() for e in req.events])}


def _ai_payload(c: Chart, req: AIReadingReq) -> dict:
    reading = full_reading(c)
    payload = {"info": c.info(), "overview": reading["overview"], "domains": reading["domains"]}
    if req.task == "tong_quan":
        payload["palaces"] = [{k: p[k] for k in ("cung", "score", "statements", "patterns")} for p in reading["palaces"]]
    elif req.task == "cung":
        p = next((p for p in reading["palaces"] if p["cung"] == req.cung), None)
        if not p:
            raise HTTPException(400, "Tên cung không hợp lệ")
        payload["palace"] = p
    else:
        y = req.year or _this_year()
        payload["year"] = year_forecast(c, y)
        months = month_forecast(c, y)
        payload["months"] = [m for m in months if req.task == "nam" or m["month"] == req.month]
    return payload


def _require_ai():
    if not ai.enabled():
        raise HTTPException(503, "Chưa bật AI. Đặt TUVI_AI_ENABLED=1 và cấu hình khóa Anthropic.")


@app.post("/api/ai/reading")
async def ai_reading(req: AIReadingReq):
    _require_ai()
    c = req.birth.chart()
    payload = _ai_payload(c, req)
    return StreamingResponse(ai.stream_reading(req.task, payload, req.question), media_type="text/plain; charset=utf-8")


@app.post("/api/ai/chat")
async def ai_chat(req: ChatReq):
    _require_ai()
    c = req.birth.chart()
    reading = full_reading(c)
    y = _this_year()
    payload = {"info": c.info(), "overview": reading["overview"], "domains": reading["domains"],
               "palaces": [{k: p[k] for k in ("cung", "score", "statements")} for p in reading["palaces"]],
               "year": year_forecast(c, y), "months": month_forecast(c, y)}
    return StreamingResponse(ai.stream_chat(payload, [m.model_dump() for m in req.history], req.message),
                             media_type="text/plain; charset=utf-8")
