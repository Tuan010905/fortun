"""Luận giải từ kho kiến thức (không cần AI). Mỗi nhận định đều kèm căn cứ và độ chắc chắn."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .analysis import DOMAIN_OF_CUNG, DOMAINS, Analyzer
from .chart import Chart
from .constants import CHI

KB_DIR = Path(__file__).parent / "knowledge"


@lru_cache
def kb() -> dict:
    goi = KB_DIR / "kb.pickle"
    if goi.exists():        # bản trình duyệt: gói do chính scripts/dung_ban_tinh.py tạo, khỏi phải tải và chạy YAML
        import pickle
        return pickle.loads(goi.read_bytes())
    import yaml
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)   # bản C nhanh hơn khoảng 10 lần, cùng mức an toàn
    data = {}
    for f in KB_DIR.glob("*.yaml"):
        data[f.stem] = yaml.load(f.read_text(encoding="utf-8"), Loader=loader)
    return data


def _confidence(evidence: list[dict]) -> tuple[str, int]:
    bal = sum(e["polarity"] * e["weight"] for e in evidence)
    support = sum(e["weight"] for e in evidence if e["polarity"] != 0)
    if support >= 4 and abs(bal) >= 2.5:
        return "Mạnh", 3
    if support >= 2 and abs(bal) >= 1:
        return "Trung bình", 2
    return "Nhẹ", 1


def palace_reading(chart: Chart, pa: dict) -> dict:
    k = kb()
    ct = k["chinh_tinh"]
    cp = k["cung_phu_tinh"]
    cung = pa["name"]
    dom = DOMAIN_OF_CUNG[cung]
    statements = []

    for ms in pa["main_stars"]:
        info = ct.get(ms["name"])
        if not info:
            continue
        good = ms["bright"] in ("M", "V", "Đ")
        bad = ms["bright"] == "H"
        basis = [e for e in pa["evidence"] if ms["name"] in e["stars"]]
        text = info.get(dom) or info["ban_chat"]
        if pa["borrowed"]:
            text = f"(Mượn sao cung đối) {text}"
        statements.append({
            "title": f"{ms['name']}{' — ' + {'M': 'Miếu', 'V': 'Vượng', 'Đ': 'Đắc', 'B': 'Bình', 'H': 'Hãm'}[ms['bright']] if ms['bright'] else ''}",
            "text": text,
            "nuance": info["tot"] if good else (info["xau"] if bad else info["ban_chat"]),
            "polarity": 1 if good else (-1 if bad else 0),
            "basis": basis or [{"text": f"{ms['name']} tọa thủ cung {cung}", "stars": [ms["name"]],
                                "positions": [ms["pos"]], "polarity": 0, "weight": 1}],
        })

    for hoa, tpl in cp["tu_hoa_cung"].items():
        hits = [e for e in pa["evidence"] if hoa in e["stars"] and "tọa thủ" in e["text"]]
        if hits:
            statements.append({"title": hoa, "text": tpl.format(cung=cung), "nuance": "",
                               "polarity": -1 if hoa == "Hóa Kỵ" else 1, "basis": hits})

    other = [e for e in pa["evidence"] if not any(e is b for s in statements for b in s["basis"])]
    for e in other:
        if e["polarity"] == 0 and "Vô Chính Diệu" not in e["text"] and "Tuần" not in e["text"] \
                and "Triệt" not in e["text"] and "Thiên Mã" not in e["text"]:
            continue
        desc = "; ".join(cp["phu_tinh"][s] for s in e["stars"] if s in cp["phu_tinh"])
        statements.append({"title": e["text"].split(" — ")[0], "text": desc or e["text"],
                           "nuance": e["text"], "polarity": e["polarity"], "basis": [e]})

    conf_label, conf = _confidence(pa["evidence"])
    tone = sum(e["polarity"] * e["weight"] for e in pa["evidence"])
    if pa["score"] >= 62:
        summary = f"Cung {cung} khá vượng: đây là thế mạnh của lá số."
    elif pa["score"] >= 48:
        summary = f"Cung {cung} ở mức trung bình, tốt xấu đan xen — kết quả phụ thuộc nhiều vào nỗ lực."
    else:
        summary = f"Cung {cung} có nhiều thử thách — cần chủ động và cẩn trọng ở lĩnh vực này."
    return {
        "cung": cung, "pos": pa["pos"], "chi": CHI[pa["pos"]], "domain": dom, "domain_label": DOMAINS[dom],
        "about": cp["cung"][cung]["chu"],
        "score": pa["score"], "summary": summary, "confidence": conf_label, "confidence_level": conf,
        "tone": round(tone, 1),
        "statements": statements, "patterns": pa.get("patterns", []),
    }


def overview(chart: Chart, palaces: list[dict]) -> dict:
    info = chart.info()
    menh = palaces[0]
    strengths = sorted(palaces, key=lambda p: -p["score"])[:3]
    weaknesses = sorted(palaces, key=lambda p: p["score"])[:2]
    lines = [
        f"{info['am_duong']}, bản mệnh {info['ban_menh']['ten']}, {info['cuc']['ten']} — {info['menh_cuc']}; {info['am_duong_ly']}.",
        f"Mệnh an tại {CHI[chart.menh]}, Thân cư {info['than_cu']}. Mệnh chủ {info['menh_chu']}, Thân chủ {info['than_chu']}.",
    ]
    stars = ", ".join(f"{m['name']}" for m in menh["main_stars"]) or "không có chính tinh"
    lines.append(f"Cung Mệnh có {stars}{' (mượn từ cung đối diện)' if menh['borrowed'] else ''}.")
    if menh.get("patterns"):
        if chart.menh in chart.triet:
            lines.append("Mệnh có Triệt, nên theo sách các cách cục dưới đây từ ngoài 30 tuổi mới rõ.")
        if chart.menh in chart.tuan:
            lines.append("Mệnh có Tuần, nên các cách cục dưới đây dù tốt hay xấu đều nhẹ bớt.")
    return {
        "lines": lines,
        "strengths": [{"cung": p["name"], "score": p["score"]} for p in strengths],
        "weaknesses": [{"cung": p["name"], "score": p["score"]} for p in weaknesses],
        "patterns": menh.get("patterns", []),
        "disclaimer": kb()["cung_phu_tinh"]["disclaimer"],
    }


def full_reading(chart: Chart) -> dict:
    a = Analyzer(chart)
    palaces = a.all_palaces()
    return {
        "overview": overview(chart, palaces),
        "palaces": [palace_reading(chart, p) for p in palaces],
        "domains": a.domain_scores(),
        "analysis": palaces,
    }
