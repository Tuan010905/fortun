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
    "nha": "ở cung mình làm chủ — năng lượng được phát huy trọn vẹn, tự nhiên",
    "vuong": "ở cung vượng — được tôn lên, thể hiện ở mức tốt đẹp",
    "ham": "ở cung đối diện cung chủ (hãm) — phải nỗ lực hơn mới phát huy được",
    "tu": "ở cung tù (đối diện cung vượng) — dễ bị yếu, cần ý thức rèn luyện",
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


ASPECT_SENT = {
    "hop": "{A} và {B} hòa làm một — hai mặt này luôn đi cùng nhau trong con người bạn, rất nổi bật.",
    "tam_hop": "{A} và {B} hỗ trợ nhau tự nhiên — đây là một tài năng sẵn có, dễ phát huy.",
    "luc_hop": "{A} và {B} phối hợp tốt khi bạn chủ động tạo cơ hội.",
    "vuong": "{A} và {B} va chạm, tạo áp lực bên trong — khó chịu, nhưng vượt qua được sẽ thành động lực lớn.",
    "doi": "{A} và {B} kéo bạn về hai phía — cần học cách cân bằng; điều này thường lộ ra qua quan hệ với người khác.",
}
POINT_KW = {"asc": "cách bạn thể hiện ra bên ngoài", "mc": "định hướng sự nghiệp"}


def _kw(key: str) -> str:
    return POINT_KW.get(key) or _k()["bando_sao"]["hanh_tinh"][key]["kw"]


def _phase(angle: float) -> str:
    name = MOON_PHASES[0][1]
    for start, n in MOON_PHASES:
        if (angle + 22.5) % 360 >= start:
            name = n
    return name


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
    top_el = max(elements, key=lambda x: x["diem"])
    low_el = [e for e in elements if e["diem"] <= 1]
    top_mo = max(modes, key=lambda x: x["diem"])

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
            sign_txt = f"Nét chung của cả thế hệ sinh cùng giai đoạn: {kc['the_he'][key][s]}."
        elif key == "node":
            sign_txt = f"Hướng phát triển của đời này là {kc['node'][s]}; Nút Nam ở {SIGNS[(s + 6) % 12]} là thói quen cũ, vùng an toàn."
        else:
            sign_txt = kc[key][s]
        house_txt = (f"Lĩnh vực cần phát triển: {kn['node'][h - 1]}." if key == "node" else kn[key][h - 1])
        dg = dignity(key, s)
        info = k["hanh_tinh"][key]
        planets.append({
            "key": key, "ten": b["ten"], "ky_hieu": b["ky_hieu"], "cung": s, "cung_ten": SIGNS[s], "do": b["do"],
            "nha": h, "nha_ten": k["nha"][h - 1]["ten"], "nghich_hanh": b["nghich_hanh"] and key not in ("sun", "moon", "node"),
            "pham_chat": dg, "pham_chat_txt": DIGNITY_TEXT.get(dg) if dg else None,
            "y_hanh_tinh": info["y"],
            "vi": f"Vì {b['ten']} — {info['kw']} — nằm ở {SIGNS[s]}, nên: {sign_txt}",
            "nen": f"Vì nằm ở {k['nha'][h - 1]['ten'].split(' — ')[0]} ({k['nha'][h - 1]['y']}), nên: {house_txt}",
        })

    asp = aspects(c["bodies"], c["points"])
    for a in asp:
        a["y"] = ASPECT_SENT[a["loai"]].format(A=f"{a['a_ten']} ({_kw(a['a'])})", B=f"{a['b_ten']} ({_kw(a['b'])})")

    # cụm hành tinh (stellium): ≥ 3 hành tinh trong cùng cung hoặc cùng nhà
    stell = []
    for field in ("cung", "nha"):
        cnt = Counter(B[p][field] for p in PERSONAL)
        for v, n in cnt.items():
            if n >= 3:
                who = [B[p]["ten"] for p in PERSONAL if B[p][field] == v]
                where = f"cung {SIGNS[v]}" if field == "cung" else f"nhà {v} ({k['nha'][v - 1]['y']})"
                stell.append(f"{n} hành tinh tụ ở {where}: {', '.join(who)} — vùng năng lượng tập trung của bản đồ.")

    above = sum(1 for p in PERSONAL if B[p]["nha"] >= 7)
    east = sum(1 for p in PERSONAL if B[p]["nha"] in (10, 11, 12, 1, 2, 3))
    hemis = []
    if above >= 7:
        hemis.append("Phần lớn hành tinh nằm trên đường chân trời: bạn hướng ra thế giới bên ngoài, sự nghiệp và xã hội.")
    elif above <= 3:
        hemis.append("Phần lớn hành tinh nằm dưới đường chân trời: bạn hướng nội, coi trọng đời sống riêng và gia đình.")
    if east >= 7:
        hemis.append("Phần lớn hành tinh ở nửa phía đông: bạn tự quyết, chủ động tạo dựng cuộc đời mình.")
    elif east <= 3:
        hemis.append("Phần lớn hành tinh ở nửa phía tây: cuộc đời bạn gắn nhiều với người khác, các mối quan hệ.")

    sun, moon = B["sun"], B["moon"]
    big3 = [
        {"key": "sun", "tieu_de": f"Mặt Trời ở {SIGNS[sun['cung']]} — con người cốt lõi", "y": kc["sun"][sun["cung"]]},
        {"key": "moon", "tieu_de": f"Mặt Trăng ở {SIGNS[moon['cung']]} — cảm xúc, nhu cầu bên trong", "y": kc["moon"][moon["cung"]]},
        {"key": "asc", "tieu_de": f"Cung Mọc {SIGNS[asc_sign]} — ấn tượng đầu tiên, cách bước vào đời", "y": kc["asc"][asc_sign]},
    ]
    ruler_b = B[ruler]
    overview = [
        f"Nổi trội nguyên tố {top_el['ten']} ({top_el['phan_tram']}%): " + k["troi_nguyen_to"][top_el["key"]].split(": ", 1)[1],
        *[k["thieu_nguyen_to"][e["key"]] for e in low_el],
        f"Thể thức nổi trội: {top_mo['ten']} — {k['the_thuc'][top_mo['key']]['y']}.",
        f"Chủ tinh bản đồ (chủ của Cung Mọc {SIGNS[asc_sign]}) là {ruler_b['ten']}"
        + (f" (hiện đại: {B[ruler_modern]['ten']})" if ruler_modern else "")
        + f", nằm ở {SIGNS[ruler_b['cung']]}, nhà {ruler_b['nha']} — lĩnh vực {k['nha'][ruler_b['nha'] - 1]['y']} "
          "là nơi cuộc đời bạn dồn sức nhiều nhất.",
        f"Sinh vào {'ban ngày' if c['ban_ngay'] else 'ban đêm'}, Mặt Trăng ở pha {_phase(c['pha_trang']).lower()}.",
        *stell, *hemis,
    ]
    retro = [p["ten"] for p in planets if p["nghich_hanh"] and p["key"] in ("mercury", "venus", "mars", "jupiter", "saturn")]
    if retro:
        overview.append(f"Nghịch hành lúc sinh: {', '.join(retro)} — năng lượng của các hành tinh này hướng vào trong, "
                        "thường cần thời gian suy ngẫm, làm lại trước khi thể hiện ra ngoài.")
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
