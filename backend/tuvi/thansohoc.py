"""Thần số học Pythagoras theo David A. Phillips (hệ chính) + vài chỉ số của trường phái Decoz (phần phụ).

Quy tắc và nguồn: knowledge/than_so_hoc.yaml. Mọi phép tính dùng ngày sinh DƯƠNG LỊCH.
"""
from __future__ import annotations

import unicodedata
from datetime import date

from .interpret import kb

LETTER = {c: (i % 9) + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}  # A J S = 1 … I R = 9
VOWELS = set("AEIOU")
GRID = [[3, 6, 9], [2, 5, 8], [1, 4, 7]]  # hàng trên → dưới: Trí tuệ, Tâm hồn, Thể chất
PLANE_OF = {n: p for p, ns in (("tri_tue", (3, 6, 9)), ("tam_hon", (2, 5, 8)), ("the_chat", (1, 4, 7)))
            for n in ns}


def plane_of(n: int) -> str:
    """Mặt phẳng của một số chủ đạo/số tên: 10 thuộc Thể chất, 11 thuộc Tâm hồn, 22/4 thuộc Thể chất (theo Phillips)."""
    return {10: "the_chat", 11: "tam_hon", 22: "the_chat"}.get(n) or PLANE_OF[single(n)]


def _d() -> dict:
    return kb()["than_so_hoc"]


def dsum(n: int) -> int:
    return sum(int(c) for c in str(abs(n)))


def single(n: int) -> int:
    while n > 9:
        n = dsum(n)
    return n


def reduce_pythagoras(n: int, keep22: bool = True) -> int:
    """Rút gọn kiểu Phillips: dừng ở 2–11 (giữ 10 và 11), giữ 22 nếu keep22."""
    while n > 11 and not (keep22 and n == 22):
        n = dsum(n)
    return n


def label(n: int) -> str:
    return "22/4" if n == 22 else str(n)


def _date_digits(d: date) -> list[int]:
    return [int(c) for c in f"{d.day}{d.month}{d.year}"]


# ---------------- Ngày sinh ----------------
def ruling_number(d: date) -> tuple[int, int]:
    """(tổng các chữ số, số chủ đạo). Không có số chủ đạo 1: tổng 19/28/37/46 → 10."""
    total = sum(_date_digits(d))
    return total, reduce_pythagoras(total)


def day_number(day: int) -> int:
    return 1 if day == 1 else reduce_pythagoras(day)


def chart_counts(digits: list[int]) -> dict[int, int]:
    return {n: digits.count(n) for n in range(1, 10)}


def arrows(counts: dict[int, int]) -> list[dict]:
    out = []
    for a in _d()["mui_ten"]:
        so = a["so"]
        if all(counts[n] for n in so):
            out.append({"loai": "manh", "so": so, **a["manh"]})
        elif not any(counts[n] for n in so) and a["trong"]:
            out.append({"loai": "trong", "so": so, **a["trong"]})
    return out


def isolated(counts: dict[int, int]) -> list[dict]:
    return [{"so": n, "y": v["y"]} for n, v in _d()["co_lap"].items()
            if counts[n] and not any(counts[x] for x in v["can"])]


def pyramid(d: date, ruling: int) -> list[dict]:
    m, dd, y = single(d.month), single(d.day), single(dsum(d.year))
    p1, p2 = single(m + dd), single(dd + y)

    def keep(s: int) -> int:
        return s if s in (10, 11) else single(s)

    p3, p4 = keep(p1 + p2), keep(m + y)
    start = 36 - (4 if ruling == 22 else ruling)  # 11 → 25, 10 → 26, 22/4 → 32 (khoảng 25–34 theo sách)
    peaks = []
    for i, (p, base) in enumerate(((p1, "tháng + ngày"), (p2, "ngày + năm"), (p3, "đỉnh 1 + đỉnh 2"),
                                   (p4, "tháng + năm"))):
        age = start + 9 * i
        peaks.append({"thu": i + 1, "so": p, "tuoi": age, "nam": d.year + age, "cach_tinh": base,
                      "y": _d()["dinh_cao"]["8_chan" if ruling % 2 == 0 else "8_le"] if p == 8 else _d()["dinh_cao"][p]})
    return peaks


def personal_year(d: date, year: int) -> int:
    return single(single(dsum(year)) + dsum(d.day) + dsum(d.month))


def personal_month(d: date, year: int, month: int) -> int:
    return single(personal_year(d, year) + month)


def personal_day(d: date, on: date) -> int:
    return single(personal_month(d, on.year, on.month) + dsum(on.day))


# ---------------- Tên ----------------
def normalize_name(name: str) -> list[str]:
    s = name.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    words = ["".join(c for c in w.upper() if "A" <= c <= "Z") for w in s.split()]
    return [w for w in words if w]


def _split(word: str) -> tuple[list[int], list[int]]:
    """Nguyên âm / phụ âm của một từ. Y là phụ âm, trừ khi từ không có A E I O U (My, Ly, Vy…)."""
    y_vowel = not any(c in VOWELS for c in word)
    vow, con = [], []
    for c in word:
        (vow if c in VOWELS or (c == "Y" and y_vowel) else con).append(LETTER[c])
    return vow, con


def name_numbers(name: str) -> dict | None:
    words = normalize_name(name)
    if not words:
        return None
    vow, con = [], []
    for w in words:
        v, c = _split(w)
        vow += v
        con += c
    sv, sc = sum(vow), sum(con)
    return {
        "chu": " ".join(words),
        "linh_hon": {"tong": sv, "so": reduce_pythagoras(sv)},
        "bieu_dat": {"tong": sc, "so": reduce_pythagoras(sc)},
        "ten": {"tong": sv + sc, "so": reduce_pythagoras(sv + sc)},
        "counts": chart_counts(vow + con),
    }


# ---------------- Trường phái Decoz ----------------
def _reduce_master(n: int) -> tuple[int, list[int]]:
    chain = [n]
    while n > 9 and n not in (11, 22, 33):
        n = dsum(n)
        chain.append(n)
    return n, chain


def decoz(d: date) -> dict:
    m, mc = _reduce_master(d.month)
    dd, dc = _reduce_master(d.day)
    y, yc = _reduce_master(dsum(d.year))
    lp, lc = _reduce_master(m + dd + y)
    debts = sorted({x for x in dc + lc if x in (13, 14, 16, 19)})
    m1, d1, y1 = single(d.month), single(d.day), single(dsum(d.year))
    c1, c2 = abs(m1 - d1), abs(d1 - y1)
    end1 = 36 - single(lp)
    ch = [(c1, f"0–{end1} tuổi"), (c2, f"{end1 + 1}–{end1 + 9} tuổi"),
          (abs(c1 - c2), "thử thách chính, suốt đời"), (abs(m1 - y1), f"từ {end1 + 19} tuổi")]
    att = reduce_pythagoras(dsum(d.day) + dsum(d.month))
    data = _d()
    return {
        "duong_doi": lp, "cach_tinh": f"{m} + {dd} + {y} = {m + dd + y}" + (f" → {lp}" if lp != m + dd + y else ""),
        "no_nghiep": [{"so": x, "y": data["no_nghiep"][x]} for x in debts],
        "thu_thach": [{"thu": i + 1, "so": s, "giai_doan": g, "y": data["thu_thach"][s]} for i, (s, g) in enumerate(ch)],
        "thai_do": {"so": att, "y": data["bieu_dat"].get(att, "")},
    }


# ---------------- Báo cáo ----------------
def _bieu_do(counts: dict[int, int]) -> list[dict]:
    d = _d()["bieu_do"]
    out = []
    for n in range(1, 10):
        c = counts[n]
        k = "3_tram" if n == 1 and c == 3 and not (counts[2] or counts[5] or counts[8]) else min(c, 4)
        out.append({"so": n, "lan": c, "chu_de": d[n]["y"], "y": d[n][k]})
    return out


def _planes(counts: dict[int, int]) -> list[dict]:
    mp = _d()["mat_phang"]
    out = [{"key": k, "ten": v["ten"], "y": v["y"], "so_luong": sum(counts[n] for n in v["so"])} for k, v in mp.items()]
    strong = max(out, key=lambda x: x["so_luong"])
    for p in out:
        p["manh_nhat"] = p is strong and p["so_luong"] > 0
    return out


def _meaning(table: dict, n: int, kind: str) -> str:
    """Ý nghĩa số tên; tên không có nguyên âm / phụ âm nào thì số bằng 0 — không luận."""
    if not n:
        return f"Tên không có {kind} nên không tính được số này."
    return table.get(n) or table[single(n)]


def report(name: str, d: date, year: int, today: date | None = None) -> dict:
    data = _d()
    total, rn = ruling_number(d)
    digits = _date_digits(d)
    counts = chart_counts(digits)
    dn = day_number(d.day)
    names = name_numbers(name)
    given = name_numbers(normalize_name(name)[-1]) if names else None
    py = personal_year(d, year)
    res = {
        "ngay_sinh": d.isoformat(),
        "so_chu_dao": {"so": rn, "label": label(rn), "tong": total,
                       "cach_tinh": " + ".join(map(str, digits)) + f" = {total}" + (f" → {label(rn)}" if total != rn else ""),
                       **data["so_chu_dao"][rn],
                       "mat_phang_ten": data["mat_phang"][data["so_chu_dao"][rn]["mat_phang"]]["ten"]},
        "so_ngay_sinh": {"so": dn, "label": label(dn), "y": data["ngay_sinh"][dn],
                         "trung_chu_dao": dn == rn},
        "bieu_do": {"luoi": [[{"so": n, "lan": counts[n]} for n in row] for row in GRID],
                    "so": _bieu_do(counts), "mat_phang": _planes(counts)},
        "mui_ten": arrows(counts),
        "co_lap": isolated(counts),
        "kim_tu_thap": pyramid(d, rn),
        "nam_ca_nhan": {"nam": year, "so": py, **data["nam_ca_nhan"][py],
                        "thang": [{"thang": m, "so": personal_month(d, year, m), "y": data["thang_ca_nhan"][personal_month(d, year, m)]} for m in range(1, 13)],
                        "chu_ky": [{"nam": y, "so": personal_year(d, y)} for y in range(year - 1, year + 8)]},
        "decoz": decoz(d),
        "nguon": data["nguon"],
    }
    if not res["mui_ten"]:
        res["khong_mui_ten"] = data["khong_mui_ten"]
    if today:
        res["ngay_ca_nhan"] = {"ngay": today.isoformat(), "so": personal_day(d, today)}
    if names:
        nb = names
        tn = nb["ten"]["so"]
        if tn == rn:
            rel = data["ten_vs_chu_dao"]["trung"]
        elif plane_of(tn) == plane_of(rn):
            rel = data["ten_vs_chu_dao"]["cung_mat_phang"]
        else:
            rel = data["ten_vs_chu_dao"]["khac_mat_phang"]
        combined = {n: counts[n] + nb["counts"][n] for n in range(1, 10)}
        res["ten"] = {
            "chu": nb["chu"],
            "linh_hon": {**nb["linh_hon"], "label": label(nb["linh_hon"]["so"]) if nb["linh_hon"]["so"] else "—",
                         "y": _meaning(data["linh_hon"], nb["linh_hon"]["so"], "nguyên âm")},
            "bieu_dat": {**nb["bieu_dat"], "label": label(nb["bieu_dat"]["so"]) if nb["bieu_dat"]["so"] else "—",
                         "y": _meaning(data["bieu_dat"], nb["bieu_dat"]["so"], "phụ âm")},
            "so_ten": {**nb["ten"], "label": label(tn), "quan_he": rel},
            "luoi_ten": [[{"so": n, "lan": nb["counts"][n]} for n in row] for row in GRID],
            "bu_dap": [n for n in range(1, 10) if not counts[n] and nb["counts"][n]],
            "van_thieu": [n for n in range(1, 10) if not combined[n]],
            "mui_ten_tong_hop": [a for a in arrows(combined) if a["loai"] == "manh"
                                 and a["ten"] not in {x["ten"] for x in res["mui_ten"]}],
            "ten_goi": ({"chu": given["chu"], "linh_hon": given["linh_hon"]["so"], "bieu_dat": given["bieu_dat"]["so"],
                         "so_ten": label(given["ten"]["so"])} if given and len(normalize_name(name)) > 1 else None),
        }
    return res


# ---------------- Hợp đôi ----------------
def compatibility(name_a: str, da: date, name_b: str, db: date, year: int) -> dict:
    """Theo Phillips ch.14: so sánh biểu đồ — bổ sung (điểm mạnh người này lấp chỗ trống người kia)
    hay tương đồng (giống nhau). Không chấm điểm hợp/khắc tuyệt đối."""
    ra, rb = ruling_number(da)[1], ruling_number(db)[1]
    ca, cb = chart_counts(_date_digits(da)), chart_counts(_date_digits(db))
    a_fill = [n for n in range(1, 10) if not cb[n] and ca[n]]
    b_fill = [n for n in range(1, 10) if not ca[n] and cb[n]]
    both_missing = [n for n in range(1, 10) if not ca[n] and not cb[n]]
    shared = [n for n in range(1, 10) if ca[n] and cb[n]]
    kind = "bo_sung" if len(a_fill) + len(b_fill) >= len(shared) else "tuong_dong"
    pa, pb = plane_of(ra), plane_of(rb)
    mp = _d()["mat_phang"]
    na = name_a.split()[-1] if name_a.strip() else "Người thứ nhất"   # giữ nguyên dấu tiếng Việt
    nb = name_b.split()[-1] if name_b.strip() else "Người thứ hai"
    pya, pyb = personal_year(da, year), personal_year(db, year)
    bd, nam_y = _d()["bieu_do"], _d()["nam_ca_nhan"]
    co = lambda ds: ", ".join(f"số {n} ({bd[n]['y']})" for n in ds[:3])
    paras = [
        {"text": f"Số chủ đạo {label(ra)} và {label(rb)}: " + (
            f"cùng thuộc mặt phẳng {mp[pa]['ten']} ({mp[pa]['y']}), nên dễ hiểu cách nghĩ của nhau."
            if pa == pb else
            f"{na} thiên về {mp[pa]['ten'].lower()} ({mp[pa]['y']}), {nb} thiên về {mp[pb]['ten'].lower()} ({mp[pb]['y']}). "
            "Khi bàn việc, nói ra mình đang nói chuyện cảm xúc hay chuyện phải làm."), "tone": 1 if pa == pb else 0},
        {"text": ("Kiểu quan hệ bổ sung: người này mạnh ở chỗ người kia thiếu, nên chia việc theo sở trường."
                  if kind == "bo_sung" else
                  "Kiểu quan hệ tương đồng: hai người giống nhau nhiều, dễ hợp lúc đầu mà cũng dễ chán. Mỗi tháng nên làm chung một việc mới."),
         "tone": 1},
    ]
    if a_fill or b_fill:
        paras.append({"text": "Bù cho nhau: " + "; ".join(filter(None, [
            f"{na} có {co(a_fill)} mà {nb} thiếu" if a_fill else "",
            f"{nb} có {co(b_fill)} mà {na} thiếu" if b_fill else ""])) + ".",
            "tone": 1})
    if both_missing:
        n = 5 if 5 in both_missing else both_missing[0]              # số 5 ở giữa biểu đồ, sách coi là quan trọng nhất
        paras.append({"text": f"Cả hai cùng thiếu số {', '.join(map(str, both_missing))}. Nên bắt đầu từ số {n} ({bd[n]['y']}): "
                      + bd[n][0].split("Tập: ", 1)[1], "tone": -1})
    paras.append({"text": f"Năm {year}: " + (
        f"cả hai cùng ở năm cá nhân {pya} («{nam_y[pya]['ten']}»), nên dễ đồng lòng." if pya == pyb else
        f"{na} ở năm {pya} («{nam_y[pya]['ten']}»), {nb} ở năm {pyb} («{nam_y[pyb]['ten']}»). Kế hoạch chung nên hỏi trước ai đang muốn đổi, ai đang muốn giữ."),
        "tone": 1 if pya == pyb else 0})
    return {"a": label(ra), "b": label(rb), "kieu": kind, "paragraphs": paras,
            "nguon": "Phillips, chương 14 — so sánh biểu đồ ngày sinh (bổ sung / tương đồng)"}


def hom_nay(solar, d: date) -> dict:
    """Ngày và năm cá nhân cho mục Hôm nay."""
    k, ngay, nam = kb()["than_so_hoc"], personal_day(solar, d), personal_year(solar, d.year)
    return {"ngay": ngay, "ngay_y": k["ngay_ca_nhan"][ngay], "nam": nam, "nam_ten": k["nam_ca_nhan"][nam]["ten"]}
