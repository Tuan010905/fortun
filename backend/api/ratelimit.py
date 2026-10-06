"""Giới hạn số lượt gọi theo IP (trong bộ nhớ — đủ cho một máy chủ; khi chạy nhiều máy chủ thì dùng Redis)."""
from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

_hits: dict[str, deque] = defaultdict(deque)


def limit(name: str, per_minute: int):
    def dep(request: Request):
        ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or \
            (request.client.host if request.client else "?")
        key = f"{name}:{ip}"
        q = _hits[key]
        now = time.time()
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= per_minute:
            raise HTTPException(429, "Bạn thao tác quá nhanh, vui lòng thử lại sau ít phút.")
        q.append(now)
    return dep
