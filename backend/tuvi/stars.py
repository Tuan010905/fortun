"""Thuộc tính các sao: ngũ hành, nhóm, tính chất, trọng số và bảng Miếu/Vượng/Đắc/Bình/Hãm.

LƯU Ý: Bảng độ sáng theo Nam phái (Thái Thứ Lang) — cần chuyên gia đối chiếu lại
với tài liệu gốc trước khi phát hành (xem docs/KIEM_DUYET.md).
"""

CHINH_TINH = ["Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh",
              "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương",
              "Thất Sát", "Phá Quân"]

# Độ sáng theo vị trí Tý..Hợi. M=Miếu V=Vượng Đ=Đắc B=Bình H=Hãm
_BRIGHT_RAW = {
    "Tử Vi":      "B Đ M B V M M Đ M B V B",
    "Thiên Cơ":   "Đ Đ H M M V Đ Đ V M M H",
    "Thái Dương": "H Đ V V V M M Đ H H H H",
    "Vũ Khúc":    "V M V Đ M H V M V Đ M H",
    "Thiên Đồng": "V H M Đ H Đ H H M H H Đ",
    "Liêm Trinh": "V V Đ H M H V V Đ H M H",
    "Thiên Phủ":  "M B M B V Đ M Đ M B V Đ",
    "Thái Âm":    "V Đ H H H H H Đ V M M M",
    "Tham Lang":  "H M Đ H V H H M Đ H V H",
    "Cự Môn":     "V H V M H H V H Đ M H Đ",
    "Thiên Tướng": "V Đ M H V Đ V Đ M H V Đ",
    "Thiên Lương": "V Đ V V M H M Đ V H M H",
    "Thất Sát":   "M Đ M H H V M Đ M H H V",
    "Phá Quân":   "M V H H Đ H M V H H Đ H",
    "Văn Xương":  "Đ Đ H Đ Đ Đ H Đ Đ Đ H Đ",
    "Văn Khúc":   "Đ Đ H Đ Đ Đ H Đ Đ Đ H Đ",
    "Kình Dương": "H Đ B H Đ B H Đ B H Đ B",
    "Đà La":      "B Đ H B Đ H B Đ H B Đ H",
    "Hỏa Tinh":   "H H Đ Đ Đ Đ Đ H H H H H",
    "Linh Tinh":  "H H Đ Đ Đ Đ Đ H H H H H",
    "Địa Không":  "H H Đ H H Đ H H Đ H H Đ",
    "Địa Kiếp":   "H H Đ H H Đ H H Đ H H Đ",
}
BRIGHTNESS = {k: v.split() for k, v in _BRIGHT_RAW.items()}
BRIGHT_NAME = {"M": "Miếu", "V": "Vượng", "Đ": "Đắc", "B": "Bình", "H": "Hãm"}
BRIGHT_FACTOR = {"M": 1.3, "V": 1.15, "Đ": 1.0, "B": 0.8, "H": 0.5}

# name: (ngũ hành, nhóm, tính chất, trọng số cơ bản)
# tính chất: cat (tốt), hung (xấu), trung (tùy tổ hợp)
STAR_INFO: dict[str, tuple[str, str, str, float]] = {
    # 14 chính tinh
    "Tử Vi": ("Thổ", "chinh", "cat", 4), "Thiên Cơ": ("Mộc", "chinh", "cat", 3),
    "Thái Dương": ("Hỏa", "chinh", "cat", 3.5), "Vũ Khúc": ("Kim", "chinh", "cat", 3),
    "Thiên Đồng": ("Thủy", "chinh", "cat", 3), "Liêm Trinh": ("Hỏa", "chinh", "trung", 2.5),
    "Thiên Phủ": ("Thổ", "chinh", "cat", 4), "Thái Âm": ("Thủy", "chinh", "cat", 3.5),
    "Tham Lang": ("Thủy", "chinh", "trung", 2.5), "Cự Môn": ("Thủy", "chinh", "trung", 2),
    "Thiên Tướng": ("Thủy", "chinh", "cat", 3), "Thiên Lương": ("Mộc", "chinh", "cat", 3),
    "Thất Sát": ("Kim", "chinh", "trung", 2.5), "Phá Quân": ("Thủy", "chinh", "trung", 2),
    # Lục cát
    "Văn Xương": ("Kim", "luc_cat", "cat", 2), "Văn Khúc": ("Thủy", "luc_cat", "cat", 2),
    "Tả Phù": ("Thổ", "luc_cat", "cat", 2), "Hữu Bật": ("Thủy", "luc_cat", "cat", 2),
    "Thiên Khôi": ("Hỏa", "luc_cat", "cat", 2), "Thiên Việt": ("Hỏa", "luc_cat", "cat", 2),
    # Lục sát
    "Kình Dương": ("Kim", "luc_sat", "hung", -2.5), "Đà La": ("Kim", "luc_sat", "hung", -2.5),
    "Hỏa Tinh": ("Hỏa", "luc_sat", "hung", -2), "Linh Tinh": ("Hỏa", "luc_sat", "hung", -2),
    "Địa Không": ("Hỏa", "luc_sat", "hung", -3), "Địa Kiếp": ("Hỏa", "luc_sat", "hung", -3),
    # Tứ hóa
    "Hóa Lộc": ("Mộc", "tu_hoa", "cat", 3), "Hóa Quyền": ("Mộc", "tu_hoa", "cat", 2.5),
    "Hóa Khoa": ("Thủy", "tu_hoa", "cat", 2.5), "Hóa Kỵ": ("Thủy", "tu_hoa", "hung", -3),
    # Lộc Mã
    "Lộc Tồn": ("Thổ", "loc_ma", "cat", 2.5), "Thiên Mã": ("Hỏa", "loc_ma", "cat", 1.5),
    # Cát tinh khác
    "Ân Quang": ("Mộc", "phu", "cat", 1), "Thiên Quý": ("Thổ", "phu", "cat", 1),
    "Tam Thai": ("Thủy", "phu", "cat", 1), "Bát Tọa": ("Mộc", "phu", "cat", 1),
    "Long Trì": ("Thủy", "phu", "cat", 1), "Phượng Các": ("Mộc", "phu", "cat", 1),
    "Thai Phụ": ("Kim", "phu", "cat", 0.8), "Phong Cáo": ("Thổ", "phu", "cat", 0.8),
    "Quốc Ấn": ("Thổ", "phu", "cat", 1), "Đường Phù": ("Mộc", "phu", "cat", 0.8),
    "Thiên Quan": ("Hỏa", "phu", "cat", 1.2), "Thiên Phúc": ("Thổ", "phu", "cat", 1.2),
    "Thiên Đức": ("Hỏa", "phu", "cat", 1.2), "Nguyệt Đức": ("Hỏa", "phu", "cat", 1.2),
    "Giải Thần": ("Mộc", "phu", "cat", 1.2), "Thiên Giải": ("Hỏa", "phu", "cat", 1.2),
    "Địa Giải": ("Thổ", "phu", "cat", 1.2), "Thiên Trù": ("Thổ", "phu", "cat", 0.8),
    "Văn Tinh": ("Hỏa", "phu", "cat", 0.8), "Thiên Y": ("Thủy", "phu", "trung", 0.5),
    "Hồng Loan": ("Thủy", "dao_hoa", "cat", 1), "Thiên Hỷ": ("Thủy", "dao_hoa", "cat", 1),
    "Đào Hoa": ("Mộc", "dao_hoa", "trung", 0.8), "Thiên Tài": ("Thổ", "phu", "cat", 0.5),
    "Thiên Thọ": ("Thổ", "phu", "cat", 0.5), "Hoa Cái": ("Kim", "phu", "trung", 0.5),
    # Hung/bại tinh
    "Thiên Hình": ("Hỏa", "phu", "hung", -1.5), "Thiên Riêu": ("Thủy", "phu", "hung", -1),
    "Thiên Khốc": ("Kim", "phu", "hung", -1), "Thiên Hư": ("Thủy", "phu", "hung", -1),
    "Cô Thần": ("Thổ", "phu", "hung", -0.8), "Quả Tú": ("Thổ", "phu", "hung", -0.8),
    "Kiếp Sát": ("Hỏa", "phu", "hung", -1.2), "Phá Toái": ("Hỏa", "phu", "hung", -1),
    "Thiên Không": ("Hỏa", "phu", "hung", -1.2), "Lưu Hà": ("Thủy", "phu", "hung", -1),
    "Thiên Thương": ("Thổ", "phu", "hung", -1), "Thiên Sứ": ("Thủy", "phu", "hung", -1),
    "Thiên La": ("Thổ", "phu", "hung", -0.5), "Địa Võng": ("Thổ", "phu", "hung", -0.5),
    "Đẩu Quân": ("Hỏa", "phu", "trung", 0),
    # Vòng Bác Sĩ
    "Bác Sĩ": ("Thủy", "bac_si", "cat", 0.5), "Lực Sĩ": ("Hỏa", "bac_si", "cat", 0.5),
    "Thanh Long": ("Thủy", "bac_si", "cat", 1), "Tiểu Hao": ("Hỏa", "bac_si", "hung", -0.5),
    "Tướng Quân": ("Mộc", "bac_si", "cat", 0.5), "Tấu Thư": ("Kim", "bac_si", "cat", 0.5),
    "Phi Liêm": ("Hỏa", "bac_si", "hung", -0.5), "Hỷ Thần": ("Hỏa", "bac_si", "cat", 0.8),
    "Bệnh Phù": ("Thổ", "bac_si", "hung", -0.5), "Đại Hao": ("Hỏa", "bac_si", "hung", -0.8),
    "Phục Binh": ("Hỏa", "bac_si", "hung", -0.5), "Quan Phủ": ("Hỏa", "bac_si", "hung", -0.5),
    # Vòng Thái Tuế
    "Thái Tuế": ("Hỏa", "thai_tue", "trung", 0), "Thiếu Dương": ("Hỏa", "thai_tue", "cat", 0.3),
    "Tang Môn": ("Mộc", "thai_tue", "hung", -1), "Thiếu Âm": ("Thủy", "thai_tue", "cat", 0.3),
    "Quan Phù": ("Hỏa", "thai_tue", "hung", -0.5), "Tử Phù": ("Kim", "thai_tue", "hung", -0.5),
    "Tuế Phá": ("Hỏa", "thai_tue", "hung", -0.8), "Long Đức": ("Thủy", "thai_tue", "cat", 0.8),
    "Bạch Hổ": ("Kim", "thai_tue", "hung", -1), "Phúc Đức": ("Thổ", "thai_tue", "cat", 0.8),
    "Điếu Khách": ("Hỏa", "thai_tue", "hung", -0.8), "Trực Phù": ("Kim", "thai_tue", "hung", -0.3),
    # Vòng Tràng Sinh
    "Tràng Sinh": ("Thủy", "trang_sinh", "cat", 0.8), "Mộc Dục": ("Thủy", "trang_sinh", "trung", -0.2),
    "Quan Đới": ("Kim", "trang_sinh", "cat", 0.5), "Lâm Quan": ("Kim", "trang_sinh", "cat", 0.6),
    "Đế Vượng": ("Kim", "trang_sinh", "cat", 1), "Suy": ("Thủy", "trang_sinh", "hung", -0.2),
    "Bệnh": ("Hỏa", "trang_sinh", "hung", -0.4), "Tử": ("Hỏa", "trang_sinh", "hung", -0.5),
    "Mộ": ("Thổ", "trang_sinh", "trung", 0), "Tuyệt": ("Thổ", "trang_sinh", "hung", -0.5),
    "Thai": ("Thổ", "trang_sinh", "trung", 0), "Dưỡng": ("Mộc", "trang_sinh", "cat", 0.4),
    # Tuần Triệt (đặt như sao để hiển thị)
    "Tuần": ("Hỏa", "tuan_triet", "trung", 0), "Triệt": ("Kim", "tuan_triet", "trung", 0),
}


def brightness(star: str, pos: int) -> str | None:
    row = BRIGHTNESS.get(star)
    return row[pos] if row else None
