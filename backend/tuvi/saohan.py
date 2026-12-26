"""Sao hạn hằng năm theo dân gian: Cửu Diệu + 8 hạn, Tam Tai, Kim Lâu, Hoang Ốc, Thái Tuế.

Hệ thống này chỉ dựa vào tuổi mụ âm lịch và giới tính (không dùng lá số), nên kết quả được đặt cạnh điểm năm
của lá số Tử Vi để người dùng thấy hai hệ thống khác nhau thế nào. Quy tắc và nguồn: knowledge/sao_han.yaml.
"""
from __future__ import annotations

from datetime import date

from .chart import Chart
from .constants import CHI, can_chi_name, tam_hop_group
from .interpret import kb
from .lunar import lunar_to_solar
from .vanhan import tuoi_mu, year_can_chi

THANG = ["Giêng", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Tám", "Chín", "Mười", "Mười Một", "Chạp"]
HAN_MIN_AGE = 10  # các bảng truyền thống chỉ tính hạn từ 10 tuổi
ADULT_AGE = 18    # Kim Lâu, Hoang Ốc, Tam Tai cho việc làm nhà / cưới hỏi chỉ có nghĩa với người đã trưởng thành


def _d() -> dict:
    return kb()["sao_han"]


def _digit_sum(age: int) -> int:
    return age // 10 + age % 10


def star_of(age: int, male: bool) -> str:
    d = _d()
    return (d["thu_tu_nam"] if male else d["thu_tu_nu"])[age % 9]


def han_of(age: int, male: bool) -> dict | None:
    if age < HAN_MIN_AGE:
        return None
    s = _digit_sum(age)
    return _d()["bat_han"][(s - 1) % 8 if male else (5 - s) % 8]


def kim_lau_of(age: int) -> dict | None:
    r = age % 9
    loai = _d()["kim_lau"]["loai"].get(r)
    return {"du": r, **loai} if loai else None


def hoang_oc_of(age: int) -> dict:
    i = (_digit_sum(age) - 1) % 6
    return {"thu": i + 1, **_d()["hoang_oc"]["cung"][i]}


def tam_tai_of(birth_chi: int, year_chi: int) -> int | None:
    """Trả về 0/1/2 (năm đầu/giữa/cuối) nếu năm xem là năm Tam Tai, ngược lại None."""
    chis = _d()["tam_tai"]["nhom"][tam_hop_group(birth_chi)]
    return chis.index(year_chi) if year_chi in chis else None


def _tam_tai_years(birth_chi: int, year: int) -> list[int]:
    """Ba năm Tam Tai gần nhất tính từ năm xem (gồm cả năm đang ở giữa chu kỳ)."""
    chis = _d()["tam_tai"]["nhom"][tam_hop_group(birth_chi)]
    for y in range(year - 2, year + 12):
        if year_can_chi(y)[1] == chis[0]:
            return [y, y + 1, y + 2]
    return []


def _thang(ms: list[int]) -> str:
    return ", ".join(f"tháng {THANG[m - 1]}" for m in ms)


def _ngay_dang(day: int, year: int) -> str:
    try:
        d, m, y = lunar_to_solar(day, 1, year)
        return f"ngày {day} tháng Giêng (dương lịch {date(y, m, d):%d/%m/%Y})"
    except (ValueError, StopIteration):
        return f"ngày {day} âm lịch"


def year_flags(chart: Chart, year: int) -> dict:
    """Các dấu hiệu gọn cho một năm — dùng cho bảng nhiều năm."""
    age = tuoi_mu(chart, year)
    male = chart.is_male
    ychi = year_can_chi(year)[1]
    sao = star_of(age, male)
    han = han_of(age, male)
    kl = kim_lau_of(age)
    ho = hoang_oc_of(age)
    tt = tam_tai_of(chart.year_chi, ychi)
    adult = age >= ADULT_AGE
    lam_nha_ok = (kl is None and ho["tot"] and tt is None) if adult else None
    return {
        "year": year, "can_chi": can_chi_name(*year_can_chi(year)), "tuoi": age,
        "sao": sao, "sao_tinh": _d()["cuu_dieu"][sao]["tinh"],
        "han": han["ten"] if han else None, "han_nang": han["nang"] if han else 0,
        "tam_tai": tt, "kim_lau": kl["ten"] if kl else None, "hoang_oc": ho["ten"], "hoang_oc_tot": ho["tot"],
        "nam_tuoi": ychi == chart.year_chi, "xung_thai_tue": (ychi - chart.year_chi) % 12 == 6,
        "lam_nha_ok": lam_nha_ok, "nguoi_lon": adult,
        # Kim Lâu cưới hỏi xét tuổi cô dâu → với nam chỉ còn Tam Tai để xét
        "cuoi_ok": ((kl is None if not male else True) and tt is None) if adult else None,
    }


def _summary(f: dict) -> tuple[str, int, list[str]]:
    """Mức lưu ý tổng quát của năm theo dân gian: 0 = ít, 1 = vừa, 2 = nhiều."""
    pts, why = 0, []
    if f["sao_tinh"] < 0:
        pts += 2
        why.append(f"sao {f['sao']} (hung tinh)")
    if f["han_nang"] == 2:
        pts += 2
        why.append(f"hạn {f['han']} (hạn nặng)")
    elif f["han_nang"] == 1:
        pts += 1
        why.append(f"hạn {f['han']}")
    if f["tam_tai"] is not None:
        pts += 1
        why.append("Tam Tai")
    if f["nam_tuoi"]:
        pts += 1
        why.append("năm tuổi")
    if f["xung_thai_tue"]:
        pts += 1
        why.append("xung Thái Tuế")
    if f["sao_tinh"] > 0:
        pts -= 1
    lvl = 2 if pts >= 4 else (1 if pts >= 2 else 0)
    return ["Ít điều phải kiêng", "Cần lưu ý vừa phải", "Cần lưu ý nhiều"][lvl], lvl, why


def _doi_chieu(f: dict, sao: dict, han: dict | None, nam: dict | None) -> dict:
    """So từng mảng: sao hạn nhắc gì, lá số chấm bao nhiêu. Chỉ nói khớp hay trái khi thật sự có cả hai bên."""
    nhom = f"mọi {'nam' if f['male'] else 'nữ'} {f['tuoi']} tuổi mụ năm {f['year']}"
    ra = {"mo_dau": f"Sao hạn chỉ dựa vào tuổi mụ và giới tính, nên {nhom} đều gặp sao {f['sao']}"
                    + (f", hạn {f['han']}" if f["han"] else "") + ". Lá số thì riêng theo ngày giờ sinh của bạn.", "dong": [], "ket": ""}
    if not nam:
        return ra
    noi: dict[str, list[tuple[int, str]]] = {}
    mang_sao = sao["mang_nu"] if not f["male"] and "mang_nu" in sao else sao.get("mang", {})
    for k, v in mang_sao.items():
        noi.setdefault(k, []).append((v, f"sao {sao['ten']}"))
    for k, v in (han or {}).get("mang", {}).items():
        noi.setdefault(k, []).append((v, f"hạn {han['ten']}"))
    dem = {"cung": 0, "nguoc": 0}
    for m in nam["mang"]:
        ds = noi.get(m["key"])
        if not ds:
            continue
        tot, xau = [t for v, t in ds if v > 0], [t for v, t in ds if v < 0]
        la_so = {"thuan": 1, "giu": -1}.get(m["muc"], 0)
        dan = 0 if tot and xau else 1 if tot else -1
        loi = (f"{tot[0]} nói tốt, {xau[0]} lại dặn giữ" if tot and xau else f"{' và '.join(tot)} nói tốt" if tot else f"{' và '.join(xau)} dặn giữ")
        khop = "cung" if la_so and la_so == dan else "nguoc" if la_so and dan and la_so != dan else "binh"
        dem[khop] = dem.get(khop, 0) + 1
        ket = {"cung": "Hai bên cùng một ý.", "nguoc": "Hai bên trái nhau.", "binh": "Lá số không nghiêng hẳn bên nào." if not la_so else "Dân gian tự nói hai ngả."}[khop]
        ra["dong"].append({"key": m["key"], "ten": m["ten"], "score": m["score"], "rating": m["rating"], "khop": khop,
                           "text": f"{loi[:1].upper() + loi[1:]}. Lá số chấm {m['score']} ({m['rating'].lower()}). {ket}"})
    if not ra["dong"]:
        ra["ket"] = "Sao và hạn năm này không nhắc riêng mảng nào nên không có gì để so."
    elif dem["nguoc"]:
        ra["ket"] = "Mảng hai bên trái nhau thì đừng coi bên nào là chắc: việc vẫn làm được, nhưng kiểm tra kỹ hơn một lượt."
    elif dem["cung"]:
        ra["ket"] = "Mảng hai bên cùng ý là chỗ đáng để tâm nhất trong năm."
    else:
        ra["ket"] = "Không có mảng nào hai bên cùng khẳng định, nên sao hạn năm này chỉ đáng coi là lời nhắc giữ gìn."
    return ra


def sao_han_year(chart: Chart, year: int, nam: dict | None = None) -> dict:
    """nam: kết quả vannam.van_nam của đúng năm này, để đối chiếu từng mảng với lá số."""
    d = _d()
    if tuoi_mu(chart, year) < 1:
        return {"chua_sinh": True, "year": year, "can_chi": can_chi_name(*year_can_chi(year)), "tuoi": 0,
                "thong_bao": f"Năm {year} bạn chưa sinh (năm âm lịch sinh là {chart.lunar_year}) nên không có sao hạn."}
    f = year_flags(chart, year)
    f["male"] = chart.is_male
    age, male = f["tuoi"], chart.is_male
    sao = {"ten": f["sao"], **d["cuu_dieu"][f["sao"]]}
    sao["thang_ky_text"] = _thang(sao["thang_ky"])
    sao["ngay_dang_text"] = _ngay_dang(sao["ngay_dang"], year)
    han = han_of(age, male)
    kl = kim_lau_of(age)
    ho = hoang_oc_of(age)
    tt = f["tam_tai"]
    ychi = year_can_chi(year)[1]

    tam_tai = {"pham": tt is not None, "nam_thu": d["tam_tai"]["nam_thu"][tt] if tt is not None else None,
               "years": _tam_tai_years(chart.year_chi, year), "y": d["tam_tai"]["y"],
               "chi": [CHI[c] for c in d["tam_tai"]["nhom"][tam_hop_group(chart.year_chi)]]}
    thai_tue = []
    if f["nam_tuoi"]:
        thai_tue.append(d["thai_tue"]["nam_tuoi"])
    if f["xung_thai_tue"]:
        thai_tue.append(d["thai_tue"]["xung"])

    label, lvl, why = _summary(f)
    adult = f["nguoi_lon"]
    advice = []
    if adult:
        if sao["tinh"] < 0 and sao["thang_ky"]:
            advice.append(f"Sao {sao['ten']} kỵ nhất {sao['thang_ky_text']} âm lịch — tháng đó nên chậm lại, "
                          "tránh ký kết, vay mượn lớn.")
        if han and han["nang"] == 2:
            advice.append(f"Hạn {han['ten']}: {han['y']}")
        if tt is not None:
            advice.append(f"Đang ở {tam_tai['nam_thu']} Tam Tai ({'–'.join(map(str, tam_tai['years']))}): "
                          "dân gian khuyên chưa nên khởi công làm nhà, cưới hỏi, mở cửa hàng.")
        if kl:
            who = "cô dâu" if not male else "chủ nhà"
            advice.append(f"Phạm {kl['ten']} ({kl['y']}): dân gian kiêng {'cưới gả và ' if not male else ''}"
                          f"làm nhà khi {who} ở tuổi này.")
        if not ho["tot"]:
            advice.append(f"Hoang Ốc rơi vào cung {ho['ten']}: {ho['y']}.")
        if not advice:
            advice.append("Năm này không phạm Tam Tai, Kim Lâu hay Hoang Ốc xấu — thuận để khởi sự việc lớn "
                          "nếu lá số riêng cũng ủng hộ.")
    else:
        # Trẻ em: dân gian chỉ xem sao hạn để cha mẹ giữ gìn cho con; không xét làm nhà, cưới hỏi.
        if sao["tinh"] < 0:
            advice.append(f"Năm sao {sao['ten']}"
                          + (f", nhất là {sao['thang_ky_text']} âm lịch" if sao["thang_ky"] else "")
                          + ": cha mẹ nên để ý hơn tới sức khỏe, việc đi lại và an toàn của con.")
        if han and han["nang"] == 2:
            advice.append(f"Hạn {han['ten']}: cha mẹ chú ý sức khỏe và đồ đạc, tiền bạc của con.")
        if tt is not None:
            advice.append(f"Đang ở {tam_tai['nam_thu']} Tam Tai ({'–'.join(map(str, tam_tai['years']))}): "
                          "dân gian khuyên gia đình giữ gìn, tránh để con đi xa hay chơi ở nơi nguy hiểm.")
        if not advice:
            advice.append("Năm này sao hạn của con nhẹ — chỉ cần chăm sóc bình thường.")
        advice.append("Kim Lâu, Hoang Ốc và chuyện làm nhà, cưới hỏi chỉ xét khi đã trưởng thành nên không áp dụng ở tuổi này.")

    return {
        "year": year, "can_chi": f["can_chi"], "tuoi": age, "gender": "nam" if male else "nu",
        "sao": sao, "han": han, "han_note": None if han else "Các bảng truyền thống chỉ tính hạn từ 10 tuổi.",
        "tam_tai": tam_tai,
        "kim_lau": {"pham": kl is not None, "ten": kl["ten"] if kl else None, "nghia": kl["y"] if kl else None,
                    "du": age % 9, "y": d["kim_lau"]["y"], "canh_bao": d["kim_lau"]["canh_bao"]},
        "hoang_oc": {**ho, "mo_ta": d["hoang_oc"]["y"]},
        "thai_tue": thai_tue, "year_chi": CHI[ychi],
        "tong": {"label": label, "level": lvl, "why": why}, "nguoi_lon": adult, "chua_sinh": False,
        "loi_khuyen": advice,
        "doi_chieu": _doi_chieu(f, sao, han, nam),
        "dang_sao": d["dang_sao"],
        "nguon": d["nguon"],
        "outlook": [year_flags(chart, y) for y in range(year, year + 12)],
    }
