"""Kiểm chứng: lá số có nói đúng quá khứ hơn đoán bừa không, và giờ sinh nào hợp với những việc đã xảy ra.

Cả hai phép thử đều so với đoán bừa, vì câu kiểu «năm ấy bạn có thay đổi không» thì ai cũng gật:
- Kiểm chứng: mỗi câu đưa hai năm đã qua mà lá số chấm chênh nhau nhiều, người dùng chọn năm nào đúng với câu hỏi. Đoán bừa đúng một nửa.
  Không cho biết lá số chấm năm nào cao trước khi trả lời.
- Định giờ sinh: xếp hạng năm của từng việc trong lá số của từng giờ, rồi thử đặt các việc ấy vào năm bất kỳ xem có ra kết quả ngang thế không.
Điểm từng năm là đúng con số ở «Vận năm», nên thử ở đây là thử chính phần người dùng đang đọc.
"""
from __future__ import annotations

import random
from dataclasses import replace
from math import comb

from .analysis import Analyzer
from .chart import Chart
from .chotlai import vi_sao_nam
from .combos import Context
from .constants import CHI, GIO_KHUNG, can_chi_name
from .forecast import diem_nam
from .vanhan import tuoi_mu, year_can_chi

# ---------------- Kiểm chứng ----------------
# khóa: (tên mảng, cung, từ tuổi mụ, đến tuổi mụ, câu hỏi năm khá hơn, câu hỏi năm kém hơn)
HOI = {
    "hoc": ("Học hành", "Quan Lộc", 10, 18, "Năm nào bạn học tốt hơn, thi cử suôn sẻ hơn?", "Năm nào việc học trục trặc hơn: điểm kém đi, thi trượt hoặc phải đổi trường?"),
    "cong_viec": ("Công việc", "Quan Lộc", 23, 200, "Năm nào việc làm tiến hơn: được giao việc tốt hơn, tăng lương hoặc đổi được chỗ tốt hơn?",
                  "Năm nào việc làm trục trặc hơn: nghỉ việc, bị ép hoặc làm dở phải bỏ?"),
    "suc_khoe": ("Sức khỏe", "Tật Ách", 10, 200, "Năm nào bạn khỏe hơn, ít phải uống thuốc hơn?", "Năm nào bạn ốm, đi viện hoặc bị thương nhiều hơn?"),
    "tien": ("Tiền bạc", "Tài Bạch", 22, 200, "Năm nào bạn để dành được nhiều tiền hơn?", "Năm nào bạn hao tiền hơn: mất, bị chậm trả hoặc phải chi khoản lớn ngoài ý?"),
    "tinh_cam": ("Tình cảm", "Phu Thê", 19, 200, "Năm nào chuyện tình cảm êm và vui hơn?", "Năm nào bạn cãi vã, xa cách hoặc buồn vì tình cảm nhiều hơn?"),
    "nha": ("Nhà cửa", "Điền Trạch", 19, 200, "Năm nào chỗ ở của bạn tốt lên: dọn được nơi tốt hơn, sửa sang hoặc sắm món lớn?",
            "Năm nào chuyện nhà cửa rắc rối hơn: phải chuyển đi ngoài ý, hỏng hóc hoặc cãi nhau vì nhà?"),
    "ban_be": ("Bạn bè", "Nô Bộc", 10, 200, "Năm nào bạn có nhiều bạn thân hơn?", "Năm nào bạn giận nhau hoặc mất bạn nhiều hơn?"),
}
SO_NAM = 12             # chỉ hỏi trong 12 năm gần đây, xa hơn thì ít ai nhớ
CHENH = 8               # hai năm phải chênh nhau từ 8 điểm, gần nhau quá thì lá số coi như chưa nói gì
DU_CAU = 6


def _cap_nam(chart: Chart, nam_cuoi: int, ctx: Context | None) -> list[dict]:
    """Các cặp năm để hỏi, kèm đáp án của lá số (chỉ dùng khi chấm)."""
    nghi = ctx is not None and ctx.cong_viec in ("nghi_huu", "chua_di_lam")
    dot = ([], [])
    for i, (key, (ten, cung, tu, den, kha, kem)) in enumerate(HOI.items()):
        if key == "cong_viec" and nghi:
            continue
        nam = [y for y in range(nam_cuoi - SO_NAM + 1, nam_cuoi + 1) if tu <= tuoi_mu(chart, y) <= den]
        diem = {y: diem_nam(chart, cung, y) for y in nam}
        xep = sorted(nam, key=lambda y: (-diem[y], -y))
        for j in range(min(2, len(xep) // 2)):
            cao, thap = xep[j], sorted(nam, key=lambda y: (diem[y], -y))[j]
            if cao == thap or diem[cao] - diem[thap] < CHENH:
                break
            hoi_kha = (i + j) % 2 == 0       # xen kẽ câu hỏi năm khá và năm kém, khỏi trả lời theo quán tính
            a, b = sorted((cao, thap))
            dot[j].append({"id": f"{key}:{'kha' if hoi_kha else 'kem'}:{a}-{b}", "mang": ten, "question": kha if hoi_kha else kem,
                           "years": [{"year": y, "tuoi": tuoi_mu(chart, y), "can_chi": can_chi_name(*year_can_chi(y))} for y in (a, b)],
                           "_dap": cao if hoi_kha else thap, "_diem": diem, "_cung": cung, "_kha": hoi_kha})
    return dot[0] + dot[1]


def build_questions(chart: Chart, nam_cuoi: int, ctx: Context | None = None) -> list[dict]:
    """Câu hỏi hiện cho người dùng: không kèm đáp án của lá số."""
    return [{k: v for k, v in q.items() if not k.startswith("_")} for q in _cap_nam(chart, nam_cuoi, ctx)]


def _tu_bang(n: int, s: int) -> float:
    """Xác suất đoán bừa n câu mà trúng từ s câu trở lên."""
    return sum(comb(n, k) for k in range(s, n + 1)) / 2 ** n


KET = {
    "ro": ("Khớp rõ hơn đoán bừa", "Với bạn, điểm từng năm đáng để tham khảo khi chọn thời điểm. Nó vẫn không chứng minh được chuyện sắp tới."),
    "nhinh": ("Nhỉnh hơn đoán bừa một chút", "Chưa đủ để nói chắc. Rủ thêm vài người cùng thử thì mới biết là đúng thật hay do may."),
    "ngang": ("Ngang với đoán bừa", "Với bạn, điểm từng năm chưa cho thấy nó biết gì hơn may rủi. Cứ coi Vận năm là lời gợi ý, đừng dựa vào nó để quyết việc lớn."),
    "kem": ("Kém hơn đoán bừa", "Nếu bạn không chắc giờ sinh thì thử phần Định giờ sinh ở dưới. Giờ sinh đã chắc thì đừng dựa vào điểm từng năm."),
}


def score_answers(chart: Chart, nam_cuoi: int, ctx: Context | None, answers: dict[str, str]) -> dict:
    """answers: {id câu: "2019" (năm đã chọn) | "nhu_nhau" | "khong_nho"}."""
    an, chi_tiet, mang = Analyzer(chart), [], {}
    for q in _cap_nam(chart, nam_cuoi, ctx):
        tl = answers.get(q["id"])
        nam = [y["year"] for y in q["years"]]
        if tl != "nhu_nhau" and tl not in map(str, nam):
            continue
        kq = "nhu_nhau" if tl == "nhu_nhau" else "khop" if tl == str(q["_dap"]) else "lech"
        khac = next(y for y in nam if y != q["_dap"])
        d, pos = q["_diem"], chart.pos_of_cung(q["_cung"])
        chi_tiet.append({"id": q["id"], "ket_qua": kq, "positions": [pos],
                         "text": f"Lá số chọn {q['_dap']}: điểm {q['mang'].lower()} {d[q['_dap']]}/100, còn {khac} là {d[khac]}/100"
                                 f"{vi_sao_nam(chart, an, pos, q['_dap'], q['_kha']).replace('cung này', 'cung ' + q['_cung'])}."})
        m = mang.setdefault(q["mang"], [0, 0])
        m[0] += kq == "khop"
        m[1] += 1
    n = len(chi_tiet)
    khop, nhau = (sum(c["ket_qua"] == k for c in chi_tiet) for k in ("khop", "nhu_nhau"))
    ra = {"answered": n, "hits": khop, "ties": nhau, "detail": chi_tiet, "areas": [{"ten": t, "khop": a, "tong": b} for t, (a, b) in mang.items()]}
    if n < DU_CAU:
        return {**ra, "level": "thieu", "label": f"Trả lời thêm {DU_CAU - n} câu nữa để xem kết quả", "text": ""}
    s = int(khop + nhau / 2)                 # câu «như nhau» tính nửa điểm, làm tròn xuống
    p = _tu_bang(n, s)
    muc = "ro" if p <= 0.05 else "nhinh" if p <= 0.2 else "kem" if 1 - _tu_bang(n, s + 1) <= 0.1 else "ngang"
    tb = f"{n / 2:g}".replace(".", ",")
    text = (f"Khớp {khop} trên {n} câu" + (f", {nhau} câu bạn thấy như nhau" if nhau else "") + f". Đoán bừa thì trung bình trúng {tb} câu, "
            + (f"và cứ 100 người đoán bừa có khoảng {max(1, round(100 * p))} người đạt bằng hoặc hơn thế. " if p <= 0.5
               else "bạn được ít hơn hẳn. " if muc == "kem" else "đoán bừa cũng được ngần ấy. " if 2 * s >= n - 1
               else "bạn được ít hơn một chút, vẫn trong khoảng may rủi. ") + KET[muc][1])
    return {**ra, "level": muc, "label": KET[muc][0], "text": text}


# ---------------- Định giờ sinh bằng việc đã xảy ra ----------------
# khóa: (cung, 1 = việc vui / -1 = việc buồn, tên hiện cho người dùng). Không có «chuyển nhà»: luật của nó dựa vào lưu Thiên Mã,
# rơi vào cùng một chỗ ở mọi giờ sinh nên không giúp phân biệt giờ nào.
EVENT_KINDS = {
    "cuoi_hoi": ("Phu Thê", 1, "Cưới, hoặc bắt đầu mối quan hệ nghiêm túc"),
    "chia_tay": ("Phu Thê", -1, "Chia tay, ly hôn"),
    "sinh_con": ("Tử Tức", 1, "Sinh con"),
    "thang_tien": ("Quan Lộc", 1, "Thăng chức, thi đỗ, đổi được việc tốt hơn"),
    "mat_viec": ("Quan Lộc", -1, "Mất việc, thi trượt, việc lớn đổ vỡ"),
    "duoc_tien": ("Tài Bạch", 1, "Có khoản tiền lớn"),
    "mat_tien": ("Tài Bạch", -1, "Mất khoản tiền lớn"),
    "om_dau": ("Tật Ách", -1, "Nằm viện, mổ, tai nạn"),
    "mua_nha": ("Điền Trạch", 1, "Mua nhà, mua đất"),
}
BUOI = {"dem": (0, 1, 2), "sang": (3, 4, 5), "chieu": (6, 7, 8), "toi": (9, 10, 11)}       # 23h–5h, 5h–11h, 11h–17h, 17h–23h
DU_VIEC = 4
LAN_THU = 400


def _hang(diem: dict[int, int], tot: bool) -> dict[int, float]:
    """Hạng của từng năm từ 0 đến 1 trong cùng một lá số (năm bằng điểm thì chia đều), 0,5 là giữa."""
    xs = list(diem.values())
    ra = {y: (sum(x < d for x in xs) + sum(x == d for x in xs) / 2) / len(xs) for y, d in diem.items()}
    return ra if tot else {y: 1 - r for y, r in ra.items()}


def rectify(base_input, events: list[dict], nam_nay: int, buoi: str | None = None) -> dict:
    """events: [{"year": 2015, "kind": "cuoi_hoi"}, ...]. Xếp các giờ sinh theo mức hợp với những việc đã xảy ra, kèm lời kết có chắc hay không."""
    goc = Chart(base_input)
    viec = [e for e in events if goc.lunar_year + 11 <= e["year"] <= nam_nay]
    if not viec:
        return {"results": [], "level": "thieu", "label": "Chưa có việc nào dùng được", "text": "Hãy nhập các việc xảy ra từ khi bạn khoảng 12 tuổi tới nay, mỗi việc kèm đúng năm."}
    ys = [e["year"] for e in viec]
    nam = list(range(max(goc.lunar_year + 11, min(ys) - 8), min(nam_nay, max(ys) + 8) + 1))
    kinds, gio, bang = {e["kind"] for e in viec}, BUOI.get(buoi, range(12)), {}
    la = {}
    for h in gio:
        c = la[h] = Chart(replace(base_input, hour=h * 2, minute=0, late_ty_next_day=False))
        bang[h] = {k: _hang({y: diem_nam(c, EVENT_KINDS[k][0], y) for y in nam}, EVENT_KINDS[k][1] > 0) for k in kinds}
    cham = lambda h, nams: sum(bang[h][e["kind"]][y] for e, y in zip(viec, nams)) / len(viec)
    diem = {h: cham(h, ys) for h in gio}
    xep = sorted(gio, key=lambda h: -diem[h])
    ket = [{"hour_chi": h, "label": f"Giờ {CHI[h]} ({GIO_KHUNG[h]})", "menh": CHI[la[h].menh], "cuc": la[h].cuc_ten,
            "percent": round(100 * diem[h]), "current": h == goc.hour_chi} for h in xep]
    nhat = ket[0]["label"]
    if len(viec) < DU_VIEC:
        return {"results": ket, "level": "thieu", "label": f"Cần ít nhất {DU_VIEC} việc",
                "text": f"Mới có {len(viec)} việc dùng được, thứ hạng dưới đây chưa nói lên gì. Thêm các việc nhớ chắc năm: cưới, sinh con, nằm viện, đổi việc."}
    # đặt các việc ấy vào năm bất kỳ: bao nhiêu lần cũng ra một giờ hợp ngang thế?
    r = random.Random(20)
    p = (1 + sum(max(cham(h, nams) for h in gio) >= diem[xep[0]] - 1e-9 for nams in ([r.choice(nam) for _ in viec] for _ in range(LAN_THU)))) / (LAN_THU + 1)
    cach = diem[xep[0]] - diem[xep[1]]
    lan = f"Thử đặt {len(viec)} việc này vào năm bất kỳ thì cứ 100 lần có khoảng {max(1, round(100 * p))} lần cũng ra một giờ hợp ngang thế."
    if p <= 0.05 and cach >= 0.05:
        muc, ten, loi = "ro", f"{nhat} hợp hơn hẳn", "Hãy hỏi lại người nhà hoặc xem giấy khai sinh trước khi đổi giờ trong hồ sơ."
    elif p <= 0.2:
        muc, ten, loi = "nghieng", f"Nghiêng về {nhat[0].lower() + nhat[1:]}, chưa chắc", "Thêm vài việc nhớ chắc năm, hoặc hỏi người nhà sinh vào buổi nào để bớt số giờ phải thử."
    else:
        muc, ten, loi = "chua", "Chưa phân biệt được giờ nào", "Đừng đổi giờ sinh theo bảng này. Thêm việc nhớ chắc năm, hoặc hỏi người nhà sinh vào buổi nào để bớt số giờ phải thử."
    return {"results": ket, "level": muc, "label": ten, "text": f"{lan} {loi}"}
