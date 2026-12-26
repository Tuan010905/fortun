"""Cách cục ở cung Mệnh: mỗi cách là một hàm trả về {sao: cung} nếu đủ điều kiện, không thì None.

Điều kiện theo Tử Vi Đẩu Số Toàn Thư và hai bảng cách cục đối chiếu ngày 26/12/2026 (xem docs/KIEM_DUYET.md).
Tên, lời giải và việc nên làm nằm ở knowledge/cach_cuc.yaml, cùng mã.
"""
from __future__ import annotations

from typing import Callable

from .constants import m12

SANG = {"M", "V", "Đ"}
CAT = ["Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt"]
SAT = ["Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp"]
KHONG = ["Tuần", "Triệt", "Thiên Không", "Địa Không"]
BA_HOA = ["Hóa Lộc", "Hóa Quyền", "Hóa Khoa"]


def _tp(pos):
    return [m12(pos), m12(pos + 4), m12(pos + 8), m12(pos + 6)]


def _tim(a, cho, sao):
    ra = {}
    for p in cho:
        for s in sao:
            if a.has(p, s):
                ra.setdefault(s, m12(p))
    return ra


def _du(a, cho, sao):
    ra = _tim(a, cho, sao)
    return ra if len(ra) == len(sao) else None


def _cung(a, pos, sao, tai=None):
    """Mọi sao cùng ở Mệnh, và Mệnh ở một trong các cung «tai» nếu có."""
    if tai is not None and m12(pos) not in tai:
        return None
    return _du(a, [pos], sao)


def _co_o_menh(a, pos, ra):
    return ra if ra and any(p == m12(pos) for p in ra.values()) else None


# ---------------- Điều kiện từng cách ----------------
def co_nguyet_dong_luong(a, pos):
    """Phải «hội tề tứ tinh», thiếu một sao là không thành; mạnh nhất khi Mệnh ở Dần, Thân."""
    return _co_o_menh(a, pos, _du(a, _tp(pos), ["Thiên Cơ", "Thái Âm", "Thiên Đồng", "Thiên Lương"]))


def nhat_nguyet(a, pos, sang: bool):
    ra = _du(a, _tp(pos), ["Thái Dương", "Thái Âm"])
    if not ra or ra["Thái Dương"] == ra["Thái Âm"]:         # cùng cung Sửu, Mùi là cách khác: «thủ Mệnh không bằng chiếu Mệnh»
        return None
    muc = [a.bright(p, s) for s, p in ra.items()]
    return ra if (all(m in SANG for m in muc) if sang else all(m == "H" for m in muc)) else None


def minh_chau_xuat_hai(a, pos):
    if m12(pos) == 7 and not a.main_stars(pos) and a.where("Thái Dương") == 3 and a.where("Thái Âm") == 11:
        return {"Thái Dương": 3, "Thái Âm": 11}
    return None


def thach_trung_an_ngoc(a, pos):
    ra = _cung(a, pos, ["Cự Môn"], {0, 6})
    hoa = _tim(a, [pos], BA_HOA)
    return {**ra, **hoa} if ra and hoa else None


def duong_luong_xuong_loc(a, pos):
    ra, loc = _du(a, _tp(pos), ["Thái Dương", "Thiên Lương", "Văn Xương"]), _tim(a, _tp(pos), ["Lộc Tồn", "Hóa Lộc"])
    return {**ra, **loc} if ra and loc else None


def quan_than_khanh_hoi(a, pos):
    ra = _du(a, _tp(pos), ["Tả Phù", "Hữu Bật"])
    return {"Tử Vi": m12(pos), **ra} if ra and a.has(pos, "Tử Vi") else None


def hung_tu_trieu_nguyen(a, pos):
    """Toàn Thư: Liêm Trinh ở Thân, Mùi «vô sát» mới thành cách, có sát tinh thì bình thường."""
    return None if _tim(a, [pos], SAT) else _cung(a, pos, ["Liêm Trinh"], {7, 8})


def tam_hoa_lien_chau(a, pos):
    ra = {h: a.where(h) for h in BA_HOA}
    return ra if set(ra.values()) == {m12(pos - 1), m12(pos), m12(pos + 1)} else None


def thien_at_cung_menh(a, pos):
    return _co_o_menh(a, pos, _du(a, _tp(pos), ["Thiên Khôi", "Thiên Việt"]))


def khoi_viet_hoi(a, pos):
    return None if thien_at_cung_menh(a, pos) else _du(a, _tp(pos), ["Thiên Khôi", "Thiên Việt"])


def loc_ma_giao_tri(a, pos):
    ma, loc = _tim(a, _tp(pos), ["Thiên Mã"]), _tim(a, _tp(pos), ["Lộc Tồn", "Hóa Lộc"])
    return {**loc, **ma} if ma and loc else None


def loc_ton_thu_menh(a, pos):
    """Lộc Tồn ở đâu cũng bị Kình Dương, Đà La kẹp, nên riêng thế này không phải cách xấu."""
    return {"Lộc Tồn": m12(pos), "Kình Dương": a.where("Kình Dương"), "Đà La": a.where("Đà La")} if a.has(pos, "Lộc Tồn") else None


def kinh_da_giap_ky(a, pos):
    ky = _tim(a, [pos, pos + 6], ["Hóa Kỵ"])
    ra = loc_ton_thu_menh(a, pos)
    return {**ra, **ky} if ra and ky else None


def khong_kiep_giap(a, pos):
    ra = {s: a.where(s) for s in ("Địa Không", "Địa Kiếp")}
    return ra if set(ra.values()) == {m12(pos - 1), m12(pos + 1)} else None


def linh_xuong_da_vu(a, pos):
    return _du(a, _tp(pos), ["Vũ Khúc", "Linh Tinh", "Văn Xương", "Đà La"]) if a.has(pos, "Vũ Khúc") else None


def ma_dau_doi_kiem(a, pos):
    """Kình Dương ở Ngọ phải đi với Đồng Âm hoặc Tham Lang; đứng riêng thì chỉ là Kình Dương hãm địa."""
    return _cung(a, pos, ["Kình Dương", "Thiên Đồng", "Thái Âm"], {6}) or _cung(a, pos, ["Kình Dương", "Tham Lang"], {6})


def vo_chinh_dieu_tam_khong(a, pos):
    if a.main_stars(pos):
        return None
    ra = _co_o_menh(a, pos, _tim(a, [pos, pos + 4, pos + 8], KHONG))
    return ra if ra and len(ra) >= 3 else None


def _it_nhat(sao, n, tp=True):
    def f(a, pos):
        ra = _tim(a, _tp(pos) if tp else [pos], sao)
        return ra if len(ra) >= n else None
    return f


def _tai_menh(sao, tai=None):
    return lambda a, pos: _cung(a, pos, sao, tai)


def _chieu(sao):
    return lambda a, pos: _du(a, _tp(pos), sao)


CachFn = Callable[..., "dict | None"]
# Thứ tự hiện ra: cách đặt tên theo vị trí sao trước, cách gom nhiều sao sau, điều cần giữ cuối cùng
CACH: dict[str, CachFn] = {
    "cuc_huong_ly_minh": _tai_menh(["Tử Vi"], {6}),
    "tu_phu_dong_cung": _tai_menh(["Tử Vi", "Thiên Phủ"]),
    "tu_phu_vu_tuong": _chieu(["Tử Vi", "Thiên Phủ", "Vũ Khúc", "Thiên Tướng"]),
    "sat_pha_tham": lambda a, pos: _co_o_menh(a, pos, _du(a, _tp(pos), ["Thất Sát", "Phá Quân", "Tham Lang"])),
    "co_nguyet_dong_luong": co_nguyet_dong_luong,
    "minh_chau_xuat_hai": minh_chau_xuat_hai,
    "nhat_nguyet_tinh_minh": lambda a, pos: nhat_nguyet(a, pos, True),
    "nhat_nguyet_phan_boi": lambda a, pos: nhat_nguyet(a, pos, False),
    "nhat_chieu_loi_mon": _tai_menh(["Thái Dương"], {3}),
    "kim_xan_quang_huy": _tai_menh(["Thái Dương"], {6}),
    "nguyet_lang_thien_mon": _tai_menh(["Thái Âm"], {11}),
    "thuy_trung_que_ngac": _tai_menh(["Thái Âm"], {0}),
    "nhat_nguyet_dong_cung": _tai_menh(["Thái Dương", "Thái Âm"], {1, 7}),
    "thach_trung_an_ngoc": thach_trung_an_ngoc,
    "that_sat_trieu_dau": _tai_menh(["Thất Sát"], {0, 2, 6, 8}),
    "tham_vu_dong_hanh": _tai_menh(["Tham Lang", "Vũ Khúc"], {1, 7}),
    "cu_nhat_dan": _tai_menh(["Cự Môn", "Thái Dương"], {2}),
    "cu_nhat_than": _tai_menh(["Cự Môn", "Thái Dương"], {8}),
    "cu_co_mao": _tai_menh(["Cự Môn", "Thiên Cơ"], {3}),
    "duong_luong_xuong_loc": duong_luong_xuong_loc,
    "quan_than_khanh_hoi": quan_than_khanh_hoi,
    "phu_tuong_trieu_vien": lambda a, pos: _du(a, _tp(pos)[1:], ["Thiên Phủ", "Thiên Tướng"]),
    "hung_tu_trieu_nguyen": hung_tu_trieu_nguyen,
    "tu_tham_mao_dau": _tai_menh(["Tử Vi", "Tham Lang"], {3, 9}),
    "tu_pha_suu_mui": _tai_menh(["Tử Vi", "Phá Quân"], {1, 7}),
    "ma_dau_doi_kiem": ma_dau_doi_kiem,
    "khoa_quyen_loc_cung": _chieu(BA_HOA),
    "tam_hoa_lien_chau": tam_hoa_lien_chau,
    "song_loc": _chieu(["Lộc Tồn", "Hóa Lộc"]),
    "loc_ma_giao_tri": loc_ma_giao_tri,
    "xuong_khuc_hoi": _chieu(["Văn Xương", "Văn Khúc"]),
    "ta_huu_hoi": _chieu(["Tả Phù", "Hữu Bật"]),
    "thien_at_cung_menh": thien_at_cung_menh,
    "khoi_viet_hoi": khoi_viet_hoi,
    "cat_tinh_hoi_tu": _it_nhat(CAT, 4),
    "loc_ton_thu_menh": loc_ton_thu_menh,
    "dao_hoa_menh": _it_nhat(["Đào Hoa", "Hồng Loan", "Thiên Riêu", "Thiên Hỷ"], 2, tp=False),
    "vo_chinh_dieu_tam_khong": vo_chinh_dieu_tam_khong,
    "kinh_da_giap_ky": kinh_da_giap_ky,
    "khong_kiep_giap": khong_kiep_giap,
    "khong_kiep_thu_menh": _it_nhat(["Địa Không", "Địa Kiếp"], 1, tp=False),
    "linh_xuong_da_vu": linh_xuong_da_vu,
    "liem_tham_ti_hoi": _tai_menh(["Liêm Trinh", "Tham Lang"], {5, 11}),
    "cu_ky_menh": _tai_menh(["Cự Môn", "Hóa Kỵ"]),
    "sat_tinh_hoi_tu": _it_nhat(SAT, 3),
}
# cách riêng đã nói thì thôi nhắc cách chung của nó
THAY = {"minh_chau_xuat_hai": {"nhat_nguyet_tinh_minh"}, "tu_phu_dong_cung": {"tu_phu_vu_tuong"},
        "quan_than_khanh_hoi": {"ta_huu_hoi"}, "kinh_da_giap_ky": {"loc_ton_thu_menh"}}
CAP_CAT = {"xuong_khuc_hoi", "ta_huu_hoi", "thien_at_cung_menh", "khoi_viet_hoi", "quan_than_khanh_hoi"}
MIEN = {"nguyet_lang_thien_mon": {"Hóa Kỵ"}, "tham_vu_dong_hanh": {"Hỏa Tinh", "Linh Tinh"}}      # sao không phá được cách này
CACH_LOC = {"song_loc", "loc_ma_giao_tri"}
BAN_NGAY, BAN_DEM = {4, 5, 6, 7, 8}, {10, 11, 0, 1}                                                # bỏ giờ rạng sáng và chập tối


def _luu_y(a, pos, ma, loai) -> tuple[list[str], str]:
    """Sao làm cách này yếu đi, kèm câu nói rõ vì sao."""
    if loai <= 0:
        return [], ""
    mien = MIEN.get(ma, set())
    pha = [s for s in SAT[:4] if a.has(pos, s) and a.bright(pos, s) not in SANG and s not in mien]
    pha += [s for s in (*SAT[4:], "Hóa Kỵ") if a.has(pos, s) and s not in mien]
    if ma in CACH_LOC:
        ko = list(_tim(a, _tp(pos), SAT[4:]))
        if ko:
            return ko, f"Có {', '.join(ko)} chiếu vào nên làm ra mà khó giữ."
    if pha:
        return pha, f"Có {', '.join(pha)} ở Mệnh nên cách này yếu đi."
    gio = a.c.hour_chi
    if ma == "nhat_chieu_loi_mon" and gio in BAN_DEM:
        return [], "Sách tính cho người sinh ban ngày, bạn sinh ban đêm nên nhẹ hơn."
    if ma == "nguyet_lang_thien_mon" and gio in BAN_NGAY:
        return [], "Sách tính cho người sinh ban đêm, bạn sinh ban ngày nên nhẹ hơn."
    return [], ""


def _gom(a, pos, bang: dict, ra: dict, loai: int) -> tuple[str, str]:
    """Lời giải của cách gom nhiều sao: kể đúng sao đang có, sao ở ngay Mệnh đứng trước."""
    xep = sorted(ra, key=lambda s: ra[s] != m12(pos))
    ke = ", ".join(f"{s} ({bang[s][0]})" for s in xep)
    return f"Có {len(ra)} sao {'tốt' if loai > 0 else 'dữ'} ở Mệnh hoặc chiếu về: {ke}.", "; ".join(bang[s][1] for s in xep[:2])


def _can_cu(a, ra: dict) -> str:
    cho: dict[int, list[str]] = {}
    for s, p in ra.items():
        cho.setdefault(p, []).append(s)
    return "; ".join(f"{', '.join(ss)} ở {a.c.palaces[p].name}" for p, ss in cho.items())


def detect_patterns(a, pos: int) -> list[dict]:
    from .interpret import kb
    kho = kb()["cach_cuc"]
    co = {ma: ra for ma, fn in CACH.items() if (ra := fn(a, pos))}
    bo = set().union(*(THAY.get(ma, set()) for ma in co))
    if len(CAP_CAT & co.keys()) >= 2:
        bo.add("cat_tinh_hoi_tu")
    out = []
    for ma, ra in co.items():
        if ma in bo:
            continue
        d = kho["cach"][ma]
        nghia, nen = (d["nghia"], d["nen"]) if "nghia" in d else _gom(a, pos, kho["cat" if d["loai"] > 0 else "sat"], ra, d["loai"])
        pha, luu_y = _luu_y(a, pos, ma, d["loai"])
        out.append({"id": ma, "name": d["ten"], "polarity": d["loai"], "meaning": nghia, "nen": nen,
                    "stars": list(ra), "positions": sorted(set(ra.values())), "can_cu": _can_cu(a, ra), "broken_by": pha, "note": luu_y})
    return out
