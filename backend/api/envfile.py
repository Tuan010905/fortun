"""Đọc backend/.env (KEY=VALUE mỗi dòng) vào biến môi trường — không cần thư viện ngoài.
Biến đã đặt sẵn trong môi trường (vd lúc triển khai) được ưu tiên, .env không ghi đè."""
from __future__ import annotations

import os
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def load_env(path: Path = ENV_PATH) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key, val = key.strip().removeprefix("export ").strip(), val.strip().strip('"').strip("'")
        if key and val:
            os.environ.setdefault(key, val)
