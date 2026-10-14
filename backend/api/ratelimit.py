"""Giới hạn số lượt gọi theo IP (trong bộ nhớ — đủ cho một máy chủ; khi chạy nhiều máy chủ thì dùng Redis)."""
from __future__ import annotations

import ipaddress
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

_hits: dict[str, deque] = defaultdict(deque)


def _public(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return not (a.is_private or a.is_loopback or a.is_link_local or a.is_reserved
                or (a.version == 4 and a in ipaddress.ip_network("100.64.0.0/10")))   # 100.64/10: mạng nội bộ Tailscale


def client_ip(request: Request) -> str:
    """IP thật của người dùng. Phần ĐẦU của X-Forwarded-For do trình duyệt tự gửi nên giả được; các trạm trung gian
    (Tailscale Funnel, Cloudflare, Next.js) nối thêm vào CUỐI → lấy địa chỉ công cộng nằm cuối cùng."""
    hops = [h.strip() for h in request.headers.get("x-forwarded-for", "").split(",") if h.strip()]
    for h in reversed(hops):
        if _public(h):
            return h
    return request.client.host if request.client else "?"


def limit(name: str, per_minute: int):
    def dep(request: Request):
        ip = client_ip(request)
        key = f"{name}:{ip}"
        q = _hits[key]
        now = time.time()
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= per_minute:
            raise HTTPException(429, "Bạn thao tác quá nhanh, vui lòng thử lại sau ít phút.")
        q.append(now)
    return dep
