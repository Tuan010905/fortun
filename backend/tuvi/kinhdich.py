"""Mục «Kinh Dịch»: quẻ nói nên làm thế nào (bước tới, chờ, giữ hay lui), Tử Vi nói nên làm lúc nào.

- Quẻ của từng năm và từng chặng đời lấy từ halac (Bát tự Hà Lạc). Mỗi hào thuộc một trong 16 cách ứng xử ở knowledge/kinh_dich_the.yaml.
- Điểm từng mảng, tháng hợp và tháng nên tránh lấy nguyên của «Vận năm», nên hai màn hình không nói ngược nhau.
- Câu hỏi và câu trả lời chọn theo nghề, tình cảm và tuổi của người xem.
"""
from __future__ import annotations

from datetime import date

from . import halac
from .chart import Chart
from .combos import Context
from .lunar import lunar_to_solar, nam_am
from .vannam import ten_thang, van_nam
from .vanthang import _muc
from .viecngay import HoanCanh

# khóa câu trả lời: (câu hỏi, mảng Tử Vi cho điểm và tháng, loại chuyện, loại việc ở mục Chọn ngày)
HOI = {
    "viec": ("Có nên đổi việc không?", "cong_viec", "quyet", "phong_van"),
    "viec.kinh_doanh": ("Có nên mở rộng hay đổi hướng làm ăn không?", "cong_viec", "quyet", "khai_truong"),
    "viec.tim_viec": ("Tìm việc thế nào cho đúng?", "cong_viec", "tim_viec", "phong_van"),
    "hoc": ("Học hành, thi cử nên làm sao?", "cong_viec", "hoc", None),
    "nha": ("Chuyện nhà cửa, con cháu nên tính thế nào?", "nha", "quyet", None),
    "tien": ("Có nên bỏ ra một khoản tiền lớn không?", "tien", "quyet", "chi_tien"),
    "hop_tac": ("Có nên góp vốn, làm ăn chung không?", "tien", "quyet", "ky_hop_dong"),
    "tinh": ("Chuyện tình cảm nên làm sao?", "tinh_cam", "hai_nguoi", None),
    "tinh.doc_than": ("Có nên ngỏ lời, tìm hiểu ai không?", "tinh_cam", "lam_quen", "tinh_cam"),
    "tinh.dang_yeu": ("Hai người nên tiến thêm hay chậm lại?", "tinh_cam", "hai_nguoi", "tinh_cam"),
    "tinh.ket_hon": ("Chuyện vợ chồng nên làm sao?", "tinh_cam", "hai_nguoi", None),
    "mau_thuan": ("Đang giận ai đó thì nên làm gì?", None, "quyet", None),
}
# Chuyện phải quyết có làm hay không: (hướng của câu trả lời, mức Tử Vi) -> cách ghép hai bên thành một ý
GHEP = {
    (1, "thuan"): "khá thuận, cùng ý với lời trên", (1, "binh"): "mức vừa, nên làm vừa sức",
    (1, "giu"): "khá thấp, nên làm nhỏ hơn dự định và chừa đường lui",
    (0, "thuan"): "khá thuận, làm đúng cách trên thì dễ được việc", (0, "binh"): "mức vừa, cứ làm từng bước",
    (0, "giu"): "khá thấp, nên làm từng phần nhỏ",
    (-1, "thuan"): "khá thuận, nhưng vẫn nên chậm một nhịp như lời trên", (-1, "binh"): "mức vừa, chưa có gì phải vội",
    (-1, "giu"): "khá thấp, cùng ý với lời trên",
}
# Chuyện diễn ra hằng ngày thì không hỏi có làm hay không: nói theo mức Tử Vi, và gọi tên tháng dễ, tháng khó
HANG_NGAY = {
    "tim_viec": {"thuan": "khá thuận, nên nộp nhiều hơn mọi khi", "binh": "mức vừa, cứ nộp đều", "giu": "khá thấp, có thể phải chờ lâu hơn nên giữ sẵn tiền sinh hoạt",
                 "tot": "Tháng hợp nhất để nộp", "kem": "Tháng dễ phải chờ lâu"},
    "hoc": {"thuan": "khá thuận, dễ vào bài", "binh": "mức vừa, học đều là được", "giu": "khá thấp, nên bắt đầu ôn sớm hơn mọi khi",
            "tot": "Tháng dễ vào bài", "kem": "Tháng dễ lơ là"},
    "hai_nguoi": {"thuan": "khá thuận, hai bên dễ nghe nhau", "binh": "mức vừa, cứ nhẹ nhàng là ổn", "giu": "khá thấp, dễ hiểu lầm nên càng phải nhẹ lời",
                  "tot": "Tháng dễ nói chuyện", "kem": "Tháng dễ cãi vã"},
    "lam_quen": {"thuan": "khá thuận, dễ gặp người hợp chuyện", "binh": "mức vừa, đừng sốt ruột", "giu": "khá thấp, đừng đặt nhiều kỳ vọng",
                 "tot": "Tháng dễ gặp gỡ", "kem": "Tháng nên thong thả"},
}
# Quẻ bảo làm nhưng không còn tháng nào hợp: câu trả lời thẳng đổi thành làm phần nhỏ
LAM_NHO = {"viec": "Được, nhưng có chỗ mới chắc chắn rồi hãy nghỉ.", "viec.kinh_doanh": "Được, nhưng chỉ làm phần nhỏ trước.",
           "tien": "Được, nhưng chỉ khoản nhỏ.", "hop_tac": "Được, nhưng góp phần nhỏ trước.", "nha": "Được, nhưng làm từng phần."}
TOI_TET = "từ nay tới Tết"
GAN_TET = 100       # còn chừng này ngày thì gọi khoảng còn lại của năm là «Từ nay tới Tết»


def cac_cau(hc: HoanCanh) -> list[str]:
    """Những chuyện đáng hỏi với người này. Trẻ đi học không hỏi tiền bạc, tình cảm; người đã nghỉ thì hỏi nhà cửa, con cháu."""
    if hc.tre:
        return ["hoc", "mau_thuan"]
    ds = []
    if hc.viec == "hoc_sinh":
        ds.append("hoc")
    elif hc.viec != "nghi_huu":
        ds.append({"kinh_doanh": "viec.kinh_doanh", "tu_do": "viec.kinh_doanh", "chua_di_lam": "viec.tim_viec"}.get(hc.viec, "viec"))
    if hc.gia or hc.viec == "nghi_huu":
        ds.append("nha")
    ds.append("tien")
    if not hc.gia and hc.viec not in ("nghi_huu", "hoc_sinh"):
        ds.append("hop_tac")
    if not hc.gia:
        ds.append({"doc_than": "tinh.doc_than", "ly_hon": "tinh.doc_than", "dang_yeu": "tinh.dang_yeu", "da_ket_hon": "tinh.ket_hon"}.get(hc.doi, "tinh"))
    return ds + ["mau_thuan"]


def _tu_vi(ten: str, diem: int, huong: int, loai: str = "quyet") -> str:
    muc = _muc(diem)
    return f"Tử Vi chấm {ten} {diem}/100, {HANG_NGAY[loai][muc] if loai in HANG_NGAY else GHEP[huong, muc]}."


def _thang(huong: int, loai: str, tot: list[dict], kem: list[dict], cho: str, gan: str) -> list[dict]:
    """Tháng nên làm, tháng nên tránh. Phần còn lại của năm không có tháng nào hợp thì nói thẳng, rồi chỉ sang tháng hợp gần nhất của năm sau."""
    nhan = HANG_NGAY.get(loai) or {"tot": "Nếu vẫn phải làm, chọn" if huong < 0 else "Tháng hợp nhất", "kem": "Tháng nên tránh"}
    xep = lambda ds: ten_thang(sorted(ds, key=lambda m: m["solar_start"]))
    out = []
    if tot:
        out.append({"nhan": nhan["tot"], "chu": xep(tot)})
    elif loai in HANG_NGAY:
        out.append({"nhan": nhan["tot"], "chu": cho or f"{gan} chưa có"})
    else:
        out.append({"nhan": "Thời điểm", "chu": f"{gan} không có tháng nào thật hợp"})
        if cho:
            out.append({"nhan": "Chờ được thì chọn", "chu": cho})
    if kem and (tot or gan != TOI_TET):     # vài tháng cuối năm đều kém thì câu trên đã nói đủ
        out.append({"nhan": nhan["kem"], "chu": xep(kem)})
    return out


def _dmy(s: str) -> str:
    return f"{int(s[8:10])}/{int(s[5:7])}/{s[:4]}"


def _khung(q: dict, vn: dict, hc: HoanCanh, nhan: str, khoang: str, gan: str, today: date, sau: dict | None = None) -> dict:
    """Lời khuyên cho một khoảng thời gian: phần còn lại của năm nay, hoặc cả năm tới. sau là khung của năm tới, để biết chờ có đáng không."""
    t = halac.the_cua(q["vach"], q["hao"]["so"])
    mang = {m["key"]: m for m in vn["mang"]}
    hoi, tot_cua = [], {}
    for k in cac_cau(hc):
        cau, key, loai, viec = HOI[k]
        huong, chu = t[k].split("|", 1)
        huong, (dau, _, dap) = int(huong), chu.partition(". ")
        x = {"key": k, "hoi": cau, "huong": huong, "loai": loai, "dau": f"{dau}.", "dap": dap, "tu_vi": None, "thang": [], "chon": None}
        if m := mang.get(key):
            tot, cho = m["nen"]["thang"], (sau or {}).get("tot", {}).get(k)
            if huong > 0 and not tot and k in LAM_NHO:      # quẻ bảo làm mà không tháng nào hợp: chỉ làm phần nhỏ
                x["huong"], x["dau"] = 0, LAM_NHO[k]
            x["tu_vi"] = _tu_vi(m["ten"].lower(), m["score"], x["huong"], loai)
            x["thang"] = _thang(huong, loai, tot, m["tranh"]["thang"], f"{ten_thang([cho])}, năm {sau['can_chi']}" if cho else "", gan)
            tu = min((a["solar_start"] for a in tot or ([cho] if cho else [])), default=None)
            if viec and tu and (huong >= 0 or loai == "quyet"):     # mở Chọn ngày ở đúng tháng vừa khuyên
                x["chon"] = {"viec": viec, "tu": max(today.isoformat(), tu)}
            if tot and (huong >= 0 or loai not in ("quyet", "lam_quen")):     # năm tới cũng bảo chưa nên thì không xúi chờ
                tot_cua[k] = min(tot, key=lambda a: a["solar_start"])
        hoi.append(x)
    return {
        "nam": vn["year"], "can_chi": vn["can_chi"], "nhan": nhan, "khoang": khoang, "ten": t["ten"], "huong": t["huong"], "y": t["y"],
        # trẻ đi học: phần nên làm nằm ở câu «Học hành», không nói chuyện tiền dự phòng hay giấy tờ
        "lam": None if hc.tre else t["lam"], "tranh": None if hc.tre else t["tranh"],
        "tu_vi": _tu_vi(f"năm {vn['can_chi']}", vn["score"], t["huong"]), "hoi": hoi, "tot": tot_cua,
        "sach": {"que": q["ten"], "vach": q["vach"], "so": q["hao"]["so"], "loi": q["hao"]["y"]},
    }


def xem(chart: Chart, today: date, ctx: Context | None = None) -> dict:
    nay = nam_am(today)[0]
    h = halac.compute(chart, nay)
    vn = {y: van_nam(chart, y, ctx, today) for y in (nay, nay + 1)}
    d, m, y = lunar_to_solar(1, 1, nay + 1)
    gan_tet = (date(y, m, d) - today).days <= GAN_TET
    khung, sau = [], None
    for y, q in ((nay + 1, h["nam_toi"]), (nay, h["nam"])):     # năm tới trước, để khung năm nay biết có nên chờ
        hc, v = HoanCanh.cua(chart, y, ctx), vn[y]
        if not q or not v or hc.be:         # chưa sinh, quá 12 chặng, hoặc còn bé
            continue
        if y != nay:
            sau = _khung(q, v, hc, f"Năm {v['can_chi']}", f"từ {_dmy(v['tu'])}", "cả năm", today)
            khung.append(sau)
        else:
            khung.insert(0, _khung(q, v, hc, "Từ nay tới Tết" if gan_tet else f"Năm nay, {v['can_chi']}", f"tới {_dmy(v['den'])}",
                                   TOI_TET if gan_tet else "từ nay tới hết năm", today, sau))
    for k in khung:
        del k["tot"], k["can_chi"]          # chỉ dùng để nối hai khung
    hc = HoanCanh.cua(chart, nay, ctx)
    thieu = None if hc.tre else "cong_viec" if not hc.da_noi else "hon_nhan" if not hc.doi and not hc.gia else None
    return {
        "tuoi": h["tuoi"], "tre": hc.tre, "thieu": thieu, "khung": khung,
        "chang": [{k: v[k] for k in ("tu", "den", "nam_tu", "nam_den", "hien_tai")} | {"ten": v["hao"]["cach"], "y": v["hao"]["cach_y"]} for v in h["van"]],
        "que": {k: h[k] for k in ("tru", "thien_so", "dia_so", "tien_thien", "hau_thien", "doi_que_tuoi")},
    }
