"""Soi bản sắp đăng công khai: không được lọt khóa AI, khóa thông báo hay email. Dùng: backend/.venv/bin/python scripts/soi_khoa.py
Chỉ in tên tệp và loại khóa, không in giá trị."""
import re
import sys
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MAU = {"khóa Google": rb"AIza[0-9A-Za-z_\-]{30,}", "khóa Groq": rb"gsk_[0-9A-Za-z]{20,}", "khóa riêng": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
       "khóa GitHub": rb"gh[pousr]_[0-9A-Za-z]{30,}", "khóa OpenAI/Anthropic": rb"sk-(?:ant-|proj-)?[0-9A-Za-z_\-]{30,}"}


def bi_mat() -> dict[str, bytes]:
    """Giá trị thật trong các tệp cấu hình trên máy, để dò đúng từng chuỗi."""
    ra = {}
    for tep in (GOC / "backend/.env", GOC / "web/.dev.vars"):
        for dong in tep.read_text().splitlines() if tep.is_file() else []:
            k, _, v = dong.partition("=")
            v = v.strip().strip("\"'")
            if len(v) >= 12 and not dong.lstrip().startswith("#") and re.search(r"KEY|SECRET|TOKEN|PASS|EMAIL|KHOA|ADMIN|VAPID", k, re.I):
                for x in v.split(","):
                    if len(x.strip()) >= 12:
                        ra[f"{tep.name}:{k.strip()}"] = x.strip().encode()
    for tep in (GOC / "backend/data").glob("vapid*.json"):
        for i, x in enumerate(re.findall(r'"(?:private\w*|d)"\s*:\s*"([^"]{12,})"', tep.read_text())):
            ra[f"{tep.name}:{i}"] = x.replace("\\n", "\n").encode()
    return ra


def cac_tep(thu_muc: Path):
    for p in thu_muc.rglob("*"):
        if p.is_file() and "node_modules" not in p.parts:
            yield str(p.relative_to(GOC)), p.read_bytes()
            if zipfile.is_zipfile(p):
                with zipfile.ZipFile(p) as z:
                    for n in z.namelist():
                        yield f"{p.name}!{n}", z.read(n)


def main():
    thu_muc = [Path(x).resolve() for x in sys.argv[1:]] or [GOC / "web/ban-tinh"]
    that, dem, lo = bi_mat(), 0, []
    for tm in thu_muc:
        for ten, b in cac_tep(tm):
            dem += 1
            lo += [(ten, k) for k, m in MAU.items() if re.search(m, b)] + [(ten, k) for k, v in that.items() if v in b]
    if not dem:
        sys.exit("Không có tệp nào để soi: hãy dựng bản trước")
    for x in lo:
        print("LỘ:", *x)
    print(f"Đã soi {dem} tệp với {len(that)} giá trị bí mật trên máy: {'CÓ LỘ, KHÔNG ĐƯỢC ĐĂNG' if lo else 'sạch'}")
    sys.exit(bool(lo))


main()
