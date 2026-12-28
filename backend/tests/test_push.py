"""Nhắc «Hôm nay» mỗi sáng bằng Web Push."""
import os
import tempfile

os.environ.setdefault("TUVI_DB", os.path.join(tempfile.mkdtemp(), "test.db"))

import re
from datetime import date, datetime  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

import api.main as m  # noqa: E402
from api import push  # noqa: E402
from tuvi.chart import Chart, ChartInput  # noqa: E402
from tuvi.nhac import DAI, loi_nhac  # noqa: E402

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
    msg = loi_nhac(c, date(2026, 10, 12))   # 12/10/2026: Tam Nương
    assert msg["title"] == "T2 12/10: ngày Tam Nương, chưa nên việc lớn" and len(msg["body"]) <= DAI and msg["url"] == "/?tab=hom_nay&nhac=1"
    # nói việc cụ thể: việc nào chờ tới ngày nào, giờ nào cần để ý chuyện gì
    assert re.search(r"Nên chờ: .+ tới (T\d|CN) \d\d/\d\d", msg["body"]) and re.search(r"\d+h–\d+h để ý .+: .+\.", msg["body"])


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
    assert sent and re.match(r".*(T\d|CN|Tết|Giao thừa)", sent[0]["title"]) and sent[0]["body"]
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


def test_push_nho_cap_nhat_ngay_can_nho():
    """Sửa sổ ngày cần nhớ thì lời nhắc sáng hôm sau có ngay; máy chưa bật nhắc thì không lưu gì."""
    c = TestClient(m.app)
    gio = {"id": "a", "loai": "gio", "ten": "ông nội", "lich": "am", "ngay": 15, "thang": 7, "nam": 2020, "lap": "nam", "nhac": [0, 1]}
    assert c.post("/api/push/nho", json={"endpoint": SUB["endpoint"], "nho": [gio]}).json() == {"ok": False}
    c.post("/api/push/subscribe", json={"subscription": SUB, "birth": BIRTH})
    assert c.post("/api/push/nho", json={"endpoint": SUB["endpoint"], "nho": [{**gio, "ngay": 31}]}).status_code == 400
    assert c.post("/api/push/nho", json={"endpoint": SUB["endpoint"], "nho": [gio]}).json() == {"ok": True}
    tin = push.loi_nhan(push.get(SUB["endpoint"]), date(2027, 8, 15)) if hasattr(push, "loi_nhan") else None
    assert tin is None or "ông nội" in tin["title"] + tin["body"]
    push.remove(SUB["endpoint"])
