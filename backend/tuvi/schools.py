"""Cấu hình trường phái. Các phái khác nhau chủ yếu ở bảng Tứ Hóa."""

# Thứ tự: Lộc, Quyền, Khoa, Kỵ — theo Can năm Giáp..Quý
TU_HOA_NAM_PHAI = [
    ("Liêm Trinh", "Phá Quân", "Vũ Khúc", "Thái Dương"),    # Giáp
    ("Thiên Cơ", "Thiên Lương", "Tử Vi", "Thái Âm"),        # Ất
    ("Thiên Đồng", "Thiên Cơ", "Văn Xương", "Liêm Trinh"),  # Bính
    ("Thái Âm", "Thiên Đồng", "Thiên Cơ", "Cự Môn"),        # Đinh
    ("Tham Lang", "Thái Âm", "Hữu Bật", "Thiên Cơ"),        # Mậu
    ("Vũ Khúc", "Tham Lang", "Thiên Lương", "Văn Khúc"),    # Kỷ
    ("Thái Dương", "Vũ Khúc", "Thái Âm", "Thiên Đồng"),     # Canh
    ("Cự Môn", "Thái Dương", "Văn Khúc", "Văn Xương"),      # Tân
    ("Thiên Lương", "Tử Vi", "Thiên Phủ", "Vũ Khúc"),       # Nhâm
    ("Phá Quân", "Cự Môn", "Thái Âm", "Tham Lang"),         # Quý
]

# Trung Châu phái (Vương Đình Chi): khác ở Canh và Nhâm
TU_HOA_TRUNG_CHAU = list(TU_HOA_NAM_PHAI)
TU_HOA_TRUNG_CHAU[6] = ("Thái Dương", "Vũ Khúc", "Thiên Đồng", "Thái Âm")
TU_HOA_TRUNG_CHAU[8] = ("Thiên Lương", "Tử Vi", "Tả Phù", "Vũ Khúc")

# Theo cụ Thiên Lương ("Tử vi dưới mắt khoa học"): Canh = Nhật Vũ Đồng Âm
TU_HOA_THIEN_LUONG = list(TU_HOA_NAM_PHAI)
TU_HOA_THIEN_LUONG[6] = ("Thái Dương", "Vũ Khúc", "Thiên Đồng", "Thái Âm")

SCHOOLS = {
    "nam_phai": {"ten": "Nam phái (Thái Thứ Lang)", "tu_hoa": TU_HOA_NAM_PHAI},
    "thien_luong": {"ten": "Theo cụ Thiên Lương", "tu_hoa": TU_HOA_THIEN_LUONG},
    "trung_chau": {"ten": "Trung Châu phái", "tu_hoa": TU_HOA_TRUNG_CHAU},
}

HOA_NAMES = ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ")
