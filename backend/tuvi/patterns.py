"""Thư viện cách cục. Mỗi cách cục là một hàm luật trả về căn cứ nếu thỏa.

Thêm cách cục mới: viết hàm nhận (Analyzer, pos) và trả về list vị trí/sao làm căn cứ
hoặc None, rồi khai báo trong PATTERNS.
"""
from __future__ import annotations

from typing import Callable

from .constants import m12

GOOD = {"M", "V", "Đ"}


def _tp(pos):
    return [m12(pos), m12(pos + 4), m12(pos + 8), m12(pos + 6)]


def _stars_in(a, positions, stars):
    hit = {}
    for p in positions:
        for s in stars:
            if a.has(p, s):
                hit.setdefault(s, p)
    return hit


def _all_in_tp(a, pos, stars):
    hit = _stars_in(a, _tp(pos), stars)
    return hit if len(hit) == len(stars) else None


def _same(a, pos, stars, at=None):
    if at is not None and m12(pos) not in at:
        return None
    if all(a.has(pos, s) for s in stars):
        return {s: m12(pos) for s in stars}
    return None


# ---- định nghĩa các hàm luật ----
def tu_phu_dong_cung(a, pos):
    return _same(a, pos, ["Tử Vi", "Thiên Phủ"])


def tu_phu_vu_tuong(a, pos):
    return _all_in_tp(a, pos, ["Tử Vi", "Thiên Phủ", "Vũ Khúc", "Thiên Tướng"])


def sat_pha_tham(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thất Sát", "Phá Quân", "Tham Lang"])
    return hit if len(hit) == 3 and any(a.has(pos, s) for s in hit) else None


def co_nguyet_dong_luong(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thiên Cơ", "Thái Âm", "Thiên Đồng", "Thiên Lương"])
    return hit if len(hit) >= 3 and any(a.has(pos, s) for s in hit) else None


def nhat_nguyet_tinh_minh(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thái Dương", "Thái Âm"])
    if len(hit) == 2 and a.bright(hit["Thái Dương"], "Thái Dương") in GOOD and \
            a.bright(hit["Thái Âm"], "Thái Âm") in GOOD:
        return hit
    return None


def nhat_nguyet_phan_boi(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thái Dương", "Thái Âm"])
    if len(hit) == 2 and a.bright(hit["Thái Dương"], "Thái Dương") == "H" and \
            a.bright(hit["Thái Âm"], "Thái Âm") == "H":
        return hit
    return None


def nhat_chieu_loi_mon(a, pos):
    return _same(a, pos, ["Thái Dương"], at={3})


def kim_xan_quang_huy(a, pos):
    return _same(a, pos, ["Thái Dương"], at={6})


def nguyet_lang_thien_mon(a, pos):
    return _same(a, pos, ["Thái Âm"], at={11})


def thuy_trung_que_ngac(a, pos):
    return _same(a, pos, ["Thái Âm"], at={0})


def minh_chau_xuat_hai(a, pos):
    if m12(pos) == 7 and not a.main_stars(pos) and a.where("Thái Dương") == 3 and a.where("Thái Âm") == 11:
        return {"Thái Dương": 3, "Thái Âm": 11}
    return None


def nhat_nguyet_dong_cung(a, pos):
    return _same(a, pos, ["Thái Dương", "Thái Âm"], at={1, 7})


def thach_trung_an_ngoc(a, pos):
    if m12(pos) in (0, 6) and a.has(pos, "Cự Môn"):
        for h in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa"):
            if a.has(pos, h):
                return {"Cự Môn": m12(pos), h: m12(pos)}
    return None


def that_sat_trieu_dau(a, pos):
    return _same(a, pos, ["Thất Sát"], at={2, 8})


def that_sat_nguong_dau(a, pos):
    return _same(a, pos, ["Thất Sát"], at={0, 6})


def tham_vu_dong_hanh(a, pos):
    return _same(a, pos, ["Tham Lang", "Vũ Khúc"], at={1, 7})


def cu_nhat_dan(a, pos):
    return _same(a, pos, ["Cự Môn", "Thái Dương"], at={2})


def cu_nhat_than(a, pos):
    return _same(a, pos, ["Cự Môn", "Thái Dương"], at={8})


def duong_luong_xuong_loc(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thái Dương", "Thiên Lương", "Văn Xương"])
    loc = _stars_in(a, _tp(pos), ["Lộc Tồn", "Hóa Lộc"])
    if len(hit) == 3 and loc:
        hit.update(loc)
        return hit
    return None


def quan_than_khanh_hoi(a, pos):
    if not a.has(pos, "Tử Vi"):
        return None
    hit = _stars_in(a, _tp(pos), ["Tả Phù", "Hữu Bật"])
    if len(hit) == 2:
        hit["Tử Vi"] = m12(pos)
        return hit
    return None


def phu_tuong_trieu_vien(a, pos):
    hit = _stars_in(a, _tp(pos)[1:], ["Thiên Phủ", "Thiên Tướng"])
    return hit if len(hit) == 2 else None


def xuong_khuc_hoi(a, pos):
    hit = _stars_in(a, _tp(pos), ["Văn Xương", "Văn Khúc"])
    return hit if len(hit) == 2 else None


def ta_huu_hoi(a, pos):
    hit = _stars_in(a, _tp(pos), ["Tả Phù", "Hữu Bật"])
    return hit if len(hit) == 2 else None


def khoi_viet_hoi(a, pos):
    hit = _stars_in(a, _tp(pos), ["Thiên Khôi", "Thiên Việt"])
    return hit if len(hit) == 2 else None


def loc_ma_giao_tri(a, pos):
    ma = _stars_in(a, _tp(pos), ["Thiên Mã"])
    loc = _stars_in(a, _tp(pos), ["Lộc Tồn", "Hóa Lộc"])
    if ma and loc:
        return {**ma, **loc}
    return None


def song_loc(a, pos):
    hit = _stars_in(a, _tp(pos), ["Lộc Tồn", "Hóa Lộc"])
    return hit if len(hit) == 2 else None


def tam_hoa_lien_chau(a, pos):
    return _all_in_tp(a, pos, ["Hóa Lộc", "Hóa Quyền", "Hóa Khoa"])


def kinh_da_giap_menh(a, pos):
    l, r = m12(pos - 1), m12(pos + 1)
    if (a.has(l, "Kình Dương") and a.has(r, "Đà La")) or (a.has(l, "Đà La") and a.has(r, "Kình Dương")):
        return {"Kình Dương": a.where("Kình Dương"), "Đà La": a.where("Đà La")}
    return None


def khong_kiep_giap(a, pos):
    l, r = m12(pos - 1), m12(pos + 1)
    if {a.where("Địa Không"), a.where("Địa Kiếp")} == {l, r}:
        return {"Địa Không": a.where("Địa Không"), "Địa Kiếp": a.where("Địa Kiếp")}
    return None


def kinh_da_giap_ky(a, pos):
    return _same(a, pos, ["Lộc Tồn", "Hóa Kỵ"])


def khong_kiep_thu_menh(a, pos):
    hit = _stars_in(a, [pos], ["Địa Không", "Địa Kiếp"])
    return hit or None


def linh_xuong_da_vu(a, pos):
    return _all_in_tp(a, pos, ["Linh Tinh", "Văn Xương", "Đà La", "Vũ Khúc"])


def ma_dau_doi_tien(a, pos):
    return _same(a, pos, ["Kình Dương"], at={6})


def liem_tham_ti_hoi(a, pos):
    return _same(a, pos, ["Liêm Trinh", "Tham Lang"], at={5, 11})


def tu_tham_mao_dau(a, pos):
    return _same(a, pos, ["Tử Vi", "Tham Lang"], at={3, 9})


def tu_pha_suu_mui(a, pos):
    return _same(a, pos, ["Tử Vi", "Phá Quân"], at={1, 7})


def cu_ky_menh(a, pos):
    return _same(a, pos, ["Cự Môn", "Hóa Kỵ"])


def hung_tu_trieu_nguyen(a, pos):
    return _same(a, pos, ["Liêm Trinh"], at={2, 8})


def vo_chinh_dieu_tam_khong(a, pos):
    if a.main_stars(pos):
        return None
    k = [s for s in ("Tuần", "Triệt", "Địa Không", "Thiên Không") if a.has(pos, s)]
    return {s: m12(pos) for s in k} if len(k) >= 2 else None


def sat_tinh_hoi_tu(a, pos):
    from .analysis import LUC_SAT
    hit = _stars_in(a, _tp(pos), LUC_SAT)
    return hit if len(hit) >= 3 else None


def cat_tinh_hoi_tu(a, pos):
    from .analysis import LUC_CAT
    hit = _stars_in(a, _tp(pos), LUC_CAT)
    return hit if len(hit) >= 4 else None


def dao_hoa_menh(a, pos):
    hit = _stars_in(a, [pos], ["Đào Hoa", "Hồng Loan", "Thiên Riêu", "Thiên Hỷ"])
    return hit if len(hit) >= 2 else None


PatternFn = Callable[..., dict | None]

# (id, tên, hàm, phân loại: 1 tốt / -1 xấu / 0 trung tính, ý nghĩa ngắn)
PATTERNS: list[tuple[str, str, PatternFn, int, str]] = [
    ("tu_phu_dong_cung", "Tử Phủ đồng cung", tu_phu_dong_cung, 1,
     "Hai đế tinh cùng cung: phong thái vững vàng, có tài tổ chức, cuộc sống ổn định và được nể trọng."),
    ("tu_phu_vu_tuong", "Tử Phủ Vũ Tướng", tu_phu_vu_tuong, 1,
     "Bộ sao quyền quý hội tụ: hợp quản lý, kinh doanh, làm việc trong tổ chức lớn; sự nghiệp có tầm."),
    ("sat_pha_tham", "Sát Phá Tham", sat_pha_tham, 0,
     "Bộ sao của sự thay đổi và khai phá: dám nghĩ dám làm, đời nhiều biến động; thành công nhờ dũng khí "
     "nhưng cần kiểm soát nóng vội."),
    ("co_nguyet_dong_luong", "Cơ Nguyệt Đồng Lương", co_nguyet_dong_luong, 1,
     "Cách của người làm việc trí óc, ổn định: hợp công chức, giáo dục, tham mưu, chuyên môn; ưa an toàn."),
    ("nhat_nguyet_tinh_minh", "Nhật Nguyệt tịnh minh", nhat_nguyet_tinh_minh, 1,
     "Mặt Trời và Mặt Trăng đều sáng: thông minh, quang minh, được quý nhân và danh tiếng."),
    ("nhat_nguyet_phan_boi", "Nhật Nguyệt phản bối", nhat_nguyet_phan_boi, -1,
     "Nhật Nguyệt đều hãm: vất vả hơn người, cần tự lực; nên chú ý mắt, tim mạch và quan hệ với cha mẹ."),
    ("nhat_chieu_loi_mon", "Nhật chiếu lôi môn", nhat_chieu_loi_mon, 1,
     "Thái Dương tại Mão: như mặt trời buổi sớm, công danh hiển đạt, tiếng tăm lan rộng."),
    ("kim_xan_quang_huy", "Kim xán quang huy", kim_xan_quang_huy, 1,
     "Thái Dương tại Ngọ: rực rỡ nhất, có uy, hợp vị trí lãnh đạo; tránh quá cương."),
    ("nguyet_lang_thien_mon", "Nguyệt lãng thiên môn", nguyet_lang_thien_mon, 1,
     "Thái Âm tại Hợi: trăng sáng cửa trời, giàu có, tinh tế, có phúc về điền sản."),
    ("thuy_trung_que_ngac", "Thủy trừng quế ngạc", thuy_trung_que_ngac, 1,
     "Thái Âm tại Tý: thanh nhã, thông minh, có danh và tài."),
    ("minh_chau_xuat_hai", "Minh châu xuất hải", minh_chau_xuat_hai, 1,
     "Mệnh Mùi vô chính diệu, Nhật Mão Nguyệt Hợi chiếu: quý cách, tài hoa, thành danh."),
    ("nhat_nguyet_dong_cung", "Nhật Nguyệt đồng cung", nhat_nguyet_dong_cung, 0,
     "Nhật Nguyệt cùng cung Sửu/Mùi: tính cách hai mặt, đa tài nhưng hay thay đổi; cần Xương Khúc, Tả Hữu."),
    ("thach_trung_an_ngoc", "Thạch trung ẩn ngọc", thach_trung_an_ngoc, 1,
     "Cự Môn Tý/Ngọ gặp Hóa cát: ngọc ẩn trong đá, càng về sau càng phát, thành công nhờ chuyên môn sâu."),
    ("that_sat_trieu_dau", "Thất Sát triều đẩu", that_sat_trieu_dau, 1,
     "Thất Sát tại Dần/Thân: uy quyền, quyết đoán, hợp lãnh đạo, quân sự, kinh doanh mạo hiểm."),
    ("that_sat_nguong_dau", "Thất Sát ngưỡng đẩu", that_sat_nguong_dau, 1,
     "Thất Sát tại Tý/Ngọ: chí lớn, dám làm, có thể lập nghiệp từ hai bàn tay trắng."),
    ("tham_vu_dong_hanh", "Tham Vũ đồng hành", tham_vu_dong_hanh, 1,
     "Tham Lang Vũ Khúc Sửu/Mùi: phát muộn nhưng bền, giỏi kinh doanh tài chính; 'Tham Vũ bất phát thiếu niên nhân'."),
    ("cu_nhat_dan", "Cự Nhật tại Dần", cu_nhat_dan, 1,
     "Cự Môn Thái Dương tại Dần: ăn nói có sức thuyết phục, hợp luật, giáo dục, truyền thông; danh tiếng sớm."),
    ("cu_nhat_than", "Cự Nhật tại Thân", cu_nhat_than, 0,
     "Cự Môn Thái Dương tại Thân: tài ăn nói nhưng dễ vất vả, thị phi; thành công nhờ kiên trì."),
    ("duong_luong_xuong_loc", "Dương Lương Xương Lộc", duong_luong_xuong_loc, 1,
     "Cách thi cử đỗ đạt: học hành tốt, thi cử thuận lợi, hợp học thuật và nghề chuyên môn."),
    ("quan_than_khanh_hoi", "Quân thần khánh hội", quan_than_khanh_hoi, 1,
     "Tử Vi gặp Tả Phù Hữu Bật: vua có bề tôi giúp, được nhiều người ủng hộ, có tài lãnh đạo."),
    ("phu_tuong_trieu_vien", "Phủ Tướng triều viên", phu_tuong_trieu_vien, 1,
     "Thiên Phủ Thiên Tướng chiếu Mệnh: cơm áo đủ đầy, được trọng dụng, đời sống ổn định."),
    ("xuong_khuc_hoi", "Văn Xương Văn Khúc hội chiếu", xuong_khuc_hoi, 1,
     "Thông minh, khéo ăn nói, học vấn tốt, có năng khiếu văn chương nghệ thuật."),
    ("ta_huu_hoi", "Tả Phù Hữu Bật hội chiếu", ta_huu_hoi, 1,
     "Được người giúp đỡ, có trợ thủ đắc lực, hợp làm việc nhóm và quản lý."),
    ("khoi_viet_hoi", "Thiên Ất củng mệnh (Khôi Việt)", khoi_viet_hoi, 1,
     "Gặp quý nhân phù trợ, thi cử và xin việc thuận lợi, hay được cất nhắc."),
    ("loc_ma_giao_tri", "Lộc Mã giao trì", loc_ma_giao_tri, 1,
     "Lộc gặp Mã: tiền tài đến từ sự di chuyển, buôn bán, làm ăn xa; càng năng động càng có lộc."),
    ("song_loc", "Song Lộc", song_loc, 1,
     "Lộc Tồn và Hóa Lộc cùng hội: tài lộc dồi dào, có nhiều nguồn thu."),
    ("tam_hoa_lien_chau", "Tam Hóa liên châu", tam_hoa_lien_chau, 1,
     "Hóa Lộc Quyền Khoa cùng hội: danh – quyền – lộc đủ cả, cách rất quý."),
    ("kinh_da_giap_menh", "Kình Đà giáp Mệnh", kinh_da_giap_menh, -1,
     "Bị kẹp giữa Kình Dương Đà La: dễ chịu áp lực, va chạm, làm việc vất vả; cần mềm mỏng."),
    ("khong_kiep_giap", "Không Kiếp giáp Mệnh", khong_kiep_giap, -1,
     "Không Kiếp kẹp Mệnh: dễ gặp biến cố bất ngờ về tiền bạc; nên thận trọng đầu tư, giữ dự phòng."),
    ("kinh_da_giap_ky", "Kình Đà giáp Kỵ (Lộc phùng Kỵ)", kinh_da_giap_ky, -1,
     "Lộc Tồn gặp Hóa Kỵ, bị Kình Đà kẹp: lộc bị vướng, dễ tranh chấp tiền bạc; cần rõ ràng giấy tờ."),
    ("khong_kiep_thu_menh", "Không Kiếp thủ Mệnh", khong_kiep_thu_menh, -1,
     "Địa Không/Địa Kiếp tại Mệnh: tư duy khác người, sáng tạo, nhưng dễ thăng trầm; hợp nghề kỹ thuật, nghệ thuật."),
    ("linh_xuong_da_vu", "Linh Xương Đà Vũ", linh_xuong_da_vu, -1,
     "Tổ hợp bất lợi: cẩn trọng các hạn có liên quan đến sông nước, tài chính, quyết định nóng vội."),
    ("ma_dau_doi_tien", "Mã đầu đới tiễn", ma_dau_doi_tien, 0,
     "Kình Dương tại Ngọ: uy dũng, hợp nghề quân sự, võ nghiệp; phải trải qua thử thách mới thành."),
    ("liem_tham_ti_hoi", "Liêm Tham Tị Hợi", liem_tham_ti_hoi, -1,
     "Liêm Trinh Tham Lang hãm tại Tị/Hợi: dễ sa vào hưởng thụ, thị phi; cần kỷ luật bản thân."),
    ("tu_tham_mao_dau", "Đào hoa phạm chủ (Tử Tham Mão Dậu)", tu_tham_mao_dau, 0,
     "Tử Vi Tham Lang tại Mão/Dậu: đa tài, đa tình, có sức hút; cần tiết chế để giữ sự nghiệp."),
    ("tu_pha_suu_mui", "Tử Phá Sửu Mùi", tu_pha_suu_mui, 0,
     "Tử Vi Phá Quân tại Sửu/Mùi: có chí cải cách, thích đổi mới, đời có những bước ngoặt lớn."),
    ("cu_ky_menh", "Cự Kỵ đồng cung", cu_ky_menh, -1,
     "Cự Môn gặp Hóa Kỵ: dễ thị phi, hiểu lầm vì lời nói; nên cẩn trọng phát ngôn, giấy tờ."),
    ("hung_tu_trieu_nguyen", "Hùng tú triều nguyên", hung_tu_trieu_nguyen, 1,
     "Liêm Trinh tại Dần/Thân: liêm chính, có năng lực tổ chức, hợp ngành kỷ luật, pháp luật."),
    ("vo_chinh_dieu_tam_khong", "Vô chính diệu đắc Tam Không", vo_chinh_dieu_tam_khong, 1,
     "Mệnh trống gặp các sao Không: tư duy độc lập, linh hoạt, có thể thành công bất ngờ."),
    ("sat_tinh_hoi_tu", "Sát tinh hội tụ", sat_tinh_hoi_tu, -1,
     "Nhiều sát tinh hội chiếu: đời nhiều thử thách, rèn được bản lĩnh; cần chú ý an toàn và sức khỏe."),
    ("cat_tinh_hoi_tu", "Cát tinh hội tụ", cat_tinh_hoi_tu, 1,
     "Nhiều cát tinh hội chiếu: được trợ giúp, gặp may, công việc hanh thông."),
    ("dao_hoa_menh", "Đào hoa tại Mệnh", dao_hoa_menh, 0,
     "Có duyên, có sức hút, hợp nghề giao tiếp, nghệ thuật; tình cảm phong phú, cần chín chắn."),
]


def detect_patterns(a, pos: int) -> list[dict]:
    out = []
    breakers = [s for s in ("Địa Không", "Địa Kiếp", "Hóa Kỵ") if a.has(pos, s)]
    for pid, name, fn, pol, meaning in PATTERNS:
        hit = fn(a, pos)
        if not hit:
            continue
        broken = pol > 0 and bool(breakers) and pid not in ("vo_chinh_dieu_tam_khong",)
        out.append({
            "id": pid, "name": name, "polarity": pol, "meaning": meaning,
            "stars": list(hit.keys()), "positions": sorted({p for p in hit.values() if p is not None}),
            "broken_by": breakers if broken else [],
            "note": f"Bị {', '.join(breakers)} phá cách — giảm tác dụng" if broken else "",
        })
    return out
