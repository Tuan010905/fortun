"""Đối chiếu engine với thư viện lasotuvi (nhập âm lịch, bỏ qua tháng nhuận).

Chạy: LASOTUVI_SRC=/đường/dẫn/src python tools/compare_lasotuvi.py
"""
import os
import random
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.environ["LASOTUVI_SRC"])

from lasotuvi.App import lapDiaBan  # noqa: E402
from lasotuvi.DiaBan import diaBan  # noqa: E402

from tuvi.chart import Chart, ChartInput  # noqa: E402
from tuvi.lunar import leap_month_of_year  # noqa: E402

# Khác biệt đã biết (lasotuvi nghi lỗi hoặc khác trường phái)
SKIP = {"Quan Phủ", "Quan Phù", "Thiên Khôi", "Thiên Việt", "Phá Toái", "Thai", "Dưỡng", "Hỏa Tinh", "Linh Tinh", "Thiên Giải", "Tuần", "Triệt",
        "Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ"}


def norm(s):
    s = unicodedata.normalize("NFC", s).strip().lower()
    return {"hỷ thần": "hỷ thần", "hỉ thần": "hỷ thần", "thiên hỉ": "thiên hỷ", "quan phủ": "quan phủ",
            "tràng sinh": "tràng sinh", "trường sinh": "tràng sinh", "tử phù": "tử phù",
            "mộc dục": "mộc dục", "lâm quan": "lâm quan", "tướng quân": "tướng quân",
            "bác sỹ": "bác sĩ", "lực sỹ": "lực sĩ", "thiên quí": "thiên quý", "tấu thư": "tấu thư",
            "đẩu quân": "đẩu quân", "kình dương": "kình dương"}.get(s, s)


def theirs(lday, lmonth, lyear, hour_chi, male):
    d = lapDiaBan(diaBan, lday, lmonth, lyear, hour_chi + 1, 1 if male else -1, False, 7)
    out = {}
    for cung in d.thapNhiCung[1:]:
        for sao in cung.cungSao:
            out.setdefault(norm(sao["saoTen"]), set()).add(cung.cungSo - 1)
    return out, d.cungMenh - 1


def main(n=3000, seed=1):
    rnd = random.Random(seed)
    mism = Counter()
    menh_bad = 0
    total = 0
    for _ in range(n):
        y = rnd.randint(1930, 2030)
        m = rnd.randint(1, 12)
        dd = rnd.randint(1, 29)
        h = rnd.randint(0, 11)
        male = rnd.random() < 0.5
        ch = Chart(ChartInput("x", "nam" if male else "nu", y, m, dd, hour=h * 2 if h else 0,
                              calendar="am", tz=7))
        th, menh = theirs(dd, m, y, h, male)
        total += 1
        if menh != ch.menh:
            menh_bad += 1
        mine = {}
        for p in ch.palaces:
            for s in p.stars:
                mine.setdefault(norm(s.name), set()).add(p.pos)
        for name, poss in mine.items():
            if name in {norm(x) for x in SKIP}:
                continue
            if name in th and th[name] != poss:
                mism[name] += 1
    print(f"Lá số: {total}, sai cung Mệnh: {menh_bad}")
    print("Sao lệch:", dict(mism) or "không")
    missing = set()
    print("Sao lasotuvi không có:", sorted(set(mine) - set(th)))


if __name__ == "__main__":
    main()
