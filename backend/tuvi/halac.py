"""Bát tự Hà Lạc: đổi bốn trụ giờ sinh thành quẻ Kinh Dịch (tương truyền của Trần Đoàn).

Kết quả: quẻ Tiên thiên (nửa đời đầu) + hào nguyên đường, quẻ Hậu thiên (nửa đời sau), vận từng hào 6/9 năm, quẻ từng năm.
Luật và chỗ các nguồn khác nhau: docs/KIEM_DUYET.md mục 12. Hào đếm 1..6 từ dưới lên; quẻ là chuỗi 6 ký tự '1' dương, '0' âm.
"""
from __future__ import annotations

import math
from functools import lru_cache

from .chart import Chart
from .constants import CAN, CHI
from .interpret import kb
from .lunar import _sun_longitude, jd_from_date

QUAI = {"Càn": "111", "Đoài": "110", "Ly": "101", "Chấn": "100", "Tốn": "011", "Khảm": "010", "Cấn": "001", "Khôn": "000"}
TEN_QUAI = {v: k for k, v in QUAI.items()}
SO_QUAI = {1: "Khảm", 2: "Khôn", 3: "Chấn", 4: "Tốn", 6: "Càn", 7: "Đoài", 8: "Cấn", 9: "Ly"}
#          Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý
SO_CAN = [6, 2, 8, 7, 1, 9, 3, 4, 6, 2]
#          Tý      Sửu      Dần     Mão     Thìn     Tị      Ngọ     Mùi      Thân    Dậu     Tuất     Hợi
SO_CHI = [(1, 6), (5, 10), (3, 8), (3, 8), (5, 10), (2, 7), (2, 7), (5, 10), (4, 9), (4, 9), (5, 10), (1, 6)]
CHI_TON = ("010010", "100010", "001010")   # Khảm, Truân, Kiển — đổi Hậu thiên theo lệ riêng
HAO_TEN = ["sơ", "nhị", "tam", "tứ", "ngũ", "thượng"]


@lru_cache(maxsize=1)
def _lookup() -> dict[str, int]:
    return {QUAI[v["duoi"]] + QUAI[v["tren"]]: k for k, v in kb()["kinh_dich_han"].items()}


def so_que(q: str) -> int:
    return _lookup()[q]


def flip(q: str, hao: int) -> str:
    i = hao - 1
    return q[:i] + ("0" if q[i] == "1" else "1") + q[i + 1:]


def pillars(c: Chart) -> dict:
    """Bốn trụ theo tiết khí (năm đổi ở Lập Xuân, tháng đổi ở các Tiết); ngày, giờ lấy như lá số."""
    s = c.solar
    jd = jd_from_date(s.day, s.month, s.year) + (c.inp.hour - 12) / 24 - c.tz / 24
    deg = math.degrees(_sun_longitude(jd)) % 360
    y = s.year - 1 if s.month <= 2 and 270 <= deg < 315 else s.year
    y_can, y_chi = (y + 6) % 10, (y + 8) % 12
    k = int(((deg - 315) % 360) // 30)                       # 0 = tháng Dần
    m_can = (y_can % 5 * 2 + 2 + k) % 10
    return {"nam": (y_can, y_chi), "thang": (m_can, (2 + k) % 12), "ngay": (c.day_can, c.day_chi),
            "gio": (c.hour_can, c.hour_chi), "nam_so": y, "thang_so": k + 1, "sau_ha_chi": 90 <= deg < 270}


def tong_so(tru: list[tuple[int, int]]) -> tuple[int, int]:
    nums = [n for can, chi in tru for n in (SO_CAN[can], *SO_CHI[chi])]
    return sum(n for n in nums if n % 2), sum(n for n in nums if n % 2 == 0)


def _rut(n: int, moc: int) -> int:
    if n > moc:
        n -= moc
    elif n == 30:      # địa số đúng 30 → 3; thiên số đúng 25 → 5 (lấy hàng đơn vị)
        return 3
    return n % 10 or n // 10


def _quai_cua(so: int, nam_so: int, nam_gioi: bool, duong: bool) -> str:
    if so != 5:
        return SO_QUAI[so]
    vi_tri = (nam_so - 1864) % 180
    if vi_tri < 60:                                          # thượng nguyên
        return "Cấn" if nam_gioi else "Khôn"
    if vi_tri < 120:                                         # trung nguyên
        return "Cấn" if nam_gioi == duong else "Khôn"
    return "Ly" if nam_gioi else "Đoài"                      # hạ nguyên


def lap_que(thien: int, dia: int, nam_so: int, nam_gioi: bool, duong: bool) -> str:
    a = QUAI[_quai_cua(_rut(thien, 25), nam_so, nam_gioi, duong)]
    b = QUAI[_quai_cua(_rut(dia, 30), nam_so, nam_gioi, duong)]
    return b + a if nam_gioi == duong else a + b             # dương nam, âm nữ: thiên ở trên


def nguyen_duong(q: str, gio: int, nam_gioi: bool, sau_ha_chi: bool) -> int:
    """Hào chủ theo giờ sinh (gio: 0 = Tý). Giờ Tý–Tị lấy hào dương trước, Ngọ–Hợi lấy hào âm trước."""
    duong_gio, i = gio < 6, gio % 6
    if q in ("111111", "000000"):
        nguoc = (q == "111111" and not nam_gioi and not sau_ha_chi) or (q == "000000" and nam_gioi and sau_ha_chi)
        if nguoc:
            return (6 - i % 3) if duong_gio else (3 - i % 3)
        return (1 if duong_gio else 4) + i % 3
    chinh = [h for h in range(1, 7) if (q[h - 1] == "1") == duong_gio]
    phu = [h for h in range(1, 7) if h not in chinh]
    n = len(chinh)
    luot = chinh * 2 if n <= 3 else chinh
    return (luot + phu)[i]


def hau_thien(q: str, hao: int, thang_duong: bool) -> tuple[str, int]:
    f = flip(q, hao)
    doi = True
    if q in CHI_TON and hao >= 5:
        doi = thang_duong if hao == 5 else not thang_duong
    if not doi:
        return f, hao
    return f[3:] + f[:3], hao - 3 if hao > 3 else hao + 3


def cac_van(tien: str, nd1: int, hau: str, nd2: int) -> list[dict]:
    out, tuoi = [], 1
    for ten, q, nd in (("Tiên thiên", tien, nd1), ("Hậu thiên", hau, nd2)):
        for k in range(6):
            h = (nd - 1 + k) % 6 + 1
            n = 9 if q[h - 1] == "1" else 6
            out.append({"chang": ten, "que": q, "hao": h, "tu": tuoi, "den": tuoi + n - 1})
            tuoi += n
    return out


def que_nam(q: str, hao: int, thu: int, nam_dau_duong: bool) -> tuple[str, int]:
    """Quẻ của năm thứ `thu` (1..) trong vận hào `hao`, kèm hào vừa động."""
    ung = (hao + 2) % 6 + 1
    if q[hao - 1] == "0":
        seq = [(hao - 1 + k) % 6 + 1 for k in range(6)]
    else:
        seq = [None if nam_dau_duong else hao, ung] + [(hao - 1 + k) % 6 + 1 for k in range(7)]
    dong = hao
    for h in seq[:thu]:
        if h:
            q, dong = flip(q, h), h
    return q, dong


def mo_ta(q: str, hao: int | None = None) -> dict:
    n = so_que(q)
    k, h = kb()["kinh_dich"][n], kb()["kinh_dich_han"][n]
    out = {"so": n, "ten": k["ten"], "han": h["han"], "vach": q, "duoi": h["duoi"], "tren": h["tren"],
           **{x: k[x] for x in ("y", "viec", "tien", "tinh", "khuyen")}, "quai_tu": h["quai"]}
    if hao:
        tone, text = k["hao"][hao - 1].split("| ", 1)
        out["hao"] = {"so": hao, "ten": f"hào {hao}", "tone": int(tone), "y": text, "han": h["hao"][hao - 1]}
    return out


def _chieu(tone: int, diem: int) -> str:
    """So sắc thái hào (−2..2) với điểm Tử Vi (50 là trung bình)."""
    a = 1 if tone > 0 else -1 if tone < 0 else 0
    b = 1 if diem >= 58 else -1 if diem < 45 else 0
    if a and a == b:
        return "cung_tot" if a > 0 else "cung_xau"
    if a and b:
        return "que_tot" if a > 0 else "que_xau"
    return "trung_tinh"


SO_SANH = {
    "cung_tot": "Hai phép cùng cho là thuận. Đây là lúc đáng dồn sức nhất.",
    "cung_xau": "Hai phép cùng nhắc dè dặt. Nên giữ phần chắc, hoãn việc lớn.",
    "que_tot": "Hai phép trái nhau: Tử Vi chấm thấp, quẻ lại tốt. Việc lớn nên theo bên dè dặt, chỉ làm vào tháng điểm cao ở Vận tháng. Còn cách cư xử thì theo lời quẻ.",
    "que_xau": "Hai phép trái nhau: Tử Vi chấm thuận, quẻ lại răn. Việc vẫn làm được, miễn tránh đúng điều quẻ nhắc ở trên.",
    "trung_tinh": "Hai phép không bên nào nói mạnh. Nên xem điểm từng mảng ở Vận năm và chọn tháng ở Vận tháng rồi hãy quyết.",
}


def compute(c: Chart, year: int) -> dict:
    from .analysis import Analyzer
    from .forecast import year_forecast

    t = pillars(c)
    tru = [t[k] for k in ("nam", "thang", "ngay", "gio")]
    thien, dia = tong_so(tru)
    duong = t["nam"][0] % 2 == 0
    q1 = lap_que(thien, dia, t["nam_so"], c.is_male, duong)
    nd1 = nguyen_duong(q1, c.hour_chi, c.is_male, t["sau_ha_chi"])
    q2, nd2 = hau_thien(q1, nd1, t["thang_so"] % 2 == 1)

    an = Analyzer(c)
    diem_tuoi = {}
    for p in c.palaces:
        for a in range(p.dai_van_start, p.dai_van_start + 10):
            diem_tuoi[a] = (an.score(p.pos), p.name)
    tuoi = year - c.lunar_year + 1
    van = []
    for v in cac_van(q1, nd1, q2, nd2):
        m = mo_ta(v["que"], v["hao"])
        ds = [diem_tuoi[a] for a in range(v["tu"], v["den"] + 1) if a in diem_tuoi]
        diem = round(sum(d for d, _ in ds) / len(ds)) if ds else None
        van.append({"chang": v["chang"], "que": m["ten"], "hao": m["hao"], "tu": v["tu"], "den": v["den"],
                    "nam_tu": c.lunar_year + v["tu"] - 1, "nam_den": c.lunar_year + v["den"] - 1,
                    "hien_tai": v["tu"] <= tuoi <= v["den"], "tu_vi": diem,
                    "dai_van": list(dict.fromkeys(n for _, n in ds)),
                    "so_sanh": _chieu(m["hao"]["tone"], diem) if diem is not None else None})

    nam = None
    cur = next(((v, r) for v, r in zip(cac_van(q1, nd1, q2, nd2), van) if r["hien_tai"]), None)
    if cur:
        v, r = cur
        qn, dong = que_nam(v["que"], v["hao"], tuoi - v["tu"] + 1, r["nam_tu"] % 2 == 0)
        diem = year_forecast(c, year)["score"]
        m = mo_ta(qn, dong)
        kieu = _chieu(m["hao"]["tone"], diem)
        nam = {"nam": year, "tuoi": tuoi, **m, "tu_vi": diem, "so_sanh": kieu, "so_sanh_chu": SO_SANH[kieu]}
    ten = lambda x: f"{CAN[x[0]]} {CHI[x[1]]}"
    return {"tru": {k: ten(t[k]) for k in ("nam", "thang", "ngay", "gio")}, "thien_so": thien, "dia_so": dia,
            "tien_thien": mo_ta(q1, nd1), "hau_thien": mo_ta(q2, nd2), "doi_que_tuoi": van[6]["tu"],
            "van": van, "nam": nam, "so_sanh_chu": SO_SANH}


def tom_tat_ai(h: dict) -> dict:
    """Bản gọn cho gói Hỏi AI (gói đã gần chạm giới hạn token của nguồn miễn phí)."""
    v = next((x for x in h["van"] if x["hien_tai"]), None)
    out = {"ghi_chu": "Quẻ Kinh Dịch theo Bát tự Hà Lạc, phép khác Tử Vi; dùng để nói CÁCH ỨNG XỬ, nêu rõ tên quẻ khi dùng."}
    if v:
        out["van_hien_tai"] = f"{v['que']} hào {v['hao']['so']} ({v['nam_tu']}–{v['nam_den']}): {v['hao']['y']}"
    if h["nam"]:
        n = h["nam"]
        out["que_nam"] = f"{n['nam']} {n['ten']} hào {n['hao']['so']}: {n['hao']['y']}. {n['so_sanh_chu']}"
    return out
