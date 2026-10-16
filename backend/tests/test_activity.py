"""Nhật ký hoạt động thử nghiệm: chỉ quản trị viên xem được."""
import os
import tempfile

os.environ.setdefault("TUVI_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

from fastapi.testclient import TestClient  # noqa: E402

from api import activity  # noqa: E402
from api.feedback import ADMINS  # noqa: E402
from api.main import app  # noqa: E402

IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1"


def _login(c, email):
    r = c.post("/api/auth/register", json={"email": email, "password": "matkhau123", "name": "X", "accept_terms": True})
    if r.status_code == 409:
        c.post("/api/auth/login", json={"email": email, "password": "matkhau123"})


def test_track_and_admin_only():
    guest = TestClient(app)
    ev = {"client_id": "khach-0001-abcd", "event": "view", "section": "la_so",
          "profile": {"name": "Lan", "birth": "02/03/1995 · 10:00"}}
    h = {"user-agent": IPHONE, "x-forwarded-for": "117.0.198.213"}
    assert guest.post("/api/track", json=ev, headers=h).status_code == 200
    guest.post("/api/track", json={**ev, "event": "ai_question", "section": "hoi_ai", "detail": "Năm nay có nên đổi việc?"}, headers=h)
    assert guest.post("/api/track", json={**ev, "event": "hack"}).status_code == 422       # chỉ nhận sự kiện đã khai báo

    assert guest.get("/api/admin/visitors").status_code == 401                              # chưa đăng nhập
    user = TestClient(app)
    _login(user, "nguoi-thuong@example.com")
    assert user.get("/api/admin/visitors").status_code == 403                               # không phải quản trị
    assert user.get("/api/auth/me").json()["user"]["is_admin"] is False

    ADMINS.add("quan-tri@example.com")
    admin = TestClient(app)
    _login(admin, "quan-tri@example.com")
    assert admin.get("/api/auth/me").json()["user"]["is_admin"] is True
    v = next(x for x in admin.get("/api/admin/visitors").json()["visitors"] if x["client_id"] == "khach-0001-abcd")
    assert v["names"] == "Lan" and v["events"] == 2 and v["ai_questions"] == 1
    assert v["device"] == "iPhone · Safari" and v["net"] == "117.0.198.x"                  # IP chỉ giữ 3 phần đầu
    acts = admin.get("/api/admin/activity", params={"client_id": "khach-0001-abcd"}).json()["activity"]
    assert acts[0]["event_label"] == "Hỏi AI" and acts[0]["detail"] == "Năm nay có nên đổi việc?"
    s = admin.get("/api/admin/summary").json()
    assert s["nguoi_7_ngay"] >= 1 and s["hoi_ai_7_ngay"] >= 1
    assert admin.delete("/api/admin/activity", params={"client_id": "khach-0001-abcd"}).json()["deleted"] == 2
    ADMINS.discard("quan-tri@example.com")


def test_device_names():
    assert activity._device(IPHONE + " standalone") == "iPhone · Safari (app)"
    assert activity._device("Mozilla/5.0 (Linux; Android 14) Chrome/130 Mobile Safari/537.36 Zalo") == "Android · Zalo"
    assert activity._device("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Chrome/130 Safari/537.36") == "Mac · Chrome"


def test_login_response_has_admin_flag():
    ADMINS.add("quan-tri-2@example.com")
    c = TestClient(app)
    r = c.post("/api/auth/register", json={"email": "quan-tri-2@example.com", "password": "matkhau123", "name": "Q", "accept_terms": True})
    assert r.json()["is_admin"] is True
    c.post("/api/auth/logout", json={})
    assert c.post("/api/auth/login", json={"email": "quan-tri-2@example.com", "password": "matkhau123"}).json()["is_admin"] is True
    ADMINS.discard("quan-tri-2@example.com")


def test_client_ip_ignores_spoofed_first_hop():
    from starlette.requests import Request as R
    from api.ratelimit import client_ip

    def req(xff):
        return R({"type": "http", "headers": [(b"x-forwarded-for", xff.encode())], "client": ("127.0.0.1", 1)})
    # kẻ gian tự ghi «1.2.3.4» ở đầu; Funnel nối IP thật 117.0.198.213; Next nối 127.0.0.1
    assert client_ip(req("1.2.3.4, 117.0.198.213, 127.0.0.1")) == "117.0.198.213"
    assert client_ip(req("117.0.198.213")) == "117.0.198.213"
    assert client_ip(req("100.65.62.111, 127.0.0.1")) == "127.0.0.1"     # máy trong mạng Tailscale → coi là nội bộ


def test_gop_y_flow():
    guest = TestClient(app)
    body = {"client_id": "khach-gopy-0001", "loai": "loi", "noi_dung": "Nút Gửi trên iPhone bị che",
            "section": "hoi_ai", "lien_he": "zalo 09xx", "profile": {"name": "Lan", "birth": ""}}
    assert guest.post("/api/gop-y", json=body, headers={"user-agent": IPHONE}).json()["ok"]
    assert guest.post("/api/gop-y", json={**body, "loai": "xau"}).status_code == 422
    assert guest.get("/api/admin/gop-y").status_code == 401
    ADMINS.add("quan-tri-3@example.com")
    admin = TestClient(app)
    _login(admin, "quan-tri-3@example.com")
    d = admin.get("/api/admin/gop-y").json()
    g = next(x for x in d["gop_y"] if x["client_id"] == "khach-gopy-0001")
    assert d["moi"] >= 1 and g["loai_label"] == "Báo lỗi" and g["profile_name"] == "Lan" and g["device"] == "iPhone · Safari"
    assert admin.patch(f"/api/admin/gop-y/{g['id']}", json={"trang_thai": "da_sua"}).json()["ok"]
    acts = admin.get("/api/admin/activity", params={"client_id": "khach-gopy-0001"}).json()["activity"]
    assert acts[0]["event_label"] == "Gửi góp ý" and "Nút Gửi" in acts[0]["detail"]
    admin.delete("/api/admin/activity", params={"client_id": "khach-gopy-0001"})
    assert not any(x["client_id"] == "khach-gopy-0001" for x in admin.get("/api/admin/gop-y").json()["gop_y"])
    ADMINS.discard("quan-tri-3@example.com")
