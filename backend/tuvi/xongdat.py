"""Tuổi xông đất: so tuổi người xông với gia chủ trước, với năm mới sau.

- Tuổi tính theo năm sinh âm lịch (sinh trước Tết thì thuộc năm trước).
- Nên tránh: xung tuổi gia chủ, xung năm mới, đang năm tuổi. Ba điều này trang nào cũng ghi giống nhau.
- Còn lại thì so chi, can, mệnh nạp âm: hợp +1, khắc −1; với gia chủ tính hai phần, với năm mới một phần. Người đang Tam tai
  thì không tính là hợp năm. Kết quả trùng bảng của xemlicham.com ở chín tuổi gia chủ đem thử (tests/test_tet.py).
"""
from __future__ import annotations

from dataclasses import dataclass

from .constants import CAN, CHI, KHAC, SINH, nap_am, tam_hop_group
from .forecast import LUC_HOP, LUC_XUNG
from .hopdoi import LUC_HAI, NGU_HOP
from .saohan import tam_tai_of
from .vanhan import year_can_chi

HINH = {frozenset(p) for p in ((2, 5), (5, 8), (1, 10), (10, 7), (0, 3))}       # Dần Thân, Sửu Mùi cũng là hình nhưng đã xung sẵn
PHA = {frozenset(p) for p in ((0, 9), (3, 6), (5, 8), (2, 11), (1, 4), (7, 10))}
MUC = {"rat_hop": "Rất hợp", "hop": "Hợp", "duoc": "Chọn được", "thuong": "Bình thường", "kem": "Kém hợp", "tranh": "Nên tránh"}
TUOI_GOI_Y = (18, 80)           # tuổi mụ của người được đưa vào danh sách gợi ý; tra riêng thì tuổi nào cũng được
TUOI_BANG = 95


@dataclass(frozen=True)
class Tuoi:
    nam: int                    # năm sinh âm lịch

    @property
    def can(self) -> int:
        return year_can_chi(self.nam)[0]

    @property
    def chi(self) -> int:
        return year_can_chi(self.nam)[1]

    @property
    def menh(self) -> tuple[str, str]:
        return nap_am(self.can, self.chi)

    @property
    def ten(self) -> str:
        return f"{CAN[self.can]} {CHI[self.chi]}"


def quan_he_chi(a: int, b: int) -> tuple[str, int]:
    """(tên quan hệ, +1 hợp, −1 trái, −2 xung). Tị Thân, Dần Hợi vừa hợp vừa hình, phá thì tính là hợp."""
    cap = frozenset((a, b))
    if LUC_XUNG[a] == b:
        return "xung", -2
    if LUC_HOP[a] == b:
        return "lục hợp", 1
    if a != b and tam_hop_group(a) == tam_hop_group(b):
        return "tam hợp", 1
    return next(((ten, -1) for ten, bang in (("hại", LUC_HAI), ("hình", HINH), ("phá", PHA)) if cap in bang), ("", 0))


def quan_he_can(a: int, b: int) -> tuple[str, int]:
    if frozenset((a, b)) in NGU_HOP:
        return "hợp", 1
    return ("khắc", -1) if (a + 4) % 10 == b or (b + 4) % 10 == a else ("", 0)


def quan_he_menh(khach: str, voi: str, cua: str) -> tuple[str, int]:
    """Mệnh người xông với mệnh của gia chủ hoặc của năm (cua), nói rõ mệnh nào của ai."""
    if khach == voi:
        return f"cùng mệnh {voi} với {cua}", 1
    if SINH[khach] == voi:
        return f"mệnh {khach} sinh cho mệnh {voi} của {cua}", 1
    if SINH[voi] == khach:
        return f"mệnh {voi} của {cua} sinh cho mệnh {khach}", 1
    return (f"mệnh {khach} khắc mệnh {voi} của {cua}" if KHAC[khach] == voi else f"mệnh {voi} của {cua} khắc mệnh {khach}"), -1


def xet(khach: Tuoi, chu: Tuoi, nam: Tuoi) -> dict:
    """Người sinh năm này xông đất cho gia chủ này vào năm mới này thì thế nào, kèm lý do."""
    ly_do: list[dict] = []

    def so(voi: Tuoi, goi: str) -> int:
        la_chu, tong = voi is chu, 0
        ten, d = quan_he_chi(khach.chi, voi.chi)
        if not la_chu and tam_tai:
            ly_do.append({"text": "đang vận Tam tai, có nhà kiêng", "tone": -1, "chu": False})
            ten, d = ("", 0) if d > 0 else (ten, d)
        if ten:
            cua = f"tuổi {CHI[voi.chi]} của gia chủ" if la_chu else goi
            ly_do.append({"text": f"tuổi {CHI[khach.chi]} " + (f"{ten} với {cua}" if d > 0 else f"xung {cua}" if d == -2 else f"kỵ nhẹ với {cua} (tương {ten})"), "tone": d, "chu": la_chu})
        tong += d
        ten, d = quan_he_menh(khach.menh[1], voi.menh[1], goi)
        ly_do.append({"text": ten, "tone": d, "chu": la_chu})
        tong += d
        ten, d = quan_he_can(khach.can, voi.can)
        if ten:
            bi_khac = ten == "khắc" and (voi.can + 4) % 10 == khach.can           # Giáp khắc Mậu, không phải Mậu khắc Giáp
            ly_do.append({"text": f"can {CAN[voi.can]} của {goi} khắc can {CAN[khach.can]}" if bi_khac else f"can {CAN[khach.can]} {ten} can {CAN[voi.can]} của {goi}",
                          "tone": d, "chu": la_chu})
        return tong + d

    tam_tai = tam_tai_of(khach.chi, nam.chi) is not None and khach.chi != nam.chi
    c = quan_he_chi(khach.chi, chu.chi)[1]
    diem = 2 * so(chu, "gia chủ") + so(nam, f"năm {CHI[nam.chi]}")
    tranh = [x for x, on in ((f"xung tuổi {CHI[chu.chi]} của gia chủ", c == -2),
                             (f"xung năm {CHI[nam.chi]}", LUC_XUNG[khach.chi] == nam.chi),
                             (f"đang năm tuổi {CHI[nam.chi]}", khach.chi == nam.chi)) if on]
    if tranh:
        muc = "tranh"
    elif c > 0:
        muc = "rat_hop" if diem >= 4 else "hop" if diem >= 1 else "thuong"
    elif c == 0:
        muc = "duoc" if diem >= 3 else "thuong" if diem >= 0 else "kem"
    else:
        muc = "thuong" if diem >= 3 else "kem"
    return {"nam": khach.nam, "ten": khach.ten, "menh": khach.menh[0], "tuoi": nam.nam - khach.nam + 1, "muc": muc,
            "diem": diem, "sinh_chu": SINH[khach.menh[1]] == chu.menh[1], "tranh": tranh,
            "ly_do": [{**x, "tone": max(-1, x["tone"])} for x in ly_do if x["tone"]]}


def xong_dat(chu_nam: int, nam: int, nha: list[tuple[str, int]] = ()) -> dict:
    """Bảng tra cho một gia chủ (năm sinh âm lịch) đón Tết của năm dương nam. nha: (tên, năm sinh âm lịch) từng người nhà."""
    chu, moi = Tuoi(chu_nam), Tuoi(nam)
    bang = [xet(Tuoi(y), chu, moi) for y in range(nam - TUOI_BANG, nam)]
    goi_y = sorted((x for x in bang if TUOI_GOI_Y[0] <= x["tuoi"] <= TUOI_GOI_Y[1]), key=lambda x: (-x["diem"], not x["sinh_chu"], x["nam"]))
    ban_than = [x for x, on in ((f"đang năm tuổi {CHI[moi.chi]}", chu.chi == moi.chi), (f"tuổi {CHI[chu.chi]} xung năm {CHI[moi.chi]}", LUC_XUNG[chu.chi] == moi.chi)) if on]
    tranh: dict[int, list[str]] = {}
    for x in bang:
        if x["tranh"]:
            tranh.setdefault(Tuoi(x["nam"]).chi, x["tranh"])
    return {"chu": {"nam": chu.nam, "ten": chu.ten, "menh": chu.menh[0], "tuoi": nam - chu.nam + 1, "ban_than": ban_than},
            "nam": {"nam": nam, "ten": moi.ten, "menh": moi.menh[0]},
            "bang": bang, "goi_y": {m: [x["nam"] for x in goi_y if x["muc"] == m] for m in ("rat_hop", "hop", "duoc")},
            "tranh": [{"chi": CHI[c], "vi": v, "nam": [x["nam"] for x in bang if Tuoi(x["nam"]).chi == c and TUOI_GOI_Y[0] <= x["tuoi"] <= TUOI_GOI_Y[1]]}
                      for c, v in tranh.items()],
            "nha": sorted(({"ho_ten": ten, **xet(Tuoi(y), chu, moi)} for ten, y in nha if y < nam),
                          key=lambda x: (list(MUC).index(x["muc"]), -x["diem"])),
            "muc": MUC}
