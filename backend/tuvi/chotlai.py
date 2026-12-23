"""«Chốt lại» — kết luận riêng cho từng cung, đặt trước phần luận chi tiết.

Luận từng sao tự nhiên sinh ra câu trái nhau (Hóa Lộc: thuận, Hóa Kỵ: vướng). Ở đây cân hai phía theo trọng số căn cứ
rồi nói một kết luận, kèm năm cụ thể và lời của quẻ Hà Lạc.
"""
from __future__ import annotations

from .combos import key_years
from .interpret import kb

CAT = {"Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Lộc Tồn"}
HUNG = {"Hóa Kỵ", "Kình Dương", "Đà La"}
# quẻ nói về lĩnh vực nào thì gắn vào cung ấy
QUE_CUNG = {"Mệnh": "y", "Quan Lộc": "viec", "Tài Bạch": "tien", "Phu Thê": "tinh"}


def _sao(ev: list, dau: int) -> tuple[float, list[str]]:
    chon = sorted((e for e in ev if e.polarity == dau and e.stars), key=lambda e: -e.weight)
    sao = []
    for e in chon:
        for s in e.stars:
            if s not in sao:
                sao.append(s)
    return sum(e.weight for e in chon), sao[:3]


def _nam(items: list[dict]) -> str:
    return " và ".join(f"**{r['year']}** ({r['why'][0]})" for r in items[:2] if r["why"])


def chot_cung(chart, an, pos: int, hang: int, cur_year: int, que: dict | None,
             meo: dict[str, str] | None = None) -> dict:
    """Trả về {parts: [(chữ, sắc thái)], stars, the}; phần đầu là kết luận."""
    pa = an.palace(pos)
    cung, diem = pa.name, pa.score
    k = kb()["chot_lai"][cung]
    tot, sao_tot = _sao(pa.evidence, 1)
    xau, sao_xau = _sao(pa.evidence, -1)
    if tot >= 1.5 and xau >= 1.5:
        the = "giang_co"
    elif diem >= 55:
        the = "thuan"
    elif diem < 45:
        the = "vuong"
    else:
        the = "giang_co"
    can = ("được nhiều hơn vướng" if diem >= 55 else "vướng nhiều hơn được" if diem < 45 else "được và vướng ngang nhau")
    vi = f"mạnh thứ {hang} trong 12 cung" if hang <= 6 else f"yếu thứ {13 - hang} trong 12 cung"
    duoc = f"{k['duoc']}" + (f" ({', '.join(sao_tot)})" if sao_tot else "")
    vuong = f"{k['mat']}" + (f" ({', '.join(sao_xau)})" if sao_xau else "")
    dau = f"Cung {cung} của bạn {diem}/100, {vi}: **{can}**. "
    if the == "thuan" or (the == "giang_co" and diem >= 55):
        giua = f"Phần chính: {duoc}. " + (f"Cái giá đi kèm: {vuong}. " if xau >= 1.5 else "")
    elif the == "vuong" or diem < 45:
        giua = f"Phần chính: {vuong}. " + (f"Bù lại: {duoc}. " if tot >= 1.5 else "")
    else:
        giua = (f"Một mặt {duoc}. Mặt khác {vuong}. " if tot and xau else f"Nghiêng về phía {duoc}. " if tot else
                f"Nghiêng về phía {vuong}. " if xau else "Không sao nào nổi trội, kết quả phần lớn do cách bạn làm. ")
    lam = f"**Nên:** {k[the][:1].lower() + k[the][1:]}."
    # lời khuyên theo đúng sao của người này: sao vướng nặng nhất trước, rồi tới chính tinh (chỉ Mệnh, Quan Lộc)
    rieng = next((s for s in (sao_xau if diem < 55 else []) + [m["name"] for m in pa.main_stars] + sao_xau if s in (meo or {})), None)
    if rieng:
        lam += f" Vì có {rieng}, {meo[rieng][:1].lower() + meo[rieng][1:].rstrip('.')}."
    ky = key_years(chart, [cung], cur_year, 6, CAT, HUNG)
    nam = []
    if _nam(ky["good"]):
        nam.append(f"năm thuận {_nam(ky['good'])}")
    if _nam(ky["bad"]):
        nam.append(f"năm phải giữ {_nam(ky['bad'])}")
    thoi = f"**6 năm tới:** {'; '.join(nam)}." if nam else ""
    theo_que = ""
    if que and cung in QUE_CUNG:
        theo_que = f"**Theo quẻ {que['ten']}:** {que[QUE_CUNG[cung]][:1].lower() + que[QUE_CUNG[cung]][1:].rstrip('.')}."
    tone = 1 if diem >= 55 else -1 if diem < 45 else 0
    parts = [(dau + giua.strip(), tone), (lam, 0)] + [(x, 0) for x in (thoi, theo_que) if x]
    return {"parts": parts,
            "stars": sao_tot + sao_xau, "the": the}
