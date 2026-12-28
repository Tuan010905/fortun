"""Phần luận theo từng người: mười hai đại vận, năm cụ thể theo hoàn cảnh, và đoạn «Dành riêng cho bạn» ở đầu bài.

Điểm từng năm lấy từ forecast.diem_nam, đúng cách chấm của «Vận năm», nên không chỗ nào nói ngược chỗ nào.
"""
from __future__ import annotations

from .analysis import Analyzer
from .chart import Chart
from .chotlai import cac_nam, chon, y_sao
from .combos import QUAN_TAM, key_years
from .constants import m12
from .forecast import diem_mang, year_forecast
from .interpret import kb
from .saohan import year_flags
from .vanhan import DONG_HAN
from .vanthang import MANG, chuyen_cua_cung
from .vannam import dong_han
from .viecngay import TUOI_NGHI, HoanCanh

CUNG_QUAN_TAM = {"su_nghiep": "Quan Lộc", "tai_chinh": "Tài Bạch", "tinh_cam": "Phu Thê", "suc_khoe": "Tật Ách",
                 "gia_dinh": "Tử Tức", "hoc_tap": "Quan Lộc", "nha_cua": "Điền Trạch", "xuat_ngoai": "Thiên Di"}
DUYEN = {"Hồng Loan", "Thiên Hỷ", "Đào Hoa"}


def _doan(t: str, tone: int = 0, pos: int | None = None, sao: list[str] | None = None) -> dict:
    return {"text": t, "tone": tone, "basis": {"positions": [] if pos is None else [pos], "stars": sao or []}}


# ---------------- Đại vận ----------------
def _hc_doan(hc: HoanCanh, giua: int) -> HoanCanh:
    """Hoàn cảnh để đọc một đoạn đời: lúc nhỏ là đi học, ngoài 62 tuổi là nghỉ hưu, còn lại theo điều người dùng đã cho biết."""
    viec = "hoc_sinh" if giua < 19 else "nghi_huu" if giua >= TUOI_NGHI else hc.viec if hc.viec in ("nhan_vien", "quan_ly", "kinh_doanh", "tu_do") else None
    gan = abs(giua - hc.tuoi) <= 10
    return HoanCanh(giua, viec, hc.doi if gan else None, hc.con if gan or hc.con else None)


def dai_van(chart: Chart, an: Analyzer, hc: HoanCanh, nam_nay: int, tu_nam: int) -> list[dict]:
    """Mười năm một, đọc cung đại vận như Mệnh của đoạn ấy: nếp nổi bật, mảng khá, mảng phải giữ, và năm cụ thể cho đoạn đang sống."""
    out = []
    for i in range(12):
        pos = m12(chart.menh + chart.dir * i)
        p = chart.palaces[pos]
        tu, y0 = p.dai_van_start, chart.lunar_year + p.dai_van_start - 1
        if tu > 75:
            break
        doan, diem = _hc_doan(hc, tu + 5), an.score(pos)
        nay, qua = y0 <= nam_nay <= y0 + 9, y0 + 9 < nam_nay
        ds = y_sao(chart, an, pos, doan, "Mệnh")
        duoc, vuong = chon(ds, True)[:1], chon(ds, False)[:1]
        cau = [f"Cung **{p.name}**: nổi nhất là {chuyen_cua_cung(doan, p.name)['chu_de']}."]
        if duoc or vuong:
            cau.append("Nếp của bạn " + ("lúc ấy" if qua else "đoạn này") + ": " + "; ".join(
                [f"{x['y']} ({x['nhan']})" for x in duoc] + [f"dễ vấp vì {x['y']} ({x['nhan']})" for x in vuong]) + ".")
        khoa = ("cong_viec", "suc_khoe", "nha") if doan.hoc else tuple(MANG)
        diem_m = sorted(((diem_mang(chart, an, pos, MANG[k][1]), doan.ten_mang(k, MANG[k][0]).lower()) for k in khoa), reverse=True)
        (a, ten_a), (b, ten_b) = diem_m[0], diem_m[-1]
        cau.append(f"Mảng {'mạnh nhất' if a >= 55 else 'đỡ nhất'} là {ten_a} ({a}), mảng {'phải giữ' if b < 45 else 'yếu hơn cả'} là {ten_b} ({b})."
                   if a - b >= 6 else f"Các mảng ngang nhau, quanh {round((a + b) / 2)} điểm.")
        if nay:
            nam = [(year_forecast(chart, y)["score"], y) for y in range(max(tu_nam, y0), y0 + 10)]
            if len(nam) > 1 and max(nam)[0] - min(nam)[0] >= 6:
                cau.append(f"Trong những năm còn lại, thuận nhất là **{max(nam)[1]}** ({max(nam)[0]}), cần giữ nhất là **{min(nam)[1]}** ({min(nam)[0]}).")
        elif qua and tu >= 13:
            cau.append("Đoạn này đã qua, bạn nhớ lại xem đúng được bao nhiêu.")
        out.append({"from": tu, "to": tu + 9, "year_from": y0, "year_to": y0 + 9, "cung": p.name, "pos": pos, "score": diem, "current": nay,
                    "text": " ".join(cau), "basis": {"positions": [pos], "stars": [s for x in duoc + vuong for s in x["sao"]]}})
    return out


# ---------------- Năm cụ thể theo hoàn cảnh ----------------
VIEC = {     # (năm tốt nhất thì làm gì, năm yếu nhất thì giữ gì)
    "nhan_vien": ("xin tăng lương, nhận vị trí mới hoặc đổi sang chỗ tốt hơn", "giữ chỗ đang có, chưa ký được chỗ mới thì đừng nghỉ"),
    "quan_ly": ("xin thêm quyền hoặc nhận vị trí cao hơn", "giữ người giỏi, giữ số liệu và hoãn thay đổi lớn"),
    "kinh_doanh": ("ra hàng mới hoặc mở thêm điểm bán", "giữ khách cũ, không mở rộng bằng tiền vay"),
    "tu_do": ("nhận dự án lớn và nâng giá", "giữ khách quen, lấy cọc trước khi làm"),
    "chua_di_lam": ("nộp hồ sơ vào chỗ mình thật sự muốn", "nhận một việc vừa sức trước rồi tìm tiếp"),
    "hoc_sinh": ("thi, xin học bổng, nộp hồ sơ vào trường mình muốn", "ôn sớm hơn mọi năm và có sẵn trường dự phòng"),
}
TIEN = {
    "kinh_doanh": ("dồn vốn cho mảng đang ra tiền và đòi hết nợ cũ", "giữ tiền mặt, không vay thêm, không bán chịu"),
    "nghi_huu": ("sắp lại khoản để dành, lo khoản sửa nhà hoặc khám chữa", "giữ tiền, không góp vốn, không cho vay"),
    "chung": ("tăng khoản để dành và trả dứt một khoản nợ", "không cho vay, không góp vốn, khoản lớn thì để năm khác"),
}
TIEN["tu_do"] = TIEN["kinh_doanh"]


def _hai_nam(chart: Chart, cung: str, tu: int, hop: str, giu: str, pos: int, mo_dau: str = "") -> list[dict]:
    """Năm cao điểm nhất hợp làm gì, năm thấp điểm nhất nên giữ gì; điểm nào không đủ cao, đủ thấp thì nói đúng mức ấy."""
    ds = cac_nam(chart, cung, tu)
    cao, thap = max(ds, key=lambda x: x[1]), min(ds, key=lambda x: x[1])
    if cao[1] >= 50:
        out = [_doan(f"{mo_dau}Năm **{cao[0]}** ({cao[1]}/100) hợp để {hop}.", 1, pos)]
    else:
        out = [_doan(f"{mo_dau}6 năm tới chưa có năm nào thật thuận. Muốn {hop} thì **{cao[0]}** ({cao[1]}/100) là năm đỡ nhất, nên làm ở mức vừa sức.", 0, pos)]
    if thap[1] < 50 and thap[0] != cao[0]:
        out.append(_doan(f"Năm **{thap[0]}** ({thap[1]}/100) thì {giu}.", -1, pos))
    return out


def _nam_duyen(chart: Chart, tu: int, bo: set[int] = frozenset()) -> list[tuple[int, int, str]]:
    """Năm có sao duyên (Đào Hoa, Hồng Loan, Thiên Hỷ gặp Thái Tuế hoặc tiểu vận; lưu Lộc, Khoa vào Phu Thê) và điểm Phu Thê từ 50."""
    diem = dict(cac_nam(chart, "Phu Thê", tu, 8))
    ky = key_years(chart, ["Phu Thê", "Mệnh"], min(diem), 8, {"Hóa Lộc", "Hóa Khoa", "Lộc Tồn"}, {"Hóa Kỵ", "Kình Dương", "Đà La"}, DUYEN)["good"]
    return [(k["year"], diem[k["year"]], k["why"][0]) for k in ky if diem[k["year"]] >= 50 and k["year"] not in bo]


def theo_hoan_canh(chart: Chart, hc: HoanCanh, cung: str, tu: int) -> list[dict]:
    pos = chart.pos_of_cung(cung)
    P = lambda t, tone=0: _doan(t, tone, pos)
    ke = lambda ds: "; ".join(f"**{y}** ({d}/100, {vi})" for y, d, vi in ds)
    if cung == "Quan Lộc":
        viec = "hoc_sinh" if hc.hoc else hc.viec
        return _hai_nam(chart, cung, tu, *VIEC[viec], pos) if viec in VIEC else []
    if cung == "Tài Bạch" and not hc.hoc and hc.viec:
        return _hai_nam(chart, cung, tu, *hc.cua_bang(TIEN), pos)
    if cung == "Điền Trạch" and hc.tuoi >= 24:
        # tục xem tuổi làm nhà: tránh Kim Lâu, Hoang Ốc, Tam Tai
        ds = [(y, d) for y, d in cac_nam(chart, cung, tu, 8) if year_flags(chart, y)["lam_nha_ok"]]
        if not ds:
            return [P("Theo tục, 8 năm tới năm nào cũng phạm một trong ba tuổi Kim Lâu, Hoang Ốc, Tam Tai. Cần làm nhà thì người ta thường mượn tuổi một người thân.")]
        y, d = max(ds, key=lambda x: x[1])
        if len(ds) == 1:
            return [P(f"Theo tục xem tuổi làm nhà, 8 năm tới chỉ có năm **{y}** là bạn không phạm Kim Lâu, Hoang Ốc hay Tam Tai (điểm nhà cửa năm ấy {d}/100).", 1 if d >= 50 else 0)]
        return [P(f"Theo tục xem tuổi làm nhà, 8 năm tới bạn không phạm Kim Lâu, Hoang Ốc, Tam Tai vào các năm {', '.join(str(a) for a, _ in ds)}. "
                  f"Trong đó **{y}** được điểm nhà cửa cao nhất ({d}/100).", 1 if d >= 50 else 0)]
    if cung == "Phu Thê" and hc.doi and not hc.hoc:
        if hc.doi in ("doc_than", "ly_hon"):
            if ds := _nam_duyen(chart, tu):
                return [P(f"Năm dễ gặp người hợp: {ke(ds)}. Những năm ấy nên nhận lời giới thiệu và đi chỗ có nhiều người quen.", 1)]
            y, d = max(cac_nam(chart, cung, tu, 8), key=lambda x: x[1])
            return [P(f"8 năm tới không có năm nào nổi hẳn về duyên, khá nhất là **{y}** ({d}/100). Người hợp dễ tới từ chỗ bạn chủ động đi hơn là từ may mắn.")]
        if hc.doi == "dang_yeu":
            pham = {y for y, _ in cac_nam(chart, cung, tu, 8) if not chart.is_male and year_flags(chart, y)["kim_lau"]}
            ds = [(y, d) for y, d in cac_nam(chart, cung, tu, 8) if y not in pham]
            y, d = max(ds, key=lambda x: x[1])
            return [P(f"Tính chuyện cưới thì xem trước năm **{y}** ({d}/100), cao nhất trong 8 năm tới"
                      + (", đã bỏ những năm bạn phạm Kim Lâu theo tục." if not chart.is_male else ". Tục cưới còn xem tuổi Kim Lâu của cô dâu."), 1 if d >= 50 else 0)]
        return _hai_nam(chart, cung, tu, "làm việc lớn chung như sửa nhà, chuyển chỗ ở, đi xa cùng nhau", "chuyện lớn để bàn lúc cả hai bình tĩnh, giận thì đừng để qua đêm", pos)
    if cung == "Tử Tức" and not hc.hoc:
        if hc.con:
            return _hai_nam(chart, cung, tu, "cho con thử việc khó hơn như đổi trường, đi thi, đi xa", "ở gần con hơn, bớt ép và để ý sức khỏe của con", pos)
        if hc.doi in ("da_ket_hon", "dang_yeu") and hc.tuoi < 50:
            ds = sorted(sorted(cac_nam(chart, cung, tu), key=lambda x: -x[1])[:2])
            return [P(f"Năm lá số thuận hơn cho chuyện con cái: {' và '.join(f'**{y}** ({d}/100)' for y, d in ds)}. "
                      "Đây chỉ là tục xem cho yên lòng, đang mong con thì đi khám sớm, đừng đợi năm.")]
    return []


# ---------------- Dành riêng cho bạn ----------------
def danh_rieng(chart: Chart, an: Analyzer, hc: HoanCanh, dv: list[dict], palaces: list[dict]) -> list[dict]:
    out = []
    nay = next((d for d in dv if d["current"]), None)
    if nay:
        out.append(_doan(f"Bạn {hc.tuoi} tuổi mụ, đang ở đại vận {nay['from']}–{nay['to']} tuổi ({nay['year_from']}–{nay['year_to']}), {nay['score']}/100. {nay['text']}",
                         1 if nay["score"] >= 55 else -1 if nay["score"] < 45 else 0, nay["pos"]))
    elif dv and hc.tuoi < dv[0]["from"]:
        out.append(_doan(dong_han(chart, hc.tuoi, an), 0, chart.pos_of_cung(DONG_HAN[hc.tuoi - 1])))
    if hc.be:
        out.append(_doan("Lá số nói về nếp cả đời, nên các dòng «Nên» ở từng cung là để dành cho lúc bé đã đi học. Việc nên làm cho bé bây giờ thì xem ở «Hôm nay» và «Vận tháng»."))
    for q in hc.quan_tam:
        p = next(p for p in palaces if p["cung"] == CUNG_QUAN_TAM[q])
        ds = p["sections"][0]["paragraphs"]
        lay = [x["text"] for x in ds[1:] if x["text"].startswith(("**Được", "**Vướng", "**Nên", "**6 năm"))]
        out.append({**_doan(f"**{QUAN_TAM[q]}** (cung {p['cung']}). " + " ".join(t.replace("**", "") for t in lay), ds[0]["tone"], p["pos"])})
    return out
