"""Hôm nay của bạn: tổng hợp vận ngày theo lá số riêng + lịch truyền thống."""
from __future__ import annotations

import re
from datetime import date, timedelta

from .chart import Chart
from .cattoc import haircut_today
from .chonngay import CAN_XUNG, HY_THAN, THU, good_hours, ngay_am, personal_day_score
from .constants import CAN, CHI, CUNG, m12, tam_hop_group
from .combos import Context
from .forecast import LUC_HOP, LUC_XUNG, DiemNgay, _label, loi_trai
from .interpret import kb
from .lich import NgayNho, bang_ghi
from .ngaynghi import BUON_BAN, mua_tet, ngay_nghi, ten_le, ten_ngay
from .vanthang import MANG, van_thang
from .viecngay import BO_BE, HEN_XA, THU_NGAN, HoanCanh, ViecNgay, tu_gio

MUC = {1: "Nhẹ", 2: "Vừa", 3: "Đáng chú ý"}
# Câu khuyên nhắc tới việc nào: để không khuyên làm một việc mà «Việc hôm nay» vừa bảo nên chờ
NHAC_VIEC = {v: re.compile(m) for v, m in {
    "ky_hop_dong": r"(?<!đăng )\bký\b", "chi_tien": r"\bmua\b|đặt cọc|góp vốn", "xuat_hanh": r"đi xa", "khai_truong": r"mở hàng|ra mắt",
    "gap_sep": r"xin duyệt|được duyệt|(trình bày|đề xuất) .*sếp|mời sếp|ý kiến sếp|sếp nam nói giúp", "thu_tien": r"thu tiền|khoản thu|đòi|nhắc nợ|báo giá", "gap_go": r"gặp đối tác|gặp khách|\bnhờ\b", "phong_van": r"phỏng vấn|nộp hồ sơ"}.items()}
BAO_HOAN = re.compile(r"(để|hẹn|dời lại|dời sang) (hôm|lúc|ngày|vài)|chưa (nên|chốt|vội)")
# câu không nói với người chưa đủ 19 tuổi
CHUYEN_NGUOI_LON = re.compile("rượu|bia|đối tác|làm ăn|lái|lương|bảo lãnh|đứng tên|vay|góp vốn|đặt cọc|nhà đất|email|chỗ làm|hợp đồng|thuê|hóa đơn|người giúp việc|còn nợ", re.I)
# câu không nói với người đã nghỉ hưu
CHUYEN_DI_LAM = re.compile("làm ăn|dự án|chốt việc|sếp|đồng nghiệp|khách hàng|trong công việc|lương thưởng|góp vốn|phỏng vấn|chỗ làm|người ấy", re.I)
CHUA_HOP_TRE = {"Tài Bạch", "Phu Thê", "Tử Tức"}      # chưa đủ 19 tuổi: không luận tiền bạc, đôi lứa, con cái
CUA_BE = ((re.compile(r"(của|tuổi|với) bạn(?! (?:bè|chơi|cùng|thân|khác))"), r"\1 bé"),)


# cung -> việc cùng chủ đề, để phần «vì sao» không nói ngược với danh sách việc
VIEC_CUA_CUNG = {"Quan Lộc": ("gap_sep", "phong_van"), "Phụ Mẫu": ("gap_sep",), "Nô Bộc": ("gap_go",), "Thiên Di": ("gap_go", "xuat_hanh"),
                 "Tài Bạch": ("thu_tien", "chi_tien", "khai_truong"), "Phu Thê": ("tinh_cam",)}


def cho_be(x):
    """Bản xem cho trẻ nhỏ: người đọc là bố mẹ, nên «của bạn», «tuổi bạn» là của bé."""
    if isinstance(x, str):
        for mau, thay in CUA_BE:
            x = mau.sub(thay, x)
        return x
    if isinstance(x, dict):
        return {k: cho_be(v) for k, v in x.items()}
    return [cho_be(v) for v in x] if isinstance(x, list) else x


def _cho_san(chart: Chart, dn: DiemNgay, hoa: tuple[str, ...], pos: int) -> list[str]:
    """Tầng nào (gốc, năm, tháng) đã đặt sẵn sao này ở cung đó."""
    out = ["lá số gốc"] if any((h in chart.tu_hoa and chart.star_pos.get(chart.tu_hoa[h]["star"]) == pos)
                               or (h == "Lộc Tồn" and chart.star_pos.get(h) == pos) for h in hoa) else []
    for ten, sao in (("năm", dn.nam), ("tháng", dn.thang)):
        if any(s["base"] in hoa and s["pos"] == pos for s in sao):
            out.append(ten)
    return out


def trai_viec(cau: str, muc: str, nen: set[str], kem: set[str]) -> bool:
    """Câu khuyên có trái với kết luận của chính việc nó nhắc tới không. nen, kem: việc nên làm, việc nên chờ trong ngày."""
    c = cau.lower()
    if muc == "giu":
        return bool(BAO_HOAN.search(c)) and any(NHAC_VIEC[v].search(c) for v in nen & NHAC_VIEC.keys())
    return any(NHAC_VIEC[v].search(c) for v in kem & NHAC_VIEC.keys())


def viec_kem(vn: ViecNgay, d: date, ket: dict[str, str]) -> set[str]:
    """Việc không nên khuyên làm trong ngày: nên chờ, việc lớn gặp ngày kiêng, hoặc ngày nghỉ, ngày Tết không làm được."""
    return {v for v in ket if ket[v] == "cho" or vn.cham(v, d)["kieng"]} | {v for v in NHAC_VIEC if not vn.lam_duoc(v, d)}


def _diem_cung(chart: Chart, dn: DiemNgay, can: int, p0: int, cung: str) -> int:
    """Điểm một cung trong ngày: cung xoay theo vận ngày và cung gốc cùng tên, như cách xem vận tháng. p0: cung lưu nhật."""
    return round((dn.diem(can, m12(p0 + CUNG.index(cung))) + dn.diem(can, chart.pos_of_cung(cung))) / 2)


def _luan(chart: Chart, d: date, t: dict, day: dict, dn: DiemNgay, hc: HoanCanh, ket: dict[str, str], kem: set[str], gio: list[dict]) -> list[dict]:
    """Các điểm của ngày: chuyện nổi lên (cung lưu nhật, chỉ nói khi nó thật mạnh hoặc yếu), chỗ thuận (Hóa Lộc ngày), chỗ dễ vướng (Hóa Kỵ ngày).
    gio: các giờ trong ngày (ViecNgay.cac_gio), để nói rõ chuyện ấy dễ tới lúc nào.
    ket: kết luận của từng việc trong ngày (nen / duoc / cho). kem: việc không nên khuyên làm hôm ấy."""
    viec_nen = {v for v in ket if ket[v] == "nen"}
    kn = kb()["van_ngay"]
    nghi, tet = ngay_nghi(d), mua_tet(d) == "tet"
    ranh = nghi and not (hc.viec in BUON_BAN and not ten_le(d))      # người buôn bán, làm tự do vẫn làm cuối tuần
    vong, tuan = d.toordinal() // 12, d.toordinal() // 10      # cung quay lại sau 12 ngày, can quay lại sau 10 ngày thì đổi câu
    ban_be = "bạn cùng lớp" if hc.hoc else {"kinh_doanh": "người làm cùng", "tu_do": "người làm cùng", "chua_di_lam": "bạn bè",
                                            "nghi_huu": "bạn bè"}.get(hc.viec, "đồng nghiệp")

    def cau(s: str) -> str:
        s = s.replace("đồng nghiệp", ban_be).replace("Bạn bè, bạn bè", "Bạn bè")
        if hc.hoc:
            s = s.replace("cha hoặc sếp nam", "cha hoặc thầy").replace("cha mẹ hoặc sếp", "cha mẹ hoặc thầy cô")
            s = s.replace("chị lớn ở chỗ làm", "cô giáo").replace("sếp", "thầy cô").replace("Sếp", "Thầy cô").replace("cấp trên", "thầy cô")
        return s

    def bo(cung: str) -> dict:
        """Bộ câu của cung: ngày Tết, ngày nghỉ và hoàn cảnh riêng có câu riêng."""
        b = kn["rieng"].get(hc.cau_rieng(cung) or "") or kn["cung"][cung]
        if hc.be:
            return b
        if tet:
            k = "hoc" if cung == "Quan Lộc" and hc.hoc else {"ly_hon": "doc_than"}.get(hc.doi, hc.doi) if cung == "Phu Thê" and hc.doi else hc.cau_rieng(cung)
            k = k if k in kn["tet"]["rieng"] else None
            t = kn["tet"]["rieng"][k] if k else kn["tet"]["cung"][cung]
            t = {"y": kn["nghi"].get(cung, b)["y"], **t}
            return {**t, "o": b["o"], "ngan": b["ngan"]} if cung == "Quan Lộc" and not hc.hoc else t
        if ranh and cung in kn["nghi"] and "nghi" not in b and (cung != "Quan Lộc" or hc.lam_thue):
            return kn["nghi"][cung]
        return b

    def y(cung: str, tone: int) -> str:
        """Điều dễ xảy ra ở mảng này khi thuận hoặc khi vướng."""
        return cau(bo(cung)["y"][0 if tone > 0 else 1]) + "."

    def luc(p: int, tone: int) -> str | None:
        """Khung giờ vận giờ đi vào đúng cung này, miễn là giờ ấy cùng chiều."""
        return next((g["khung"] for g in gio if g["pos"] == p and g["tone"] == tone), None)

    da_dung: set[str] = set()

    def chon(cung: str, muc: str, hoa: tuple[str, str] | None = None) -> str:
        b = bo(cung)
        ds, xep = b[muc], []
        if nghi and "nghi" in b:            # việc cần nơi làm việc mở cửa thì đổi sang việc làm được ở nhà
            ds = b["nghi"].get(muc, ds)
        elif hoa and not (tet and hc.tre):
            loai, sao = hoa
            c = b.get(loai, {}).get(sao)
            if c is None and (b is kn["cung"][cung] or b.get("sua")):
                c = kn[loai][sao]["cung"][cung]
            if c:
                xep = [c]
        # mấy ngày nghỉ liền nhau thì đổi câu từng ngày; câu thay cho câu của sao thì khác câu mai sẽ dùng nếu vận ngày vào cung này
        n = (d.toordinal() + 1) // 12 + 1 if xep else d.toordinal() if nghi else tuan if hoa else vong
        xep = [cau(x) for x in xep + [ds[(n + i) % len(ds)] for i in range(len(ds))] + (b["binh"] if muc != "binh" else [])]
        khong_noi = CHUYEN_NGUOI_LON if hc.tre else CHUYEN_DI_LAM if hc.viec == "nghi_huu" else None
        if khong_noi:
            xep = [x for x in xep if not khong_noi.search(x)] or [cau(x) for x in b["binh"]]
        c = next((x for x in xep if x not in da_dung and not trai_viec(x, muc, viec_nen, kem)), xep[0])
        da_dung.add(c)
        return c

    hoa = {h: (s, p) for h, s, p in dn.tu_hoa(t["can"])}
    khong_luan = set(CUNG) - set(BO_BE) if hc.be else CHUA_HOP_TRE if hc.tre else set()
    out = []
    cung, p0, diem = day["cung"], day["pos"], day["score"]
    co_diem = {c for _, c in MANG.values()}         # mảng có hiện điểm trên cùng màn hình

    def cua(c: str) -> tuple[int, str]:
        k = diem if c == "Mệnh" else _diem_cung(chart, dn, t["can"], p0, c)        # «bản thân» phải khớp điểm chung của ngày
        return k, f" ({k} điểm)" if c in co_diem else ""
    muc = "thuan" if diem >= 55 else "giu" if diem < 45 else "binh"
    viec = {ket[v] for v in VIEC_CUA_CUNG.get(cung, ()) if v in ket}
    # lộc hoặc kỵ của ngày rơi ngay cung này, hoặc việc cùng chủ đề đã có kết luận khác, thì không nói ngược lại
    if (muc == "thuan" and (hoa.get("Hóa Kỵ", ("", -1))[1] == p0 or "cho" in viec)) \
            or (muc == "giu" and (hoa.get("Hóa Lộc", ("", -1))[1] == p0 or "nen" in viec)):
        muc = "binh"
    # cả mảng yếu thì đừng khen, cả mảng tốt thì đừng dọa, dù vận ngày đi vào cung này đang nói khác
    if (muc == "thuan" and cua(cung)[0] < 45) or (muc == "giu" and cua(cung)[0] >= 55):
        muc = "binh"
    if muc != "binh" and cung not in khong_luan and p0 not in (hoa.get("Hóa Lộc", ("", -1))[1], hoa.get("Hóa Kỵ", ("", -1))[1]):
        out.append({"loai": "cung", "nhan": "Chuyện nổi lên hôm nay", "ten": cau(bo(cung)["o"]), "ngan": cau(bo(cung)["ngan"]), "cung": cung, "pos": p0,
                    "tone": 1 if muc == "thuan" else -1, "muc": 2, "gio": None, "y": y(cung, 1 if muc == "thuan" else -1),
                    "lam": chon(cung, muc), "can_cu": f"Vận ngày đi vào cung {cung} của bạn"})
    cung_cho = "Hóa Lộc" in hoa and hoa["Hóa Lộc"][1] == hoa.get("Hóa Kỵ", ("", -1))[1]      # lộc và kỵ của ngày cùng rơi một cung: gộp làm một ý
    for h, loai, nhan, tone, cung_loai, nguoc in (("Hóa Lộc", "loc", "Chỗ dễ thuận", 1, ("Hóa Lộc", "Lộc Tồn"), ("Hóa Kỵ",)),
                                                  ("Hóa Kỵ", "ky", "Chỗ dễ vướng", -1, ("Hóa Kỵ",), ("Hóa Lộc", "Lộc Tồn"))):
        if h not in hoa or (cung_cho and tone > 0):
            continue
        sao, p = hoa[h]
        cung = chart.palaces[p].name
        if cung in khong_luan:
            continue
        san, trai = _cho_san(chart, dn, cung_loai, p), _cho_san(chart, dn, nguoc, p)
        them = ""
        if san:
            them = (f"Chỗ này đã sẵn {'lộc' if tone > 0 else 'Hóa Kỵ'} của {' và '.join(san)}, nên hôm nay "
                    f"{'dễ thấy kết quả' if tone > 0 else 'dễ bật ra'} hơn ngày thường.")
        elif trai:
            them = "Chỗ này vốn đang vướng, hôm nay là dịp gỡ bớt." if tone > 0 else \
                f"Nhờ có sẵn lộc của {' và '.join(trai)} đỡ lại, thường chỉ chậm chứ không hỏng."
        mo, muc_do, bo_cau, (k, so) = y(cung, tone), min(3, 1 + len(san) + (p == p0)), ("thuan" if tone > 0 else "giu"), cua(cung)
        if cung_cho:
            nhan, mo = "Vừa thuận vừa vướng", f"{y(cung, 1)[:-1]}, nhưng cũng {mo[:1].lower()}{mo[1:]}"
        elif tone > 0 and k < 45:       # có lộc của ngày nhưng cả mảng vẫn yếu: không gọi là thuận
            nhan, tone, muc_do, bo_cau = "Yếu nhưng có lộc đỡ", 0, 1, "binh"
            mo, them = f"Cả ngày mảng này vẫn yếu{so}, lộc của ngày chỉ đỡ được một phần. Nên làm việc nhỏ, chưa nên dồn sức.", ""
        elif tone < 0 and k >= 55:      # Hóa Kỵ của ngày rơi vào mảng đang tốt: chỉ là điều cần để ý
            nhan, muc_do = "Tốt nhưng cần để ý", 1
            mo, them = f"Cả ngày mảng này vẫn tốt{so}, chỉ lưu ý: {mo[:1].lower()}{mo[1:]}", "" if san else them
        out.append({"loai": loai, "nhan": nhan, "ten": cau(bo(cung)["o"]), "ngan": cau(bo(cung)["ngan"]), "cung": cung, "pos": p, "tone": tone,
                    "muc": muc_do, "gio": luc(p, tone or 1), "y": mo + (f" {them}" if them else ""),
                    "lam": chon(cung, bo_cau, None if bo_cau == "binh" else (loai, sao)),
                    "can_cu": f"Ngày can {CAN[t['can']]} làm {sao} hóa {h.split()[1]}" + (f" và {hoa['Hóa Lộc'][0]} hóa Lộc, cả hai đều" if cung_cho else ", sao này")
                              + f" ở cung {cung} của bạn"})
    for x in out:
        x["muc_chu"] = MUC[x["muc"]]
    return out


def _mang_ngay(chart: Chart, dn: DiemNgay, can: int, p0: int, hc: HoanCanh) -> list[dict]:
    """Điểm từng mảng trong ngày: cung xoay theo vận ngày và cung gốc cùng tên, như cách xem vận tháng."""
    out = []
    for key, (ten, cung) in MANG.items():
        if hc.tre and key in ("tien", "tinh_cam") or hc.be and key == "cong_viec":
            continue
        xoay, goc = m12(p0 + CUNG.index(cung)), chart.pos_of_cung(cung)
        diem = _diem_cung(chart, dn, can, p0, cung)
        out.append({"key": key, "ten": hc.ten_mang(key, ten), "score": diem, "rating": _label(diem),
                    "sao": [f"{s} hóa {h.split()[1]}" for h, s, p in dn.tu_hoa(can) if p in (xoay, goc)]})
    return out


def trai_lich(score: int, viec: dict, co: list[str]) -> str | None:
    """Vận riêng tốt mà không việc nào thật hợp: vì điều gì trên lịch («» là không do lịch). None: không phải trường hợp này."""
    if viec["noi"] or _label(score) not in ("Rất thuận", "Thuận"):
        return None
    return next((f"ngày {x}" for x in co if x != "xung tuổi bạn"), viec["can"])


def viec_chinh(viec: dict) -> list[dict]:
    """Việc hợp trong ngày, đáng nói nhất trước: tới hẹn, rồi đúng ngày hợp nhất của đợt, rồi việc chính, rồi điểm.
    Câu đầu trang và thông báo sáng dùng chung thứ tự này để cùng nêu một việc."""
    return sorted(viec["nen"], key=lambda x: (not x["hen"], not (x["dinh"] and x["chinh"]), not x["chinh"], -x["diem"]))


def _chot(score: int, viec: dict, co: list[str], nep: str, hc: HoanCanh) -> str:
    """Câu đầu trang: ngày thế nào, rồi nêu thẳng việc đáng làm nhất, giờ làm, và việc chưa nên làm."""
    trai, muc = trai_lich(score, viec, co), _label(score)
    if trai is not None:
        cau = ["Vận riêng của bạn tốt, nhưng " + (f"theo lịch thì vướng {trai} nên chưa việc nào thật hợp" if trai else "chưa việc nào nổi hẳn lên")]
    else:
        kieng = " và ".join(x if x == "xung tuổi bạn" else f"là ngày {x}" for x in co)
        cau = [{"Rất thuận": "Vận riêng của bạn rất tốt", "Thuận": "Vận riêng của bạn tốt", "Bình": "Ngày bình thường",
                "Cần thận trọng": "Ngày nên đi chậm", "Khó": "Ngày khó, giữ là chính"}[muc]
               + (f", {'lại' if score < 45 else 'nhưng'} {kieng} nên {'giữ nếp quen cho bé' if hc.be else 'kiêng ' + hc.viec_gac}" if co else "")]
    nen = viec_chinh(viec)
    if nen:
        x = next((v for v in nen if not (v["gio"] and v["gio"]["qua"])), nen[0])        # giờ tốt của việc đầu đã qua thì nêu việc còn kịp
        gio = x["gio"] if x["gio"] and not x["gio"]["kem"] else None
        nhan = "Khá nhất" if not viec["noi"] else "Còn kịp" if x is not nen[0] else "Vẫn hợp" if score < 45 else "Hợp nhất"
        cau.append(f"{nhan}: {x['goi']}" + (f" ({gio['khung']}{', đã qua' if gio['qua'] else ''})" if gio else ""))
    elif trai is None:
        cau.append("Không có việc nào thật nổi")
    if viec["cho"]:
        cau.append("Chưa nên: " + "; ".join(x["goi"] for x in viec["cho"][:2]))
    elif not nen:
        cau.append(nep[:1].upper() + nep[1:])
    return ". ".join(cau) + "."


def _thang_hom_nay(thang: list[dict], mang: list[dict]) -> str:
    """Mảng mạnh nhất tháng mà hôm nay lại yếu (hoặc ngược lại) thì nói rõ, để hai con số không đọc thành trái nhau."""
    nay = {x["key"]: x for x in mang}
    tot, kem = max(thang, key=lambda x: x["score"]), min(thang, key=lambda x: x["score"])
    if tot["score"] >= 55 and (x := nay.get(tot["key"])) and x["score"] < 45:
        return f" Riêng hôm nay {x['ten'].lower()} yếu ({x['score']}), việc ấy để ngày khác."
    if kem["score"] < 45 and (x := nay.get(kem["key"])) and x["score"] >= 58:
        return f" Riêng hôm nay {x['ten'].lower()} khá hơn ({x['score']})."
    return ""


def _tom_mang(mang: list[dict], score: int, co_viec: bool) -> str:
    if not mang:
        return ""
    trai = loi_trai(score, [x["score"] for x in mang], "hôm nay", *(["nên chỉ chọn đúng việc và giờ đã gợi ý ở trên"] if co_viec else []))
    tot, kem = max(mang, key=lambda x: x["score"]), min(mang, key=lambda x: x["score"])
    if tot["score"] - kem["score"] < 8:
        return trai + "Các mảng hôm nay khá đều nhau."
    return (f"{trai}{'Mạnh nhất là' if tot['score'] >= 55 else 'Đỡ nhất là'} {tot['ten'].lower()} ({tot['score']}), "
            f"{'cần giữ nhất là' if kem['score'] < 45 else 'yếu hơn cả là'} {kem['ten'].lower()} ({kem['score']}).")


def day_summary(chart: Chart, d: date, vn: ViecNgay | None = None, ctx: Context | None = None, gio_nay: int | None = None) -> dict:
    """vn: giữ lại phần tính chung khi hỏi nhiều ngày liền. gio_nay: giờ hiện tại, chỉ truyền khi d là hôm nay."""
    vn = vn or ViecNgay(chart, ctx)
    day, t, dn = vn.lr.ngay(d)
    hc = vn.hoan_canh(d)
    score = day["score"] if day else 50
    reasons, avoid = [], []
    xung = LUC_XUNG[t["chi"]] == chart.year_chi
    viec = vn.viec(d, gio_nay) if day else {"nen": [], "noi": False, "cho": [], "duoc": [], "kem": [], "nghi": False, "can": "", "ket": {}, "can_than": None}
    viec |= {"nep": hc.nep(d), "xuat_hanh": vn.xuat_hanh(d, tu_gio(gio_nay)) if day else None}
    luan = _luan(chart, d, t, day, dn, hc, viec["ket"], viec_kem(vn, d, viec["ket"]), vn.cac_gio(d)) if day else []
    if xung:
        score = personal_day_score(score, True)
        nang = CAN_XUNG.get(t["can"]) == chart.year_can
        reasons.append({"text": f"Ngày {CAN[t['can']]} {CHI[t['chi']]} {'thiên khắc địa xung' if nang else 'xung'} với tuổi "
                                f"{CAN[chart.year_can]} {CHI[chart.year_chi]} của bạn, nên dễ gặp trục trặc, va chạm.", "tone": -1})
        avoid.append("Tránh bắt đầu việc mới hay tranh cãi gay gắt" if hc.tre else "Tránh khởi sự việc lớn, ký kết quan trọng hay tranh luận gay gắt")
    elif tam_hop_group(t["chi"]) == tam_hop_group(chart.year_chi) or LUC_HOP[t["chi"]] == chart.year_chi:
        reasons.append({"text": f"Ngày {CHI[t['chi']]} hợp tuổi {CHI[chart.year_chi]} của bạn, nên việc nào xét cho ngày này cũng được cộng điểm.", "tone": 1})
    reasons += [{"text": f"**{x['ten']}**: {x['y']} ({x['can_cu']}.)", "tone": x["tone"], "pos": x["pos"]} for x in luan]
    nang = sorted(luan, key=lambda x: -x["muc"])
    do = [x["lam"] for x in nang if x["tone"] >= 0]
    avoid += [x["lam"] for x in nang if x["tone"] < 0]
    if t["tam_nuong"] or t["nguyet_ky"]:
        avoid.append(f"{ngay_am(t['lunar'].day)} âm lịch là ngày "
                     f"{'Tam Nương' if t['tam_nuong'] else 'Nguyệt Kỵ'} — dân gian kiêng khởi sự {hc.viec_gac}")
    mang = _mang_ngay(chart, dn, t["can"], day["pos"], hc) if day else []
    co = [x for x, on in (("xung tuổi bạn", xung), ("Tam Nương", t["tam_nuong"]), ("Nguyệt Kỵ", t["nguyet_ky"])) if on]
    out = {"date": d.isoformat(), "score": score, "rating": _label(score), "t": t, "co": co, "ghi": hc.ghi,
            "le": ten_ngay(d), "chot": _chot(score, viec, co, hc.nep(d), hc), "tom_mang": _tom_mang(mang, score, bool(viec["nen"])), "viec": viec, "luan": luan, "mang": mang,
            "reasons": reasons, "do": list(dict.fromkeys(do))[:3], "avoid": list(dict.fromkeys(avoid))[:3],
            "cung": day["cung"] if day else None, "pos": day["pos"] if day else None}
    return {k: v if k in ("t", "co") else cho_be(v) for k, v in out.items()} if hc.be else out


def today_report(chart: Chart, d: date, now_hour: int | None = None, ctx: Context | None = None, nho: list[NgayNho] = ()) -> dict:
    """now_hour: giờ hiện tại của người xem, chỉ truyền khi d đúng là hôm nay. nho: các mục trong Lịch, để không xếp việc vào giờ đã bận."""
    vn = ViecNgay(chart, ctx, bang_ghi(nho, d, HEN_XA))
    s = day_summary(chart, d, vn, ctx, now_hour)
    t = s.pop("t")
    lun = t["lunar"]
    hours = good_hours(t["chi"], [chart.year_chi])
    cur_chi = ((now_hour + 1) // 2) % 12 if now_hour is not None else None
    for h in hours:
        h["now"] = cur_chi is not None and h["chi"] == CHI[cur_chi]
    month = next((m for m in van_thang(chart, lun.year, ctx)["months"] if m["month"] == lun.month and m["leap"] == lun.leap), None)
    week = []
    for i in range(7):
        dd = d + timedelta(days=i)
        ws = day_summary(chart, dd, vn, ctx)
        wt = ws["t"]
        week.append({"date": dd.isoformat(), "weekday": THU_NGAN[dd.weekday()],
                     "lunar": f"{wt['lunar'].day}/{wt['lunar'].month}", "score": ws["score"], "rating": ws["rating"]})
    best = max(week[1:], key=lambda x: x["score"])
    gio = vn.gio(d, s["viec"], now_hour) if s["cung"] else []
    s["viec"].pop("ket")
    if s["ghi"]:
        s["co"] = cho_be(s["co"])
    return {
        **s,
        "weekday": THU[d.weekday()],
        "lunar": {"day": lun.day, "month": lun.month, "year": lun.year, "leap": lun.leap,
                  "text": f"{lun.day}/{lun.month}{' nhuận' if lun.leap else ''} năm {CAN[(lun.year + 6) % 10]} {CHI[(lun.year + 8) % 12]}"},
        "can_chi": f"{CAN[t['can']]} {CHI[t['chi']]}",
        "lich": {"than": t["than"], "hoang_dao": t["hoang_dao"], "truc": t["truc"],
                 "tam_nuong": t["tam_nuong"], "nguyet_ky": t["nguyet_ky"],
                 "hy_than": HY_THAN[t["can"]]},
        "hours": hours, "gio": gio, "hoi": vn.hoan_canh(d).con_thieu(),
        "month": {"label": month["label"], "score": month["score"], "rating": month["rating"],
                  "chot": month["chot"].split(". ", 1)[-1] + _thang_hom_nay(month["mang"], s["mang"])} if month else None,
        "week": week, "best_next": best, "tuan_viec": vn.tuan(d, gio_nay=now_hour),
        "cat_toc": haircut_today(chart, d),
    }
