"""An lá số Tử Vi Đẩu Số (mặc định Nam phái)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .constants import (CAN, CHI, CUC, CUNG, GIO_KHUNG, HANH_CHI, KHAC, SINH, can_chi_name, m12,
                        nap_am, tam_hop_group)
from .lunar import default_tz, jd_from_date, lunar_to_solar, solar_to_lunar
from .schools import HOA_NAMES, SCHOOLS
from .stars import BRIGHT_NAME, STAR_INFO, brightness

ENGINE_VERSION = "0.1.0"


@dataclass
class ChartInput:
    name: str
    gender: str  # "nam" | "nu"
    year: int
    month: int
    day: int
    hour: int = 12
    minute: int = 0
    calendar: str = "duong"  # "duong" | "am"
    lunar_leap: bool = False  # khi nhập âm lịch: có phải tháng nhuận
    tz: float | None = None
    school: str = "nam_phai"
    leap_mode: str = "split"  # tháng nhuận: split (≤15 tháng này, >15 tháng sau) | current | next
    late_ty_next_day: bool = True  # 23h–24h tính sang ngày hôm sau
    view_year: int | None = None


@dataclass
class Star:
    name: str
    group: str
    nature: str
    hanh: str
    bright: str | None = None
    hoa: str | None = None  # sao này được hóa gì (Hóa Lộc...)

    def to_dict(self):
        return {"name": self.name, "group": self.group, "nature": self.nature, "hanh": self.hanh,
                "bright": self.bright, "bright_name": BRIGHT_NAME.get(self.bright) if self.bright else None,
                "hoa": self.hoa}


@dataclass
class Palace:
    pos: int
    can: int
    name: str
    stars: list[Star] = field(default_factory=list)
    is_than: bool = False
    dai_van_start: int = 0

    def has(self, star: str) -> bool:
        return any(s.name == star for s in self.stars)

    def get(self, star: str) -> Star | None:
        return next((s for s in self.stars if s.name == star), None)

    def to_dict(self):
        return {"pos": self.pos, "chi": CHI[self.pos], "can": CAN[self.can], "name": self.name,
                "hanh": HANH_CHI[self.pos], "is_than": self.is_than,
                "dai_van": [self.dai_van_start, self.dai_van_start + 9],
                "stars": [s.to_dict() for s in self.stars]}


def hour_to_chi(hour: int) -> int:
    return ((hour + 1) // 2) % 12


def gio_hoang_dao_text(chi: int) -> str:
    return f"Giờ {CHI[chi]} ({GIO_KHUNG[chi]})"


class Chart:
    """Lá số đã an. Vị trí cung dùng chỉ số địa chi 0=Tý..11=Hợi."""

    def __init__(self, inp: ChartInput):
        self.inp = inp
        self.school = SCHOOLS[inp.school]
        self._resolve_dates()
        self._build_frame()
        self._place_stars()

    # ---------------- lịch ----------------
    def _resolve_dates(self):
        inp = self.inp
        if inp.calendar == "am":
            tz = inp.tz if inp.tz is not None else default_tz(inp.year)
            d, m, y = lunar_to_solar(inp.day, inp.month, inp.year, inp.lunar_leap, tz)
            solar = date(y, m, d)
        else:
            solar = date(inp.year, inp.month, inp.day)
        self.solar = solar
        self.hour_chi = hour_to_chi(inp.hour)
        # giờ Tý muộn (23h) tính sang ngày hôm sau
        calc_day = solar + timedelta(days=1) if (inp.hour >= 23 and inp.late_ty_next_day) else solar
        tz = inp.tz if inp.tz is not None else default_tz(calc_day.year)
        self.tz = tz
        lun = solar_to_lunar(calc_day.day, calc_day.month, calc_day.year, tz)
        self.lunar = lun
        self.lunar_day = lun.day
        self.lunar_year = lun.year
        month = lun.month
        if lun.leap:
            if inp.leap_mode == "next" or (inp.leap_mode == "split" and lun.day > 15):
                month = month % 12 + 1
        self.lunar_month = month  # tháng dùng để an sao

        self.year_can = (lun.year + 6) % 10
        self.year_chi = (lun.year + 8) % 12
        can_dan = (self.year_can % 5 * 2 + 2) % 10  # can tháng Giêng (Ngũ Hổ Độn)
        self.month_can = (can_dan + lun.month - 1) % 10
        self.month_chi = (lun.month + 1) % 12
        jd = jd_from_date(calc_day.day, calc_day.month, calc_day.year)
        self.day_can = (jd + 9) % 10
        self.day_chi = (jd + 1) % 12
        self.hour_can = (self.day_can % 5 * 2 + self.hour_chi) % 10
        self.can_dan = can_dan

        self.is_male = inp.gender == "nam"
        self.duong = self.year_can % 2 == 0
        self.thuan = self.duong == self.is_male  # Dương Nam / Âm Nữ đi thuận
        self.dir = 1 if self.thuan else -1

    # ---------------- khung lá số ----------------
    def du_tuoi(self, ngay: date, tuoi: int = 18) -> bool:
        """Tới ngày này đã tròn chừng ấy tuổi chưa, tính theo ngày sinh dương."""
        return (ngay.year - self.solar.year, ngay.month, ngay.day) >= (tuoi, self.solar.month, self.solar.day)

    def _build_frame(self):
        m = self.lunar_month
        h = self.hour_chi
        self.menh = m12(2 + (m - 1) - h)
        self.than = m12(2 + (m - 1) + h)
        self.palaces: list[Palace] = []
        for pos in range(12):
            # Ngũ Hổ Độn: đếm liên tục từ Dần → Hợi → Tý → Sửu
            can = (self.can_dan + (pos - 2) % 12) % 10
            idx = m12(pos - self.menh)
            self.palaces.append(Palace(pos=pos, can=can, name=CUNG[idx], is_than=(pos == self.than)))
        self.ban_menh = nap_am(self.year_can, self.year_chi)
        cuc_hanh = nap_am(self.palaces[self.menh].can, self.menh)[1]
        self.cuc_hanh = cuc_hanh
        self.cuc_so, self.cuc_ten = CUC[cuc_hanh]
        # Đại vận
        for i in range(12):
            pos = m12(self.menh + self.dir * i)
            self.palaces[pos].dai_van_start = self.cuc_so + 10 * i

    def pos_of_cung(self, cung_name: str) -> int:
        return m12(self.menh + CUNG.index(cung_name))

    def _add(self, pos: int, name: str):
        hanh, group, nature, _ = STAR_INFO[name]
        self.palaces[m12(pos)].stars.append(Star(name, group, nature, hanh, brightness(name, m12(pos))))
        self.star_pos[name] = m12(pos)

    # ---------------- an sao ----------------
    def _place_stars(self):
        self.star_pos: dict[str, int] = {}
        add = self._add
        yc, yz = self.year_can, self.year_chi
        m, d, h = self.lunar_month, self.lunar_day, self.hour_chi
        fwd = self.dir

        # 14 chính tinh
        c = self.cuc_so
        k = (-d) % c
        q = (d + k) // c
        tu_vi = m12(2 + q - 1 + (k if k % 2 == 0 else -k))
        for off, s in [(0, "Tử Vi"), (-1, "Thiên Cơ"), (-3, "Thái Dương"), (-4, "Vũ Khúc"),
                       (-5, "Thiên Đồng"), (-8, "Liêm Trinh")]:
            add(tu_vi + off, s)
        phu = m12(4 - tu_vi)
        for off, s in [(0, "Thiên Phủ"), (1, "Thái Âm"), (2, "Tham Lang"), (3, "Cự Môn"),
                       (4, "Thiên Tướng"), (5, "Thiên Lương"), (6, "Thất Sát"), (10, "Phá Quân")]:
            add(phu + off, s)

        # Theo Can năm
        loc_ton = [2, 3, 5, 6, 5, 6, 8, 9, 11, 0][yc]
        add(loc_ton, "Lộc Tồn")
        add(loc_ton + 1, "Kình Dương")
        add(loc_ton - 1, "Đà La")
        khoi_viet = {0: (1, 7), 4: (1, 7), 1: (0, 8), 5: (0, 8), 6: (6, 2), 7: (6, 2),
                     2: (11, 9), 3: (11, 9), 8: (3, 5), 9: (3, 5)}[yc]
        add(khoi_viet[0], "Thiên Khôi")
        add(khoi_viet[1], "Thiên Việt")
        add([9, 10, 7, 4, 5, 6, 8, 3, 11, 2][yc], "Lưu Hà")
        add([5, 6, 0, 5, 6, 8, 2, 6, 9, 10][yc], "Thiên Trù")
        add(loc_ton + 8, "Quốc Ấn")
        add(loc_ton + 5, "Đường Phù")
        add(loc_ton + 3, "Văn Tinh")
        add([7, 4, 5, 2, 3, 9, 11, 9, 10, 6][yc], "Thiên Quan")
        add([9, 8, 0, 11, 3, 2, 6, 5, 6, 5][yc], "Thiên Phúc")
        bac_si = ["Bác Sĩ", "Lực Sĩ", "Thanh Long", "Tiểu Hao", "Tướng Quân", "Tấu Thư",
                  "Phi Liêm", "Hỷ Thần", "Bệnh Phù", "Đại Hao", "Phục Binh", "Quan Phủ"]
        for i, s in enumerate(bac_si):
            add(loc_ton + fwd * i, s)
        triet = {0: (8, 9), 5: (8, 9), 1: (6, 7), 6: (6, 7), 2: (4, 5), 7: (4, 5),
                 3: (2, 3), 8: (2, 3), 4: (0, 1), 9: (0, 1)}[yc]
        self.triet = list(triet)
        start = m12(yz - yc)
        self.tuan = [m12(start - 2), m12(start - 1)]
        for p in self.tuan:
            add(p, "Tuần")
        for p in self.triet:
            add(p, "Triệt")

        # Theo Chi năm
        thai_tue = ["Thái Tuế", "Thiếu Dương", "Tang Môn", "Thiếu Âm", "Quan Phù", "Tử Phù",
                    "Tuế Phá", "Long Đức", "Bạch Hổ", "Phúc Đức", "Điếu Khách", "Trực Phù"]
        for i, s in enumerate(thai_tue):
            add(yz + i, s)
        g = tam_hop_group(yz)  # 0 Thân Tý Thìn, 1 Tị Dậu Sửu, 2 Dần Ngọ Tuất, 3 Hợi Mão Mùi
        add([2, 11, 8, 5][g], "Thiên Mã")
        add([9, 6, 3, 0][g], "Đào Hoa")
        add([4, 1, 10, 7][g], "Hoa Cái")
        add([5, 2, 11, 8][g], "Kiếp Sát")
        hong_loan = m12(3 - yz)
        add(hong_loan, "Hồng Loan")
        add(hong_loan + 6, "Thiên Hỷ")
        season = {11: 0, 0: 0, 1: 0, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 3, 9: 3, 10: 3}[yz]
        add([2, 5, 8, 11][season], "Cô Thần")
        add([10, 1, 4, 7][season], "Quả Tú")
        add(6 - yz, "Thiên Khốc")
        add(6 + yz, "Thiên Hư")
        add(4 + yz, "Long Trì")
        add(10 - yz, "Phượng Các")
        add(10 - yz, "Giải Thần")
        add(9 + yz, "Thiên Đức")
        add(5 + yz, "Nguyệt Đức")
        add({0: 5, 6: 5, 3: 5, 9: 5, 2: 9, 8: 9, 5: 9, 11: 9}.get(yz, 1), "Phá Toái")
        add(yz + 1, "Thiên Không")
        add(self.menh + yz, "Thiên Tài")
        add(self.than + yz, "Thiên Thọ")
        add(yz - (m - 1) + h, "Đẩu Quân")

        # Theo tháng
        add(4 + (m - 1), "Tả Phù")
        add(10 - (m - 1), "Hữu Bật")
        add(9 + (m - 1), "Thiên Hình")
        add(1 + (m - 1), "Thiên Riêu")
        add(1 + (m - 1), "Thiên Y")
        add(8 + (m - 1), "Thiên Giải")
        add(7 + (m - 1), "Địa Giải")

        # Theo giờ
        van_xuong = m12(10 - h)
        van_khuc = m12(4 + h)
        add(van_xuong, "Văn Xương")
        add(van_khuc, "Văn Khúc")
        add(11 + h, "Địa Kiếp")
        add(11 - h, "Địa Không")
        add(van_khuc + 2, "Thai Phụ")
        add(van_khuc - 2, "Phong Cáo")
        hoa_start, linh_start = [(2, 10), (3, 10), (1, 3), (9, 10)][g]
        add(hoa_start + fwd * h, "Hỏa Tinh")
        add(linh_start - fwd * h, "Linh Tinh")

        # Theo ngày
        ta_phu, huu_bat = self.star_pos["Tả Phù"], self.star_pos["Hữu Bật"]
        add(ta_phu + (d - 1), "Tam Thai")
        add(huu_bat - (d - 1), "Bát Tọa")
        add(van_xuong + (d - 1) - 1, "Ân Quang")
        add(van_khuc - (d - 1) + 1, "Thiên Quý")

        # Cố định
        add(4, "Thiên La")
        add(10, "Địa Võng")
        add(self.menh + 5, "Thiên Thương")
        add(self.menh + 7, "Thiên Sứ")

        # Vòng Tràng Sinh
        ts_start = {"Thủy": 8, "Thổ": 8, "Mộc": 11, "Kim": 5, "Hỏa": 2}[self.cuc_hanh]
        trang_sinh = ["Tràng Sinh", "Mộc Dục", "Quan Đới", "Lâm Quan", "Đế Vượng", "Suy",
                      "Bệnh", "Tử", "Mộ", "Tuyệt", "Thai", "Dưỡng"]
        for i, s in enumerate(trang_sinh):
            add(ts_start + fwd * i, s)

        # Tứ Hóa gốc
        self.tu_hoa = {}
        for hoa_name, target in zip(HOA_NAMES, self.school["tu_hoa"][yc]):
            pos = self.star_pos[target]
            star = self.palaces[pos].get(target)
            star.hoa = hoa_name
            add(pos, hoa_name)
            self.tu_hoa[hoa_name] = {"star": target, "pos": pos}

        # sắp xếp: chính tinh trước, rồi theo nhóm
        order = {"chinh": 0, "tu_hoa": 1, "loc_ma": 2, "luc_cat": 3, "luc_sat": 4, "dao_hoa": 5,
                 "phu": 6, "tuan_triet": 7, "bac_si": 8, "thai_tue": 9, "trang_sinh": 10}
        for p in self.palaces:
            p.stars.sort(key=lambda s: order.get(s.group, 99))

    # ---------------- tóm tắt ----------------
    @property
    def menh_chu(self) -> str:
        return ["Tham Lang", "Cự Môn", "Lộc Tồn", "Văn Khúc", "Liêm Trinh", "Vũ Khúc", "Phá Quân",
                "Vũ Khúc", "Liêm Trinh", "Văn Khúc", "Lộc Tồn", "Cự Môn"][self.menh]

    @property
    def than_chu(self) -> str:
        return ["Linh Tinh", "Thiên Tướng", "Thiên Lương", "Thiên Đồng", "Văn Xương", "Thiên Cơ",
                "Hỏa Tinh", "Thiên Tướng", "Thiên Lương", "Thiên Đồng", "Văn Xương", "Thiên Cơ"][self.year_chi]

    def menh_cuc_relation(self) -> str:
        menh, cuc = self.ban_menh[1], self.cuc_hanh
        if menh == cuc:
            return "Mệnh Cục bình hòa"
        if SINH[cuc] == menh:
            return "Cục sinh Mệnh (tốt)"
        if SINH[menh] == cuc:
            return "Mệnh sinh Cục (hao tổn chút ít)"
        if KHAC[cuc] == menh:
            return "Cục khắc Mệnh (bất lợi)"
        return "Mệnh khắc Cục (vất vả nhưng chế ngự được)"

    def am_duong_ly(self) -> str:
        # Âm dương của tuổi so với cung Mệnh: tuổi Dương mệnh đóng cung Dương là thuận lý
        menh_duong = self.menh % 2 == 0
        return "Âm Dương thuận lý" if menh_duong == self.duong else "Âm Dương nghịch lý"

    def info(self) -> dict:
        lun = self.lunar
        return {
            "name": self.inp.name,
            "gender": "Nam" if self.is_male else "Nữ",
            "am_duong": ("Dương" if self.duong else "Âm") + (" Nam" if self.is_male else " Nữ"),
            "solar": self.solar.isoformat(),
            "hour": f"{self.inp.hour:02d}:{self.inp.minute:02d}",
            "lunar": {"day": lun.day, "month": lun.month, "year": lun.year, "leap": lun.leap},
            "lunar_month_used": self.lunar_month,
            "tz": self.tz,
            "can_chi": {
                "nam": can_chi_name(self.year_can, self.year_chi),
                "thang": can_chi_name(self.month_can, self.month_chi),
                "ngay": can_chi_name(self.day_can, self.day_chi),
                "gio": can_chi_name(self.hour_can, self.hour_chi),
            },
            "gio_sinh": gio_hoang_dao_text(self.hour_chi),
            "ban_menh": {"ten": self.ban_menh[0], "hanh": self.ban_menh[1]},
            "cuc": {"ten": self.cuc_ten, "so": self.cuc_so, "hanh": self.cuc_hanh},
            "menh_cuc": self.menh_cuc_relation(),
            "am_duong_ly": self.am_duong_ly(),
            "menh_pos": self.menh, "than_pos": self.than,
            "than_cu": self.palaces[self.than].name,
            "menh_chu": self.menh_chu, "than_chu": self.than_chu,
            "tuan": self.tuan, "triet": self.triet,
            "tu_hoa": self.tu_hoa,
            "school": self.inp.school, "school_name": self.school["ten"],
            "engine_version": ENGINE_VERSION,
        }

    def to_dict(self) -> dict:
        return {"info": self.info(), "palaces": [p.to_dict() for p in self.palaces]}


def nam_sinh_am(inp: ChartInput) -> int:
    """Năm sinh âm lịch, không cần an cả lá số."""
    c = Chart.__new__(Chart)
    c.inp = inp
    c._resolve_dates()
    return c.lunar_year
