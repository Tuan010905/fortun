"""Vẽ bộ biểu tượng ForTun (logo hướng B: chữ T dưới ngôi sao) ra PNG/ICO cho web, iPhone, Android.
Chạy: backend/.venv/bin/python scripts/make_icons.py   (cần Pillow)
Hình học khớp với web/src/components/Logo.tsx (hệ tọa độ 0–100)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "web" / "public"
APP = ROOT / "web" / "src" / "app"
SON, KEM, VANG = (155, 44, 44), (246, 232, 200), (233, 196, 106)
SS = 4  # vẽ lớn gấp 4 rồi thu nhỏ cho mịn cạnh


def _quad(p0, p1, p2, n=64):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def _sparkle(cx, cy, s):
    """Ngôi sao 4 cánh cạnh cong (như path SVG #sparkle), tâm (cx, cy), tỉ lệ s so với khung 100."""
    pts = []
    tips = [(50, 6), (94, 50), (50, 94), (6, 50)]
    ctrl = [(54.5, 45.5), (54.5, 54.5), (45.5, 54.5), (45.5, 45.5)]
    for i in range(4):
        seg = _quad(tips[i], ctrl[i], tips[(i + 1) % 4], 24)
        pts += seg[:-1]
    return [(cx + (x - 50) * s, cy + (y - 50) * s) for x, y in pts]


def draw(size: int, shape: str = "circle", pad: float = 0.0) -> Image.Image:
    """shape: circle (favicon, ảnh đại diện) | square (biểu tượng iPhone/Android — hệ điều hành tự bo góc).
    pad: thu hình vào trong (biểu tượng «maskable» của Android cần chừa 10% mỗi cạnh)."""
    W = size * SS
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if shape == "circle":
        d.ellipse([0, 0, W - 1, W - 1], fill=SON)
    else:
        d.rectangle([0, 0, W, W], fill=SON)
    k = W / 100 * (1 - 2 * pad)
    off = W * pad
    P = lambda x, y: (off + x * k, off + y * k)  # noqa: E731
    lw = 7.5 * k
    # nét bút tròn: đóng dấu hình tròn dày đặc dọc đường đi → mép mịn, đầu nét tròn (như stroke-linecap="round")
    arc = [P(x, y) for x, y in _quad((25, 47), (50, 37), (75, 47), 400)]
    stem = [P(50, 43 + (79 - 43) * i / 200) for i in range(201)]
    r = lw / 2
    for x, y in arc + stem:
        d.ellipse([x - r, y - r, x + r, y + r], fill=KEM)
    d.polygon([P(x, y) for x, y in _sparkle(50, 22, 0.2)], fill=VANG)
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    draw(192, "square").save(PUB / "icon-192.png")
    draw(512, "square").save(PUB / "icon-512.png")
    draw(512, "square", pad=0.1).save(PUB / "icon-maskable-512.png")
    draw(180, "square").save(APP / "apple-icon.png")
    ico = draw(256, "circle")
    ico.save(APP / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    draw(1024, "square").save(PUB / "brand" / "fortun-app-1024.png")
    draw(1024, "circle").save(PUB / "brand" / "fortun-avatar-1024.png")
    print("Đã vẽ xong biểu tượng ForTun.")


if __name__ == "__main__":
    main()
