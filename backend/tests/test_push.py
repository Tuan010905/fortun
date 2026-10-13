"""Nhắc «Hôm nay» mỗi sáng bằng Web Push."""
import os
import tempfile

os.environ.setdefault("TUVI_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

from datetime import date, datetime  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

import api.main as m  # noqa: E402
from api import push  # noqa: E402
from tuvi.chart import Chart, ChartInput  # noqa: E402
from tuvi.today import today_report  # noqa: E402

BIRTH = {"name": "Thử", "gender": "nam", "year": 1990, "month": 5, "day": 15, "hour": 8}
SUB = {"endpoint": "https://web.push.apple.com/QGabc123", "keys": {"p256dh": "BPk" + "a" * 84, "auth": "x" * 22}}


def test_vapid_key_is_valid_p256_point():
    import base64
    k = push.vapid()["public"]
    raw = base64.urlsafe_b64decode(k + "=" * (-len(k) % 4))
    assert len(raw) == 65 and raw[0] == 4                     # điểm nén dạng uncompressed, đúng chuẩn applicationServerKey
    assert push.vapid()["public"] == k                         # lần sau đọc lại đúng khóa cũ


def test_morning_message_is_short_and_specific():
    c = Chart(ChartInput("Thử", "nam", 1990, 5, 15, hour=8))
    msg = push.morning_message(today_report(c, date(2026, 10, 12)))   # 12/10/2026: Tam Nương
    assert msg["title"].startswith("Thứ Hai 12/10 · vận riêng 52") and "Tam Nương" in msg["title"]
    assert "Giờ tốt:" in msg["body"] and len(msg["body"]) < 300 and msg["url"] == "/?tab=hom_nay"


def test_subscribe_status_test_unsubscribe(monkeypatch):
    c = TestClient(m.app)
    bad = {**SUB, "endpoint": "https://evil.example.com/x"}
    assert c.post("/api/push/subscribe", json={"subscription": bad, "birth": BIRTH}).status_code == 400
    assert c.post("/api/push/subscribe", json={"subscription": {**SUB, "endpoint": "http://web.push.apple.com/x"},
                                               "birth": BIRTH}).status_code == 400
    assert c.post("/api/push/subscribe", json={"subscription": SUB, "birth": BIRTH, "hour": 6}).json()["hour"] == 6
    assert c.post("/api/push/status", json={"endpoint": SUB["endpoint"]}).json() == {"on": True, "hour": 6}
    sent = []
    monkeypatch.setattr(push, "send", lambda row, msg: sent.append(msg) or True)
    assert c.post("/api/push/test", json={"endpoint": SUB["endpoint"]}).status_code == 200
    assert sent and "vận riêng" in sent[0]["title"]
    c.post("/api/push/unsubscribe", json={"endpoint": SUB["endpoint"]})
    assert c.post("/api/push/status", json={"endpoint": SUB["endpoint"]}).json()["on"] is False


def test_due_window_and_once_per_day():
    push.save(SUB, BIRTH, 7)
    at = lambda h: datetime(2026, 10, 13, h, 5, tzinfo=push.TZ)  # noqa: E731
    ends = lambda h: [r["endpoint"] for r in push.due(at(h))]    # noqa: E731
    assert SUB["endpoint"] not in ends(6)                         # chưa tới giờ
    assert SUB["endpoint"] in ends(7) and SUB["endpoint"] in ends(9)
    assert SUB["endpoint"] not in ends(10)                        # quá 3 giờ thì không gửi «buổi sáng» nữa
    push.mark_sent(SUB["endpoint"], date(2026, 10, 13))
    assert SUB["endpoint"] not in ends(8)                         # mỗi ngày chỉ một lần
    push.remove(SUB["endpoint"])


def test_subscription_does_not_store_name():
    import json
    c = TestClient(m.app)
    c.post("/api/push/subscribe", json={"subscription": SUB, "birth": BIRTH})
    assert json.loads(push.get(SUB["endpoint"])["birth_json"])["name"] == ""
    push.remove(SUB["endpoint"])
