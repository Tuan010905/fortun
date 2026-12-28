"""So từng tệp trên trang đang chạy với bản vừa dựng ở web/ban-tinh. Dùng: backend/.venv/bin/python scripts/so_live.py"""
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC, TRANG = Path(__file__).resolve().parent.parent / "web/ban-tinh", "https://fortun.hoc-cung-tun.workers.dev"


def lay(p: Path, con: int = 3):
    d = p.relative_to(GOC).as_posix()
    d = "" if d == "index.html" else d[:-5] if d.endswith(".html") else d
    try:
        r = urllib.request.Request(f"{TRANG}/{urllib.parse.quote(d)}", headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(r, timeout=15) as x:
            return d or "/", x.read() == p.read_bytes()
    except urllib.error.HTTPError as e:         # trang báo «không tìm thấy» vẫn phải đúng nội dung
        return d, e.read() == p.read_bytes() or f"lỗi {e.code}"
    except Exception as e:  # noqa: BLE001
        return lay(p, con - 1) if con > 1 else (d, f"lỗi {e}")       # mạng chậm: thử lại, không coi ngay là lệch


tep = [p for p in GOC.rglob("*") if p.is_file() and p.name not in ("_headers", ".assetsignore")]
with ThreadPoolExecutor(8) as ex:
    kq = list(ex.map(lay, tep))
lech = [x for x in kq if x[1] is not True]
for x in lech[:20]:
    print("LỆCH:", *x)
print(f"{len(kq) - len(lech)}/{len(kq)} tệp trên trang thật trùng với bản vừa dựng")
sys.exit(bool(lech))
