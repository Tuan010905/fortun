"""Chạy toàn bộ bài kiểm thử, mỗi tệp một tiến trình cho nhanh. Dùng: backend/.venv/bin/python scripts/thu.py [số tiến trình]"""
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent / "backend"
PHAN = 4        # tệp lớn thì chia nhỏ theo tên bài


def ma_bai() -> dict[str, list[str]]:
    r = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "--no-header"], cwd=GOC, capture_output=True, text=True)
    ds: dict[str, list[str]] = {}
    for x in r.stdout.splitlines():
        if "::" in x:
            ds.setdefault(x.split("::")[0], []).append(x)
    if r.returncode or not ds:
        sys.exit(r.stdout[-3000:] + r.stderr[-2000:])
    return ds


def chay(bai: list[str]):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "--tb=short", "-p", "no:cacheprovider", *bai], cwd=GOC, capture_output=True, text=True,
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    cuoi = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    dem = {k: int(m[1]) if (m := re.search(rf"(\d+) {k}", cuoi)) else 0 for k in ("passed", "failed", "error")}
    return dem, r, len(bai)


def main():
    bat, ds = time.time(), ma_bai()
    viec = []
    for tep in ds.values():
        n = PHAN if len(tep) >= 2 * PHAN else 1
        viec += [tep[i::n] for i in range(n)]
    tong = {"passed": 0, "failed": 0, "error": 0}
    can = sum(len(x) for x in viec)
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else max(2, (os.cpu_count() or 4) - 2)) as ex:
        for dem, r, n in ex.map(chay, viec):
            for k in tong:
                tong[k] += dem[k]
            if r.returncode or sum(dem.values()) != n:
                print(r.stdout[-3500:], r.stderr[-800:])
    print(f"TỔNG: {tong['passed']} đạt, {tong['failed']} trượt, {tong['error']} lỗi · {can} bài trong {len(ds)} tệp · {time.time() - bat:.0f}s")
    sys.exit(0 if tong["passed"] == can else 1)


main()
