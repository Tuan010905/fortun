"""Vận năm, luận theo từng mảng và chỉ rõ tháng nào nên làm, tháng nào nên tránh.

- Cung Thái Tuế của năm đọc như cung Mệnh của năm, các cung còn lại xoay theo. Mỗi mảng cân cung xoay theo năm và cung gốc cùng tên,
  đã phủ sao lưu năm: cùng một cách chấm với «Vận tháng».
- Tháng nên làm, tháng nên tránh lấy đúng điểm mảng của «Vận tháng», nên hai màn hình không nói ngược nhau.
- Kiêng làm nhà, cưới hỏi (Tam Tai, Kim Lâu, Hoang Ốc) là tục dân gian, ghi riêng một dòng chứ không trộn vào điểm.
- Câu chữ ở knowledge/van_nam.yaml, chọn theo hoàn cảnh từng người.
"""
from __future__ import annotations

from datetime import date

from .analysis import Analyzer
from .chart import Chart
from .combos import Context
from .constants import m12
from .forecast import _label, _overlay, loi_trai, year_forecast
from .interpret import kb
from .saohan import year_flags
from .vanhan import DONG_HAN, luu_nien
from .vanthang import MANG, _hoa, can_mang, cau, chuyen_cua_cung, van_thang
from .viecngay import HoanCanh

LOAI = {"Hóa Lộc": "loc", "Lộc Tồn": "loc", "Hóa Quyền": "quyen", "Hóa Khoa": "khoa", "Hóa Kỵ": "ky", "Kình Dương": "va", "Đà La": "cham",
        "Thiên Mã": "dong"}
TOT, XAU = ("loc", "quyen", "khoa"), ("ky", "va", "cham")
THU_TU = ("ky", "loc", "quyen", "khoa", "va", "cham", "dong")     # sao nặng nói trước


def _rut(m: dict, diem: int) -> dict:
    return {"label": m["label"], "score": diem, "solar_start": m["solar_start"], "solar_end": m["solar_end"]}


def _dan_gian(f: dict, hc: HoanCanh, key: str) -> str | None:
    """Điều dân gian kiêng riêng cho việc làm nhà và cưới hỏi trong năm."""
    if hc.hoc or not f["nguoi_lon"]:
        return None
    tam_tai = ["Tam Tai"] if f["tam_tai"] is not None else []
    if key == "nha":
        ds = tam_tai + ([f["kim_lau"]] if f["kim_lau"] else []) + ([] if f["hoang_oc_tot"] else [f"Hoang Ốc xấu ({f['hoang_oc']})"])
        return (f"Dân gian tính năm này gặp {', '.join(ds)}, nên kiêng khởi công làm nhà. Sửa nhỏ, mua đồ thì không kiêng." if ds else
                "Dân gian tính năm này không gặp Tam Tai, Kim Lâu hay Hoang Ốc xấu, làm nhà được.")
    if key == "tinh_cam" and hc.doi != "da_ket_hon" and f["cuoi_ok"] is False:
        ds = tam_tai + ([f["kim_lau"]] if f["kim_lau"] and not f["nam"] else [])
        return f"Dân gian tính năm này gặp {', '.join(ds)}, nên nhiều nhà kiêng cưới."
    return None


def _mot_mang(chart: Chart, a: Analyzer, key: str, dau: int, nam: list[dict], hc: HoanCanh, con: list[dict], f: dict) -> dict:
    ten, cung = MANG[key]
    ten, khoa = hc.ten_mang(key, ten), "hoc" if key == "cong_viec" and hc.hoc else key
    x = can_mang(chart, a, key, khoa, dau, nam, [])
    y = lambda s: cau(hc, s["nhom"], khoa)
    loi, can_cu = [], []
    if x["chinh"]:
        loi.append(f"{_hoa(y(x['chinh'][0]))}.")
        can_cu += x["chinh"][0]["chu"][:2]
        if len(x["chinh"]) > 1 and x["muc"] != "binh":
            loi.append(f"Thêm nữa, {y(x['chinh'][1])}.")
            can_cu += x["chinh"][1]["chu"][:1]
    if x["phu"]:
        loi.append(f"{'Mặt trái' if x['phu_xau'] else 'Bù lại'}: {y(x['phu'][0])}." if x["chinh"] else f"{_hoa(y(x['phu'][0]))}.")
        can_cu += x["phu"][0]["chu"][:2]
    if x["ma"] and any("lưu năm" in c for c in x["ma"]["chu"]):
        loi.append(f"Năm này {y(x['ma'])}.")
        can_cu += x["ma"]["chu"][:1]
    viec = kb()["van_nam"]["viec"][key]
    diem = lambda m: next(g["score"] for g in m["mang"] if g["key"] == key)
    xep = sorted(con, key=lambda m: -diem(m))
    tot = [_rut(m, diem(m)) for m in xep[:2] if diem(m) >= 50]
    yeu = [_rut(m, diem(m)) for m in xep[::-1][:2] if diem(m) < 50]
    return {"key": key, "ten": ten, "score": x["score"], "rating": _label(x["score"]), "muc": x["muc"],
            "text": " ".join(loi) or "Không có sao nào nổi lên ở mảng này, năm trôi như thường lệ.",
            # sức khỏe: không gắn việc chăm sóc với tháng tốt
            "nen": {"viec": hc.cua_bang(viec["lam"])[x["muc"]], "thang": [] if key == "suc_khoe" else tot},
            "tranh": {"viec": hc.cua_bang(viec["tranh"]), "thang": yeu},
            "dan_gian": _dan_gian(f, hc, key), "pos": sorted({x["xoay"], x["goc"]}),
            "can_cu": f"{', '.join(can_cu) or 'sao gốc'}; cung {cung} của năm nằm ở cung {chart.palaces[x['xoay']].name} gốc"
                      + (f", xét cùng cung {cung} gốc" if x["xoay"] != x["goc"] else "")}


def _chuyen_khac(chart: Chart, nam: list[dict], hc: HoanCanh) -> list[dict]:
    """Sao lưu năm rơi vào bảy cung ngoài năm mảng: người thân, bạn bè, đi xa, con cái, tinh thần."""
    kn = kb()["van_nam"]["cung_khac"]
    theo: dict[int, dict[str, list[str]]] = {}
    for s in nam:
        if s["base"] in LOAI and chart.palaces[s["pos"]].name in kn:
            ten = f"{s['target']} hóa {s['base'].split()[1]}" if s["base"].startswith("Hóa") else f"Lưu {s['base']}"
            theo.setdefault(s["pos"], {}).setdefault(LOAI[s["base"]], []).append(ten)
    out = []
    for pos, co in theo.items():
        cung = chart.palaces[pos].name
        bang = {**kn[cung], **{k: v for ten, on in (("tre", hc.tre), ("nghi_huu", hc.viec == "nghi_huu"), ("lon_tuoi", hc.gia), ("khong_con", hc.con is False)) if on
                               for k, v in kn[cung].get(ten, {}).items()}}
        ds = [k for k in THU_TU if k in co]
        chinh = ds[0]
        nguoc = next((k for k in ds[1:] if (k in TOT) != (chinh in TOT) and k != "dong" and chinh != "dong"), None)
        text = _hoa(bang[chinh][0]) + "."
        if nguoc:
            text += f" {'Bù lại' if nguoc in TOT else 'Mặt trái'}: {bang[nguoc][0]}."
        out.append({"cung": cung, "ten": bang["ten"], "tone": 0 if nguoc or chinh == "dong" else 1 if chinh in TOT else -1,
                    "text": text, "lam": bang[chinh][1], "pos": pos, "nang": THU_TU.index(chinh),
                    "can_cu": f"{', '.join(t for k in ds for t in co[k])} ở cung {cung}"})
    return sorted(out, key=lambda x: x["nang"])


def dong_han(chart: Chart, tuoi: int, a: Analyzer) -> str:
    """Trẻ chưa vào đại vận đầu tiên thì mỗi tuổi xem một cung (vanhan.DONG_HAN)."""
    cung = DONG_HAN[tuoi - 1]
    return (f"{tuoi} tuổi mụ là chưa vào đại vận đầu tiên, vốn bắt đầu từ {chart.cuc_so} tuổi. Sách cổ xem quãng này theo đồng hạn: "
            f"{tuoi} tuổi xem cung {cung}, được {a.score(chart.pos_of_cung(cung))}/100. Cũng sách ấy ví vận trẻ nhỏ như bọt nước, nên đừng coi là chắc.")


def van_nam(chart: Chart, year: int, ctx: Context | None = None, today: date | None = None, fc: dict | None = None) -> dict | None:
    fc = fc or year_forecast(chart, year)
    if fc["tuoi"] < 1:
        return None
    hc, vt, ln = HoanCanh.cua(chart, year, ctx), van_thang(chart, year, ctx), luu_nien(chart, year)
    nam, dau = ln["stars"], ln["thai_tue_pos"]
    a, f = Analyzer(chart, _overlay(nam)), {**year_flags(chart, year), "nam": chart.is_male}
    # năm đang sống thì chỉ nói những tháng còn lại
    con = [m for m in vt["months"] if today is None or m["solar_end"] >= today.isoformat()]
    con_lai = 0 < len(con) < len(vt["months"])
    con = con or vt["months"]
    mang = [_mot_mang(chart, a, g["key"], dau, nam, hc, con, f) for g in vt["months"][0]["mang"]]
    tot, kem = max(mang, key=lambda x: x["score"]), min(mang, key=lambda x: x["score"])
    chot = (f"{'Đỡ nhất là' if tot['score'] < 55 else 'Khá nhất là' if hc.be else 'Nên dồn sức cho'} {tot['ten'].lower()} ({tot['score']}), "
            f"{'cần giữ nhất là' if kem['score'] < 45 else 'yếu hơn cả là'} {kem['ten'].lower()} ({kem['score']})."
            if tot["score"] - kem["score"] >= 8 else "Các mảng khá đều nhau, không có mảng nào vượt hẳn.")
    chot = ("" if hc.be else loi_trai(fc["score"], [x["score"] for x in mang], "của năm")) + chot
    xep = sorted(con, key=lambda m: -m["score"])
    cung = chart.palaces[dau].name
    return {"year": year, "can_chi": fc["can_chi"], "tuoi": fc["tuoi"], "tu": vt["months"][0]["solar_start"], "den": vt["months"][-1]["solar_end"], "score": fc["score"], "label": fc["label"], "chot": chot,
            "de_tai": f"Năm {year} đặt lên bàn {chuyen_cua_cung(hc, cung)['chu_de']}, vì Thái Tuế đóng ở cung {cung}."
                      + (f" {dong_han(chart, hc.tuoi, a)}" if ln["dai_van"] is None and ln["dai_van_pos"] is not None else ""),
            "mang": mang, "khac": [] if hc.be else _chuyen_khac(chart, nam, hc), "ghi": hc.ghi, "con_lai": con_lai,
            "thang": {"tot": _rut(xep[0], xep[0]["score"]) if xep[0]["score"] >= 50 else None,
                      "kho": _rut(xep[-1], xep[-1]["score"]) if xep[-1]["score"] < 50 else None},
            "tung_thang": [{"label": m["label"], "chot": m["chot"]} for m in vt["months"]]}


def _dm(s: str) -> str:
    return f"{int(s[8:10])}/{int(s[5:7])}"


def ten_thang(ds: list[dict]) -> str:
    return ", ".join(f"{m['label'].lower()} âm ({_dm(m['solar_start'])}–{_dm(m['solar_end'])})" for m in ds)


def ke_nam(vn: dict | None) -> list[dict]:
    """Bản kể thành đoạn, dùng cho bản in và làm căn cứ cho Hỏi AI."""
    if not vn:
        return []
    p = lambda text, pos, tone=0: {"text": text, "basis": {"positions": sorted(set(pos)), "stars": []}, "tone": tone}
    out = [p(f"{vn['de_tai']} {vn['chot']}", [])]
    for m in vn["mang"]:
        nen, tranh = m["nen"], m["tranh"]
        t = f"**{m['ten']} ({m['score']}/100, {m['rating'].lower()}).** {m['text']} Nên: {nen['viec'][:1].lower() + nen['viec'][1:]}"
        t += "." if not nen["thang"] else f". Tháng dễ thở nhất: {ten_thang(nen['thang'])}." if m["muc"] == "giu" else f", hợp nhất {ten_thang(nen['thang'])}."
        t += f" Tránh: {tranh['viec']}" + (f", nhất là {ten_thang(tranh['thang'])}." if tranh["thang"] else ".")
        out.append(p(t + (f" {m['dan_gian']}" if m["dan_gian"] else ""), m["pos"], 1 if m["muc"] == "thuan" else -1 if m["muc"] == "giu" else 0))
    for x in vn["khac"]:
        out.append(p(f"**{x['ten']}.** {x['text']} {x['lam']}. ({x['can_cu']}.)", [x["pos"]], x["tone"]))
    return out
