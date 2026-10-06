"""Phản hồi 👍/👎 trên từng đoạn luận giải — dữ liệu để biết luật nào chung chung hoặc sai."""
from __future__ import annotations

import hashlib
import os

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .auth import current_user
from .db import connect
from .ratelimit import limit

router = APIRouter(prefix="/api")
REASONS = {"chung_chung": "Chung chung", "khong_dung": "Không đúng với tôi", "kho_hieu": "Khó hiểu",
           "dung": "Rất đúng", "huu_ich": "Hữu ích"}
ADMINS = {e.strip().lower() for e in os.environ.get("TUVI_ADMIN_EMAILS", "").split(",") if e.strip()}


class FeedbackReq(BaseModel):
    client_id: str = Field(min_length=8, max_length=64)
    src: str = Field(min_length=1, max_length=80)
    cung: str = Field("", max_length=20)
    section: str = Field("", max_length=40)
    text: str = Field(min_length=1, max_length=2000)
    vote: int = Field(ge=-1, le=1)
    reason: str = ""


@router.post("/feedback", dependencies=[Depends(limit("feedback", 60))])
def give_feedback(req: FeedbackReq, user: dict | None = Depends(current_user)):
    if req.vote == 0:
        raise HTTPException(400, "vote phải là 1 hoặc -1")
    if req.reason and req.reason not in REASONS:
        raise HTTPException(400, "Lý do không hợp lệ")
    h = hashlib.sha256(req.text.encode()).hexdigest()[:32]
    with connect() as c:
        c.execute(
            "INSERT INTO feedback (user_id, client_id, src, cung, section, text_hash, text, vote, reason) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(client_id, text_hash) DO UPDATE SET vote = excluded.vote, reason = excluded.reason, "
            "created_at = datetime('now')",
            (user["id"] if user else None, req.client_id, req.src, req.cung, req.section, h, req.text[:600],
             req.vote, req.reason))
    return {"ok": True}


@router.get("/feedback/summary")
def feedback_summary(user: dict | None = Depends(current_user)):
    """Tổng hợp theo luật/đoạn: dành cho quản trị (email trong TUVI_ADMIN_EMAILS)."""
    if not user or user["email"] not in ADMINS:
        raise HTTPException(403, "Chỉ quản trị viên được xem.")
    with connect() as c:
        rows = c.execute(
            "SELECT src, SUM(vote = 1) AS up, SUM(vote = -1) AS down, "
            "SUM(reason = 'chung_chung') AS generic, SUM(reason = 'khong_dung') AS wrong, "
            "SUM(reason = 'kho_hieu') AS unclear, MAX(text) AS sample "
            "FROM feedback GROUP BY src ORDER BY down DESC, up DESC LIMIT 200").fetchall()
    return {"items": [dict(r) for r in rows], "reasons": REASONS}
