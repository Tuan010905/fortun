"""Dựng bản ForTun không cần máy chủ → web/ban-tinh/, rồi đưa lên Cloudflare bằng: cd web && npx wrangler@4.177.0 deploy

Chạy:  backend/.venv/bin/python scripts/dung_ban_tinh.py
Gồm: giao diện xuất tĩnh + Pyodide (Python trong trình duyệt) + mã backend/tuvi cho bốn hệ thống."""
import base64
import hashlib
import io
import os
import pickle
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
WEB, TUVI = GOC / "web", GOC / "backend" / "tuvi"
RA = WEB / "ban-tinh"
DEM = WEB / "node_modules" / ".cache" / "fortun"
PYODIDE = "314.0.8"
# mã kiểm tra do npm công bố cho đúng phiên bản trên
SHA512 = "74Wq1kXOC+CCEzAfxuRAO701nAcCMLjf8NrwvWpu8S41dVMXwXmLQ05dYB+F4e46AdnGo0oq7YHSVUpHsoarLQ=="
TEP_PYODIDE = ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]
BO_MA, BO_KB = {"ai", "hoidap", "bandosao_goc"}, {"hoi_dap"}


def pyodide() -> dict[str, bytes]:
    tep = DEM / f"pyodide-{PYODIDE}.tgz"
    if not tep.exists():
        DEM.mkdir(parents=True, exist_ok=True)
        print("• Tải Pyodide (một lần)…")
        with urllib.request.urlopen(f"https://registry.npmjs.org/pyodide/-/pyodide-{PYODIDE}.tgz", timeout=120) as r:
            tep.write_bytes(r.read())
    raw = tep.read_bytes()
    if base64.b64encode(hashlib.sha512(raw).digest()).decode() != SHA512:
        tep.unlink()
        sys.exit("Pyodide tải về không khớp mã kiểm tra, đã xóa. Hãy chạy lại.")
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        return {n: t.extractfile(f"package/{n}").read() for n in TEP_PYODIDE}


def _nen(tep: dict[str, bytes]) -> bytes:
    """Thời gian ghi cố định để cùng nội dung thì cùng phiên bản."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for ten, data in tep.items():
            z.writestr(zipfile.ZipInfo(ten, (2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def goi_tuvi() -> bytes:
    """Mã và kho kiến thức."""
    sys.path.insert(0, str(TUVI.parent))
    from tuvi.interpret import kb
    tep = {f"tuvi/{f.name}": f.read_bytes() for f in sorted(TUVI.glob("*.py")) if f.stem not in BO_MA}
    tep["tuvi/knowledge/kb.pickle"] = pickle.dumps({k: v for k, v in sorted(kb().items()) if k not in BO_KB}, protocol=5)
    return _nen(tep)


def goi_sao() -> bytes:
    """Bảng thiên văn và dữ liệu múi giờ IANA (trình duyệt không có sẵn), chỉ tải khi mở Bản đồ sao."""
    import tzdata
    goc = Path(tzdata.__file__).parent
    tep = {f"tzdata/{f.relative_to(goc).as_posix()}": f.read_bytes() for f in sorted(goc.rglob("*"))
           if f.is_file() and "__pycache__" not in f.parts}
    return _nen({"tuvi/bang_sao.bin": (TUVI / "bang_sao.bin").read_bytes(), **tep})


def main():
    tep = {**pyodide(), "tuvi.zip": goi_tuvi(), "sao.zip": goi_sao(), "worker.mjs": (WEB / "engine-worker.mjs").read_bytes()}
    v = hashlib.sha256(b"".join(k.encode() + d for k, d in sorted(tep.items()))).hexdigest()[:12]
    print(f"• Bộ tính phiên bản {v}")
    tsconfig = (WEB / "tsconfig.json").read_bytes()       # Next tự sửa tệp này khi đổi thư mục dựng
    if RA.exists():
        shutil.rmtree(RA)
    try:
        subprocess.run(["npx", "next", "build"], cwd=WEB, check=True,
                       env={**os.environ, "NEXT_PUBLIC_BAN_TINH": "1", "NEXT_PUBLIC_ENGINE_V": v, "NEXT_DIST_DIR": "ban-tinh"})
    finally:
        (WEB / "tsconfig.json").write_bytes(tsconfig)
    for thua in ("admin", "admin.html", "admin.txt", "brand"):       # không thuộc bản này
        p = RA / thua
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    dich = RA / "engine" / v
    dich.mkdir(parents=True)
    for k, d in tep.items():
        (dich / k).write_bytes(d)
    # Không đặt nhớ lâu cho /engine: Cloudflare áp cả cho lỗi 404, ai vào lúc đang đổi bản sẽ bị kẹt. Mặc định là hỏi lại (304), vẫn nhanh.
    (RA / "_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n  Referrer-Policy: same-origin\n")
    ds = [p for p in RA.rglob("*") if p.is_file()]
    lon = max(ds, key=lambda p: p.stat().st_size)
    print(f"• Xong: {RA} — {len(ds)} tệp, {sum(p.stat().st_size for p in ds) / 1e6:.1f} MB, lớn nhất {lon.name} {lon.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
