"""Hoàn cảnh người dùng và luật tổ hợp sâu (knowledge/to_hop_sau.yaml)."""
from __future__ import annotations

from dataclasses import dataclass, field

from .analysis import Analyzer
from .chart import Chart
from .constants import m12
from .interpret import kb
from .stars import CHINH_TINH
from .vanhan import luu_nien

GOOD = {"M", "V", "Đ"}
BRIGHT_SHORT = {"M": "miếu", "V": "vượng", "Đ": "đắc địa", "B": "bình hòa", "H": "hãm"}

HON_NHAN = {"doc_than": "Độc thân", "dang_yeu": "Đang yêu", "da_ket_hon": "Đã kết hôn", "ly_hon": "Đã ly hôn / ly thân"}
CONG_VIEC = {"hoc_sinh": "Đang đi học", "nhan_vien": "Làm công / nhân viên", "quan_ly": "Quản lý",
             "kinh_doanh": "Kinh doanh / chủ doanh nghiệp", "tu_do": "Làm tự do", "chua_di_lam": "Chưa đi làm / tìm việc",
             "nghi_huu": "Đã nghỉ hưu"}
CON_CAI = {"chua_co": "Chưa có con", "co_con": "Đã có con"}
QUAN_TAM = {"su_nghiep": "Sự nghiệp", "tai_chinh": "Tiền bạc", "tinh_cam": "Tình cảm", "suc_khoe": "Sức khỏe",
            "gia_dinh": "Gia đình, con cái", "hoc_tap": "Học tập, thi cử", "nha_cua": "Nhà cửa", "xuat_ngoai": "Đi xa, xuất ngoại"}
# bối cảnh dùng chung lời luận khi luật không viết riêng
FALLBACK = {"quan_ly": "nhan_vien", "tu_do": "kinh_doanh", "ly_hon": "doc_than"}


@dataclass
class Context:
    hon_nhan: str | None = None
    cong_viec: str | None = None
    con_cai: str | None = None
    quan_tam: list[str] = field(default_factory=list)
    muc_tieu: str = ""

    @classmethod
    def from_dict(cls, d: dict | None) -> "Context":
        d = d or {}
        return cls(hon_nhan=d.get("hon_nhan") if d.get("hon_nhan") in HON_NHAN else None,
                   cong_viec=d.get("cong_viec") if d.get("cong_viec") in CONG_VIEC else None,
                   con_cai=d.get("con_cai") if d.get("con_cai") in CON_CAI else None,
                   quan_tam=[q for q in (d.get("quan_tam") or []) if q in QUAN_TAM][:4],
                   muc_tieu=(d.get("muc_tieu") or "")[:200])

    def empty(self) -> bool:
        return not (self.hon_nhan or self.cong_viec or self.con_cai or self.quan_tam)

    def value(self, key: str) -> str | None:
        return getattr(self, key, None)


def _join(items):
    items = [i for i in items if i]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " và " + items[-1] if items else ""


class ComboEngine:
    def __init__(self, chart: Chart, ctx: Context):
        self.c = chart
        self.a = Analyzer(chart)
        self.ctx = ctx
        self.rules = kb().get("to_hop_sau", [])

    def _tp(self, pos):
        return [m12(pos), m12(pos + 4), m12(pos + 8), m12(pos + 6)]

    def _in_tp(self, pos, star):
        return any(self.a.has(p, star) for p in self._tp(pos))

    def _match(self, r: dict, pos: int) -> list[str] | None:
        """Trả về danh sách 'sự kiện' làm căn cứ nếu luật khớp, ngược lại None."""
        a, c = self.a, self.c
        facts = []
        names = a.names(pos)
        mains = [s for s in names if s in CHINH_TINH]
        src = pos
        if not mains:
            src = m12(pos + 6)
            mains = [s for s in a.names(src) if s in CHINH_TINH]
        if r.get("vcd") and any(s in CHINH_TINH for s in names):
            return None
        if r.get("vcd"):
            facts.append("không có chính tinh")
        if "gioi" in r and r["gioi"] != ("nam" if c.is_male else "nu"):
            return None
        cand = [s for s in mains if s in r["chinh"]] if "chinh" in r else mains
        if "chinh" in r and not cand:
            return None
        if "sang" in r:
            want = GOOD if r["sang"] == "tot" else {"H"}
            cand = [s for s in cand if a.bright(src, s) in want]
            if not cand:
                return None
        if "chinh" in r or "sang" in r:
            facts.append(_join([f"{s} {BRIGHT_SHORT.get(a.bright(src, s), '')}".strip() for s in cand])
                         + (" (mượn cung đối)" if src != pos else ""))
        for spec in r.get("sao_hoa", []):
            star, hoa = spec.split(":")
            st = c.palaces[pos].get(star)
            if not st or st.hoa != hoa:
                return None
            facts.append(f"{star} hóa {hoa.split()[1]}")
        co = [s for s in r.get("co", []) if s != "__THAN__"]
        if "__THAN__" in r.get("co", []):
            if not c.palaces[pos].is_than:
                return None
            facts.append("Thân cùng cung")
        if co:
            if not all(s in names for s in co):
                return None
            facts.append(_join(co))
        if "co_bat_ky" in r:
            hit = [s for s in r["co_bat_ky"] if s in names]
            if not hit:
                return None
            facts.append(_join(hit))
        if "chieu" in r:
            if not all(self._in_tp(pos, s) for s in r["chieu"]):
                return None
            facts.append(f"{_join(r['chieu'])} hội chiếu")
        if "chieu_bat_ky" in r:
            hit = [s for s in r["chieu_bat_ky"] if self._in_tp(pos, s)]
            if not hit:
                return None
            if not any(h in " ".join(facts) for h in hit):
                facts.append(f"{_join(hit)} trong tam phương")
        if "it_nhat" in r:
            n, lst = r["it_nhat"]
            hit = [s for s in lst if self._in_tp(pos, s)]
            if len(hit) < n:
                return None
            facts.append(f"{_join(hit)} hội về")
        if "khong" in r and any(self._in_tp(pos, s) for s in r["khong"]):
            return None
        if r.get("tuan_triet"):
            tt = [x for x in ("Tuần", "Triệt") if x in names]
            if not tt:
                return None
            facts.append(f"{_join(tt)} án ngữ")
        return facts

    def palace(self, pos: int, cung: str, limit: int = 6) -> list[dict]:
        out, matched = [], set()
        for r in self.rules:
            if cung not in r["cung"] or r.get("tuan_triet"):     # Tuần, Triệt: «Chốt lại» đã nói một câu duy nhất
                continue
            facts = self._match(r, pos)
            if facts is None:
                continue
            matched.add(r["id"])
            co = ("" if facts[0].startswith("không") else "có ") + facts[0] + "".join(f", thêm {f}" for f in facts[1:]) if facts else "như vậy"
            text = f"Vì cung {cung} {co}, nên {r['luan'].rstrip('.')}."
            extra = []
            for key, variants in (r.get("boi_canh") or {}).items():
                if key == "gioi":
                    v = "nam" if self.c.is_male else "nu"
                else:
                    v = self.ctx.value(key)
                if v and (v in variants or FALLBACK.get(v) in variants):
                    extra.append(variants.get(v) or variants[FALLBACK[v]])
            if extra:
                text += " " + " ".join(extra)
            out.append({"id": r["id"], "skip": r.get("bo_qua_neu", []), "muc_do": r.get("muc_do", 1),
                        "p": {"text": text, "tone": r.get("tone", 0), "src": r["id"],
                              "basis": {"positions": self._tp(pos)[:1], "stars": []}}})
        out = [x for x in out if not set(x["skip"]) & matched]
        out.sort(key=lambda x: -x["muc_do"])
        return [x["p"] for x in out[:limit]]


# ---------------- Năm then chốt theo bối cảnh ----------------
def key_years(chart: Chart, cung_names: list[str], start: int, n: int,
              good: set[str], bad: set[str], natal_good: set[str] = frozenset()) -> dict:
    targets = {chart.pos_of_cung(x): x for x in cung_names}
    res = []
    for y in range(start, start + n):
        ln = luu_nien(chart, y)
        pts, why, why_bad = 0, [], []
        for s in ln["stars"]:
            if s["pos"] in targets:
                if s["base"] in good:
                    pts += 2 if s["base"].startswith("Hóa") else 1
                    why.append(f"lưu {s.get('target') + ' hóa ' + s['base'].split()[1] if s.get('target') else s['base']}"
                               f" vào {targets[s['pos']]}")
                elif s["base"] in bad:
                    pts -= 2 if s["base"] == "Hóa Kỵ" else 1
                    why_bad.append(f"lưu {s.get('target') + ' hóa Kỵ' if s['base'] == 'Hóa Kỵ' else s['base']}"
                               f" vào {targets[s['pos']]}")
        for p in (ln["thai_tue_pos"], ln["tieu_van_pos"]):
            if p in targets:
                pts += 1
                why.append(f"{'Thái Tuế' if p == ln['thai_tue_pos'] else 'tiểu vận'} đóng tại {targets[p]}")
            natal = [st.name for st in chart.palaces[p].stars if st.name in natal_good]
            if natal:
                pts += 2
                why.append(f"{'Thái Tuế' if p == ln['thai_tue_pos'] else 'tiểu vận'} gặp {_join(natal)}")
        res.append({"year": y, "points": pts, "why": list(dict.fromkeys(why)), "why_bad": list(dict.fromkeys(why_bad))})
    good_years = sorted([r for r in res if r["points"] >= 2], key=lambda r: -r["points"])[:3]
    bad_years = sorted([{**r, "why": r["why_bad"]} for r in res if r["points"] <= -2], key=lambda r: r["points"])[:2]
    return {"good": sorted(good_years, key=lambda r: r["year"]), "bad": sorted(bad_years, key=lambda r: r["year"])}
