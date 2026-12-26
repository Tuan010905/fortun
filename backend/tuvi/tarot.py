"""Tarot Rider–Waite–Smith: bộ 78 lá, xáo bài, các kiểu trải và luận theo vị trí.

Dữ liệu: knowledge/tarot.yaml (trải bài, bảng lặp lại của Waite), tarot_la.yaml (tiếng Việt), tarot_waite.yaml
(nguyên văn Waite 1910). Bài được xáo bằng random.SystemRandom (nguồn ngẫu nhiên của hệ điều hành).
"""
from __future__ import annotations

import random
import re
from collections import Counter

from .interpret import kb

SUITS = "wcsp"
DECK = [f"m{i:02d}" for i in range(22)] + [f"{s}{r:02d}" for s in SUITS for r in range(1, 15)]
ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV",
         "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"]
_rng = random.SystemRandom()


def _k() -> dict:
    return kb()


def card(cid: str, reversed_: bool = False) -> dict:
    k = _k()
    vi, en, meta = k["tarot_la"][cid], k["tarot_waite"][cid], k["tarot"]
    bo = cid[0]
    rank = int(cid[1:])
    c = {
        "id": cid, "ten": en["ten"], "ten_vi": vi["ten_vi"], "bo": bo, "bo_ten": meta["bo"][bo]["ten"],
        "so": rank, "nhan": ROMAN[rank] if bo == "m" else meta["bac"][rank],
        "an_chinh": bo == "m", "hoang_gia": bo != "m" and rank >= 11,
        "anh": f"/tarot/{cid}.jpg", "hinh": vi["hinh"],
        "xuoi": vi["xuoi"], "nguoc": vi["nguoc"], "khuyen": k["tarot_khuyen"][cid][1 if reversed_ else 0],
        "khuyen_hai_chieu": k["tarot_khuyen"][cid],
        "waite": {"xuoi": vi["waite_xuoi"], "nguoc": vi["waite_nguoc"] or None,
                  "xuoi_en": en["xuoi"], "nguoc_en": en["nguoc"] or None, "hinh_en": en.get("hinh")},
        "nguyen_to": meta["bo"][bo].get("nguyen_to"),
    }
    c["nguoc_la"] = reversed_
    c["nghia"] = c["nguoc"] if reversed_ else c["xuoi"]
    c["ngan"] = k["tarot_de_hieu"][cid][1 if reversed_ else 0]
    c["sac"] = next((s for s in ("thuan", "giua") if cid + "r" * reversed_ in k["tarot"]["sac_thai"][s]), "kho")
    return c


def all_cards() -> list[dict]:
    return [card(cid) for cid in DECK]


def spreads() -> dict:
    return {k: {"ten": v["ten"], "mo_ta": v["mo_ta"], "so_la": len(v["vi_tri"]), "vi_tri": v["vi_tri"]}
            for k, v in _k()["tarot"]["trai_bai"].items()}


def shuffle_and_pick(n: int, picks: list[int] | None = None, reversals: bool = True,
                     rng: random.Random | None = None) -> list[tuple[str, bool]]:
    """Xáo 78 lá rồi lấy n lá. picks: chỉ số (0–77) người dùng chọn trên dãy bài úp, không trùng nhau."""
    rng = rng or _rng
    deck = DECK[:]
    rng.shuffle(deck)
    if picks:
        if len(picks) != n or len(set(picks)) != n or not all(0 <= i < 78 for i in picks):
            raise ValueError(f"Cần chọn đúng {n} lá khác nhau")
        chosen = [deck[i] for i in picks]
    else:
        chosen = deck[:n]
    return [(cid, reversals and rng.random() < 0.5) for cid in chosen]


def _recurrence(cards: list[dict]) -> list[dict]:
    """Waite III §5: lá cùng bậc (Ẩn phụ) xuất hiện 2–4 lần — đếm riêng xuôi và ngược."""
    table = _k()["tarot"]["lap_lai"]
    out = []
    for orient, key in ((False, "xuoi"), (True, "nguoc")):
        cnt = Counter(c["so"] for c in cards if not c["an_chinh"] and c["nguoc_la"] == orient)
        for rank, n in sorted(cnt.items(), reverse=True):
            if n >= 2:
                vi, en = table[key][rank][min(n, 4)]
                out.append({"bac": _k()["tarot"]["bac"][rank], "so_la": min(n, 4), "chieu": "ngược" if orient else "xuôi",
                            "y": vi, "en": en})
    return out


def _overview(cards: list[dict]) -> list[str]:
    t = _k()["tarot"]["tong_the"]
    n = len(cards)
    out = []
    if n >= 3:
        majors = sum(c["an_chinh"] for c in cards)
        if majors / n >= 0.4:
            out.append(f"{majors}/{n} lá Ẩn chính — " + t["nhieu_an_chinh"].split(": ", 1)[1])
        rev = sum(c["nguoc_la"] for c in cards)
        if rev / n > 0.5:
            out.append(f"{rev}/{n} lá ngược — " + t["nhieu_nguoc"].split(": ", 1)[1])
        suits = Counter(c["bo"] for c in cards if not c["an_chinh"])
        if suits:
            bo, m = suits.most_common(1)[0]
            if m >= 2 and m / n >= 0.3 and list(suits.values()).count(m) == 1:
                info = _k()["tarot"]["bo"][bo]
                out.append(f"{m} lá bộ {info['ten']} ({info['nguyen_to']}) — " +
                           t["bo_troi"].format(bo=info["ten"], y=info["y"]).split(": ", 1)[1])
        courts = sum(c["hoang_gia"] for c in cards)
        if courts >= 3:
            out.append(f"{courts} lá hoàng gia — " + t["hoang_gia"].split(": ", 1)[1])
    return out


_NHAY = re.compile(r"(?<!\w)(?:đầu tư|dau tu|chứng khoán|chung khoan|cổ phiếu|co phieu|coin|crypto|forex|vay|nợ|hùn vốn|góp vốn|mua nhà|mua đất|bán nhà|"
                   r"bán đất|bệnh|benh|ung thư|phẫu thuật|mổ|thuốc|thai|kiện|ra tòa|ly hôn|ly hon)(?!\w)", re.I)


def _nghieng(key: str, ps: list[dict]) -> dict:
    """Trải bài nghiêng về đâu, theo lá quyết định của kiểu trải (vd lá «Sắp tới»)."""
    n = _k()["tarot"]["nghieng"][key]
    p = ps[n["la"]]
    ten, cau = n[p["card"]["sac"]]
    return {"nhan": n["nhan"], "muc": p["card"]["sac"], "ten": ten, "cau": cau,
            "vi": f"theo lá {p['card']['ten_vi']}{' ra ngược' if p['card']['nguoc_la'] else ''}"}


def _summary(key: str, ps: list[dict], question: str) -> str:
    """Đoạn tóm tắt bằng lời thường, ghép từ các vị trí then chốt (không cần AI)."""
    y = [p["card"]["ngan"] for p in ps]
    k = [p["card"]["khuyen"] for p in ps]
    lead = f"Với câu hỏi «{question.rstrip('.')}»: " if question else ""
    out = _summary_body(key, ps, y, k, lead, _nghieng(key, ps)["cau"])
    return out[0].upper() + out[1:]


def _summary_body(key: str, ps: list[dict], y: list[str], k: list[str], lead: str, ket: str) -> str:
    if key == "mot_la":
        return f"{lead}lá {ps[0]['card']['ten_vi']} nhắc bạn tới {y[0]}. {ket} Nên làm: {k[0]}"
    if key == "ba_la":
        return (f"{lead}trước đây là {y[0]}; hiện tại là {y[1]}; nếu giữ hướng như bây giờ thì sắp tới sẽ là {y[2]}. "
                f"{ket} Việc nên làm lúc này: {k[1]} Cho điều sắp tới: {k[2]}")
    if key == "lua_chon":
        go = "" if ps[1]["card"]["sac"] == "thuan" else f"Gỡ chỗ ấy trước: {k[1]} "
        return f"{lead}cốt lõi là {y[0]}. {ps[1]['cau']} {go}Hướng nên đi: {k[2]}"
    return (f"{lead}chuyện chính là {y[0]}. {ps[1]['cau']} Gốc rễ nằm ở {y[3]}. {ps[2]['cau']} "
            f"Sắp tới là {y[5]}. Kết cục có khả năng: {y[9]}. {ket} Nên làm: {k[9]}")


def reading(spread_key: str, picks: list[tuple[str, bool]], question: str = "") -> dict:
    sp = _k()["tarot"]["trai_bai"].get(spread_key)
    if not sp:
        raise ValueError("Kiểu trải bài không hợp lệ")
    if len(picks) != len(sp["vi_tri"]) or len({cid for cid, _ in picks}) != len(picks) or \
            not all(cid in _k()["tarot_la"] for cid, _ in picks):
        raise ValueError("Bộ lá không hợp lệ cho kiểu trải này")
    cards = [card(cid, rev) for cid, rev in picks]
    positions = []
    for pos, c in zip(sp["vi_tri"], cards):
        phrase = c["ngan"]
        khuyen = c["khuyen"][0].lower() + c["khuyen"][1:]
        cau = pos.get(f"mau_{c['sac']}", pos["mau"]).format(y=phrase, khuyen_thuong=khuyen)
        positions.append({
            "vi_tri": pos["de_hieu"], "vi_tri_sach": pos["ten"], "vi_tri_en": pos.get("en"), "y_vi_tri": pos["y"],
            "card": c, "cau": cau,
            "doc": f"{pos['de_hieu']} — {c['ten_vi']}{' (ngược)' if c['nguoc_la'] else ''}. {cau}",
        })
    return {
        "spread": spread_key, "ten": sp["ten"], "cau_hoi": question.strip(),
        "positions": positions,
        "tom_tat": _summary(spread_key, positions, question.strip()),
        "nghieng": _nghieng(spread_key, positions),
        "luu_y": _k()["tarot"]["luu_y"] if _NHAY.search(question) else None,
        "nguoc_giai_thich": _k()["tarot"]["nguoc_giai_thich"] if any(c["nguoc_la"] for c in cards) else None,
        "tong_the": _overview(cards),
        "lap_lai": _recurrence(cards),
        "ghi_chu": sp.get("ghi_chu"),
        "nguon": _k()["tarot"]["nguon"],
    }


def draw(spread_key: str, question: str = "", picks: list[int] | None = None, reversals: bool = True) -> dict:
    sp = _k()["tarot"]["trai_bai"].get(spread_key)
    if not sp:
        raise ValueError("Kiểu trải bài không hợp lệ")
    return reading(spread_key, shuffle_and_pick(len(sp["vi_tri"]), picks, reversals), question)


def ai_payload(r: dict) -> dict:
    """Dữ liệu gọn cho AI: chỉ những gì engine đã rút và luận."""
    return {
        "cau_hoi": r["cau_hoi"] or "(không nêu câu hỏi cụ thể — đọc tổng quát)",
        "kieu_trai": r["ten"],
        "tom_tat_he_thong": r["tom_tat"],
        "cac_la": [{"vi_tri": p["vi_tri"], "y_nghia_vi_tri": p["y_vi_tri"], "cau_he_thong": p["cau"], "la": p["card"]["ten_vi"],
                    "ten_goc": p["card"]["ten"], "chieu": "ngược" if p["card"]["nguoc_la"] else "xuôi",
                    "nghia_hien_dai": p["card"]["nghia"],
                    "loi_khuyen_la": p["card"]["khuyen"]} for p in r["positions"]],
        "nhan_xet_tong_the": r["tong_the"],
        "lap_lai_theo_waite": [f"{x['so_la']} lá {x['bac']} {x['chieu']}: {x['y']}" for x in r["lap_lai"]],
    }
