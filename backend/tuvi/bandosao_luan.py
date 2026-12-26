"""Bản đồ sao — phần luận: góc chiếu, phẩm chất (Ptolemy), cân bằng nguyên tố, lời luận "vì … nên …"."""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from .bandosao import SIGNS, compute, fmt_deg
from .interpret import kb

PERSONAL = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
CLASSIC = PERSONAL[:7]
MOON_PHASES = [(0, "Trăng non"), (45, "Trăng lưỡi liềm đầu tháng"), (90, "Bán nguyệt đầu tháng"),
               (135, "Trăng khuyết đang tròn"), (180, "Trăng tròn"), (225, "Trăng khuyết đang tàn"),
               (270, "Bán nguyệt cuối tháng"), (315, "Trăng lưỡi liềm cuối tháng")]


def _k() -> dict:
    return kb()


def places() -> dict:
    d = _k()["noi_sinh"]
    vn = [{"id": i, "ten": t, "lat": la, "lon": lo, "tz": "Asia/Ho_Chi_Minh", "nhom": "Việt Nam"} for i, t, la, lo in d["viet_nam"]]
    ww = [{"id": i, "ten": t, "lat": la, "lon": lo, "tz": tz, "nhom": "Nước ngoài"} for i, t, la, lo, tz in d["nuoc_ngoai"]]
    return {p["id"]: p for p in vn + ww}


def dignity(key: str, sign: int) -> str | None:
    """Phẩm chất theo Ptolemy: nhà (chủ tinh), vượng, hãm (đối nhà), tù (đối vượng). Chỉ 7 sao cổ điển."""
    if key not in CLASSIC:
        return None
    signs = _k()["bando_sao"]["cung"]
    homes = [i for i, s in enumerate(signs) if s["chu"] == key]
    ex = _k()["bando_sao"]["vuong"][key]
    if sign in homes:
        return "nha"
    if sign == ex:
        return "vuong"
    if sign in [(h + 6) % 12 for h in homes]:
        return "ham"
    if sign == (ex + 6) % 12:
        return "tu"
    return None


DIGNITY_TEXT = {
    "nha": "đứng ở cung của chính nó, nên các nét này rõ và tự nhiên nhất",
    "vuong": "đứng ở cung nâng nó lên, nên các nét này thường lộ ra mặt tốt",
    "ham": "đứng ở cung ngược với cung của nó, nên các nét này phải tập mới thành thói quen",
    "tu": "đứng ở cung làm nó yếu đi, nên các nét này lúc có lúc không, cần để ý rèn",
}


def aspects(bodies: list[dict], points: dict) -> list[dict]:
    k = _k()["bando_sao"]
    items = [b for b in bodies if b["key"] != "south_node"]
    items += [{"key": "asc", "ten": "Cung Mọc", "ky_hieu": "AC", "lon": points["asc"]["lon"]},
              {"key": "mc", "ten": "Thiên đỉnh", "ky_hieu": "MC", "lon": points["mc"]["lon"]}]
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if {a["key"], b["key"]} <= {"asc", "mc", "node"}:
                continue
            sep = abs((a["lon"] - b["lon"] + 180) % 360 - 180)
            for asp in k["goc_chieu"]:
                orb = asp["orb"]
                if {"sun", "moon"} & {a["key"], b["key"]}:
                    orb += 2
                if "node" in (a["key"], b["key"]):
                    if asp["key"] not in ("hop", "doi"):
                        continue
                    orb = 4
                if a["key"] in ("asc", "mc") or b["key"] in ("asc", "mc"):
                    orb = min(orb, 5)
                diff = abs(sep - asp["goc"])
                if diff <= orb:
                    out.append({"a": a["key"], "b": b["key"], "a_ten": a["ten"], "b_ten": b["ten"],
                                "a_kh": a["ky_hieu"], "b_kh": b["ky_hieu"], "loai": asp["key"], "ten": asp["ten"],
                                "ky_hieu": asp["ky_hieu"], "tinh": asp["tinh"], "lech": diff, "lech_txt": fmt_deg(diff),
                                "chinh_xac": diff <= 1})
                    break
    return sorted(out, key=lambda x: x["lech"])


LON = ("uranus", "neptune", "pluto")        # sao chậm: góc giữa chúng kéo dài nhiều năm, cả lứa đều có
VUA = ("jupiter", "saturn")


def _thuong(t: str) -> str:
    return t[0].lower() + t[1:]


def loi_goc(a: dict) -> tuple[str, str]:
    """(lời luận riêng cho cặp này, nhóm: rieng | cham | the_he)."""
    g = _k()["bando_sao_goc"]
    x, y, loai = a["a"], a["b"], a["loai"]
    kieu = "hop" if loai == "hop" else "thuan" if loai in ("tam_hop", "luc_hop") else "cang"
    if x in LON and y in LON:
        return g["the_he"], "the_he"
    if y == "asc":
        t = g["asc"][x]
        return {"hop": f"Người mới gặp thấy bạn {t['net']}.", "tam_hop": f"Nét này lộ ra rất tự nhiên: {t['net']}.", "luc_hop": f"Khi thấy thoải mái, bạn {t['net']}.",
                "vuong": f"{t['lech']}.", "doi": f"Bạn hay gặp, và dễ bị hút tới, {t['nguoi']}."}[loai], "rieng"
    if y == "mc":
        t = g["mc"][x]
        return {"hop": f"Người ta dễ biết tới bạn qua {t['nghe']}.", "tam_hop": f"Hướng nghề thuận tay: {t['nghe']}.", "luc_hop": f"Hướng nghề nên thử khi có người rủ: {t['nghe']}.",
                "vuong": f"{t['vuong']}.", "doi": f"{t['nha']}."}[loai], "rieng"
    if y == "node":
        t = g["node"][x]
        return (f"Điều nên tập nhiều hơn trong đời này: {t}." if loai == "hop"
                else f"Bạn quen {t} từ sớm nên dễ dựa mãi vào đó. Bí thì thử một cách khác."), "rieng"
    t = g["cap"][f"{x}_{y}"][kieu]
    return (f"{t} {g['cham']}", "cham") if {x, y} <= {*LON, *VUA} else (t, "rieng")


def _phase(angle: float) -> str:
    name = MOON_PHASES[0][1]
    for start, n in MOON_PHASES:
        if (angle + 22.5) % 360 >= start:
            name = n
    return name


def _cao_nhat(ds: list[dict]) -> list[dict]:
    """Mọi nhóm cùng cao điểm nhất: hai nhóm bằng nhau thì phải nói cả hai."""
    cao = max(x["diem"] for x in ds)
    return [x for x in ds if x["diem"] == cao]


def _troi(ds: list[dict], loai: str, y: list[str]) -> str:
    if len(ds) == 1:
        return f"Nổi trội {loai} {ds[0]['ten']} ({ds[0]['phan_tram']}%): {y[0]}."
    ten = ", ".join(x["ten"] for x in ds[:-1]) + f" và {ds[-1]['ten']}"
    return f"{ten} cùng nổi trội (mỗi {loai} {ds[0]['phan_tram']}%): " + "; ".join(f"{x['ten']} thì {t}" for x, t in zip(ds, y)) + "."


def analyze(c: dict) -> dict:
    k, kc, kn = _k()["bando_sao"], _k()["bando_sao_cung"], _k()["bando_sao_nha"]
    B = {b["key"]: b for b in c["bodies"]}
    asc_sign = c["points"]["asc"]["cung"]

    # cân bằng nguyên tố & thể thức: 10 hành tinh + Cung Mọc; Mặt Trời, Mặt Trăng, Cung Mọc tính 2 điểm
    el, mo = Counter(), Counter()
    for key in PERSONAL + ["asc"]:
        s = asc_sign if key == "asc" else B[key]["cung"]
        w = 2 if key in ("sun", "moon", "asc") else 1
        for ek, ev in k["nguyen_to"].items():
            if s in ev["cung"]:
                el[ek] += w
        for mk, mv in k["the_thuc"].items():
            if s in mv["cung"]:
                mo[mk] += w
    tot = sum(el.values())
    elements = [{"key": e, "ten": k["nguyen_to"][e]["ten"], "diem": el[e], "phan_tram": round(100 * el[e] / tot)}
                for e in k["nguyen_to"]]
    modes = [{"key": m, "ten": k["the_thuc"][m]["ten"], "diem": mo[m], "phan_tram": round(100 * mo[m] / tot)}
             for m in k["the_thuc"]]
    top_el, top_mo = _cao_nhat(elements), _cao_nhat(modes)
    low_el = [e for e in elements if e["diem"] <= 1]

    ruler = k["cung"][asc_sign]["chu"]
    ruler_modern = k["cung"][asc_sign].get("chu_hd")

    # hành tinh: luận cung + nhà
    planets = []
    for key in PERSONAL + ["node"]:
        b = B[key]
        s, h = b["cung"], b["nha"]
        if key in ("sun", "moon"):
            sign_txt = kc[key][s]
        elif key in ("uranus", "neptune", "pluto"):
            sign_txt = kc["the_he"][key]
        elif key == "node":
            tap, cu = kc["node"][s]
            sign_txt = f"Nên tập {tap}. Thói quen cũ dễ kéo bạn lại là {cu} (Nút Nam ở {SIGNS[(s + 6) % 12]})."
        else:
            sign_txt = kc[key][s]
            cung_cung = [B[p]["ten"] for p in ("sun", "moon", "mercury", "venus", "mars") if B[p]["cung"] == s]
            if key == "saturn" and cung_cung:        # Sao Thổ kìm lại, sao kia thúc tới: hai câu trên màn hình sẽ ngược nhau nếu không nói rõ
                sign_txt += f" Cung này có cả {' và '.join(cung_cung)}, nên hai nét ấy thay nhau lộ ra: lúc hăng, lúc chùn lại."
        house_txt = (f"Nơi nên dồn thời gian: {kn['node'][h - 1]}." if key == "node" else kn[key][h - 1])
        dg = dignity(key, s)
        info = k["hanh_tinh"][key]
        planets.append({
            "key": key, "ten": b["ten"], "ky_hieu": b["ky_hieu"], "cung": s, "cung_ten": SIGNS[s], "do": b["do"],
            "nha": h, "nha_ten": k["nha"][h - 1]["ten"], "nghich_hanh": b["nghich_hanh"] and key not in ("sun", "moon", "node"),
            "pham_chat": dg, "pham_chat_txt": DIGNITY_TEXT.get(dg) if dg else None,
            "y_hanh_tinh": info["y"],
            "vi": f"Ở {SIGNS[s]}: {_thuong(sign_txt)}",
            "nen": f"Ở nhà {h} ({k['nha'][h - 1]['y']}): {_thuong(house_txt)}",
        })

    asp = aspects(c["bodies"], c["points"])
    for a in asp:
        a["y"], a["nhom"] = loi_goc(a)
    asp.sort(key=lambda a: (("rieng", "cham", "the_he").index(a["nhom"]), a["lech"]))      # nét của riêng bạn trước, góc chung của cả lứa sau cùng

    # cụm hành tinh (stellium): ≥ 3 hành tinh trong cùng cung hoặc cùng nhà, trong đó ≥ 2 sao từ Mặt Trời tới Sao Thổ
    # (Thiên Vương, Hải Vương, Diêm Vương đi chậm nên cả lứa tuổi cùng có, không nói gì riêng)
    stell = []
    for field in ("cung", "nha"):
        cnt = Counter(B[p][field] for p in PERSONAL)
        for v, n in cnt.items():
            if n >= 3 and sum(B[p][field] == v for p in PERSONAL[:7]) >= 2:
                who = [B[p]["ten"] for p in PERSONAL if B[p][field] == v]
                stell.append(f"{n} hành tinh tụ ở {SIGNS[v]} ({', '.join(who)}), nên nét {k['cung'][v]['tu_khoa']} của cung này rất đậm ở bạn." if field == "cung"
                             else f"{n} hành tinh tụ ở nhà {v} ({', '.join(who)}), nên bạn dành nhiều thì giờ và tâm sức cho {_k()['bando_sao_goc']['nha'][v - 1]}.")

    above = sum(1 for p in PERSONAL if B[p]["nha"] >= 7)
    east = sum(1 for p in PERSONAL if B[p]["nha"] in (10, 11, 12, 1, 2, 3))
    hemis = []
    if above >= 7:
        hemis.append("Phần lớn hành tinh nằm trên đường chân trời: bạn để tâm tới công việc và người ngoài nhiều hơn chuyện riêng. Mỗi tuần giữ lại hai buổi tối cho mình và người nhà.")
    elif above <= 3:
        hemis.append("Phần lớn hành tinh nằm dưới đường chân trời: bạn sống cho đời riêng và gia đình, ít khoe việc mình làm. Việc làm tốt thì nói ra để người khác biết.")
    if east >= 7:
        hemis.append("Phần lớn hành tinh ở nửa phía đông: bạn quen tự quyết. Chuyện dính tới người khác thì hỏi họ trước khi chốt.")
    elif east <= 3:
        hemis.append("Phần lớn hành tinh ở nửa phía tây: cơ hội và thay đổi của bạn hay đi cùng một người khác. Chọn bạn đời và người làm chung thật kỹ.")

    sun, moon = B["sun"], B["moon"]
    big3 = [
        {"key": "sun", "tieu_de": f"Mặt Trời ở {SIGNS[sun['cung']]} — con người cốt lõi", "y": kc["sun"][sun["cung"]]},
        {"key": "moon", "tieu_de": f"Mặt Trăng ở {SIGNS[moon['cung']]} — cảm xúc, nhu cầu bên trong", "y": kc["moon"][moon["cung"]]},
        {"key": "asc", "tieu_de": f"Cung Mọc {SIGNS[asc_sign]} — ấn tượng đầu tiên, cách bước vào đời", "y": kc["asc"][asc_sign]},
    ]
    ruler_b = B[ruler]
    overview = [
        _troi(top_el, "nguyên tố", [k["troi_nguyen_to"][e["key"]].split(": ", 1)[1].rstrip(".") for e in top_el]),
        *[k["thieu_nguyen_to"][e["key"]] for e in low_el],
        _troi(top_mo, "thể thức", [k["the_thuc"][m["key"]]["y"] for m in top_mo]),
        f"Chủ tinh bản đồ (chủ của Cung Mọc {SIGNS[asc_sign]}) là {ruler_b['ten']}"
        + (f" (hiện đại: {B[ruler_modern]['ten']})" if ruler_modern else "")
        + f", nằm ở {SIGNS[ruler_b['cung']]}, nhà {ruler_b['nha']}. Chuyện lớn trong đời bạn hay xoay quanh {_k()['bando_sao_goc']['nha'][ruler_b['nha'] - 1]}.",
        f"Sinh vào {'ban ngày' if c['ban_ngay'] else 'ban đêm'}, Mặt Trăng ở pha {_phase(c['pha_trang']).lower()}.",
        *stell, *hemis,
    ]
    overview += [_k()["bando_sao_goc"]["nghich"][p["key"]] for p in planets if p["nghich_hanh"] and p["key"] in _k()["bando_sao_goc"]["nghich"]]
    return {"big3": big3, "planets": planets, "aspects": asp, "elements": elements, "modes": modes,
            "overview": overview, "chu_tinh": ruler}


def natal(local: datetime, lat: float, lon: float, tz: str, house_system: str = "placidus") -> dict:
    c = compute(local, lat, lon, tz, house_system)
    a = analyze(c)
    k = _k()["bando_sao"]
    for b in c["bodies"]:
        b["cung_ten"] = SIGNS[b["cung"]]
    for p in c["points"].values():
        p["cung_ten"] = SIGNS[p["cung"]]
    for cu in c["cusps"]:
        cu["cung_ten"] = SIGNS[cu["cung"]]
    return {**c, **a, "nha_y": [n["y"] for n in k["nha"]], "nguon": k["nguon"]}


def natal_tai(solar, gio: int, phut: int, noi: dict, he_nha: str = "placidus") -> dict:
    """Bản đồ sao từ ngày dương lịch, giờ phút địa phương lúc sinh (không áp quy ước giờ Tý của Tử Vi) và nơi sinh
    {id | lat, lon, tz, ten}. Báo ValueError kèm câu để hiện cho người dùng."""
    known = places().get(noi.get("id") or "")
    lat = noi["lat"] if noi.get("lat") is not None else (known or {}).get("lat")
    lon = noi["lon"] if noi.get("lon") is not None else (known or {}).get("lon")
    tz = noi.get("tz") or (known or {}).get("tz") or "Asia/Ho_Chi_Minh"
    if lat is None or lon is None:
        raise ValueError("Cần chọn nơi sinh hoặc nhập vĩ độ, kinh độ")
    if not (re.fullmatch(r"[+-]\d{1,2}(:\d{2})?", tz) or re.fullmatch(r"[A-Za-z_]+(/[A-Za-z_+-]+)+", tz)):
        raise ValueError("Múi giờ không hợp lệ")
    local = datetime(solar.year, solar.month, solar.day, gio, phut)
    try:
        r = natal(local, lat, lon, tz, he_nha)
    except Exception as e:  # tz không tồn tại…
        raise ValueError(f"Không tính được bản đồ sao: {e}") from e
    r["noi_sinh"] = {"id": noi.get("id") if known else None, "ten": noi.get("ten") or (known or {}).get("ten", "Tọa độ tự nhập"),
                     "lat": lat, "lon": lon, "tz": tz}
    r["gio_dia_phuong"] = local.isoformat()
    return r
