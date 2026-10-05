"""Hằng số: Can, Chi, cung, ngũ hành, nạp âm."""

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tị", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

# Thứ tự 12 cung tính thuận từ cung Mệnh
CUNG = ["Mệnh", "Phụ Mẫu", "Phúc Đức", "Điền Trạch", "Quan Lộc", "Nô Bộc",
        "Thiên Di", "Tật Ách", "Tài Bạch", "Tử Tức", "Phu Thê", "Huynh Đệ"]

# Khung giờ theo Chi
GIO_KHUNG = ["23h–1h", "1h–3h", "3h–5h", "5h–7h", "7h–9h", "9h–11h",
             "11h–13h", "13h–15h", "15h–17h", "17h–19h", "19h–21h", "21h–23h"]

HANH = ["Kim", "Mộc", "Thủy", "Hỏa", "Thổ"]
# Ngũ hành của 12 địa chi (theo cung)
HANH_CHI = ["Thủy", "Thổ", "Mộc", "Mộc", "Thổ", "Hỏa", "Hỏa", "Thổ", "Kim", "Kim", "Thổ", "Thủy"]
HANH_CAN = ["Mộc", "Mộc", "Hỏa", "Hỏa", "Thổ", "Thổ", "Kim", "Kim", "Thủy", "Thủy"]

SINH = {"Kim": "Thủy", "Thủy": "Mộc", "Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim"}
KHAC = {"Kim": "Mộc", "Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim"}

# Nạp âm 30 cặp trong vòng Lục thập hoa giáp
NAP_AM = [
    ("Hải Trung Kim", "Kim"), ("Lư Trung Hỏa", "Hỏa"), ("Đại Lâm Mộc", "Mộc"),
    ("Lộ Bàng Thổ", "Thổ"), ("Kiếm Phong Kim", "Kim"), ("Sơn Đầu Hỏa", "Hỏa"),
    ("Giản Hạ Thủy", "Thủy"), ("Thành Đầu Thổ", "Thổ"), ("Bạch Lạp Kim", "Kim"),
    ("Dương Liễu Mộc", "Mộc"), ("Tuyền Trung Thủy", "Thủy"), ("Ốc Thượng Thổ", "Thổ"),
    ("Tích Lịch Hỏa", "Hỏa"), ("Tùng Bách Mộc", "Mộc"), ("Trường Lưu Thủy", "Thủy"),
    ("Sa Trung Kim", "Kim"), ("Sơn Hạ Hỏa", "Hỏa"), ("Bình Địa Mộc", "Mộc"),
    ("Bích Thượng Thổ", "Thổ"), ("Kim Bạch Kim", "Kim"), ("Phú Đăng Hỏa", "Hỏa"),
    ("Thiên Hà Thủy", "Thủy"), ("Đại Trạch Thổ", "Thổ"), ("Thoa Xuyến Kim", "Kim"),
    ("Tang Đố Mộc", "Mộc"), ("Đại Khê Thủy", "Thủy"), ("Sa Trung Thổ", "Thổ"),
    ("Thiên Thượng Hỏa", "Hỏa"), ("Thạch Lựu Mộc", "Mộc"), ("Đại Hải Thủy", "Thủy"),
]

CUC = {"Thủy": (2, "Thủy Nhị Cục"), "Mộc": (3, "Mộc Tam Cục"), "Kim": (4, "Kim Tứ Cục"),
       "Thổ": (5, "Thổ Ngũ Cục"), "Hỏa": (6, "Hỏa Lục Cục")}


def m12(x: int) -> int:
    return x % 12


def giap_index(can: int, chi: int) -> int:
    """Chỉ số 0..59 trong Lục thập hoa giáp."""
    return (6 * can - 5 * chi) % 60


def nap_am(can: int, chi: int) -> tuple[str, str]:
    return NAP_AM[giap_index(can, chi) // 2]


def can_chi_name(can: int, chi: int) -> str:
    return f"{CAN[can]} {CHI[chi]}"


def tam_hop_group(chi: int) -> int:
    """Nhóm tam hợp: 0=Thân Tý Thìn, 1=Tị Dậu Sửu, 2=Dần Ngọ Tuất, 3=Hợi Mão Mùi."""
    return {8: 0, 0: 0, 4: 0, 5: 1, 9: 1, 1: 1, 2: 2, 6: 2, 10: 2, 11: 3, 3: 3, 7: 3}[chi]
