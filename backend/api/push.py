"""Thông báo đẩy (Web Push) — nhắc «Hôm nay của bạn» mỗi sáng.

- Khóa VAPID tự tạo lần đầu, lưu ở data/vapid.json (không lên git). Không cần dịch vụ trả phí: trình duyệt
  (Apple/Google/Mozilla) tự chuyển thông báo miễn phí.
- iPhone: chỉ nhận được khi app đã «Thêm vào MH chính» và mở từ đó (iOS 16.4+), trang phải chạy HTTPS.
"""
from __future__ import annotations

import base64
import json
import logging
import os
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .db import DB_PATH, connect

log = logging.getLogger("tuvi.push")
TZ = ZoneInfo("Asia/Ho_Chi_Minh")
VAPID_PATH = DB_PATH.parent / "vapid.json"
# Apple yêu cầu «sub» là mailto: hoặc https:; chỉ dùng để dịch vụ đẩy liên hệ khi có sự cố
CONTACT = os.environ.get("TUVI_PUSH_CONTACT", "mailto:lienhe@minhgiai.app")
LATE_HOURS = 3   # máy chủ tắt lúc đúng giờ hẹn thì vẫn gửi bù trong 3 giờ sau, quá nữa thì bỏ (không nhắc «buổi sáng» lúc tối)

SCHEMA = """
CREATE TABLE IF NOT EXISTS push_subs (
    endpoint TEXT PRIMARY KEY,
    sub_json TEXT NOT NULL,
    birth_json TEXT NOT NULL,
    hour INTEGER NOT NULL DEFAULT 7,
    last_sent TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def init() -> None:
    with connect() as c:
        c.executescript(SCHEMA)


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def vapid() -> dict:
    """{"private_pem": ..., "public": khóa công khai dạng base64url cho applicationServerKey}"""
    if VAPID_PATH.is_file():
        return json.loads(VAPID_PATH.read_text())
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    key = ec.generate_private_key(ec.SECP256R1())
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption()).decode()
    pub = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    data = {"private_pem": pem, "public": _b64(pub)}
    VAPID_PATH.parent.mkdir(parents=True, exist_ok=True)
    VAPID_PATH.write_text(json.dumps(data))
    os.chmod(VAPID_PATH, 0o600)
    return data


def save(sub: dict, birth: dict, hour: int) -> None:
    with connect() as c:
        c.execute("INSERT INTO push_subs (endpoint, sub_json, birth_json, hour) VALUES (?, ?, ?, ?) "
                  "ON CONFLICT(endpoint) DO UPDATE SET sub_json = excluded.sub_json, birth_json = excluded.birth_json, "
                  "hour = excluded.hour, last_sent = ''",
                  (sub["endpoint"], json.dumps(sub), json.dumps(birth, ensure_ascii=False), hour))


def remove(endpoint: str) -> None:
    with connect() as c:
        c.execute("DELETE FROM push_subs WHERE endpoint = ?", (endpoint,))


def get(endpoint: str):
    with connect() as c:
        return c.execute("SELECT * FROM push_subs WHERE endpoint = ?", (endpoint,)).fetchone()


def today_vn() -> date:
    return datetime.now(TZ).date()


def morning_message(report: dict) -> dict:
    """Tóm tắt «Hôm nay» thành một thông báo ngắn (iPhone hiện ~4 dòng)."""
    d = date.fromisoformat(report["date"])
    lich = report["lich"]
    flags = [x for x, on in (("Tam Nương", lich["tam_nuong"]), ("Nguyệt Kỵ", lich["nguyet_ky"])) if on]
    if any(r["tone"] < 0 and "xung" in r["text"] for r in report["reasons"]):
        flags.append("xung tuổi")
    parts = []
    if report["do"]:
        parts.append("Nên: " + report["do"][0].rstrip("."))
    if report["avoid"]:
        parts.append("Tránh: " + report["avoid"][0].rstrip("."))
    if report["hours"]:
        parts.append("Giờ tốt: " + ", ".join(h["chi"] for h in report["hours"][:3]))
    title = f"{report['weekday']} {d.strftime('%d/%m')} · vận riêng {report['score']} ({report['rating'].lower()})"
    if flags:
        title += " · " + ", ".join(flags)
    return {"title": title, "body": ". ".join(parts) + ".", "url": "/?tab=hom_nay", "tag": f"hom-nay-{d.isoformat()}"}


def send(row, message: dict) -> bool:
    """Gửi 1 thông báo. Trả False và xóa đăng ký nếu điện thoại đã hủy (404/410)."""
    from pywebpush import WebPushException, webpush
    try:
        webpush(subscription_info=json.loads(row["sub_json"]), data=json.dumps(message, ensure_ascii=False),
                vapid_private_key=vapid()["private_pem"], vapid_claims={"sub": CONTACT}, ttl=6 * 3600)
        return True
    except WebPushException as e:
        status = getattr(e.response, "status_code", None)
        if status in (404, 410):
            remove(row["endpoint"])
        log.warning("push lỗi %s: %s", status, str(e)[:200])
        return False


def due(now: datetime | None = None) -> list:
    now = now or datetime.now(TZ)
    today = now.date().isoformat()
    with connect() as c:
        rows = c.execute("SELECT * FROM push_subs WHERE last_sent != ?", (today,)).fetchall()
    return [r for r in rows if r["hour"] <= now.hour < r["hour"] + LATE_HOURS]


def mark_sent(endpoint: str, day: date) -> None:
    with connect() as c:
        c.execute("UPDATE push_subs SET last_sent = ? WHERE endpoint = ?", (day.isoformat(), endpoint))
