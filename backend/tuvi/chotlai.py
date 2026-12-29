"""«Chốt lại» — kết luận riêng cho từng cung, đặt trước phần luận chi tiết.

Luận từng sao tự nhiên sinh ra câu trái nhau (Hóa Lộc: thuận, Hóa Kỵ: vướng). Ở đây xếp các sao theo sức nặng, lấy điều được
và điều vướng nổi nhất, nói một kết luận, việc nên làm và năm cụ thể. Câu chữ theo sao × cung ở la_so.yaml, cách xử theo thế
của cung ở chot_lai.yaml.
"""
from __future__ import annotations

import re

from .analysis import Analyzer
from .chart import Chart
from .constants import CUNG, m12
from .forecast import diem_nam, year_forecast
from .interpret import kb
from .stars import STAR_INFO
from .vanhan import luu_nien
from .viecngay import HoanCanh

NHOM = {"Tả Phù": "Tả Hữu", "Hữu Bật": "Tả Hữu", "Thiên Khôi": "Khôi Việt", "Thiên Việt": "Khôi Việt",
        "Văn Xương": "Xương Khúc", "Văn Khúc": "Xương Khúc"}
XAU = {"Hóa Kỵ", "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp"}
DO_SANG = {"M": "miếu địa", "V": "vượng địa", "Đ": "đắc địa", "B": "bình hòa", "H": "hãm địa"}
SANG = ("M", "V", "Đ")
NANG = {"M": 1.3, "V": 1.15, "Đ": 1.0, "B": 0.6, "H": 0.9}     # hãm: phần vướng của chính tinh nặng gần bằng một sát tinh
CHIEU = ((4, 0.45), (8, 0.45), (6, 0.6))                        # hai cung tam hợp và cung đối, đúng hệ số của Analyzer
LUU_TOT, LUU_XAU = ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Lộc Tồn"), ("Hóa Kỵ", "Kình Dương", "Đà La")
# việc nên làm theo sao mà người còn nhỏ, người đã nghỉ hưu không dùng tới
CHUYEN_NGUOI_LON = re.compile("cấp trên|nghề|thu phụ|dự án|mua vé|vay|đứng tên|góp vốn|ký ")
CHUYEN_DI_LAM = re.compile("cấp trên|nghề|thu phụ|dự án|thăng|lên chức|đổi việc")
VE_SAU = ("Phu Thê", "Quan Lộc", "Tài Bạch", "Điền Trạch", "Tử Tức")
# quẻ nói về lĩnh vực nào thì gắn vào cung ấy
QUE_CUNG = {"Mệnh": "nguoi", "Quan Lộc": "viec", "Tài Bạch": "tien", "Phu Thê": "tinh"}


def _thuong(s: str) -> str:
    return s[:1].lower() + s[1:]


def _hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def hoa_cua(chart: Chart, hoa: str) -> str:
    return f"{chart.tu_hoa[hoa]['star']} hóa {hoa.split()[1]}"


def bang_sao(cung: str, hc: HoanCanh) -> dict:
    """Bảng câu của một cung, đã thay những câu không hợp với người đã kết hôn hoặc đã có con."""
    k = kb()["la_so"][cung]
    rieng = k.get("rieng", {}).get("co_con" if cung == "Tử Tức" and hc.con else hc.doi or "", {})
    return {**k, "chinh": {**k["chinh"], **rieng.get("chinh", {})}, "phu": {**k["phu"], **rieng.get("phu", {})}}


def _khong_khuyen(cung: str, nhom: str, hc: HoanCanh) -> bool:
    """Việc nên làm theo sao này có hợp người đang đọc không (người đi học, người chưa có con thì bỏ bớt)."""
    if cung == "Tử Tức" and hc.con is not True:
        return True
    k = kb()["la_so"][cung]
    chi, mau = k.get("nguoi_lon", []), CHUYEN_NGUOI_LON if hc.tre else CHUYEN_DI_LAM if hc.viec == "nghi_huu" else None
    return (hc.hoc and (chi == "tat_ca" or nhom in chi)) or bool(mau and nhom in k["phu"] and mau.search(k["phu"][nhom][1]))


def y_sao(chart: Chart, an: Analyzer, pos: int, hc: HoanCanh, doc_nhu: str | None = None) -> list[dict]:
    """Mọi sao có lời ở cung này: sao trong cung trước, rồi tới sao chiếu về, mỗi phía nặng trước.
    tu: cung chiếu về (None là sao đóng ngay trong cung). doc_nhu: đọc theo bảng câu của cung khác (đại vận đọc như Mệnh)."""
    cung = doc_nhu or chart.palaces[pos].name
    bang, ra = bang_sao(cung, hc), []
    chinh = an.main_stars(pos)
    o = pos if chinh else m12(pos + 6)
    for s in chinh or an.main_stars(o):
        b = an.bright(o, s) or "B"
        ra.append({"sao": [s], "ten": s, "nhan": f"{s} {DO_SANG[b]}" + ("" if chinh else f", mượn từ cung {chart.palaces[o].name}"),
                   "y": bang["chinh"][s][b == "H"], "lam": "", "tot": b != "H", "pos": o, "tu": None, "chinh": True,
                   "nang": STAR_INFO[s][3] * NANG[b] * (1 if chinh else 0.67)})
    for buoc, k in ((0, 1.0), *CHIEU):
        p, gom = m12(pos + buoc), {}
        for s in an.names(p):
            if NHOM.get(s, s) in bang["phu"]:
                gom.setdefault(NHOM.get(s, s), []).append(s)
        for n, ds in gom.items():
            nhe = n in XAU and n != "Hóa Kỵ" and an.bright(p, ds[0]) in SANG
            y, lam = bang["phu"][n]
            ten = hoa_cua(chart, n) if n.startswith("Hóa") else " và ".join(ds)
            ra.append({"sao": ds, "ten": ten, "nhan": ten + (" đắc địa nên nhẹ hơn" if nhe else ""), "y": y,
                       "lam": "" if _khong_khuyen(cung, n, hc) else lam, "tot": n not in XAU, "pos": p,
                       "tu": chart.palaces[p].name if buoc else None, "chinh": False,
                       "nang": sum(abs(an._star_value(p, s)) for s in ds) * k})
    return sorted(ra, key=lambda x: (x["tu"] is not None, -x["nang"]))


def chon(ds: list[dict], tot: bool) -> list[dict]:
    """Một hoặc hai điều nổi nhất của một phía; trong cung không có thì lấy một sao chiếu đủ nặng."""
    trong = [x for x in ds if x["tot"] == tot and not x["tu"]]
    if trong:
        return [trong[0]] + [x for x in trong[1:2] if x["nang"] >= 0.55 * trong[0]["nang"]]
    return [x for x in ds if x["tot"] == tot and x["nang"] >= 1][:1]


def _ke(ds: list[dict]) -> str:
    return "; ".join(f"{x['y']} ({x['nhan']}{', từ cung ' + x['tu'] + ' chiếu về' if x['tu'] else ''})" for x in ds)


def _thieu(chart: Chart, an: Analyzer, pos: int, tot: bool) -> str:
    """Trong cung không có sao tốt (hoặc xấu) nào mà điểm vẫn vậy: nói thật điểm tới từ đâu."""
    if not tot:
        return "không có sao xấu nào đóng trong cung, chỉ là ít sao đỡ, nên kết quả tùy vào sức bạn bỏ ra."
    ds = [(an._star_value(p, s) * k, f"{s} {DO_SANG[an.bright(p, s)]} ở cung {chart.palaces[p].name}")
          for p, k in ((m12(pos + b), k) for b, k in CHIEU) for s in an.main_stars(p) if an.bright(p, s) in SANG]
    ds = [t for _, t in sorted(ds, reverse=True)[:2]]
    return f"trong cung không có sao tốt nào, điểm giữ được là nhờ {' và '.join(ds)} chiếu về." if ds else ""


def cach_xu(cung: str, the: str, hc: HoanCanh) -> str:
    k = kb()["chot_lai"][cung]
    rieng = k.get("rieng", {})
    if cung == "Tử Tức" and not hc.hoc and not hc.gia and hc.con is not None:
        return rieng["co_con" if hc.con else "khong_con"][the]
    return hc.cua_bang({"chung": k, **rieng})[the]


def tuan_triet(chart: Chart, an: Analyzer, pos: int, tuoi: int) -> str:
    """Một câu duy nhất về Tuần, Triệt ở cung, để không chỗ khen chỗ chê."""
    co = an.tuan_triet(pos)
    if "Triệt" in co:
        sau = "Sách coi Triệt nặng trước 30 tuổi, " + ("bạn qua đoạn ấy rồi nên không cần lo nhiều nữa." if tuoi > 31 else "sau đó thông dần.")
        return f"**{' và '.join(co)}** đóng ở đây: {kb()['la_so'][chart.palaces[pos].name]['triet']}. {sau}"
    return "**Tuần** đóng ở đây: điều được và điều vướng ở trên đều nhẹ bớt một phần." if co else ""


def vi_sao_nam(chart: Chart, an: Analyzer, pos: int, nam: int, tot: bool) -> str:
    """Lý do của một năm: sao lưu vào thẳng cung này, hoặc vào cung mà năm ấy chuyện này đóng."""
    ln, cung = luu_nien(chart, nam), chart.palaces[pos].name
    if cung == "Mệnh":                           # điểm chung của năm chấm theo ba cung này, nên lý do cũng lấy từ đó
        cho_xet = [(ln[k], f"cung {chart.palaces[ln[k]].name}, nơi {ten} đóng") for k, ten in
                   (("thai_tue_pos", "vận năm ấy"), ("dai_van_pos", "đại vận" if ln["dai_van"] else "đồng hạn"), ("tieu_van_pos", "tiểu hạn năm ấy")) if ln[k] is not None]
    else:
        xoay = m12(ln["thai_tue_pos"] + CUNG.index(cung))
        cho_xet = [(pos, "cung này"), (xoay, f"cung {chart.palaces[xoay].name}, nơi {cung} của năm ấy đóng")]
    for p, cho in cho_xet:
        co = {s["base"]: s for s in ln["stars"] if s["pos"] == p}
        s = next((co[b] for b in (LUU_TOT if tot else LUU_XAU) if b in co), None)
        if s:
            return f", vì lưu {s['target'] + ' hóa ' + s['base'].split()[1] if s.get('target') else s['base']} vào {cho}"
    if cung == "Mệnh":
        diem, p = (max if tot else min)((an.score(p), p) for p, _ in cho_xet)
        cho = dict(cho_xet)[p]
        return f", vì {cho.split(', nơi ')[1].removesuffix(' đóng')} đóng ở cung {chart.palaces[p].name} vốn {'mạnh' if tot else 'yếu'} ({diem})" if (diem >= 57 if tot else diem < 43) else ""
    goc = an.score(xoay)
    if xoay != pos and (goc >= 57 if tot else goc < 43):
        return f", vì {cung} của năm ấy đóng ở cung {chart.palaces[xoay].name} vốn {'mạnh' if tot else 'yếu'} ({goc})"
    return ""


def cac_nam(chart: Chart, cung: str, tu: int, n: int = 6) -> list[tuple[int, int]]:
    """(năm, điểm) của một cung trong n năm, đúng điểm mà «Vận năm» đang hiện. Riêng cung Mệnh lấy điểm chung của năm."""
    dau = max(tu, chart.lunar_year)
    return [(y, year_forecast(chart, y)["score"] if cung == "Mệnh" else diem_nam(chart, cung, y)) for y in range(dau, dau + n)]


def sau_nam(chart: Chart, an: Analyzer, pos: int, tu: int) -> str:
    ds = cac_nam(chart, chart.palaces[pos].name, tu)
    cao, thap = max(ds, key=lambda x: x[1]), min(ds, key=lambda x: x[1])
    dau = f"**6 năm tới ({ds[0][0]}–{ds[-1][0]}):** "
    if cao[1] - thap[1] < 6:
        return dau + f"khá đều nhau, từ {thap[1]} đến {cao[1]} điểm, không có năm nào phải chờ hay phải tránh."
    return (dau + f"{'thuận nhất' if cao[1] >= 55 else 'khá nhất' if cao[1] >= 45 else 'dễ thở nhất'} là **{cao[0]}** ({cao[1]}/100{vi_sao_nam(chart, an, pos, cao[0], True)}); "
            f"{'cần giữ nhất' if thap[1] < 45 else 'thấp nhất'} là **{thap[0]}** ({thap[1]}/100{vi_sao_nam(chart, an, pos, thap[0], False)}).")


def chot_cung(chart: Chart, an: Analyzer, pos: int, hang: int, tuoi: int, tu_nam: int, que: dict | None, hc: HoanCanh) -> dict:
    """Trả về {parts: [(chữ, sắc thái)], stars, the, sao}; phần đầu là kết luận."""
    cung, diem = chart.palaces[pos].name, an.score(pos)
    ds = y_sao(chart, an, pos, hc)
    duoc, vuong = chon(ds, True), chon(ds, False)
    the = "thuan" if diem >= 55 else "vuong" if diem < 45 else "giang_co"
    can = {"thuan": "được nhiều hơn vướng", "vuong": "vướng nhiều hơn được", "giang_co": "được và vướng ngang nhau"}[the]
    vi = {1: "mạnh nhất trong 12 cung", 12: "yếu nhất trong 12 cung"}.get(hang, f"đứng thứ {hang} trong 12 cung")
    ghi = ""
    if hc.tre and cung in VE_SAU or hc.hoc and cung in VE_SAU[:2]:
        ghi = " Phần này nói về sau này nhiều hơn là bây giờ."
    elif cung == "Tử Tức" and hc.con is not True:
        ghi = " Chưa có con thì đọc là học trò, người nhỏ tuổi hơn hoặc dự án riêng."
    parts = [(f"Cung {cung} của bạn {diem}/100, {vi}: **{can}**.{ghi}", {"thuan": 1, "vuong": -1}.get(the, 0))]
    tot = f"{_ke(duoc)}." if duoc else _thieu(chart, an, pos, True) if the != "vuong" else ""
    xau = f"{_ke(vuong)}." if vuong else _thieu(chart, an, pos, False) if the != "thuan" else ""
    hai = [(f"**Được:** {tot}", 1)] if tot else []
    ba = [(f"**Vướng:** {xau}", -1 if vuong else 0)] if xau else []
    parts += ba + hai if the == "vuong" else hai + ba
    # việc nên làm: cách xử theo thế của cung, rồi theo sao nặng nhất trong cung ở mỗi phía (phía đang thắng nói trước)
    lam = [cach_xu(cung, the, hc)]
    for phia in ([False, True] if diem < 55 else [True, False]):
        x = next((x for x in ds if x["lam"] and x["tot"] == phia and x["nang"] >= 1.2 and not x["tu"]), None)
        if x:
            lam.append(f"{x['lam']} (vì có {x['ten']})")
    parts += [("**Nên:** " + ". ".join(_thuong(x) if i == 0 else _hoa(x) for i, x in enumerate(lam)) + ".", 0), (sau_nam(chart, an, pos, tu_nam), 0)]
    if tt := tuan_triet(chart, an, pos, tuoi):
        parts.append((tt, 0))
    if que and cung in QUE_CUNG and not (hc.hoc and cung != "Mệnh"):
        parts.append((f"**Kinh Dịch nói thêm:** {_thuong(que[QUE_CUNG[cung]]).rstrip('.')}.", 0))
    return {"parts": parts, "stars": [s for x in duoc + vuong for s in x["sao"]], "the": the, "sao": ds}
