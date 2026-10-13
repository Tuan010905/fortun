"""Đăng ký / đăng nhập bằng email + mật khẩu; lưu lá số theo tài khoản.

- Mật khẩu băm bằng scrypt (thư viện chuẩn), có salt riêng.
- Phiên đăng nhập: token ngẫu nhiên trong cookie HttpOnly; CSDL chỉ lưu SHA-256 của token.
- Giới hạn số lần đăng nhập sai để chống dò mật khẩu.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from .db import connect

COOKIE = "tv_session"
SESSION_DAYS = 30
SECURE_COOKIE = os.environ.get("TUVI_SECURE_COOKIE") == "1"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

router = APIRouter(prefix="/api")


# ---------------- mật khẩu ----------------
def hash_password(pw: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(pw.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(dk).decode()


def verify_password(pw: str, stored: str) -> bool:
    try:
        _, s, h = stored.split("$")
        dk = hashlib.scrypt(pw.encode(), salt=base64.b64decode(s), n=2 ** 14, r=8, p=1, dklen=32)
        return hmac.compare_digest(dk, base64.b64decode(h))
    except ValueError:
        return False


_DUMMY_HASH = hash_password("dummy-password-for-timing")


# ---------------- chống dò mật khẩu ----------------
_attempts: dict[str, deque] = defaultdict(deque)
MAX_ATTEMPTS, WINDOW = 8, 15 * 60


def _check_rate(key: str):
    q = _attempts[key]
    now = time.time()
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= MAX_ATTEMPTS:
        raise HTTPException(429, "Bạn thử quá nhiều lần. Vui lòng đợi 15 phút.")


def _fail(key: str):
    _attempts[key].append(time.time())


# ---------------- phiên ----------------
def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _start_session(resp: Response, user_id: int):
    token = secrets.token_urlsafe(32)
    exp = datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)
    with connect() as c:
        c.execute("DELETE FROM sessions WHERE expires_at < ?", (datetime.now(timezone.utc).isoformat(),))
        c.execute("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                  (_token_hash(token), user_id, exp.isoformat()))
    resp.set_cookie(COOKIE, token, max_age=SESSION_DAYS * 86400, httponly=True, samesite="lax",
                    secure=SECURE_COOKIE, path="/")


def current_user(tv_session: str | None = Cookie(default=None)) -> dict | None:
    if not tv_session:
        return None
    with connect() as c:
        row = c.execute(
            "SELECT u.id, u.email, u.name, s.expires_at FROM sessions s JOIN users u ON u.id = s.user_id "
            "WHERE s.token_hash = ?", (_token_hash(tv_session),)).fetchone()
    if not row or row["expires_at"] < datetime.now(timezone.utc).isoformat():
        return None
    return {"id": row["id"], "email": row["email"], "name": row["name"]}


def require_user(user: dict | None = Depends(current_user)) -> dict:
    if not user:
        raise HTTPException(401, "Bạn cần đăng nhập.")
    return user


# ---------------- API tài khoản ----------------
class RegisterReq(BaseModel):
    email: str = Field(max_length=200)
    password: str = Field(min_length=8, max_length=200)
    name: str = Field("", max_length=80)
    accept_terms: bool = False


class LoginReq(BaseModel):
    email: str = Field(max_length=200)
    password: str = Field(max_length=200)


@router.post("/auth/register")
def register(req: RegisterReq, resp: Response, request: Request):
    if not req.accept_terms:
        raise HTTPException(400, "Bạn cần đồng ý Điều khoản sử dụng và Chính sách bảo mật.")
    email = req.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(400, "Email không hợp lệ.")
    _check_rate("reg:" + (request.client.host if request.client else "?"))
    with connect() as c:
        if c.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            _fail("reg:" + (request.client.host if request.client else "?"))
            raise HTTPException(409, "Email này đã được đăng ký.")
        cur = c.execute("INSERT INTO users (email, name, pw_hash) VALUES (?, ?, ?)",
                        (email, req.name.strip(), hash_password(req.password)))
        uid = cur.lastrowid
    _start_session(resp, uid)
    return _public({"id": uid, "email": email, "name": req.name.strip()})


@router.post("/auth/login")
def login(req: LoginReq, resp: Response, request: Request):
    email = req.email.strip().lower()
    key = f"login:{email}:{request.client.host if request.client else '?'}"
    _check_rate(key)
    with connect() as c:
        row = c.execute("SELECT id, email, name, pw_hash FROM users WHERE email = ?", (email,)).fetchone()
    if not row:
        verify_password(req.password, _DUMMY_HASH)  # giữ thời gian phản hồi đồng đều
    if not row or not verify_password(req.password, row["pw_hash"]):
        _fail(key)
        raise HTTPException(401, "Email hoặc mật khẩu không đúng.")
    _start_session(resp, row["id"])
    return _public({"id": row["id"], "email": row["email"], "name": row["name"]})


@router.post("/auth/logout")
def logout(resp: Response, tv_session: str | None = Cookie(default=None)):
    if tv_session:
        with connect() as c:
            c.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(tv_session),))
    resp.delete_cookie(COOKIE, path="/")
    return {"ok": True}


def _public(user: dict) -> dict:
    """Thông tin tài khoản trả cho trình duyệt — kèm cờ quản trị để hiện lối vào /admin ngay sau khi đăng nhập."""
    from .feedback import ADMINS
    return {**user, "is_admin": user["email"].lower() in ADMINS}


@router.get("/auth/me")
def me(user: dict | None = Depends(current_user)):
    return {"user": _public(user) if user else None}


class PasswordReq(BaseModel):
    old_password: str = Field(max_length=200)
    new_password: str = Field(min_length=8, max_length=200)


@router.post("/auth/password")
def change_password(req: PasswordReq, resp: Response, user: dict = Depends(require_user)):
    key = f"pw:{user['id']}"
    _check_rate(key)
    with connect() as c:
        row = c.execute("SELECT pw_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
        if not verify_password(req.old_password, row["pw_hash"]):
            _fail(key)
            raise HTTPException(400, "Mật khẩu hiện tại không đúng.")
        c.execute("UPDATE users SET pw_hash = ? WHERE id = ?", (hash_password(req.new_password), user["id"]))
        c.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))  # đăng xuất mọi thiết bị khác
    _start_session(resp, user["id"])
    return {"ok": True}


@router.delete("/auth/me")
def delete_account(resp: Response, user: dict = Depends(require_user)):
    """Xóa vĩnh viễn tài khoản và toàn bộ lá số (quyền xóa dữ liệu cá nhân)."""
    with connect() as c:
        c.execute("DELETE FROM users WHERE id = ?", (user["id"],))
    resp.delete_cookie(COOKIE, path="/")
    return {"ok": True}


# ---------------- lá số đã lưu ----------------
RELATIONS = {"ban_than": "Bản thân", "vo_chong": "Vợ/Chồng", "nguoi_yeu": "Người yêu", "con": "Con",
             "bo_me": "Bố/Mẹ", "anh_chi_em": "Anh chị em", "ban_be": "Bạn bè", "doi_tac": "Đối tác", "khac": "Khác"}


class ProfileReq(BaseModel):
    label: str = Field(min_length=1, max_length=80)
    relation: str = "ban_than"
    birth: dict


def _profile_row(r) -> dict:
    return {"id": r["id"], "label": r["label"], "relation": r["relation"],
            "relation_label": RELATIONS.get(r["relation"], "Khác"),
            "birth": json.loads(r["birth_json"]), "created_at": r["created_at"], "updated_at": r["updated_at"]}


def _validate_birth(birth: dict) -> str:
    from .main import BirthInput  # tránh import vòng
    try:
        b = BirthInput(**birth)
    except Exception as e:  # pydantic ValidationError
        raise HTTPException(400, f"Thông tin ngày sinh không hợp lệ: {e}") from e
    b.chart()  # kiểm tra ngày tồn tại
    return json.dumps(b.model_dump(), ensure_ascii=False)


@router.get("/profiles")
def list_profiles(user: dict = Depends(require_user)):
    with connect() as c:
        rows = c.execute("SELECT * FROM profiles WHERE user_id = ? ORDER BY relation != 'ban_than', updated_at DESC",
                         (user["id"],)).fetchall()
    return {"profiles": [_profile_row(r) for r in rows], "relations": RELATIONS}


@router.post("/profiles")
def create_profile(req: ProfileReq, user: dict = Depends(require_user)):
    if req.relation not in RELATIONS:
        raise HTTPException(400, "Quan hệ không hợp lệ.")
    bj = _validate_birth(req.birth)
    with connect() as c:
        n = c.execute("SELECT COUNT(*) FROM profiles WHERE user_id = ?", (user["id"],)).fetchone()[0]
        if n >= 50:
            raise HTTPException(400, "Mỗi tài khoản lưu tối đa 50 lá số.")
        cur = c.execute("INSERT INTO profiles (user_id, label, relation, birth_json) VALUES (?, ?, ?, ?)",
                        (user["id"], req.label.strip(), req.relation, bj))
        row = c.execute("SELECT * FROM profiles WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _profile_row(row)


@router.put("/profiles/{pid}")
def update_profile(pid: int, req: ProfileReq, user: dict = Depends(require_user)):
    if req.relation not in RELATIONS:
        raise HTTPException(400, "Quan hệ không hợp lệ.")
    bj = _validate_birth(req.birth)
    with connect() as c:
        cur = c.execute("UPDATE profiles SET label = ?, relation = ?, birth_json = ?, updated_at = datetime('now') "
                        "WHERE id = ? AND user_id = ?", (req.label.strip(), req.relation, bj, pid, user["id"]))
        if cur.rowcount == 0:
            raise HTTPException(404, "Không tìm thấy lá số.")
        row = c.execute("SELECT * FROM profiles WHERE id = ?", (pid,)).fetchone()
    return _profile_row(row)


@router.delete("/profiles/{pid}")
def delete_profile(pid: int, user: dict = Depends(require_user)):
    with connect() as c:
        cur = c.execute("DELETE FROM profiles WHERE id = ? AND user_id = ?", (pid, user["id"]))
    if cur.rowcount == 0:
        raise HTTPException(404, "Không tìm thấy lá số.")
    return {"ok": True}
