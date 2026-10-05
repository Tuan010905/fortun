"""Kiểm chứng quá khứ: sinh câu hỏi về các năm đã qua có tín hiệu mạnh trên lá số,
người dùng xác nhận → tính "Độ khớp lá số".

Không hỏi về sinh tử, bệnh nặng. Câu hỏi diễn đạt trung tính, có thể kiểm chứng.
"""
from __future__ import annotations

from .chart import Chart
from .forecast import signals
from .vanhan import luu_nien

QUESTION_TEXT = {
    ("su_nghiep", 1): "công việc/học tập có bước tiến rõ rệt (được ghi nhận, thăng tiến, đỗ đạt, việc mới tốt hơn)",
    ("su_nghiep", -1): "công việc/học tập gặp trục trặc hoặc áp lực lớn, phải thay đổi hướng đi",
    ("tai_chinh", 1): "thu nhập tăng rõ, có khoản tiền đáng kể",
    ("tai_chinh", -1): "hao tài, mất một khoản tiền hoặc chi tiêu lớn ngoài dự tính",
    ("tinh_cam", 1): "chuyện tình cảm khởi sắc (bắt đầu mối quan hệ quan trọng, cưới hỏi, đính ước)",
    ("tinh_cam", -1): "tình cảm trục trặc, chia tay hoặc mâu thuẫn kéo dài",
    ("suc_khoe", -1): "sức khỏe đi xuống, ốm đau hoặc chấn thương phải nghỉ ngơi/điều trị",
    ("suc_khoe", 1): "sức khỏe hồi phục, thể trạng tốt lên",
    ("gia_dinh", 1): "gia đình có tin vui (thêm thành viên, người thân thành đạt)",
    ("gia_dinh", -1): "gia đình có chuyện lo lắng hoặc bất hòa",
    ("quan_he", 1): "đi xa thuận lợi hoặc gặp được người giúp đỡ quan trọng",
    ("quan_he", -1): "gặp rắc rối trong quan hệ bạn bè/đồng nghiệp, hoặc chuyến đi không suôn sẻ",
    ("tai_san", 1): "mua sắm/sửa chữa nhà cửa, có thêm tài sản lớn",
    ("tai_san", -1): "nhà cửa có xáo trộn, tranh chấp hoặc phải chuyển chỗ ở ngoài ý muốn",
    ("tinh_than", -1): "tinh thần nhiều lo âu, căng thẳng kéo dài",
    ("tinh_than", 1): "tinh thần thoải mái, nhiều niềm vui",
    ("ban_than", 1): "bản thân có thay đổi tích cực rõ rệt, tự tin hơn",
    ("ban_than", -1): "bản thân gặp nhiều áp lực, biến động",
    ("di_chuyen", 0): "chuyển chỗ ở, đổi nơi làm việc hoặc đi xa dài ngày",
}

ANSWER_VALUE = {"dung": 1.0, "gan_dung": 0.5, "khong_dung": 0.0}


def build_questions(chart: Chart, current_year: int, max_questions: int = 8) -> list[dict]:
    first = chart.lunar_year + 15  # từ 16 tuổi mụ
    last = current_year - 1
    candidates = []
    for y in range(max(first, last - 30), last + 1):
        ln = luu_nien(chart, y)
        focus = [p for p in (ln["dai_van_pos"], ln["thai_tue_pos"], ln["tieu_van_pos"]) if p is not None]
        for s in signals(chart, ln["stars"], focus):
            key = ("di_chuyen", 0) if s.get("kind") == "di_chuyen" else (s["domain"], s["polarity"])
            if s.get("kind") == "buon" or key not in QUESTION_TEXT:
                continue
            candidates.append({"year": y, "tuoi": ln["tuoi"], "key": key, "signal": s})
    candidates.sort(key=lambda c: -c["signal"]["strength"])
    chosen, used_years, used_keys = [], set(), {}
    for c in candidates:
        if c["year"] in used_years or used_keys.get(c["key"], 0) >= 2:
            continue
        chosen.append(c)
        used_years.add(c["year"])
        used_keys[c["key"]] = used_keys.get(c["key"], 0) + 1
        if len(chosen) >= max_questions:
            break
    chosen.sort(key=lambda c: c["year"])
    out = []
    for i, c in enumerate(chosen):
        s = c["signal"]
        out.append({
            "id": f"q{i + 1}",
            "year": c["year"], "tuoi": c["tuoi"],
            "question": f"Khoảng năm {c['year']} ({c['tuoi']} tuổi mụ), bạn có {QUESTION_TEXT[c['key']]} không?",
            "domain": c["key"][0], "polarity": c["key"][1],
            "basis": f"Năm {c['year']}: sao lưu {', '.join(s['stars'])} tại cung {s['cung']}",
            "positions": [s["pos"]],
        })
    return out


def score_answers(answers: dict[str, str]) -> dict:
    vals = [ANSWER_VALUE[v] for v in answers.values() if v in ANSWER_VALUE]
    if not vals:
        return {"answered": 0, "match": None, "label": "Chưa đủ dữ liệu"}
    match = round(100 * sum(vals) / len(vals))
    if len(vals) < 4:
        label = "Cần trả lời thêm để đánh giá"
    elif match >= 70:
        label = "Lá số khớp cao — giờ sinh nhiều khả năng chính xác"
    elif match >= 45:
        label = "Khớp trung bình — nên kiểm tra lại giờ sinh"
    else:
        label = "Khớp thấp — giờ sinh có thể chưa đúng, hãy thử công cụ định giờ sinh"
    return {"answered": len(vals), "match": match, "label": label}


# ---------------- Định giờ sinh bằng sự kiện đời ----------------
EVENT_KINDS = {
    "cuoi_hoi": ("tinh_cam", 1, "Cưới hỏi / bắt đầu mối quan hệ quan trọng"),
    "chia_tay": ("tinh_cam", -1, "Chia tay / đổ vỡ tình cảm"),
    "thang_tien": ("su_nghiep", 1, "Thăng tiến / đỗ đạt / việc mới tốt"),
    "mat_viec": ("su_nghiep", -1, "Mất việc / thất bại trong công việc, học tập"),
    "duoc_tien": ("tai_chinh", 1, "Có khoản tiền lớn"),
    "mat_tien": ("tai_chinh", -1, "Mất tiền / hao tài lớn"),
    "om_dau": ("suc_khoe", -1, "Ốm đau / tai nạn / phẫu thuật"),
    "chuyen_nha": ("di_chuyen", 0, "Chuyển nhà / đi xa dài ngày / định cư"),
    "mua_nha": ("tai_san", 1, "Mua nhà / tài sản lớn"),
    "sinh_con": ("gia_dinh", 1, "Sinh con / gia đình có thêm thành viên"),
}


def _event_hit(chart: Chart, year: int, kind: str) -> float:
    dom, pol, _ = EVENT_KINDS[kind]
    ln = luu_nien(chart, year)
    focus = [p for p in (ln["dai_van_pos"], ln["thai_tue_pos"], ln["tieu_van_pos"]) if p is not None]
    best = 0.0
    for s in signals(chart, ln["stars"], focus):
        if dom == "di_chuyen":
            if s.get("kind") == "di_chuyen":
                best = max(best, s["strength"])
        elif s["domain"] == dom and s["polarity"] == pol:
            best = max(best, s["strength"])
    return best


def rectify(base_input, events: list[dict], candidate_hours: list[int] | None = None) -> list[dict]:
    """events: [{"year": 2015, "kind": "cuoi_hoi"}, ...]. Trả về giờ sinh xếp hạng theo độ khớp."""
    from dataclasses import replace

    from .constants import CHI, GIO_KHUNG
    hours = candidate_hours if candidate_hours is not None else list(range(12))
    results = []
    for h in hours:
        inp = replace(base_input, hour=0 if h == 0 else h * 2, minute=0, late_ty_next_day=False)
        ch = Chart(inp)
        hits = [_event_hit(ch, e["year"], e["kind"]) for e in events]
        matched = sum(1 for x in hits if x > 0)
        raw = sum(min(x, 3) for x in hits)
        results.append({"hour_chi": h, "label": f"Giờ {CHI[h]} ({GIO_KHUNG[h]})", "matched": matched,
                        "total": len(events), "raw": round(raw, 2),
                        "menh": CHI[ch.menh], "cuc": ch.cuc_ten})
    best = max((r["raw"] for r in results), default=0) or 1
    for r in results:
        r["percent"] = round(100 * r["raw"] / best) if best else 0
    return sorted(results, key=lambda r: (-r["matched"], -r["raw"]))
