"""Nhật ký hoạt động cho giai đoạn thử nghiệm: ai (thiết bị/hồ sơ) đã xem mục nào, hỏi gì — chỉ quản trị viên xem được.

- Người dùng được báo trước (thông báo lần đầu mở app + Chính sách bảo mật).
- Mỗi trình duyệt có một mã ngẫu nhiên (client_id); không lưu IP đầy đủ (chỉ 3 phần đầu) để phân biệt mạng.
- Tự xóa bản ghi cũ hơn RETENTION_DAYS ngày. Quản trị viên có thể xóa toàn bộ dữ liệu của một người.
"""
from __future__ import annotations

import re
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from .auth import current_user
from .db import connect
from .feedback import ADMINS
from .ratelimit import client_ip, limit

router = APIRouter(prefix="/api")
RETENTION_DAYS = 90

SCHEMA = """
CREATE TABLE IF NOT EXISTS activity (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL DEFAULT (datetime('now')),
    client_id TEXT NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    profile_name TEXT NOT NULL DEFAULT '',
    profile_birth TEXT NOT NULL DEFAULT '',
    event TEXT NOT NULL,
    section TEXT NOT NULL DEFAULT '',
    detail TEXT NOT NULL DEFAULT '',
    device TEXT NOT NULL DEFAULT '',
    net TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_activity_client ON activity(client_id, id);
CREATE INDEX IF NOT EXISTS idx_activity_ts ON activity(ts);
CREATE TABLE IF NOT EXISTS gop_y (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL DEFAULT (datetime('now')),
    client_id TEXT NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    profile_name TEXT NOT NULL DEFAULT '',
    loai TEXT NOT NULL,
    section TEXT NOT NULL DEFAULT '',
    noi_dung TEXT NOT NULL,
    lien_he TEXT NOT NULL DEFAULT '',
    device TEXT NOT NULL DEFAULT '',
    trang_thai TEXT NOT NULL DEFAULT 'moi'
);
CREATE INDEX IF NOT EXISTS idx_gop_y_status ON gop_y(trang_thai, id);
"""

EVENTS = Literal["open_app", "open_profile", "view", "ai_question", "ai_reading", "tarot_draw", "chon_ngay", "hop_doi",
                 "kiem_chung", "dinh_gio", "pdf", "nhac_bat", "nhac_tat", "gop_y"]
EVENT_LABEL = {
    "open_app": "Mở app", "open_profile": "Mở hồ sơ", "view": "Xem mục", "ai_question": "Hỏi AI", "ai_reading": "Luận bằng AI",
    "tarot_draw": "Rút Tarot", "chon_ngay": "Chọn ngày", "hop_doi": "Xem hợp đôi", "kiem_chung": "Kiểm chứng",
    "dinh_gio": "Định giờ sinh", "pdf": "Tải PDF", "nhac_bat": "Bật nhắc", "nhac_tat": "Tắt nhắc", "gop_y": "Gửi góp ý",
}
GOP_Y_LOAI = {"loi": "Báo lỗi", "kho_hieu": "Khó hiểu", "y_tuong": "Ý tưởng", "khen": "Khen", "khac": "Khác"}


def init() -> None:
    with connect() as c:
        c.executescript(SCHEMA)


def _device(ua: str) -> str:
    ua = ua or ""
    os_ = ("iPhone" if "iPhone" in ua else "iPad" if "iPad" in ua else "Android" if "Android" in ua
           else "Mac" if "Macintosh" in ua else "Windows" if "Windows" in ua else "Linux" if "Linux" in ua else "Khác")
    br = ("Zalo" if "Zalo" in ua else "Facebook" if "FBAN" in ua or "FB_IAB" in ua else "Edge" if "Edg/" in ua
          else "Chrome" if "Chrome/" in ua or "CriOS" in ua else "Firefox" if "Firefox" in ua or "FxiOS" in ua
          else "Safari" if "Safari" in ua else "")
    standalone = " (app)" if "standalone" in ua else ""
    return f"{os_}{' · ' + br if br else ''}{standalone}"


def _net(request: Request) -> str:
    ip = client_ip(request)
    m = re.match(r"(\d+\.\d+\.\d+)\.\d+$", ip)
    return f"{m.group(1)}.x" if m else ("máy nội bộ" if ip in ("127.0.0.1", "::1") else ip[:12] + "…")


class TrackProfile(BaseModel):
    name: str = Field("", max_length=80)
    birth: str = Field("", max_length=60)


class TrackReq(BaseModel):
    client_id: str = Field(min_length=8, max_length=64)
    event: EVENTS
    section: str = Field("", max_length=40)
    detail: str = Field("", max_length=500)
    profile: TrackProfile | None = None
    standalone: bool = False


@router.post("/track", dependencies=[Depends(limit("track", 120))])
def track(req: TrackReq, request: Request, user: dict | None = Depends(current_user)):
    ua = request.headers.get("user-agent", "") + (" standalone" if req.standalone else "")
    p = req.profile or TrackProfile()
    with connect() as c:
        c.execute("INSERT INTO activity (client_id, user_id, profile_name, profile_birth, event, section, detail, device, net) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (req.client_id, user["id"] if user else None, p.name.strip(), p.birth.strip(), req.event,
                   req.section, req.detail.strip(), _device(ua), _net(request)))
        if c.execute("SELECT abs(random()) % 200").fetchone()[0] == 0:      # thỉnh thoảng dọn bản ghi cũ
            c.execute("DELETE FROM activity WHERE ts < datetime('now', ?)", (f"-{RETENTION_DAYS} days",))
    return {"ok": True}


def require_admin(user: dict | None = Depends(current_user)) -> dict:
    if not user:
        raise HTTPException(401, "Cần đăng nhập")
    if user["email"].lower() not in ADMINS:
        raise HTTPException(403, "Chỉ quản trị viên được xem")
    return user


@router.get("/admin/summary")
def admin_summary(_: dict = Depends(require_admin)):
    with connect() as c:
        q = lambda sql, *a: c.execute(sql, a).fetchone()[0]  # noqa: E731
        return {
            "nguoi_7_ngay": q("SELECT count(DISTINCT client_id) FROM activity WHERE ts >= datetime('now','-7 days')"),
            "nguoi_hom_nay": q("SELECT count(DISTINCT client_id) FROM activity WHERE ts >= datetime('now','start of day')"),
            "luot_7_ngay": q("SELECT count(*) FROM activity WHERE ts >= datetime('now','-7 days')"),
            "hoi_ai_7_ngay": q("SELECT count(*) FROM activity WHERE event='ai_question' AND ts >= datetime('now','-7 days')"),
            "muc_xem_nhieu": [dict(r) for r in c.execute(
                "SELECT section, count(*) AS n FROM activity WHERE event='view' AND ts >= datetime('now','-7 days') "
                "GROUP BY section ORDER BY n DESC LIMIT 10")],
            "luu_giu_ngay": RETENTION_DAYS,
        }


@router.get("/admin/visitors")
def admin_visitors(_: dict = Depends(require_admin)):
    """Mỗi thiết bị (trình duyệt) một dòng: tên hồ sơ đã nhập, thiết bị, lần đầu/cuối, số lượt."""
    with connect() as c:
        rows = c.execute("""
            SELECT a.client_id, min(a.ts) AS first_seen, max(a.ts) AS last_seen, count(*) AS events,
                   sum(a.event = 'ai_question') AS ai_questions,
                   group_concat(DISTINCT nullif(a.profile_name, '')) AS names,
                   (SELECT device FROM activity b WHERE b.client_id = a.client_id ORDER BY b.id DESC LIMIT 1) AS device,
                   (SELECT net FROM activity b WHERE b.client_id = a.client_id ORDER BY b.id DESC LIMIT 1) AS net,
                   (SELECT u.email FROM activity b JOIN users u ON u.id = b.user_id
                     WHERE b.client_id = a.client_id ORDER BY b.id DESC LIMIT 1) AS email
            FROM activity a GROUP BY a.client_id ORDER BY last_seen DESC LIMIT 500""").fetchall()
    return {"visitors": [dict(r) for r in rows]}


@router.get("/admin/activity")
def admin_activity(client_id: str | None = None, n: int = 300, _: dict = Depends(require_admin)):
    n = max(1, min(n, 2000))
    with connect() as c:
        if client_id:
            rows = c.execute("SELECT * FROM activity WHERE client_id = ? ORDER BY id DESC LIMIT ?", (client_id, n))
        else:
            rows = c.execute("SELECT * FROM activity ORDER BY id DESC LIMIT ?", (n,))
        out = [dict(r) for r in rows]
    for r in out:
        r["event_label"] = EVENT_LABEL.get(r["event"], r["event"])
    return {"activity": out}


@router.delete("/admin/activity")
def admin_delete(client_id: str, _: dict = Depends(require_admin)):
    """Xóa toàn bộ nhật ký của một người (khi họ yêu cầu xóa dữ liệu)."""
    with connect() as c:
        n = c.execute("DELETE FROM activity WHERE client_id = ?", (client_id,)).rowcount
        c.execute("DELETE FROM gop_y WHERE client_id = ?", (client_id,))
    return {"ok": True, "deleted": n}


# ---------------- Góp ý của người dùng thử ----------------
class GopYReq(BaseModel):
    client_id: str = Field(min_length=8, max_length=64)
    loai: Literal["loi", "kho_hieu", "y_tuong", "khen", "khac"]
    noi_dung: str = Field(min_length=3, max_length=2000)
    section: str = Field("", max_length=40)
    lien_he: str = Field("", max_length=120)
    profile: TrackProfile | None = None
    standalone: bool = False


@router.post("/gop-y", dependencies=[Depends(limit("gop_y", 6))])
def gop_y(req: GopYReq, request: Request, user: dict | None = Depends(current_user)):
    ua = request.headers.get("user-agent", "") + (" standalone" if req.standalone else "")
    name = (req.profile.name if req.profile else "").strip()
    with connect() as c:
        c.execute("INSERT INTO gop_y (client_id, user_id, profile_name, loai, section, noi_dung, lien_he, device) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (req.client_id, user["id"] if user else None, name, req.loai, req.section, req.noi_dung.strip(),
                   req.lien_he.strip(), _device(ua)))
        c.execute("INSERT INTO activity (client_id, user_id, profile_name, event, section, detail, device, net) "
                  "VALUES (?, ?, ?, 'gop_y', ?, ?, ?, ?)",
                  (req.client_id, user["id"] if user else None, name, req.section,
                   f"[{GOP_Y_LOAI[req.loai]}] {req.noi_dung.strip()}"[:500], _device(ua), _net(request)))
    return {"ok": True}


@router.get("/admin/gop-y")
def admin_gop_y(_: dict = Depends(require_admin)):
    with connect() as c:
        rows = [dict(r) for r in c.execute("""
            SELECT g.*, u.email FROM gop_y g LEFT JOIN users u ON u.id = g.user_id
            ORDER BY g.trang_thai = 'moi' DESC, g.id DESC LIMIT 500""")]
        moi = c.execute("SELECT count(*) FROM gop_y WHERE trang_thai = 'moi'").fetchone()[0]
    for r in rows:
        r["loai_label"] = GOP_Y_LOAI.get(r["loai"], r["loai"])
    return {"gop_y": rows, "moi": moi}


class GopYStatusReq(BaseModel):
    trang_thai: Literal["moi", "da_xem", "da_sua"]


@router.patch("/admin/gop-y/{gid}")
def admin_gop_y_status(gid: int, req: GopYStatusReq, _: dict = Depends(require_admin)):
    with connect() as c:
        if not c.execute("UPDATE gop_y SET trang_thai = ? WHERE id = ?", (req.trang_thai, gid)).rowcount:
            raise HTTPException(404, "Không tìm thấy góp ý")
    return {"ok": True}
