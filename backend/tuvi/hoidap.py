"""«Hỏi AI» đúng trọng tâm: nhận diện chủ đề câu hỏi → chọn đúng căn cứ trên lá số → nhận định sơ bộ bằng điểm số
→ AI chỉ diễn đạt lại → tự kiểm câu trả lời (sao nào không có trong lá số thì cảnh báo).

Cách chọn cung: cung chủ của việc + tam phương tứ chính (knowledge/hoi_dap.yaml).
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta

from .analysis import Analyzer, tam_phuong
from .chart import Chart
from .combos import Context, key_years
from .forecast import month_forecast, year_forecast
from .interpret import kb
from .narrative import Narrator, detailed_reading
from .stars import STAR_INFO


def _cfg() -> dict:
    return kb()["hoi_dap"]


def plain(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " " + re.sub(r"[^a-z0-9]+", " ", s.lower()).strip() + " "


def _hits(text: str, words: list[str]) -> int:
    """Điểm khớp: mỗi cụm khớp nguyên từ được tính bằng số chữ của cụm (cụm dài đáng tin hơn)."""
    return sum(len(w.split()) for w in words if f" {w} " in text)


def detect(message: str, previous: str = "") -> dict:
    cfg = _cfg()
    t = plain(message)
    scores = {k: _hits(t, v["tu_khoa"]) for k, v in cfg["chu_de"].items()}
    if not any(scores.values()) and previous:          # câu hỏi tiếp nối ("còn tháng nào?") → dùng chủ đề câu trước
        tp = plain(previous)
        scores = {k: _hits(tp, v["tu_khoa"]) for k, v in cfg["chu_de"].items()}
    best = max(scores.values())
    topics = [k for k, v in sorted(scores.items(), key=lambda kv: -kv[1]) if v and v >= best * 0.5][:2]
    he_khac = [k for k, ws in cfg["he_khac"].items() if _hits(t, ws)]
    return {"topics": topics, "thoi_diem": bool(_hits(t, cfg["thoi_diem"])), "he_khac": he_khac,
            "quyet_dinh": bool(_hits(t, cfg["quyet_dinh"])), "tong_quat": not topics and not he_khac}


# ---------------- gói căn cứ ----------------
def _stars_of(chart: Chart, pos: int) -> list[str]:
    out = []
    for s in chart.palaces[pos].to_dict()["stars"]:
        label = s["name"]
        if s.get("bright"):
            label += f" ({s['bright']})"
        if s.get("hoa"):
            label += f" hóa {s['hoa'].replace('Hóa ', '')}"
        out.append(label)
    return out


def _palace_texts(det: dict, cung: str, full: bool) -> list[str]:
    pal = next((p for p in det["palaces"] if p["cung"] == cung), None)
    if not pal:
        return []
    out = []
    for sec in pal["sections"]:
        if not full and sec["key"] != "tong_quan":
            continue
        out += [p["text"] for p in sec["paragraphs"]]
    return out


_COUPLE_ONLY = ("chia tay", "vợ chồng", "bạn đời", "gia đình đôi bên", "người ấy")


def _fits(text: str, ctx: Context | None) -> bool:
    """Bỏ gợi ý chỉ dành cho người đang có đôi khi người hỏi độc thân (và ngược lại không cần lọc)."""
    if ctx and ctx.hon_nhan in ("doc_than", "ly_hon"):
        return not any(w in text.lower() for w in _COUPLE_ONLY)
    return True


def _months(chart: Chart, year: int, today: date, domains: list[str], cungs: list[str],
            ctx: Context | None = None) -> list[dict]:
    """12 tháng âm lịch sắp tới, chấm theo đúng lĩnh vực được hỏi."""
    rows = []
    for y in (year, year + 1):
        try:
            cc = year_forecast(chart, y)["can_chi"]
            rows += [{**m, "nam_am": f"{cc} {y}"} for m in month_forecast(chart, y)]
        except (StopIteration, ValueError):
            pass
    rows = [m for m in rows if date.fromisoformat(m["solar_start"]) >= today - timedelta(days=29)][:12]
    out = []
    for m in rows:
        sig = [s for s in m["signals"] if s["domain"] in domains]
        pts = sum(s["polarity"] * s["strength"] for s in sig)
        if m["cung"] in cungs:                      # lưu nguyệt đóng ngay cung được hỏi
            pts += (m["score"] - 50) / 10
        acts = m["actions"]
        out.append({
            "thang": f"{m['label']} âm lịch năm {m['nam_am']} (tháng {m['can_chi']})", "tu_ngay": date.fromisoformat(m["solar_start"]).strftime("%d/%m/%Y"),
            "diem_chung": m["score"], "diem_chu_de": round(pts, 1),
            "tin_hieu": [f"{'+' if s['polarity'] > 0 else '−'} {', '.join(s['stars'])} tại {s['cung']}" for s in sig],
            "nen": [a["text"] for a in acts["nen"] if a["domain"] in domains and _fits(a["text"], ctx)],
            "tranh": [a["text"] for a in acts["tranh"] if a["domain"] in domains and _fits(a["text"], ctx)],
        })
    return out


def _label(score: float) -> str:
    return "thuận" if score >= 58 else ("bình" if score >= 45 else "chưa thuận")


def build_pack(chart: Chart, ctx: Context, message: str, year: int, today: date, previous: str = "",
               extra: dict | None = None) -> dict:
    """Gói căn cứ gọn, đúng trọng tâm câu hỏi. extra: dữ liệu hệ thống khác (sao hạn, thần số, bản đồ sao, tarot)."""
    cfg = _cfg()
    d = detect(message, previous)
    topics = d["topics"] or (["ban_than"] if d["tong_quat"] else [])
    det = detailed_reading(chart, year, ctx)
    fc = year_forecast(chart, year)
    an = Analyzer(chart)
    tuoi = year - chart.lunar_year + 1

    pack: dict = {
        "cau_hoi": message,
        "chu_de_nhan_dien": [cfg["chu_de"][t]["ten"] for t in topics] + [f"hệ khác: {h}" for h in d["he_khac"]],
        "nguoi_hoi": {"tuoi_mu": tuoi, "gioi_tinh": "Nam" if chart.is_male else "Nữ",
                      "hoan_canh": ctx.__dict__ if not ctx.empty() else "chưa cung cấp"},
        "nam_dang_xem": f"{year} ({fc['can_chi']}), hôm nay {today.strftime('%d/%m/%Y')}",
    }

    cung_chinh, cung_tp, domains, sao_tot, sao_xau, sao_duyen = [], [], [], set(), set(), set()
    for t in topics:
        tc = cfg["chu_de"][t]
        cung_chinh += [c for c in tc["cung"] if c not in cung_chinh]
        domains += [x for x in tc["linh_vuc"] if x not in domains]
        sao_tot |= set(tc["sao_tot"])
        sao_xau |= set(tc["sao_xau"])
        sao_duyen |= set(tc.get("sao_duyen", []))
    for c in cung_chinh:
        for p in tam_phuong(chart.pos_of_cung(c)):
            name = chart.palaces[p].name
            if name not in cung_chinh and name not in cung_tp:
                cung_tp.append(name)

    if topics:
        pack["cung_chinh"] = [{"cung": c, "diem_goc": an.score(chart.pos_of_cung(c)),
                               "sao": _stars_of(chart, chart.pos_of_cung(c)),
                               "luan_giai": _palace_texts(det, c, full=True)} for c in cung_chinh]
        pack["tam_phuong_tu_chinh"] = [{"cung": c, "diem_goc": an.score(chart.pos_of_cung(c)),
                                        "sao": _stars_of(chart, chart.pos_of_cung(c)),
                                        "tong_quan": _palace_texts(det, c, full=False)[:2]} for c in cung_tp]
        pack["luu_y_chu_de"] = [cfg["chu_de"][t]["luu_y"] for t in topics if cfg["chu_de"][t].get("luu_y")]

    # vận năm, chỉ phần liên quan
    dom_scores = {fc["domains"][x]["label"]: fc["domains"][x]["score"] for x in domains if x in fc["domains"]}
    pack["van_nam"] = {
        "diem_tong": fc["score"], "xep_loai": fc["label"], "diem_linh_vuc_duoc_hoi": dom_scores,
        "dai_van_cung": fc["dai_van_cung"], "thai_tue_cung": fc["thai_tue_cung"], "tieu_van_cung": fc["tieu_van_cung"],
        "tin_hieu": [f"{'tốt' if s['polarity'] > 0 else 'xấu'}: {', '.join(s['stars'])} tại {s['cung']}"
                     for s in fc["signals"] if not domains or s["domain"] in domains],
        "nen": [f"{a['text']} [{a['reason']}]" for a in fc["actions"]["nen"] if not domains or a["domain"] in domains],
        "tranh": [f"{a['text']} [{a['reason']}]" for a in fc["actions"]["tranh"] if not domains or a["domain"] in domains],
        "luan_nam": [p["text"] for p in Narrator(chart).year_story(fc)][:5],
    }
    dv = [x for x in det["dai_van"] if x["current"]]
    nxt = [x for x in det["dai_van"] if x["from"] > tuoi][:1]
    pack["dai_van"] = [{"tuoi": f"{x['from']}–{x['to']}", "nam": f"{x['year_from']}–{x['year_to']}", "cung": x["cung"],
                        "diem": x["score"], "luan": x["text"]} for x in dv + nxt]

    verdict = None
    if topics:
        months = _months(chart, year, today, domains, cung_chinh, ctx)
        pack["12_thang_toi"] = months
        good = sorted([m for m in months if m["diem_chu_de"] > 0], key=lambda m: -m["diem_chu_de"])[:3]
        bad = sorted([m for m in months if m["diem_chu_de"] < 0], key=lambda m: m["diem_chu_de"])[:2]
        ky = key_years(chart, cung_chinh, year, 8, sao_tot, sao_xau, sao_duyen)
        pack["nam_then_chot_8_nam"] = {
            "thuan": [f"{r['year']} ({'; '.join(r['why'][:2])})" for r in ky["good"]],
            "can_than": [f"{r['year']} ({'; '.join(r['why'][:2])})" for r in ky["bad"]],
        }
        dom = round(sum(dom_scores.values()) / len(dom_scores)) if dom_scores else fc["score"]
        dv_score = dv[0]["score"] if dv else None
        goc = round(sum(an.score(chart.pos_of_cung(c)) for c in cung_chinh) / len(cung_chinh))
        if not d["quyet_dinh"]:
            ket_luan = f"ĐÁNH GIÁ (không phải câu hỏi nên/không): vận lĩnh vực này năm {year} ở mức {_label(dom)}"
        elif dom >= 58 and (dv_score or 50) >= 50:
            ket_luan = "NÊN — thời vận năm nay ủng hộ lĩnh vực này"
        elif dom < 45 or (dv_score is not None and dv_score < 45 and dom < 50):
            ket_luan = "CHƯA NÊN VỘI — vận năm chưa thuận; nên chuẩn bị và chờ thời điểm/năm thuận hơn"
        else:
            ket_luan = "CÓ THỂ, NẾU CÓ ĐIỀU KIỆN — vận ở mức bình; chỉ nên làm khi chuẩn bị kỹ và chọn đúng tháng thuận"
        verdict = {
            "ket_luan": ket_luan,
            "can_cu_diem": f"lĩnh vực được hỏi năm {year}: {dom}/100 ({_label(dom)}); "
                           + (f"đại vận hiện tại cung {dv[0]['cung']}: {dv_score}/100 ({_label(dv_score)}); " if dv else "")
                           + f"gốc lá số cung {', '.join(cung_chinh)}: {goc}/100 ({_label(goc)}).",
            "thang_thuan_nhat": [f"{m['thang']} — từ {m['tu_ngay']}" for m in good] or ["không có tháng nổi bật"],
            "thang_nen_tranh": [f"{m['thang']} — từ {m['tu_ngay']}" for m in bad] or ["không có tháng xấu rõ"],
            "nam_thuan_sap_toi": pack["nam_then_chot_8_nam"]["thuan"][:2],
        }
        if d["thoi_diem"]:
            yrs = [r["year"] for r in ky["good"]]
            verdict["tra_loi_thoi_diem"] = (
                (f"Câu hỏi về THỜI ĐIỂM: trả lời bằng NĂM trước — năm thuận nhất cho việc này: "
                 f"{', '.join(map(str, yrs))}" + (f" (năm nay {year} nằm trong số đó)" if year in yrs else
                                                   f" (năm nay {year} KHÔNG nằm trong số đó)")
                 + ". Các tháng trong 12 tháng tới chỉ là lúc thuận để bắt đầu, xúc tiến, chuẩn bị — "
                   "không phải thời điểm hoàn thành việc lớn nếu năm đó không thuận.")
                if yrs else "Trong 8 năm tới không có năm nổi bật cho việc này — trả lời rằng thời điểm phụ thuộc "
                            "sự chủ động của người hỏi, và chỉ ra tháng thuận để xúc tiến.")
        pack["nhan_dinh_so_bo_cua_he_thong"] = verdict

    # hệ khác — chỉ thêm khi liên quan
    extra = extra or {}
    want_sao_han = "sao_han" in d["he_khac"] or any(cfg["chu_de"][t].get("sao_han") for t in topics)
    if want_sao_han and "sao_han_nam_nay" in extra:
        pack["sao_han_dan_gian"] = extra["sao_han_nam_nay"]
    if ("than_so" in d["he_khac"] or d["thoi_diem"] or "ban_than" in topics or "su_nghiep" in topics) \
            and "than_so_hoc" in extra:
        pack["than_so_hoc"] = extra["than_so_hoc"]
    if "ban_do_sao" in extra and extra["ban_do_sao"]:
        bds = extra["ban_do_sao"]
        if "ban_do_sao" in d["he_khac"] or "ban_than" in topics:
            pack["ban_do_sao"] = {k: bds[k] for k in ("bo_ba", "tong_quan") if k in bds}
        elif topics and bds.get("theo_chu_de"):
            want = set()
            for t in topics:
                bc = cfg["chu_de"][t].get("ban_do_sao", {})
                want |= {f"nha:{h}" for h in bc.get("nha", [])} | {f"ht:{p}" for p in bc.get("hanh_tinh", [])}
            pack["ban_do_sao_lien_quan"] = [x["y"] for x in bds["theo_chu_de"] if x["k"] & want][:6]
    if "hom_nay" in d["he_khac"] and extra.get("hom_nay"):
        pack["hom_nay"] = extra["hom_nay"]
    if "tarot" in d["he_khac"] and extra.get("tarot"):
        pack["lan_rut_tarot_gan_nhat"] = extra["tarot"]
    return {"pack": pack, "detect": d, "topics": topics, "verdict": verdict}


# ---------------- tự kiểm câu trả lời ----------------
_ALL_STARS = sorted(STAR_INFO, key=len, reverse=True)
_CUNG = ["Mệnh", "Phụ Mẫu", "Phúc Đức", "Điền Trạch", "Quan Lộc", "Nô Bộc", "Thiên Di", "Tật Ách", "Tài Bạch",
         "Tử Tức", "Phu Thê", "Huynh Đệ"]
_STAR_RE = "|".join(re.escape(n) for n in _ALL_STARS)
_PLACE_RE = re.compile(
    rf"(?P<luu>[Ll]ưu\s+|L\.)?(?P<star>{_STAR_RE})[^.;,\n\[\]]{{0,25}}?\b(?:tại|ở|thủ|cư|đóng|nằm ở|vào|nhập)\s+"
    rf"(?:[Cc]ung\s+)?(?P<cung>{'|'.join(_CUNG)})")


_HAS_RE = re.compile(rf"[Cc]ung\s+(?P<cung>{'|'.join(_CUNG)})\s+(?:có|gặp|chứa)\s+(?P<list>[^.;\n]{{0,80}})")


def _allowed_from_pack(pack: dict | None) -> set[tuple[str, str]]:
    """Cặp (sao, cung) xuất hiện trong gói căn cứ — kể cả sao lưu tháng — coi là có căn cứ."""
    if not pack:
        return set()
    import json as _json
    txt = _json.dumps(pack, ensure_ascii=False)
    pairs = set()
    for m in re.finditer(rf"(?P<stars>(?:(?:{_STAR_RE})(?: \(gốc\))?(?:, )?)+) tại (?P<cung>{'|'.join(_CUNG)})", txt):
        for st in re.findall(_STAR_RE, m.group("stars")):
            pairs.add((st, m.group("cung")))
    return pairs


def check_answer(text: str, chart: Chart, year: int, pack: dict | None = None) -> str | None:
    """Đối chiếu «sao X tại/ở/vào cung Y» và «cung Y có sao X» với vị trí thật (gốc, lưu năm, hoặc có trong gói căn cứ).
    Trả về câu cảnh báo hoặc None."""
    natal: dict[str, set] = {}
    for p in chart.palaces:
        for st in p.stars:
            natal.setdefault(st.name, set()).add(p.name)
            if getattr(st, "hoa", None):
                natal.setdefault(st.hoa, set()).add(p.name)
    luu: dict[str, set] = {}
    for st in year_forecast(chart, year)["luu_stars"]:
        luu.setdefault(st["base"], set()).add(chart.palaces[st["pos"]].name)
    allowed = _allowed_from_pack(pack)
    wrong = []

    def verify(star: str, cung: str, is_luu: bool):
        ok = luu.get(star, set()) if is_luu else natal.get(star, set()) | luu.get(star, set())
        if (star, cung) in allowed or not ok or cung in ok:
            return
        wrong.append(f"«{'lưu ' if is_luu else ''}{star} ở {cung}» — thực tế ở {'; '.join(sorted(ok))}")

    for m in _PLACE_RE.finditer(text):
        verify(m.group("star"), m.group("cung"), bool(m.group("luu")))
    for m in _HAS_RE.finditer(text):
        for st in re.finditer(rf"(?P<luu>[Ll]ưu\s+)?(?P<star>{_STAR_RE})", m.group("list")):
            verify(st.group("star"), m.group("cung"), bool(st.group("luu")))
    if not wrong:
        return None
    return ("\n\n> ⚠️ **Hệ thống tự kiểm:** câu trả lời có chỗ đặt sao sai cung: " + "; ".join(dict.fromkeys(wrong))
            + ". Phần luận dựa trên những chỗ này không có căn cứ — hãy bỏ qua.")
