"""Tiêu đề phải khác hẳn chữ thường và đọc rõ trên mọi nền be; dải tiêu đề nâu đậm cũng vậy."""
import re
from pathlib import Path

SRC = Path(__file__).parents[2] / "web" / "src"
CSS = (SRC / "app" / "globals.css").read_text(encoding="utf-8")


def _sang(h):
    k = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in k)
    return .2126 * r + .7152 * g + .0722 * b


def _tuong_phan(a, b):
    x, y = sorted((_sang(a), _sang(b)), reverse=True)
    return (x + .05) / (y + .05)


def _mau(khoi):
    return dict(re.findall(r"--([\w-]+): (#[0-9a-f]{6})", khoi))


def test_tieu_de_ro():
    m = _mau(CSS[CSS.index(":root {"):CSS.index("}")])
    for nen in ("bg", "surface", "surface-2", "gold-soft", "accent-soft", "good-soft", "bad-soft"):
        assert _tuong_phan(m["tieu-de"], m[nen]) >= 4.5, nen
    assert _tuong_phan(m["tieu-de"], m["ink"]) >= 2.2       # sáng hơn hẳn chữ thường, không chỉ khác sắc
    i = CSS.index(".espresso, .dau-the {")
    toi = _mau(CSS[i:CSS.index("}", i)])
    for chu in ("tieu-de", "ink", "muted", "accent", "good", "bad"):
        assert _tuong_phan(toi[chu], m["accent-deep"]) >= 4.5, chu


def test_the_tieu_de_khong_mang_mau_chu_thuong():
    for f in SRC.rglob("*.tsx"):
        for the in re.findall(r"<h[1-6][^>]*className=\"([^\"]*)\"", f.read_text(encoding="utf-8")):
            assert "text-ink" not in the and "text-muted" not in the, (f.name, the)
