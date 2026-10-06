import os
import tempfile

os.environ["TUVI_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

BIRTH = {"name": "Thử", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}


def test_register_login_profiles_flow():
    c = TestClient(app)
    r = c.post("/api/auth/register", json={"email": "Test@Example.com", "password": "matkhau123", "name": "T", "accept_terms": True})
    assert r.status_code == 200 and r.json()["email"] == "test@example.com"
    assert c.get("/api/auth/me").json()["user"]["email"] == "test@example.com"
    # trùng email
    assert c.post("/api/auth/register", json={"email": "test@example.com", "password": "matkhau123", "accept_terms": True}).status_code == 409
    # lưu, sửa, xóa lá số
    p = c.post("/api/profiles", json={"label": "Tôi", "relation": "ban_than", "birth": BIRTH}).json()
    assert p["birth"]["year"] == 1990
    p2 = c.put(f"/api/profiles/{p['id']}", json={"label": "Tôi (sửa)", "relation": "ban_than", "birth": BIRTH}).json()
    assert p2["label"] == "Tôi (sửa)"
    assert len(c.get("/api/profiles").json()["profiles"]) == 1
    # ngày không tồn tại
    bad = {**BIRTH, "month": 2, "day": 31}
    assert c.post("/api/profiles", json={"label": "x", "birth": bad}).status_code == 400
    # đăng xuất → không truy cập được
    c.post("/api/auth/logout")
    assert c.get("/api/profiles").status_code == 401
    # sai mật khẩu / đúng mật khẩu
    assert c.post("/api/auth/login", json={"email": "test@example.com", "password": "sai"}).status_code == 401
    assert c.post("/api/auth/login", json={"email": "test@example.com", "password": "matkhau123"}).status_code == 200
    assert c.delete(f"/api/profiles/{p['id']}").json()["ok"]


def test_isolation_between_users():
    a, b = TestClient(app), TestClient(app)
    a.post("/api/auth/register", json={"email": "a@x.vn", "password": "matkhau123", "accept_terms": True})
    b.post("/api/auth/register", json={"email": "b@x.vn", "password": "matkhau123", "accept_terms": True})
    pid = a.post("/api/profiles", json={"label": "A", "birth": BIRTH}).json()["id"]
    assert b.delete(f"/api/profiles/{pid}").status_code == 404
    assert b.get("/api/profiles").json()["profiles"] == []


def test_delete_account():
    c = TestClient(app)
    c.post("/api/auth/register", json={"email": "del@x.vn", "password": "matkhau123", "accept_terms": True})
    c.post("/api/profiles", json={"label": "A", "birth": BIRTH})
    assert c.delete("/api/auth/me").json()["ok"]
    assert c.post("/api/auth/login", json={"email": "del@x.vn", "password": "matkhau123", "accept_terms": True}).status_code == 401


def test_terms_required_and_password_change():
    c = TestClient(app)
    assert c.post("/api/auth/register", json={"email": "t@x.vn", "password": "matkhau123"}).status_code == 400
    assert c.post("/api/auth/register", json={"email": "t@x.vn", "password": "matkhau123", "accept_terms": True}).status_code == 200
    assert c.post("/api/auth/password", json={"old_password": "sai", "new_password": "moi12345"}).status_code == 400
    assert c.post("/api/auth/password", json={"old_password": "matkhau123", "new_password": "moi12345"}).status_code == 200
    c.post("/api/auth/logout")
    assert c.post("/api/auth/login", json={"email": "t@x.vn", "password": "moi12345"}).status_code == 200


def test_feedback_upsert_and_admin_only():
    c = TestClient(app)
    body = {"client_id": "client-abc-123", "src": "tai_ky", "cung": "Tài Bạch", "section": "to_hop",
            "text": "Vì cung Tài Bạch có Hóa Kỵ…", "vote": -1, "reason": "chung_chung"}
    assert c.post("/api/feedback", json=body).status_code == 200
    assert c.post("/api/feedback", json={**body, "vote": 1, "reason": ""}).status_code == 200  # đổi ý → cập nhật
    assert c.post("/api/feedback", json={**body, "reason": "xyz"}).status_code == 400
    assert c.get("/api/feedback/summary").status_code == 403


def test_tarot_history():
    anon, a, b = TestClient(app), TestClient(app), TestClient(app)
    r = anon.post("/api/tarot/draw", json={"spread": "ba_la"}).json()
    assert "history_id" not in r                                   # khách: không lưu
    assert anon.get("/api/tarot/history").status_code == 401
    a.post("/api/auth/register", json={"email": "tarot@x.vn", "password": "matkhau123", "accept_terms": True})
    b.post("/api/auth/register", json={"email": "tarot2@x.vn", "password": "matkhau123", "accept_terms": True})
    d = a.post("/api/tarot/draw", json={"spread": "celtic", "question": "Công việc?"}).json()
    hid = d["history_id"]
    items = a.get("/api/tarot/history").json()["items"]
    assert items[0]["id"] == hid and items[0]["question"] == "Công việc?" and len(items[0]["cards"]) == 10
    again = a.get(f"/api/tarot/history/{hid}").json()
    assert [p["card"]["id"] for p in again["positions"]] == [p["card"]["id"] for p in d["positions"]]
    assert [p["card"]["nguoc_la"] for p in again["positions"]] == [p["card"]["nguoc_la"] for p in d["positions"]]
    assert b.get(f"/api/tarot/history/{hid}").status_code == 404   # người khác không xem được
    assert b.delete(f"/api/tarot/history/{hid}").status_code == 404
    assert a.delete(f"/api/tarot/history/{hid}").json()["ok"]
    assert a.get("/api/tarot/history").json()["items"] == []
    # xóa tài khoản thì lịch sử bị xóa theo
    a.post("/api/tarot/draw", json={"spread": "mot_la"})
    a.delete("/api/auth/me")
    from api.db import connect
    with connect() as c:
        assert c.execute("SELECT COUNT(*) FROM tarot_history t LEFT JOIN users u ON u.id = t.user_id "
                         "WHERE u.id IS NULL").fetchone()[0] == 0


def test_ai_chat_context_has_new_systems():
    from api.main import _extra_ai_context
    from tuvi.chart import Chart, ChartInput
    ctx = _extra_ai_context(Chart(ChartInput("Nguyễn Văn An", "nam", 1990, 5, 15, hour=8)), "Nguyễn Văn An")
    assert ctx["sao_han_nam_nay"]["sao"] and ctx["than_so_hoc"]["so_chu_dao"] == "3"
    assert ctx["than_so_hoc"]["so_ten"]
