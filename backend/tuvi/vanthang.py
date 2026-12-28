"""Vận từng tháng, luận theo từng mảng.

- Cung tháng (lưu nguyệt) đọc như cung Mệnh của tháng, các cung còn lại xoay theo: Quan = +4, Tài = +8, Phu Thê = +10…
- Mỗi mảng cân hai cung: cung xoay theo tháng và cung gốc cùng tên, cả hai đã phủ sao lưu năm và lưu tháng.
- Có hai cách khởi tháng Giêng: từ Thái Tuế (dùng chính) và từ Tiểu hạn (Tân Biên). Cách thứ hai chỉ để đối chiếu.
"""
from __future__ import annotations

from datetime import date, timedelta

from .analysis import Analyzer
from .chart import Chart
from .combos import Context
from .constants import CUNG, m12
from .forecast import _label, _merge, _overlay, diem_mang, loi_trai, year_forecast
from .interpret import kb
from .lunar import lunar_to_solar
from .stars import CHINH_TINH
from .vanhan import luu_nguyet, luu_nien, thang_gieng_tieu_han
from .viecngay import HoanCanh

# mảng: (tên hiện ra, cung)
MANG = {
    "cong_viec": ("Công việc", "Quan Lộc"), "tien": ("Tiền bạc", "Tài Bạch"), "tinh_cam": ("Tình cảm", "Phu Thê"),
    "suc_khoe": ("Sức khỏe", "Tật Ách"), "nha": ("Nhà cửa, gia đình", "Điền Trạch"),
}
NHOM = {"Địa Không": "Không Kiếp", "Địa Kiếp": "Không Kiếp", "Hỏa Tinh": "Hỏa Linh", "Linh Tinh": "Hỏa Linh",
        "Thiên Khôi": "Khôi Việt", "Thiên Việt": "Khôi Việt", "Văn Xương": "Xương Khúc", "Văn Khúc": "Xương Khúc",
        "Tả Phù": "Tả Hữu", "Hữu Bật": "Tả Hữu", "Đào Hoa": "Đào Hồng", "Hồng Loan": "Đào Hồng", "Thiên Hỷ": "Đào Hồng",
        "Tang Môn": "Tang Hổ", "Bạch Hổ": "Tang Hổ"}
XAU = {"Hóa Kỵ", "Kình Dương", "Đà La", "Không Kiếp", "Hỏa Linh", "Tang Hổ"}
XAU_RIENG = {("Đào Hồng", "hoc"), ("Đào Hồng", "tien"), ("Đào Hồng", "suc_khoe")}     # vui ở mảng khác nhưng hao ở mảng này
MANH = {"Hóa Lộc": 3, "Hóa Quyền": 2.5, "Hóa Khoa": 2.5, "Hóa Kỵ": 3, "Lộc Tồn": 2, "Kình Dương": 2, "Đà La": 2, "Không Kiếp": 2.2,
        "Thiên Mã": 1.2, "Đào Hồng": 1.2, "Tang Hổ": 1}
TANG = {"thang": 2.0, "nam": 1.2, "goc": 0.7}       # sao của tháng nói về tháng này nhiều nhất
CAT_HOA = ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa")


def _muc(diem: int) -> str:
    return "thuan" if diem >= 58 else "giu" if diem < 45 else "binh"


def _cac_sao(chart: Chart, pos: int, nam: list[dict], thang: list[dict]) -> list[dict]:
    """Sao đáng nói tại một cung, kèm tầng: gốc, năm, tháng."""
    out = []

    def them(ten, tang, hoa_cua=None):
        nhom = NHOM.get(ten, ten)
        if nhom not in kb()["van_thang"]["sao"]:
            return
        chu = f"{hoa_cua} hóa {ten.split()[1]}" if hoa_cua else ten
        out.append({"nhom": nhom, "chu": chu + {"thang": " của tháng", "nam": " lưu năm", "goc": " gốc"}[tang],
                    "xau": nhom in XAU, "nang": MANH.get(nhom, 1.5) * TANG[tang], "tang": tang})

    for s in thang:
        if s["pos"] == pos:
            them(s["base"], "thang", s.get("target"))
    for s in nam:
        if s["pos"] == pos:
            them(s["base"], "nam", s.get("target"))
    for st in chart.palaces[pos].stars:
        them(st.name, "goc", chart.tu_hoa[st.name]["star"] if st.name in chart.tu_hoa else None)
    return out


def _gop(sao: list[dict]) -> list[dict]:
    """Gộp các sao cùng nhóm, nặng nhất trước."""
    g: dict[str, dict] = {}
    for s in sao:
        x = g.setdefault(s["nhom"], {"nhom": s["nhom"], "xau": s["xau"], "nang": 0.0, "chu": []})
        x["nang"] += s["nang"]
        if s["chu"] not in x["chu"]:
            x["chu"].append(s["chu"])
    return sorted(g.values(), key=lambda x: -x["nang"])


def _hoa(s: str) -> str:
    return s[:1].upper() + s[1:]


def can_mang(chart: Chart, a: Analyzer, key: str, khoa: str, cung_dau: int, nam: list[dict], thang: list[dict]) -> dict:
    """Điểm của một mảng và các sao làm căn cứ. cung_dau: cung đọc như Mệnh của tháng (hoặc của năm)."""
    cung = MANG[key][1]
    xoay, goc = m12(cung_dau + CUNG.index(cung)), chart.pos_of_cung(cung)
    diem = diem_mang(chart, a, cung_dau, cung)
    muc = _muc(diem)
    sao = _gop([s for p in dict.fromkeys((xoay, goc)) for s in _cac_sao(chart, p, nam, thang)])
    ma = next((s for s in sao if s["nhom"] == "Thiên Mã"), None)      # Thiên Mã là động, không tốt không xấu
    sao = [s for s in sao if s is not ma]
    la_xau = lambda s: s["xau"] or (s["nhom"], khoa) in XAU_RIENG
    tot, xau = [s for s in sao if not la_xau(s)], [s for s in sao if la_xau(s)]
    chinh, phu = (xau, tot) if muc == "giu" else (tot, xau)
    if muc == "binh" and xau and (not tot or xau[0]["nang"] > tot[0]["nang"]):
        chinh, phu = xau, tot
    return {"score": diem, "muc": muc, "xoay": xoay, "goc": goc, "chinh": chinh, "phu": phu, "phu_xau": phu is xau, "ma": ma}


def cau(hc: HoanCanh, nhom: str, khoa: str) -> str:
    """Điều dễ xảy ra khi nhóm sao này vào mảng, chọn theo hoàn cảnh; không có câu riêng thì lấy câu chung."""
    if hc.be and khoa == "suc_khoe":
        return kb()["van_thang"]["be"][khoa][nhom]
    bang = kb()["van_nam"]["sao"].get(nhom, {}).get(khoa)
    return hc.cua_bang(bang) if bang else kb()["van_thang"]["sao"][nhom][khoa]["y"]


def chuyen_cua_cung(hc: HoanCanh, cung: str) -> dict:
    """Tháng (hoặc năm) đi vào cung này thì chuyện gì được đặt lên bàn, nói theo hoàn cảnh."""
    kn = kb()["van_thang"]
    rieng = kn["cung_rieng"].get(cung, {})
    if cung == "Tử Tức" and not hc.hoc:      # người lớn: có con hay chưa quan trọng hơn nghề
        return rieng["khong_con"] if hc.con is False else rieng["lon_tuoi"] if hc.gia else kn["cung"][cung]
    return hc.cua_bang({"chung": kn["cung"][cung], **rieng})


def viec_nen(hc: HoanCanh, nhom: str, khoa: str) -> str:
    """Việc nên làm trong tháng, ưu tiên câu viết riêng cho người kinh doanh, đang tìm việc, nghỉ hưu, độc thân."""
    chung = kb()["van_thang"]["sao"][nhom][khoa]["lam"]
    return hc.cua_bang({"chung": chung, **{k: v[nhom] for k, v in kb()["van_thang"]["rieng"].get(khoa, {}).items() if nhom in v}})


def _mang(chart: Chart, a: Analyzer, key: str, cung_thang: int, nam: list[dict], thang: list[dict], hc: HoanCanh) -> dict:
    ten, cung = MANG[key]
    ten, khoa = hc.ten_mang(key, ten), "hoc" if key == "cong_viec" and hc.hoc else key
    can = can_mang(chart, a, key, khoa, cung_thang, nam, thang)
    diem, muc, xoay, goc, chinh, phu, ma = (can[k] for k in ("score", "muc", "xoay", "goc", "chinh", "phu", "ma"))
    y = lambda x: cau(hc, x["nhom"], khoa)
    lam = lambda x: viec_nen(hc, x["nhom"], khoa)
    loi, nen, can_cu = [], [], []
    if chinh:
        loi.append(_hoa(y(chinh[0])) + ".")
        nen.append(lam(chinh[0]))
        can_cu += chinh[0]["chu"][:2]
        if len(chinh) > 1 and muc != "binh":
            loi.append(f"Thêm nữa, {y(chinh[1])}.")
            nen.append(lam(chinh[1]))
            can_cu += chinh[1]["chu"][:1]
    if phu:
        loi.append(f"{'Mặt trái' if can['phu_xau'] else 'Bù lại'}: {y(phu[0])}." if chinh else _hoa(y(phu[0])) + ".")
        nen.append(lam(phu[0]))
        can_cu += phu[0]["chu"][:2]
    if ma and ma["nang"] >= 1.4:        # chỉ nói khi là Mã của năm hoặc của tháng
        loi.append(f"Tháng này {y(ma)}.")
        nen.append(lam(ma))
        can_cu += ma["chu"][:1]
    if not loi:
        loi.append("Không có sao nào nổi lên ở mảng này, tháng trôi như thường lệ.")
        nen.append(hc.cua_bang(kb()["van_nam"]["viec"][key]["lam"])[muc])
    if hc.be:
        ds = kb()["van_thang"]["be"]["nen"][key][muc]
        nen = [ds[(cung_thang + i) % len(ds)] for i in range(2)]
    return {"key": key, "ten": ten, "score": diem, "rating": _label(diem), "muc": muc, "text": " ".join(loi), "nen": nen[:2],
            "can_cu": f"{', '.join(can_cu) or 'sao gốc'}; cung {cung} của tháng nằm ở cung {chart.palaces[xoay].name} gốc"
                      + (f", xét cùng cung {cung} gốc" if xoay != goc else "")}


def _diem_nong(chart: Chart, nam: list[dict], thang: list[dict], hc: HoanCanh, diem) -> list[dict]:
    """Chỗ Tứ Hóa của tháng chạm Tứ Hóa của năm hoặc của lá số gốc: chuyện của năm dễ bật ra vào tháng này.
    diem(cung): điểm của cả mảng trong tháng, để chỗ có lộc mà mảng vẫn yếu (hoặc có Kỵ mà mảng vẫn tốt) thì nói rõ."""
    co_diem = {c for _, c in MANG.values()}
    nen: dict[int, list[tuple[str, str]]] = {}
    for hoa, v in chart.tu_hoa.items():
        p = chart.star_pos.get(v["star"])
        if p is not None:
            nen.setdefault(p, []).append((hoa, "gốc"))
    for s in nam:
        if s["base"].startswith("Hóa") or s["base"] == "Lộc Tồn":
            nen.setdefault(s["pos"], []).append((s["base"], "năm"))
    out = []
    hai = {s["base"]: s for s in thang if s["base"] in ("Hóa Lộc", "Hóa Kỵ")}
    chung = len(hai) == 2 and hai["Hóa Lộc"]["pos"] == hai["Hóa Kỵ"]["pos"]
    for s in hai.values():
        p, cung = s["pos"], chart.palaces[s["pos"]].name
        chu_de = chuyen_cua_cung(hc, cung)["chu_de"].removeprefix("chuyện ")
        o = nen.get(p, [])
        ky, loc = [t for h, t in o if h == "Hóa Kỵ"], [t for h, t in o if h in ("Hóa Lộc", "Lộc Tồn")]
        doi = [t for h, t in nen.get(m12(p + 6), []) if h == "Hóa Kỵ" and t == "năm"]
        sao = f"{s['target']} hóa {s['base'].split()[1]}"
        k = diem(cung)
        so = f" ({k} điểm)" if cung in co_diem else ""
        tot, yeu = f"cả tháng mảng này vẫn tốt{so}", f"cả tháng mảng này vẫn yếu{so}"
        if chung:           # lộc và Kỵ của tháng cùng rơi một cung: gộp làm một ý, không để hai câu cãi nhau
            if s["base"] == "Hóa Kỵ":
                out.append((3, 0, "Lộc và Kỵ cùng cung", f"{hai['Hóa Lộc']['target']} hóa Lộc và {sao} của tháng cùng vào cung {cung}. "
                            f"Chuyện {chu_de} vừa có phần được vừa có chỗ vướng: nhận phần chắc trước, việc lớn thì chờ xong chỗ vướng.", p))
        elif s["base"] == "Hóa Kỵ":
            if ky:
                out.append((3, -1, "Kỵ chồng Kỵ", f"{sao} của tháng đè đúng chỗ đã có Hóa Kỵ {' và '.join(dict.fromkeys(ky))} ở cung {cung}. "
                            f"Chuyện {chu_de} " + (f"dễ có lúc trục trặc, nhưng {tot}. Việc lớn thì chuẩn bị sẵn một phương án dự phòng."
                                                  if k >= 55 else "dễ vướng, đừng quyết việc lớn ở đây."), p))
            elif doi:
                out.append((2, -1, "Hai Kỵ chiếu nhau", f"{sao} của tháng ở cung {cung} chiếu thẳng sang Hóa Kỵ của năm ở cung "
                            f"{chart.palaces[m12(p + 6)].name}. Hai chuyện này dễ kéo nhau rối, gỡ từng việc một."
                            + (f" Riêng {cung}: {tot}, nên gỡ sớm là ổn." if k >= 55 else ""), p))
            elif loc:
                out.append((2, 0, "Lộc gặp Kỵ", f"Cung {cung} đang có lộc thì {sao} của tháng tới chặn. Chuyện {chu_de}: có phần được, "
                            f"nhưng tới chậm hoặc kèm điều kiện.", p))
        elif ky:
            out.append((2, 1, "Lộc tháng gỡ Kỵ", f"{sao} của tháng rơi vào cung {cung}, nơi vốn có Hóa Kỵ {' và '.join(dict.fromkeys(ky))}. "
                        f"Đây là dịp gỡ chuyện còn kẹt về {chu_de}." + (f" Tuy vậy {yeu}, nên gỡ từng phần nhỏ." if k < 45 else ""), p))
        elif loc:
            out.append((3, 0 if k < 45 else 1, "Lộc chồng Lộc", f"{sao} của tháng gặp lộc sẵn có ở cung {cung}. Chuyện {chu_de} "
                        + (f"được đỡ nhiều, nhưng {yeu} vì các sao khác. Nhận phần chắc tay, chưa nên dồn sức." if k < 45
                           else "dễ có kết quả, việc đang chờ thì làm trong tháng này."), p))
    return [{"ten": t, "text": x, "tone": tone, "pos": p} for _, tone, t, x, p in sorted(out, key=lambda z: -z[0])]


def _ngay(d, m, y, nhuan=False) -> date:
    dd, mm, yy = lunar_to_solar(d, m, y, nhuan)
    return date(yy, mm, dd)


def van_thang(chart: Chart, year: int, ctx: Context | None = None) -> dict:
    fc = year_forecast(chart, year)
    if fc["tuoi"] < 1:
        return {"year": year, "can_chi": fc["can_chi"], "tuoi": fc["tuoi"], "months": [], "viec": []}
    hc = HoanCanh.cua(chart, year, ctx)
    # trẻ nhỏ: không luận tiền bạc và tình cảm đôi lứa
    keys = ["suc_khoe", "nha"] if hc.be else [k for k in MANG if not hc.tre or k not in ("tien", "tinh_cam")]
    kn = kb()["van_thang"]
    nam = luu_nien(chart, year)["stars"]
    nam_ov = _overlay(nam)
    cac, gieng2 = luu_nguyet(chart, year), thang_gieng_tieu_han(chart, year)
    months = []
    for i, mo in enumerate(cac):
        a = Analyzer(chart, _merge(nam_ov, _overlay(mo["stars"])))
        pos, pos2 = mo["pos"], m12(gieng2 + mo["month"] - 1)
        diem, diem2 = a.score(pos), a.score(pos2)
        ket = (date.fromisoformat(cac[i + 1]["solar_start"]) if i + 1 < len(cac) else _ngay(1, 1, year + 1)) - timedelta(days=1)
        cung, cung2 = chart.palaces[pos].name, chart.palaces[pos2].name
        mang = [_mang(chart, a, k, pos, nam, mo["stars"], hc) for k in keys]
        chinh = [s for s in a.names(pos) if s in CHINH_TINH]
        muon = not chinh
        chinh = chinh or [s for s in a.names(m12(pos + 6)) if s in CHINH_TINH]
        khop = "cung" if pos == pos2 or _muc(diem) == _muc(diem2) else "nguoc" if {_muc(diem), _muc(diem2)} == {"thuan", "giu"} else "lech"
        months.append({
            "month": mo["month"], "leap": mo["leap"], "label": mo["label"], "can_chi": mo["can_chi"],
            "solar_start": mo["solar_start"], "solar_end": ket.isoformat(), "pos": pos, "cung": cung,
            "score": diem, "rating": _label(diem), "muc": _muc(diem),
            "chu_de": f"Tháng này đặt lên bàn {chuyen_cua_cung(hc, cung)['chu_de']}.", "dung": chuyen_cua_cung(hc, cung)["dung"],
            "cach": kn["chinh_tinh"][chinh[0]] if chinh and not hc.be else "", "chinh_tinh": chinh, "muon": muon,
            "mang": mang, "nong": [] if hc.be else _diem_nong(chart, nam, mo["stars"], hc, lambda c, a=a, pos=pos: a.score(pos) if c == "Mệnh" else diem_mang(chart, a, pos, c)),
            "tu_hoa": [{"hoa": s["base"], "star": s["target"], "cung": chart.palaces[s["pos"]].name}
                       for s in mo["stars"] if s["base"].startswith("Hóa")],
            "doi_chieu": {"cung": cung2, "score": diem2, "rating": _label(diem2), "khop": khop},
        })
    thu_tu = sorted(range(len(months)), key=lambda i: -months[i]["score"])
    for hang, i in enumerate(thu_tu, 1):
        m = months[i]
        m["hang"] = hang
        tot, kem = max(m["mang"], key=lambda x: x["score"]), min(m["mang"], key=lambda x: x["score"])
        vi = (f"thuận thứ {hang}" if hang <= len(months) / 2 else f"khó thứ {len(months) + 1 - hang}") + f" trong {len(months)} tháng"
        m["chot_mang"] = (
            f"{'Đỡ nhất là' if tot['score'] < 55 else 'Khá nhất là' if hc.be else 'Nên dồn sức cho'} {tot['ten'].lower()} ({tot['score']}), "
            f"{'cần giữ nhất là' if kem['score'] < 45 else 'yếu hơn cả là'} {kem['ten'].lower()} ({kem['score']})."
            if tot["score"] - kem["score"] >= 8 else "Các mảng khá đều nhau, không có mảng nào vượt hẳn.")
        m["chot"] = f"{m['rating']} ({vi}). {'' if hc.be else loi_trai(m['score'], [g['score'] for g in m['mang']], 'tháng này')}{m['chot_mang']}"
    viec = []
    for j, k in enumerate(keys):
        xep = sorted(months, key=lambda m: -m["mang"][j]["score"])
        rut = lambda m: {"label": m["label"], "score": m["mang"][j]["score"], "solar_start": m["solar_start"], "solar_end": m["solar_end"]}
        viec.append({"key": k, "ten": months[0]["mang"][j]["ten"], "tot": [rut(m) for m in xep[:2]], "giu": [rut(m) for m in xep[::-1][:2]]})
    return {"year": year, "can_chi": fc["can_chi"], "tuoi": fc["tuoi"], "score": fc["score"], "ghi": hc.ghi, "months": months, "viec": viec}
