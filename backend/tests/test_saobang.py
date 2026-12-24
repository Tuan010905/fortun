"""Bảng thiên văn rút gọn so với bản gốc NASA JPL DE440s (cần data/ephem/de440s.bsp)."""
import random
from datetime import datetime, timedelta, timezone

import pytest

from tuvi import bandosao_goc as goc
from tuvi import saobang as bang


def _lech(a, b):
    return abs((a - b + 180) % 360 - 180) * 3600          # giây cung


@pytest.mark.skipif(not goc.EPHEM.exists(), reason="chưa tải de440s.bsp")
def test_khop_ban_goc():
    from skyfield.framelib import ecliptic_frame
    ts, eph = goc.sky()
    r = random.Random(20)
    utc = [datetime(1900, 1, 2, tzinfo=timezone.utc) + timedelta(minutes=r.randrange(105_190_000)) for _ in range(1500)]
    t, d = ts.from_datetimes(utc), [bang.ngay_tt(u) for u in utc]
    assert max(abs(x + bang.J2000 - y) for x, y in zip(d, t.tt)) * 86400 < 0.001
    nhin = eph["earth"].at(t)
    mat_troi = nhin.observe(eph["sun"]).apparent()
    for k, ma in goc.MA.items():
        a = nhin.observe(eph[ma]).apparent()
        xa = [99] * len(d) if k == "sun" else a.separation_from(mat_troi).degrees
        for x, y, z in zip(d, a.frame_latlon(ecliptic_frame)[1].degrees, xa):
            # sát sau Mặt Trời, bản gốc tính thêm ánh sáng bị bẻ cong; bảng bỏ qua
            assert _lech(bang.kinh_do(k, x), y) < (0.5 if z > 1 else 10), (k, x)
    assert max(_lech(bang.gio_sao(x), y * 15) for x, y in zip(d, t.gast)) < 0.2
    for i in range(0, len(d), 10):
        assert _lech(bang.kinh_do("node", d[i]), goc.nut_that(t[i])) < 0.05
        assert abs(bang.do_nghieng(d[i]) - goc.do_nghieng(t[i])) * 3600 < 0.001


def test_ngoai_pham_vi():
    with pytest.raises(ValueError):
        bang.kinh_do("sun", bang.ngay_tt(datetime(1850, 1, 1, tzinfo=timezone.utc)))
